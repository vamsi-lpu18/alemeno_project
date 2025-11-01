from django.urls import path, re_path
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from . import views
import json

@csrf_exempt
def register_dispatch(request, *args, **kwargs):
    if request.method == 'GET':
        example = {
            "first_name": "John",
            "last_name": "Doe",
            "age": 30,
            "monthly_income": 50000,
            "phone_number": "9876543210"
        }
        curl = (
            'curl -X POST http://<HOST>/api/register/ '
            '-H "Content-Type: application/json" '
            "-d '{\"first_name\":\"John\",\"last_name\":\"Doe\",\"age\":30,"
            "\"monthly_income\":50000,\"phone_number\":\"9876543210\"}'"
        )
        html = f"""
        <html>
          <head><title>Register — API</title></head>
          <body>
            <h1>Register</h1>
            <p><strong>Allowed method:</strong> POST</p>
            <p>Content-Type: application/json</p>
            <p>Example JSON body:</p>
            <pre>{json.dumps(example, indent=2)}</pre>
            <p>Example curl (replace &lt;HOST&gt; with your host, e.g. localhost:8000):</p>
            <pre>{curl}</pre>
          </body>
        </html>
        """
        return HttpResponse(html, content_type="text/html")
    return views.register(request, *args, **kwargs)

@csrf_exempt
def check_eligibility_dispatch(request, *args, **kwargs):
    if request.method == 'GET':
        example = {
            "customer_id": 1,
            "loan_amount": 100000.0,
            "interest_rate": 10.0,
            "tenure": 12
        }
        html = f"""
        <html>
          <head><title>Check Eligibility — API</title></head>
          <body>
            <h1>Check Eligibility</h1>
            <p><strong>Allowed method:</strong> POST</p>
            <p>Send a JSON payload as shown below (Content-Type: application/json):</p>
            <pre>{json.dumps(example, indent=2)}</pre>
          </body>
        </html>
        """
        return HttpResponse(html, content_type="text/html")
    return views.check_eligibility(request, *args, **kwargs)

@csrf_exempt
def create_loan_dispatch(request, *args, **kwargs):
    if request.method == 'GET':
        example = {
            "customer_id": 1,
            "loan_amount": 100000.0,
            "interest_rate": 10.0,
            "tenure": 12
        }
        html = f"""
        <html>
          <head><title>Create Loan — API</title></head>
          <body>
            <h1>Create Loan</h1>
            <p><strong>Allowed method:</strong> POST</p>
            <p>Send a JSON payload as shown below (Content-Type: application/json):</p>
            <pre>{json.dumps(example, indent=2)}</pre>
          </body>
        </html>
        """
        return HttpResponse(html, content_type="text/html")
    return views.create_loan(request, *args, **kwargs)

urlpatterns = [
    re_path(r'^register/?$', register_dispatch, name='register'),
    re_path(r'^check-eligibility/?$', check_eligibility_dispatch, name='check-eligibility'),
    re_path(r'^create-loan/?$', create_loan_dispatch, name='create-loan'),
    re_path(r'^view-loan/(?P<loan_id>\d+)/?$', views.view_loan, name='view-loan'),
    re_path(r'^view-loans/(?P<customer_id>\d+)/?$', views.view_loans_by_customer, name='view-loans-by-customer'),
]
