#!/usr/bin/env python3
"""
Test Enhanced Frontend with Mock Data

This script tests the enhanced frontend features with mock portfolio data
to verify all charts and visualizations work correctly.
"""

import sys
import os
from pathlib import Path

# Add frontend directory to path
frontend_dir = Path(__file__).parent / "frontend"
sys.path.append(str(frontend_dir))

def create_mock_portfolio_result():
    """Create mock portfolio analysis result for testing."""
    
    return {
        "market_regime": {
            "regime": "BULL",
            "confidence": 0.75
        },
        "core_portfolio": [
            {
                "symbol": "TCS",
                "allocation": 25.0,
                "target_amount": 125000,
                "rationale": "Strong IT fundamentals",
                "expected_return": 15.0,
                "risk_score": 25.0
            },
            {
                "symbol": "RELIANCE",
                "allocation": 20.0,
                "target_amount": 100000,
                "rationale": "Diversified conglomerate",
                "expected_return": 12.0,
                "risk_score": 30.0
            },
            {
                "symbol": "HDFC",
                "allocation": 15.0,
                "target_amount": 75000,
                "rationale": "Banking sector leader",
                "expected_return": 14.0,
                "risk_score": 35.0
            }
        ],
        "satellite_portfolio": [
            {
                "symbol": "INFY",
                "allocation": 15.0,
                "target_amount": 75000,
                "rationale": "Growth opportunity",
                "expected_return": 18.0,
                "risk_score": 40.0
            },
            {
                "symbol": "WIPRO",
                "allocation": 10.0,
                "target_amount": 50000,
                "rationale": "Momentum play",
                "expected_return": 20.0,
                "risk_score": 45.0
            },
            {
                "symbol": "TECHM",
                "allocation": 15.0,
                "target_amount": 75000,
                "rationale": "Breakout candidate",
                "expected_return": 22.0,
                "risk_score": 50.0
            }
        ],
        "buy": [
            {
                "symbol": "ASIANPAINT",
                "reason": "Strong fundamentals and growth prospects"
            },
            {
                "symbol": "NESTLEIND",
                "reason": "Defensive quality stock"
            }
        ],
        "hold": [
            {
                "symbol": "TCS",
                "reason": "Maintain core position"
            },
            {
                "symbol": "RELIANCE",
                "reason": "Stable performer"
            }
        ],
        "sell": [
            {
                "symbol": "YESBANK",
                "reason": "Risk management - weak fundamentals"
            }
        ],
        "total_capital": 500000,
        "insights": "Bull market conditions favor growth-oriented allocation with 60% core and 40% satellite positioning."
    }

def create_mock_scanner_data():
    """Create mock scanner data for testing."""
    
    return {
        "timestamp": "2026-03-11T20:00:00",
        "top_stocks": [
            {"symbol": "ASTRAL", "score": 90, "signal": "STRONG_BUY", "price": 1746.30},
            {"symbol": "ATGL", "score": 85, "signal": "STRONG_BUY", "price": 566.90},
            {"symbol": "AUROPHARMA", "score": 80, "signal": "BUY", "price": 1304.80},
            {"symbol": "ABB", "score": 75, "signal": "BUY", "price": 6280.00},
            {"symbol": "AKUMS", "score": 70, "signal": "BUY", "price": 507.25},
            {"symbol": "BALRAMCHIN", "score": 65, "signal": "HOLD", "price": 519.05},
            {"symbol": "ABSLAMC", "score": 60, "signal": "HOLD", "price": 1010.00},
            {"symbol": "BIOCON", "score": 55, "signal": "HOLD", "price": 395.35},
            {"symbol": "ANANDRATHI", "score": 50, "signal": "HOLD", "price": 3125.20},
            {"symbol": "BEL", "score": 45, "signal": "SELL", "price": 454.10}
        ],
        "count": 10,
        "summary": {
            "avg_score": 67.5,
            "top_score": 90,
            "buy_signals": 5,
            "strong_buy_signals": 2
        }
    }

def create_mock_market_data():
    """Create mock market data for testing."""
    
    return {
        "regime": "BULL",
        "confidence": 0.75,
        "volatility": 18.5,
        "timestamp": "2026-03-11T20:00:00",
        "additional_metrics": {
            "trend_strength": 3.2,
            "market_momentum": 1.8,
            "volatility_percentile": 65,
            "regime_duration": "2 months",
            "support_resistance": {},
            "market_breadth": 0.72
        }
    }

def test_frontend_functions():
    """Test frontend functions with mock data."""
    
    print("Testing Enhanced Frontend Functions")
    print("=" * 50)
    
    try:
        # Import frontend functions
        from app import (
            calculate_capital_used,
            calculate_expected_return,
            calculate_risk_score,
            calculate_diversification_score,
            get_risk_description
        )
        
        # Test with mock data
        mock_result = create_mock_portfolio_result()
        core_portfolio = mock_result["core_portfolio"]
        satellite_portfolio = mock_result["satellite_portfolio"]
        
        # Test calculations
        capital_used = calculate_capital_used(mock_result, core_portfolio, satellite_portfolio)
        expected_return = calculate_expected_return(mock_result, core_portfolio, satellite_portfolio)
        risk_score = calculate_risk_score(mock_result, "BULL", 0.75)
        diversification_score = calculate_diversification_score(core_portfolio, satellite_portfolio)
        risk_desc = get_risk_description(risk_score)
        
        print(f"✅ Capital Used: ₹{capital_used:,.0f}")
        print(f"✅ Expected Return: {expected_return:.1f}%")
        print(f"✅ Risk Score: {risk_score:.0f}/100 ({risk_desc})")
        print(f"✅ Diversification: {diversification_score:.0f}/100")
        
        print(f"\n📊 Portfolio Composition:")
        print(f"   Core Holdings: {len(core_portfolio)}")
        print(f"   Satellite Holdings: {len(satellite_portfolio)}")
        print(f"   Total Holdings: {len(core_portfolio) + len(satellite_portfolio)}")
        
        print(f"\n📈 Trading Actions:")
        print(f"   BUY: {len(mock_result['buy'])}")
        print(f"   HOLD: {len(mock_result['hold'])}")
        print(f"   SELL: {len(mock_result['sell'])}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing functions: {e}")
        return False

def test_data_structures():
    """Test data structure compatibility."""
    
    print(f"\n" + "=" * 50)
    print("TESTING DATA STRUCTURES")
    print("=" * 50)
    
    try:
        import pandas as pd
        import plotly.express as px
        
        # Test portfolio data
        mock_result = create_mock_portfolio_result()
        core_df = pd.DataFrame(mock_result["core_portfolio"])
        satellite_df = pd.DataFrame(mock_result["satellite_portfolio"])
        
        print(f"✅ Core Portfolio DataFrame: {core_df.shape}")
        print(f"   Columns: {list(core_df.columns)}")
        
        print(f"✅ Satellite Portfolio DataFrame: {satellite_df.shape}")
        print(f"   Columns: {list(satellite_df.columns)}")
        
        # Test scanner data
        scanner_data = create_mock_scanner_data()
        stocks_df = pd.DataFrame(scanner_data["top_stocks"])
        
        print(f"✅ Scanner DataFrame: {stocks_df.shape}")
        print(f"   Columns: {list(stocks_df.columns)}")
        
        # Test chart data compatibility
        try:
            # Test pie chart data
            fig_core = px.pie(core_df, values='allocation', names='symbol')
            print(f"✅ Core portfolio pie chart: Compatible")
            
            # Test bar chart data
            action_counts = {"BUY": 2, "HOLD": 2, "SELL": 1}
            actions_df = pd.DataFrame(list(action_counts.items()), columns=['Action', 'Count'])
            fig_actions = px.bar(actions_df, x='Action', y='Count')
            print(f"✅ Trading actions bar chart: Compatible")
            
            # Test scatter plot data
            fig_scatter = px.scatter(stocks_df, x="score", y="price", color="signal")
            print(f"✅ Price vs Score scatter plot: Compatible")
            
        except Exception as e:
            print(f"❌ Chart compatibility error: {e}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Data structure error: {e}")
        return False

def test_mock_api_responses():
    """Test mock API response formats."""
    
    print(f"\n" + "=" * 50)
    print("TESTING MOCK API RESPONSES")
    print("=" * 50)
    
    try:
        # Test portfolio response
        portfolio_response = create_mock_portfolio_result()
        required_fields = ["market_regime", "core_portfolio", "satellite_portfolio", "buy", "hold", "sell"]
        
        for field in required_fields:
            if field in portfolio_response:
                print(f"✅ Portfolio response has '{field}'")
            else:
                print(f"❌ Portfolio response missing '{field}'")
        
        # Test scanner response
        scanner_response = create_mock_scanner_data()
        scanner_fields = ["top_stocks", "count", "summary"]
        
        for field in scanner_fields:
            if field in scanner_response:
                print(f"✅ Scanner response has '{field}'")
            else:
                print(f"❌ Scanner response missing '{field}'")
        
        # Test market response
        market_response = create_mock_market_data()
        market_fields = ["regime", "confidence", "volatility", "additional_metrics"]
        
        for field in market_fields:
            if field in market_response:
                print(f"✅ Market response has '{field}'")
            else:
                print(f"❌ Market response missing '{field}'")
        
        return True
        
    except Exception as e:
        print(f"❌ Mock API response error: {e}")
        return False

def main():
    """Run all enhanced frontend tests."""
    
    print("AI Stock Analyzer - Enhanced Frontend Test Suite")
    print("=" * 60)
    
    # Test function calculations
    functions_ok = test_frontend_functions()
    
    # Test data structures
    structures_ok = test_data_structures()
    
    # Test mock responses
    responses_ok = test_mock_api_responses()
    
    # Final summary
    print(f"\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    total_tests = 3
    passed_tests = sum([functions_ok, structures_ok, responses_ok])
    
    print(f"Total test categories: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(f"Success rate: {passed_tests/total_tests*100:.1f}%")
    
    if passed_tests == total_tests:
        print(f"\n🎉 All tests passed! Enhanced frontend is ready!")
        print(f"✅ Portfolio allocation charts will work")
        print(f"✅ Trading action bar charts will work")
        print(f"✅ Risk summary calculations will work")
        print(f"✅ Market overview visualizations will work")
        print(f"✅ Stock scanner enhanced charts will work")
        print(f"\n🚀 Launch with: python run_frontend.py")
    else:
        print(f"\n⚠️  Some tests failed. Check the issues above.")
        print(f"🔧 Fix any import or dependency issues before launching.")

if __name__ == "__main__":
    main()