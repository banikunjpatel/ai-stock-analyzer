#!/usr/bin/env python3
"""
Monte Carlo Risk Simulation Engine for AI Stock Analyzer

This module evaluates trading strategy robustness using Monte Carlo simulations
based on historical trade results from the BacktestEngine.

Features:
- Monte Carlo simulation with random trade shuffling
- Risk metrics calculation (drawdown, probability of loss)
- Equity curve analysis and visualization
- Statistical distribution analysis
- Comprehensive reporting

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import logging
from typing import List, Dict, Tuple, Optional
import random
from datetime import datetime
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MonteCarloEngine:
    """
    Monte Carlo Risk Simulation Engine for evaluating trading strategy robustness.
    
    This engine takes historical trade results and runs thousands of simulations
    by randomly shuffling the order of trades to assess the range of possible
    outcomes and risk metrics.
    
    Features:
    - Random trade sequence simulation
    - Drawdown analysis
    - Return distribution analysis
    - Risk probability calculations
    - Visualization and reporting
    """
    
    def __init__(self, 
                 initial_capital: float = 100000,
                 num_simulations: int = 10000):
        """
        Initialize the Monte Carlo Engine.
        
        Args:
            initial_capital: Starting capital for simulations
            num_simulations: Number of Monte Carlo simulations to run
        """
        self.initial_capital = initial_capital
        self.num_simulations = num_simulations
        
        # Simulation results storage
        self.simulation_results = []
        self.equity_curves = []
        self.final_capitals = []
        self.max_drawdowns = []
        
        # Summary statistics
        self.results_summary = {}
        
        logger.info(f"MonteCarloEngine initialized (Capital: ₹{initial_capital:,.0f}, Simulations: {num_simulations:,})")
    
    def run_simulation(self, trades: List[Dict]) -> Dict:
        """
        Run Monte Carlo simulation on historical trade results.
        
        Args:
            trades: List of trade dictionaries with 'profit_percent' key
                   Example: [{"profit_percent": 5.2}, {"profit_percent": -3.1}]
        
        Returns:
            Dictionary containing simulation results and statistics
        """
        if not trades:
            raise ValueError("No trades provided for simulation")
        
        logger.info(f"Starting Monte Carlo simulation with {len(trades)} trades")
        
        # Extract trade returns
        returns = [trade["profit_percent"] for trade in trades]
        
        if not returns:
            raise ValueError("No profit_percent data found in trades")
        
        # Reset previous results
        self.simulation_results = []
        self.equity_curves = []
        self.final_capitals = []
        self.max_drawdowns = []
        
        # Run simulations
        logger.info(f"Running {self.num_simulations:,} Monte Carlo simulations...")
        
        for sim_num in range(self.num_simulations):
            # Randomly shuffle trade returns
            shuffled_returns = returns.copy()
            random.shuffle(shuffled_returns)
            
            # Simulate equity curve
            equity_curve, final_capital, max_drawdown = self._simulate_equity_curve(shuffled_returns)
            
            # Store results
            self.equity_curves.append(equity_curve)
            self.final_capitals.append(final_capital)
            self.max_drawdowns.append(max_drawdown)
            
            # Progress logging
            if (sim_num + 1) % 1000 == 0:
                logger.info(f"Completed {sim_num + 1:,}/{self.num_simulations:,} simulations")
        
        # Calculate summary statistics
        self.results_summary = self._calculate_summary_statistics()
        
        logger.info("Monte Carlo simulation completed successfully")
        return self.results_summary
    
    def _simulate_equity_curve(self, returns: List[float]) -> Tuple[List[float], float, float]:
        """
        Simulate single equity curve from trade returns.
        
        Args:
            returns: List of trade return percentages
            
        Returns:
            Tuple of (equity_curve, final_capital, max_drawdown)
        """
        capital = self.initial_capital
        equity_curve = [capital]
        
        # Apply each trade return
        for return_pct in returns:
            capital = capital * (1 + return_pct / 100)
            equity_curve.append(capital)
        
        # Calculate maximum drawdown
        max_drawdown = self.calculate_drawdown(equity_curve)
        
        return equity_curve, capital, max_drawdown
    
    def calculate_drawdown(self, equity_curve: List[float]) -> float:
        """
        Calculate maximum drawdown from equity curve.
        
        Args:
            equity_curve: List of capital values over time
            
        Returns:
            Maximum drawdown as percentage (positive value)
        """
        if len(equity_curve) < 2:
            return 0.0
        
        peak = equity_curve[0]
        max_drawdown = 0.0
        
        for value in equity_curve[1:]:
            if value > peak:
                peak = value
            else:
                drawdown = (peak - value) / peak
                max_drawdown = max(max_drawdown, drawdown)
        
        return max_drawdown * 100  # Return as percentage
    
    def _calculate_summary_statistics(self) -> Dict:
        """Calculate comprehensive summary statistics from simulation results."""
        
        # Convert final capitals to returns
        final_returns = [(capital - self.initial_capital) / self.initial_capital * 100 
                        for capital in self.final_capitals]
        
        # Basic statistics
        average_return = np.mean(final_returns)
        median_return = np.median(final_returns)
        std_return = np.std(final_returns)
        
        # Extreme values
        best_return = np.max(final_returns)
        worst_return = np.min(final_returns)
        
        # Risk metrics
        probability_of_loss = len([r for r in final_returns if r < 0]) / len(final_returns) * 100
        avg_max_drawdown = np.mean(self.max_drawdowns)
        worst_drawdown = np.max(self.max_drawdowns)
        
        # Percentiles
        percentiles = np.percentile(final_returns, [5, 10, 25, 75, 90, 95])
        
        # Value at Risk (VaR)
        var_95 = np.percentile(final_returns, 5)  # 95% VaR
        var_99 = np.percentile(final_returns, 1)  # 99% VaR
        
        # Expected Shortfall (Conditional VaR)
        returns_below_var95 = [r for r in final_returns if r <= var_95]
        expected_shortfall_95 = np.mean(returns_below_var95) if returns_below_var95 else var_95
        
        # Sharpe ratio approximation (assuming risk-free rate = 0)
        sharpe_ratio = average_return / std_return if std_return > 0 else 0
        
        # Sortino ratio (downside deviation)
        negative_returns = [r for r in final_returns if r < 0]
        downside_deviation = np.std(negative_returns) if negative_returns else 0
        sortino_ratio = average_return / downside_deviation if downside_deviation > 0 else 0
        
        return {
            "simulation_count": self.num_simulations,
            "initial_capital": self.initial_capital,
            
            # Return statistics
            "average_return": average_return,
            "median_return": median_return,
            "std_return": std_return,
            "best_return": best_return,
            "worst_return": worst_return,
            
            # Risk metrics
            "probability_of_loss": probability_of_loss,
            "avg_max_drawdown": avg_max_drawdown,
            "worst_drawdown": worst_drawdown,
            
            # Value at Risk
            "var_95": var_95,
            "var_99": var_99,
            "expected_shortfall_95": expected_shortfall_95,
            
            # Risk-adjusted returns
            "sharpe_ratio": sharpe_ratio,
            "sortino_ratio": sortino_ratio,
            
            # Percentiles
            "percentile_5": percentiles[0],
            "percentile_10": percentiles[1],
            "percentile_25": percentiles[2],
            "percentile_75": percentiles[3],
            "percentile_90": percentiles[4],
            "percentile_95": percentiles[5],
            
            # Final capital statistics
            "avg_final_capital": np.mean(self.final_capitals),
            "median_final_capital": np.median(self.final_capitals),
            "min_final_capital": np.min(self.final_capitals),
            "max_final_capital": np.max(self.final_capitals)
        }
    
    def plot_equity_distribution(self, save_path: Optional[str] = None, show_plot: bool = True):
        """
        Plot histogram of final capital values and return distribution.
        
        Args:
            save_path: Optional path to save the plot
            show_plot: Whether to display the plot
        """
        if not self.final_capitals:
            logger.warning("No simulation results to plot. Run simulation first.")
            return
        
        # Create figure with subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Monte Carlo Simulation Results', fontsize=16, fontweight='bold')
        
        # Determine appropriate number of bins based on data range and uniqueness
        unique_capitals = len(set(self.final_capitals))
        capital_range = max(self.final_capitals) - min(self.final_capitals)
        
        # Adaptive bin calculation
        if unique_capitals == 1 or capital_range == 0:
            bins_capital = 1
        else:
            bins_capital = min(50, max(10, unique_capitals // 2))
        
        # 1. Final Capital Distribution
        try:
            ax1.hist(self.final_capitals, bins=bins_capital, alpha=0.7, color='skyblue', edgecolor='black')
        except ValueError:
            # Fallback for edge cases
            ax1.hist(self.final_capitals, bins='auto', alpha=0.7, color='skyblue', edgecolor='black')
        
        ax1.axvline(self.initial_capital, color='red', linestyle='--', linewidth=2, label='Initial Capital')
        ax1.axvline(np.mean(self.final_capitals), color='green', linestyle='-', linewidth=2, label='Mean')
        ax1.axvline(np.median(self.final_capitals), color='orange', linestyle='-', linewidth=2, label='Median')
        ax1.set_xlabel('Final Capital (₹)')
        ax1.set_ylabel('Frequency')
        ax1.set_title('Distribution of Final Capital Values')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Return Distribution
        returns = [(capital - self.initial_capital) / self.initial_capital * 100 
                  for capital in self.final_capitals]
        
        unique_returns = len(set(returns))
        return_range = max(returns) - min(returns)
        
        if unique_returns == 1 or return_range == 0:
            bins_returns = 1
        else:
            bins_returns = min(50, max(10, unique_returns // 2))
        
        try:
            ax2.hist(returns, bins=bins_returns, alpha=0.7, color='lightgreen', edgecolor='black')
        except ValueError:
            ax2.hist(returns, bins='auto', alpha=0.7, color='lightgreen', edgecolor='black')
        
        ax2.axvline(0, color='red', linestyle='--', linewidth=2, label='Break-even')
        ax2.axvline(np.mean(returns), color='blue', linestyle='-', linewidth=2, label='Mean Return')
        ax2.set_xlabel('Total Return (%)')
        ax2.set_ylabel('Frequency')
        ax2.set_title('Distribution of Total Returns')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. Drawdown Distribution
        unique_drawdowns = len(set(self.max_drawdowns))
        drawdown_range = max(self.max_drawdowns) - min(self.max_drawdowns)
        
        if unique_drawdowns == 1 or drawdown_range == 0:
            bins_drawdown = 1
        else:
            bins_drawdown = min(50, max(10, unique_drawdowns // 2))
        
        try:
            ax3.hist(self.max_drawdowns, bins=bins_drawdown, alpha=0.7, color='salmon', edgecolor='black')
        except ValueError:
            ax3.hist(self.max_drawdowns, bins='auto', alpha=0.7, color='salmon', edgecolor='black')
        
        ax3.axvline(np.mean(self.max_drawdowns), color='darkred', linestyle='-', linewidth=2, label='Mean DD')
        ax3.axvline(np.percentile(self.max_drawdowns, 95), color='red', linestyle='--', linewidth=2, label='95th Percentile')
        ax3.set_xlabel('Maximum Drawdown (%)')
        ax3.set_ylabel('Frequency')
        ax3.set_title('Distribution of Maximum Drawdowns')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # 4. Sample Equity Curves
        sample_indices = random.sample(range(len(self.equity_curves)), min(20, len(self.equity_curves)))
        for i in sample_indices:
            ax4.plot(self.equity_curves[i], alpha=0.3, linewidth=0.8)
        
        # Plot mean equity curve
        if len(self.equity_curves) > 0:
            mean_curve = np.mean(self.equity_curves, axis=0)
            ax4.plot(mean_curve, color='red', linewidth=3, label='Mean Equity Curve')
        
        ax4.axhline(self.initial_capital, color='black', linestyle='--', alpha=0.7, label='Initial Capital')
        ax4.set_xlabel('Trade Number')
        ax4.set_ylabel('Capital (₹)')
        ax4.set_title('Sample Equity Curves')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Plot saved to {save_path}")
        
        if show_plot:
            plt.show()
        else:
            plt.close()
    
    def print_monte_carlo_report(self):
        """Print comprehensive Monte Carlo simulation report."""
        
        if not self.results_summary:
            logger.warning("No simulation results available. Run simulation first.")
            return
        
        print("=" * 70)
        print("🎲 MONTE CARLO SIMULATION RESULTS")
        print("=" * 70)
        
        # Basic Information
        print(f"\n📊 SIMULATION PARAMETERS:")
        print(f"   Simulations: {self.results_summary['simulation_count']:,}")
        print(f"   Initial Capital: ₹{self.results_summary['initial_capital']:,.0f}")
        
        # Return Statistics
        print(f"\n📈 RETURN STATISTICS:")
        print(f"   Average Return: {self.results_summary['average_return']:>8.1f}%")
        print(f"   Median Return:  {self.results_summary['median_return']:>8.1f}%")
        print(f"   Std Deviation:  {self.results_summary['std_return']:>8.1f}%")
        print(f"   Best Case:      {self.results_summary['best_return']:>8.1f}%")
        print(f"   Worst Case:     {self.results_summary['worst_return']:>8.1f}%")
        
        # Risk Metrics
        print(f"\n⚠️  RISK METRICS:")
        print(f"   Probability of Loss:     {self.results_summary['probability_of_loss']:>6.1f}%")
        print(f"   Average Max Drawdown:    {self.results_summary['avg_max_drawdown']:>6.1f}%")
        print(f"   Worst Drawdown:          {self.results_summary['worst_drawdown']:>6.1f}%")
        
        # Value at Risk
        print(f"\n📉 VALUE AT RISK:")
        print(f"   95% VaR:                 {self.results_summary['var_95']:>6.1f}%")
        print(f"   99% VaR:                 {self.results_summary['var_99']:>6.1f}%")
        print(f"   Expected Shortfall (95%): {self.results_summary['expected_shortfall_95']:>6.1f}%")
        
        # Risk-Adjusted Returns
        print(f"\n📊 RISK-ADJUSTED METRICS:")
        print(f"   Sharpe Ratio:            {self.results_summary['sharpe_ratio']:>6.2f}")
        print(f"   Sortino Ratio:           {self.results_summary['sortino_ratio']:>6.2f}")
        
        # Percentiles
        print(f"\n📋 RETURN PERCENTILES:")
        print(f"   5th Percentile:          {self.results_summary['percentile_5']:>6.1f}%")
        print(f"   25th Percentile:         {self.results_summary['percentile_25']:>6.1f}%")
        print(f"   75th Percentile:         {self.results_summary['percentile_75']:>6.1f}%")
        print(f"   95th Percentile:         {self.results_summary['percentile_95']:>6.1f}%")
        
        # Capital Statistics
        print(f"\n💰 FINAL CAPITAL STATISTICS:")
        print(f"   Average Final Capital:   ₹{self.results_summary['avg_final_capital']:>10,.0f}")
        print(f"   Median Final Capital:    ₹{self.results_summary['median_final_capital']:>10,.0f}")
        print(f"   Minimum Final Capital:   ₹{self.results_summary['min_final_capital']:>10,.0f}")
        print(f"   Maximum Final Capital:   ₹{self.results_summary['max_final_capital']:>10,.0f}")
        
        # Risk Assessment
        print(f"\n🎯 RISK ASSESSMENT:")
        prob_loss = self.results_summary['probability_of_loss']
        avg_dd = self.results_summary['avg_max_drawdown']
        
        if prob_loss < 10 and avg_dd < 15:
            risk_level = "🟢 LOW RISK"
        elif prob_loss < 25 and avg_dd < 25:
            risk_level = "🟡 MODERATE RISK"
        else:
            risk_level = "🔴 HIGH RISK"
        
        print(f"   Overall Risk Level: {risk_level}")
        
        print("=" * 70)
    
    def save_results(self, filename: str):
        """Save simulation results to JSON file."""
        try:
            results_data = {
                'monte_carlo_timestamp': datetime.now().isoformat(),
                'simulation_parameters': {
                    'initial_capital': self.initial_capital,
                    'num_simulations': self.num_simulations
                },
                'summary_statistics': self.results_summary,
                'sample_equity_curves': self.equity_curves[:100],  # Save first 100 curves
                'final_capitals_sample': self.final_capitals[:1000]  # Save first 1000 results
            }
            
            with open(filename, 'w') as f:
                json.dump(results_data, f, indent=2, default=str)
            
            logger.info(f"Monte Carlo results saved to {filename}")
            
        except Exception as e:
            logger.error(f"Error saving results: {e}")
    
    def load_results(self, filename: str):
        """Load simulation results from JSON file."""
        try:
            with open(filename, 'r') as f:
                results_data = json.load(f)
            
            self.results_summary = results_data.get('summary_statistics', {})
            self.equity_curves = results_data.get('sample_equity_curves', [])
            self.final_capitals = results_data.get('final_capitals_sample', [])
            
            # Restore parameters
            params = results_data.get('simulation_parameters', {})
            self.initial_capital = params.get('initial_capital', self.initial_capital)
            self.num_simulations = params.get('num_simulations', self.num_simulations)
            
            logger.info(f"Monte Carlo results loaded from {filename}")
            
        except Exception as e:
            logger.error(f"Error loading results: {e}")

def main():
    """Example usage of MonteCarloEngine."""
    
    # Example trade data (would normally come from BacktestEngine)
    example_trades = [
        {"profit_percent": 5.2}, {"profit_percent": -3.1}, {"profit_percent": 7.4},
        {"profit_percent": -2.0}, {"profit_percent": 4.8}, {"profit_percent": -1.5},
        {"profit_percent": 6.1}, {"profit_percent": -4.2}, {"profit_percent": 3.7},
        {"profit_percent": -2.8}, {"profit_percent": 8.3}, {"profit_percent": -1.9},
        {"profit_percent": 2.4}, {"profit_percent": -3.6}, {"profit_percent": 5.9},
        {"profit_percent": -2.1}, {"profit_percent": 4.5}, {"profit_percent": -1.8},
        {"profit_percent": 7.2}, {"profit_percent": -3.4}, {"profit_percent": 3.1},
        {"profit_percent": -2.7}, {"profit_percent": 6.8}, {"profit_percent": -1.6},
        {"profit_percent": 4.9}, {"profit_percent": -2.3}, {"profit_percent": 5.7},
        {"profit_percent": -3.8}, {"profit_percent": 2.8}, {"profit_percent": -1.4}
    ]
    
    print("🚀 Running Monte Carlo Risk Simulation Demo...")
    
    # Initialize Monte Carlo Engine
    mc_engine = MonteCarloEngine(
        initial_capital=100000,
        num_simulations=5000  # Reduced for demo
    )
    
    # Run simulation
    results = mc_engine.run_simulation(example_trades)
    
    # Print comprehensive report
    mc_engine.print_monte_carlo_report()
    
    # Plot results
    print("\n📊 Generating visualization...")
    mc_engine.plot_equity_distribution(save_path='monte_carlo_results.png', show_plot=False)
    
    # Save results
    mc_engine.save_results('monte_carlo_simulation.json')
    
    print("\n✅ Monte Carlo simulation completed successfully!")

if __name__ == "__main__":
    main()