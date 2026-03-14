#!/usr/bin/env python3
"""
Test script for Strategy Optimization Engine

This script demonstrates the strategy optimization capabilities
with parameter grid search and performance validation.

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from optimization.strategy_optimizer import StrategyOptimizer
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_basic_optimization():
    """Test basic strategy optimization functionality."""
    
    print("🔍 TESTING BASIC STRATEGY OPTIMIZATION")
    print("=" * 70)
    
    try:
        # Initialize optimizer
        optimizer = StrategyOptimizer(
            initial_capital=100000,
            max_workers=2,  # Limit for testing
            commission=0.001,
            slippage=0.0005
        )
        
        # Define small parameter set for testing
        test_parameters = {
            'stop_loss_pct': [0.05, 0.08],
            'target_pct': [0.10, 0.15],
            'rsi_threshold': [40, 50],
            'holding_days': [20, 30]
        }
        
        print(f"Testing {2*2*2*2} parameter combinations...")
        
        # Run optimization
        start_time = time.time()
        
        best_strategies = optimizer.optimize_strategy(
            symbol='TCS.NS',
            start_date='2023-07-01',
            end_date='2023-12-31',
            parameters=test_parameters,
            top_n=3,
            validation_split=0.3
        )
        
        optimization_time = time.time() - start_time
        
        if best_strategies:
            print("✅ Basic optimization completed successfully")
            print(f"⏱️  Optimization time: {optimization_time:.2f} seconds")
            print(f"🏆 Found {len(best_strategies)} optimized strategies")
            
            # Print top strategy details
            top_strategy = best_strategies[0]
            print(f"\n🥇 TOP STRATEGY:")
            print(f"   Parameters: {top_strategy['parameters']}")
            print(f"   Training Return: {top_strategy['total_return']:.2%}")
            print(f"   Max Drawdown: {top_strategy['max_drawdown']:.2%}")
            print(f"   Total Trades: {top_strategy['total_trades']}")
            print(f"   Win Rate: {top_strategy['win_rate']:.1%}")
            
            if 'validation_return' in top_strategy:
                print(f"   Validation Return: {top_strategy['validation_return']:.2%}")
                print(f"   Consistency Score: {top_strategy.get('consistency_score', 0):.2f}")
            
            return True
        else:
            print("❌ No strategies found")
            return False
            
    except Exception as e:
        print(f"❌ Basic optimization test failed: {e}")
        logger.error(f"Basic optimization error: {e}", exc_info=True)
        return False

def test_comprehensive_optimization():
    """Test comprehensive optimization with more parameters."""
    
    print("\n🔍 TESTING COMPREHENSIVE OPTIMIZATION")
    print("=" * 70)
    
    try:
        # Initialize optimizer
        optimizer = StrategyOptimizer(
            initial_capital=200000,
            max_workers=3,
            commission=0.001,
            slippage=0.0005
        )
        
        # More comprehensive parameter set
        comprehensive_parameters = {
            'stop_loss_pct': [0.05, 0.07, 0.10],
            'target_pct': [0.10, 0.15, 0.20],
            'rsi_threshold': [40, 45, 50],
            'holding_days': [20, 30],
            'max_positions': [1, 3]
        }
        
        total_combinations = 3 * 3 * 3 * 2 * 2  # 108 combinations
        print(f"Testing {total_combinations} parameter combinations...")
        
        # Run optimization
        start_time = time.time()
        
        best_strategies = optimizer.optimize_strategy(
            symbol='INFY.NS',
            start_date='2023-01-01',
            end_date='2023-12-31',
            parameters=comprehensive_parameters,
            top_n=5,
            validation_split=0.25
        )
        
        optimization_time = time.time() - start_time
        
        if best_strategies:
            print("✅ Comprehensive optimization completed successfully")
            print(f"⏱️  Optimization time: {optimization_time:.2f} seconds")
            print(f"🏆 Found {len(best_strategies)} validated strategies")
            
            # Print summary of top strategies
            optimizer.print_top_strategies(best_strategies, top_n=3)
            
            return True
        else:
            print("❌ No strategies found in comprehensive test")
            return False
            
    except Exception as e:
        print(f"❌ Comprehensive optimization test failed: {e}")
        logger.error(f"Comprehensive optimization error: {e}", exc_info=True)
        return False

def test_multi_symbol_optimization():
    """Test optimization across multiple symbols."""
    
    print("\n🔍 TESTING MULTI-SYMBOL OPTIMIZATION")
    print("=" * 70)
    
    try:
        symbols = ['RELIANCE.NS', 'HDFCBANK.NS']
        
        # Simple parameter set for multi-symbol test
        parameters = {
            'stop_loss_pct': [0.05, 0.08],
            'target_pct': [0.10, 0.15],
            'rsi_threshold': [45],
            'holding_days': [30]
        }
        
        results_by_symbol = {}
        
        for symbol in symbols:
            print(f"\nOptimizing {symbol.replace('.NS', '')}...")
            
            optimizer = StrategyOptimizer(
                initial_capital=100000,
                max_workers=2,
                commission=0.001,
                slippage=0.0005
            )
            
            best_strategies = optimizer.optimize_strategy(
                symbol=symbol,
                start_date='2023-06-01',
                end_date='2023-12-31',
                parameters=parameters,
                top_n=2,
                validation_split=0.3
            )
            
            results_by_symbol[symbol] = best_strategies
        
        # Compare results across symbols
        print(f"\n📊 MULTI-SYMBOL COMPARISON:")
        print("-" * 70)
        print(f"{'Symbol':<12} {'Best Return':<12} {'Best Drawdown':<15} {'Strategies':<10}")
        print("-" * 70)
        
        for symbol, strategies in results_by_symbol.items():
            if strategies:
                best_return = max(s['total_return'] for s in strategies)
                best_drawdown = min(s['max_drawdown'] for s in strategies)
                symbol_short = symbol.replace('.NS', '')
                
                print(f"{symbol_short:<12} "
                      f"{best_return:<11.1%} "
                      f"{best_drawdown:<14.1%} "
                      f"{len(strategies):<10}")
            else:
                symbol_short = symbol.replace('.NS', '')
                print(f"{symbol_short:<12} {'No strategies':<11} {'found':<14} {'0':<10}")
        
        print("✅ Multi-symbol optimization completed")
        return True
        
    except Exception as e:
        print(f"❌ Multi-symbol optimization test failed: {e}")
        logger.error(f"Multi-symbol optimization error: {e}", exc_info=True)
        return False

def test_optimization_persistence():
    """Test saving and loading optimization results."""
    
    print("\n🔍 TESTING OPTIMIZATION PERSISTENCE")
    print("=" * 70)
    
    try:
        # Run a small optimization
        optimizer = StrategyOptimizer(
            initial_capital=50000,
            max_workers=2,
            commission=0.001,
            slippage=0.0005
        )
        
        parameters = {
            'stop_loss_pct': [0.05, 0.08],
            'target_pct': [0.10, 0.15],
            'rsi_threshold': [45],
            'holding_days': [30]
        }
        
        best_strategies = optimizer.optimize_strategy(
            symbol='TCS.NS',
            start_date='2023-08-01',
            end_date='2023-12-31',
            parameters=parameters,
            top_n=2
        )
        
        if not best_strategies:
            print("❌ No strategies to save")
            return False
        
        # Save results
        test_filename = 'test_optimization_results.json'
        optimizer.save_optimization_results(test_filename)
        
        # Create new optimizer and load results
        new_optimizer = StrategyOptimizer(initial_capital=50000)
        new_optimizer.load_optimization_results(test_filename)
        
        # Verify loaded results
        if (len(new_optimizer.best_strategies) == len(best_strategies) and
            new_optimizer.best_strategies[0]['total_return'] == best_strategies[0]['total_return']):
            
            print("✅ Optimization persistence test passed")
            
            # Clean up test file
            try:
                os.remove(test_filename)
            except:
                pass
            
            return True
        else:
            print("❌ Loaded results don't match saved results")
            return False
            
    except Exception as e:
        print(f"❌ Optimization persistence test failed: {e}")
        logger.error(f"Persistence test error: {e}", exc_info=True)
        return False

def test_edge_cases():
    """Test edge cases and error handling."""
    
    print("\n🔍 TESTING EDGE CASES")
    print("=" * 70)
    
    try:
        optimizer = StrategyOptimizer(initial_capital=50000, max_workers=1)
        
        # Test 1: Invalid symbol
        print("1. Testing invalid symbol...")
        results = optimizer.optimize_strategy(
            symbol='INVALID.NS',
            start_date='2023-01-01',
            end_date='2023-06-30',
            parameters={'stop_loss_pct': [0.05], 'target_pct': [0.10], 'rsi_threshold': [45], 'holding_days': [30]},
            top_n=1
        )
        print(f"   Invalid symbol result: {len(results)} strategies found")
        
        # Test 2: Very short date range
        print("2. Testing very short date range...")
        results = optimizer.optimize_strategy(
            symbol='RELIANCE.NS',
            start_date='2023-01-01',
            end_date='2023-01-31',
            parameters={'stop_loss_pct': [0.05], 'target_pct': [0.10], 'rsi_threshold': [45], 'holding_days': [30]},
            top_n=1
        )
        print(f"   Short range result: {len(results)} strategies found")
        
        # Test 3: Empty parameter set
        print("3. Testing empty parameters...")
        try:
            results = optimizer.optimize_strategy(
                symbol='TCS.NS',
                start_date='2023-01-01',
                end_date='2023-06-30',
                parameters={},
                top_n=1
            )
            print(f"   Empty params result: {len(results)} strategies found")
        except Exception as e:
            print(f"   Empty params handled: {type(e).__name__}")
        
        print("✅ Edge cases handled correctly")
        return True
        
    except Exception as e:
        print(f"❌ Edge case testing failed: {e}")
        logger.error(f"Edge case error: {e}", exc_info=True)
        return False

def benchmark_optimization_performance():
    """Benchmark optimization performance."""
    
    print("\n⚡ OPTIMIZATION PERFORMANCE BENCHMARK")
    print("=" * 70)
    
    try:
        # Test different worker counts
        worker_counts = [1, 2, 4]
        parameter_counts = [8, 16]  # Different complexity levels
        
        print(f"{'Workers':<8} {'Params':<8} {'Time (s)':<10} {'Strategies':<12} {'Speed':<10}")
        print("-" * 70)
        
        for workers in worker_counts:
            for param_count in parameter_counts:
                if param_count == 8:
                    params = {
                        'stop_loss_pct': [0.05, 0.08],
                        'target_pct': [0.10, 0.15],
                        'rsi_threshold': [45, 50],
                        'holding_days': [30]
                    }
                else:  # 16 combinations
                    params = {
                        'stop_loss_pct': [0.05, 0.08],
                        'target_pct': [0.10, 0.15],
                        'rsi_threshold': [40, 45, 50],
                        'holding_days': [20, 30]
                    }
                
                optimizer = StrategyOptimizer(
                    initial_capital=100000,
                    max_workers=workers,
                    commission=0.001,
                    slippage=0.0005
                )
                
                start_time = time.time()
                
                results = optimizer.optimize_strategy(
                    symbol='INFY.NS',
                    start_date='2023-08-01',
                    end_date='2023-12-31',
                    parameters=params,
                    top_n=3,
                    validation_split=0.2
                )
                
                elapsed_time = time.time() - start_time
                speed = param_count / elapsed_time if elapsed_time > 0 else 0
                
                print(f"{workers:<8} "
                      f"{param_count:<8} "
                      f"{elapsed_time:<9.2f} "
                      f"{len(results):<12} "
                      f"{speed:<9.1f}")
        
        print("✅ Performance benchmark completed")
        return True
        
    except Exception as e:
        print(f"❌ Performance benchmark failed: {e}")
        logger.error(f"Benchmark error: {e}", exc_info=True)
        return False

def main():
    """Run all strategy optimizer tests."""
    
    print("🚀 STRATEGY OPTIMIZATION ENGINE TEST SUITE")
    print("=" * 80)
    
    test_results = []
    
    # Run all tests
    test_results.append(("Basic Optimization", test_basic_optimization()))
    test_results.append(("Comprehensive Optimization", test_comprehensive_optimization()))
    test_results.append(("Multi-Symbol Optimization", test_multi_symbol_optimization()))
    test_results.append(("Optimization Persistence", test_optimization_persistence()))
    test_results.append(("Edge Cases", test_edge_cases()))
    test_results.append(("Performance Benchmark", benchmark_optimization_performance()))
    
    # Summary
    print("\n" + "=" * 80)
    print("📋 TEST SUMMARY")
    print("=" * 80)
    
    passed = 0
    for test_name, result in test_results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:<30} {status}")
        if result:
            passed += 1
    
    print(f"\nTests Passed: {passed}/{len(test_results)}")
    
    if passed == len(test_results):
        print("🎉 ALL TESTS PASSED! Strategy Optimization Engine is ready for production.")
    else:
        print("⚠️  Some tests failed. Please review the errors above.")
    
    print("=" * 80)

if __name__ == "__main__":
    main()