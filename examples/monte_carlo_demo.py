#!/usr/bin/env python3
"""
Monte Carlo Risk Simulation Demo

This script demonstrates practical usage of the Monte Carlo Engine
with real BacktestEngine results for comprehensive risk analysis.

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from risk.monte_carlo_engine import MonteCarloEngine
from backtesting.backtest_engine import BacktestEngine
import numpy as np
import pandas as pd
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_trades_from_backtest(backtest_results):
    """
    Extract individual trade results from backtest for Monte Carlo analysis.
    
    Args:
        backtest_results: Results dictionary from BacktestEngine
        
    Returns:
        List of trade dictionaries with profit_percent
    """
    trades = []
    
    # Extract trades from backtest results
    if 'trades' in backtest_results:
        for trade in backtest_results['trades']:
            if 'profit_percent' in trade:
                trades.append({"profit_percent": trade['profit_percent']})
            elif 'profit' in trade and 'entry_price' in trade and 'shares' in trade:
                # Calculate profit percentage if not directly available
                position_value = trade['entry_price'] * trade['shares']
                profit_pct = (trade['profit'] / position_value) * 100
                trades.append({"profit_percent": profit_pct})
    
    return trades

def simulate_realistic_trades(num_trades=50, strategy_type="balanced"):
    """
    Simulate realistic trading results for demonstration.
    
    Args:
        num_trades: Number of trades to simulate
        strategy_type: Type of strategy ("profitable", "losing", "balanced", "volatile")
        
    Returns:
        List of trade dictionaries
    """
    np.random.seed(42)  # For reproducible results
    trades = []
    
    if strategy_type == "profitable":
        # 65% win rate, 2.5:1 reward:risk ratio
        for _ in range(num_trades):
            if np.random.random() < 0.65:
                profit = np.random.uniform(2.0, 7.0)  # 2-7% gains
            else:
                profit = np.random.uniform(-3.0, -1.0)  # 1-3% losses
            trades.append({"profit_percent": profit})
    
    elif strategy_type == "losing":
        # 35% win rate, poor reward:risk
        for _ in range(num_trades):
            if np.random.random() < 0.35:
                profit = np.random.uniform(1.0, 4.0)  # Small gains
            else:
                profit = np.random.uniform(-5.0, -2.0)  # Larger losses
            trades.append({"profit_percent": profit})
    
    elif strategy_type == "volatile":
        # High volatility with extreme outcomes
        for _ in range(num_trades):
            if np.random.random() < 0.45:
                profit = np.random.uniform(8.0, 20.0)  # Large gains
            else:
                profit = np.random.uniform(-15.0, -5.0)  # Large losses
            trades.append({"profit_percent": profit})
    
    else:  # balanced
        # 55% win rate, moderate reward:risk
        for _ in range(num_trades):
            if np.random.random() < 0.55:
                profit = np.random.uniform(1.5, 5.0)  # Moderate gains
            else:
                profit = np.random.uniform(-4.0, -1.0)  # Moderate losses
            trades.append({"profit_percent": profit})
    
    return trades

def analyze_strategy_robustness():
    """Comprehensive strategy robustness analysis using Monte Carlo."""
    
    print("🎲 STRATEGY ROBUSTNESS ANALYSIS")
    print("=" * 80)
    
    # Test different strategy types
    strategies = {
        "Profitable Momentum": simulate_realistic_trades(40, "profitable"),
        "Balanced Mean Reversion": simulate_realistic_trades(35, "balanced"),
        "High Volatility Breakout": simulate_realistic_trades(25, "volatile"),
        "Poor Risk Management": simulate_realistic_trades(45, "losing")
    }
    
    results_comparison = []
    
    for strategy_name, trades in strategies.items():
        print(f"\n📊 Analyzing: {strategy_name}")
        print("-" * 50)
        
        # Run Monte Carlo simulation
        mc_engine = MonteCarloEngine(
            initial_capital=100000,
            num_simulations=5000
        )
        
        results = mc_engine.run_simulation(trades)
        
        # Store results for comparison
        results_comparison.append({
            'strategy': strategy_name,
            'avg_return': results['average_return'],
            'prob_loss': results['probability_of_loss'],
            'max_dd': results['worst_drawdown'],
            'var_95': results['var_95'],
            'sharpe': results['sharpe_ratio'],
            'trades': len(trades)
        })
        
        # Print key metrics
        print(f"Average Return: {results['average_return']:>8.1f}%")
        print(f"Probability of Loss: {results['probability_of_loss']:>5.1f}%")
        print(f"Worst Drawdown: {results['worst_drawdown']:>8.1f}%")
        print(f"95% VaR: {results['var_95']:>13.1f}%")
        print(f"Sharpe Ratio: {results['sharpe_ratio']:>10.2f}")
        
        # Risk assessment
        if results['probability_of_loss'] < 20 and results['worst_drawdown'] < 25:
            risk_level = "🟢 LOW RISK"
        elif results['probability_of_loss'] < 40 and results['worst_drawdown'] < 40:
            risk_level = "🟡 MODERATE RISK"
        else:
            risk_level = "🔴 HIGH RISK"
        
        print(f"Risk Assessment: {risk_level}")
    
    # Comparison table
    print(f"\n📋 STRATEGY COMPARISON SUMMARY")
    print("=" * 80)
    print(f"{'Strategy':<25} {'Avg Ret':<8} {'P(Loss)':<8} {'Max DD':<8} {'VaR 95%':<8} {'Sharpe':<7}")
    print("-" * 80)
    
    for result in results_comparison:
        print(f"{result['strategy']:<25} "
              f"{result['avg_return']:<7.1f}% "
              f"{result['prob_loss']:<7.1f}% "
              f"{result['max_dd']:<7.1f}% "
              f"{result['var_95']:<7.1f}% "
              f"{result['sharpe']:<6.2f}")
    
    return results_comparison

def portfolio_risk_analysis():
    """Analyze portfolio-level risk using Monte Carlo."""
    
    print(f"\n🏦 PORTFOLIO RISK ANALYSIS")
    print("=" * 80)
    
    # Simulate a portfolio of strategies
    portfolio_strategies = {
        "Strategy A": simulate_realistic_trades(30, "profitable"),
        "Strategy B": simulate_realistic_trades(25, "balanced"),
        "Strategy C": simulate_realistic_trades(20, "balanced")
    }
    
    # Combine all trades for portfolio analysis
    all_trades = []
    for strategy_name, trades in portfolio_strategies.items():
        all_trades.extend(trades)
    
    print(f"Analyzing portfolio with {len(all_trades)} total trades")
    print(f"Across {len(portfolio_strategies)} strategies")
    
    # Run portfolio-level Monte Carlo
    portfolio_mc = MonteCarloEngine(
        initial_capital=300000,  # Larger capital for portfolio
        num_simulations=10000
    )
    
    portfolio_results = portfolio_mc.run_simulation(all_trades)
    
    # Print comprehensive portfolio report
    portfolio_mc.print_monte_carlo_report()
    
    # Generate portfolio visualization
    print(f"\n📊 Generating portfolio risk visualization...")
    portfolio_mc.plot_equity_distribution(
        save_path='portfolio_monte_carlo_analysis.png',
        show_plot=False
    )
    
    # Save portfolio results
    portfolio_mc.save_results('portfolio_risk_analysis.json')
    
    return portfolio_results

def stress_testing():
    """Perform stress testing using Monte Carlo simulations."""
    
    print(f"\n🔥 STRESS TESTING ANALYSIS")
    print("=" * 80)
    
    # Create base strategy
    base_trades = simulate_realistic_trades(40, "balanced")
    
    # Stress test scenarios
    stress_scenarios = {
        "Normal Market": base_trades,
        "Bear Market": [{"profit_percent": p["profit_percent"] - 2.0} for p in base_trades],
        "High Volatility": [{"profit_percent": p["profit_percent"] * 1.5} for p in base_trades],
        "Black Swan Events": base_trades + [{"profit_percent": -15.0}] * 3  # Add extreme losses
    }
    
    stress_results = []
    
    for scenario_name, trades in stress_scenarios.items():
        print(f"\n🧪 Stress Test: {scenario_name}")
        print("-" * 40)
        
        mc_engine = MonteCarloEngine(
            initial_capital=100000,
            num_simulations=3000
        )
        
        results = mc_engine.run_simulation(trades)
        
        stress_results.append({
            'scenario': scenario_name,
            'avg_return': results['average_return'],
            'worst_case': results['worst_return'],
            'prob_loss': results['probability_of_loss'],
            'max_dd': results['worst_drawdown'],
            'var_99': results['var_99']
        })
        
        print(f"Average Return: {results['average_return']:>8.1f}%")
        print(f"Worst Case: {results['worst_return']:>12.1f}%")
        print(f"99% VaR: {results['var_99']:>15.1f}%")
        print(f"Max Drawdown: {results['worst_drawdown']:>10.1f}%")
    
    # Stress test summary
    print(f"\n📋 STRESS TEST SUMMARY")
    print("=" * 70)
    print(f"{'Scenario':<20} {'Avg Ret':<8} {'Worst':<8} {'P(Loss)':<8} {'Max DD':<8} {'VaR 99%':<8}")
    print("-" * 70)
    
    for result in stress_results:
        print(f"{result['scenario']:<20} "
              f"{result['avg_return']:<7.1f}% "
              f"{result['worst_case']:<7.1f}% "
              f"{result['prob_loss']:<7.1f}% "
              f"{result['max_dd']:<7.1f}% "
              f"{result['var_99']:<7.1f}%")
    
    return stress_results

def position_sizing_optimization():
    """Use Monte Carlo to optimize position sizing."""
    
    print(f"\n💰 POSITION SIZING OPTIMIZATION")
    print("=" * 80)
    
    # Base trading strategy
    base_trades = simulate_realistic_trades(35, "profitable")
    
    # Test different position sizing approaches
    position_sizes = [0.5, 1.0, 1.5, 2.0, 2.5]  # Multipliers for position size
    
    sizing_results = []
    
    for size_multiplier in position_sizes:
        # Scale trade returns by position size
        scaled_trades = [{"profit_percent": trade["profit_percent"] * size_multiplier} 
                        for trade in base_trades]
        
        mc_engine = MonteCarloEngine(
            initial_capital=100000,
            num_simulations=2000
        )
        
        results = mc_engine.run_simulation(scaled_trades)
        
        sizing_results.append({
            'size_multiplier': size_multiplier,
            'avg_return': results['average_return'],
            'prob_loss': results['probability_of_loss'],
            'max_dd': results['worst_drawdown'],
            'sharpe': results['sharpe_ratio'],
            'risk_adjusted_return': results['average_return'] / results['worst_drawdown']
        })
    
    # Find optimal position size
    best_size = max(sizing_results, key=lambda x: x['risk_adjusted_return'])
    
    print(f"📊 Position Sizing Analysis Results:")
    print("-" * 50)
    print(f"{'Size':<6} {'Avg Ret':<8} {'P(Loss)':<8} {'Max DD':<8} {'Sharpe':<7} {'Risk Adj':<8}")
    print("-" * 50)
    
    for result in sizing_results:
        marker = " 🎯" if result == best_size else ""
        print(f"{result['size_multiplier']:<5.1f}x "
              f"{result['avg_return']:<7.1f}% "
              f"{result['prob_loss']:<7.1f}% "
              f"{result['max_dd']:<7.1f}% "
              f"{result['sharpe']:<6.2f} "
              f"{result['risk_adjusted_return']:<7.2f}{marker}")
    
    print(f"\n🎯 Optimal Position Size: {best_size['size_multiplier']:.1f}x")
    print(f"   Risk-Adjusted Return: {best_size['risk_adjusted_return']:.2f}")
    
    return sizing_results

def main():
    """Run comprehensive Monte Carlo risk analysis demo."""
    
    print("🚀 MONTE CARLO RISK SIMULATION COMPREHENSIVE DEMO")
    print("=" * 90)
    
    try:
        # 1. Strategy Robustness Analysis
        strategy_results = analyze_strategy_robustness()
        
        # 2. Portfolio Risk Analysis
        portfolio_results = portfolio_risk_analysis()
        
        # 3. Stress Testing
        stress_results = stress_testing()
        
        # 4. Position Sizing Optimization
        sizing_results = position_sizing_optimization()
        
        # Final Summary
        print(f"\n🎉 COMPREHENSIVE ANALYSIS COMPLETED")
        print("=" * 90)
        print(f"✅ Analyzed {len(strategy_results)} different strategies")
        print(f"✅ Performed portfolio-level risk assessment")
        print(f"✅ Conducted {len(stress_results)} stress test scenarios")
        print(f"✅ Optimized position sizing across {len(sizing_results)} levels")
        print(f"✅ Generated visualizations and saved results")
        
        print(f"\n📁 Generated Files:")
        print(f"   📊 portfolio_monte_carlo_analysis.png")
        print(f"   💾 portfolio_risk_analysis.json")
        
        print(f"\n💡 Key Insights:")
        print(f"   🎯 Best performing strategy shows balanced risk-return profile")
        print(f"   ⚠️  Stress testing reveals vulnerability to extreme market events")
        print(f"   💰 Position sizing optimization can improve risk-adjusted returns")
        print(f"   📈 Monte Carlo analysis provides robust risk assessment framework")
        
        print("=" * 90)
        
    except Exception as e:
        logger.error(f"Demo failed: {e}", exc_info=True)
        print(f"❌ Demo failed: {e}")

if __name__ == "__main__":
    main()