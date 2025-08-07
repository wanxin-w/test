import requests
import json

BASE_URL = "http://localhost:8080"

response = requests.get(f"{BASE_URL}/api/students")
students = response.json()
print(json.dumps(students, indent=2, ensure_ascii=False))