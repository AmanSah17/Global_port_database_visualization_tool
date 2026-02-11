"""
Maritime Layer Debugging Script
Tests all maritime APIs and verifies data structure
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v0"

def test_endpoint(name, url):
    print(f"\n{'='*60}")
    print(f"Testing: {name}")
    print(f"URL: {url}")
    print(f"{'='*60}")
    
    try:
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Type: {type(data)}")
            print(f"Item Count: {len(data) if isinstance(data, list) else 'N/A'}")
            
            if isinstance(data, list) and len(data) > 0:
                first_item = data[0]
                print(f"\nFirst Item Keys: {list(first_item.keys())}")
                
                if 'geojson' in first_item:
                    geojson = first_item['geojson']
                    print(f"GeoJSON Type: {geojson.get('type')}")
                    if 'geometry' in geojson:
                        print(f"Geometry Type: {geojson['geometry'].get('type')}")
                        print(f"Has Coordinates: {bool(geojson['geometry'].get('coordinates'))}")
                    if 'properties' in geojson:
                        print(f"Properties Keys: {list(geojson['properties'].keys())[:10]}")
                else:
                    print("WARNING: No 'geojson' field in item!")
                    
                print(f"\nSample Item (truncated):")
                print(json.dumps(first_item, indent=2)[:500])
        else:
            print(f"ERROR: {response.text}")
            
    except Exception as e:
        print(f"EXCEPTION: {str(e)}")

# Test all maritime endpoints
print("MARITIME LAYER API DEBUGGING")
print("=" * 60)

test_endpoint("Maritime Statistics", f"{BASE_URL}/maritime-statistics")
test_endpoint("Straits (limit 2)", f"{BASE_URL}/straits?limit=2")
test_endpoint("Coastlines (limit 2)", f"{BASE_URL}/coastlines?limit=2")
test_endpoint("Territorial Sea", f"{BASE_URL}/maritime-zones?zone_type=12nm_territorial&limit=2")
test_endpoint("Contiguous Zone", f"{BASE_URL}/maritime-zones?zone_type=24nm_contiguous&limit=2")
test_endpoint("EEZ Zones", f"{BASE_URL}/maritime-zones?zone_type=eez&limit=2")
test_endpoint("FAO Fishing Areas", f"{BASE_URL}/maritime-zones?zone_type=fao_fishing&limit=2")

print("\n" + "="*60)
print("DEBUGGING COMPLETE")
print("="*60)
