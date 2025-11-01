from django.db import models


class Customer(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    age = models.IntegerField(null=True, blank=True)
    monthly_income = models.FloatField()
    phone_number = models.CharField(max_length=30, blank=True, null=True)
    approved_limit = models.BigIntegerField(default=0)
    current_debt = models.FloatField(default=0)

    def __str__(self):
        return f"{self.id} - {self.first_name} {self.last_name}"


class Loan(models.Model):
    customer = models.ForeignKey(Customer, related_name='loans', on_delete=models.CASCADE)
    loan_amount = models.FloatField()
    tenure = models.IntegerField(help_text='Number of months')
    interest_rate = models.FloatField(help_text='Annual interest rate in percent')
    monthly_repayment = models.FloatField(null=True, blank=True)
    emis_paid_on_time = models.IntegerField(default=0)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    repayments_left = models.IntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Loan {self.id} for Customer {self.customer_id}"
