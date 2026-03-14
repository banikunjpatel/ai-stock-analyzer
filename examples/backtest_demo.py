#!/usr/bin/env python3
"""
Backtesting Engine Demo

This script demonstrates the backtesting capabilities of the AI Stock Analyzer
with real examples and performance analysis.

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backtesting.backtest_engine import BacktestEngine

def demo_single_stock_backtest():
    """Demonstrate single stock backtesting."""
    
    print("🔍 SINGLE STOCK BACKTEST DEMO")
    print("=" * 60)
    
    # Initialize backtest engine
    engine = BacktestEngine(
        initial_capital=200000,  # 2 Lakh INR
        max_positions=1,         # Single position
        commission=0.001,        # 0.1% commission
        slippage=0.0005         # 0.05% slippage
    )
    
    # Backtest RELIANCE for 1 year
    print("Backtesting RELIANCE.NS (2023)...")
    
    results = engine.run_backtest(
        symbol='RELIANCE.NS',
        start_date='2023-01-01',
        end_date='2023-12-31'
    )
    
    if results.get('success'):
        engine.print_backtest_report(results)
    else:
        print(f"❌ Backtest failed: {results.get('error')}")

def demo_portfolio_backtest():
    """Demonstrate portfolio backtesting."""
    
    print("\n🔍 PORTFOLIO BACKTEST DEMO")
    print("=" * 60)
    
    # Initialize portfolio backtest engine
    engine = BacktestEngine(
        initial_capital=1000000,  # 10 Lakh INR
        max_positions=5,          # Up to 5 positions
        commission=0.001,         # 0.1% commission
        slippage=0.0005          # 0.05% slippage
    )
    
    # Top IT stocks portfolio
    it_stocks = [
        'TCS.NS',
        'INFY.NS',
        'HCLTECH.NS',
        'WIPRO.NS',
        'TECHM.NS'
    ]
    
    print(f"Backtesting IT Portfolio ({len(it_stocks)} stocks)...")
    
    results = engine.run_portfolio_backtest(
        symbols=it_stocks,
        start_date='2023-01-01',
        end_date='2023-12-31',
        rebalance_frequency=30  # Monthly rebalancing
    )
    
    if results.get('success'):
        print("\n📊 PORTFOLIO RESULTS")
        print("=" * 50)
        print(f"Portfolio Return: {results['portfolio_return']:.2%}")
        print(f"Total Trades: {results['total_trades']}")
        print(f"Win Rate: {results['win_rate']:.1%}")
        print(f"Max Drawdown: {results['max_drawdown']:.2%}")
        
        # Symbol performance
        if results.get('symbol_stats'):
            print(f"\n📈 INDIVIDUAL STOCK PERFORMANCE:")
            print("-" * 50)
            for symbol, stats in results['symbol_stats'].items():
                symbol_short = symbol.replace('.NS', '')
                print(f"{symbol_short}: {stats['trades']} trades, "
                      f"₹{stats['profit']:,.0f} profit, "
                      f"{stats['win_rate']:.1%} win rate")
    else:
        print(f"❌ Portfolio backtest failed: {results.get('error')}")

def demo_strategy_comparison():
    """Compare different strategy parameters."""
    
    print("\n🔍 STRATEGY COMPARISON DEMO")
    print("=" * 60)
    
    symbol = 'HDFCBANK.NS'
    
    # Test different position limits
    strategies = [
        {'name': 'Conservative', 'max_positions': 1, 'commission': 0.001},
        {'name': 'Moderate', 'max_positions': 3, 'commission': 0.001},
        {'name': 'Aggressive', 'max_positions': 5, 'commission': 0.001},
        {'name': 'High Commission', 'max_positions': 3, 'commission': 0.005}  # 0.5%
    ]
    
    print(f"Comparing strategies for {symbol.replace('.NS', '')}...")
    print("-" * 60)
    print(f"{'Strategy':<15} {'Return':<8} {'Trades':<8} {'Win Rate':<10} {'Drawdown':<10}")
    print("-" * 60)
    
    for strategy in strategies:
        engine = BacktestEngine(
            initial_capital=500000,
            max_positions=strategy['max_positions'],
            commission=strategy['commission'],
            slippage=0.0005
        )
        
        results = engine.run_backtest(
            symbol=symbol,
            start_date='2023-01-01',
            end_date='2023-12-31'
        )
        
        if results.get('success'):
            print(f"{strategy['name']:<15} "
                  f"{results['total_return']:<7.1%} "
                  f"{results['total_trades']:<8} "
                  f"{results['win_rate']:<9.1%} "
                  f"{results['max_drawdown']:<9.1%}")

def main():
    """Run all backtest demos."""
    
    print("🚀 AI STOCK ANALYZER - BACKTESTING ENGINE DEMO")
    print("=" * 80)
    
    try:
        # Run demos
        demo_single_stock_backtest()
        demo_portfolio_backtest()
        demo_strategy_comparison()
        
        print("\n" + "=" * 80)
        print("✅ DEMO COMPLETED SUCCESSFULLY!")
        print("The Backtesting Engine provides comprehensive historical")
        print("performance analysis for AI trading strategies.")
        print("=" * 80)
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")

if __name__ == "__main__":
    main()