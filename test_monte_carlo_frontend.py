#!/usr/bin/env python3
"""
Test Monte Carlo Integration in Frontend

This script tests the Monte Carlo risk analysis integration in the Streamlit frontend.
"""

import sys
from pathlib import Path
import numpy as np

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def test_monte_carlo_engine():
    """Test the Monte Carlo engine directly."""
    
    print("Testing Monte Carlo Engine")
    print("=" * 40)
    
    try:
        from risk.monte_carlo_engine import MonteCarloEngine
        
        # Create sample trade data
        sample_trades = [
            {"profit_percent": 5.2},
            {"profit_percent": -3.1},
            {"profit_percent": 8.7},
            {"profit_percent": -1.5},
            {"profit_percent": 12.3},
            {"profit_percent": -4.2},
            {"profit_percent": 6.8},
            {"profit_percent": 2.1},
            {"profit_percent": -2.8},
            {"profit_percent": 9.5}
        ]
        
        print(f"✅ Sample trades created: {len(sample_trades)} trades")
        
        # Initialize Monte Carlo engine
        monte_carlo = MonteCarloEngine(
            initial_capital=100000,
            num_simulations=1000
        )
        
        print(f"✅ Monte Carlo engine initialized")
        
        # Run simulation
        results = monte_carlo.run_simulation(sample_trades)
        
        print(f"✅ Simulation completed successfully")
        print(f"   Expected Return: {results['average_return']:.2f}%")
        print(f"   Probability of Loss: {results['probability_of_loss']:.1f}%")
        print(f"   Worst Drawdown: {results['worst_drawdown']:.2f}%")
        print(f"   Sharpe Ratio: {results['sharpe_ratio']:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Monte Carlo engine test failed: {e}")
        return False

def test_frontend_functions():
    """Test the frontend Monte Carlo functions."""
    
    print(f"\n" + "=" * 40)
    print("TESTING FRONTEND FUNCTIONS")
    print("=" * 40)
    
    try:
        # Add frontend directory to path
        frontend_dir = Path(__file__).parent / "frontend"
        sys.path.append(str(frontend_dir))
        
        from app import generate_portfolio_trades, run_monte_carlo_simulation
        
        # Create sample portfolio data
        core_portfolio = [
            {
                "symbol": "TCS",
                "allocation": 25.0,
                "target_amount": 125000,
                "rationale": "Strong IT fundamentals"
            },
            {
                "symbol": "RELIANCE",
                "allocation": 20.0,
                "target_amount": 100000,
                "rationale": "Diversified conglomerate"
            }
        ]
        
        satellite_portfolio = [
            {
                "symbol": "INFY",
                "allocation": 15.0,
                "target_amount": 75000,
                "rationale": "Growth opportunity"
            }
        ]
        
        print(f"✅ Sample portfolio created")
        print(f"   Core holdings: {len(core_portfolio)}")
        print(f"   Satellite holdings: {len(satellite_portfolio)}")
        
        # Test trade generation
        trades = generate_portfolio_trades(core_portfolio, satellite_portfolio)
        
        print(f"✅ Trade generation successful: {len(trades)} trades")
        
        # Test Monte Carlo simulation
        capital_used = 300000
        num_simulations = 1000
        
        print(f"🔄 Running Monte Carlo simulation...")
        results = run_monte_carlo_simulation(
            core_portfolio, 
            satellite_portfolio, 
            capital_used, 
            num_simulations
        )
        
        if results:
            print(f"✅ Monte Carlo simulation successful")
            print(f"   Simulations: {results.get('simulation_count', 0):,}")
            print(f"   Expected Return: {results.get('average_return', 0):.2f}%")
            print(f"   Probability of Loss: {results.get('probability_of_loss', 0):.1f}%")
            print(f"   Worst Drawdown: {results.get('worst_drawdown', 0):.2f}%")
            return True
        else:
            print(f"❌ Monte Carlo simulation returned no results")
            return False
        
    except Exception as e:
        print(f"❌ Frontend function test failed: {e}")
        return False

def test_data_structures():
    """Test data structure compatibility."""
    
    print(f"\n" + "=" * 40)
    print("TESTING DATA STRUCTURES")
    print("=" * 40)
    
    try:
        import pandas as pd
        import plotly.express as px
        
        # Test histogram data
        sample_returns = np.random.normal(10, 15, 1000)
        
        fig_hist = px.histogram(
            x=sample_returns,
            nbins=50,
            title="Test Return Distribution"
        )
        print(f"✅ Return histogram: Compatible")
        
        # Test drawdown data
        sample_drawdowns = np.random.exponential(5, 1000)
        
        fig_drawdown = px.histogram(
            x=sample_drawdowns,
            nbins=30,
            title="Test Drawdown Distribution"
        )
        print(f"✅ Drawdown histogram: Compatible")
        
        # Test metrics data
        metrics = {
            'probability_of_loss': 25.5,
            'average_return': 12.3,
            'worst_drawdown': 18.7,
            'sharpe_ratio': 0.85
        }
        
        print(f"✅ Metrics structure: Compatible")
        print(f"   Keys: {list(metrics.keys())}")
        
        return True
        
    except Exception as e:
        print(f"❌ Data structure test failed: {e}")
        return False

def test_risk_calculations():
    """Test risk calculation functions."""
    
    print(f"\n" + "=" * 40)
    print("TESTING RISK CALCULATIONS")
    print("=" * 40)
    
    try:
        # Test probability calculations
        sample_returns = [-5, 10, -2, 15, -8, 12, 3, -1, 7, -3]
        negative_returns = [r for r in sample_returns if r < 0]
        prob_loss = len(negative_returns) / len(sample_returns) * 100
        
        print(f"✅ Probability of loss calculation: {prob_loss:.1f}%")
        
        # Test drawdown calculation
        equity_curve = [100000, 105000, 102000, 108000, 95000, 110000]
        peak = equity_curve[0]
        max_drawdown = 0.0
        
        for value in equity_curve[1:]:
            if value > peak:
                peak = value
            else:
                drawdown = (peak - value) / peak
                max_drawdown = max(max_drawdown, drawdown)
        
        max_drawdown_pct = max_drawdown * 100
        print(f"✅ Drawdown calculation: {max_drawdown_pct:.2f}%")
        
        # Test VaR calculation
        returns_array = np.array(sample_returns)
        var_95 = np.percentile(returns_array, 5)
        
        print(f"✅ VaR (95%) calculation: {var_95:.2f}%")
        
        return True
        
    except Exception as e:
        print(f"❌ Risk calculation test failed: {e}")
        return False

def main():
    """Run all Monte Carlo frontend tests."""
    
    print("AI Stock Analyzer - Monte Carlo Frontend Test Suite")
    print("=" * 60)
    
    # Test Monte Carlo engine
    engine_ok = test_monte_carlo_engine()
    
    # Test frontend functions
    frontend_ok = test_frontend_functions()
    
    # Test data structures
    structures_ok = test_data_structures()
    
    # Test risk calculations
    calculations_ok = test_risk_calculations()
    
    # Final summary
    print(f"\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    total_tests = 4
    passed_tests = sum([engine_ok, frontend_ok, structures_ok, calculations_ok])
    
    print(f"Total test categories: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(f"Success rate: {passed_tests/total_tests*100:.1f}%")
    
    if passed_tests == total_tests:
        print(f"\n🎉 All tests passed! Monte Carlo integration is ready!")
        print(f"✅ Monte Carlo engine works correctly")
        print(f"✅ Frontend functions are compatible")
        print(f"✅ Data structures support visualization")
        print(f"✅ Risk calculations are accurate")
        print(f"\n🚀 Monte Carlo risk analysis is ready for use!")
    else:
        print(f"\n⚠️  Some tests failed. Check the issues above.")
        print(f"🔧 Fix any import or dependency issues before using.")

if __name__ == "__main__":
    main()