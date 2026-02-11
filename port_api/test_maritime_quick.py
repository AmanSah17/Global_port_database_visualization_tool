"""Quick test of all maritime APIs"""
import requests
import json

# Get auth token
print("Getting auth token...")
token_response = requests.post(
    'http://localhost:8000/api/v0/token',
    data={'username': 'admin', 'password': 'admin'},
    timeout=10
)
token = token_response.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

# Test statistics
print("\n=== Maritime Statistics ===")
stats = requests.get('http://localhost:8000/api/v0/maritime/statistics', headers=headers, timeout=10)
print(f"Status: {stats.status_code}")
if stats.ok:
    data = stats.json()
    print(json.dumps(data, indent=2))

# Test straits
print("\n=== Straits API ===")
straits = requests.get('http://localhost:8000/api/v0/straits?limit=5', headers=headers, timeout=10)
print(f"Status: {straits.status_code}")
if straits.ok:
    data = straits.json()
    print(f"Count: {len(data)}")
    if data:
        print(f"First strait: {data[0]['name']}")

# Test maritime zones
print("\n=== Maritime Zones API ===")
zones = requests.get('http://localhost:8000/api/v0/maritime-zones?limit=5', headers=headers, timeout=10)
print(f"Status: {zones.status_code}")
if zones.ok:
    data = zones.json()
    print(f"Count: {len(data)}")
    if data:
        print(f"First zone: {data[0]['zone_type']} - {data[0].get('territory', 'N/A')}")

print("\n✅ All APIs tested!")
