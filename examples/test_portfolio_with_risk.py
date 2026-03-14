#!/usr/bin/env python3
"""
Integration test showing Portfolio Allocation with Risk Management.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from portfolio.portfolio_allocation_engine import PortfolioAllocationEngine
from risk.risk_manager import RiskManager
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_portfolio_with_risk_management():
    """Test portfolio allocation with integrated risk management."""
    
    print("=" * 70)
    print("PORTFOLIO ALLOCATION WITH RISK MANAGEMENT")
    print("=" * 70)
    
    # Initialize components
    portfolio_engine = PortfolioAllocationEngine()
    risk_manager = RiskManager()
    
    # Test with smaller universe for faster execution
    test_symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]
    total_capital = 500000  # 5 Lakh INR
    
    print(f"\nTesting with capital: ₹{total_capital:,}")
    print(f"Test symbols: {test_symbols}")
    
    # Run portfolio allocation
    allocation_result = portfolio_engine.allocate_capital(
        capital=total_capital,
        symbols=test_symbols
    )
    
    if not allocation_result:
        print("❌ Portfolio allocation failed")
        return
    
    print(f"\n📊 PORTFOLIO ALLOCATION RESULTS:")
    print(f"Core Portfolio: {len(allocation_result['core_portfolio'])} stocks")
    print(f"Satellite Portfolio: {len(allocation_result['satellite_portfolio'])} stocks")
    
    # Apply risk management to core portfolio
    print(f"\n🛡️ APPLYING RISK MANAGEMENT TO CORE PORTFOLIO:")
    print("-" * 50)
    
    core_positions = []
    core_capital = allocation_result['core_capital']
    
    for stock in allocation_result['core_portfolio']:
        symbol = stock['symbol']
        score = stock['score']
        
        print(f"\n📈 {symbol} (Score: {score:.1f})")
        
        # Calculate position with risk management
        position = risk_manager.calculate_position_size(
            symbol=symbol,
            capital=core_capital / len(allocation_result['core_portfolio']),  # Equal weight
            max_risk_per_trade=0.015  # 1.5% risk per position
        )
        
        if position.get('success'):
            core_positions.append(position)
            
            print(f"  Entry: ₹{position['entry']:.2f}")
            print(f"  Stop Loss: ₹{position['stop_loss']:.2f}")
            print(f"  Shares: {position['shares']}")
            print(f"  Capital: ₹{position['capital_required']:,.0f}")
            print(f"  Risk: ₹{position['risk_amount']:.0f} ({position['risk_percent']:.2f}%)")
        else:
            print(f"  ❌ Risk calculation failed: {position.get('error')}")
    
    # Portfolio risk summary
    if core_positions:
        print(f"\n📋 CORE PORTFOLIO RISK SUMMARY:")
        print("-" * 40)
        
        portfolio_summary = risk_manager.get_portfolio_risk_summary(core_positions)
        
        total_allocated = portfolio_summary['total_capital_required']
        total_risk = portfolio_summary['total_risk_amount']
        
        print(f"Positions: {portfolio_summary['total_positions']}")
        print(f"Capital allocated: ₹{total_allocated:,.0f}")
        print(f"Total risk amount: ₹{total_risk:,.0f}")
        print(f"Portfolio risk: {portfolio_summary['portfolio_risk_percent']:.2f}%")
        print(f"Avg risk per position: {portfolio_summary['average_risk_per_position']:.2f}%")
        
        # Risk assessment
        portfolio_risk = portfolio_summary['portfolio_risk_percent']
        if portfolio_risk <= 3:
            print("✅ Conservative risk profile")
        elif portfolio_risk <= 6:
            print("⚠️ Moderate risk profile")
        else:
            print("🚨 Aggressive risk profile")
    
    print(f"\n{'=' * 70}")
    print("INTEGRATION TEST COMPLETED")
    print(f"{'=' * 70}")

if __name__ == "__main__":
    test_portfolio_with_risk_management()