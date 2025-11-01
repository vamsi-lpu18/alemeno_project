import os
import time
import requests
import json
from requests.exceptions import RequestException

BASE = os.getenv("API_BASE", "http://localhost:8001/api")

# wait a little for server to start
print('Waiting 1s for server to accept connections...')
time.sleep(1)

def safe_post(path, payload):
    url = f'{BASE}{path}'
    try:
        r = requests.post(url, json=payload, timeout=5)
        return r
    except RequestException as e:
        print(f'Error connecting to {url}: {e}')
        return None

def safe_get(path):
    url = f'{BASE}{path}'
    try:
        r = requests.get(url, timeout=5)
        return r
    except RequestException as e:
        print(f'Error connecting to {url}: {e}')
        return None

# 1) Register a new customer
reg_payload = {
    'first_name': 'Demo',
    'last_name': 'User',
    'age': 35,
    'monthly_income': 75000,
    'phone_number': '7777777777'
}
print('\nPOST /api/register/')
r = safe_post('/register/', reg_payload)
if not r:
    print('Server unreachable. Make sure you started the API server and are not hitting a different service on the same port.')
    exit(1)
print('status', r.status_code)
try:
    print(r.json())
except Exception:
    print(r.text)

# 2) Use an existing or newly created customer
# If registration returned an id, use it; otherwise fallback to 68 as in original demo
customer_id = None
try:
    customer_id = r.json().get('customer_id')
except Exception:
    pass
if not customer_id:
    customer_id = 68

check_payload = {
    'customer_id': customer_id,
    'loan_amount': 100000.0,
    'interest_rate': 10.0,
    'tenure': 12
}
print('\nPOST /api/check-eligibility/')
r = safe_post('/check-eligibility/', check_payload)
if r:
    print('status', r.status_code)
    try:
        print(json.dumps(r.json(), indent=2))
    except Exception:
        print(r.text)
else:
    print('check-eligibility request failed')

# 3) Create loan (if approved)
print('\nPOST /api/create-loan/')
r2 = safe_post('/create-loan/', check_payload)
if r2:
    print('status', r2.status_code)
    try:
        print(json.dumps(r2.json(), indent=2))
    except Exception:
        print(r2.text)
else:
    print('create-loan request failed')

loan_id = None
try:
    if r2:
        loan_id = r2.json().get('loan_id')
except Exception:
    pass

# 4) If loan created, view it
if loan_id:
    print(f'\nGET /api/view-loan/{loan_id}/')
    r3 = safe_get(f'/view-loan/{loan_id}/')
    if r3:
        print('status', r3.status_code)
        try:
            print(json.dumps(r3.json(), indent=2))
        except Exception:
            print(r3.text)
    else:
        print('view-loan request failed')

# 5) View all loans for customer
print(f'\nGET /api/view-loans/{customer_id}/')
r4 = safe_get(f'/view-loans/{customer_id}/')
if r4:
    print('status', r4.status_code)
    try:
        print(json.dumps(r4.json(), indent=2))
    except Exception:
        print(r4.text)
else:
    print('view-loans request failed')

# Additional tests
print('\nTesting additional scenarios:')

invalid_check = check_payload.copy()
invalid_check['customer_id'] = 999999
print('\nPOST /api/check-eligibility/ with invalid customer')
r = safe_post('/check-eligibility/', invalid_check)
if r:
    print('status', r.status_code)
    try:
        print(json.dumps(r.json(), indent=2))
    except Exception:
        print(r.text)
else:
    print('invalid customer request failed')

high_loan = check_payload.copy()
high_loan['loan_amount'] = 1000000000
print('\nPOST /api/check-eligibility/ with high loan amount')
r = safe_post('/check-eligibility/', high_loan)
if r:
    print('status', r.status_code)
    try:
        print(json.dumps(r.json(), indent=2))
    except Exception:
        print(r.text)
else:
    print('high loan request failed')

print('\nDemo complete')
