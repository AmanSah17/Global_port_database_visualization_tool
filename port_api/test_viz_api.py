import requests
import json

BASE_URL = "http://localhost:8000"

def test_api():
    print("1. Logging in...")
    try:
        # Use form data for OAuth2 login
        response = requests.post(
            f"{BASE_URL}/api/v0/token",
            data={"username": "admin", "password": "admin"}
        )
        
        if response.status_code != 200:
            print(f"Login failed: {response.status_code} - {response.text}")
            return
            
        token = response.json()["access_token"]
        print("Login successful. Token obtained.")
        
        headers = {"Authorization": f"Bearer {token}"}
        
        print("\n2. Testing /api/v0/ports/data/geometry...")
        response = requests.get(
            f"{BASE_URL}/api/v0/ports/data/geometry?limit=10",
            headers=headers
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"Success! Retrieved {len(data)} ports with geometry.")
            # print(json.dumps(data, indent=2))
        else:
            print(f"Failed: {response.status_code} - {response.text}")

        print("\n3. Testing /api/v0/ports (Paginated)...")
        response = requests.get(
            f"{BASE_URL}/api/v0/ports?page=1&page_size=5",
            headers=headers
        )
        if response.status_code == 200:
            print(f"Success! Total: {response.json()['pagination']['total']}")
        else:
            print(f"Failed: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_api()
