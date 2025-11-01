from django.core.management.base import BaseCommand
from pathlib import Path
import pandas as pd
from credits.models import Customer, Loan
from datetime import datetime


class Command(BaseCommand):
    help = 'Load initial data from customer_data.xlsx and loan_data.xlsx'

    def handle(self, *args, **options):
        base = Path(__file__).resolve().parent.parent.parent.parent
        cust_file = base / 'customer_data.xlsx'
        loan_file = base / 'loan_data.xlsx'

        if not cust_file.exists() or not loan_file.exists():
            self.stdout.write(self.style.ERROR('Excel files not found in project root.'))
            return

        df_c = pd.read_excel(cust_file)
        df_l = pd.read_excel(loan_file)

        # Customers
        for _, row in df_c.iterrows():
            c, created = Customer.objects.update_or_create(
                id=int(row.get('customer_id')) if not pd.isna(row.get('customer_id')) else None,
                defaults={
                    'first_name': row.get('first_name') or '',
                    'last_name': row.get('last_name') or '',
                    'phone_number': str(row.get('phone_number')) if not pd.isna(row.get('phone_number')) else '',
                    'monthly_income': float(row.get('monthly_salary') or 0),
                    'approved_limit': int(row.get('approved_limit') or 0),
                    'current_debt': float(row.get('current_debt') or 0)
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created customer {c.id}'))

        # Loans
        for _, row in df_l.iterrows():
            cust_id = int(row.get('customer id') or row.get('customer_id') or 0)
            try:
                customer = Customer.objects.get(id=cust_id)
            except Customer.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'Customer {cust_id} missing for loan; skipping'))
                continue

            start = row.get('start date')
            end = row.get('end date')
            if isinstance(start, pd.Timestamp):
                start = start.date()
            if isinstance(end, pd.Timestamp):
                end = end.date()

            l = Loan.objects.create(
                customer=customer,
                loan_amount=float(row.get('loan amount') or 0),
                tenure=int(row.get('tenure') or 0),
                interest_rate=float(row.get('interest rate') or 0),
                monthly_repayment=float(row.get('monthly repayment') or 0),
                emis_paid_on_time=int(row.get('EMIs paid on time') or 0),
                start_date=start,
                end_date=end,
                repayments_left=int(row.get('tenure') or 0),
                is_active=True,
            )
            self.stdout.write(self.style.SUCCESS(f'Created loan {l.id} for customer {cust_id}'))

        self.stdout.write(self.style.SUCCESS('Initial data load complete'))
