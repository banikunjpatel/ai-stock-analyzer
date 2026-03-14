#!/usr/bin/env python3
"""Quick test of mock API server."""

import requests
import json

API_BASE = "http://localhost:8000"

print("Testing Mock API Server")
print("=" * 60)

# Test health endpoint
try:
    response = requests.get(f"{API_BASE}/health", timeout=5)
    print(f"✅ Health check: {response.status_code}")
    print(f"   Response: {response.json()}")
except Exception as e:
    print(f"❌ Health check failed: {e}")

print()

# Test market regime endpoint
try:
    response = requests.get(f"{API_BASE}/api/v1/market/regime", timeout=5)
    print(f"✅ Market regime: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"❌ Market regime failed: {e}")

print()

# Test portfolio advice endpoint
try:
    data = {
        "capital": 500000,
        "portfolio": [
            {"symbol": "TCS", "quantity": 50, "avg_price": 3500.0}
        ]
    }
    response = requests.post(f"{API_BASE}/api/v1/portfolio/advice", json=data, timeout=5)
    print(f"✅ Portfolio advice: {response.status_code}")
    result = response.json()
    print(f"   Market regime: {result.get('market_regime', {}).get('regime')}")
    print(f"   Core portfolio items: {len(result.get('core_portfolio', []))}")
    print(f"   Satellite portfolio items: {len(result.get('satellite_portfolio', []))}")
except Exception as e:
    print(f"❌ Portfolio advice failed: {e}")

print()
print("=" * 60)
print("Mock API test complete!")
