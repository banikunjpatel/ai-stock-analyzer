#!/usr/bin/env python3
"""
Example: Using the Market Regime Detection API

This example shows how to use the market regime detection endpoint
to get current market conditions and make trading decisions.
"""

import requests
import json

def get_market_regime():
    """Example of getting market regime detection."""
    
    # API endpoint
    url = "http://localhost:8000/api/v1/market/regime"
    
    try:
        print("🔍 Detecting Market Regime...")
        
        # Make API call with full metrics
        response = requests.get(url, params={
            "lookback_days": 252,  # 1 year analysis
            "include_metrics": True
        })
        
        if response.status_code == 200:
            regime_data = response.json()
            
            print("✅ Market regime detected!")
            print(f"Regime: {regime_data['regime']}")
            print(f"Confidence: {regime_data['confidence']:.1%}")
            print(f"Volatility: {regime_data['volatility']:.3f}")
            
            # Show additional metrics if available
            if regime_data.get('additional_metrics'):
                metrics = regime_data['additional_metrics']
                print(f"\nAdditional Metrics:")
                print(f"  Trend Strength: {metrics.get('trend_strength', 0):.2f}")
                print(f"  Volatility Percentile: {metrics.get('volatility_percentile', 0):.1f}%")
                print(f"  Market Momentum: {metrics.get('market_momentum', 0):.2f}")
            
            # Generate trading recommendation
            recommendation = generate_trading_recommendation(regime_data)
            print(f"\n💡 Trading Recommendation: {recommendation}")
            
            return regime_data
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def generate_trading_recommendation(regime_data):
    """Generate trading recommendation based on regime data."""
    
    regime = regime_data['regime']
    confidence = regime_data['confidence']
    volatility = regime_data['volatility']
    
    if regime == "BULL":
        if confidence > 0.7 and volatility < 0.025:
            return "AGGRESSIVE GROWTH - Strong bull market with low volatility"
        elif confidence > 0.5:
            return "MODERATE GROWTH - Bull market but watch volatility"
        else:
            return "CAUTIOUS GROWTH - Weak bull signals"
            
    elif regime == "BEAR":
        if confidence > 0.7:
            return "DEFENSIVE - Strong bear market, preserve capital"
        else:
            return "CAUTIOUS - Possible bear market, reduce risk"
            
    elif regime == "SIDEWAYS":
        return "RANGE TRADING - Sideways market, stock picking opportunities"
        
    else:
        return "WAIT - Unclear market conditions, stay in cash"

def compare_different_timeframes():
    """Compare regime detection across different timeframes."""
    
    print("\n" + "="*50)
    print("MULTI-TIMEFRAME ANALYSIS")
    print("="*50)
    
    timeframes = [
        {"days": 50, "name": "Short-term (2 months)"},
        {"days": 126, "name": "Medium-term (6 months)"},
        {"days": 252, "name": "Long-term (1 year)"}
    ]
    
    url = "http://localhost:8000/api/v1/market/regime"
    
    for tf in timeframes:
        try:
            response = requests.get(url, params={
                "lookback_days": tf["days"],
                "include_metrics": False
            })
            
            if response.status_code == 200:
                data = response.json()
                print(f"{tf['name']:20} | {data['regime']:8} | {data['confidence']:.1%} confidence")
            else:
                print(f"{tf['name']:20} | ERROR   | Failed to get data")
                
        except Exception as e:
            print(f"{tf['name']:20} | ERROR   | {e}")

def monitor_regime_changes():
    """Example of monitoring regime changes over time."""
    
    print("\n" + "="*50)
    print("REGIME MONITORING EXAMPLE")
    print("="*50)
    
    url = "http://localhost:8000/api/v1/market/regime"
    
    try:
        # Get current regime
        response = requests.get(url)
        
        if response.status_code == 200:
            current_regime = response.json()
            
            print("Current Market Status:")
            print(f"  Regime: {current_regime['regime']}")
            print(f"  Confidence: {current_regime['confidence']:.1%}")
            print(f"  Timestamp: {current_regime['timestamp']}")
            
            # In a real application, you would:
            # 1. Store this data in a database
            # 2. Compare with previous readings
            # 3. Alert on regime changes
            # 4. Adjust portfolio based on regime
            
            print("\n📊 Monitoring Recommendations:")
            print("  • Check regime every market day")
            print("  • Alert when confidence drops below 60%")
            print("  • Rebalance portfolio on regime changes")
            print("  • Track regime duration for trend analysis")
            
        else:
            print(f"❌ Failed to get regime data: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Monitoring failed: {e}")

def main():
    """Run the market regime detection examples."""
    
    print("Market Regime Detection API - Examples")
    print("="*50)
    
    # Basic regime detection
    regime_data = get_market_regime()
    
    if regime_data:
        # Multi-timeframe analysis
        compare_different_timeframes()
        
        # Monitoring example
        monitor_regime_changes()
        
        print(f"\n🎯 Market regime detection completed!")
        print(f"Current regime: {regime_data['regime']} ({regime_data['confidence']:.1%} confidence)")
    else:
        print("❌ Could not detect market regime. Check if API server is running.")

if __name__ == "__main__":
    main()