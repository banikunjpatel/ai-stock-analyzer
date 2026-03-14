#!/usr/bin/env python3
"""
Test script for the Stock Scanner API endpoint.

This script tests the new GET /api/v1/scanner/top-stocks endpoint to ensure
it correctly returns top stock scanner results.
"""

import requests
import json
from typing import Dict, Any
from datetime import datetime

# API configuration
BASE_URL = "http://localhost:8000"
SCANNER_ENDPOINT = "/api/v1/scanner/top-stocks"

def test_top_stocks_endpoint():
    """Test the top stocks scanner endpoint."""
    
    print("Stock Scanner API - Test")
    print("=" * 40)
    
    # Test cases with different parameters
    test_cases = [
        {
            "name": "Default Top 20 Stocks",
            "params": {},
            "description": "Default parameters (20 stocks)"
        },
        {
            "name": "Top 10 Stocks", 
            "params": {"limit": 10},
            "description": "Top 10 stocks only"
        },
        {
            "name": "Top 5 Stocks",
            "params": {"limit": 5},
            "description": "Top 5 stocks only"
        }
    ]
    
    print("Testing stock scanner endpoint...")
    print()
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"{i}. {test_case['name']}")
        print(f"   Description: {test_case['description']}")
        
        try:
            # Make API request
            url = f"{BASE_URL}{SCANNER_ENDPOINT}"
            response = requests.get(url, params=test_case["params"], timeout=60)
            
            if response.status_code == 200:
                scanner_data = response.json()
                print(f"   ✅ SUCCESS")
                print(f"      Stocks returned: {scanner_data['count']}")
                
                if scanner_data.get('top_stocks'):
                    top_stock = scanner_data['top_stocks'][0]
                    print(f"      Top stock: {top_stock['symbol']} (Score: {top_stock['score']:.1f})")
                    print(f"      Signal: {top_stock['signal']}")
                    print(f"      Price: ₹{top_stock['price']:.2f}")
                
                # Show summary if available
                if scanner_data.get('summary'):
                    summary = scanner_data['summary']
                    print(f"      Avg Score: {summary.get('avg_score', 0):.1f}")
                    print(f"      Buy Signals: {summary.get('buy_signals', 0)}")
                
                results.append({
                    "test": test_case['name'],
                    "success": True,
                    "count": scanner_data['count']
                })
                
            else:
                print(f"   ❌ FAILED (Status: {response.status_code})")
                print(f"      Error: {response.text}")
                results.append({
                    "test": test_case['name'],
                    "success": False,
                    "error": f"HTTP {response.status_code}"
                })
                
        except requests.exceptions.ConnectionError:
            print(f"   ❌ CONNECTION ERROR")
            print(f"      Could not connect to API server")
            results.append({
                "test": test_case['name'],
                "success": False,
                "error": "Connection failed"
            })
            
        except requests.exceptions.Timeout:
            print(f"   ❌ TIMEOUT ERROR")
            results.append({
                "test": test_case['name'],
                "success": False,
                "error": "Request timeout"
            })
            
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
            results.append({
                "test": test_case['name'],
                "success": False,
                "error": str(e)
            })
        
        print()
    
    # Print summary
    print("=" * 40)
    print("TEST SUMMARY")
    print("=" * 40)
    
    successful = sum(1 for r in results if r["success"])
    total = len(results)
    
    print(f"Total tests: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {total - successful}")
    print(f"Success rate: {successful/total*100:.1f}%")
    
    # Show failed tests
    failed_tests = [r for r in results if not r["success"]]
    if failed_tests:
        print(f"\nFailed tests:")
        for test in failed_tests:
            print(f"  - {test['test']}: {test['error']}")
    
    return results

def test_response_format():
    """Test the response format and data types."""
    
    print("\n" + "=" * 40)
    print("RESPONSE FORMAT VALIDATION")
    print("=" * 40)
    
    try:
        url = f"{BASE_URL}{SCANNER_ENDPOINT}"
        response = requests.get(url, params={"limit": 5}, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            print("✅ Response received successfully")
            print("\nValidating response format:")
            
            # Check required fields
            required_fields = ["timestamp", "top_stocks", "count", "summary"]
            for field in required_fields:
                if field in data:
                    print(f"  ✅ {field}: {type(data[field]).__name__}")
                else:
                    print(f"  ❌ Missing required field: {field}")
            
            # Check top_stocks structure
            if data.get("top_stocks") and len(data["top_stocks"]) > 0:
                stock = data["top_stocks"][0]
                stock_fields = ["symbol", "score", "signal", "price"]
                
                print(f"\n  Stock fields validation:")
                for field in stock_fields:
                    if field in stock:
                        print(f"    ✅ {field}: {type(stock[field]).__name__} = {stock[field]}")
                    else:
                        print(f"    ❌ Missing stock field: {field}")
            
            print(f"\n📊 Sample Response (first 2 stocks):")
            sample_data = {
                "timestamp": data.get("timestamp"),
                "count": data.get("count"),
                "top_stocks": data.get("top_stocks", [])[:2],
                "summary": data.get("summary")
            }
            print(json.dumps(sample_data, indent=2))
            
        else:
            print(f"❌ Failed to get response: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Validation failed: {e}")

def demonstrate_scanner_usage():
    """Demonstrate practical usage of the scanner API."""
    
    print("\n" + "=" * 40)
    print("PRACTICAL USAGE DEMONSTRATION")
    print("=" * 40)
    
    try:
        url = f"{BASE_URL}{SCANNER_ENDPOINT}"
        response = requests.get(url, params={"limit": 10})
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"🎯 Top Stock Opportunities:")
            print(f"   Total stocks: {data['count']}")
            
            if data.get("top_stocks"):
                print(f"\n📈 Top 5 Stocks:")
                print(f"{'Rank':<6} {'Symbol':<12} {'Score':<8} {'Signal':<12} {'Price':<12}")
                print("-" * 60)
                
                for i, stock in enumerate(data["top_stocks"][:5], 1):
                    print(
                        f"{i:<6} "
                        f"{stock['symbol']:<12} "
                        f"{stock['score']:<8.1f} "
                        f"{stock['signal']:<12} "
                        f"₹{stock['price']:<11,.2f}"
                    )
            
            # Show summary insights
            if data.get("summary"):
                summary = data["summary"]
                print(f"\n💡 Market Insights:")
                print(f"   Average Score: {summary.get('avg_score', 0):.1f}")
                print(f"   Top Score: {summary.get('top_score', 0):.1f}")
                print(f"   Buy Signals: {summary.get('buy_signals', 0)}")
                print(f"   Strong Buy Signals: {summary.get('strong_buy_signals', 0)}")
                
                # Provide trading insights
                buy_ratio = summary.get('buy_signals', 0) / data['count'] if data['count'] > 0 else 0
                
                print(f"\n⚠️  Trading Environment:")
                if buy_ratio > 0.6:
                    print(f"   • Strong bullish sentiment ({buy_ratio:.1%} buy signals)")
                    print(f"   • Good environment for momentum strategies")
                elif buy_ratio > 0.3:
                    print(f"   • Mixed sentiment ({buy_ratio:.1%} buy signals)")
                    print(f"   • Selective stock picking recommended")
                else:
                    print(f"   • Bearish sentiment ({buy_ratio:.1%} buy signals)")
                    print(f"   • Defensive positioning advised")
            
        else:
            print(f"❌ Could not get scanner data: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Demonstration failed: {e}")

def main():
    """Run all stock scanner API tests."""
    
    print("Stock Scanner API - Comprehensive Test Suite")
    print("=" * 60)
    
    # Test the endpoint functionality
    results = test_top_stocks_endpoint()
    
    # Validate response format
    test_response_format()
    
    # Demonstrate practical usage
    demonstrate_scanner_usage()
    
    print(f"\n🎉 Stock Scanner API testing completed!")
    
    # Final summary
    successful_tests = sum(1 for r in results if r["success"])
    if successful_tests == len(results):
        print("✅ All tests passed! The API is working correctly.")
    else:
        print(f"⚠️  {len(results) - successful_tests} tests failed. Check the API server.")

if __name__ == "__main__":
    main()