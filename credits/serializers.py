from rest_framework import serializers
from .models import Customer, Loan


class CustomerSerializer(serializers.ModelSerializer):
    customer_id = serializers.IntegerField(source='id', read_only=True)

    class Meta:
        model = Customer
        fields = ['customer_id', 'first_name', 'last_name', 'age', 'monthly_income', 'approved_limit', 'phone_number']


class LoanSerializer(serializers.ModelSerializer):
    loan_id = serializers.IntegerField(source='id', read_only=True)
    customer = CustomerSerializer(read_only=True)

    class Meta:
        model = Loan
        fields = ['loan_id', 'customer', 'loan_amount', 'interest_rate', 'tenure', 'monthly_repayment', 'repayments_left']
