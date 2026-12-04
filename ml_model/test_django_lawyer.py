

import requests
import uuid

url = "http://127.0.0.1:8000/api/register/lawyer/"

# Generate a unique email for every test
test_email = f"lawyer_{uuid.uuid4().hex[:8]}@example.com"

data = {
    "full_name": "Test Lawyer",
    "email": test_email,
    "phone": "9876543210",
    "password": "TestLawyer@123",
    "bar_council_number": "KAR/TEST/2026/001",
    "state_bar_council": "Karnataka",
    "qualifications": "LLB",
    "experience": 5,
    "specialization": "Cyber Law",
    "location": "Bengaluru",
    "consultation_fee": "1000.00",
    "languages": "English, Kannada"
}

try:
    response = requests.post(url, json=data, timeout=10)

    print("STATUS CODE:", response.status_code)
    print("\nREGISTRATION RESULT:")
    print(response.json())

    if response.status_code == 201:
        print("\nSUCCESS: Lawyer registered!")
        print("TEST EMAIL:", test_email)
    else:
        print("\nREGISTRATION FAILED. Check the errors above.")

except requests.exceptions.ConnectionError:
    print("ERROR: Django server is not running.")

except requests.exceptions.RequestException as error:
    print("REQUEST ERROR:", error)
