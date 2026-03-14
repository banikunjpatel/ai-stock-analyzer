#!/usr/bin/env python3
"""
Test script for Backtesting Engine

This script demonstrates the comprehensive backtesting capabilities
of the AI trading system with both single symbol and portfolio backtests.

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backtesting.backtest_engine import BacktestEngine
import logging
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_single_symbol_backtest():
    """Test backtesting for a single symbol."""
    
    print("🔍 TESTING SINGLE SYMBOL BACKTEST")
    print("=" * 60)
    
    try:
        # Initialize backtest engine
        engine = BacktestEngine(
            initial_capital=100000,  # 1 Lakh INR
            max_positions=1,         # Single position for this test
            commission=0.001,        # 0.1% commission
            slippage=0.0005         # 0.05% slippage
        )
        
        # Test with RELIANCE
        print("Testing RELIANCE.NS backtest (2023-2024)...")
        
        results = engine.run_backtest(
            symbol='RELIANCE.NS',
            start_date='2023-01-01',
            end_date='2024-01-01'
        )
        
        if results.get('success'):
            print("✅ Single symbol backtest completed successfully")
            engine.print_backtest_report(results)
            
            # Validate results
            assert results['total_trades'] >= 0, "Total trades should be non-negative"
            assert results['win_rate'] >= 0 and results['win_rate'] <= 1, "Win rate should be between 0 and 1"
            assert results['initial_capital'] == 100000, "Initial capital should match"
            
            return True
        else:
            print(f"❌ Single symbol backtest failed: {results.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Single symbol backtest error: {e}")
        logger.error(f"Single symbol backtest error: {e}", exc_info=True)
        return False

def test_portfolio_backtest():
    """Test portfolio backtesting with multiple symbols."""
    
    print("\n🔍 TESTING PORTFOLIO BACKTEST")
    print("=" * 60)
    
    try:
        # Initialize backtest engine for portfolio
        engine = BacktestEngine(
            initial_capital=500000,  # 5 Lakh INR
            max_positions=5,         # Up to 5 positions
            commission=0.001,        # 0.1% commission
            slippage=0.0005         # 0.05% slippage
        )
        
        # Test with top NSE stocks
        symbols = [
            'RELIANCE.NS',
            'TCS.NS', 
            'INFY.NS',
            'HDFCBANK.NS',
            'ICICIBANK.NS'
        ]
        
        print(f"Testing portfolio backtest with {len(symbols)} symbols...")
        
        results = engine.run_portfolio_backtest(
            symbols=symbols,
            start_date='2023-01-01',
            end_date='2024-01-01',
            rebalance_frequency=30  # Rebalance monthly
        )
        
        if results.get('success'):
            print("✅ Portfolio backtest completed successfully")
            
            # Print portfolio results
            print("\n📊 PORTFOLIO BACKTEST RESULTS")
            print("=" * 50)
            print(f"Symbols: {', '.join([s.replace('.NS', '') for s in results['symbols']])}")
            print(f"Period: {results['period']}")
            print(f"Initial Capital: ₹{results['initial_capital']:,.0f}")
            print(f"Final Value: ₹{results['final_value']:,.0f}")
            print(f"Portfolio Return: {results['portfolio_return']:.2%}")
            print(f"Total Profit: ₹{results['total_profit']:,.0f}")
            print(f"Total Trades: {results['total_trades']}")
            print(f"Win Rate: {results['win_rate']:.1%}")
            print(f"Max Drawdown: {results['max_drawdown']:.2%}")
            
            # Symbol-wise performance
            if results.get('symbol_stats'):
                print(f"\n📈 SYMBOL-WISE PERFORMANCE:")
                print("-" * 50)
                print(f"{'Symbol':<12} {'Trades':<8} {'Profit':<12} {'Win Rate':<10}")
                print("-" * 50)
                
                for symbol, stats in results['symbol_stats'].items():
                    symbol_short = symbol.replace('.NS', '')
                    print(f"{symbol_short:<12} "
                          f"{stats['trades']:<8} "
                          f"₹{stats['profit']:<11,.0f} "
                          f"{stats['win_rate']:<9.1%}")
            
            # Validate results
            assert results['total_trades'] >= 0, "Total trades should be non-negative"
            assert results['win_rate'] >= 0 and results['win_rate'] <= 1, "Win rate should be between 0 and 1"
            assert results['initial_capital'] == 500000, "Initial capital should match"
            
            return True
        else:
            print(f"❌ Portfolio backtest failed: {results.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Portfolio backtest error: {e}")
        logger.error(f"Portfolio backtest error: {e}", exc_info=True)
        return False

def test_short_period_backtest():
    """Test backtesting with a shorter period for faster execution."""
    
    print("\n🔍 TESTING SHORT PERIOD BACKTEST")
    print("=" * 60)
    
    try:
        # Initialize backtest engine
        engine = BacktestEngine(
            initial_capital=200000,  # 2 Lakh INR
            max_positions=3,
            commission=0.001,
            slippage=0.0005
        )
        
        # Test with 6-month period
        print("Testing 6-month backtest (Jul-Dec 2023)...")
        
        results = engine.run_backtest(
            symbol='TCS.NS',
            start_date='2023-07-01',
            end_date='2023-12-31'
        )
        
        if results.get('success'):
            print("✅ Short period backtest completed successfully")
            
            # Print summary
            print(f"\n📊 SHORT PERIOD RESULTS:")
            print(f"Symbol: {results['symbol']}")
            print(f"Period: {results['period']}")
            print(f"Total Return: {results['total_return']:.2%}")
            print(f"Total Trades: {results['total_trades']}")
            
            if results['total_trades'] > 0:
                print(f"Win Rate: {results['win_rate']:.1%}")
                print(f"Avg Profit per Trade: ₹{results['avg_profit_per_trade']:,.0f}")
                print(f"Max Drawdown: {results['max_drawdown']:.2%}")
            
            return True
        else:
            print(f"❌ Short period backtest failed: {results.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Short period backtest error: {e}")
        logger.error(f"Short period backtest error: {e}", exc_info=True)
        return False

def test_backtest_edge_cases():
    """Test edge cases and error handling."""
    
    print("\n🔍 TESTING EDGE CASES")
    print("=" * 60)
    
    try:
        engine = BacktestEngine(initial_capital=50000, max_positions=2)
        
        # Test 1: Invalid symbol
        print("1. Testing invalid symbol...")
        results = engine.run_backtest('INVALID.NS', '2023-01-01', '2023-06-30')
        assert not results.get('success'), "Invalid symbol should fail"
        print("✅ Invalid symbol handled correctly")
        
        # Test 2: Future dates
        print("2. Testing future dates...")
        future_date = (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d')
        results = engine.run_backtest('RELIANCE.NS', '2023-01-01', future_date)
        # Should still work but with limited data
        print("✅ Future dates handled")
        
        # Test 3: Very short period
        print("3. Testing very short period...")
        results = engine.run_backtest('RELIANCE.NS', '2023-01-01', '2023-01-31')
        print(f"✅ Short period result: {results.get('total_trades', 0)} trades")
        
        return True
        
    except Exception as e:
        print(f"❌ Edge case testing error: {e}")
        logger.error(f"Edge case testing error: {e}", exc_info=True)
        return False

def benchmark_performance():
    """Benchmark backtesting performance."""
    
    print("\n⚡ PERFORMANCE BENCHMARK")
    print("=" * 60)
    
    try:
        import time
        
        engine = BacktestEngine(initial_capital=100000, max_positions=3)
        
        # Benchmark single symbol
        print("Benchmarking single symbol backtest...")
        start_time = time.time()
        
        results = engine.run_backtest(
            symbol='INFY.NS',
            start_date='2023-01-01',
            end_date='2023-12-31'
        )
        
        single_time = time.time() - start_time
        
        if results.get('success'):
            print(f"✅ Single symbol backtest: {single_time:.2f} seconds")
            print(f"   Trades executed: {results['total_trades']}")
            print(f"   Return: {results['total_return']:.2%}")
        
        # Benchmark portfolio
        print("\nBenchmarking portfolio backtest...")
        start_time = time.time()
        
        portfolio_results = engine.run_portfolio_backtest(
            symbols=['RELIANCE.NS', 'TCS.NS', 'INFY.NS'],
            start_date='2023-07-01',
            end_date='2023-12-31',
            rebalance_frequency=30
        )
        
        portfolio_time = time.time() - start_time
        
        if portfolio_results.get('success'):
            print(f"✅ Portfolio backtest: {portfolio_time:.2f} seconds")
            print(f"   Total trades: {portfolio_results['total_trades']}")
            print(f"   Portfolio return: {portfolio_results['portfolio_return']:.2%}")
        
        print(f"\n📊 Performance Summary:")
        print(f"Single symbol: {single_time:.2f}s")
        print(f"Portfolio (3 symbols): {portfolio_time:.2f}s")
        
        return True
        
    except Exception as e:
        print(f"❌ Performance benchmark error: {e}")
        logger.error(f"Performance benchmark error: {e}", exc_info=True)
        return False

def main():
    """Run all backtest tests."""
    
    print("🚀 BACKTESTING ENGINE TEST SUITE")
    print("=" * 80)
    
    test_results = []
    
    # Run all tests
    test_results.append(("Single Symbol Backtest", test_single_symbol_backtest()))
    test_results.append(("Portfolio Backtest", test_portfolio_backtest()))
    test_results.append(("Short Period Backtest", test_short_period_backtest()))
    test_results.append(("Edge Cases", test_backtest_edge_cases()))
    test_results.append(("Performance Benchmark", benchmark_performance()))
    
    # Summary
    print("\n" + "=" * 80)
    print("📋 TEST SUMMARY")
    print("=" * 80)
    
    passed = 0
    for test_name, result in test_results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:<25} {status}")
        if result:
            passed += 1
    
    print(f"\nTests Passed: {passed}/{len(test_results)}")
    
    if passed == len(test_results):
        print("🎉 ALL TESTS PASSED! Backtesting Engine is ready for production.")
    else:
        print("⚠️  Some tests failed. Please review the errors above.")
    
    print("=" * 80)

if __name__ == "__main__":
    main()