
import os
import requests

BASE_URL = "http://127.0.0.1:8000"

username = os.environ["TEST_USERNAME"]
password = os.environ["TEST_PASSWORD"]

session = requests.Session()
session.auth = (username, password)

response = session.get(
    f"{BASE_URL}/api/credits",
    timeout=30
)

print("Credits endpoint:", response.status_code)

if response.status_code == 200:
    print("Authenticated access succeeded")

anonymous = requests.get(
    f"{BASE_URL}/api/credits",
    timeout=30
)

print("Anonymous access:", anonymous.status_code)

if anonymous.status_code == 401:
    print("Authentication protection verified")
