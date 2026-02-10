import requests
import json
import time
import sys
from typing import Dict, Any

BASE_URL = "http://localhost:8000"
API_KEY = "test123"
HEADERS = {"api-key": API_KEY}

def print_result(name: str, passed: bool, details: str = ""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {name}")
    if details and not passed:
        print(f"   Details: {details}")

def test_health():
    try:
        response = requests.get(f"{BASE_URL}/health")
        data = response.json()
        passed = response.status_code == 200 and data["status"] == "healthy" and data["database_connected"] is True
        print_result("Health Check", passed, str(data))
        return passed
    except Exception as e:
        print_result("Health Check", False, str(e))
        return False

def test_metrics():
    try:
        response = requests.get(f"{BASE_URL}/metrics")
        passed = response.status_code == 200 and "port_api_requests_total" in response.text
        print_result("Metrics Endpoint", passed)
        return passed
    except Exception as e:
        print_result("Metrics Endpoint", False, str(e))
        return False

def test_list_ports():
    try:
        response = requests.get(f"{BASE_URL}/api/v0/ports", headers=HEADERS)
        data = response.json()
        passed = response.status_code == 200 and "data" in data and len(data["data"]) > 0
        print_result("List Ports", passed, f"Found {len(data.get('data', []))} ports")
        return data.get("data", [])[0]["port_id"] if passed and data["data"] else None
    except Exception as e:
        print_result("List Ports", False, str(e))
        return None

def test_port_details(port_id):
    if not port_id:
        print_result("Port Details", False, "Skipped - No port ID available")
        return False
        
    try:
        response = requests.get(f"{BASE_URL}/api/v0/ports/{port_id}", headers=HEADERS)
        data = response.json()
        # Check for extended fields that were added
        passed = response.status_code == 200 and "port_name" in data and "location" in data
        print_result("Port Details", passed)
        return passed
    except Exception as e:
        print_result("Port Details", False, str(e))
        return False

def test_search(query="India"):
    try:
        response = requests.get(f"{BASE_URL}/api/v0/ports/search/advanced?q={query}", headers=HEADERS)
        data = response.json()
        passed = response.status_code == 200 and isinstance(data, list)
        print_result(f"Search '{query}'", passed, f"Found {len(data)} results")
        return passed
    except Exception as e:
        print_result(f"Search '{query}'", False, str(e))
        return False

def test_statistics():
    try:
        response = requests.get(f"{BASE_URL}/api/v0/ports/data/statistics", headers=HEADERS)
        data = response.json()
        passed = response.status_code == 200 and "total_ports" in data
        print_result("Statistics", passed, f"Total ports: {data.get('total_ports')}")
        return passed
    except Exception as e:
        print_result("Statistics", False, str(e))
        return False

def test_logging():
    # Allow some time for logs to be written
    time.sleep(1)
    try:
        with open("logs/api.log", "r") as f:
            logs = f.readlines()
            # Check if recent logs exist (last 10 lines)
            recent_logs = logs[-10:] if len(logs) > 10 else logs
            passed = len(recent_logs) > 0 and "timestamp" in recent_logs[-1]
            print_result("Logging Verification", passed, "Log file exists and contains entries")
            return passed
    except Exception as e:
        print_result("Logging Verification", False, f"Could not read log file: {str(e)}")
        return False

def main():
    print("🚀 Starting API Tests...")
    print(f"Target: {BASE_URL}")
    print("-" * 50)
    
    # Wait for server to potentially start
    time.sleep(2)
    
    if not test_health():
        print("❌ Critical: Health check failed. Is the server running?")
        sys.exit(1)
        
    test_metrics()
    port_id = test_list_ports()
    test_port_details(port_id)
    test_search("India")
    test_statistics()
    test_logging()
    
    print("-" * 50)
    print("Tests Completed")

if __name__ == "__main__":
    main()
