import time
import requests
import json

BASE = 'http://127.0.0.1:8000/api'

# wait a little for server to start
print('Waiting 1s for server to accept connections...')
time.sleep(1)

# 1) Register a new customer
reg_payload = {
    'first_name': 'Demo',
    'last_name': 'User',
    'age': 35,
    'monthly_income': 75000,
    'phone_number': '7777777777'
}
print('\nPOST /api/register/')
r = requests.post(f'{BASE}/register/', json=reg_payload)
print('status', r.status_code)
try:
    print(r.json())
except Exception:
    print(r.text)

# 2) Use one existing customer from imported data (pick 68 which was created earlier)
customer_id = 68
check_payload = {
    'customer_id': customer_id,
    'loan_amount': 100000.0,
    'interest_rate': 10.0,
    'tenure': 12
}
print('\nPOST /api/check-eligibility/')
r = requests.post(f'{BASE}/check-eligibility/', json=check_payload)
print('status', r.status_code)
try:
    print(json.dumps(r.json(), indent=2))
except Exception:
    print(r.text)

# 3) Create loan (if approved)
print('\nPOST /api/create-loan/')
r2 = requests.post(f'{BASE}/create-loan/', json=check_payload)
print('status', r2.status_code)
try:
    print(json.dumps(r2.json(), indent=2))
except Exception:
    print(r2.text)
loan_id = None
try:
    loan_id = r2.json().get('loan_id')
except Exception:
    pass

# 4) If loan created, view it
if loan_id:
    print(f'\nGET /api/view-loan/{loan_id}/')
    r3 = requests.get(f'{BASE}/view-loan/{loan_id}/')
    print('status', r3.status_code)
    try:
        print(json.dumps(r3.json(), indent=2))
    except Exception:
        print(r3.text)

# 5) View all loans for customer
print(f'\nGET /api/view-loans/{customer_id}/')
r4 = requests.get(f'{BASE}/view-loans/{customer_id}/')
print('status', r4.status_code)
try:
    print(json.dumps(r4.json(), indent=2))
except Exception:
    print(r4.text)

print('\nDemo complete')
