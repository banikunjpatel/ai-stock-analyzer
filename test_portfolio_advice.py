#!/usr/bin/env python3
"""
Test script for the AI Portfolio Advice API endpoint.

This script demonstrates how to use the new /api/v1/portfolio/advice endpoint
to get AI-powered portfolio advice based on existing holdings.
"""

import requests
import json
from typing import Dict, Any

# API configuration
BASE_URL = "http://localhost:8000"
ADVICE_ENDPOINT = "/api/v1/portfolio/advice"

def test_portfolio_advice():
    """Test the portfolio advice endpoint with sample data."""
    
    print("AI Portfolio Advice API - Test")
    print("=" * 40)
    
    # Sample portfolio data
    sample_request = {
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
            }
        ]
    }
    
    # Calculate portfolio value
    portfolio_value = sum(
        holding["quantity"] * holding["avg_price"] 
        for holding in sample_request["portfolio"]
    )
    
    print(f"Sample Portfolio:")
    print(f"  Total Capital: ₹{sample_request['capital']:,}")
    print(f"  Portfolio Value: ₹{portfolio_value:,}")
    print(f"  Available Cash: ₹{sample_request['capital'] - portfolio_value:,}")
    print(f"  Portfolio Utilization: {portfolio_value/sample_request['capital']:.1%}")
    print()
    
    print("Holdings:")
    for holding in sample_request["portfolio"]:
        value = holding["quantity"] * holding["avg_price"]
        weight = value / portfolio_value * 100
        print(f"  {holding['symbol']:10} | {holding['quantity']:3} shares @ ₹{holding['avg_price']:,} | ₹{value:,} ({weight:.1f}%)")
    
    print("\n" + "=" * 40)
    print("Sending request to API...")
    
    try:
        # Make API request
        url = f"{BASE_URL}{ADVICE_ENDPOINT}"
        response = requests.post(url, json=sample_request, timeout=30)
        
        if response.status_code == 200:
            advice = response.json()
            print_portfolio_advice(advice)
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Could not connect to API server")
        print("Make sure the server is running with: python run_api.py")
        
    except requests.exceptions.Timeout:
        print("❌ Timeout Error: Request took too long")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def print_portfolio_advice(advice: Dict[str, Any]):
    """Print the portfolio advice in a readable format."""
    
    print("✅ Portfolio Advice Generated Successfully!")
    print("=" * 50)
    
    # Market Analysis
    print(f"📊 MARKET ANALYSIS")
    print(f"   Market Regime: {advice['market_regime']}")
    
    # Portfolio Analysis
    portfolio_analysis = advice.get('portfolio_analysis', {})
    print(f"\n💼 CURRENT PORTFOLIO ANALYSIS")
    print(f"   Total Value: ₹{portfolio_analysis.get('total_value', 0):,.0f}")
    print(f"   Number of Positions: {portfolio_analysis.get('num_positions', 0)}")
    print(f"   Concentration Risk: {portfolio_analysis.get('concentration_risk', 0):.1%}")
    print(f"   Performance Outlook: {portfolio_analysis.get('performance_outlook', 'N/A')}")
    print(f"   Rebalancing Needed: {'Yes' if portfolio_analysis.get('rebalancing_needed') else 'No'}")
    
    # Position Recommendations
    recommendations = advice.get('recommendations', {})
    
    print(f"\n🎯 POSITION RECOMMENDATIONS")
    
    # Buy recommendations
    buy_recs = recommendations.get('buy', [])
    if buy_recs:
        print(f"   📈 BUY ({len(buy_recs)} positions):")
        for rec in buy_recs:
            print(f"      {rec['symbol']} - {rec['signal']} (Confidence: {rec['confidence']:.1%})")
            for reason in rec.get('reasoning', [])[:2]:  # Show first 2 reasons
                print(f"         • {reason}")
    
    # Hold recommendations
    hold_recs = recommendations.get('hold', [])
    if hold_recs:
        print(f"   ⏸️  HOLD ({len(hold_recs)} positions):")
        for rec in hold_recs[:3]:  # Show first 3
            print(f"      {rec['symbol']} - {rec['signal']} (Confidence: {rec['confidence']:.1%})")
    
    # Sell recommendations
    sell_recs = recommendations.get('sell', [])
    if sell_recs:
        print(f"   📉 SELL ({len(sell_recs)} positions):")
        for rec in sell_recs:
            print(f"      {rec['symbol']} - {rec['signal']} (Confidence: {rec['confidence']:.1%})")
            for reason in rec.get('reasoning', [])[:2]:  # Show first 2 reasons
                print(f"         • {reason}")
    
    # New Opportunities
    core_portfolio = advice.get('core_portfolio', [])
    satellite_portfolio = advice.get('satellite_portfolio', [])
    
    print(f"\n🏛️  NEW CORE OPPORTUNITIES ({len(core_portfolio)} found)")
    for i, opp in enumerate(core_portfolio[:3], 1):  # Show top 3
        score = opp.get('market_adjusted_score', opp.get('core_score', 0))
        print(f"   {i}. {opp.get('symbol', 'N/A')} - Score: {score:.1f}")
    
    print(f"\n🛰️  NEW SATELLITE OPPORTUNITIES ({len(satellite_portfolio)} found)")
    for i, opp in enumerate(satellite_portfolio[:3], 1):  # Show top 3
        score = opp.get('market_adjusted_score', opp.get('scanner_score', 0))
        print(f"   {i}. {opp.get('symbol', 'N/A')} - Score: {score:.1f}")
    
    # Risk Assessment
    risk_assessment = advice.get('risk_assessment', {})
    print(f"\n⚠️  RISK ASSESSMENT")
    print(f"   Overall Risk: {risk_assessment.get('overall_risk', 'N/A')}")
    print(f"   Concentration Risk: {risk_assessment.get('concentration_risk', 'N/A')}")
    print(f"   Market Risk: {risk_assessment.get('market_risk', 'N/A')}")
    
    risk_factors = risk_assessment.get('risk_factors', [])
    if risk_factors:
        print(f"   Risk Factors:")
        for factor in risk_factors[:3]:  # Show first 3
            print(f"      • {factor}")
    
    # Allocation Advice
    allocation_advice = advice.get('allocation_advice', {})
    print(f"\n💰 ALLOCATION ADVICE")
    print(f"   Portfolio Utilization: {allocation_advice.get('portfolio_utilization', 0):.1%}")
    print(f"   Available Cash: ₹{allocation_advice.get('available_cash', 0):,.0f}")
    print(f"   Investment Capacity: ₹{allocation_advice.get('investment_capacity', 0):,.0f}")
    
    # Investment priorities
    new_investments = allocation_advice.get('new_investment_priorities', {})
    priorities = new_investments.get('investment_priorities', [])
    if priorities:
        print(f"   Investment Priorities:")
        for priority in priorities[:3]:  # Show top 3
            print(f"      {priority['priority']}. {priority['symbol']} ({priority['type']}) - ₹{priority['suggested_allocation']:,.0f}")
    
    print(f"\n📅 Analysis Time: {advice['timestamp']}")
    print("=" * 50)

def main():
    """Run the portfolio advice test."""
    test_portfolio_advice()

if __name__ == "__main__":
    main()