#!/usr/bin/env python3
"""
Test script for AI Stock Analyzer FastAPI backend.

This script tests the API endpoints to ensure they're working correctly.
"""

import requests
import json
import time
from typing import Dict, Any

# API base URL
BASE_URL = "http://localhost:8000"

def test_endpoint(endpoint: str, method: str = "GET", data: Dict[str, Any] = None) -> Dict[str, Any]:
    """Test a specific API endpoint."""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        else:
            raise ValueError(f"Unsupported method: {method}")
        
        return {
            "endpoint": endpoint,
            "method": method,
            "status_code": response.status_code,
            "success": response.status_code == 200,
            "response": response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text
        }
    
    except Exception as e:
        return {
            "endpoint": endpoint,
            "method": method,
            "success": False,
            "error": str(e)
        }

def main():
    """Run API tests."""
    print("AI Stock Analyzer API - Test Suite")
    print("=" * 50)
    
    # Test cases
    test_cases = [
        # Basic endpoints
        {"endpoint": "/", "method": "GET"},
        {"endpoint": "/health", "method": "GET"},
        
        # API info endpoints
        {"endpoint": "/api/v1/portfolio/", "method": "GET"},
        {"endpoint": "/api/v1/scanner/", "method": "GET"},
        {"endpoint": "/api/v1/market/", "method": "GET"},
        
        # Market endpoints
        {"endpoint": "/api/v1/market/regime", "method": "GET"},
        {"endpoint": "/api/v1/market/overview", "method": "GET"},
        
        # Scanner endpoints
        {"endpoint": "/api/v1/scanner/opportunities", "method": "GET"},
        {"endpoint": "/api/v1/scanner/status", "method": "GET"},
        
        # Portfolio endpoints (with sample data)
        {
            "endpoint": "/api/v1/portfolio/recommendations",
            "method": "POST",
            "data": {
                "total_capital": 500000,
                "core_allocation": 0.7,
                "satellite_allocation": 0.3,
                "risk_tolerance": "MEDIUM"
            }
        }
    ]
    
    results = []
    
    print("Testing API endpoints...")
    print()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"{i:2d}. Testing {test_case['method']} {test_case['endpoint']}")
        
        result = test_endpoint(
            test_case["endpoint"],
            test_case["method"],
            test_case.get("data")
        )
        
        if result["success"]:
            print(f"    ✅ SUCCESS (Status: {result['status_code']})")
        else:
            print(f"    ❌ FAILED")
            if "error" in result:
                print(f"       Error: {result['error']}")
            elif "status_code" in result:
                print(f"       Status: {result['status_code']}")
        
        results.append(result)
        time.sleep(0.5)  # Small delay between requests
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    successful = sum(1 for r in results if r["success"])
    total = len(results)
    
    print(f"Total tests: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {total - successful}")
    print(f"Success rate: {successful/total*100:.1f}%")
    
    # Show failed tests
    failed_tests = [r for r in results if not r["success"]]
    if failed_tests:
        print("\nFailed tests:")
        for test in failed_tests:
            print(f"  - {test['method']} {test['endpoint']}")
            if "error" in test:
                print(f"    Error: {test['error']}")
    
    # Show sample successful response
    successful_tests = [r for r in results if r["success"]]
    if successful_tests:
        print(f"\nSample successful response ({successful_tests[0]['endpoint']}):")
        response = successful_tests[0]["response"]
        if isinstance(response, dict):
            print(json.dumps(response, indent=2)[:500] + "..." if len(str(response)) > 500 else json.dumps(response, indent=2))
    
    print(f"\n🎉 API testing completed!")
    
    if successful == total:
        print("All tests passed! The API is working correctly.")
    else:
        print(f"Some tests failed. Check the API server and try again.")

if __name__ == "__main__":
    main()