#!/usr/bin/env python3
"""
Test script for the Market Regime Detection API endpoint.

This script tests the new GET /api/v1/market/regime endpoint to ensure
it correctly detects market regimes and returns proper responses.
"""

import requests
import json
from typing import Dict, Any
from datetime import datetime

# API configuration
BASE_URL = "http://localhost:8000"
REGIME_ENDPOINT = "/api/v1/market/regime"

def test_market_regime_detection():
    """Test the market regime detection endpoint."""
    
    print("Market Regime Detection API - Test")
    print("=" * 40)
    
    # Test cases with different parameters
    test_cases = [
        {
            "name": "Basic Regime Detection",
            "params": {},
            "description": "Default parameters"
        },
        {
            "name": "Short-term Analysis", 
            "params": {"lookback_days": 50},
            "description": "50-day lookback period"
        },
        {
            "name": "Long-term Analysis",
            "params": {"lookback_days": 500},
            "description": "500-day lookback period"
        },
        {
            "name": "Without Additional Metrics",
            "params": {"include_metrics": False},
            "description": "Basic regime info only"
        },
        {
            "name": "With Full Metrics",
            "params": {"lookback_days": 252, "include_metrics": True},
            "description": "Complete analysis with all metrics"
        }
    ]
    
    print("Testing market regime detection endpoint...")
    print()
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"{i}. {test_case['name']}")
        print(f"   Description: {test_case['description']}")
        
        try:
            # Make API request
            url = f"{BASE_URL}{REGIME_ENDPOINT}"
            response = requests.get(url, params=test_case["params"], timeout=15)
            
            if response.status_code == 200:
                regime_data = response.json()
                print(f"   ✅ SUCCESS")
                print(f"      Regime: {regime_data['regime']}")
                print(f"      Confidence: {regime_data['confidence']:.2%}")
                print(f"      Volatility: {regime_data['volatility']:.3f}")
                
                # Show additional metrics if available
                if regime_data.get('additional_metrics'):
                    metrics = regime_data['additional_metrics']
                    print(f"      Trend Strength: {metrics.get('trend_strength', 0):.2f}")
                    print(f"      Volatility Percentile: {metrics.get('volatility_percentile', 0):.1f}%")
                
                results.append({
                    "test": test_case['name'],
                    "success": True,
                    "regime": regime_data['regime'],
                    "confidence": regime_data['confidence']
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
    
    # Show regime consistency
    regimes = [r.get("regime") for r in results if r["success"] and "regime" in r]
    if regimes:
        print(f"\nRegime Detection Results:")
        regime_counts = {}
        for regime in regimes:
            regime_counts[regime] = regime_counts.get(regime, 0) + 1
        
        for regime, count in regime_counts.items():
            print(f"  {regime}: {count} detections")
        
        # Check consistency
        if len(set(regimes)) == 1:
            print(f"  ✅ Consistent regime detection: {regimes[0]}")
        else:
            print(f"  ⚠️  Mixed regime detections (may indicate market transition)")
    
    # Show failed tests
    failed_tests = [r for r in results if not r["success"]]
    if failed_tests:
        print(f"\nFailed tests:")
        for test in failed_tests:
            print(f"  - {test['test']}: {test['error']}")
    
    return results

def test_regime_response_format():
    """Test the response format and data types."""
    
    print("\n" + "=" * 40)
    print("RESPONSE FORMAT VALIDATION")
    print("=" * 40)
    
    try:
        url = f"{BASE_URL}{REGIME_ENDPOINT}"
        response = requests.get(url, params={"include_metrics": True}, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            print("✅ Response received successfully")
            print("\nValidating response format:")
            
            # Check required fields
            required_fields = ["regime", "confidence", "volatility", "timestamp"]
            for field in required_fields:
                if field in data:
                    print(f"  ✅ {field}: {type(data[field]).__name__} = {data[field]}")
                else:
                    print(f"  ❌ Missing required field: {field}")
            
            # Check regime values
            valid_regimes = ["BULL", "BEAR", "SIDEWAYS", "UNKNOWN"]
            if data.get("regime") in valid_regimes:
                print(f"  ✅ Valid regime value: {data['regime']}")
            else:
                print(f"  ❌ Invalid regime value: {data.get('regime')}")
            
            # Check confidence range
            confidence = data.get("confidence", -1)
            if 0 <= confidence <= 1:
                print(f"  ✅ Valid confidence range: {confidence:.2%}")
            else:
                print(f"  ❌ Invalid confidence range: {confidence}")
            
            # Check volatility
            volatility = data.get("volatility", -1)
            if volatility >= 0:
                print(f"  ✅ Valid volatility value: {volatility:.3f}")
            else:
                print(f"  ❌ Invalid volatility value: {volatility}")
            
            # Check additional metrics
            if "additional_metrics" in data and data["additional_metrics"]:
                print(f"  ✅ Additional metrics included:")
                metrics = data["additional_metrics"]
                for key, value in metrics.items():
                    print(f"     - {key}: {value}")
            
            print(f"\n📊 Sample Response:")
            print(json.dumps(data, indent=2))
            
        else:
            print(f"❌ Failed to get response: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Validation failed: {e}")

def demonstrate_regime_usage():
    """Demonstrate practical usage of the regime detection API."""
    
    print("\n" + "=" * 40)
    print("PRACTICAL USAGE DEMONSTRATION")
    print("=" * 40)
    
    try:
        url = f"{BASE_URL}{REGIME_ENDPOINT}"
        response = requests.get(url, params={"include_metrics": True})
        
        if response.status_code == 200:
            data = response.json()
            
            regime = data["regime"]
            confidence = data["confidence"]
            volatility = data["volatility"]
            
            print(f"🎯 Current Market Analysis:")
            print(f"   Regime: {regime}")
            print(f"   Confidence: {confidence:.1%}")
            print(f"   Volatility: {volatility:.3f}")
            
            # Provide trading insights based on regime
            print(f"\n💡 Trading Insights:")
            
            if regime == "BULL":
                if confidence > 0.7:
                    print(f"   • Strong bull market - consider growth strategies")
                    print(f"   • High confidence suggests sustained uptrend")
                else:
                    print(f"   • Weak bull signal - proceed with caution")
                
                if volatility > 0.03:
                    print(f"   • High volatility - use tight stop losses")
                else:
                    print(f"   • Low volatility - favorable for position building")
                    
            elif regime == "BEAR":
                print(f"   • Bear market detected - defensive positioning recommended")
                print(f"   • Consider cash allocation and quality stocks")
                if volatility > 0.03:
                    print(f"   • High volatility - expect continued turbulence")
                    
            elif regime == "SIDEWAYS":
                print(f"   • Sideways market - range trading opportunities")
                print(f"   • Stock picking and sector rotation strategies")
                
            else:
                print(f"   • Uncertain market conditions - wait for clearer signals")
            
            # Risk assessment
            print(f"\n⚠️  Risk Assessment:")
            if volatility > 0.04:
                print(f"   • Very high volatility - extreme caution advised")
            elif volatility > 0.03:
                print(f"   • High volatility - increased risk management needed")
            elif volatility < 0.015:
                print(f"   • Low volatility - favorable risk environment")
            else:
                print(f"   • Moderate volatility - normal market conditions")
            
            # Additional metrics insights
            if data.get("additional_metrics"):
                metrics = data["additional_metrics"]
                trend_strength = metrics.get("trend_strength", 0)
                
                print(f"\n📈 Trend Analysis:")
                if trend_strength > 0.7:
                    print(f"   • Strong trend (strength: {trend_strength:.2f})")
                elif trend_strength > 0.4:
                    print(f"   • Moderate trend (strength: {trend_strength:.2f})")
                else:
                    print(f"   • Weak trend (strength: {trend_strength:.2f})")
            
        else:
            print(f"❌ Could not get market data: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Demonstration failed: {e}")

def main():
    """Run all market regime detection tests."""
    
    print("Market Regime Detection API - Comprehensive Test Suite")
    print("=" * 60)
    
    # Test the endpoint functionality
    results = test_market_regime_detection()
    
    # Validate response format
    test_regime_response_format()
    
    # Demonstrate practical usage
    demonstrate_regime_usage()
    
    print(f"\n🎉 Market Regime Detection API testing completed!")
    
    # Final summary
    successful_tests = sum(1 for r in results if r["success"])
    if successful_tests == len(results):
        print("✅ All tests passed! The API is working correctly.")
    else:
        print(f"⚠️  {len(results) - successful_tests} tests failed. Check the API server.")

if __name__ == "__main__":
    main()