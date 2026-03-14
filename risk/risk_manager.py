"""Risk management engine for position sizing and stop loss calculation."""

import sys
from pathlib import Path
import logging
from typing import Dict, Optional, Tuple
import pandas as pd
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.market_data_loader import MarketDataLoader
from indicators.technical_indicators import TechnicalIndicators

logger = logging.getLogger(__name__)


class RiskManager:
    """
    Risk management engine for calculating stop losses and position sizing.
    
    This class provides comprehensive risk management functionality including:
    - Stop loss calculation using technical levels
    - Position sizing based on risk tolerance
    - Risk-reward analysis
    - Capital allocation optimization
    
    Risk Management Rules:
        - Stop Loss: min(MA20, last_swing_low)
        - Position Size: Based on max risk per trade (default 2%)
        - Risk per Share: entry_price - stop_loss
        - Shares: (capital * max_risk_per_trade) / risk_per_share
    
    Attributes:
        data_loader (MarketDataLoader): Data loader instance
        max_risk_per_trade (float): Maximum risk per trade as percentage
        lookback_period (int): Period for swing low calculation
    
    Example:
        >>> risk_manager = RiskManager()
        >>> position = risk_manager.calculate_position_size(
        ...     symbol="RELIANCE.NS",
        ...     capital=100000,
        ...     entry_price=1400
        ... )
        >>> print(f"Shares: {position['shares']}")
        >>> print(f"Stop Loss: ₹{position['stop_loss']:.2f}")
    """
    
    def __init__(
        self,
        max_risk_per_trade: float = 0.02,
        lookback_period: int = 20,
        min_risk_reward_ratio: float = 1.5
    ):
        """
        Initialize RiskManager.
        
        Args:
            max_risk_per_trade: Maximum risk per trade as percentage (default 2%)
            lookback_period: Period for swing low calculation (default 20)
            min_risk_reward_ratio: Minimum risk-reward ratio (default 1.5)
        """
        self.data_loader = MarketDataLoader()
        self.max_risk_per_trade = max_risk_per_trade
        self.lookback_period = lookback_period
        self.min_risk_reward_ratio = min_risk_reward_ratio
        
        logger.info(f"RiskManager initialized (max_risk={max_risk_per_trade:.1%}, lookback={lookback_period})")
    
    def calculate_stop_loss(
        self,
        symbol: str,
        df: pd.DataFrame,
        entry_price: Optional[float] = None,
        method: str = "technical"
    ) -> Dict:
        """
        Calculate stop loss using technical analysis.
        
        Args:
            symbol: Stock symbol (e.g., "RELIANCE.NS")
            df: DataFrame with OHLCV data and indicators
            entry_price: Entry price for the position (uses current price if None)
            method: Stop loss method ("technical", "percentage", "atr")
        
        Returns:
            Dictionary with stop loss information:
                - success: Boolean indicating success
                - stop_loss: Stop loss price
                - method: Method used
                - distance_pct: Distance from entry as percentage
                - swing_low: Last swing low price
                - ma20: MA20 value
                - error: Error message if failed
        
        Example:
            >>> df = risk_manager.get_stock_data("INFY.NS")
            >>> stop_info = risk_manager.calculate_stop_loss("INFY.NS", df, 1300)
            >>> print(f"Stop Loss: ₹{stop_info['stop_loss']:.2f}")
        """
        try:
            # Get entry price if not provided
            if entry_price is None:
                entry_price = float(df['Close'].iloc[-1])
            
            if len(df) < self.lookback_period:
                logger.warning(f"Insufficient data for stop loss calculation: {len(df)} rows")
                result = self._get_percentage_stop_loss(entry_price)
                result['success'] = True
                return result
            
            latest = df.iloc[-1]
            
            if method == "technical":
                # Get MA20
                ma20 = latest.get('MA20', 0)
                
                # Calculate swing low
                swing_low = self._find_swing_low(df)
                
                # Stop loss = min(MA20, swing_low)
                if ma20 > 0 and swing_low > 0:
                    stop_loss = min(ma20, swing_low)
                elif ma20 > 0:
                    stop_loss = ma20
                elif swing_low > 0:
                    stop_loss = swing_low
                else:
                    # Fallback to percentage-based
                    return self._get_percentage_stop_loss(entry_price)
                
                # Ensure stop loss is below entry price
                if stop_loss >= entry_price:
                    logger.warning(f"Technical stop loss ({stop_loss:.2f}) >= entry ({entry_price:.2f}), using percentage")
                    return self._get_percentage_stop_loss(entry_price)
                
                distance_pct = ((entry_price - stop_loss) / entry_price) * 100
                
                return {
                    'success': True,
                    'stop_loss': float(stop_loss),
                    'method': 'technical',
                    'distance_pct': distance_pct,
                    'swing_low': float(swing_low) if swing_low > 0 else None,
                    'ma20': float(ma20) if ma20 > 0 else None,
                    'risk_per_share': float(entry_price - stop_loss),
                    'risk_percent': distance_pct
                }
            
            elif method == "atr":
                return self._get_atr_stop_loss(df, entry_price)
            
            else:  # percentage
                return self._get_percentage_stop_loss(entry_price)
                
        except Exception as e:
            logger.error(f"Error calculating stop loss: {e}")
            result = self._get_percentage_stop_loss(entry_price)
            result['success'] = False
            result['error'] = str(e)
            return result
    
    def _find_swing_low(self, df: pd.DataFrame) -> float:
        """
        Find the last swing low in the lookback period.
        
        Args:
            df: DataFrame with OHLCV data
        
        Returns:
            Swing low price
        """
        try:
            # Use last N periods
            recent_data = df.iloc[-self.lookback_period:]
            
            # Find local minima
            lows = recent_data['Low'].values
            
            swing_lows = []
            for i in range(2, len(lows) - 2):
                if (lows[i] < lows[i-1] and lows[i] < lows[i-2] and
                    lows[i] < lows[i+1] and lows[i] < lows[i+2]):
                    swing_lows.append(lows[i])
            
            if swing_lows:
                # Return the most recent swing low
                return min(swing_lows)
            else:
                # Fallback to minimum low in period
                return float(recent_data['Low'].min())
                
        except Exception as e:
            logger.error(f"Error finding swing low: {e}")
            return 0.0
    
    def _get_percentage_stop_loss(self, entry_price: float, percentage: float = 0.05) -> Dict:
        """
        Calculate percentage-based stop loss.
        
        Args:
            entry_price: Entry price
            percentage: Stop loss percentage (default 5%)
        
        Returns:
            Stop loss information dictionary
        """
        stop_loss = entry_price * (1 - percentage)
        
        return {
            'success': True,
            'stop_loss': float(stop_loss),
            'method': 'percentage',
            'distance_pct': percentage * 100,
            'swing_low': None,
            'ma20': None,
            'risk_per_share': float(entry_price - stop_loss),
            'risk_percent': percentage * 100
        }
    
    def _get_atr_stop_loss(self, df: pd.DataFrame, entry_price: float, multiplier: float = 2.0) -> Dict:
        """
        Calculate ATR-based stop loss.
        
        Args:
            df: DataFrame with indicators
            entry_price: Entry price
            multiplier: ATR multiplier (default 2.0)
        
        Returns:
            Stop loss information dictionary
        """
        try:
            latest = df.iloc[-1]
            atr = latest.get('ATR', 0)
            
            if atr > 0:
                stop_loss = entry_price - (atr * multiplier)
                distance_pct = ((entry_price - stop_loss) / entry_price) * 100
                
                return {
                    'stop_loss': float(stop_loss),
                    'method': 'atr',
                    'distance_pct': distance_pct,
                    'swing_low': None,
                    'ma20': None,
                    'atr': float(atr),
                    'risk_per_share': float(entry_price - stop_loss)
                }
            else:
                return self._get_percentage_stop_loss(entry_price)
                
        except Exception as e:
            logger.error(f"Error calculating ATR stop loss: {e}")
            return self._get_percentage_stop_loss(entry_price)
    
    def calculate_position_size(
        self,
        symbol: str = None,
        capital: float = None,
        entry_price: Optional[float] = None,
        stop_loss: Optional[float] = None,
        max_risk_per_trade: Optional[float] = None
    ) -> Dict:
        """
        Calculate optimal position size based on risk management rules.
        
        Args:
            symbol: Stock symbol (e.g., "RELIANCE.NS") - optional if stop_loss provided
            capital: Available capital
            entry_price: Entry price (uses current price if None and symbol provided)
            stop_loss: Stop loss price (calculated if None and symbol provided)
            max_risk_per_trade: Max risk per trade (uses default if None)
        
        Returns:
            Dictionary with position sizing information:
                - success: Boolean indicating success
                - symbol: Stock symbol
                - entry: Entry price
                - stop_loss: Stop loss price
                - risk_percent: Risk as percentage of capital
                - shares: Number of shares to buy
                - capital_required: Total capital required
                - risk_amount: Amount at risk
                - risk_per_share: Risk per share
                - position_value: Total position value
        
        Example:
            >>> # Method 1: With symbol (auto-calculates stop loss)
            >>> position = risk_manager.calculate_position_size(
            ...     symbol="TCS.NS",
            ...     capital=500000,
            ...     entry_price=2500
            ... )
            >>> 
            >>> # Method 2: With manual stop loss
            >>> position = risk_manager.calculate_position_size(
            ...     capital=500000,
            ...     entry_price=2500,
            ...     stop_loss=2400
            ... )
        """
        try:
            # Validate inputs
            if capital is None or capital <= 0:
                return {'success': False, 'error': 'Invalid capital amount'}
            
            # Use provided risk or default
            risk_pct = max_risk_per_trade or self.max_risk_per_trade
            
            # If stop_loss is provided, use direct calculation
            if stop_loss is not None and entry_price is not None:
                return self._calculate_position_with_stop_loss(
                    capital, entry_price, stop_loss, risk_pct, symbol
                )
            
            # Otherwise, need symbol to calculate stop loss
            if symbol is None:
                return {'success': False, 'error': 'Symbol required when stop_loss not provided'}
            
            logger.info(f"Calculating position size for {symbol}")
            
            # Fetch stock data
            df = self.data_loader.get_stock_data(symbol, period="6mo")
            
            if df is None or len(df) < 50:
                logger.error(f"Insufficient data for {symbol}")
                return {'success': False, 'error': 'Insufficient data', 'symbol': symbol}
            
            # Add technical indicators
            indicators = TechnicalIndicators(df)
            df = indicators.add_all_indicators()
            
            # Get entry price
            if entry_price is None:
                entry_price = float(df['Close'].iloc[-1])
            
            # Calculate stop loss
            stop_info = self.calculate_stop_loss(symbol, df, entry_price)
            
            if not stop_info.get('success'):
                logger.error(f"Stop loss calculation failed: {stop_info.get('error')}")
                return {'success': False, 'error': 'Stop loss calculation failed', 'symbol': symbol}
            
            stop_loss = stop_info['stop_loss']
            
            return self._calculate_position_with_stop_loss(
                capital, entry_price, stop_loss, risk_pct, symbol, stop_info
            )
            
        except Exception as e:
            logger.error(f"Error calculating position size: {e}")
            return {'success': False, 'error': str(e), 'symbol': symbol}
    
    def _calculate_position_with_stop_loss(
        self, 
        capital: float, 
        entry_price: float, 
        stop_loss: float, 
        risk_pct: float,
        symbol: str = None,
        stop_info: Dict = None
    ) -> Dict:
        """Helper method to calculate position size with known stop loss."""
        try:
            # Calculate risk per share
            risk_per_share = entry_price - stop_loss
            
            if risk_per_share <= 0:
                return {'success': False, 'error': 'Stop loss must be below entry price', 'symbol': symbol}
            
            # Calculate position size
            max_risk_amount = capital * risk_pct
            shares = int(max_risk_amount / risk_per_share)
            
            if shares <= 0:
                return {'success': False, 'error': 'Position size too small', 'symbol': symbol}
            
            # Ensure we don't exceed available capital
            capital_required = shares * entry_price
            
            if capital_required > capital:
                # Reduce shares to fit capital
                shares = int(capital / entry_price)
                capital_required = shares * entry_price
                
                if shares <= 0:
                    return {'success': False, 'error': 'Insufficient capital', 'symbol': symbol}
            
            # Recalculate actual risk
            actual_risk_amount = shares * risk_per_share
            actual_risk_percent = (actual_risk_amount / capital) * 100
            
            # Calculate additional metrics
            position_value = shares * entry_price
            max_position_pct = 0.25
            max_position_value = capital * max_position_pct

            if capital_required > max_position_value:
                shares = int(max_position_value / entry_price)
                capital_required = shares * entry_price
            
            result = {
                'success': True,
                'symbol': symbol or 'N/A',
                'entry': float(entry_price),
                'stop_loss': float(stop_loss),
                'risk_percent': actual_risk_percent,
                'shares': shares,
                'capital_required': float(capital_required),
                'risk_amount': float(actual_risk_amount),
                'risk_per_share': float(risk_per_share),
                'position_value': float(position_value)
            }
            
            if stop_info:
                result['stop_info'] = stop_info
            
            logger.info(f"Position calculated: {shares} shares, Risk: {actual_risk_percent:.2f}%")
            
            return result
            
        except Exception as e:
            logger.error(f"Error in position calculation: {e}")
            return {'success': False, 'error': str(e), 'symbol': symbol}
    
    def _get_error_result(self, symbol: str, error: str) -> Dict:
        """
        Get error result dictionary.
        
        Args:
            symbol: Stock symbol
            error: Error message
        
        Returns:
            Error result dictionary
        """
        return {
            'symbol': symbol,
            'entry': 0.0,
            'stop_loss': 0.0,
            'risk_percent': 0.0,
            'shares': 0,
            'capital_required': 0.0,
            'risk_amount': 0.0,
            'risk_per_share': 0.0,
            'position_value': 0.0,
            'stop_info': {},
            'valid': False,
            'error': error
        }
    
    def calculate_risk_reward_ratio(
        self,
        entry_price: float,
        stop_loss: float,
        target_price: float
    ) -> Dict:
        """
        Calculate risk-reward ratio for a trade.
        
        Args:
            entry_price: Entry price
            stop_loss: Stop loss price
            target_price: Target price
        
        Returns:
            Dictionary with risk-reward analysis:
                - risk_reward_ratio: Risk to reward ratio
                - risk_amount: Risk per share
                - reward_amount: Reward per share
                - risk_percent: Risk as percentage of entry
                - reward_percent: Reward as percentage of entry
        
        Example:
            >>> rr = risk_manager.calculate_risk_reward_ratio(1000, 950, 1150)
            >>> print(f"Risk-Reward Ratio: 1:{rr['risk_reward_ratio']:.2f}")
        """
        try:
            risk_amount = entry_price - stop_loss
            reward_amount = target_price - entry_price
            
            if risk_amount <= 0:
                return {'success': False, 'error': 'Invalid stop loss (must be below entry)'}
            
            if reward_amount <= 0:
                return {'success': False, 'error': 'Invalid target (must be above entry)'}
            
            risk_reward_ratio = reward_amount / risk_amount
            risk_percent = (risk_amount / entry_price) * 100
            reward_percent = (reward_amount / entry_price) * 100
            
            return {
                'success': True,
                'risk_reward_ratio': float(risk_reward_ratio),
                'potential_profit': float(reward_amount),
                'potential_loss': float(risk_amount),
                'risk_percent': risk_percent,
                'reward_percent': reward_percent,
                'is_favorable': risk_reward_ratio >= self.min_risk_reward_ratio
            }
            
        except Exception as e:
            logger.error(f"Error calculating risk-reward ratio: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_portfolio_risk_summary(self, positions: list) -> Dict:
        """
        Calculate portfolio-level risk summary.
        
        Args:
            positions: List of position dictionaries
        
        Returns:
            Portfolio risk summary
        
        Example:
            >>> positions = [position1, position2, position3]
            >>> summary = risk_manager.get_portfolio_risk_summary(positions)
            >>> print(f"Total Risk: {summary['total_risk_percent']:.2f}%")
        """
        try:
            valid_positions = [p for p in positions if p.get('valid', False)]
            
            if not valid_positions:
                return {'error': 'No valid positions'}
            
            total_capital_required = sum(p['capital_required'] for p in valid_positions)
            total_risk_amount = sum(p['risk_amount'] for p in valid_positions)
            total_position_value = sum(p['position_value'] for p in valid_positions)
            
            # Calculate portfolio risk as percentage of total capital
            if total_capital_required > 0:
                portfolio_risk_percent = (total_risk_amount / total_capital_required) * 100
            else:
                portfolio_risk_percent = 0
            
            return {
                'total_positions': len(valid_positions),
                'total_capital_required': float(total_capital_required),
                'total_risk_amount': float(total_risk_amount),
                'total_position_value': float(total_position_value),
                'portfolio_risk_percent': portfolio_risk_percent,
                'average_risk_per_position': portfolio_risk_percent / len(valid_positions) if valid_positions else 0,
                'positions': valid_positions
            }
            
        except Exception as e:
            logger.error(f"Error calculating portfolio risk summary: {e}")
            return {'error': str(e)}


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 90)
    print("RISK MANAGEMENT ENGINE - TEST")
    print("=" * 90)
    print()
    
    # Initialize risk manager
    risk_manager = RiskManager(max_risk_per_trade=0.02)  # 2% risk per trade
    
    # Test symbols
    test_symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]
    test_capital = 500000  # 5 lakh
    
    positions = []
    
    print("Calculating position sizes for test portfolio...")
    print(f"Available Capital: ₹{test_capital:,.2f}")
    print(f"Max Risk per Trade: {risk_manager.max_risk_per_trade:.1%}")
    print()
    
    print(f"{'Symbol':<12} {'Entry':>10} {'Stop Loss':>10} {'Shares':>8} {'Capital':>12} {'Risk %':>8}")
    print("-" * 90)
    
    for symbol in test_symbols:
        position = risk_manager.calculate_position_size(
            symbol=symbol,
            capital=test_capital
        )
        
        if position.get('success'):
            # Add valid key for portfolio summary
            position['valid'] = True
            positions.append(position)
            print(
                f"{position['symbol'].replace('.NS', ''):<12} "
                f"₹{position['entry']:>9,.2f} "
                f"₹{position['stop_loss']:>9,.2f} "
                f"{position['shares']:>8} "
                f"₹{position['capital_required']:>11,.2f} "
                f"{position['risk_percent']:>7.2f}%"
            )
        else:
            print(f"{symbol.replace('.NS', ''):<12} ERROR: {position.get('error', 'Unknown error')}")
    
    # Portfolio risk summary
    if positions:
        print("\n" + "=" * 90)
        print("PORTFOLIO RISK SUMMARY")
        print("=" * 90)
        
        summary = risk_manager.get_portfolio_risk_summary(positions)
        
        print(f"\nTotal Positions: {summary['total_positions']}")
        print(f"Total Capital Required: ₹{summary['total_capital_required']:,.2f}")
        print(f"Total Risk Amount: ₹{summary['total_risk_amount']:,.2f}")
        print(f"Portfolio Risk: {summary['portfolio_risk_percent']:.2f}%")
        print(f"Average Risk per Position: {summary['average_risk_per_position']:.2f}%")
        
        # Test risk-reward calculation
        print("\n" + "=" * 90)
        print("RISK-REWARD ANALYSIS")
        print("=" * 90)
        
        if positions:
            pos = positions[0]  # Use first position
            target_price = pos['entry'] * 1.10  # 10% target
            
            rr = risk_manager.calculate_risk_reward_ratio(
                entry_price=pos['entry'],
                stop_loss=pos['stop_loss'],
                target_price=target_price
            )
            
            if rr.get('success'):
                print(f"\nExample Trade Analysis ({pos['symbol']}):")
                print(f"Entry: ₹{pos['entry']:.2f}")
                print(f"Stop Loss: ₹{pos['stop_loss']:.2f}")
                print(f"Target: ₹{target_price:.2f}")
                print(f"Risk per Share: ₹{pos['entry'] - pos['stop_loss']:.2f} ({((pos['entry'] - pos['stop_loss'])/pos['entry']*100):.2f}%)")
                print(f"Reward per Share: ₹{rr['potential_profit']:.2f} ({((target_price - pos['entry'])/pos['entry']*100):.2f}%)")
                print(f"Risk-Reward Ratio: 1:{rr['risk_reward_ratio']:.2f}")
                print(f"Favorable Trade: {'Yes' if rr['is_favorable'] else 'No'}")
    
    print("\n" + "=" * 90)
    print("RISK MANAGEMENT FEATURES:")
    print("  ✓ Technical stop loss calculation (MA20 + Swing Low)")
    print("  ✓ Position sizing based on risk tolerance")
    print("  ✓ Portfolio risk aggregation")
    print("  ✓ Risk-reward ratio analysis")
    print("  ✓ Capital allocation optimization")
    print("=" * 90)