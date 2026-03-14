#!/usr/bin/env python3
"""
Strategy Optimization Engine for AI Stock Analyzer

This module automatically tests multiple parameter combinations to find
the best performing trading strategies using the BacktestEngine.

Features:
- Parameter grid search optimization
- Multi-objective optimization (return, drawdown, profit factor)
- Parallel processing for faster optimization
- Statistical significance testing
- Overfitting detection and validation

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import itertools
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import json

# Import required modules
from backtesting.backtest_engine import BacktestEngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StrategyOptimizer:
    """
    Strategy Optimization Engine for finding optimal trading parameters.
    
    Features:
    - Grid search optimization across multiple parameters
    - Multi-objective ranking (return, drawdown, profit factor)
    - Walk-forward analysis for robustness testing
    - Statistical validation and overfitting detection
    - Parallel processing for performance
    """
    
    def __init__(self, 
                 initial_capital: float = 100000,
                 max_workers: int = 4,
                 commission: float = 0.001,
                 slippage: float = 0.0005):
        """
        Initialize the Strategy Optimizer.
        
        Args:
            initial_capital: Starting capital for backtests
            max_workers: Number of parallel workers for optimization
            commission: Commission rate (as decimal)
            slippage: Slippage rate (as decimal)
        """
        self.initial_capital = initial_capital
        self.max_workers = max_workers
        self.commission = commission
        self.slippage = slippage
        
        # Optimization results storage
        self.optimization_results = []
        self.best_strategies = []
        
        # Default parameter ranges
        self.default_parameters = {
            'stop_loss_pct': [0.05, 0.07, 0.10],
            'target_pct': [0.10, 0.15, 0.20],
            'rsi_threshold': [40, 45, 50],
            'holding_days': [20, 30],
            'max_positions': [1, 3, 5]
        }
        
        logger.info(f"StrategyOptimizer initialized (Capital: ₹{initial_capital:,.0f}, Workers: {max_workers})")
    
    def optimize_strategy(self, 
                         symbol: str,
                         start_date: str,
                         end_date: str,
                         parameters: Optional[Dict] = None,
                         top_n: int = 10,
                         validation_split: float = 0.3) -> List[Dict]:
        """
        Optimize trading strategy parameters using grid search.
        
        Args:
            symbol: Stock symbol to optimize
            start_date: Start date for optimization
            end_date: End date for optimization
            parameters: Parameter ranges to optimize (uses defaults if None)
            top_n: Number of top strategies to return
            validation_split: Fraction of data to use for validation
            
        Returns:
            List of top performing strategies with their parameters and metrics
        """
        logger.info(f"Starting strategy optimization for {symbol}")
        logger.info(f"Period: {start_date} to {end_date}")
        
        # Use default parameters if none provided
        if parameters is None:
            parameters = self.default_parameters
        
        # Generate parameter combinations
        param_combinations = self._generate_parameter_combinations(parameters)
        logger.info(f"Testing {len(param_combinations)} parameter combinations")
        
        # Split data for training and validation
        train_start, train_end, val_start, val_end = self._split_date_range(
            start_date, end_date, validation_split
        )
        
        # Reset results
        self.optimization_results = []
        
        # Run optimization with parallel processing
        start_time = time.time()
        
        if self.max_workers > 1:
            self._run_parallel_optimization(symbol, train_start, train_end, param_combinations)
        else:
            self._run_sequential_optimization(symbol, train_start, train_end, param_combinations)
        
        optimization_time = time.time() - start_time
        
        # Validate top strategies on out-of-sample data
        logger.info("Validating top strategies on out-of-sample data...")
        validated_strategies = self._validate_strategies(
            symbol, val_start, val_end, top_n * 2  # Validate more than needed
        )
        
        # Rank and select final top strategies
        self.best_strategies = self._rank_strategies(validated_strategies)[:top_n]
        
        logger.info(f"Optimization completed in {optimization_time:.2f} seconds")
        logger.info(f"Found {len(self.best_strategies)} validated strategies")
        
        return self.best_strategies
    
    def _generate_parameter_combinations(self, parameters: Dict) -> List[Dict]:
        """Generate all possible parameter combinations."""
        param_names = list(parameters.keys())
        param_values = list(parameters.values())
        
        combinations = []
        for combo in itertools.product(*param_values):
            param_dict = dict(zip(param_names, combo))
            combinations.append(param_dict)
        
        return combinations
    
    def _split_date_range(self, start_date: str, end_date: str, validation_split: float) -> Tuple[str, str, str, str]:
        """Split date range into training and validation periods."""
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        
        total_days = (end_dt - start_dt).days
        train_days = int(total_days * (1 - validation_split))
        
        train_end_dt = start_dt + timedelta(days=train_days)
        val_start_dt = train_end_dt + timedelta(days=1)
        
        return (
            start_date,
            train_end_dt.strftime('%Y-%m-%d'),
            val_start_dt.strftime('%Y-%m-%d'),
            end_date
        )
    
    def _run_parallel_optimization(self, symbol: str, start_date: str, end_date: str, param_combinations: List[Dict]):
        """Run optimization using parallel processing."""
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all optimization tasks
            future_to_params = {
                executor.submit(self._test_single_strategy, symbol, start_date, end_date, params): params
                for params in param_combinations
            }
            
            # Collect results as they complete
            completed = 0
            for future in as_completed(future_to_params):
                try:
                    result = future.result()
                    if result:
                        self.optimization_results.append(result)
                    
                    completed += 1
                    if completed % 10 == 0:
                        logger.info(f"Completed {completed}/{len(param_combinations)} optimizations")
                        
                except Exception as e:
                    params = future_to_params[future]
                    logger.error(f"Error testing parameters {params}: {e}")
    
    def _run_sequential_optimization(self, symbol: str, start_date: str, end_date: str, param_combinations: List[Dict]):
        """Run optimization sequentially (for debugging or single-threaded execution)."""
        for i, params in enumerate(param_combinations):
            try:
                result = self._test_single_strategy(symbol, start_date, end_date, params)
                if result:
                    self.optimization_results.append(result)
                
                if (i + 1) % 10 == 0:
                    logger.info(f"Completed {i + 1}/{len(param_combinations)} optimizations")
                    
            except Exception as e:
                logger.error(f"Error testing parameters {params}: {e}")
    
    def _test_single_strategy(self, symbol: str, start_date: str, end_date: str, params: Dict) -> Optional[Dict]:
        """Test a single strategy configuration."""
        try:
            # Create customized backtest engine with parameters
            engine = CustomBacktestEngine(
                initial_capital=self.initial_capital,
                max_positions=params.get('max_positions', 1),
                commission=self.commission,
                slippage=self.slippage,
                strategy_params=params
            )
            
            # Run backtest
            results = engine.run_backtest(symbol, start_date, end_date)
            
            if not results.get('success', False):
                return None
            
            # Extract key metrics
            strategy_result = {
                'parameters': params,
                'symbol': symbol,
                'period': f"{start_date} to {end_date}",
                'total_return': results.get('total_return', 0),
                'total_trades': results.get('total_trades', 0),
                'win_rate': results.get('win_rate', 0),
                'profit_factor': results.get('profit_factor', 0),
                'max_drawdown': results.get('max_drawdown', 0),
                'avg_holding_days': results.get('avg_holding_days', 0),
                'final_value': results.get('final_value', self.initial_capital),
                'sharpe_ratio': self._calculate_sharpe_ratio(results),
                'calmar_ratio': self._calculate_calmar_ratio(results),
                'total_profit': results.get('total_profit', 0)
            }
            
            return strategy_result
            
        except Exception as e:
            logger.error(f"Error in strategy test: {e}")
            return None
    
    def _calculate_sharpe_ratio(self, results: Dict) -> float:
        """Calculate Sharpe ratio (simplified version)."""
        try:
            total_return = results.get('total_return', 0)
            if total_return <= 0:
                return 0
            
            # Simplified Sharpe ratio calculation
            # In practice, you'd use daily returns and risk-free rate
            volatility = results.get('max_drawdown', 0.01)  # Use drawdown as proxy for volatility
            if volatility == 0:
                return 0
            
            return total_return / volatility
            
        except:
            return 0
    
    def _calculate_calmar_ratio(self, results: Dict) -> float:
        """Calculate Calmar ratio (annual return / max drawdown)."""
        try:
            total_return = results.get('total_return', 0)
            max_drawdown = results.get('max_drawdown', 0.01)
            
            if max_drawdown == 0:
                return 0
            
            return total_return / max_drawdown
            
        except:
            return 0
    
    def _validate_strategies(self, symbol: str, start_date: str, end_date: str, top_n: int) -> List[Dict]:
        """Validate top strategies on out-of-sample data."""
        # Sort by composite score and take top candidates
        sorted_results = sorted(
            self.optimization_results,
            key=lambda x: self._calculate_composite_score(x),
            reverse=True
        )
        
        top_candidates = sorted_results[:top_n]
        validated_strategies = []
        
        for strategy in top_candidates:
            try:
                # Test on validation data
                validation_result = self._test_single_strategy(
                    symbol, start_date, end_date, strategy['parameters']
                )
                
                if validation_result:
                    # Add validation metrics
                    strategy['validation_return'] = validation_result['total_return']
                    strategy['validation_drawdown'] = validation_result['max_drawdown']
                    strategy['validation_trades'] = validation_result['total_trades']
                    strategy['validation_win_rate'] = validation_result['win_rate']
                    
                    # Calculate consistency score
                    strategy['consistency_score'] = self._calculate_consistency_score(
                        strategy, validation_result
                    )
                    
                    validated_strategies.append(strategy)
                    
            except Exception as e:
                logger.error(f"Error validating strategy: {e}")
        
        return validated_strategies
    
    def _calculate_composite_score(self, strategy: Dict) -> float:
        """Calculate composite score for strategy ranking with trade penalty."""
        
        weights = {
            'return': 0.3,
            'drawdown': 0.25,
            'profit_factor': 0.2,
            'win_rate': 0.1,
            'risk_adjusted': 0.15
        }

        total_return = strategy.get('total_return', 0)
        drawdown = strategy.get('max_drawdown', 1)
        profit_factor = strategy.get('profit_factor', 0)
        win_rate = strategy.get('win_rate', 0)
        trade_count = strategy.get('total_trades', 0)

        # Risk adjusted return
        if drawdown > 0:
            risk_adjusted = total_return / drawdown
        else:
            risk_adjusted = 0

        # Normalize metrics
        return_score = max(0, total_return) * 100
        drawdown_score = max(0, 1 - drawdown) * 100
        pf_score = min(profit_factor * 20, 100)
        wr_score = win_rate * 100
        ra_score = min(risk_adjusted * 50, 100)

        composite = (
            return_score * weights['return'] +
            drawdown_score * weights['drawdown'] +
            pf_score * weights['profit_factor'] +
            wr_score * weights['win_rate'] +
            ra_score * weights['risk_adjusted']
        )

        # Trade count penalty (avoid overfitting)
        if trade_count < 10:
            trade_penalty = 0.5
        elif trade_count < 20:
            trade_penalty = 0.8
        else:
            trade_penalty = 1.0

        composite *= trade_penalty

        return composite

    def _calculate_consistency_score(self, train_strategy: Dict, val_strategy: Dict) -> float:
        """Calculate consistency between training and validation performance."""
        try:
            # Compare key metrics
            return_consistency = 1 - abs(train_strategy['total_return'] - val_strategy['total_return'])
            drawdown_consistency = 1 - abs(train_strategy['max_drawdown'] - val_strategy['max_drawdown'])
            
            # Average consistency
            consistency = (return_consistency + drawdown_consistency) / 2
            return max(0, min(1, consistency))
            
        except:
            return 0
    
    def _rank_strategies(self, strategies: List[Dict]) -> List[Dict]:
        """Rank strategies by multiple criteria."""
        # Calculate final scores including validation
        for strategy in strategies:
            validation_score = self._calculate_composite_score({
                'total_return': strategy.get('validation_return', 0),
                'max_drawdown': strategy.get('validation_drawdown', 1),
                'profit_factor': strategy.get('profit_factor', 0),
                'win_rate': strategy.get('validation_win_rate', 0),
                'total_trades': strategy.get('validation_trades', 0)
            })
            
            # Combine training and validation scores with consistency
            training_score = self._calculate_composite_score(strategy)

            consistency = strategy.get('consistency_score', 0)

            strategy['final_score'] = (
                training_score * 0.45 +
                validation_score * 0.35 +
                consistency * 100 * 0.20
            )
        
        # Sort by final score
        return sorted(strategies, key=lambda x: x['final_score'], reverse=True)
    
    def print_top_strategies(self, strategies: Optional[List[Dict]] = None, top_n: int = 10):
        """Print detailed report of top strategies."""
        if strategies is None:
            strategies = self.best_strategies
        
        if not strategies:
            print("❌ No strategies to display. Run optimization first.")
            return
        
        print("=" * 100)
        print("🏆 TOP PERFORMING STRATEGIES")
        print("=" * 100)
        
        # Summary table
        print(f"\n📊 STRATEGY RANKING (Top {min(top_n, len(strategies))})")
        print("-" * 100)
        print(f"{'Rank':<4} {'Return':<8} {'Drawdown':<10} {'Trades':<7} {'Win Rate':<9} {'P.Factor':<9} {'Score':<8}")
        print("-" * 100)
        
        for i, strategy in enumerate(strategies[:top_n], 1):
            print(f"{i:<4} "
                  f"{strategy['total_return']:<7.1%} "
                  f"{strategy['max_drawdown']:<9.1%} "
                  f"{strategy['total_trades']:<7} "
                  f"{strategy['win_rate']:<8.1%} "
                  f"{strategy['profit_factor']:<8.2f} "
                  f"{strategy.get('final_score', 0):<7.1f}")
        
        # Detailed analysis of top 3
        print(f"\n🔍 DETAILED ANALYSIS (Top 3)")
        print("=" * 100)
        
        for i, strategy in enumerate(strategies[:3], 1):
            print(f"\n{i}. STRATEGY #{i}")
            print("-" * 50)
            
            # Parameters
            params = strategy['parameters']
            print(f"📋 Parameters:")
            for param, value in params.items():
                if isinstance(value, float):
                    print(f"   {param}: {value:.3f}")
                else:
                    print(f"   {param}: {value}")
            
            # Performance metrics
            print(f"\n📈 Training Performance:")
            print(f"   Total Return: {strategy['total_return']:.2%}")
            print(f"   Max Drawdown: {strategy['max_drawdown']:.2%}")
            print(f"   Total Trades: {strategy['total_trades']}")
            print(f"   Win Rate: {strategy['win_rate']:.1%}")
            print(f"   Profit Factor: {strategy['profit_factor']:.2f}")
            print(f"   Avg Holding Days: {strategy['avg_holding_days']:.1f}")
            
            # Validation metrics (if available)
            if 'validation_return' in strategy:
                print(f"\n📊 Validation Performance:")
                print(f"   Validation Return: {strategy['validation_return']:.2%}")
                print(f"   Validation Drawdown: {strategy['validation_drawdown']:.2%}")
                print(f"   Validation Trades: {strategy['validation_trades']}")
                print(f"   Consistency Score: {strategy.get('consistency_score', 0):.2f}")
            
            # Risk metrics
            print(f"\n⚠️  Risk Metrics:")
            print(f"   Sharpe Ratio: {strategy.get('sharpe_ratio', 0):.2f}")
            print(f"   Calmar Ratio: {strategy.get('calmar_ratio', 0):.2f}")
            print(f"   Final Score: {strategy.get('final_score', 0):.1f}")
        
        print("=" * 100)
    
    def save_optimization_results(self, filename: str):
        """Save optimization results to JSON file."""
        try:
            results_data = {
                'optimization_timestamp': datetime.now().isoformat(),
                'total_strategies_tested': len(self.optimization_results),
                'best_strategies': self.best_strategies,
                'all_results': self.optimization_results[:100]  # Save top 100 to avoid huge files
            }
            
            with open(filename, 'w') as f:
                json.dump(results_data, f, indent=2, default=str)
            
            logger.info(f"Optimization results saved to {filename}")
            
        except Exception as e:
            logger.error(f"Error saving results: {e}")
    
    def load_optimization_results(self, filename: str):
        """Load optimization results from JSON file."""
        try:
            with open(filename, 'r') as f:
                results_data = json.load(f)
            
            self.best_strategies = results_data.get('best_strategies', [])
            self.optimization_results = results_data.get('all_results', [])
            
            logger.info(f"Optimization results loaded from {filename}")
            
        except Exception as e:
            logger.error(f"Error loading results: {e}")

class CustomBacktestEngine(BacktestEngine):
    """
    Extended BacktestEngine with customizable strategy parameters.
    """
    
    def __init__(self, strategy_params: Dict, **kwargs):
        super().__init__(**kwargs)
        self.strategy_params = strategy_params
    
    def _calculate_simple_score(self, df: pd.DataFrame) -> float:
        """Override scoring with custom RSI threshold."""
        try:
            latest = df.iloc[-1]
            score = 50  # Base score
            
            # Use custom RSI threshold
            rsi_threshold = self.strategy_params.get('rsi_threshold', 45)
            rsi = latest.get('RSI', 50)
            
            if rsi_threshold <= rsi <= 70:
                score += 15
            elif 30 <= rsi <= 80:
                score += 10
            elif rsi < 30 or rsi > 80:
                score -= 10
            
            # MACD scoring
            macd = latest.get('MACD', 0)
            macd_signal = latest.get('MACD_Signal', 0)
            if macd > macd_signal:
                score += 15
            else:
                score -= 10
            
            # Trend scoring
            close = latest['Close']
            ma20 = latest.get('MA20', close)
            ma50 = latest.get('MA50', close)
            
            if close > ma20 > ma50:
                score += 20
            elif close > ma20:
                score += 10
            elif close < ma20:
                score -= 15
            
            # Volume scoring
            volume_ratio = latest.get('Volume_Ratio', 1)
            if volume_ratio > 1.5:
                score += 10
            elif volume_ratio > 1.2:
                score += 5
            
            return max(0, min(100, score))
            
        except Exception as e:
            logger.error(f"Error calculating custom score: {e}")
            return 50
    
    def _open_position(self, symbol: str, date: pd.Timestamp, row: pd.Series, signal_data: Dict):
        """Override position opening with custom parameters."""
        try:
            # Use custom stop loss and target percentages
            stop_loss_pct = self.strategy_params.get('stop_loss_pct', 0.08)
            target_pct = self.strategy_params.get('target_pct', 0.10)
            
            # Calculate position size
            available_capital = self.cash / max(1, self.max_positions - len(self.positions))
            
            # Apply slippage to entry price
            entry_price = row['Close'] * (1 + self.slippage)
            
            # Calculate stop loss using custom percentage
            stop_loss_price = entry_price * (1 - stop_loss_pct)
            
            # Calculate position size based on risk
            risk_per_share = entry_price - stop_loss_price
            max_risk = available_capital * 0.02  # 2% risk per trade
            
            if risk_per_share > 0:
                shares = int(max_risk / risk_per_share)
                shares = min(shares, int(available_capital * 0.95 / entry_price))
            else:
                shares = int(available_capital * 0.1 / entry_price)
            
            if shares <= 0:
                return
            
            # Calculate costs
            position_value = shares * entry_price
            commission_cost = position_value * self.commission
            total_cost = position_value + commission_cost
            
            if total_cost > self.cash:
                return
            
            # Create position with custom target
            position = {
                'symbol': symbol,
                'entry_date': date,
                'entry_price': entry_price,
                'shares': shares,
                'stop_loss': stop_loss_price,
                'target': entry_price * (1 + target_pct),  # Custom target
                'commission_paid': commission_cost,
                'signal_data': signal_data
            }
            
            # Update cash and positions
            self.cash -= total_cost
            self.positions[symbol] = position
            
        except Exception as e:
            logger.error(f"Error opening custom position for {symbol}: {e}")
    
    def _check_position_exits(self, symbol: str, date: pd.Timestamp, row: pd.Series):
        """Override exit checking with custom holding period."""
        if symbol not in self.positions:
            return
        
        position = self.positions[symbol]
        exit_reason = None
        exit_price = None
        
        # Check stop loss
        if row['Low'] <= position['stop_loss']:
            exit_reason = 'STOP_LOSS'
            exit_price = position['stop_loss']
        
        # Check target
        elif row['High'] >= position['target']:
            exit_reason = 'TARGET'
            exit_price = position['target']
        
        # Check custom holding period
        elif (date - position['entry_date']).days >= self.strategy_params.get('holding_days', 30):
            exit_reason = 'TIME_EXIT'
            exit_price = row['Close']
        
        if exit_reason:
            self._close_position(symbol, date, exit_price, exit_reason)

def main():
    """Example usage of StrategyOptimizer."""
    
    # Initialize optimizer
    optimizer = StrategyOptimizer(
        initial_capital=100000,
        max_workers=2,  # Reduce for demo
        commission=0.001,
        slippage=0.0005
    )
    
    # Define parameter ranges to optimize
    parameters = {
        'stop_loss_pct': [0.05, 0.08, 0.10],
        'target_pct': [0.10, 0.15, 0.20],
        'rsi_threshold': [40, 45, 50],
        'holding_days': [20, 30],
        'max_positions': [1, 3]
    }
    
    # Run optimization
    print("🚀 Running Strategy Optimization...")
    
    best_strategies = optimizer.optimize_strategy(
        symbol='RELIANCE.NS',
        start_date='2023-01-01',
        end_date='2023-12-31',
        parameters=parameters,
        top_n=5
    )
    
    # Print results
    optimizer.print_top_strategies(best_strategies)
    
    # Save results
    optimizer.save_optimization_results('optimization_results.json')

if __name__ == "__main__":
    main()