#!/usr/bin/env python3
"""
Test Frontend API Connection

Simple test to verify the frontend can connect to the API endpoints.
"""

import requests
import json

# API Configuration
API_BASE_URL = "http://localhost:8000"

def test_api_endpoints():
    """Test all API endpoints used by the frontend."""
    
    print("Testing Frontend API Connections")
    print("=" * 50)
    
    endpoints = [
        {
            "name": "API Root",
            "url": f"{API_BASE_URL}/",
            "method": "GET"
        },
        {
            "name": "Health Check",
            "url": f"{API_BASE_URL}/health",
            "method": "GET"
        },
        {
            "name": "Market Regime",
            "url": f"{API_BASE_URL}/api/v1/market/regime",
            "method": "GET"
        },
        {
            "name": "Stock Scanner",
            "url": f"{API_BASE_URL}/api/v1/scanner/top-stocks?limit=5",
            "method": "GET"
        }
    ]
    
    results = []
    
    for endpoint in endpoints:
        print(f"\n🔍 Testing {endpoint['name']}...")
        
        try:
            if endpoint['method'] == 'GET':
                response = requests.get(endpoint['url'], timeout=10)
            
            if response.status_code == 200:
                print(f"   ✅ SUCCESS - Status: {response.status_code}")
                data = response.json()
                
                # Show sample data
                if endpoint['name'] == "Market Regime":
                    regime = data.get('regime', 'Unknown')
                    confidence = data.get('confidence', 0)
                    print(f"   📊 Regime: {regime}, Confidence: {confidence:.1%}")
                
                elif endpoint['name'] == "Stock Scanner":
                    count = data.get('count', 0)
                    print(f"   📈 Stocks found: {count}")
                    if data.get('top_stocks'):
                        top_stock = data['top_stocks'][0]
                        print(f"   🏆 Top stock: {top_stock['symbol']} (Score: {top_stock['score']})")
                
                results.append({"endpoint": endpoint['name'], "status": "SUCCESS"})
                
            else:
                print(f"   ❌ FAILED - Status: {response.status_code}")
                print(f"   Error: {response.text[:100]}...")
                results.append({"endpoint": endpoint['name'], "status": "FAILED"})
                
        except requests.exceptions.ConnectionError:
            print(f"   ❌ CONNECTION ERROR - API server not running")
            results.append({"endpoint": endpoint['name'], "status": "CONNECTION_ERROR"})
        except Exception as e:
            print(f"   ❌ ERROR - {str(e)}")
            results.append({"endpoint": endpoint['name'], "status": "ERROR"})
    
    # Summary
    print(f"\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    successful = len([r for r in results if r['status'] == 'SUCCESS'])
    total = len(results)
    
    print(f"Total endpoints tested: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {total - successful}")
    print(f"Success rate: {successful/total*100:.1f}%")
    
    if successful == total:
        print(f"\n✅ All API endpoints are working!")
        print(f"🚀 Frontend is ready to launch!")
    else:
        print(f"\n⚠️  Some endpoints failed. Check API server.")
    
    return results

def test_portfolio_advice_endpoint():
    """Test the portfolio advice endpoint with sample data."""
    
    print(f"\n" + "=" * 50)
    print("TESTING PORTFOLIO ADVICE ENDPOINT")
    print("=" * 50)
    
    # Sample portfolio data
    sample_request = {
        "capital": 500000,
        "portfolio": [
            {"symbol": "TCS", "quantity": 50, "avg_price": 3500.0},
            {"symbol": "INFY", "quantity": 30, "avg_price": 1500.0}
        ]
    }
    
    try:
        url = f"{API_BASE_URL}/api/v1/portfolio/advice"
        print(f"🔍 Testing Portfolio Advice API...")
        print(f"📊 Sample request: {json.dumps(sample_request, indent=2)}")
        
        response = requests.post(url, json=sample_request, timeout=30)
        
        if response.status_code == 200:
            print(f"✅ SUCCESS - Portfolio advice generated!")
            data = response.json()
            
            # Show key results
            if 'market_regime' in data:
                regime_info = data['market_regime']
                print(f"🌍 Market Regime: {regime_info.get('regime', 'Unknown')}")
            
            if 'core_portfolio' in data:
                core_count = len(data['core_portfolio'])
                print(f"🎯 Core recommendations: {core_count}")
            
            if 'satellite_portfolio' in data:
                satellite_count = len(data['satellite_portfolio'])
                print(f"🚀 Satellite recommendations: {satellite_count}")
            
            # Show trading actions
            buy_count = len(data.get('buy', []))
            hold_count = len(data.get('hold', []))
            sell_count = len(data.get('sell', []))
            
            print(f"📈 Trading actions: {buy_count} BUY, {hold_count} HOLD, {sell_count} SELL")
            
            return True
            
        else:
            print(f"❌ FAILED - Status: {response.status_code}")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ ERROR - {str(e)}")
        return False

def main():
    """Run all frontend connection tests."""
    
    print("AI Stock Analyzer - Frontend Connection Test")
    print("=" * 60)
    
    # Test basic endpoints
    results = test_api_endpoints()
    
    # Test portfolio advice if basic endpoints work
    successful_basic = len([r for r in results if r['status'] == 'SUCCESS'])
    if successful_basic >= 2:  # At least health and one other endpoint
        portfolio_success = test_portfolio_advice_endpoint()
    else:
        print(f"\n⚠️  Skipping portfolio advice test - basic endpoints failed")
        portfolio_success = False
    
    # Final recommendation
    print(f"\n" + "=" * 60)
    print("FRONTEND READINESS")
    print("=" * 60)
    
    if successful_basic >= 3 and portfolio_success:
        print(f"🎉 Frontend is ready to launch!")
        print(f"✅ All required API endpoints are working")
        print(f"🚀 Run: python run_frontend.py")
    elif successful_basic >= 2:
        print(f"⚠️  Frontend can launch with limited functionality")
        print(f"🔧 Some features may not work properly")
    else:
        print(f"❌ Frontend cannot launch - API server issues")
        print(f"🔧 Start API server: python -m uvicorn api.main:app --reload")

if __name__ == "__main__":
    main()