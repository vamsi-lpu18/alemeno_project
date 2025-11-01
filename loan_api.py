from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, validator
from typing import List, Optional
import json
from datetime import datetime, timedelta
import math
import os

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = "data"
CUSTOMER_FILE = os.path.join(DATA_DIR, "customer_data.json")
LOAN_FILE = os.path.join(DATA_DIR, "loan_data.json")

# Create data directory if it doesn't exist
os.makedirs(DATA_DIR, exist_ok=True)

# Initialize empty data files if they don't exist
if not os.path.exists(CUSTOMER_FILE):
    with open(CUSTOMER_FILE, 'w') as f:
        json.dump({}, f)
if not os.path.exists(LOAN_FILE):
    with open(LOAN_FILE, 'w') as f:
        json.dump({}, f)

# Improve data loading with error handling
def load_data():
    try:
        with open(CUSTOMER_FILE, 'r') as f:
            customers = json.load(f)
        with open(LOAN_FILE, 'r') as f:
            loans = json.load(f)
    except FileNotFoundError:
        print("Data files not found. Creating new ones...")
        customers = {}
        loans = {}
        save_data(customers, loans)
    except json.JSONDecodeError:
        print("Error reading data files. Initializing empty data...")
        customers = {}
        loans = {}
    return customers, loans

def save_data(customers, loans):
    with open(CUSTOMER_FILE, 'w') as f:
        json.dump(customers, f, indent=2)
    with open(LOAN_FILE, 'w') as f:
        json.dump(loans, f, indent=2)

# Load initial data
customers, loans = load_data()

class Customer(BaseModel):
    first_name: str
    last_name: str
    age: int
    monthly_income: float
    phone_number: str

    @validator('age')
    def validate_age(cls, v):
        if v < 18:
            raise ValueError('Age must be 18 or older')
        return v

    @validator('monthly_income')
    def validate_income(cls, v):
        if v <= 0:
            raise ValueError('Monthly income must be positive')
        return v

    @validator('phone_number')
    def validate_phone(cls, v):
        if not v.isdigit() or len(v) != 10:
            raise ValueError('Phone number must be 10 digits')
        return v

class LoanCheck(BaseModel):
    customer_id: int
    loan_amount: float
    interest_rate: float
    tenure: int

    @validator('loan_amount')
    def validate_loan_amount(cls, v):
        if v <= 0:
            raise ValueError('Loan amount must be positive')
        return v

    @validator('interest_rate')
    def validate_interest(cls, v):
        if v <= 0 or v > 100:
            raise ValueError('Interest rate must be between 0 and 100')
        return v

    @validator('tenure')
    def validate_tenure(cls, v):
        if v <= 0:
            raise ValueError('Tenure must be positive')
        return v

@app.post("/api/register/")
def register_customer(customer: Customer):
    global customers
    customer_id = str(len(customers) + 1)
    customers[customer_id] = customer.dict()
    save_data(customers, loans)
    return {"customer_id": int(customer_id)}

@app.post("/api/check-eligibility/")
def check_loan_eligibility(loan: LoanCheck):
    if str(loan.customer_id) not in customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    customer = customers[str(loan.customer_id)]
    credit_score = calculate_credit_score(loan.customer_id)
    
    monthly_interest = (loan.interest_rate/100)/12
    monthly_payment = (loan.loan_amount * monthly_interest * pow(1 + monthly_interest, loan.tenure)) / (pow(1 + monthly_interest, loan.tenure) - 1)
    
    # Enhanced eligibility checks
    if credit_score < 50:
        return {"approval": False, "reason": "Low credit score"}
    if monthly_payment > 0.5 * customer['monthly_income']:
        return {"approval": False, "reason": "EMI exceeds 50% of monthly income"}
    if loan.loan_amount > 36 * customer['monthly_income']:
        return {"approval": False, "reason": "Loan amount exceeds 36 times monthly income"}
    
    return {
        "approval": True,
        "interest_rate": loan.interest_rate,
        "monthly_payment": round(monthly_payment, 2),
        "tenure": loan.tenure,
        "credit_score": credit_score
    }

@app.post("/api/create-loan/")
def create_loan(loan: LoanCheck):
    global loans
    eligibility = check_loan_eligibility(loan)
    if not eligibility.get("approval", False):
        raise HTTPException(status_code=400, detail=eligibility.get("reason", "Loan not approved"))
    
    start_date = datetime.now()
    end_date = start_date + timedelta(days=30*loan.tenure)
    
    loan_id = str(len(loans) + 1)
    loan_data = loan.dict()
    loan_data.update({
        "loan_id": int(loan_id),
        "monthly_payment": eligibility["monthly_payment"],
        "emis_paid_on_time": 0,
        "start_date": start_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "status": "APPROVED"
    })
    
    loans[loan_id] = loan_data
    save_data(customers, loans)
    return {"loan_id": int(loan_id)}

@app.get("/api/view-loan/{loan_id}")
def view_loan(loan_id: int):
    if str(loan_id) not in loans:
        raise HTTPException(status_code=404, detail="Loan not found")
    return loans[str(loan_id)]

@app.get("/api/view-loans/{customer_id}")
def view_customer_loans(customer_id: int):
    if str(customer_id) not in customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    customer_loans = []
    for loan_id, loan in loans.items():
        if loan["customer_id"] == customer_id:
            customer_loans.append(loan)
    return customer_loans

@app.get("/api/register/")
def register_info():
    """
    Provide a short usage message and example payload for the register endpoint.
    """
    example = {
        "first_name": "John",
        "last_name": "Doe",
        "age": 30,
        "monthly_income": 50000,
        "phone_number": "9876543210"
    }
    curl_example = (
        'curl -X POST http://<HOST>/api/register/ '
        '-H "Content-Type: application/json" '
        "-d '{\"first_name\":\"John\",\"last_name\":\"Doe\",\"age\":30,"
        "\"monthly_income\":50000,\"phone_number\":\"9876543210\"}'"
    )
    return {
        "allowed_method": "POST",
        "content_type": "application/json",
        "description": "Register a new customer. POST a JSON payload as shown in 'example_body' or use 'curl_example'.",
        "example_body": example,
        "curl_example": curl_example
    }

@app.get("/api/check-eligibility/")
def check_eligibility_info():
    """
    Informational GET for check-eligibility endpoint.
    """
    return {
        "allowed_method": "POST",
        "description": "Check loan eligibility for an existing customer. Send JSON payload as shown in 'example'.",
        "example": {
            "customer_id": 1,
            "loan_amount": 100000.0,
            "interest_rate": 10.0,
            "tenure": 12
        }
    }

@app.get("/api/create-loan/")
def create_loan_info():
    """
    Informational GET for create-loan endpoint.
    """
    return {
        "allowed_method": "POST",
        "description": "Create a loan after eligibility check. Send same payload as check-eligibility.",
        "example": {
            "customer_id": 1,
            "loan_amount": 100000.0,
            "interest_rate": 10.0,
            "tenure": 12
        }
    }

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Return clearer 400 when JSON is missing or malformed.
    """
    errors = exc.errors()
    # Detect JSON parse errors specifically
    for err in errors:
        if err.get("type") == "value_error.jsondecode":
            return JSONResponse(
                status_code=400,
                content={
                    "detail": "Invalid JSON body. Ensure Content-Type: application/json and request body contains valid JSON."
                },
            )
    # Fallback: return validation errors
    return JSONResponse(status_code=400, content={"detail": "Invalid request", "errors": errors})

@app.get("/api/")
def api_index():
    return {
        "service": "Loan API",
        "endpoints": {
            "register": {"method": "POST", "path": "/api/register/"},
            "check_eligibility": {"method": "POST", "path": "/api/check-eligibility/"},
            "create_loan": {"method": "POST", "path": "/api/create-loan/"},
            "view_loan": {"method": "GET", "path": "/api/view-loan/{loan_id}/"},
            "view_loans": {"method": "GET", "path": "/api/view-loans/{customer_id}/"},
            "docs": "/docs"
        },
        "notes": "Use POST with JSON body for register/check-eligibility/create-loan. Visiting POST endpoints in a browser will show example instructions (GET)."
    }

def calculate_credit_score(customer_id: int) -> int:
    score = 50  # Base score
    customer_loans = view_customer_loans(customer_id)
    
    if not customer_loans:  # New customer
        return score
    
    for loan in customer_loans:
        # Reward good payment history
        if loan.get("emis_paid_on_time", 0) >= loan.get("tenure", 0):
            score += 20
        elif loan.get("emis_paid_on_time", 0) > loan.get("tenure", 0) * 0.8:
            score += 10
        # Penalize poor payment history
        elif loan.get("emis_paid_on_time", 0) < loan.get("tenure", 0) * 0.4:
            score -= 20
    
    return max(0, min(100, score))
