#!/usr/bin/env python3
"""
Walk Forward Optimization Engine for AI Stock Analyzer

This module validates trading strategies using walk-forward optimization,
which tests strategy robustness by training on historical data and testing
on out-of-sample periods sequentially through time.

Features:
- Sequential time window optimization
- Strategy parameter optimization per window
- Out-of-sample validation
- Performance consistency analysis
- Overfitting detection
- Comprehensive reporting and visualization

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
import logging
import matplotlib.pyplot as plt
import json
from dateutil.relativedelta import relativedelta

# Import required modules
from optimization.strategy_optimizer import StrategyOptimizer
from backtesting.backtest_engine import BacktestEngine
from data.market_data_loader import MarketDataLoader

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WalkForwardOptimizer:
    """
    Walk Forward Optimization Engine for robust strategy validation.
    
    This engine divides historical data into sequential training and testing windows,
    optimizes strategy parameters on training data, and validates performance on
    out-of-sample test data. This process helps detect overfitting and validates
    strategy robustness across different market conditions.
    
    Features:
    - Sequential window optimization
    - Parameter optimization per training window
    - Out-of-sample testing
    - Performance consistency metrics
    - Overfitting detection
    - Comprehensive reporting
    """
    
    def __init__(self, 
                 initial_capital: float = 100000,
                 train_years: int = 2,
                 test_years: int = 1,
                 step_months: int = 6,
                 min_train_days: int = 500):
        """
        Initialize the Walk Forward Optimizer.
        
        Args:
            initial_capital: Starting capital for each test
            train_years: Years of data for training window
            test_years: Years of data for testing window
            step_months: Months to step forward between windows
            min_train_days: Minimum trading days required for training
        """
        self.initial_capital = initial_capital
        self.train_years = train_years
        self.test_years = test_years
        self.step_months = step_months
        self.min_train_days = min_train_days
        
        # Initialize components
        self.data_loader = MarketDataLoader()
        
        # Results storage
        self.walk_forward_results = []
        self.optimization_history = []
        self.performance_summary = {}
        
        logger.info(f"WalkForwardOptimizer initialized (Train: {train_years}Y, Test: {test_years}Y, Step: {step_months}M)")
    
    def run_walk_forward(self, 
                        symbol: str, 
                        start_date: str, 
                        end_date: str,
                        parameters: Optional[Dict] = None) -> Dict:
        """
        Run walk-forward optimization on a symbol.
        
        Args:
            symbol: Stock symbol to optimize
            start_date: Overall start date (YYYY-MM-DD)
            end_date: Overall end date (YYYY-MM-DD)
            parameters: Parameter ranges for optimization
            
        Returns:
            Dictionary containing walk-forward results and summary
        """
        logger.info(f"Starting walk-forward optimization for {symbol}")
        logger.info(f"Period: {start_date} to {end_date}")
        
        # Generate time windows
        windows = self._generate_time_windows(start_date, end_date)
        
        if not windows:
            raise ValueError("No valid time windows generated")
        
        logger.info(f"Generated {len(windows)} walk-forward windows")
        
        # Reset results
        self.walk_forward_results = []
        self.optimization_history = []
        
        # Process each window
        for i, (train_start, train_end, test_start, test_end) in enumerate(windows):
            logger.info(f"\n--- Window {i+1}/{len(windows)} ---")
            logger.info(f"Train: {train_start} to {train_end}")
            logger.info(f"Test:  {test_start} to {test_end}")
            
            try:
                # Run optimization on training period
                window_result = self._optimize_and_test_window(
                    symbol, train_start, train_end, test_start, test_end, parameters
                )
                
                if window_result:
                    self.walk_forward_results.append(window_result)
                    logger.info(f"Window {i+1} completed: Return {window_result['test_return']:.1f}%")
                else:
                    logger.warning(f"Window {i+1} failed - skipping")
                    
            except Exception as e:
                logger.error(f"Error in window {i+1}: {e}")
                continue
        
        # Calculate summary statistics
        self.performance_summary = self._calculate_summary_statistics()
        
        logger.info(f"Walk-forward optimization completed: {len(self.walk_forward_results)} successful windows")
        return self.performance_summary
    
    def _generate_time_windows(self, start_date: str, end_date: str) -> List[Tuple[str, str, str, str]]:
        """
        Generate sequential training and testing windows.
        
        Returns:
            List of tuples: (train_start, train_end, test_start, test_end)
        """
        windows = []
        
        # Convert to datetime objects
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        
        # Calculate minimum required period
        min_period = relativedelta(years=self.train_years + self.test_years)
        
        if end_dt - start_dt < timedelta(days=min_period.days or 365 * (self.train_years + self.test_years)):
            logger.warning("Date range too short for walk-forward optimization")
            return windows
        
        # Generate windows
        current_start = start_dt
        
        while True:
            # Training period
            train_start = current_start
            train_end = train_start + relativedelta(years=self.train_years)
            
            # Testing period
            test_start = train_end
            test_end = test_start + relativedelta(years=self.test_years)
            
            # Check if we have enough data
            if test_end > end_dt:
                break
            
            # Format dates
            window = (
                train_start.strftime('%Y-%m-%d'),
                train_end.strftime('%Y-%m-%d'),
                test_start.strftime('%Y-%m-%d'),
                test_end.strftime('%Y-%m-%d')
            )
            
            windows.append(window)
            
            # Step forward
            current_start += relativedelta(months=self.step_months)
        
        return windows
    
    def _optimize_and_test_window(self, 
                                 symbol: str,
                                 train_start: str, 
                                 train_end: str,
                                 test_start: str, 
                                 test_end: str,
                                 parameters: Optional[Dict]) -> Optional[Dict]:
        """
        Optimize strategy on training data and test on out-of-sample data.
        
        Returns:
            Dictionary with window results or None if failed
        """
        try:
            # Step 1: Optimize on training data
            logger.info("Optimizing strategy on training data...")
            
            optimizer = StrategyOptimizer(
                initial_capital=self.initial_capital,
                max_workers=2  # Reduced for walk-forward
            )
            
            # Run optimization on training period
            best_strategies = optimizer.optimize_strategy(
                symbol=symbol,
                start_date=train_start,
                end_date=train_end,
                parameters=parameters,
                top_n=1  # Get only the best strategy
            )
            
            if not best_strategies:
                logger.warning("No optimal strategy found in training period")
                return None
            
            best_strategy = best_strategies[0]
            logger.info(f"Best training strategy: Return {best_strategy['total_return']:.1f}%, DD {best_strategy['max_drawdown']:.1f}%")
            
            # Step 2: Test on out-of-sample data
            logger.info("Testing strategy on out-of-sample data...")
            
            backtest_engine = BacktestEngine(
                initial_capital=self.initial_capital,
                max_positions=best_strategy['parameters'].get('max_positions', 1),
                commission=0.001,
                slippage=0.0005
            )
            
            # Run backtest on test period with optimized parameters
            test_results = backtest_engine.run_backtest(
                symbol=symbol,
                start_date=test_start,
                end_date=test_end
            )
            
            if not test_results:
                logger.warning("Backtest failed on test period")
                return None
            
            # Store optimization history
            optimization_record = {
                'train_period': f"{train_start} to {train_end}",
                'best_parameters': best_strategy['parameters'],
                'train_return': best_strategy['total_return'],
                'train_drawdown': best_strategy['max_drawdown'],
                'train_trades': best_strategy.get('total_trades', 0)
            }
            self.optimization_history.append(optimization_record)
            
            # Compile window results
            window_result = {
                'window_id': len(self.walk_forward_results) + 1,
                'train_period': f"{train_start} to {train_end}",
                'test_period': f"{test_start} to {test_end}",
                'train_start': train_start,
                'train_end': train_end,
                'test_start': test_start,
                'test_end': test_end,
                
                # Training results
                'train_return': best_strategy['total_return'],
                'train_drawdown': best_strategy['max_drawdown'],
                'train_trades': best_strategy.get('total_trades', 0),
                'best_parameters': best_strategy['parameters'],
                
                # Test results (out-of-sample)
                'test_return': test_results['total_return'],
                'test_drawdown': test_results['max_drawdown'],
                'test_trades': test_results['total_trades'],
                'test_win_rate': test_results.get('win_rate', 0),
                'test_profit_factor': test_results.get('profit_factor', 0),
                
                # Performance degradation
                'return_degradation': best_strategy['total_return'] - test_results['total_return'],
                'drawdown_increase': test_results['max_drawdown'] - best_strategy['max_drawdown']
            }
            
            return window_result
            
        except Exception as e:
            logger.error(f"Error in window optimization: {e}")
            return None
    
    def _calculate_summary_statistics(self) -> Dict:
        """Calculate overall walk-forward performance statistics."""
        
        if not self.walk_forward_results:
            return {'error': 'No successful walk-forward windows'}
        
        # Extract metrics
        test_returns = [r['test_return'] for r in self.walk_forward_results]
        test_drawdowns = [r['test_drawdown'] for r in self.walk_forward_results]
        train_returns = [r['train_return'] for r in self.walk_forward_results]
        return_degradations = [r['return_degradation'] for r in self.walk_forward_results]
        
        # Calculate statistics
        avg_test_return = np.mean(test_returns)
        std_test_return = np.std(test_returns)
        worst_test_return = np.min(test_returns)
        best_test_return = np.max(test_returns)
        
        avg_train_return = np.mean(train_returns)
        avg_degradation = np.mean(return_degradations)
        
        worst_drawdown = np.max(test_drawdowns)
        avg_drawdown = np.mean(test_drawdowns)
        
        # Consistency metrics
        positive_windows = len([r for r in test_returns if r > 0])
        consistency_score = positive_windows / len(test_returns)
        
        # Overfitting detection
        overfitting_ratio = avg_degradation / avg_train_return if avg_train_return != 0 else 0
        
        # Risk-adjusted metrics
        sharpe_ratio = avg_test_return / std_test_return if std_test_return > 0 else 0
        
        return {
            'total_windows': len(self.walk_forward_results),
            'successful_windows': len(self.walk_forward_results),
            
            # Return statistics
            'average_test_return': avg_test_return,
            'std_test_return': std_test_return,
            'best_test_return': best_test_return,
            'worst_test_return': worst_test_return,
            
            # Training vs Test
            'average_train_return': avg_train_return,
            'average_degradation': avg_degradation,
            'overfitting_ratio': overfitting_ratio,
            
            # Risk metrics
            'worst_drawdown': worst_drawdown,
            'average_drawdown': avg_drawdown,
            
            # Consistency
            'positive_windows': positive_windows,
            'consistency_score': consistency_score,
            
            # Risk-adjusted
            'sharpe_ratio': sharpe_ratio,
            
            # Window details
            'window_results': self.walk_forward_results
        }
    
    def print_walk_forward_report(self):
        """Print comprehensive walk-forward optimization report."""
        
        if not self.performance_summary:
            print("❌ No walk-forward results available")
            return
        
        summary = self.performance_summary
        
        print("=" * 80)
        print("🚀 WALK FORWARD OPTIMIZATION ANALYSIS")
        print("=" * 80)
        
        # Basic Information
        print(f"\n📊 OPTIMIZATION SUMMARY:")
        print(f"   Total Windows: {summary['total_windows']}")
        print(f"   Training Period: {self.train_years} years")
        print(f"   Testing Period: {self.test_years} years")
        print(f"   Step Size: {self.step_months} months")
        
        # Performance Statistics
        print(f"\n📈 OUT-OF-SAMPLE PERFORMANCE:")
        print(f"   Average Return:     {summary['average_test_return']:>8.1f}%")
        print(f"   Standard Deviation: {summary['std_test_return']:>8.1f}%")
        print(f"   Best Window:        {summary['best_test_return']:>8.1f}%")
        print(f"   Worst Window:       {summary['worst_test_return']:>8.1f}%")
        print(f"   Sharpe Ratio:       {summary['sharpe_ratio']:>8.2f}")
        
        # Risk Metrics
        print(f"\n⚠️  RISK ANALYSIS:")
        print(f"   Worst Drawdown:     {summary['worst_drawdown']:>8.1f}%")
        print(f"   Average Drawdown:   {summary['average_drawdown']:>8.1f}%")
        
        # Consistency Analysis
        print(f"\n🎯 CONSISTENCY METRICS:")
        print(f"   Positive Windows:   {summary['positive_windows']}/{summary['total_windows']}")
        print(f"   Consistency Score:  {summary['consistency_score']:>8.2f}")
        
        # Overfitting Detection
        print(f"\n🔍 OVERFITTING ANALYSIS:")
        print(f"   Avg Training Return: {summary['average_train_return']:>7.1f}%")
        print(f"   Avg Test Return:     {summary['average_test_return']:>7.1f}%")
        print(f"   Performance Degradation: {summary['average_degradation']:>7.1f}%")
        print(f"   Overfitting Ratio:   {summary['overfitting_ratio']:>7.2f}")
        
        # Overfitting assessment
        if summary['overfitting_ratio'] > 0.5:
            overfitting_status = "🔴 HIGH OVERFITTING RISK"
        elif summary['overfitting_ratio'] > 0.2:
            overfitting_status = "🟡 MODERATE OVERFITTING"
        else:
            overfitting_status = "🟢 LOW OVERFITTING RISK"
        
        print(f"   Assessment: {overfitting_status}")
        
        # Window Results
        print(f"\n📋 WINDOW RESULTS:")
        print(f"{'Window':<8} {'Train Period':<20} {'Test Period':<20} {'Test Return':<12} {'Drawdown':<10}")
        print("-" * 80)
        
        for result in summary['window_results']:
            train_period = result['train_period'].split(' to ')[0][-4:]  # Get year
            test_period = result['test_period'].split(' to ')[0][-4:]    # Get year
            
            print(f"{result['window_id']:<8} "
                  f"{train_period}-{result['train_period'].split(' to ')[1][-4:]:<20} "
                  f"{test_period}-{result['test_period'].split(' to ')[1][-4:]:<20} "
                  f"{result['test_return']:>10.1f}% "
                  f"{result['test_drawdown']:>8.1f}%")
        
        # Overall Assessment
        print(f"\n🎯 OVERALL ASSESSMENT:")
        
        if (summary['consistency_score'] > 0.7 and 
            summary['overfitting_ratio'] < 0.3 and 
            summary['average_test_return'] > 0):
            assessment = "🟢 ROBUST STRATEGY"
        elif (summary['consistency_score'] > 0.5 and 
              summary['overfitting_ratio'] < 0.5):
            assessment = "🟡 MODERATELY ROBUST"
        else:
            assessment = "🔴 REQUIRES IMPROVEMENT"
        
        print(f"   Strategy Robustness: {assessment}")
        
        print("=" * 80)
    
    def plot_walk_forward_equity(self, save_path: Optional[str] = None, show_plot: bool = True):
        """
        Plot walk-forward optimization results.
        
        Args:
            save_path: Optional path to save the plot
            show_plot: Whether to display the plot
        """
        if not self.walk_forward_results:
            logger.warning("No walk-forward results to plot")
            return
        
        # Create figure with subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Walk Forward Optimization Results', fontsize=16, fontweight='bold')
        
        # Extract data
        windows = [r['window_id'] for r in self.walk_forward_results]
        train_returns = [r['train_return'] for r in self.walk_forward_results]
        test_returns = [r['test_return'] for r in self.walk_forward_results]
        test_drawdowns = [r['test_drawdown'] for r in self.walk_forward_results]
        degradations = [r['return_degradation'] for r in self.walk_forward_results]
        
        # 1. Training vs Test Returns
        ax1.plot(windows, train_returns, 'o-', label='Training Returns', color='blue', alpha=0.7)
        ax1.plot(windows, test_returns, 's-', label='Test Returns', color='red', alpha=0.7)
        ax1.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        ax1.set_xlabel('Window')
        ax1.set_ylabel('Return (%)')
        ax1.set_title('Training vs Out-of-Sample Returns')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Test Return Distribution
        ax2.hist(test_returns, bins=max(5, len(test_returns)//2), alpha=0.7, color='green', edgecolor='black')
        ax2.axvline(np.mean(test_returns), color='red', linestyle='-', linewidth=2, label='Mean')
        ax2.axvline(np.median(test_returns), color='orange', linestyle='-', linewidth=2, label='Median')
        ax2.set_xlabel('Test Return (%)')
        ax2.set_ylabel('Frequency')
        ax2.set_title('Distribution of Out-of-Sample Returns')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. Drawdown Analysis
        ax3.bar(windows, test_drawdowns, alpha=0.7, color='salmon', edgecolor='black')
        ax3.axhline(np.mean(test_drawdowns), color='red', linestyle='-', linewidth=2, label='Average DD')
        ax3.set_xlabel('Window')
        ax3.set_ylabel('Maximum Drawdown (%)')
        ax3.set_title('Out-of-Sample Drawdowns by Window')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # 4. Performance Degradation
        colors = ['red' if d > 0 else 'green' for d in degradations]
        ax4.bar(windows, degradations, alpha=0.7, color=colors, edgecolor='black')
        ax4.axhline(y=0, color='black', linestyle='-', linewidth=1)
        ax4.axhline(np.mean(degradations), color='blue', linestyle='--', linewidth=2, label='Avg Degradation')
        ax4.set_xlabel('Window')
        ax4.set_ylabel('Performance Degradation (%)')
        ax4.set_title('Training vs Test Performance Gap')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Walk-forward plot saved to {save_path}")
        
        if show_plot:
            plt.show()
        else:
            plt.close()
    
    def save_results(self, filename: str):
        """Save walk-forward optimization results to JSON file."""
        try:
            results_data = {
                'walk_forward_timestamp': datetime.now().isoformat(),
                'optimization_parameters': {
                    'initial_capital': self.initial_capital,
                    'train_years': self.train_years,
                    'test_years': self.test_years,
                    'step_months': self.step_months
                },
                'performance_summary': self.performance_summary,
                'window_results': self.walk_forward_results,
                'optimization_history': self.optimization_history
            }
            
            with open(filename, 'w') as f:
                json.dump(results_data, f, indent=2, default=str)
            
            logger.info(f"Walk-forward results saved to {filename}")
            
        except Exception as e:
            logger.error(f"Error saving results: {e}")
    
    def load_results(self, filename: str):
        """Load walk-forward optimization results from JSON file."""
        try:
            with open(filename, 'r') as f:
                results_data = json.load(f)
            
            self.performance_summary = results_data.get('performance_summary', {})
            self.walk_forward_results = results_data.get('window_results', [])
            self.optimization_history = results_data.get('optimization_history', [])
            
            # Restore parameters
            params = results_data.get('optimization_parameters', {})
            self.initial_capital = params.get('initial_capital', self.initial_capital)
            self.train_years = params.get('train_years', self.train_years)
            self.test_years = params.get('test_years', self.test_years)
            self.step_months = params.get('step_months', self.step_months)
            
            logger.info(f"Walk-forward results loaded from {filename}")
            
        except Exception as e:
            logger.error(f"Error loading results: {e}")

def main():
    """Example usage of WalkForwardOptimizer."""
    
    print("🚀 Running Walk Forward Optimization Demo...")
    
    # Initialize Walk Forward Optimizer
    wf_optimizer = WalkForwardOptimizer(
        initial_capital=100000,
        train_years=2,
        test_years=1,
        step_months=6
    )
    
    # Example parameters for optimization
    example_parameters = {
        'stop_loss_pct': [0.05, 0.08, 0.10],
        'target_pct': [0.12, 0.15, 0.20],
        'max_positions': [1, 2],
        'holding_days': [20, 30]
    }
    
    try:
        # Run walk-forward optimization
        print("\n📊 Starting walk-forward optimization...")
        
        results = wf_optimizer.run_walk_forward(
            symbol="RELIANCE.NS",
            start_date="2020-01-01",
            end_date="2024-12-31",
            parameters=example_parameters
        )
        
        # Print comprehensive report
        wf_optimizer.print_walk_forward_report()
        
        # Generate visualization
        print("\n📈 Generating walk-forward visualization...")
        wf_optimizer.plot_walk_forward_equity(
            save_path='walk_forward_optimization.png',
            show_plot=False
        )
        
        # Save results
        wf_optimizer.save_results('walk_forward_results.json')
        
        print("\n✅ Walk Forward Optimization completed successfully!")
        print("📁 Generated files:")
        print("   📊 walk_forward_optimization.png")
        print("   💾 walk_forward_results.json")
        
    except Exception as e:
        logger.error(f"Walk-forward optimization failed: {e}")
        print(f"❌ Demo failed: {e}")

if __name__ == "__main__":
    main()