"""
Test the new maritime API endpoints.
"""

import requests
import json

BASE_URL = "http://localhost:8000/api/v0"

# Get token
def get_token():
    response = requests.post(
        "http://localhost:8000/api/v0/token",
        data={"username": "admin", "password": "admin"}
    )
    return response.json()["access_token"]

def test_maritime_apis():
    token = get_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    print("Testing Maritime APIs...")
    print("=" * 50)
    
    # Test statistics
    print("\n1. Maritime Statistics:")
    response = requests.get(f"{BASE_URL}/maritime/statistics", headers=headers)
    print(f"Status: {response.status_code}")
    if response.ok:
        data = response.json()
        print(json.dumps(data, indent=2))
    
    # Test straits
    print("\n2. List Straits:")
    response = requests.get(f"{BASE_URL}/straits?limit=5", headers=headers)
    print(f"Status: {response.status_code}")
    if response.ok:
        data = response.json()
        print(f"Total straits returned: {len(data)}")
        if data:
            print(f"First strait: {data[0].get('name')}")
    
    # Test coastlines
    print("\n3. List Coastlines:")
    response = requests.get(f"{BASE_URL}/coastlines", headers=headers)
    print(f"Status: {response.status_code}")
    if response.ok:
        data = response.json()
        print(f"Total coastlines returned: {len(data)}")
    
    # Test maritime zones
    print("\n4. List Maritime Zones (EEZ):")
    response = requests.get(f"{BASE_URL}/maritime-zones?zone_type=eez&limit=5", headers=headers)
    print(f"Status: {response.status_code}")
    if response.ok:
        data = response.json()
        print(f"Total EEZ zones returned: {len(data)}")
        if data:
            print(f"First zone: {data[0].get('territory')}")
    
    print("\n" + "=" * 50)
    print("✓ Maritime API testing complete!")

if __name__ == "__main__":
    test_maritime_apis()
