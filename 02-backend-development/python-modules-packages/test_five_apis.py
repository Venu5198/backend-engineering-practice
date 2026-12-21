
import requests

for port in range(8000, 8005):
    base_url = f"http://127.0.0.1:{port}"

    print(f"\nTesting API on port {port}")

    health_response = requests.get(f"{base_url}/health")
    print("Health:", health_response.json())

    payload = {
        "a": 100,
        "b": 50,
        "operation": "add"
    }

    calculation_response = requests.post(
        f"{base_url}/calculate",
        json=payload
    )

    print("Calculation:", calculation_response.json())
