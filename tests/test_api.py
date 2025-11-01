import json
import os
import tempfile
from fastapi.testclient import TestClient
import pytest

# import the FastAPI app
from loan_api import app

client = TestClient(app)

def test_register_and_view_customer(tmp_path):
    # ensure data dir exists and isolated for test
    os.environ["DATA_DIR"] = str(tmp_path / "data")
    # The app reads DATA_DIR at import; if you need isolation reload module (skipped here for brevity).
    payload = {
        "first_name": "Unit",
        "last_name": "Test",
        "age": 30,
        "monthly_income": 50000,
        "phone_number": "9999999999"
    }
    resp = client.post("/api/register/", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert "customer_id" in data

def test_check_eligibility_invalid_customer():
    payload = {
        "customer_id": 999999,
        "loan_amount": 10000,
        "interest_rate": 5,
        "tenure": 12
    }
    resp = client.post("/api/check-eligibility/", json=payload)
    assert resp.status_code in (400, 404)  # app can return 404 or a rejection response
