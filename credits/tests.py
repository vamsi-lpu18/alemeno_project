from django.test import TestCase
from rest_framework.test import APIClient
from django.urls import reverse
from .models import Customer, Loan


class CreditsAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        # create a customer
        self.customer = Customer.objects.create(
            first_name='Test', last_name='User', age=30,
            monthly_income=50000, phone_number='9999999999', approved_limit=3600000
        )

    def test_register_endpoint(self):
        url = reverse('register')
        data = {
            'first_name': 'Alice',
            'last_name': 'Smith',
            'age': 28,
            'monthly_income': 40000,
            'phone_number': '8888888888'
        }
        resp = self.client.post(url, data, format='json')
        self.assertEqual(resp.status_code, 201)
        self.assertIn('customer_id', resp.data)

    def test_check_eligibility_and_create_loan(self):
        check_url = reverse('check-eligibility')
        create_url = reverse('create-loan')
        payload = {
            'customer_id': self.customer.id,
            'loan_amount': 100000,
            'interest_rate': 10.0,
            'tenure': 12
        }
        resp = self.client.post(check_url, payload, format='json')
        self.assertEqual(resp.status_code, 200)
        # attempt create loan
        resp2 = self.client.post(create_url, payload, format='json')
        self.assertIn('loan_approved', resp2.data)

    def test_view_loans(self):
        # create loan directly
        loan = Loan.objects.create(
            customer=self.customer,
            loan_amount=50000,
            tenure=6,
            interest_rate=12.0,
            monthly_repayment=8500,
            repayments_left=6,
            is_active=True
        )
        view_url = reverse('view-loan', kwargs={'loan_id': loan.id})
        resp = self.client.get(view_url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data.get('loan_amount'), loan.loan_amount)

        list_url = reverse('view-loans-by-customer', kwargs={'customer_id': self.customer.id})
        resp2 = self.client.get(list_url)
        self.assertEqual(resp2.status_code, 200)
        self.assertIsInstance(resp2.data, list)
