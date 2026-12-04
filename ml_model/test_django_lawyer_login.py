
import requests
import getpass

url = "http://127.0.0.1:8000/api/login/lawyer/"

data = {
    "email": "janvi@gmail.com",
    "password": getpass.getpass("Enter Janvi's new password: ")
}

try:
    response = requests.post(url, json=data, timeout=10)

    print("STATUS CODE:", response.status_code)
    print("\nLOGIN RESULT:")
    print(response.json())

    if response.status_code == 200:
        print("\nSUCCESS: Lawyer login working!")
        print("TOKEN RECEIVED:", bool(response.json().get("token")))
    else:
        print("\nLOGIN FAILED. Check the error above.")

except requests.exceptions.ConnectionError:
    print("ERROR: Django server is not running.")

except requests.exceptions.RequestException as error:
    print("REQUEST ERROR:", error)