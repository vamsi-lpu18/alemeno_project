from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from datetime import date, timedelta
from math import ceil

from .models import Customer, Loan
from .serializers import CustomerSerializer, LoanSerializer


def _round_to_nearest_lakh(x):
    # 1 lakh = 100000
    return int(round(x / 100000.0) * 100000)


def _emi_amount(principal, annual_rate_percent, months):
    # standard EMI formula with monthly compounding
    if months <= 0:
        return 0
    r = annual_rate_percent / 12.0 / 100.0
    if r == 0:
        return principal / months
    emi = principal * r * (1 + r) ** months / ((1 + r) ** months - 1)
    return round(emi, 2)


def compute_eligibility_for(customer, requested_amount: float, requested_interest: float, tenure: int):
    """Return a dict with eligibility computation (pure logic, no request objects)."""
    loans = Loan.objects.filter(customer=customer)
    sum_current_loans = sum([l.loan_amount for l in loans if l.is_active])

    if sum_current_loans > customer.approved_limit:
        return {
            'customer_id': customer.id,
            'approval': False,
            'interest_rate': requested_interest,
            'corrected_interest_rate': requested_interest,
            'tenure': tenure,
            'monthly_installment': None,
            'credit_score': 0,
            'message': 'Sum of current loans exceeds approved limit'
        }

    total_emis = sum([l.tenure for l in loans]) if loans else 0
    total_on_time = sum([l.emis_paid_on_time for l in loans]) if loans else 0
    on_time_pct = (total_on_time / total_emis * 100) if total_emis else 0
    total_loans = loans.count()
    activity_this_year = loans.filter(start_date__year=date.today().year).count()
    score = int(min(100, on_time_pct * 0.4 + max(0, (10 - total_loans) * 2) + min(activity_this_year * 5, 20) + max(0, (customer.approved_limit - sum_current_loans) / max(1, customer.approved_limit) * 20)))

    req_emi = _emi_amount(requested_amount, requested_interest, tenure)
    total_monthly_emi = sum([l.monthly_repayment or 0 for l in loans if l.is_active]) + req_emi
    if total_monthly_emi > 0.5 * customer.monthly_income:
        return {
            'customer_id': customer.id,
            'approval': False,
            'interest_rate': requested_interest,
            'corrected_interest_rate': requested_interest,
            'tenure': tenure,
            'monthly_installment': req_emi,
            'credit_score': score,
            'message': 'Total EMIs exceed 50% of monthly income'
        }

    if score > 50:
        min_rate = 0.0
        approved = True
    elif 30 < score <= 50:
        min_rate = 12.0
        approved = requested_interest > min_rate
    elif 10 < score <= 30:
        min_rate = 16.0
        approved = requested_interest > min_rate
    else:
        min_rate = None
        approved = False

    corrected = requested_interest
    if min_rate is not None and requested_interest < min_rate:
        corrected = min_rate

    return {
        'customer_id': customer.id,
        'approval': approved,
        'interest_rate': requested_interest,
        'corrected_interest_rate': corrected,
        'tenure': tenure,
        'monthly_installment': _emi_amount(requested_amount, corrected, tenure),
        'credit_score': score,
    }


@api_view(['POST'])
def register(request):
    data = request.data
    required = ['first_name', 'last_name', 'age', 'monthly_income', 'phone_number']
    for f in required:
        if f not in data:
            return Response({'detail': f'Missing field: {f}'}, status=status.HTTP_400_BAD_REQUEST)

    monthly = float(data['monthly_income'])
    approved_limit = _round_to_nearest_lakh(36 * monthly)
    customer = Customer.objects.create(
        first_name=data['first_name'],
        last_name=data['last_name'],
        age=int(data['age']),
        monthly_income=monthly,
        phone_number=str(data['phone_number']),
        approved_limit=approved_limit,
    )
    serializer = CustomerSerializer(customer)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def check_eligibility(request):
    data = request.data
    for f in ['customer_id', 'loan_amount', 'interest_rate', 'tenure']:
        if f not in data:
            return Response({'detail': f'Missing field: {f}'}, status=status.HTTP_400_BAD_REQUEST)
    customer = get_object_or_404(Customer, pk=int(data['customer_id']))
    requested_amount = float(data['loan_amount'])
    requested_interest = float(data['interest_rate'])
    tenure = int(data['tenure'])
    result = compute_eligibility_for(customer, requested_amount, requested_interest, tenure)
    return Response(result)


@api_view(['POST'])
def create_loan(request):
    data = request.data
    for f in ['customer_id', 'loan_amount', 'interest_rate', 'tenure']:
        if f not in data:
            return Response({'detail': f'Missing field: {f}'}, status=status.HTTP_400_BAD_REQUEST)

    # compute eligibility using helper
    customer = get_object_or_404(Customer, pk=int(data['customer_id']))
    requested_amount = float(data['loan_amount'])
    requested_interest = float(data['interest_rate'])
    tenure = int(data['tenure'])
    resp_data = compute_eligibility_for(customer, requested_amount, requested_interest, tenure)
    if not resp_data.get('approval'):
        return Response({
            'loan_id': None,
            'customer_id': int(data['customer_id']),
            'loan_approved': False,
            'message': 'Loan not approved',
            'monthly_installment': resp_data.get('monthly_installment')
        })

    customer = get_object_or_404(Customer, pk=int(data['customer_id']))
    corrected_rate = resp_data.get('corrected_interest_rate', float(data['interest_rate']))
    monthly_installment = resp_data.get('monthly_installment')

    loan = Loan.objects.create(
        customer=customer,
        loan_amount=float(data['loan_amount']),
        tenure=int(data['tenure']),
        interest_rate=float(corrected_rate),
        monthly_repayment=monthly_installment,
        start_date=date.today(),
        end_date=date.today() + timedelta(days=30 * int(data['tenure'])),
        repayments_left=int(data['tenure']),
        is_active=True,
    )
    return Response({
        'loan_id': loan.id,
        'customer_id': customer.id,
        'loan_approved': True,
        'message': 'Loan approved',
        'monthly_installment': monthly_installment
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def view_loan(request, loan_id):
    loan = get_object_or_404(Loan, pk=loan_id)
    serializer = LoanSerializer(loan)
    return Response(serializer.data)


@api_view(['GET'])
def view_loans_by_customer(request, customer_id):
    customer = get_object_or_404(Customer, pk=customer_id)
    loans = Loan.objects.filter(customer=customer, is_active=True)
    serializer = LoanSerializer(loans, many=True)
    return Response(serializer.data)
