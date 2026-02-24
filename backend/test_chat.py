import requests

url = "http://localhost:8000/api/v1/chat/"
payload = {
    "message": "Hello, are you there?",
    "tenant_id": "default-tenant",
    "user_id": "default-user",
    "thread_id": "test-thread"
}

try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.text}")
except Exception as e:
    print(f"Request failed: {e}")
