#!/usr/bin/env python3
"""
Walk Forward Optimization Demo

This script demonstrates practical usage of the Walk Forward Optimizer
for robust strategy validation and overfitting detection.

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from optimization.walk_forward_optimizer import WalkForwardOptimizer
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def demo_single_stock_analysis():
    """Demonstrate walk-forward analysis on a single stock."""
    
    print("📊 SINGLE STOCK WALK-FORWARD ANALYSIS")
    print("=" * 80)
    
    # Initialize optimizer with conservative settings
    wf_optimizer = WalkForwardOptimizer(
        initial_capital=100000,
        train_years=2,      # 2 years training
        test_years=1,       # 1 year testing
        step_months=6       # 6-month steps
    )
    
    # Define parameter ranges for optimization
    strategy_parameters = {
        'stop_loss_pct': [0.05, 0.07, 0.10],      # 5%, 7%, 10% stop loss
        'target_pct': [0.12, 0.15, 0.20],         # 12%, 15%, 20% profit target
        'rsi_threshold': [40, 45, 50],             # RSI oversold levels
        'max_positions': [1, 2, 3],               # Position limits
        'holding_days': [20, 30, 40]              # Maximum holding period
    }
    
    print(f"Analyzing RELIANCE.NS with walk-forward optimization...")
    print(f"Training: {wf_optimizer.train_years} years, Testing: {wf_optimizer.test_years} year")
    print(f"Parameter combinations: {len(strategy_parameters['stop_loss_pct']) * len(strategy_parameters['target_pct']) * len(strategy_parameters['rsi_threshold'])}")
    
    try:
        # Run walk-forward optimization
        results = wf_optimizer.run_walk_forward(
            symbol="RELIANCE.NS",
            start_date="2020-01-01",
            end_date="2024-12-31",
            parameters=strategy_parameters
        )
        
        # Print detailed report
        wf_optimizer.print_walk_forward_report()
        
        # Generate visualization
        print(f"\n📈 Generating walk-forward analysis charts...")
        wf_optimizer.plot_walk_forward_equity(
            save_path='reliance_walk_forward_analysis.png',
            show_plot=False
        )
        
        # Save detailed results
        wf_optimizer.save_results('reliance_walk_forward_results.json')
        
        return results
        
    except Exception as e:
        logger.error(f"Single stock analysis failed: {e}")
        print(f"❌ Analysis failed: {e}")
        return None

def demo_multi_stock_comparison():
    """Compare walk-forward results across multiple stocks."""
    
    print(f"\n📊 MULTI-STOCK WALK-FORWARD COMPARISON")
    print("=" * 80)
    
    # Stocks to analyze
    stocks = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]
    
    # Simplified parameters for faster comparison
    comparison_parameters = {
        'stop_loss_pct': [0.07, 0.10],
        'target_pct': [0.15, 0.20],
        'max_positions': [1, 2]
    }
    
    comparison_results = {}
    
    for symbol in stocks:
        print(f"\n🔍 Analyzing {symbol}...")
        
        try:
            # Initialize fresh optimizer for each stock
            wf_optimizer = WalkForwardOptimizer(
                initial_capital=100000,
                train_years=2,
                test_years=1,
                step_months=12  # Larger steps for faster comparison
            )
            
            # Run optimization
            results = wf_optimizer.run_walk_forward(
                symbol=symbol,
                start_date="2021-01-01",
                end_date="2024-12-31",
                parameters=comparison_parameters
            )
            
            if results:
                comparison_results[symbol] = {
                    'avg_return': results['average_test_return'],
                    'consistency': results['consistency_score'],
                    'worst_dd': results['worst_drawdown'],
                    'overfitting': results['overfitting_ratio'],
                    'windows': results['total_windows']
                }
                
                print(f"   ✅ {symbol}: Avg Return {results['average_test_return']:.1f}%, Consistency {results['consistency_score']:.2f}")
            else:
                print(f"   ❌ {symbol}: Analysis failed")
                
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
            print(f"   ❌ {symbol}: Error - {e}")
    
    # Print comparison summary
    if comparison_results:
        print(f"\n📋 MULTI-STOCK COMPARISON SUMMARY")
        print("=" * 80)
        print(f"{'Stock':<12} {'Avg Return':<12} {'Consistency':<12} {'Worst DD':<10} {'Overfitting':<12} {'Windows':<8}")
        print("-" * 80)
        
        for symbol, metrics in comparison_results.items():
            print(f"{symbol:<12} "
                  f"{metrics['avg_return']:<11.1f}% "
                  f"{metrics['consistency']:<11.2f} "
                  f"{metrics['worst_dd']:<9.1f}% "
                  f"{metrics['overfitting']:<11.2f} "
                  f"{metrics['windows']:<8}")
        
        # Find best performing stock
        best_stock = max(comparison_results.items(), 
                        key=lambda x: x[1]['avg_return'] * x[1]['consistency'])
        
        print(f"\n🏆 Best Performing Stock: {best_stock[0]}")
        print(f"   Average Return: {best_stock[1]['avg_return']:.1f}%")
        print(f"   Consistency Score: {best_stock[1]['consistency']:.2f}")
        
    return comparison_results

def demo_overfitting_analysis():
    """Demonstrate overfitting detection capabilities."""
    
    print(f"\n🔍 OVERFITTING DETECTION ANALYSIS")
    print("=" * 80)
    
    # Test with extensive parameter optimization (higher overfitting risk)
    extensive_parameters = {
        'stop_loss_pct': [0.03, 0.05, 0.07, 0.10, 0.12],
        'target_pct': [0.08, 0.12, 0.15, 0.18, 0.22, 0.25],
        'rsi_threshold': [35, 40, 45, 50, 55],
        'max_positions': [1, 2, 3, 4],
        'holding_days': [15, 20, 25, 30, 35, 40]
    }
    
    print(f"Testing overfitting with {len(extensive_parameters['stop_loss_pct']) * len(extensive_parameters['target_pct'])} parameter combinations...")
    
    try:
        wf_optimizer = WalkForwardOptimizer(
            initial_capital=100000,
            train_years=2,
            test_years=1,
            step_months=12
        )
        
        results = wf_optimizer.run_walk_forward(
            symbol="TCS.NS",
            start_date="2021-01-01",
            end_date="2024-12-31",
            parameters=extensive_parameters
        )
        
        if results:
            print(f"\n📊 OVERFITTING ANALYSIS RESULTS:")
            print(f"   Training Return: {results['average_train_return']:.1f}%")
            print(f"   Test Return: {results['average_test_return']:.1f}%")
            print(f"   Performance Degradation: {results['average_degradation']:.1f}%")
            print(f"   Overfitting Ratio: {results['overfitting_ratio']:.2f}")
            
            # Assess overfitting risk
            if results['overfitting_ratio'] > 0.5:
                risk_level = "🔴 HIGH OVERFITTING RISK"
                recommendation = "Consider reducing parameter complexity or increasing training data"
            elif results['overfitting_ratio'] > 0.2:
                risk_level = "🟡 MODERATE OVERFITTING RISK"
                recommendation = "Monitor performance closely and consider parameter reduction"
            else:
                risk_level = "🟢 LOW OVERFITTING RISK"
                recommendation = "Strategy appears robust for live trading"
            
            print(f"\n🎯 OVERFITTING ASSESSMENT:")
            print(f"   Risk Level: {risk_level}")
            print(f"   Recommendation: {recommendation}")
            
            return results
        else:
            print("❌ Overfitting analysis failed")
            return None
            
    except Exception as e:
        logger.error(f"Overfitting analysis failed: {e}")
        print(f"❌ Analysis failed: {e}")
        return None

def demo_parameter_stability():
    """Analyze parameter stability across different time windows."""
    
    print(f"\n🔧 PARAMETER STABILITY ANALYSIS")
    print("=" * 80)
    
    try:
        wf_optimizer = WalkForwardOptimizer(
            initial_capital=100000,
            train_years=2,
            test_years=1,
            step_months=6
        )
        
        # Run optimization to get parameter history
        results = wf_optimizer.run_walk_forward(
            symbol="INFY.NS",
            start_date="2020-01-01",
            end_date="2024-12-31",
            parameters={
                'stop_loss_pct': [0.05, 0.07, 0.10],
                'target_pct': [0.12, 0.15, 0.20],
                'max_positions': [1, 2, 3]
            }
        )
        
        if results and wf_optimizer.optimization_history:
            print(f"📊 Parameter Selection Across {len(wf_optimizer.optimization_history)} Windows:")
            print("-" * 80)
            
            # Analyze parameter consistency
            stop_loss_values = []
            target_values = []
            position_values = []
            
            for i, opt_record in enumerate(wf_optimizer.optimization_history):
                params = opt_record['best_parameters']
                period = opt_record['train_period']
                
                stop_loss = params.get('stop_loss_pct', 0)
                target = params.get('target_pct', 0)
                positions = params.get('max_positions', 1)
                
                stop_loss_values.append(stop_loss)
                target_values.append(target)
                position_values.append(positions)
                
                print(f"Window {i+1}: SL={stop_loss:.2f}, Target={target:.2f}, Pos={positions} | {period}")
            
            # Calculate parameter stability
            if len(stop_loss_values) > 1:
                sl_stability = 1 - (len(set(stop_loss_values)) - 1) / len(stop_loss_values)
                target_stability = 1 - (len(set(target_values)) - 1) / len(target_values)
                pos_stability = 1 - (len(set(position_values)) - 1) / len(position_values)
                
                avg_stability = (sl_stability + target_stability + pos_stability) / 3
                
                print(f"\n📈 PARAMETER STABILITY METRICS:")
                print(f"   Stop Loss Stability: {sl_stability:.2f}")
                print(f"   Target Stability: {target_stability:.2f}")
                print(f"   Position Stability: {pos_stability:.2f}")
                print(f"   Overall Stability: {avg_stability:.2f}")
                
                if avg_stability > 0.7:
                    stability_assessment = "🟢 HIGH STABILITY"
                elif avg_stability > 0.4:
                    stability_assessment = "🟡 MODERATE STABILITY"
                else:
                    stability_assessment = "🔴 LOW STABILITY"
                
                print(f"   Assessment: {stability_assessment}")
            
            return wf_optimizer.optimization_history
        else:
            print("❌ No optimization history available")
            return None
            
    except Exception as e:
        logger.error(f"Parameter stability analysis failed: {e}")
        print(f"❌ Analysis failed: {e}")
        return None

def main():
    """Run comprehensive walk-forward optimization demo."""
    
    print("🚀 WALK FORWARD OPTIMIZATION COMPREHENSIVE DEMO")
    print("=" * 90)
    
    try:
        # 1. Single Stock Analysis
        single_results = demo_single_stock_analysis()
        
        # 2. Multi-Stock Comparison
        comparison_results = demo_multi_stock_comparison()
        
        # 3. Overfitting Analysis
        overfitting_results = demo_overfitting_analysis()
        
        # 4. Parameter Stability Analysis
        stability_results = demo_parameter_stability()
        
        # Final Summary
        print(f"\n🎉 COMPREHENSIVE WALK-FORWARD ANALYSIS COMPLETED")
        print("=" * 90)
        
        success_count = sum([
            1 if single_results else 0,
            1 if comparison_results else 0,
            1 if overfitting_results else 0,
            1 if stability_results else 0
        ])
        
        print(f"✅ Completed {success_count}/4 analysis modules")
        
        if single_results:
            print(f"✅ Single stock analysis: {single_results['total_windows']} windows analyzed")
        
        if comparison_results:
            print(f"✅ Multi-stock comparison: {len(comparison_results)} stocks compared")
        
        if overfitting_results:
            overfitting_risk = "High" if overfitting_results['overfitting_ratio'] > 0.5 else "Low"
            print(f"✅ Overfitting analysis: {overfitting_risk} risk detected")
        
        if stability_results:
            print(f"✅ Parameter stability: {len(stability_results)} windows analyzed")
        
        print(f"\n📁 Generated Files:")
        print(f"   📊 reliance_walk_forward_analysis.png")
        print(f"   💾 reliance_walk_forward_results.json")
        
        print(f"\n💡 Key Insights:")
        print(f"   🎯 Walk-forward optimization provides robust strategy validation")
        print(f"   ⚠️  Overfitting detection helps prevent curve-fitting")
        print(f"   📈 Parameter stability analysis reveals strategy consistency")
        print(f"   🔍 Multi-stock comparison identifies best performing strategies")
        
        print("=" * 90)
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
        print(f"❌ Demo failed: {e}")

if __name__ == "__main__":
    main()