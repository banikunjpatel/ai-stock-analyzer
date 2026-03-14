#!/usr/bin/env python3
"""Test the real Flask API server."""

import requests
import json

API_BASE = "http://localhost:8000"

print("Testing Real AI API Server")
print("=" * 60)

# Test health endpoint
try:
    response = requests.get(f"{API_BASE}/health", timeout=10)
    print(f"✅ Health check: {response.status_code}")
    result = response.json()
    print(f"   Status: {result.get('health')}")
    print(f"   Modules loaded: {result.get('modules_loaded')}")
except Exception as e:
    print(f"❌ Health check failed: {e}")

print()

# Test market regime endpoint
try:
    response = requests.get(f"{API_BASE}/api/v1/market/regime", timeout=15)
    print(f"✅ Market regime: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"   Regime: {result.get('regime')}")
        print(f"   Confidence: {result.get('confidence'):.2%}")
        print(f"   Volatility: {result.get('volatility'):.2f}%")
    else:
        print(f"   Error: {response.text}")
except Exception as e:
    print(f"❌ Market regime failed: {e}")

print()

# Test portfolio advice endpoint
try:
    data = {
        "capital": 500000,
        "portfolio": [
            {"symbol": "TCS", "quantity": 50, "avg_price": 3500.0},
            {"symbol": "INFY", "quantity": 30, "avg_price": 1500.0}
        ]
    }
    response = requests.post(f"{API_BASE}/api/v1/portfolio/advice", json=data, timeout=30)
    print(f"✅ Portfolio advice: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"   Market regime: {result.get('market_regime', {}).get('regime')}")
        print(f"   Core portfolio items: {len(result.get('core_portfolio', []))}")
        print(f"   Satellite portfolio items: {len(result.get('satellite_portfolio', []))}")
        print(f"   Buy recommendations: {len(result.get('buy', []))}")
        print(f"   Hold recommendations: {len(result.get('hold', []))}")
        print(f"   Sell recommendations: {len(result.get('sell', []))}")
    else:
        print(f"   Error: {response.text}")
except Exception as e:
    print(f"❌ Portfolio advice failed: {e}")

print()
print("=" * 60)
print("Real API test complete!")