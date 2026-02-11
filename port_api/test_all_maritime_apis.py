"""
Comprehensive test for all maritime API endpoints
"""

import requests
import json
import sys

BASE_URL = "http://localhost:8000/api/v0"

def get_token():
    """Get JWT token"""
    try:
        response = requests.post(
            "http://localhost:8000/api/v0/token",
            data={"username": "admin", "password": "admin"},
            timeout=10
        )
        if response.ok:
            return response.json()["access_token"]
        else:
            print(f"❌ Failed to get token: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Token error: {e}")
        return None

def test_endpoint(name, url, headers):
    """Test a single endpoint"""
    try:
        response = requests.get(url, headers=headers, timeout=30)
        status = "✅" if response.ok else "❌"
        
        if response.ok:
            data = response.json()
            count = len(data) if isinstance(data, list) else 1
            print(f"{status} {name:40s} Status: {response.status_code} | Items: {count}")
            return True, count, data
        else:
            print(f"{status} {name:40s} Status: {response.status_code} | Error: {response.text[:100]}")
            return False, 0, None
    except Exception as e:
        print(f"❌ {name:40s} Exception: {str(e)[:100]}")
        return False, 0, None

def main():
    print("="*80)
    print("MARITIME API COMPREHENSIVE TEST")
    print("="*80)
    
    # Get authentication token
    print("\n1. Authentication")
    print("-"*80)
    token = get_token()
    if not token:
        print("\n❌ Cannot proceed without token!")
        sys.exit(1)
    print("✅ Token obtained successfully")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test all endpoints
    print("\n2. Testing Maritime Endpoints")
    print("-"*80)
    
    tests = [
        ("Straits (all)", f"{BASE_URL}/straits?limit=100"),
        ("Coastlines (all)", f"{BASE_URL}/coastlines"),
        ("Territorial Seas (12nm)", f"{BASE_URL}/maritime-zones?zone_type=12nm_territorial&limit=300"),
        ("Contiguous Zones (24nm)", f"{BASE_URL}/maritime-zones?zone_type=24nm_contiguous&limit=300"),
        ("EEZ Zones", f"{BASE_URL}/maritime-zones?zone_type=eez&limit=300"),
        ("FAO Fishing Areas", f"{BASE_URL}/maritime-zones?zone_type=fao_fishing&limit=400"),
        ("Maritime Statistics", f"{BASE_URL}/maritime/statistics"),
    ]
    
    results = {}
    total_features = 0
    
    for name, url in tests:
        success, count, data = test_endpoint(name, url, headers)
        results[name] = {"success": success, "count": count}
        if success and isinstance(data, list):
            total_features += count
    
    # Summary
    print("\n3. Test Summary")
    print("-"*80)
    passed = sum(1 for r in results.values() if r["success"])
    total = len(results)
    print(f"Tests Passed: {passed}/{total}")
    print(f"Total Features Retrieved: {total_features}")
    
    # Detailed statistics
    print("\n4. Feature Counts by Layer")
    print("-"*80)
    for name, result in results.items():
        if result["success"] and result["count"] > 0:
            print(f"  {name:40s}: {result['count']:4d} features")
    
    # Test specific features
    print("\n5. Sample Data Verification")
    print("-"*80)
    
    # Test getting a specific strait
    strait_url = f"{BASE_URL}/straits/Malacca_Strait"
    success, count, data = test_endpoint("Get Malacca Strait", strait_url, headers)
    if success and data:
        print(f"  Sample strait: {data.get('name', 'N/A')}")
    
    # Test getting India coastline
    coast_url = f"{BASE_URL}/coastlines/India"
    success, count, data = test_endpoint("Get India Coastline", coast_url, headers)
    if success and data:
        print(f"  Sample coastline: {data.get('country', 'N/A')}")
    
    print("\n" + "="*80)
    if passed == total:
        print("✅ ALL TESTS PASSED!")
    else:
        print(f"⚠️  {total - passed} test(s) failed")
    print("="*80)

if __name__ == "__main__":
    main()
