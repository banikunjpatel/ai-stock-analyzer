#!/usr/bin/env python3
"""
Example: Using the AI Portfolio Advice API

This example shows how to use the portfolio advice endpoint to get
AI-powered recommendations for an existing portfolio.
"""

import requests
import json

def get_portfolio_advice():
    """Example of getting AI portfolio advice."""
    
    # API endpoint
    url = "http://localhost:8000/api/v1/portfolio/advice"
    
    # Example portfolio - Indian stocks
    portfolio_request = {
        "capital": 1000000,  # 10 lakh total capital
        "portfolio": [
            {
                "symbol": "TCS",
                "quantity": 50,
                "avg_price": 3500
            },
            {
                "symbol": "INFY", 
                "quantity": 30,
                "avg_price": 1500
            },
            {
                "symbol": "RELIANCE",
                "quantity": 20,
                "avg_price": 2500
            },
            {
                "symbol": "HDFCBANK",
                "quantity": 25,
                "avg_price": 1600
            },
            {
                "symbol": "ICICIBANK",
                "quantity": 40,
                "avg_price": 1000
            }
        ]
    }
    
    try:
        print("🤖 Getting AI Portfolio Advice...")
        print(f"Portfolio: {len(portfolio_request['portfolio'])} stocks")
        print(f"Capital: ₹{portfolio_request['capital']:,}")
        
        # Make API call
        response = requests.post(url, json=portfolio_request)
        
        if response.status_code == 200:
            advice = response.json()
            
            print("\n✅ Advice received!")
            print(f"Market Regime: {advice['market_regime']}")
            
            # Show recommendations summary
            recs = advice['recommendations']
            print(f"\nRecommendations:")
            print(f"  📈 Buy: {len(recs['buy'])} positions")
            print(f"  ⏸️  Hold: {len(recs['hold'])} positions") 
            print(f"  📉 Sell: {len(recs['sell'])} positions")
            
            # Show new opportunities
            print(f"\nNew Opportunities:")
            print(f"  🏛️  Core: {len(advice['core_portfolio'])} stocks")
            print(f"  🛰️  Satellite: {len(advice['satellite_portfolio'])} stocks")
            
            # Show risk assessment
            risk = advice['risk_assessment']
            print(f"\nRisk Assessment: {risk['overall_risk']}")
            
            return advice
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def main():
    """Run the example."""
    advice = get_portfolio_advice()
    
    if advice:
        print("\n📊 Full response available in 'advice' variable")
        print("Use test_portfolio_advice.py for detailed output")

if __name__ == "__main__":
    main()