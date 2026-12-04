
import requests

url = "http://127.0.0.1:5000/recommend"

data = {
    "concern": "Someone created a fake Instagram account using my photos and is threatening me."
}

response = requests.post(url, json=data)

print("STATUS CODE:", response.status_code)
print("\nAI RECOMMENDATION RESULT:")
print(response.json())
