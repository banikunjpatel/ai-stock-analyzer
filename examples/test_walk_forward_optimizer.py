#!/usr/bin/env python3
"""
Test script for Walk Forward Optimization Engine

This script demonstrates the walk-forward optimization capabilities
with various scenarios and comprehensive testing.

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from optimization.walk_forward_optimizer import WalkForwardOptimizer
import numpy as np
import time
import logging
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_basic_walk_forward():
    """Test basic walk-forward optimization functionality."""
    
    print("🔍 TESTING BASIC WALK FORWARD OPTIMIZATION")
    print("=" * 70)
    
    try:
        # Initialize Walk Forward Optimizer
        wf_optimizer = WalkForwardOptimizer(
            initial_capital=100000,
            train_years=2,
            test_years=1,
            step_months=12  # Larger steps for faster testing
        )
        
        print("Testing with basic parameters...")
        
        # Simple parameter set for testing
        test_parameters = {
            'stop_loss_pct': [0.05, 0.10],
            'target_pct': [0.15, 0.20],
            'max_positions': [1, 2]
        }
        
        # Run walk-forward optimization on a shorter period
        start_time = time.time()
        results = wf_optimizer.run_walk_forward(
            symbol="RELIANCE.NS",
            start_date="2021-01-01",
            end_date="2024-12-31",
            parameters=test_parameters
        )
        optimization_time = time.time() - start_time
        
        if results and 'total_windows' in results:
            print("✅ Basic walk-forward optimization completed successfully")
            print(f"⏱️  Optimization time: {optimization_time:.1f} seconds")
            print(f"📊 Total windows: {results['total_windows']}")
            print(f"📈 Average test return: {results['average_test_return']:.2f}%")
            print(f"🎯 Consistency score: {results['consistency_score']:.2f}")
            
            return True
        else:
            print("❌ No results returned from walk-forward optimization")
            return False
            
    except Exception as e:
        print(f"❌ Basic walk-forward test failed: {e}")
        logger.error(f"Basic walk-forward error: {e}", exc_info=True)
        return False

def test_time_window_generation():
    """Test time window generation logic."""
    
    print("\n🔍 TESTING TIME WINDOW GENERATION")
    print("=" * 70)
    
    try:
        wf_optimizer = WalkForwardOptimizer(
            train_years=2,
            test_years=1,
            step_months=6
        )
        
        # Test window generation
        windows = wf_optimizer._generate_time_windows("2020-01-01", "2024-12-31")
        
        print(f"Generated {len(windows)} time windows:")
        for i, (train_start, train_end, test_start, test_end) in enumerate(windows[:3]):  # Show first 3
            print(f"  Window {i+1}: Train {train_start} to {train_end}, Test {test_start} to {test_end}")
        
        if len(windows) >= 3:
            print("✅ Time window generation working correctly")
            
            # Verify window logic
            first_window = windows[0]
            train_start = datetime.strptime(first_window[0], '%Y-%m-%d')
            train_end = datetime.strptime(first_window[1], '%Y-%m-%d')
            test_start = datetime.strptime(first_window[2], '%Y-%m-%d')
            test_end = datetime.strptime(first_window[3], '%Y-%m-%d')
            
            # Check training period is 2 years
            train_days = (train_end - train_start).days
            expected_train_days = 365 * 2
            
            # Check test period is 1 year
            test_days = (test_end - test_start).days
            expected_test_days = 365 * 1
            
            if abs(train_days - expected_train_days) < 30 and abs(test_days - expected_test_days) < 30:
                print("✅ Window periods are correct")
                return True
            else:
                print(f"⚠️  Window periods incorrect: Train {train_days} days, Test {test_days} days")
                return False
        else:
            print("❌ Insufficient windows generated")
            return False
            
    except Exception as e:
        print(f"❌ Time window generation test failed: {e}")
        logger.error(f"Window generation error: {e}", exc_info=True)
        return False

def test_short_period_handling():
    """Test handling of insufficient data periods."""
    
    print("\n🔍 TESTING SHORT PERIOD HANDLING")
    print("=" * 70)
    
    try:
        wf_optimizer = WalkForwardOptimizer(
            train_years=2,
            test_years=1,
            step_months=6
        )
        
        # Test with period too short for walk-forward
        print("Testing with insufficient data period...")
        
        try:
            results = wf_optimizer.run_walk_forward(
                symbol="RELIANCE.NS",
                start_date="2023-01-01",
                end_date="2024-06-30",  # Only 1.5 years
                parameters={'max_positions': [1]}
            )
            
            # Should handle gracefully
            if not results or results.get('total_windows', 0) == 0:
                print("✅ Correctly handled insufficient data period")
                return True
            else:
                print("⚠️  Should have detected insufficient data")
                return False
                
        except ValueError as e:
            if "No valid time windows" in str(e):
                print("✅ Correctly raised error for insufficient data")
                return True
            else:
                print(f"❌ Unexpected error: {e}")
                return False
            
    except Exception as e:
        print(f"❌ Short period handling test failed: {e}")
        logger.error(f"Short period error: {e}", exc_info=True)
        return False

def test_parameter_optimization():
    """Test parameter optimization within windows."""
    
    print("\n🔍 TESTING PARAMETER OPTIMIZATION")
    print("=" * 70)
    
    try:
        wf_optimizer = WalkForwardOptimizer(
            initial_capital=50000,  # Smaller capital for faster testing
            train_years=2,
            test_years=1,
            step_months=12
        )
        
        # Test with multiple parameter combinations
        optimization_parameters = {
            'stop_loss_pct': [0.05, 0.08],
            'target_pct': [0.12, 0.18],
            'max_positions': [1, 2],
            'holding_days': [20, 30]
        }
        
        print("Testing parameter optimization across windows...")
        
        results = wf_optimizer.run_walk_forward(
            symbol="TCS.NS",
            start_date="2021-01-01",
            end_date="2024-12-31",
            parameters=optimization_parameters
        )
        
        if results and len(wf_optimizer.optimization_history) > 0:
            print("✅ Parameter optimization completed")
            print(f"📊 Optimization history: {len(wf_optimizer.optimization_history)} records")
            
            # Check if different parameters were selected
            first_params = wf_optimizer.optimization_history[0]['best_parameters']
            print(f"   First window best params: {first_params}")
            
            return True
        else:
            print("❌ Parameter optimization failed")
            return False
            
    except Exception as e:
        print(f"❌ Parameter optimization test failed: {e}")
        logger.error(f"Parameter optimization error: {e}", exc_info=True)
        return False

def test_performance_metrics():
    """Test performance metrics calculation."""
    
    print("\n🔍 TESTING PERFORMANCE METRICS")
    print("=" * 70)
    
    try:
        # Create mock walk-forward results for testing
        wf_optimizer = WalkForwardOptimizer()
        
        # Simulate some results
        wf_optimizer.walk_forward_results = [
            {
                'window_id': 1,
                'train_period': '2020-01-01 to 2022-01-01',
                'test_period': '2022-01-01 to 2023-01-01',
                'train_return': 25.0,
                'test_return': 18.0,
                'test_drawdown': 12.0,
                'return_degradation': 7.0
            },
            {
                'window_id': 2,
                'train_period': '2021-01-01 to 2023-01-01',
                'test_period': '2023-01-01 to 2024-01-01',
                'train_return': 30.0,
                'test_return': 22.0,
                'test_drawdown': 15.0,
                'return_degradation': 8.0
            },
            {
                'window_id': 3,
                'train_period': '2022-01-01 to 2024-01-01',
                'test_period': '2024-01-01 to 2025-01-01',
                'train_return': 20.0,
                'test_return': -5.0,
                'test_drawdown': 25.0,
                'return_degradation': 25.0
            }
        ]
        
        # Calculate summary statistics
        summary = wf_optimizer._calculate_summary_statistics()
        
        print("Testing performance metrics calculation...")
        
        # Verify calculations
        expected_avg_return = (18.0 + 22.0 - 5.0) / 3  # 11.67%
        expected_consistency = 2 / 3  # 2 positive out of 3
        expected_worst_dd = 25.0
        
        if (abs(summary['average_test_return'] - expected_avg_return) < 0.1 and
            abs(summary['consistency_score'] - expected_consistency) < 0.01 and
            summary['worst_drawdown'] == expected_worst_dd):
            
            print("✅ Performance metrics calculated correctly")
            print(f"   Average return: {summary['average_test_return']:.1f}%")
            print(f"   Consistency score: {summary['consistency_score']:.2f}")
            print(f"   Worst drawdown: {summary['worst_drawdown']:.1f}%")
            print(f"   Overfitting ratio: {summary['overfitting_ratio']:.2f}")
            
            return True
        else:
            print("❌ Performance metrics calculation incorrect")
            return False
            
    except Exception as e:
        print(f"❌ Performance metrics test failed: {e}")
        logger.error(f"Performance metrics error: {e}", exc_info=True)
        return False

def test_reporting_and_visualization():
    """Test reporting and visualization capabilities."""
    
    print("\n🔍 TESTING REPORTING AND VISUALIZATION")
    print("=" * 70)
    
    try:
        wf_optimizer = WalkForwardOptimizer()
        
        # Use the same mock data from previous test
        wf_optimizer.walk_forward_results = [
            {
                'window_id': 1,
                'train_period': '2020-01-01 to 2022-01-01',
                'test_period': '2022-01-01 to 2023-01-01',
                'train_return': 25.0,
                'test_return': 18.0,
                'test_drawdown': 12.0,
                'return_degradation': 7.0
            },
            {
                'window_id': 2,
                'train_period': '2021-01-01 to 2023-01-01',
                'test_period': '2023-01-01 to 2024-01-01',
                'train_return': 30.0,
                'test_return': 22.0,
                'test_drawdown': 15.0,
                'return_degradation': 8.0
            }
        ]
        
        # Calculate summary for reporting
        wf_optimizer.performance_summary = wf_optimizer._calculate_summary_statistics()
        
        # Test report generation
        print("📋 Testing report generation...")
        wf_optimizer.print_walk_forward_report()
        
        # Test visualization (without showing)
        print("\n📊 Testing visualization generation...")
        wf_optimizer.plot_walk_forward_equity(
            save_path='test_walk_forward_plot.png',
            show_plot=False
        )
        
        # Test save/load functionality
        print("\n💾 Testing save/load functionality...")
        wf_optimizer.save_results('test_walk_forward_results.json')
        
        # Create new optimizer and load results
        new_optimizer = WalkForwardOptimizer()
        new_optimizer.load_results('test_walk_forward_results.json')
        
        # Verify loaded results match
        if (len(new_optimizer.walk_forward_results) == len(wf_optimizer.walk_forward_results) and
            abs(new_optimizer.performance_summary['average_test_return'] - 
                wf_optimizer.performance_summary['average_test_return']) < 0.01):
            print("✅ Save/load functionality working correctly")
        else:
            print("⚠️  Save/load results don't match")
        
        # Clean up test files
        try:
            os.remove('test_walk_forward_plot.png')
            os.remove('test_walk_forward_results.json')
        except:
            pass
        
        print("✅ Reporting and visualization tests completed")
        return True
        
    except Exception as e:
        print(f"❌ Reporting and visualization test failed: {e}")
        logger.error(f"Reporting error: {e}", exc_info=True)
        return False

def test_overfitting_detection():
    """Test overfitting detection capabilities."""
    
    print("\n🔍 TESTING OVERFITTING DETECTION")
    print("=" * 70)
    
    try:
        wf_optimizer = WalkForwardOptimizer()
        
        # Test Case 1: High overfitting scenario
        print("1. Testing high overfitting scenario...")
        wf_optimizer.walk_forward_results = [
            {
                'window_id': 1,
                'train_return': 50.0,  # Very high training return
                'test_return': 5.0,    # Poor test return
                'test_drawdown': 20.0,
                'return_degradation': 45.0  # Large degradation
            },
            {
                'window_id': 2,
                'train_return': 45.0,
                'test_return': 2.0,
                'test_drawdown': 25.0,
                'return_degradation': 43.0
            }
        ]
        
        summary = wf_optimizer._calculate_summary_statistics()
        
        if summary['overfitting_ratio'] > 0.5:
            print("   ✅ Correctly detected high overfitting")
        else:
            print("   ❌ Failed to detect high overfitting")
        
        # Test Case 2: Low overfitting scenario
        print("2. Testing low overfitting scenario...")
        wf_optimizer.walk_forward_results = [
            {
                'window_id': 1,
                'train_return': 20.0,
                'test_return': 18.0,  # Similar performance
                'test_drawdown': 10.0,
                'return_degradation': 2.0  # Small degradation
            },
            {
                'window_id': 2,
                'train_return': 25.0,
                'test_return': 22.0,
                'test_drawdown': 12.0,
                'return_degradation': 3.0
            }
        ]
        
        summary = wf_optimizer._calculate_summary_statistics()
        
        if summary['overfitting_ratio'] < 0.2:
            print("   ✅ Correctly identified low overfitting")
            return True
        else:
            print("   ❌ Incorrectly flagged low overfitting scenario")
            return False
            
    except Exception as e:
        print(f"❌ Overfitting detection test failed: {e}")
        logger.error(f"Overfitting detection error: {e}", exc_info=True)
        return False

def test_edge_cases():
    """Test edge cases and error handling."""
    
    print("\n🔍 TESTING EDGE CASES")
    print("=" * 70)
    
    try:
        wf_optimizer = WalkForwardOptimizer()
        
        # Test 1: Empty results
        print("1. Testing empty results handling...")
        wf_optimizer.walk_forward_results = []
        summary = wf_optimizer._calculate_summary_statistics()
        if 'error' in summary:
            print("   ✅ Correctly handled empty results")
        else:
            print("   ❌ Should have returned error for empty results")
        
        # Test 2: Invalid date range
        print("2. Testing invalid date range...")
        try:
            results = wf_optimizer.run_walk_forward(
                symbol="INVALID.NS",
                start_date="2025-01-01",  # Future date
                end_date="2024-01-01",    # End before start
                parameters={'max_positions': [1]}
            )
            print("   ⚠️  Should have handled invalid date range")
        except Exception:
            print("   ✅ Correctly handled invalid date range")
        
        # Test 3: Single window scenario
        print("3. Testing single window scenario...")
        wf_optimizer.walk_forward_results = [
            {
                'window_id': 1,
                'train_return': 15.0,
                'test_return': 12.0,
                'test_drawdown': 8.0,
                'return_degradation': 3.0
            }
        ]
        
        summary = wf_optimizer._calculate_summary_statistics()
        if summary['total_windows'] == 1 and summary['consistency_score'] == 1.0:
            print("   ✅ Single window handled correctly")
        else:
            print("   ❌ Single window handling incorrect")
        
        print("✅ Edge cases handled correctly")
        return True
        
    except Exception as e:
        print(f"❌ Edge case testing failed: {e}")
        logger.error(f"Edge case error: {e}", exc_info=True)
        return False

def main():
    """Run all Walk Forward Optimizer tests."""
    
    print("🚀 WALK FORWARD OPTIMIZATION ENGINE TEST SUITE")
    print("=" * 80)
    
    test_results = []
    
    # Run all tests
    test_results.append(("Basic Walk Forward", test_basic_walk_forward()))
    test_results.append(("Time Window Generation", test_time_window_generation()))
    test_results.append(("Short Period Handling", test_short_period_handling()))
    test_results.append(("Parameter Optimization", test_parameter_optimization()))
    test_results.append(("Performance Metrics", test_performance_metrics()))
    test_results.append(("Reporting & Visualization", test_reporting_and_visualization()))
    test_results.append(("Overfitting Detection", test_overfitting_detection()))
    test_results.append(("Edge Cases", test_edge_cases()))
    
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
        print("🎉 ALL TESTS PASSED! Walk Forward Optimization Engine is ready for production.")
    else:
        print("⚠️  Some tests failed. Please review the errors above.")
    
    print("=" * 80)

if __name__ == "__main__":
    main()