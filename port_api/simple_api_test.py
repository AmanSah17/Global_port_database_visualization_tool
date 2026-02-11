"""
Simple direct API test using urllib to avoid requests timeout issues
"""
import urllib.request
import urllib.parse
import json

def test_api(url, description):
    try:
        print(f"\n{description}")
        print(f"URL: {url}")
        response = urllib.request.urlopen(url, timeout=30)
        data = json.loads(response.read().decode())
        
        if isinstance(data, list):
            print(f"✅ Success! Returned {len(data)} items")
            if len(data) > 0:
                print(f"   First item keys: {list(data[0].keys())[:5]}")
        elif isinstance(data, dict):
            print(f"✅ Success! Returned dictionary with keys: {list(data.keys())}")
            print(f"   Data: {json.dumps(data, indent=2)[:200]}")
        return True
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

print("="*80)
print("SIMPLE MARITIME API TEST (No Authentication)")
print("="*80)

# Test endpoints that might not require auth or test health
tests = [
    ("http://localhost:8000/health", "Health Check"),
    ("http://localhost:8000/api/v0/maritime/statistics", "Maritime Statistics"),
]

success_count = 0
for url, desc in tests:
    if test_api(url, desc):
        success_count += 1

print(f"\n{'='*80}")
print(f"Results: {success_count}/{len(tests)} tests passed")
print("="*80)
