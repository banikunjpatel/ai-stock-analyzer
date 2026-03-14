#!/usr/bin/env python3
"""
Test script for RiskManager module.
Tests stop loss calculation, position sizing, and risk management functionality.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from risk.risk_manager import RiskManager
from data.market_data_loader import MarketDataLoader
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_risk_manager():
    """Test the RiskManager with real stock data."""
    
    print("=" * 60)
    print("TESTING RISK MANAGER")
    print("=" * 60)
    
    # Initialize components
    risk_manager = RiskManager()
    data_loader = MarketDataLoader()
    
    # Test symbols
    test_symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]
    total_capital = 100000  # 1 Lakh INR
    
    print(f"\nTesting with capital: ₹{total_capital:,}")
    print(f"Test symbols: {test_symbols}")
    
    results = []
    
    for symbol in test_symbols:
        print(f"\n{'-' * 40}")
        print(f"ANALYZING: {symbol}")
        print(f"{'-' * 40}")
        
        try:
            # Fetch stock data
            df = data_loader.get_stock_data(symbol, period="6mo")
            if df is None or len(df) < 50:
                print(f"❌ Insufficient data for {symbol}")
                continue
            
            current_price = df['Close'].iloc[-1]
            print(f"Current Price: ₹{current_price:.2f}")
            
            # Test stop loss calculation
            print("\n📊 STOP LOSS ANALYSIS:")
            stop_loss_result = risk_manager.calculate_stop_loss(symbol, df)
            
            if stop_loss_result.get('success'):
                stop_loss = stop_loss_result['stop_loss']
                method = stop_loss_result['method']
                risk_percent = stop_loss_result['risk_percent']
                
                print(f"Stop Loss: ₹{stop_loss:.2f} (Method: {method})")
                print(f"Risk per share: ₹{current_price - stop_loss:.2f}")
                print(f"Risk percentage: {risk_percent:.2f}%")
            else:
                print(f"❌ Stop loss calculation failed: {stop_loss_result.get('error')}")
                continue
            
            # Test position sizing
            print("\n💰 POSITION SIZING:")
            position_result = risk_manager.calculate_position_size(
                capital=total_capital,
                entry_price=current_price,
                stop_loss=stop_loss,
                max_risk_per_trade=0.02  # 2% risk
            )
            
            if position_result.get('success'):
                shares = position_result['shares']
                capital_required = position_result['capital_required']
                risk_amount = position_result['risk_amount']
                
                print(f"Recommended shares: {shares}")
                print(f"Capital required: ₹{capital_required:,.2f}")
                print(f"Risk amount: ₹{risk_amount:.2f}")
                print(f"Portfolio allocation: {(capital_required/total_capital)*100:.1f}%")
            else:
                print(f"❌ Position sizing failed: {position_result.get('error')}")
                continue
            
            # Test risk-reward ratio
            print("\n📈 RISK-REWARD ANALYSIS:")
            target_price = current_price * 1.10  # 10% target
            rr_result = risk_manager.calculate_risk_reward_ratio(
                entry_price=current_price,
                stop_loss=stop_loss,
                target_price=target_price
            )
            
            if rr_result.get('success'):
                ratio = rr_result['risk_reward_ratio']
                potential_profit = rr_result['potential_profit']
                potential_loss = rr_result['potential_loss']
                
                print(f"Target Price: ₹{target_price:.2f}")
                print(f"Risk-Reward Ratio: 1:{ratio:.2f}")
                print(f"Potential Profit: ₹{potential_profit:.2f}")
                print(f"Potential Loss: ₹{potential_loss:.2f}")
                
                if ratio >= 2.0:
                    print("✅ Good risk-reward ratio (≥2:1)")
                else:
                    print("⚠️ Poor risk-reward ratio (<2:1)")
            
            # Store results for portfolio analysis
            results.append({
                'symbol': symbol,
                'current_price': current_price,
                'stop_loss': stop_loss,
                'shares': shares,
                'capital_required': capital_required,
                'risk_amount': risk_amount,
                'position_value': capital_required,  # Same as capital_required
                'risk_reward_ratio': ratio if rr_result.get('success') else 0,
                'valid': True  # Mark as valid for portfolio summary
            })
            
        except Exception as e:
            print(f"❌ Error analyzing {symbol}: {str(e)}")
            continue
    
    # Portfolio risk summary
    if results:
        print(f"\n{'=' * 60}")
        print("PORTFOLIO RISK SUMMARY")
        print(f"{'=' * 60}")
        
        portfolio_summary = risk_manager.get_portfolio_risk_summary(results)
        
        print(f"Total positions: {portfolio_summary['total_positions']}")
        print(f"Total capital allocated: ₹{portfolio_summary['total_capital_required']:,.2f}")
        print(f"Total risk amount: ₹{portfolio_summary['total_risk_amount']:,.2f}")
        print(f"Portfolio risk percentage: {portfolio_summary['portfolio_risk_percent']:.2f}%")
        print(f"Average risk per position: {portfolio_summary['average_risk_per_position']:.2f}%")
        
        # Calculate remaining capital
        total_capital = 100000
        remaining_capital = total_capital - portfolio_summary['total_capital_required']
        print(f"Remaining capital: ₹{remaining_capital:,.2f}")
        
        # Risk assessment
        portfolio_risk = portfolio_summary['portfolio_risk_percent']
        if portfolio_risk <= 5:
            print("✅ Conservative portfolio risk")
        elif portfolio_risk <= 10:
            print("⚠️ Moderate portfolio risk")
        else:
            print("🚨 High portfolio risk - consider reducing position sizes")
        
        # Individual position details
        print(f"\n📋 POSITION DETAILS:")
        print(f"{'Symbol':<12} {'Price':<8} {'Stop':<8} {'Shares':<6} {'Capital':<10} {'Risk':<8}")
        print("-" * 60)
        
        for result in results:
            print(f"{result['symbol']:<12} "
                  f"₹{result['current_price']:<7.2f} "
                  f"₹{result['stop_loss']:<7.2f} "
                  f"{result['shares']:<6} "
                  f"₹{result['capital_required']:<9,.0f} "
                  f"₹{result['risk_amount']:<7.0f}")
    
    print(f"\n{'=' * 60}")
    print("RISK MANAGER TEST COMPLETED")
    print(f"{'=' * 60}")

def test_edge_cases():
    """Test edge cases and error handling."""
    
    print(f"\n{'=' * 60}")
    print("TESTING EDGE CASES")
    print(f"{'=' * 60}")
    
    risk_manager = RiskManager()
    
    # Test with invalid capital
    print("\n🧪 Testing invalid capital...")
    result = risk_manager.calculate_position_size(
        capital=0,
        entry_price=100,
        stop_loss=95,
        max_risk_per_trade=0.02
    )
    print(f"Result: {result}")
    
    # Test with stop loss above entry price
    print("\n🧪 Testing invalid stop loss...")
    result = risk_manager.calculate_position_size(
        capital=10000,
        entry_price=100,
        stop_loss=105,  # Stop loss above entry
        max_risk_per_trade=0.02
    )
    print(f"Result: {result}")
    
    # Test with very high risk percentage
    print("\n🧪 Testing high risk percentage...")
    result = risk_manager.calculate_position_size(
        capital=10000,
        entry_price=100,
        stop_loss=50,  # 50% risk
        max_risk_per_trade=0.02
    )
    print(f"Result: {result}")

if __name__ == "__main__":
    test_risk_manager()
    test_edge_cases()