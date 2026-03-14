"""Breakout detection module for identifying trading breakout setups."""

import logging
from typing import Dict, Tuple, Optional, List
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class BreakoutDetector:
    """
    Responsible for detecting breakout trading setups in stock price data.
    
    This class handles:
    - Resistance breakout detection (price breaking above resistance)
    - Support breakout detection (price breaking below support)
    - Consolidation pattern detection (range-bound trading)
    - Volume breakout detection (unusual volume spikes)
    - Price range breakout detection
    - Multi-timeframe breakout confirmation
    
    Attributes:
        data (pd.DataFrame): Stock price data with OHLCV columns
        lookback_period (int): Period for calculating support/resistance
        consolidation_threshold (float): Threshold for consolidation detection
        volume_multiplier (float): Multiplier for volume breakout detection
    
    Breakout Types Detected:
        - Resistance Breakout: Price closes above recent high
        - Support Breakdown: Price closes below recent low
        - Consolidation: Price trading in narrow range
        - Volume Breakout: Volume significantly above average
        - Range Breakout: Price breaking out of consolidation range
    
    Example:
        >>> detector = BreakoutDetector(data=df)
        >>> resistance_breakout = detector.detect_resistance_breakout()
        >>> consolidation = detector.detect_consolidation()
        >>> volume_breakout = detector.detect_volume_breakout()
    """
    
    def __init__(
        self,
        data: pd.DataFrame,
        lookback_period: int = 20,
        consolidation_threshold: float = 0.05,
        volume_multiplier: float = 2.0
    ):
        """
        Initialize the BreakoutDetector instance.
        
        Args:
            data: DataFrame with OHLCV data
            lookback_period: Period for support/resistance calculation (default: 20)
            consolidation_threshold: Max price range for consolidation (default: 5%)
            volume_multiplier: Volume threshold for breakout (default: 2.0x)
        """
        self.data = data.copy()
        self.lookback_period = lookback_period
        self.consolidation_threshold = consolidation_threshold
        self.volume_multiplier = volume_multiplier
        
        self._validate_data()
        logger.info(f"BreakoutDetector initialized with {len(self.data)} data points")
    
    def _validate_data(self):
        """
        Validate that required columns exist in the data.
        
        Raises:
            ValueError: If required columns are missing
        """
        required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        missing_cols = [col for col in required_cols if col not in self.data.columns]
        
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        
        if len(self.data) < self.lookback_period:
            logger.warning(f"Data length ({len(self.data)}) is less than lookback period ({self.lookback_period})")
    
    def detect_resistance_breakout(
        self,
        confirmation_bars: int = 1,
        min_volume_increase: bool = True
    ) -> Dict:
        """
        Detect resistance breakout (price breaking above recent high).
        
        A resistance breakout occurs when:
        1. Current close is above the highest high of lookback period
        2. Price closes above resistance (not just intraday high)
        3. Optionally confirmed by increased volume
        
        Args:
            confirmation_bars: Number of bars to confirm breakout (default: 1)
            min_volume_increase: Require volume increase for confirmation
        
        Returns:
            Dictionary with breakout information:
                - is_breakout: Boolean indicating if breakout detected
                - resistance_level: The resistance level that was broken
                - breakout_strength: Strength of breakout (0-1)
                - volume_confirmed: Whether volume confirms breakout
                - price_above_resistance: Percentage above resistance
        
        Example:
            >>> result = detector.detect_resistance_breakout()
            >>> if result['is_breakout']:
            ...     print(f"Breakout detected at {result['resistance_level']:.2f}")
        """
        if len(self.data) < self.lookback_period + confirmation_bars:
            return self._empty_breakout_result()
        
        # Calculate resistance level (highest high in lookback period)
        resistance_level = self.data['High'].iloc[-(self.lookback_period + confirmation_bars):-confirmation_bars].max()
        
        # Current price
        current_close = self.data['Close'].iloc[-1]
        current_high = self.data['High'].iloc[-1]
        
        # Check if price broke above resistance
        is_breakout = current_close > resistance_level
        
        # Calculate breakout strength
        if is_breakout:
            price_above_resistance = ((current_close - resistance_level) / resistance_level) * 100
            breakout_strength = min(price_above_resistance / 5.0, 1.0)  # Normalize to 0-1
        else:
            price_above_resistance = 0
            breakout_strength = 0
        
        # Volume confirmation
        volume_confirmed = False
        if min_volume_increase and len(self.data) >= self.lookback_period:
            avg_volume = self.data['Volume'].iloc[-self.lookback_period:-1].mean()
            current_volume = self.data['Volume'].iloc[-1]
            volume_confirmed = current_volume > avg_volume * 1.5
        
        result = {
            'is_breakout': is_breakout,
            'resistance_level': resistance_level,
            'current_price': current_close,
            'breakout_strength': breakout_strength,
            'volume_confirmed': volume_confirmed,
            'price_above_resistance': price_above_resistance,
            'breakout_type': 'RESISTANCE_BREAKOUT' if is_breakout else 'NO_BREAKOUT'
        }
        
        if is_breakout:
            logger.info(f"Resistance breakout detected: Price {current_close:.2f} > Resistance {resistance_level:.2f}")
        
        return result
    
    def detect_support_breakdown(
        self,
        confirmation_bars: int = 1,
        min_volume_increase: bool = True
    ) -> Dict:
        """
        Detect support breakdown (price breaking below recent low).
        
        A support breakdown occurs when:
        1. Current close is below the lowest low of lookback period
        2. Price closes below support (not just intraday low)
        3. Optionally confirmed by increased volume
        
        Args:
            confirmation_bars: Number of bars to confirm breakdown
            min_volume_increase: Require volume increase for confirmation
        
        Returns:
            Dictionary with breakdown information
        
        Example:
            >>> result = detector.detect_support_breakdown()
            >>> if result['is_breakdown']:
            ...     print(f"Support breakdown at {result['support_level']:.2f}")
        """
        if len(self.data) < self.lookback_period + confirmation_bars:
            return self._empty_breakout_result()
        
        # Calculate support level (lowest low in lookback period)
        support_level = self.data['Low'].iloc[-(self.lookback_period + confirmation_bars):-confirmation_bars].min()
        
        # Current price
        current_close = self.data['Close'].iloc[-1]
        current_low = self.data['Low'].iloc[-1]
        
        # Check if price broke below support
        is_breakdown = current_close < support_level
        
        # Calculate breakdown strength
        if is_breakdown:
            price_below_support = ((support_level - current_close) / support_level) * 100
            breakdown_strength = min(price_below_support / 5.0, 1.0)
        else:
            price_below_support = 0
            breakdown_strength = 0
        
        # Volume confirmation
        volume_confirmed = False
        if min_volume_increase and len(self.data) >= self.lookback_period:
            avg_volume = self.data['Volume'].iloc[-self.lookback_period:-1].mean()
            current_volume = self.data['Volume'].iloc[-1]
            volume_confirmed = current_volume > avg_volume * 1.5
        
        result = {
            'is_breakdown': is_breakdown,
            'support_level': support_level,
            'current_price': current_close,
            'breakdown_strength': breakdown_strength,
            'volume_confirmed': volume_confirmed,
            'price_below_support': price_below_support,
            'breakout_type': 'SUPPORT_BREAKDOWN' if is_breakdown else 'NO_BREAKDOWN'
        }
        
        if is_breakdown:
            logger.info(f"Support breakdown detected: Price {current_close:.2f} < Support {support_level:.2f}")
        
        return result
    
    def detect_consolidation(
        self,
        min_bars: int = 10,
        max_range_pct: Optional[float] = None
    ) -> Dict:
        """
        Detect consolidation pattern (range-bound trading).
        
        Consolidation occurs when:
        1. Price trades in a narrow range for extended period
        2. High-Low range is below threshold percentage
        3. Price oscillates between support and resistance
        
        Args:
            min_bars: Minimum bars for consolidation (default: 10)
            max_range_pct: Maximum range percentage (default: uses consolidation_threshold)
        
        Returns:
            Dictionary with consolidation information:
                - is_consolidating: Boolean indicating consolidation
                - consolidation_range: Price range percentage
                - support_level: Lower bound of consolidation
                - resistance_level: Upper bound of consolidation
                - duration: Number of bars in consolidation
                - tightness: How tight the consolidation is (0-1)
        
        Example:
            >>> result = detector.detect_consolidation()
            >>> if result['is_consolidating']:
            ...     print(f"Consolidation range: {result['consolidation_range']:.2f}%")
        """
        if len(self.data) < min_bars:
            return self._empty_consolidation_result()
        
        if max_range_pct is None:
            max_range_pct = self.consolidation_threshold
        
        # Get recent data
        recent_data = self.data.iloc[-min_bars:]
        
        # Calculate range
        highest_high = recent_data['High'].max()
        lowest_low = recent_data['Low'].min()
        price_range = highest_high - lowest_low
        mid_price = (highest_high + lowest_low) / 2
        
        # Calculate range percentage
        range_pct = (price_range / mid_price) * 100
        
        # Check if consolidating
        is_consolidating = range_pct <= (max_range_pct * 100)
        
        # Calculate tightness (inverse of range)
        tightness = max(0, 1 - (range_pct / (max_range_pct * 100)))
        
        # Count touches of support/resistance
        support_touches = (recent_data['Low'] <= (lowest_low * 1.01)).sum()
        resistance_touches = (recent_data['High'] >= (highest_high * 0.99)).sum()
        
        result = {
            'is_consolidating': is_consolidating,
            'consolidation_range': range_pct,
            'support_level': lowest_low,
            'resistance_level': highest_high,
            'mid_price': mid_price,
            'duration': len(recent_data),
            'tightness': tightness,
            'support_touches': support_touches,
            'resistance_touches': resistance_touches,
            'pattern_type': 'CONSOLIDATION' if is_consolidating else 'TRENDING'
        }
        
        if is_consolidating:
            logger.info(f"Consolidation detected: Range {range_pct:.2f}%, Duration {len(recent_data)} bars")
        
        return result
    
    def detect_volume_breakout(
        self,
        volume_threshold: Optional[float] = None,
        lookback: Optional[int] = None
    ) -> Dict:
        """
        Detect volume breakout (unusual volume spike).
        
        Volume breakout occurs when:
        1. Current volume exceeds average by threshold multiplier
        2. Volume spike accompanies price movement
        3. Indicates strong buying/selling pressure
        
        Args:
            volume_threshold: Volume multiplier threshold (default: uses volume_multiplier)
            lookback: Lookback period for average volume (default: uses lookback_period)
        
        Returns:
            Dictionary with volume breakout information:
                - is_volume_breakout: Boolean indicating volume breakout
                - current_volume: Current bar volume
                - average_volume: Average volume over lookback
                - volume_ratio: Current volume / Average volume
                - volume_strength: Strength of volume breakout (0-1)
                - price_direction: Direction of price movement ('UP', 'DOWN', 'FLAT')
        
        Example:
            >>> result = detector.detect_volume_breakout()
            >>> if result['is_volume_breakout']:
            ...     print(f"Volume spike: {result['volume_ratio']:.2f}x average")
        """
        if volume_threshold is None:
            volume_threshold = self.volume_multiplier
        
        if lookback is None:
            lookback = self.lookback_period
        
        if len(self.data) < lookback + 1:
            return self._empty_volume_result()
        
        # Calculate average volume
        avg_volume = self.data['Volume'].iloc[-lookback-1:-1].mean()
        current_volume = self.data['Volume'].iloc[-1]
        
        # Volume ratio
        volume_ratio = current_volume / avg_volume if avg_volume > 0 else 0
        
        # Check if volume breakout
        is_volume_breakout = volume_ratio >= volume_threshold
        
        # Calculate volume strength
        volume_strength = min((volume_ratio - 1) / (volume_threshold - 1), 1.0) if is_volume_breakout else 0
        
        # Determine price direction
        current_close = self.data['Close'].iloc[-1]
        prev_close = self.data['Close'].iloc[-2]
        price_change_pct = ((current_close - prev_close) / prev_close) * 100
        
        if price_change_pct > 0.5:
            price_direction = 'UP'
        elif price_change_pct < -0.5:
            price_direction = 'DOWN'
        else:
            price_direction = 'FLAT'
        
        result = {
            'is_volume_breakout': is_volume_breakout,
            'current_volume': current_volume,
            'average_volume': avg_volume,
            'volume_ratio': volume_ratio,
            'volume_strength': volume_strength,
            'price_direction': price_direction,
            'price_change_pct': price_change_pct,
            'breakout_type': f'VOLUME_BREAKOUT_{price_direction}' if is_volume_breakout else 'NO_VOLUME_BREAKOUT'
        }
        
        if is_volume_breakout:
            logger.info(f"Volume breakout detected: {volume_ratio:.2f}x average, Direction: {price_direction}")
        
        return result
    
    def detect_range_breakout(self) -> Dict:
        """
        Detect breakout from consolidation range.
        
        Combines consolidation detection with breakout detection to identify
        when price breaks out of a consolidation pattern.
        
        Returns:
            Dictionary with range breakout information:
                - is_range_breakout: Boolean indicating range breakout
                - breakout_direction: 'UP' or 'DOWN'
                - consolidation_info: Consolidation pattern details
                - breakout_info: Breakout details
        
        Example:
            >>> result = detector.detect_range_breakout()
            >>> if result['is_range_breakout']:
            ...     print(f"Range breakout: {result['breakout_direction']}")
        """
        # First check if there was consolidation
        consolidation = self.detect_consolidation()
        
        if not consolidation['is_consolidating']:
            return {
                'is_range_breakout': False,
                'breakout_direction': None,
                'consolidation_info': consolidation,
                'breakout_info': None
            }
        
        # Check for breakout from consolidation
        resistance_breakout = self.detect_resistance_breakout()
        support_breakdown = self.detect_support_breakdown()
        
        is_range_breakout = False
        breakout_direction = None
        breakout_info = None
        
        if resistance_breakout['is_breakout']:
            is_range_breakout = True
            breakout_direction = 'UP'
            breakout_info = resistance_breakout
        elif support_breakdown['is_breakdown']:
            is_range_breakout = True
            breakout_direction = 'DOWN'
            breakout_info = support_breakdown
        
        result = {
            'is_range_breakout': is_range_breakout,
            'breakout_direction': breakout_direction,
            'consolidation_info': consolidation,
            'breakout_info': breakout_info
        }
        
        if is_range_breakout:
            logger.info(f"Range breakout detected: Direction {breakout_direction}")
        
        return result
    
    def detect_all_breakouts(self) -> Dict:
        """
        Detect all types of breakouts and return comprehensive analysis.
        
        Returns:
            Dictionary with all breakout analyses:
                - resistance_breakout: Resistance breakout analysis
                - support_breakdown: Support breakdown analysis
                - consolidation: Consolidation analysis
                - volume_breakout: Volume breakout analysis
                - range_breakout: Range breakout analysis
                - overall_signal: Overall trading signal
        
        Example:
            >>> results = detector.detect_all_breakouts()
            >>> print(results['overall_signal'])
        """
        resistance = self.detect_resistance_breakout()
        support = self.detect_support_breakdown()
        consolidation = self.detect_consolidation()
        volume = self.detect_volume_breakout()
        range_breakout = self.detect_range_breakout()
        
        # Determine overall signal
        overall_signal = self._determine_overall_signal(
            resistance, support, consolidation, volume, range_breakout
        )
        
        return {
            'resistance_breakout': resistance,
            'support_breakdown': support,
            'consolidation': consolidation,
            'volume_breakout': volume,
            'range_breakout': range_breakout,
            'overall_signal': overall_signal
        }
    
    def _determine_overall_signal(
        self,
        resistance: Dict,
        support: Dict,
        consolidation: Dict,
        volume: Dict,
        range_breakout: Dict
    ) -> str:
        """
        Determine overall trading signal based on all breakout analyses.
        
        Returns:
            'STRONG_BUY', 'BUY', 'HOLD', 'SELL', 'STRONG_SELL'
        """
        # Strong buy: Resistance breakout + volume confirmation
        if resistance['is_breakout'] and volume['is_volume_breakout'] and volume['price_direction'] == 'UP':
            return 'STRONG_BUY'
        
        # Buy: Resistance breakout or range breakout up
        if resistance['is_breakout'] or (range_breakout['is_range_breakout'] and range_breakout['breakout_direction'] == 'UP'):
            return 'BUY'
        
        # Strong sell: Support breakdown + volume confirmation
        if support['is_breakdown'] and volume['is_volume_breakout'] and volume['price_direction'] == 'DOWN':
            return 'STRONG_SELL'
        
        # Sell: Support breakdown or range breakout down
        if support['is_breakdown'] or (range_breakout['is_range_breakout'] and range_breakout['breakout_direction'] == 'DOWN'):
            return 'SELL'
        
        # Hold: Consolidation or no clear signal
        return 'HOLD'
    
    def _empty_breakout_result(self) -> Dict:
        """Return empty breakout result."""
        return {
            'is_breakout': False,
            'resistance_level': None,
            'current_price': None,
            'breakout_strength': 0,
            'volume_confirmed': False,
            'price_above_resistance': 0,
            'breakout_type': 'INSUFFICIENT_DATA'
        }
    
    def _empty_consolidation_result(self) -> Dict:
        """Return empty consolidation result."""
        return {
            'is_consolidating': False,
            'consolidation_range': 0,
            'support_level': None,
            'resistance_level': None,
            'mid_price': None,
            'duration': 0,
            'tightness': 0,
            'support_touches': 0,
            'resistance_touches': 0,
            'pattern_type': 'INSUFFICIENT_DATA'
        }
    
    def _empty_volume_result(self) -> Dict:
        """Return empty volume result."""
        return {
            'is_volume_breakout': False,
            'current_volume': None,
            'average_volume': None,
            'volume_ratio': 0,
            'volume_strength': 0,
            'price_direction': None,
            'price_change_pct': 0,
            'breakout_type': 'INSUFFICIENT_DATA'
        }
