"""Market regime detection module for identifying overall market conditions."""

import sys
from pathlib import Path
import logging
from typing import Dict, Optional
import pandas as pd
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.market_data_loader import MarketDataLoader
from indicators.technical_indicators import TechnicalIndicators

logger = logging.getLogger(__name__)


class MarketRegimeDetector:
    """
    Detects overall market regime (BULL, SIDEWAYS, BEAR) using Nifty 50 index.
    
    This class analyzes the Nifty 50 index to determine the current market
    condition, which can be used for portfolio allocation decisions.
    
    Market Regimes:
        BULL: Strong uptrend, favorable for aggressive positions
        SIDEWAYS: Range-bound, favor stock selection over market timing
        BEAR: Downtrend, defensive positioning recommended
    
    Detection Criteria:
        BULL MARKET:
            - Close > MA200
            - MA50 > MA200
            - RSI > 55
        
        SIDEWAYS MARKET:
            - Close around MA200 (±3%)
            - RSI between 45-55
        
        BEAR MARKET:
            - Close < MA200
            - MA50 < MA200
            - RSI < 45
    
    Attributes:
        data_loader (MarketDataLoader): Data loader instance
        nifty_symbol (str): Nifty 50 index symbol (^NSEI)
        period (str): Data period for analysis
    
    Example:
        >>> detector = MarketRegimeDetector()
        >>> regime = detector.detect_market_regime()
        >>> print(f"Market Regime: {regime['regime']}")
        >>> print(f"Confidence: {regime['confidence']:.2%}")
    """
    
    def __init__(self, nifty_symbol: str = "^NSEI", period: str = "1y"):
        """
        Initialize MarketRegimeDetector.
        
        Args:
            nifty_symbol: Nifty 50 index symbol (default "^NSEI")
            period: Data period for analysis (default "1y")
        """
        self.data_loader = MarketDataLoader()
        self.nifty_symbol = nifty_symbol
        self.period = period
        
        logger.info(f"MarketRegimeDetector initialized (symbol={nifty_symbol}, period={period})")
    
    def fetch_nifty_data(self) -> Optional[pd.DataFrame]:
        """
        Fetch Nifty 50 index data.
        
        Returns:
            DataFrame with OHLCV data or None if fetch fails
        """
        logger.info(f"Fetching Nifty 50 data ({self.nifty_symbol})...")
        
        df = self.data_loader.get_stock_data(
            symbol=self.nifty_symbol,
            period=self.period
        )
        
        if df is None or len(df) < 200:
            logger.error("Failed to fetch sufficient Nifty 50 data")
            return None
        
        logger.info(f"Successfully fetched {len(df)} rows of Nifty 50 data")
        return df
    
    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate technical indicators for regime detection.
        
        Args:
            df: DataFrame with OHLCV data
        
        Returns:
            DataFrame with indicators added
        """
        logger.info("Calculating technical indicators...")
        
        indicators = TechnicalIndicators(df)
        df = indicators.add_all_indicators()
        
        logger.info("Indicators calculated successfully")
        return df
    
    def detect_market_regime(self) -> Dict:
        """
        Detect current market regime.
        
        Returns:
            Dictionary with regime information:
                - regime: "BULL", "SIDEWAYS", or "BEAR"
                - confidence: Confidence score (0.0 to 1.0)
                - trend_strength: Trend strength indicator
                - close: Current Nifty 50 close price
                - ma50: 50-day moving average
                - ma200: 200-day moving average
                - rsi: Current RSI value
                - details: Additional analysis details
        
        Example:
            >>> detector = MarketRegimeDetector()
            >>> regime = detector.detect_market_regime()
            >>> if regime['regime'] == 'BULL':
            ...     print("Bull market detected - aggressive positioning")
        """
        try:
            # Fetch Nifty 50 data
            df = self.fetch_nifty_data()
            
            if df is None:
                logger.error("Cannot detect regime - data fetch failed")
                return self._get_default_regime()
            
            # Calculate indicators
            df = self.calculate_indicators(df)
            
            # Get latest values
            latest = df.iloc[-1]
            
            close = latest['Close']
            ma50 = latest['MA50']
            ma200 = latest['MA200']
            rsi = latest['RSI']
            
            logger.info(f"Nifty 50: Close={close:.2f}, MA50={ma50:.2f}, MA200={ma200:.2f}, RSI={rsi:.2f}")
            
            # Calculate trend strength
            trend_strength = self._calculate_trend_strength(df)
            
            # Detect regime
            regime, confidence = self._classify_regime(close, ma50, ma200, rsi)
            
            # Build result
            result = {
                'regime': regime,
                'confidence': confidence,
                'trend_strength': trend_strength,
                'close': float(close),
                'ma50': float(ma50),
                'ma200': float(ma200),
                'rsi': float(rsi),
                'details': {
                    'close_vs_ma200_pct': ((close - ma200) / ma200) * 100,
                    'ma50_vs_ma200_pct': ((ma50 - ma200) / ma200) * 100,
                    'price_momentum_20d': self._calculate_momentum(df, 20),
                    'volatility': self._calculate_volatility(df)
                }
            }
            
            logger.info(f"Market Regime Detected: {regime} (Confidence: {confidence:.2%})")
            logger.info(f"Trend Strength: {trend_strength:.2f}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error detecting market regime: {e}")
            return self._get_default_regime()
    
    def _classify_regime(
        self,
        close: float,
        ma50: float,
        ma200: float,
        rsi: float
    ) -> tuple:
        """
        Classify market regime based on indicators.
        
        Args:
            close: Current close price
            ma50: 50-day moving average
            ma200: 200-day moving average
            rsi: RSI value
        
        Returns:
            Tuple of (regime, confidence)
        """
        # Calculate percentage differences
        close_vs_ma200_pct = ((close - ma200) / ma200) * 100
        ma50_vs_ma200 = ma50 > ma200
        
        # Initialize scores
        bull_score = 0
        bear_score = 0
        sideways_score = 0
        
        # Rule 1: Close vs MA200
        if close > ma200:
            if close_vs_ma200_pct > 5:
                bull_score += 3
            elif close_vs_ma200_pct > 2:
                bull_score += 2
            else:
                bull_score += 1
        elif close < ma200:
            if close_vs_ma200_pct < -5:
                bear_score += 3
            elif close_vs_ma200_pct < -2:
                bear_score += 2
            else:
                bear_score += 1
        
        # Rule 2: Close around MA200 (±3%)
        if abs(close_vs_ma200_pct) <= 3:
            sideways_score += 2
        
        # Rule 3: MA50 vs MA200
        if ma50_vs_ma200:
            bull_score += 2
        else:
            bear_score += 2
        
        # Rule 4: RSI
        if rsi > 50:
            bull_score += 2
        elif rsi < 45:
            bear_score += 2
        elif 45 <= rsi <= 55:
            sideways_score += 2
        
        # Additional RSI scoring
        if rsi > 65:
            bull_score += 1
        elif rsi < 35:
            bear_score += 1
        
        # Determine regime
        max_score = max(bull_score, bear_score, sideways_score)
        total_score = bull_score + bear_score + sideways_score
        
        if bull_score == max_score:
            regime = "BULL"
            confidence = bull_score / total_score if total_score > 0 else 0.5
        elif bear_score == max_score:
            regime = "BEAR"
            confidence = bear_score / total_score if total_score > 0 else 0.5
        else:
            regime = "SIDEWAYS"
            confidence = sideways_score / total_score if total_score > 0 else 0.5
        
        logger.info(f"Regime scores - Bull: {bull_score}, Bear: {bear_score}, Sideways: {sideways_score}")
        
        return regime, confidence
    
    def _calculate_trend_strength(self, df: pd.DataFrame, period: int = 50) -> float:
        """
        Calculate trend strength using linear regression slope.
        
        Args:
            df: DataFrame with price data
            period: Period for trend calculation
        
        Returns:
            Trend strength value (positive = uptrend, negative = downtrend)
        """
        if len(df) < period:
            return 0.0
        
        recent_prices = df['Close'].iloc[-period:].values
        x = np.arange(len(recent_prices))
        
        # Linear regression
        slope = np.polyfit(x, recent_prices, 1)[0]
        
        # Normalize by average price
        avg_price = recent_prices.mean()
        trend_strength = (slope / avg_price) * 100 * period  # Annualized
        
        return float(trend_strength)
    
    def _calculate_momentum(self, df: pd.DataFrame, period: int = 20) -> float:
        """
        Calculate price momentum over specified period.
        
        Args:
            df: DataFrame with price data
            period: Period for momentum calculation
        
        Returns:
            Momentum percentage
        """
        if len(df) < period:
            return 0.0
        
        current_price = df['Close'].iloc[-1]
        past_price = df['Close'].iloc[-period]
        
        momentum = ((current_price - past_price) / past_price) * 100
        
        return float(momentum)
    
    def _calculate_volatility(self, df: pd.DataFrame, period: int = 20) -> float:
        """
        Calculate price volatility (standard deviation of returns).
        
        Args:
            df: DataFrame with price data
            period: Period for volatility calculation
        
        Returns:
            Volatility percentage
        """
        if len(df) < period + 1:
            return 0.0
        
        returns = df['Close'].pct_change().iloc[-period:]
        volatility = returns.std() * np.sqrt(252) * 100  # Annualized
        
        return float(volatility)
    
    def _get_default_regime(self) -> Dict:
        """
        Get default regime when detection fails.
        
        Returns:
            Default regime dictionary (SIDEWAYS with low confidence)
        """
        logger.warning("Returning default regime (SIDEWAYS)")
        
        return {
            'regime': 'SIDEWAYS',
            'confidence': 0.3,
            'trend_strength': 0.0,
            'close': 0.0,
            'ma50': 0.0,
            'ma200': 0.0,
            'rsi': 50.0,
            'details': {
                'close_vs_ma200_pct': 0.0,
                'ma50_vs_ma200_pct': 0.0,
                'price_momentum_20d': 0.0,
                'volatility': 0.0
            }
        }
    
    def get_regime_recommendation(self, regime_data: Dict) -> Dict:
        """
        Get portfolio recommendations based on market regime.
        
        Args:
            regime_data: Regime detection result
        
        Returns:
            Dictionary with recommendations:
                - core_allocation: Recommended core portfolio allocation
                - satellite_allocation: Recommended satellite allocation
                - risk_level: Recommended risk level
                - strategy: Recommended strategy
        
        Example:
            >>> detector = MarketRegimeDetector()
            >>> regime = detector.detect_market_regime()
            >>> recommendations = detector.get_regime_recommendation(regime)
            >>> print(recommendations['strategy'])
        """
        regime = regime_data['regime']
        confidence = regime_data['confidence']
        
        if regime == 'BULL':
            if confidence > 0.7:
                return {
                    'core_allocation': 0.60,
                    'satellite_allocation': 0.40,
                    'risk_level': 'AGGRESSIVE',
                    'strategy': 'Increase satellite allocation for momentum plays',
                    'max_positions': 15
                }
            else:
                return {
                    'core_allocation': 0.65,
                    'satellite_allocation': 0.35,
                    'risk_level': 'MODERATE_AGGRESSIVE',
                    'strategy': 'Balanced approach with slight satellite tilt',
                    'max_positions': 12
                }
        
        elif regime == 'BEAR':
            if confidence > 0.7:
                return {
                    'core_allocation': 0.80,
                    'satellite_allocation': 0.20,
                    'risk_level': 'DEFENSIVE',
                    'strategy': 'Focus on quality core holdings, minimal satellite',
                    'max_positions': 8
                }
            else:
                return {
                    'core_allocation': 0.75,
                    'satellite_allocation': 0.25,
                    'risk_level': 'MODERATE_DEFENSIVE',
                    'strategy': 'Cautious approach with quality focus',
                    'max_positions': 10
                }
        
        else:  # SIDEWAYS
            return {
                'core_allocation': 0.70,
                'satellite_allocation': 0.30,
                'risk_level': 'BALANCED',
                'strategy': 'Standard allocation, focus on stock selection',
                'max_positions': 12
            }


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 90)
    print("MARKET REGIME DETECTOR - TEST")
    print("=" * 90)
    print()
    
    # Initialize detector
    detector = MarketRegimeDetector()
    
    # Detect market regime
    print("Detecting current market regime...")
    regime = detector.detect_market_regime()
    
    print("\n" + "=" * 90)
    print("MARKET REGIME ANALYSIS")
    print("=" * 90)
    
    print(f"\nRegime: {regime['regime']}")
    print(f"Confidence: {regime['confidence']:.2%}")
    print(f"Trend Strength: {regime['trend_strength']:.2f}")
    
    print(f"\nNifty 50 Metrics:")
    print(f"  Close: {regime['close']:,.2f}")
    print(f"  MA50: {regime['ma50']:,.2f}")
    print(f"  MA200: {regime['ma200']:,.2f}")
    print(f"  RSI: {regime['rsi']:.2f}")
    
    print(f"\nDetailed Analysis:")
    print(f"  Close vs MA200: {regime['details']['close_vs_ma200_pct']:+.2f}%")
    print(f"  MA50 vs MA200: {regime['details']['ma50_vs_ma200_pct']:+.2f}%")
    print(f"  20-day Momentum: {regime['details']['price_momentum_20d']:+.2f}%")
    print(f"  Volatility: {regime['details']['volatility']:.2f}%")
    
    # Get recommendations
    print("\n" + "=" * 90)
    print("PORTFOLIO RECOMMENDATIONS")
    print("=" * 90)
    
    recommendations = detector.get_regime_recommendation(regime)
    
    print(f"\nRisk Level: {recommendations['risk_level']}")
    print(f"Strategy: {recommendations['strategy']}")
    print(f"\nRecommended Allocation:")
    print(f"  Core Portfolio: {recommendations['core_allocation']:.0%}")
    print(f"  Satellite Portfolio: {recommendations['satellite_allocation']:.0%}")
    print(f"  Max Positions: {recommendations['max_positions']}")
    
    print("\n" + "=" * 90)
    print("INTERPRETATION")
    print("=" * 90)
    
    if regime['regime'] == 'BULL':
        print("\n✓ Bull Market Detected")
        print("  • Favorable conditions for equity investments")
        print("  • Consider increasing satellite allocation for momentum")
        print("  • Focus on growth and momentum stocks")
    elif regime['regime'] == 'BEAR':
        print("\n⚠ Bear Market Detected")
        print("  • Defensive positioning recommended")
        print("  • Focus on quality core holdings")
        print("  • Reduce satellite exposure")
        print("  • Consider cash reserves")
    else:
        print("\n→ Sideways Market Detected")
        print("  • Range-bound conditions")
        print("  • Stock selection more important than market timing")
        print("  • Balanced allocation recommended")
        print("  • Focus on technical breakouts")
    
    print("\n" + "=" * 90)
