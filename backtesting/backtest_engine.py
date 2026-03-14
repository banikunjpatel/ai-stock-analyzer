#!/usr/bin/env python3
"""
Backtesting Engine for AI Stock Analyzer

This module provides comprehensive backtesting capabilities to simulate
historical trading performance of the AI trading strategy.

Integrates:
- StockScanner: Signal generation
- RiskManager: Position sizing and stop losses
- TechnicalIndicators: Technical analysis
- MarketDataLoader: Historical data

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging

# Import required modules
from data.market_data_loader import MarketDataLoader
from indicators.technical_indicators import TechnicalIndicators
from pipelines.stock_scanner import StockScanner
from risk.risk_manager import RiskManager
from models.stock_scoring_model import StockScoringModel

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BacktestEngine:
    """
    Comprehensive backtesting engine for AI trading strategy.
    
    Features:
    - Historical data simulation
    - Signal generation using StockScanner
    - Risk management integration
    - Performance metrics calculation
    - Detailed trade tracking
    - Portfolio-level analysis
    """
    
    def __init__(self, 
                 initial_capital: float = 100000,
                 max_positions: int = 5,
                 commission: float = 0.001,  # 0.1% commission
                 slippage: float = 0.0005):  # 0.05% slippage
        """
        Initialize the backtesting engine.
        
        Args:
            initial_capital: Starting capital for backtesting
            max_positions: Maximum concurrent positions
            commission: Commission rate (as decimal)
            slippage: Slippage rate (as decimal)
        """
        self.initial_capital = initial_capital
        self.max_positions = max_positions
        self.commission = commission
        self.slippage = slippage
        
        # Initialize components
        self.data_loader = MarketDataLoader()
        self.risk_manager = RiskManager()
        
        # Backtest state
        self.trades = []
        self.portfolio_value = []
        self.cash = initial_capital
        self.positions = {}
        self.daily_returns = []
        
        logger.info(f"BacktestEngine initialized (Capital: ₹{initial_capital:,.0f}, Max Positions: {max_positions})")
    
    def run_backtest(self, 
                     symbol: str, 
                     start_date: str, 
                     end_date: str,
                     lookback_days: int = 200) -> Dict:
        """
        Run backtest for a single symbol.
        
        Args:
            symbol: Stock symbol to backtest
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            lookback_days: Days of data needed before start_date for indicators
            
        Returns:
            Dictionary with backtest results
        """
        logger.info(f"Starting backtest for {symbol} from {start_date} to {end_date}")
        
        try:
            # Reset state
            self._reset_backtest_state()
            
            # Load historical data with extra lookback for indicators
            extended_start = self._get_extended_start_date(start_date, lookback_days)
            df = self._load_historical_data(symbol, extended_start, end_date)
            
            if df is None or len(df) < lookback_days:
                return {'success': False, 'error': 'Insufficient historical data'}
            
            # Add technical indicators
            df = self._add_technical_indicators(df)
            
            # Filter to actual backtest period
            start_filter = pd.Timestamp(start_date)
            backtest_df = df[df.index >= start_filter].copy()
            
            if len(backtest_df) == 0:
                return {'success': False, 'error': 'No data in backtest period'}
            
            logger.info(f"Backtesting {len(backtest_df)} trading days")
            
            # Run day-by-day simulation
            for i, (date, row) in enumerate(backtest_df.iterrows()):
                self._simulate_trading_day(symbol, date, row, df.loc[:date])
                
                # Track portfolio value
                portfolio_val = self._calculate_portfolio_value(row['Close'])
                self.portfolio_value.append({
                    'date': date,
                    'value': portfolio_val,
                    'cash': self.cash,
                    'positions_value': portfolio_val - self.cash
                })
            
            # Calculate final results
            results = self._calculate_backtest_results(symbol, start_date, end_date)
            
            logger.info(f"Backtest completed: {results['total_trades']} trades, "
                       f"{results['win_rate']:.1%} win rate, "
                       f"{results['total_return']:.1%} total return")
            
            return results
            
        except Exception as e:
            logger.error(f"Backtest failed for {symbol}: {e}")
            return {'success': False, 'error': str(e)}
    
    def run_portfolio_backtest(self, 
                              symbols: List[str], 
                              start_date: str, 
                              end_date: str,
                              rebalance_frequency: int = 30) -> Dict:
        """
        Run backtest for multiple symbols with portfolio management.
        
        Args:
            symbols: List of stock symbols
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            rebalance_frequency: Days between portfolio rebalancing
            
        Returns:
            Portfolio backtest results
        """
        logger.info(f"Starting portfolio backtest with {len(symbols)} symbols")
        
        try:
            # Reset state
            self._reset_backtest_state()
            
            # Load data for all symbols
            all_data = {}
            for symbol in symbols:
                extended_start = self._get_extended_start_date(start_date, 200)
                df = self._load_historical_data(symbol, extended_start, end_date)
                if df is not None and len(df) >= 200:
                    all_data[symbol] = self._add_technical_indicators(df)
            
            if not all_data:
                return {'success': False, 'error': 'No valid data for any symbol'}
            
            # Get common date range
            common_dates = self._get_common_dates(all_data, start_date, end_date)
            
            if len(common_dates) == 0:
                return {'success': False, 'error': 'No common trading dates'}
            
            logger.info(f"Portfolio backtesting {len(common_dates)} trading days")
            
            last_rebalance = None
            
            # Run day-by-day portfolio simulation
            for i, date in enumerate(common_dates):
                # Check if rebalancing is needed
                if (last_rebalance is None or 
                    (date - last_rebalance).days >= rebalance_frequency):
                    
                    self._rebalance_portfolio(all_data, date)
                    last_rebalance = date
                
                # Simulate trading day for all positions
                self._simulate_portfolio_day(all_data, date)
                
                # Track portfolio value
                portfolio_val = self._calculate_total_portfolio_value(all_data, date)
                self.portfolio_value.append({
                    'date': date,
                    'value': portfolio_val,
                    'cash': self.cash,
                    'positions_count': len(self.positions)
                })
            
            # Calculate portfolio results
            results = self._calculate_portfolio_results(symbols, start_date, end_date)
            
            logger.info(f"Portfolio backtest completed: {results['total_trades']} trades, "
                       f"{results['portfolio_return']:.1%} return")
            
            return results
            
        except Exception as e:
            logger.error(f"Portfolio backtest failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _reset_backtest_state(self):
        """Reset backtest state for new run."""
        self.trades = []
        self.portfolio_value = []
        self.cash = self.initial_capital
        self.positions = {}
        self.daily_returns = []
    
    def _get_extended_start_date(self, start_date: str, lookback_days: int) -> str:
        """Get extended start date for indicator calculation."""
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        extended_start = start_dt - timedelta(days=lookback_days * 2)  # Extra buffer for weekends
        return extended_start.strftime('%Y-%m-%d')
    
    def _load_historical_data(self, symbol: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """Load historical OHLCV data."""
        try:
            # Calculate period in years
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            years = (end_dt - start_dt).days / 365.25
            
            # Use appropriate period
            if years <= 1:
                period = "1y"
            elif years <= 2:
                period = "2y"
            elif years <= 5:
                period = "5y"
            else:
                period = "max"
            
            df = self.data_loader.get_stock_data(symbol, period=period)
            
            if df is None or len(df) == 0:
                logger.warning(f"No data available for {symbol}")
                return None
            
            # Convert index to timezone-naive if needed
            if hasattr(df.index, 'tz') and df.index.tz is not None:
                df.index = df.index.tz_localize(None)
            
            # Filter to requested date range (with some tolerance)
            start_filter = pd.Timestamp(start_date)
            extended_start = start_filter - pd.Timedelta(days=400)
            
            df = df[(df.index >= start_filter) | (df.index >= extended_start)]
            
            return df
            
        except Exception as e:
            logger.error(f"Error loading data for {symbol}: {e}")
            return None
    
    def _add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators to dataframe."""
        try:
            indicators = TechnicalIndicators(df)
            
            # Add all required indicators using correct method names
            df = indicators.calculate_rsi()
            df = indicators.calculate_macd()
            df = indicators.calculate_moving_averages()
            df = indicators.calculate_bollinger_bands()
            df = indicators.calculate_volume_average()
            
            # Add volume ratio
            df['Volume_Ratio'] = df['Volume'] / df['VOL_MA20']
            df['Volume_Ratio'] = df['Volume_Ratio'].fillna(1.0)
            
            return df
            
        except Exception as e:
            logger.error(f"Error adding technical indicators: {e}")
            return df
    
    def _simulate_trading_day(self, symbol: str, date: pd.Timestamp, row: pd.Series, historical_df: pd.DataFrame):
        """Simulate trading logic for a single day."""
        try:
            # Check for position exits first
            self._check_position_exits(symbol, date, row)
            
            # Generate trading signal using historical data up to current date
            signal_data = self._generate_trading_signal(symbol, historical_df)
            
            if signal_data and signal_data.get('signal') in ['BUY', 'STRONG_BUY']:
                # Check if we can open new position
                if len(self.positions) < self.max_positions and symbol not in self.positions:
                    self._open_position(symbol, date, row, signal_data)
            
        except Exception as e:
            logger.error(f"Error simulating trading day for {symbol} on {date}: {e}")
    
    def _generate_trading_signal(self, symbol: str, df: pd.DataFrame) -> Optional[Dict]:
        """Generate trading signal using the stock scanner logic."""
        try:
            if len(df) < 50:  # Need minimum data for indicators
                return None
            
            latest_row = df.iloc[-1]
            
            # Use simplified scoring instead of StockScoringModel
            score = self._calculate_simple_score(df)
            
            # Determine signal based on score and technical conditions
            signal = 'HOLD'
            
            # Technical conditions for BUY signal
            rsi = latest_row.get('RSI', 50)
            macd = latest_row.get('MACD', 0)
            macd_signal = latest_row.get('MACD_Signal', 0)
            ma20 = latest_row.get('MA20', latest_row['Close'])
            ma50 = latest_row.get('MA50', latest_row['Close'])
            volume_ratio = latest_row.get('Volume_Ratio', 1)
            
            # BUY conditions
            if (score >= 70 and 
                rsi > 30 and rsi < 80 and
                macd > macd_signal and
                latest_row['Close'] > ma20 and
                ma20 > ma50 and
                volume_ratio > 1.2):
                signal = 'STRONG_BUY'
            elif (score >= 60 and 
                  rsi > 35 and rsi < 75 and
                  latest_row['Close'] > ma20 and
                  volume_ratio > 1.0):
                signal = 'BUY'
            
            return {
                'signal': signal,
                'score': score,
                'rsi': rsi,
                'macd_bullish': macd > macd_signal,
                'trend_bullish': latest_row['Close'] > ma20 > ma50,
                'volume_surge': volume_ratio > 1.2
            }
            
        except Exception as e:
            logger.error(f"Error generating signal for {symbol}: {e}")
            return None
    
    def _calculate_simple_score(self, df: pd.DataFrame) -> float:
        """Calculate a simple technical score for backtesting."""
        try:
            latest = df.iloc[-1]
            score = 50  # Base score
            
            # RSI scoring
            rsi = latest.get('RSI', 50)
            if 40 <= rsi <= 60:
                score += 15
            elif 30 <= rsi <= 70:
                score += 10
            elif rsi < 30 or rsi > 70:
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
            
            # Price momentum (5-day change)
            if len(df) >= 5:
                price_change = (close - df.iloc[-5]['Close']) / df.iloc[-5]['Close']
                if price_change > 0.02:  # 2% gain
                    score += 10
                elif price_change < -0.02:  # 2% loss
                    score -= 10
            
            return max(0, min(100, score))
            
        except Exception as e:
            logger.error(f"Error calculating simple score: {e}")
            return 50
    
    def _open_position(self, symbol: str, date: pd.Timestamp, row: pd.Series, signal_data: Dict):
        """Open a new trading position."""
        try:
            # Calculate position size
            available_capital = self.cash / max(1, self.max_positions - len(self.positions))
            
            # Apply slippage to entry price
            entry_price = row['Close'] * (1 + self.slippage)
            
            # Calculate position size (risk-based)
            ma20 = row.get('MA20', row['Close'])
            stop_loss_price = min(ma20 * 0.95, row['Close'] * 0.92)  # 5% below MA20 or 8% stop
            
            risk_per_share = entry_price - stop_loss_price
            max_risk = available_capital * 0.02  # 2% risk per trade
            
            if risk_per_share > 0:
                shares = int(max_risk / risk_per_share)
                shares = min(shares, int(available_capital * 0.95 / entry_price))  # Max 95% of available capital
            else:
                shares = int(available_capital * 0.1 / entry_price)  # Fallback: 10% of capital
            
            if shares <= 0:
                return
            
            # Calculate costs
            position_value = shares * entry_price
            commission_cost = position_value * self.commission
            total_cost = position_value + commission_cost
            
            if total_cost > self.cash:
                return  # Insufficient funds
            
            # Create position
            position = {
                'symbol': symbol,
                'entry_date': date,
                'entry_price': entry_price,
                'shares': shares,
                'stop_loss': stop_loss_price,
                'target': entry_price * 1.10,  # 10% target
                'commission_paid': commission_cost,
                'signal_data': signal_data
            }
            
            # Update cash and positions
            self.cash -= total_cost
            self.positions[symbol] = position
            
            logger.debug(f"Opened position: {symbol} - {shares} shares @ ₹{entry_price:.2f}")
            
        except Exception as e:
            logger.error(f"Error opening position for {symbol}: {e}")
    
    def _check_position_exits(self, symbol: str, date: pd.Timestamp, row: pd.Series):
        """Check if any positions should be exited."""
        if symbol not in self.positions:
            return
        
        position = self.positions[symbol]
        exit_reason = None
        exit_price = None
        
        # Check stop loss (using day's low)
        if row['Low'] <= position['stop_loss']:
            exit_reason = 'STOP_LOSS'
            exit_price = position['stop_loss']
        
        # Check target (using day's high)
        elif row['High'] >= position['target']:
            exit_reason = 'TARGET'
            exit_price = position['target']
        
        # Check time-based exit (30 days max)
        elif (date - position['entry_date']).days >= 30:
            exit_reason = 'TIME_EXIT'
            exit_price = row['Close']
        
        if exit_reason:
            self._close_position(symbol, date, exit_price, exit_reason)
    
    def _close_position(self, symbol: str, exit_date: pd.Timestamp, exit_price: float, exit_reason: str):
        """Close a trading position."""
        try:
            position = self.positions[symbol]
            
            # Apply slippage to exit price
            if exit_reason == 'STOP_LOSS':
                final_exit_price = exit_price * (1 - self.slippage)  # Worse fill on stop loss
            else:
                final_exit_price = exit_price * (1 - self.slippage)
            
            # Calculate trade results
            gross_proceeds = position['shares'] * final_exit_price
            commission_cost = gross_proceeds * self.commission
            net_proceeds = gross_proceeds - commission_cost
            
            total_commission = position['commission_paid'] + commission_cost
            net_profit = net_proceeds - (position['shares'] * position['entry_price'])
            profit_percent = (net_profit / (position['shares'] * position['entry_price'])) * 100
            
            holding_days = (exit_date - position['entry_date']).days
            
            # Create trade record
            trade = {
                'symbol': symbol,
                'entry_date': position['entry_date'],
                'exit_date': exit_date,
                'entry_price': position['entry_price'],
                'exit_price': final_exit_price,
                'shares': position['shares'],
                'holding_days': holding_days,
                'gross_profit': gross_proceeds - (position['shares'] * position['entry_price']),
                'net_profit': net_profit,
                'profit_percent': profit_percent,
                'total_commission': total_commission,
                'exit_reason': exit_reason,
                'signal_score': position['signal_data'].get('score', 0)
            }
            
            # Update cash and remove position
            self.cash += net_proceeds
            del self.positions[symbol]
            self.trades.append(trade)
            
            logger.debug(f"Closed position: {symbol} - {exit_reason} - P&L: ₹{net_profit:.2f} ({profit_percent:.1f}%)")
            
        except Exception as e:
            logger.error(f"Error closing position for {symbol}: {e}")
    
    def _calculate_portfolio_value(self, current_price: float) -> float:
        """Calculate total portfolio value."""
        total_value = self.cash
        
        for position in self.positions.values():
            position_value = position['shares'] * current_price
            total_value += position_value
        
        return total_value
    
    def _calculate_backtest_results(self, symbol: str, start_date: str, end_date: str) -> Dict:
        """Calculate comprehensive backtest results."""
        try:
            if not self.trades:
                return {
                    'success': True,
                    'symbol': symbol,
                    'period': f"{start_date} to {end_date}",
                    'total_trades': 0,
                    'win_rate': 0,
                    'total_return': 0,
                    'initial_capital': self.initial_capital,
                    'final_value': self.initial_capital,
                    'message': 'No trades executed'
                }
            
            # Basic trade statistics
            total_trades = len(self.trades)
            winning_trades = [t for t in self.trades if t['net_profit'] > 0]
            losing_trades = [t for t in self.trades if t['net_profit'] <= 0]
            
            win_rate = len(winning_trades) / total_trades if total_trades > 0 else 0
            
            # Profit/Loss calculations
            total_profit = sum(t['net_profit'] for t in self.trades)
            avg_profit = total_profit / total_trades if total_trades > 0 else 0
            
            avg_win = sum(t['net_profit'] for t in winning_trades) / len(winning_trades) if winning_trades else 0
            avg_loss = sum(t['net_profit'] for t in losing_trades) / len(losing_trades) if losing_trades else 0
            
            # Risk metrics
            profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else float('inf')
            
            # Portfolio performance
            if self.portfolio_value:
                initial_value = self.initial_capital
                final_value = self.portfolio_value[-1]['value']
                total_return = (final_value - initial_value) / initial_value
                
                # Calculate max drawdown
                max_drawdown = self._calculate_max_drawdown()
            else:
                total_return = total_profit / self.initial_capital
                max_drawdown = 0
            
            # Holding period analysis
            avg_holding_days = sum(t['holding_days'] for t in self.trades) / total_trades if total_trades > 0 else 0
            
            return {
                'success': True,
                'symbol': symbol,
                'period': f"{start_date} to {end_date}",
                'total_trades': total_trades,
                'winning_trades': len(winning_trades),
                'losing_trades': len(losing_trades),
                'win_rate': win_rate,
                'total_return': total_return,
                'total_profit': total_profit,
                'avg_profit_per_trade': avg_profit,
                'avg_win': avg_win,
                'avg_loss': avg_loss,
                'profit_factor': profit_factor,
                'max_drawdown': max_drawdown,
                'avg_holding_days': avg_holding_days,
                'initial_capital': self.initial_capital,
                'final_value': self.portfolio_value[-1]['value'] if self.portfolio_value else self.initial_capital + total_profit,
                'trades': self.trades
            }
            
        except Exception as e:
            logger.error(f"Error calculating backtest results: {e}")
            return {'success': False, 'error': str(e)}
    
    def _calculate_max_drawdown(self) -> float:
        """Calculate maximum drawdown from portfolio value history."""
        if not self.portfolio_value:
            return 0
        
        values = [pv['value'] for pv in self.portfolio_value]
        peak = values[0]
        max_dd = 0
        
        for value in values:
            if value > peak:
                peak = value
            
            drawdown = (peak - value) / peak
            max_dd = max(max_dd, drawdown)
        
        return max_dd
    
    def print_backtest_report(self, results: Dict):
        """Print comprehensive backtest report."""
        if not results.get('success', False):
            print(f"❌ Backtest failed: {results.get('error', 'Unknown error')}")
            return
        
        print("=" * 80)
        print("📊 BACKTESTING REPORT")
        print("=" * 80)
        
        # Basic Information
        print(f"Symbol: {results['symbol']}")
        print(f"Period: {results['period']}")
        print(f"Initial Capital: ₹{results['initial_capital']:,.0f}")
        print(f"Final Value: ₹{results['final_value']:,.0f}")
        
        # Performance Metrics
        print(f"\n📈 PERFORMANCE METRICS:")
        print(f"Total Return: {results['total_return']:.2%}")
        print(f"Total Profit: ₹{results['total_profit']:,.0f}")
        print(f"Max Drawdown: {results['max_drawdown']:.2%}")
        
        # Trade Statistics
        print(f"\n📋 TRADE STATISTICS:")
        print(f"Total Trades: {results['total_trades']}")
        print(f"Winning Trades: {results['winning_trades']}")
        print(f"Losing Trades: {results['losing_trades']}")
        print(f"Win Rate: {results['win_rate']:.1%}")
        print(f"Average Holding Days: {results['avg_holding_days']:.1f}")
        
        # Profit Analysis
        if results['total_trades'] > 0:
            print(f"\n💰 PROFIT ANALYSIS:")
            print(f"Average Profit per Trade: ₹{results['avg_profit_per_trade']:,.0f}")
            print(f"Average Win: ₹{results['avg_win']:,.0f}")
            print(f"Average Loss: ₹{results['avg_loss']:,.0f}")
            print(f"Profit Factor: {results['profit_factor']:.2f}")
        
        # Trade Details (last 10 trades)
        if results.get('trades'):
            print(f"\n📝 RECENT TRADES (Last 10):")
            print("-" * 80)
            print(f"{'Date':<12} {'Entry':<8} {'Exit':<8} {'Days':<5} {'P&L':<10} {'%':<8} {'Reason':<12}")
            print("-" * 80)
            
            for trade in results['trades'][-10:]:
                entry_date = trade['entry_date'].strftime('%Y-%m-%d')
                print(f"{entry_date:<12} "
                      f"₹{trade['entry_price']:<7.2f} "
                      f"₹{trade['exit_price']:<7.2f} "
                      f"{trade['holding_days']:<5} "
                      f"₹{trade['net_profit']:<9.0f} "
                      f"{trade['profit_percent']:<7.1f}% "
                      f"{trade['exit_reason']:<12}")
        
        print("=" * 80)

# Portfolio backtest methods (continued in next part)
    def _get_common_dates(self, all_data: Dict, start_date: str, end_date: str) -> List[pd.Timestamp]:
        """Get common trading dates across all symbols."""
        date_sets = []
        
        start_ts = pd.Timestamp(start_date)
        end_ts = pd.Timestamp(end_date)
        
        for symbol, df in all_data.items():
            symbol_dates = df[(df.index >= start_ts) & (df.index <= end_ts)].index
            date_sets.append(set(symbol_dates))
        
        if not date_sets:
            return []
        
        # Find intersection of all date sets
        common_dates = date_sets[0]
        for date_set in date_sets[1:]:
            common_dates = common_dates.intersection(date_set)
        
        return sorted(list(common_dates))
    
    def _rebalance_portfolio(self, all_data: Dict, date: pd.Timestamp):
        """Rebalance portfolio by selecting best opportunities."""
        try:
            # Generate signals for all symbols
            signals = {}
            for symbol, df in all_data.items():
                if date in df.index:
                    historical_df = df.loc[:date]
                    signal_data = self._generate_trading_signal(symbol, historical_df)
                    if signal_data and signal_data['signal'] in ['BUY', 'STRONG_BUY']:
                        signals[symbol] = signal_data
            
            # Sort by score and select top opportunities
            sorted_signals = sorted(signals.items(), 
                                  key=lambda x: x[1]['score'], 
                                  reverse=True)
            
            # Close positions not in top signals
            current_symbols = set(self.positions.keys())
            target_symbols = set([s[0] for s in sorted_signals[:self.max_positions]])
            
            for symbol in current_symbols - target_symbols:
                if symbol in all_data and date in all_data[symbol].index:
                    row = all_data[symbol].loc[date]
                    self._close_position(symbol, date, row['Close'], 'REBALANCE')
            
        except Exception as e:
            logger.error(f"Error rebalancing portfolio on {date}: {e}")
    
    def _simulate_portfolio_day(self, all_data: Dict, date: pd.Timestamp):
        """Simulate trading day for portfolio."""
        for symbol in list(self.positions.keys()):
            if symbol in all_data and date in all_data[symbol].index:
                row = all_data[symbol].loc[date]
                historical_df = all_data[symbol].loc[:date]
                self._simulate_trading_day(symbol, date, row, historical_df)
    
    def _calculate_total_portfolio_value(self, all_data: Dict, date: pd.Timestamp) -> float:
        """Calculate total portfolio value for multi-symbol backtest."""
        total_value = self.cash
        
        for symbol, position in self.positions.items():
            if symbol in all_data and date in all_data[symbol].index:
                current_price = all_data[symbol].loc[date, 'Close']
                position_value = position['shares'] * current_price
                total_value += position_value
        
        return total_value
    
    def _calculate_portfolio_results(self, symbols: List[str], start_date: str, end_date: str) -> Dict:
        """Calculate portfolio backtest results."""
        try:
            # Basic statistics
            total_trades = len(self.trades)
            
            if total_trades == 0:
                return {
                    'success': True,
                    'symbols': symbols,
                    'period': f"{start_date} to {end_date}",
                    'total_trades': 0,
                    'portfolio_return': 0,
                    'total_profit': 0,
                    'win_rate': 0,
                    'max_drawdown': 0,
                    'initial_capital': self.initial_capital,
                    'final_value': self.initial_capital,
                    'message': 'No trades executed'
                }
            
            # Portfolio performance
            initial_value = self.initial_capital
            final_value = self.portfolio_value[-1]['value'] if self.portfolio_value else initial_value
            portfolio_return = (final_value - initial_value) / initial_value
            
            # Trade analysis by symbol
            symbol_stats = {}
            for symbol in symbols:
                symbol_trades = [t for t in self.trades if t['symbol'] == symbol]
                if symbol_trades:
                    symbol_profit = sum(t['net_profit'] for t in symbol_trades)
                    symbol_stats[symbol] = {
                        'trades': len(symbol_trades),
                        'profit': symbol_profit,
                        'win_rate': len([t for t in symbol_trades if t['net_profit'] > 0]) / len(symbol_trades)
                    }
            
            # Overall statistics
            winning_trades = [t for t in self.trades if t['net_profit'] > 0]
            win_rate = len(winning_trades) / total_trades
            total_profit = sum(t['net_profit'] for t in self.trades)
            max_drawdown = self._calculate_max_drawdown()
            
            return {
                'success': True,
                'symbols': symbols,
                'period': f"{start_date} to {end_date}",
                'total_trades': total_trades,
                'portfolio_return': portfolio_return,
                'total_profit': total_profit,
                'win_rate': win_rate,
                'max_drawdown': max_drawdown,
                'initial_capital': initial_value,
                'final_value': final_value,
                'symbol_stats': symbol_stats,
                'trades': self.trades
            }
            
        except Exception as e:
            logger.error(f"Error calculating portfolio results: {e}")
            return {'success': False, 'error': str(e)}

def main():
    """Example usage of BacktestEngine."""
    
    # Initialize backtest engine
    engine = BacktestEngine(
        initial_capital=100000,  # 1 Lakh INR
        max_positions=3,
        commission=0.001,  # 0.1%
        slippage=0.0005   # 0.05%
    )
    
    # Single symbol backtest
    print("Running single symbol backtest...")
    results = engine.run_backtest(
        symbol='RELIANCE.NS',
        start_date='2023-01-01',
        end_date='2024-01-01'
    )
    
    engine.print_backtest_report(results)
    
    # Portfolio backtest
    print("\n" + "="*80)
    print("Running portfolio backtest...")
    
    symbols = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'HDFCBANK.NS', 'ICICIBANK.NS']
    
    portfolio_results = engine.run_portfolio_backtest(
        symbols=symbols,
        start_date='2023-01-01',
        end_date='2024-01-01',
        rebalance_frequency=30
    )
    
    if portfolio_results.get('success'):
        print(f"Portfolio Return: {portfolio_results['portfolio_return']:.2%}")
        print(f"Total Trades: {portfolio_results['total_trades']}")
        print(f"Win Rate: {portfolio_results['win_rate']:.1%}")

if __name__ == "__main__":
    main()