#!/usr/bin/env python3
"""
Strategy Ensemble Engine for AI Stock Analyzer

This module combines multiple optimized trading strategies into a single
ensemble decision system using weighted voting and confidence scoring.

Features:
- Multi-strategy signal aggregation
- Weighted voting mechanism
- Confidence scoring
- Performance evaluation
- Strategy correlation analysis
- Dynamic weight adjustment

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple, Any, Union
import logging
from datetime import datetime
import json
from abc import ABC, abstractmethod

# Import required modules
from backtesting.backtest_engine import BacktestEngine
from optimization.strategy_optimizer import StrategyOptimizer
from data.market_data_loader import MarketDataLoader
from pipelines.stock_scanner import StockScanner
from indicators.technical_indicators import TechnicalIndicators
from indicators.breakout_detector import BreakoutDetector

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BaseStrategy(ABC):
    """
    Abstract base class for trading strategies used in ensemble.
    
    All strategies must implement the generate_signal method to be
    compatible with the StrategyEnsembleEngine.
    """
    
    def __init__(self, name: str):
        self.name = name
    
    @abstractmethod
    def generate_signal(self, stock_data: pd.DataFrame) -> Dict:
        """
        Generate trading signal for given stock data.
        
        Args:
            stock_data: DataFrame with OHLCV data
            
        Returns:
            Dictionary with signal information:
            {
                "signal": "BUY" | "SELL" | "HOLD",
                "confidence": float (0.0 to 1.0),
                "reason": str
            }
        """
        pass

class MomentumStrategy(BaseStrategy):
    """Momentum-based trading strategy using RSI and MACD."""
    
    def __init__(self, rsi_oversold=30, rsi_overbought=70):
        super().__init__("Momentum")
        self.rsi_oversold = rsi_oversold
        self.rsi_overbought = rsi_overbought
    
    def generate_signal(self, stock_data: pd.DataFrame) -> Dict:
        """Generate momentum-based signal."""
        try:
            # Calculate indicators
            indicators = TechnicalIndicators(stock_data)
            df = indicators.add_all_indicators()
            latest = df.iloc[-1]
            
            rsi = latest["RSI"]
            macd = latest["MACD"]
            macd_signal = latest["MACD_SIGNAL"]
            
            # Generate signal
            if rsi < self.rsi_oversold and macd > macd_signal:
                signal = "BUY"
                confidence = min(0.9, (self.rsi_oversold - rsi) / 20 + 0.5)
                reason = f"Oversold RSI ({rsi:.1f}) with bullish MACD crossover"
            elif rsi > self.rsi_overbought and macd < macd_signal:
                signal = "SELL"
                confidence = min(0.9, (rsi - self.rsi_overbought) / 20 + 0.5)
                reason = f"Overbought RSI ({rsi:.1f}) with bearish MACD crossover"
            else:
                signal = "HOLD"
                confidence = 0.3
                reason = f"Neutral momentum (RSI: {rsi:.1f})"
            
            return {
                "signal": signal,
                "confidence": confidence,
                "reason": reason
            }
            
        except Exception as e:
            logger.error(f"Error in MomentumStrategy: {e}")
            return {"signal": "HOLD", "confidence": 0.0, "reason": "Error in calculation"}

class TrendStrategy(BaseStrategy):
    """Trend-following strategy using moving averages."""
    
    def __init__(self, short_ma=20, long_ma=50):
        super().__init__("Trend")
        self.short_ma = short_ma
        self.long_ma = long_ma
    
    def generate_signal(self, stock_data: pd.DataFrame) -> Dict:
        """Generate trend-following signal."""
        try:
            indicators = TechnicalIndicators(stock_data)
            df = indicators.add_all_indicators()
            latest = df.iloc[-1]
            
            ma20 = latest["MA20"]
            ma50 = latest["MA50"]
            price = latest["Close"]
            
            # Calculate trend strength
            trend_strength = abs(ma20 - ma50) / ma50
            
            if ma20 > ma50 and price > ma20:
                signal = "BUY"
                confidence = min(0.9, trend_strength * 10 + 0.4)
                reason = f"Bullish trend: MA20 ({ma20:.1f}) > MA50 ({ma50:.1f})"
            elif ma20 < ma50 and price < ma20:
                signal = "SELL"
                confidence = min(0.9, trend_strength * 10 + 0.4)
                reason = f"Bearish trend: MA20 ({ma20:.1f}) < MA50 ({ma50:.1f})"
            else:
                signal = "HOLD"
                confidence = 0.3
                reason = f"Sideways trend or mixed signals"
            
            return {
                "signal": signal,
                "confidence": confidence,
                "reason": reason
            }
            
        except Exception as e:
            logger.error(f"Error in TrendStrategy: {e}")
            return {"signal": "HOLD", "confidence": 0.0, "reason": "Error in calculation"}

class BreakoutStrategy(BaseStrategy):
    """Breakout strategy using resistance levels and volume."""
    
    def __init__(self):
        super().__init__("Breakout")
    
    def generate_signal(self, stock_data: pd.DataFrame) -> Dict:
        """Generate breakout-based signal."""
        try:
            indicators = TechnicalIndicators(stock_data)
            df = indicators.add_all_indicators()
            
            breakout_detector = BreakoutDetector(df)
            breakout_results = breakout_detector.detect_all_breakouts()
            
            overall_signal = breakout_results["overall_signal"]
            resistance_breakout = breakout_results["resistance_breakout"]
            volume_breakout = breakout_results["volume_breakout"]
            
            # Convert breakout signal to standard format
            if overall_signal == "STRONG_BUY":
                signal = "BUY"
                confidence = 0.9
                reason = "Strong breakout with volume confirmation"
            elif overall_signal == "BUY":
                signal = "BUY"
                confidence = 0.7
                reason = "Breakout detected"
            elif overall_signal == "SELL":
                signal = "SELL"
                confidence = 0.7
                reason = "Breakdown detected"
            else:
                signal = "HOLD"
                confidence = 0.3
                reason = "No clear breakout pattern"
            
            return {
                "signal": signal,
                "confidence": confidence,
                "reason": reason
            }
            
        except Exception as e:
            logger.error(f"Error in BreakoutStrategy: {e}")
            return {"signal": "HOLD", "confidence": 0.0, "reason": "Error in calculation"}

class VolumeStrategy(BaseStrategy):
    """Volume-based strategy analyzing accumulation/distribution."""
    
    def __init__(self):
        super().__init__("Volume")
    
    def generate_signal(self, stock_data: pd.DataFrame) -> Dict:
        """Generate volume-based signal."""
        try:
            indicators = TechnicalIndicators(stock_data)
            df = indicators.add_all_indicators()
            latest = df.iloc[-1]
            
            volume = latest["Volume"]
            vol_ma20 = latest["VOL_MA20"]
            price_change = (latest["Close"] - latest["Open"]) / latest["Open"]
            
            # Volume analysis
            volume_ratio = volume / vol_ma20
            
            if volume_ratio > 1.5 and price_change > 0.02:
                signal = "BUY"
                confidence = min(0.9, volume_ratio / 3)
                reason = f"High volume accumulation (Vol: {volume_ratio:.1f}x avg)"
            elif volume_ratio > 1.5 and price_change < -0.02:
                signal = "SELL"
                confidence = min(0.9, volume_ratio / 3)
                reason = f"High volume distribution (Vol: {volume_ratio:.1f}x avg)"
            else:
                signal = "HOLD"
                confidence = 0.3
                reason = f"Normal volume activity (Vol: {volume_ratio:.1f}x avg)"
            
            return {
                "signal": signal,
                "confidence": confidence,
                "reason": reason
            }
            
        except Exception as e:
            logger.error(f"Error in VolumeStrategy: {e}")
            return {"signal": "HOLD", "confidence": 0.0, "reason": "Error in calculation"}

class StrategyEnsembleEngine:
    """
    Strategy Ensemble Engine for combining multiple trading strategies.
    
    This engine aggregates signals from multiple strategies using weighted
    voting to generate final trading decisions with confidence scores.
    
    Features:
    - Multi-strategy signal aggregation
    - Weighted voting mechanism
    - Confidence-based decision making
    - Performance tracking per strategy
    - Dynamic weight adjustment
    - Comprehensive reporting
    """
    
    def __init__(self, 
                 strategies: List[BaseStrategy] = None,
                 weights: List[float] = None,
                 buy_threshold: float = 0.3,
                 sell_threshold: float = -0.3):
        """
        Initialize the Strategy Ensemble Engine.
        
        Args:
            strategies: List of strategy instances
            weights: List of weights for each strategy (must sum to 1.0)
            buy_threshold: Threshold for BUY signal (default: 0.3)
            sell_threshold: Threshold for SELL signal (default: -0.3)
        """
        # Initialize default strategies if none provided
        if strategies is None:
            strategies = [
                MomentumStrategy(),
                TrendStrategy(),
                BreakoutStrategy(),
                VolumeStrategy()
            ]
        
        # Initialize equal weights if none provided
        if weights is None:
            weights = [1.0 / len(strategies)] * len(strategies)
        
        # Validate inputs
        if len(strategies) != len(weights):
            raise ValueError("Number of strategies must match number of weights")
        
        if abs(sum(weights) - 1.0) > 1e-6:
            raise ValueError("Weights must sum to 1.0")
        
        self.strategies = strategies
        self.weights = weights
        self.buy_threshold = buy_threshold
        self.sell_threshold = sell_threshold
        
        # Performance tracking
        self.strategy_performance = {strategy.name: {"signals": 0, "accuracy": 0.0} 
                                   for strategy in strategies}
        self.ensemble_history = []
        
        logger.info(f"StrategyEnsembleEngine initialized with {len(strategies)} strategies")
        logger.info(f"Strategy weights: {dict(zip([s.name for s in strategies], weights))}")
    
    def generate_signal(self, stock_data: pd.DataFrame) -> Dict:
        """
        Generate ensemble trading signal from all strategies.
        
        Args:
            stock_data: DataFrame with OHLCV data
            
        Returns:
            Dictionary with ensemble decision:
            {
                "final_signal": "BUY" | "SELL" | "HOLD",
                "confidence": float (0.0 to 1.0),
                "weighted_score": float,
                "strategy_votes": dict,
                "reasoning": str
            }
        """
        try:
            strategy_signals = {}
            weighted_score = 0.0
            total_confidence = 0.0
            
            # Collect signals from all strategies
            for strategy, weight in zip(self.strategies, self.weights):
                signal_result = strategy.generate_signal(stock_data)
                strategy_signals[strategy.name] = signal_result
                
                # Convert signal to numeric score
                signal_score = self._signal_to_score(signal_result["signal"])
                confidence = signal_result["confidence"]
                
                # Apply weight and confidence
                weighted_contribution = signal_score * weight * confidence
                weighted_score += weighted_contribution
                total_confidence += weight * confidence
                
                # Track strategy usage
                self.strategy_performance[strategy.name]["signals"] += 1
            
            # Generate final ensemble signal
            final_signal = self._score_to_signal(weighted_score)
            
            # Calculate ensemble confidence
            ensemble_confidence = min(1.0, total_confidence / sum(self.weights))
            
            # Generate reasoning
            reasoning = self._generate_reasoning(strategy_signals, final_signal)
            
            # Store result
            result = {
                "final_signal": final_signal,
                "confidence": round(ensemble_confidence, 3),
                "weighted_score": round(weighted_score, 3),
                "strategy_votes": {name: result["signal"] for name, result in strategy_signals.items()},
                "strategy_details": strategy_signals,
                "reasoning": reasoning,
                "timestamp": datetime.now().isoformat()
            }
            
            # Add to history
            self.ensemble_history.append(result)
            
            logger.info(f"Ensemble signal: {final_signal} (confidence: {ensemble_confidence:.2f})")
            return result
            
        except Exception as e:
            logger.error(f"Error generating ensemble signal: {e}")
            return {
                "final_signal": "HOLD",
                "confidence": 0.0,
                "weighted_score": 0.0,
                "strategy_votes": {},
                "reasoning": f"Error in ensemble calculation: {e}",
                "timestamp": datetime.now().isoformat()
            }
    
    def _signal_to_score(self, signal: str) -> float:
        """Convert signal string to numeric score."""
        signal_map = {
            "BUY": 1.0,
            "STRONG_BUY": 1.0,
            "HOLD": 0.0,
            "SELL": -1.0,
            "STRONG_SELL": -1.0
        }
        return signal_map.get(signal, 0.0)
    
    def _score_to_signal(self, score: float) -> str:
        """Convert numeric score to signal string."""
        if score > self.buy_threshold:
            return "BUY"
        elif score < self.sell_threshold:
            return "SELL"
        else:
            return "HOLD"
    
    def _generate_reasoning(self, strategy_signals: Dict, final_signal: str) -> str:
        """Generate human-readable reasoning for the ensemble decision."""
        buy_votes = sum(1 for result in strategy_signals.values() if result["signal"] == "BUY")
        sell_votes = sum(1 for result in strategy_signals.values() if result["signal"] == "SELL")
        hold_votes = len(strategy_signals) - buy_votes - sell_votes
        
        reasoning = f"Ensemble decision: {final_signal}. "
        reasoning += f"Strategy votes - BUY: {buy_votes}, SELL: {sell_votes}, HOLD: {hold_votes}. "
        
        # Add key strategy insights
        key_insights = []
        for name, result in strategy_signals.items():
            if result["confidence"] > 0.6:
                key_insights.append(f"{name}: {result['reason']}")
        
        if key_insights:
            reasoning += "Key insights: " + "; ".join(key_insights[:2])
        
        return reasoning
    
    def evaluate_ensemble_performance(self, 
                                    symbol: str,
                                    start_date: str,
                                    end_date: str,
                                    initial_capital: float = 100000) -> Dict:
        """
        Evaluate ensemble performance using backtesting.
        
        Args:
            symbol: Stock symbol to test
            start_date: Start date for backtesting
            end_date: End date for backtesting
            initial_capital: Starting capital
            
        Returns:
            Dictionary with performance metrics
        """
        try:
            logger.info(f"Evaluating ensemble performance for {symbol}")
            
            # Load data
            data_loader = MarketDataLoader()
            stock_data = data_loader.get_stock_data_range(symbol, start_date, end_date)
            
            if stock_data is None or len(stock_data) < 50:
                return {"error": "Insufficient data for evaluation"}
            
            # Generate signals for each day
            signals = []
            for i in range(50, len(stock_data)):  # Start after 50 days for indicators
                window_data = stock_data.iloc[:i+1]
                signal_result = self.generate_signal(window_data)
                signals.append({
                    "date": stock_data.index[i],
                    "signal": signal_result["final_signal"],
                    "confidence": signal_result["confidence"],
                    "price": stock_data.iloc[i]["Close"]
                })
            
            # Simulate trading based on signals
            performance = self._simulate_trading(signals, initial_capital)
            
            # Add ensemble-specific metrics
            performance.update({
                "symbol": symbol,
                "period": f"{start_date} to {end_date}",
                "total_signals": len(signals),
                "strategy_breakdown": self._analyze_strategy_contributions(signals)
            })
            
            logger.info(f"Ensemble evaluation completed: {performance['total_return']:.1f}% return")
            return performance
            
        except Exception as e:
            logger.error(f"Error evaluating ensemble performance: {e}")
            return {"error": str(e)}
    
    def _simulate_trading(self, signals: List[Dict], initial_capital: float) -> Dict:
        """Simulate trading based on ensemble signals."""
        capital = initial_capital
        position = 0  # 0 = no position, 1 = long position
        trades = []
        equity_curve = [capital]
        
        for signal_data in signals:
            signal = signal_data["signal"]
            price = signal_data["price"]
            confidence = signal_data["confidence"]
            
            # Only trade with high confidence signals
            if confidence < 0.5:
                continue
            
            if signal == "BUY" and position == 0:
                # Enter long position
                shares = capital / price
                position = 1
                entry_price = price
                trades.append({
                    "type": "BUY",
                    "date": signal_data["date"],
                    "price": price,
                    "shares": shares,
                    "confidence": confidence
                })
            
            elif signal == "SELL" and position == 1:
                # Exit long position
                capital = shares * price
                position = 0
                profit_pct = (price - entry_price) / entry_price * 100
                trades.append({
                    "type": "SELL",
                    "date": signal_data["date"],
                    "price": price,
                    "shares": shares,
                    "profit_pct": profit_pct,
                    "confidence": confidence
                })
            
            # Update equity curve
            if position == 1:
                current_value = shares * price
            else:
                current_value = capital
            
            equity_curve.append(current_value)
        
        # Calculate performance metrics
        final_capital = equity_curve[-1]
        total_return = (final_capital - initial_capital) / initial_capital * 100
        
        # Calculate max drawdown
        peak = initial_capital
        max_drawdown = 0
        for value in equity_curve:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            max_drawdown = max(max_drawdown, drawdown)
        
        # Win rate
        profitable_trades = [t for t in trades if t.get("profit_pct", 0) > 0]
        win_rate = len(profitable_trades) / len(trades) * 100 if trades else 0
        
        return {
            "total_return": round(total_return, 2),
            "final_capital": round(final_capital, 2),
            "max_drawdown": round(max_drawdown * 100, 2),
            "total_trades": len(trades),
            "win_rate": round(win_rate, 2),
            "trades": trades,
            "equity_curve": equity_curve
        }
    
    def _analyze_strategy_contributions(self, signals: List[Dict]) -> Dict:
        """Analyze individual strategy contributions to ensemble decisions."""
        contributions = {strategy.name: {"buy": 0, "sell": 0, "hold": 0} 
                        for strategy in self.strategies}
        
        # This would require storing individual strategy votes
        # For now, return performance summary
        return {strategy.name: self.strategy_performance[strategy.name] 
                for strategy in self.strategies}
    
    def adjust_weights(self, performance_data: Dict):
        """
        Dynamically adjust strategy weights based on performance.
        
        Args:
            performance_data: Dictionary with strategy performance metrics
        """
        try:
            # Simple performance-based weight adjustment
            total_performance = sum(performance_data.values())
            
            if total_performance > 0:
                new_weights = []
                for i, strategy in enumerate(self.strategies):
                    strategy_perf = performance_data.get(strategy.name, 0)
                    new_weight = strategy_perf / total_performance
                    new_weights.append(max(0.1, min(0.5, new_weight)))  # Constrain weights
                
                # Normalize weights
                weight_sum = sum(new_weights)
                self.weights = [w / weight_sum for w in new_weights]
                
                logger.info(f"Adjusted strategy weights: {dict(zip([s.name for s in self.strategies], self.weights))}")
        
        except Exception as e:
            logger.error(f"Error adjusting weights: {e}")
    
    def get_strategy_correlation(self, symbol: str, days: int = 100) -> pd.DataFrame:
        """
        Analyze correlation between different strategies.
        
        Args:
            symbol: Stock symbol to analyze
            days: Number of days to analyze
            
        Returns:
            Correlation matrix DataFrame
        """
        try:
            # Load recent data
            data_loader = MarketDataLoader()
            stock_data = data_loader.get_stock_data(symbol, period="6mo")
            
            if stock_data is None or len(stock_data) < days:
                return pd.DataFrame()
            
            # Generate signals for each strategy
            strategy_signals = {}
            
            for strategy in self.strategies:
                signals = []
                for i in range(50, min(len(stock_data), days + 50)):
                    window_data = stock_data.iloc[:i+1]
                    result = strategy.generate_signal(window_data)
                    signals.append(self._signal_to_score(result["signal"]))
                
                strategy_signals[strategy.name] = signals
            
            # Create correlation matrix
            df = pd.DataFrame(strategy_signals)
            correlation_matrix = df.corr()
            
            logger.info(f"Strategy correlation analysis completed for {symbol}")
            return correlation_matrix
            
        except Exception as e:
            logger.error(f"Error calculating strategy correlation: {e}")
            return pd.DataFrame()
    
    def print_ensemble_report(self):
        """Print comprehensive ensemble performance report."""
        
        print("=" * 80)
        print("🎯 STRATEGY ENSEMBLE ENGINE REPORT")
        print("=" * 80)
        
        # Strategy Overview
        print(f"\n📊 STRATEGY OVERVIEW:")
        print(f"   Total Strategies: {len(self.strategies)}")
        for i, (strategy, weight) in enumerate(zip(self.strategies, self.weights)):
            print(f"   {i+1}. {strategy.name:<12} Weight: {weight:.3f}")
        
        # Thresholds
        print(f"\n⚙️  ENSEMBLE PARAMETERS:")
        print(f"   Buy Threshold:  {self.buy_threshold:>6.2f}")
        print(f"   Sell Threshold: {self.sell_threshold:>6.2f}")
        
        # Performance Summary
        if self.ensemble_history:
            recent_signals = self.ensemble_history[-10:]
            buy_signals = sum(1 for s in recent_signals if s["final_signal"] == "BUY")
            sell_signals = sum(1 for s in recent_signals if s["final_signal"] == "SELL")
            hold_signals = len(recent_signals) - buy_signals - sell_signals
            
            print(f"\n📈 RECENT ACTIVITY (Last 10 signals):")
            print(f"   BUY signals:  {buy_signals}")
            print(f"   SELL signals: {sell_signals}")
            print(f"   HOLD signals: {hold_signals}")
            
            avg_confidence = np.mean([s["confidence"] for s in recent_signals])
            print(f"   Avg Confidence: {avg_confidence:.2f}")
        
        # Strategy Performance
        print(f"\n🎯 STRATEGY PERFORMANCE:")
        for strategy_name, perf in self.strategy_performance.items():
            print(f"   {strategy_name:<12} Signals: {perf['signals']:>4}")
        
        print("=" * 80)
    
    def save_ensemble_config(self, filename: str):
        """Save ensemble configuration to JSON file."""
        try:
            config = {
                "ensemble_timestamp": datetime.now().isoformat(),
                "strategies": [{"name": s.name, "type": type(s).__name__} for s in self.strategies],
                "weights": self.weights,
                "buy_threshold": self.buy_threshold,
                "sell_threshold": self.sell_threshold,
                "performance": self.strategy_performance,
                "recent_history": self.ensemble_history[-100:]  # Last 100 signals
            }
            
            with open(filename, 'w') as f:
                json.dump(config, f, indent=2, default=str)
            
            logger.info(f"Ensemble configuration saved to {filename}")
            
        except Exception as e:
            logger.error(f"Error saving ensemble config: {e}")

def main():
    """Example usage of StrategyEnsembleEngine."""
    
    print("🚀 Running Strategy Ensemble Engine Demo...")
    
    # Initialize ensemble with custom strategies and weights
    strategies = [
        MomentumStrategy(rsi_oversold=35, rsi_overbought=65),
        TrendStrategy(short_ma=20, long_ma=50),
        BreakoutStrategy(),
        VolumeStrategy()
    ]
    
    weights = [0.3, 0.3, 0.25, 0.15]  # Favor momentum and trend
    
    ensemble = StrategyEnsembleEngine(
        strategies=strategies,
        weights=weights,
        buy_threshold=0.4,
        sell_threshold=-0.4
    )
    
    try:
        # Load sample data
        data_loader = MarketDataLoader()
        stock_data = data_loader.get_stock_data("RELIANCE.NS", period="6mo")
        
        if stock_data is not None and len(stock_data) > 50:
            print(f"\n📊 Generating ensemble signal for RELIANCE.NS...")
            
            # Generate ensemble signal
            signal_result = ensemble.generate_signal(stock_data)
            
            print(f"\n🎯 ENSEMBLE DECISION:")
            print(f"   Final Signal: {signal_result['final_signal']}")
            print(f"   Confidence: {signal_result['confidence']:.2f}")
            print(f"   Weighted Score: {signal_result['weighted_score']:.3f}")
            
            print(f"\n📋 STRATEGY VOTES:")
            for strategy_name, vote in signal_result['strategy_votes'].items():
                details = signal_result['strategy_details'][strategy_name]
                print(f"   {strategy_name:<12}: {vote:<4} (conf: {details['confidence']:.2f})")
            
            print(f"\n💡 REASONING:")
            print(f"   {signal_result['reasoning']}")
            
            # Evaluate performance
            print(f"\n📈 Evaluating ensemble performance...")
            performance = ensemble.evaluate_ensemble_performance(
                symbol="RELIANCE.NS",
                start_date="2024-01-01",
                end_date="2024-12-31"
            )
            
            if "error" not in performance:
                print(f"\n📊 PERFORMANCE RESULTS:")
                print(f"   Total Return: {performance['total_return']:.1f}%")
                print(f"   Max Drawdown: {performance['max_drawdown']:.1f}%")
                print(f"   Win Rate: {performance['win_rate']:.1f}%")
                print(f"   Total Trades: {performance['total_trades']}")
            
            # Print comprehensive report
            ensemble.print_ensemble_report()
            
            # Save configuration
            ensemble.save_ensemble_config('ensemble_config.json')
            
        else:
            print("❌ Unable to load stock data for demo")
        
        print("\n✅ Strategy Ensemble Engine demo completed successfully!")
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
        print(f"❌ Demo failed: {e}")

if __name__ == "__main__":
    main()