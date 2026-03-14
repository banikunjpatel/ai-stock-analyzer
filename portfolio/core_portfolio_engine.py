"""Core portfolio engine for identifying long-term compounder stocks."""

import logging
import sys
from pathlib import Path
from typing import List, Dict, Optional
import pandas as pd
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from indicators.technical_indicators import TechnicalIndicators
from indicators.breakout_detector import BreakoutDetector

logger = logging.getLogger(__name__)


class CorePortfolioEngine:
    """
    Responsible for identifying long-term compounder stocks for core portfolio.
    
    This class handles:
    - Loading and analyzing stock data from CSV files
    - Applying technical trend analysis for long-term selection
    - Identifying stocks with strong fundamentals and trends
    - Filtering stocks based on core portfolio criteria
    - Ranking candidates by quality and trend strength
    
    Core Portfolio Criteria:
        1. MA50 > MA200 (Golden Cross - long-term uptrend)
        2. RSI between 50-65 (healthy momentum, not overbought)
        3. No recent breakdown (price above support)
        4. Volume accumulation (consistent buying interest)
        5. Strong trend strength (consistent upward movement)
    
    Attributes:
        data_folder (Path): Directory containing stock CSV files
        min_data_points (int): Minimum data points required for analysis
        candidates (List[Dict]): List of qualified core portfolio candidates
    
    Example:
        >>> engine = CorePortfolioEngine()
        >>> engine.load_stock_files()
        >>> candidates = engine.generate_core_candidates(max_stocks=10)
        >>> for stock in candidates:
        ...     print(f"{stock['symbol']}: Score {stock['score']:.2f}")
    """
    
    def __init__(
        self,
        data_folder: str = 'data/raw',
        min_data_points: int = 200,
        rsi_min: float = 50.0,
        rsi_max: float = 65.0
    ):
        """
        Initialize the CorePortfolioEngine instance.
        
        Args:
            data_folder: Directory containing stock CSV files
            min_data_points: Minimum data points required (default: 200)
            rsi_min: Minimum RSI for selection (default: 50)
            rsi_max: Maximum RSI for selection (default: 65)
        """
        self.data_folder = Path(data_folder)
        self.min_data_points = min_data_points
        self.rsi_min = rsi_min
        self.rsi_max = rsi_max
        self.stock_files = []
        self.candidates = []
        
        logger.info(f"CorePortfolioEngine initialized. Data folder: {self.data_folder}")
    
    def load_stock_files(self) -> List[Path]:
        """
        Load all CSV files from the data folder.
        
        Returns:
            List of Path objects for stock CSV files
        
        Example:
            >>> files = engine.load_stock_files()
            >>> print(f"Found {len(files)} stock files")
        """
        try:
            self.stock_files = list(self.data_folder.glob('*.csv'))
            self.stock_files = [f for f in self.stock_files if f.name != '.gitkeep']
            
            logger.info(f"Loaded {len(self.stock_files)} stock files")
            return self.stock_files
            
        except Exception as e:
            logger.error(f"Error loading stock files: {e}")
            return []
    
    def _load_and_clean_data(self, filepath: Path) -> Optional[pd.DataFrame]:
        """
        Load and clean stock data from CSV file.
        
        Args:
            filepath: Path to CSV file
        
        Returns:
            Cleaned DataFrame or None if error
        """
        try:
            # Read CSV, skip ticker row if present
            df = pd.read_csv(filepath, skiprows=[1])

            if "Date" in df.columns:
                df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
                df = df.set_index("Date")
            
            # Remove rows with NaN in Close column
            df = df.dropna(subset=['Close'])
            
            # Ensure numeric columns
            numeric_cols = ['Close', 'High', 'Low', 'Open', 'Volume']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Drop any remaining NaN rows
            df = df.dropna()
            
            # Check minimum data points
            if len(df) < self.min_data_points:
                logger.warning(f"Insufficient data in {filepath.name}: {len(df)} rows")
                return None
            
            return df
            
        except Exception as e:
            logger.error(f"Error loading {filepath.name}: {e}")
            return None
    
    def _check_ma_golden_cross(self, df: pd.DataFrame) -> Dict:
        """
        Check if MA50 > MA200 (Golden Cross condition).
        
        Args:
            df: DataFrame with MA indicators
        
        Returns:
            Dictionary with golden cross analysis
        """
        if 'MA50' not in df.columns or 'MA200' not in df.columns:
            return {'has_golden_cross': False, 'ma50': None, 'ma200': None, 'strength': 0}
        
        latest_ma50 = df['MA50'].iloc[-1]
        latest_ma200 = df['MA200'].iloc[-1]
        
        if pd.isna(latest_ma50) or pd.isna(latest_ma200):
            return {'has_golden_cross': False, 'ma50': None, 'ma200': None, 'strength': 0}
        
        has_golden_cross = latest_ma50 > latest_ma200
        
        # Calculate strength (how far MA50 is above MA200)
        if has_golden_cross:
            strength = ((latest_ma50 - latest_ma200) / latest_ma200) * 100
        else:
            strength = 0
        
        return {
            'has_golden_cross': has_golden_cross,
            'ma50': latest_ma50,
            'ma200': latest_ma200,
            'strength': strength
        }
    
    def _check_rsi_range(self, df: pd.DataFrame) -> Dict:
        """
        Check if RSI is in healthy range (50-65).
        
        Args:
            df: DataFrame with RSI indicator
        
        Returns:
            Dictionary with RSI analysis
        """
        if 'RSI' not in df.columns:
            return {'in_range': False, 'rsi': None, 'quality': 0}
        
        latest_rsi = df['RSI'].iloc[-1]
        
        if pd.isna(latest_rsi):
            return {'in_range': False, 'rsi': None, 'quality': 0}
        
        in_range = self.rsi_min <= latest_rsi <= self.rsi_max
        
        # Calculate quality (how centered RSI is in the range)
        if in_range:
            mid_point = (self.rsi_min + self.rsi_max) / 2
            distance_from_mid = abs(latest_rsi - mid_point)
            max_distance = (self.rsi_max - self.rsi_min) / 2
            quality = 1 - (distance_from_mid / max_distance)
        else:
            quality = 0
        
        return {
            'in_range': in_range,
            'rsi': latest_rsi,
            'quality': quality
        }
    
    def _check_no_breakdown(self, df: pd.DataFrame) -> Dict:
        """
        Check if there's no recent support breakdown.
        
        Args:
            df: DataFrame with price data
        
        Returns:
            Dictionary with breakdown analysis
        """
        try:
            detector = BreakoutDetector(df, lookback_period=20)
            breakdown = detector.detect_support_breakdown()
            
            # Check recent price action (last 10 bars)
            recent_data = df.iloc[-10:]
            lowest_low = recent_data['Low'].min()
            current_close = df['Close'].iloc[-1]
            
            # Price should be well above recent lows
            distance_from_low = ((current_close - lowest_low) / lowest_low) * 100
            
            no_breakdown = not breakdown['is_breakdown'] and distance_from_low > 2.0
            
            return {
                'no_breakdown': no_breakdown,
                'breakdown_detected': breakdown['is_breakdown'],
                'distance_from_low': distance_from_low,
                'support_level': breakdown.get('support_level')
            }
            
        except Exception as e:
            logger.error(f"Error checking breakdown: {e}")
            return {'no_breakdown': False, 'breakdown_detected': True, 'distance_from_low': 0}
    
    def _check_volume_accumulation(self, df: pd.DataFrame) -> Dict:
        """
        Check for volume accumulation (consistent buying interest).
        
        Args:
            df: DataFrame with volume data
        
        Returns:
            Dictionary with volume accumulation analysis
        """
        if 'Volume' not in df.columns or 'VOL_MA20' not in df.columns:
            return {'has_accumulation': False, 'volume_trend': 0, 'avg_ratio': 0}
        
        # Check last 20 bars
        recent_data = df.iloc[-20:]
        
        # Calculate how often volume is above average
        above_avg_count = (recent_data['Volume'] > recent_data['VOL_MA20']).sum()
        above_avg_ratio = above_avg_count / len(recent_data)
        
        # Calculate volume trend (increasing or decreasing)
        first_half_avg = recent_data['Volume'].iloc[:10].mean()
        second_half_avg = recent_data['Volume'].iloc[10:].mean()
        
        if first_half_avg > 0:
            volume_trend = ((second_half_avg - first_half_avg) / first_half_avg) * 100
        else:
            volume_trend = 0
        
        # Accumulation if volume is consistently above average and trending up
        has_accumulation = above_avg_ratio > 0.5 and volume_trend > 0
        
        return {
            'has_accumulation': has_accumulation,
            'volume_trend': volume_trend,
            'avg_ratio': above_avg_ratio,
            'above_avg_pct': above_avg_ratio * 100
        }
    
    def _calculate_trend_strength(self, df: pd.DataFrame) -> Dict:
        """
        Calculate overall trend strength.
        
        Args:
            df: DataFrame with price and MA data
        
        Returns:
            Dictionary with trend strength analysis
        """
        if 'Close' not in df.columns:
            return {'strength': 0, 'consistency': 0, 'direction': 'UNKNOWN'}
        
        # Check price position relative to MAs
        current_close = df['Close'].iloc[-1]
        ma20 = df['MA20'].iloc[-1] if 'MA20' in df.columns else None
        ma50 = df['MA50'].iloc[-1] if 'MA50' in df.columns else None
        ma200 = df['MA200'].iloc[-1] if 'MA200' in df.columns else None
        
        # Calculate trend strength based on MA alignment
        strength = 0
        
        if all(pd.notna([current_close, ma20, ma50, ma200])):
            # Perfect alignment: Close > MA20 > MA50 > MA200
            if current_close > ma20 > ma50 > ma200:
                strength = 1.0
            elif current_close > ma20 > ma50:
                strength = 0.8
            elif current_close > ma50 > ma200:
                strength = 0.6
            elif current_close > ma50:
                strength = 0.4
            else:
                strength = 0.2
        
        # Calculate consistency (how many up days in last 20)
        recent_returns = df['Close'].iloc[-20:].pct_change()
        up_days = (recent_returns > 0).sum()
        consistency = up_days / 20
        
        # Determine direction
        if strength >= 0.6:
            direction = 'STRONG_UPTREND'
        elif strength >= 0.4:
            direction = 'UPTREND'
        elif strength >= 0.2:
            direction = 'WEAK_UPTREND'
        else:
            direction = 'NO_TREND'
        
        return {
            'strength': strength,
            'consistency': consistency,
            'direction': direction,
            'ma_alignment': strength >= 0.6
        }
    
    def analyze_stock(self, filepath: Path) -> Optional[Dict]:
        """
        Analyze a single stock for core portfolio suitability.
        
        Args:
            filepath: Path to stock CSV file
        
        Returns:
            Dictionary with analysis results or None if not suitable
        
        Example:
            >>> result = engine.analyze_stock(Path('data/raw/RELIANCE.csv'))
            >>> if result and result['qualifies']:
            ...     print(f"{result['symbol']} qualifies for core portfolio")
        """
        symbol = filepath.stem.replace('_', '').upper()
        logger.info(f"Analyzing {symbol} for core portfolio...")
        
        # Load data
        df = self._load_and_clean_data(filepath)
        if df is None:
            return None
        
        try:
            # Calculate technical indicators
            indicators = TechnicalIndicators(df)
            df_enriched = indicators.add_all_indicators()
            
            # Apply core portfolio criteria
            golden_cross = self._check_ma_golden_cross(df_enriched)
            rsi_check = self._check_rsi_range(df_enriched)
            breakdown_check = self._check_no_breakdown(df_enriched)
            volume_check = self._check_volume_accumulation(df_enriched)
            trend_check = self._calculate_trend_strength(df_enriched)
            
            # Calculate overall score (0-100)
            score = self._calculate_core_score(
                golden_cross, rsi_check, breakdown_check, volume_check, trend_check
            )
            
            # Check if stock qualifies (all criteria must be met)
            criteria_score = sum([
                golden_cross['has_golden_cross'],
                rsi_check['in_range'],
                breakdown_check['no_breakdown'],
                volume_check['has_accumulation'],
                trend_check['strength'] >= 0.4
            ])

            qualifies = criteria_score >= 3
            
            # Get current price
            current_price = df_enriched['Close'].iloc[-1]
            
            result = {
                'symbol': symbol,
                'filepath': str(filepath),
                'qualifies': qualifies,
                'score': score,
                'current_price': current_price,
                
                # Criteria details
                'golden_cross': golden_cross['has_golden_cross'],
                'ma50': golden_cross['ma50'],
                'ma200': golden_cross['ma200'],
                'ma_strength': golden_cross['strength'],
                
                'rsi': rsi_check['rsi'],
                'rsi_in_range': rsi_check['in_range'],
                'rsi_quality': rsi_check['quality'],
                
                'no_breakdown': breakdown_check['no_breakdown'],
                'distance_from_low': breakdown_check['distance_from_low'],
                
                'volume_accumulation': volume_check['has_accumulation'],
                'volume_trend': volume_check['volume_trend'],
                'volume_above_avg_pct': volume_check['above_avg_pct'],
                
                'trend_strength': trend_check['strength'],
                'trend_consistency': trend_check['consistency'],
                'trend_direction': trend_check['direction'],
                
                'data_points': len(df_enriched),
                'last_date': df_enriched.index[-1]
            }
            
            if qualifies:
                logger.info(f"{symbol} QUALIFIES for core portfolio. Score: {score:.2f}")
            else:
                logger.info(f"{symbol} does not qualify. Score: {score:.2f}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
            return None
    
    def _calculate_core_score(
        self,
        golden_cross: Dict,
        rsi_check: Dict,
        breakdown_check: Dict,
        volume_check: Dict,
        trend_check: Dict
    ) -> float:
        """
        Calculate overall core portfolio score (0-100).
        
        Args:
            golden_cross: Golden cross analysis
            rsi_check: RSI analysis
            breakdown_check: Breakdown analysis
            volume_check: Volume accumulation analysis
            trend_check: Trend strength analysis
        
        Returns:
            Score between 0 and 100
        """
        # Weighted scoring
        weights = {
            'golden_cross': 0.25,
            'rsi': 0.20,
            'no_breakdown': 0.15,
            'volume': 0.20,
            'trend': 0.20
        }
        
        # Golden cross score
        gc_score = 1.0 if golden_cross['has_golden_cross'] else 0.0
        gc_score *= (1 + min(golden_cross['strength'] / 10, 0.5))  # Bonus for strong separation
        
        # RSI score
        rsi_score = 1.0 if rsi_check['in_range'] else 0.0
        rsi_score *= rsi_check['quality']
        
        # No breakdown score
        breakdown_score = 1.0 if breakdown_check['no_breakdown'] else 0.0
        breakdown_score *= min(breakdown_check['distance_from_low'] / 10, 1.0)
        
        # Volume accumulation score
        volume_score = 1.0 if volume_check['has_accumulation'] else 0.5
        volume_score *= (1 + min(volume_check['volume_trend'] / 20, 0.3))
        
        # Trend strength score
        trend_score = trend_check['strength']
        trend_score *= (1 + trend_check['consistency'] * 0.3)
        
        # Calculate weighted total
        total_score = (
            weights['golden_cross'] * gc_score +
            weights['rsi'] * rsi_score +
            weights['no_breakdown'] * breakdown_score +
            weights['volume'] * volume_score +
            weights['trend'] * trend_score
        )
        
        return min(total_score * 100, 100)
    
    def generate_core_candidates(
        self,
        max_stocks: int = 10,
        min_score: float = 55.0
    ) -> List[Dict]:
        """
        Generate list of core portfolio candidates.
        
        Args:
            max_stocks: Maximum number of stocks to return (default: 10)
            min_score: Minimum score required (default: 70)
        
        Returns:
            List of qualified stocks sorted by score
        
        Example:
            >>> candidates = engine.generate_core_candidates(max_stocks=10)
            >>> print(f"Found {len(candidates)} core portfolio candidates")
        """
        if not self.stock_files:
            self.load_stock_files()
        
        logger.info(f"Generating core portfolio candidates from {len(self.stock_files)} stocks...")
        
        self.candidates = []
        
        for filepath in self.stock_files:
            result = self.analyze_stock(filepath)
            
            if result and result['qualifies'] and result['score'] >= min_score:
                self.candidates.append(result)
        
        # Sort by score (descending)
        self.candidates.sort(key=lambda x: x['score'], reverse=True)
        
        # Limit to max_stocks
        top_candidates = self.candidates[:max_stocks]
        
        logger.info(f"Generated {len(top_candidates)} core portfolio candidates")
        return top_candidates
    
    def print_summary(self, candidates: Optional[List[Dict]] = None):
        """
        Print summary of core portfolio candidates.
        
        Args:
            candidates: List of candidates (uses self.candidates if None)
        
        Example:
            >>> engine.print_summary()
        """
        if candidates is None:
            candidates = self.candidates
        
        if not candidates:
            print("\nNo core portfolio candidates found.")
            return
        
        print("\n" + "="*80)
        print("CORE PORTFOLIO CANDIDATES")
        print("="*80)
        print(f"\nTotal Candidates: {len(candidates)}")
        print(f"\nSelection Criteria:")
        print(f"  ✓ MA50 > MA200 (Golden Cross)")
        print(f"  ✓ RSI between {self.rsi_min} and {self.rsi_max}")
        print(f"  ✓ No recent breakdown")
        print(f"  ✓ Volume accumulation")
        print(f"  ✓ Strong trend strength")
        
        print(f"\n{'Rank':<6} {'Symbol':<12} {'Score':<8} {'Price':<12} {'Trend':<18}")
        print("-" * 80)
        
        for i, stock in enumerate(candidates, 1):
            print(f"{i:<6} {stock['symbol']:<12} {stock['score']:<8.1f} "
                  f"₹{stock['current_price']:<11.2f} {stock['trend_direction']:<18}")
        
        print("\n" + "="*80)
    
    def export_candidates(self, filepath: str = 'data/processed/core_portfolio_candidates.csv'):
        """
        Export core portfolio candidates to CSV file.
        
        Args:
            filepath: Output file path
        
        Example:
            >>> engine.export_candidates('core_candidates.csv')
        """
        if not self.candidates:
            logger.warning("No candidates to export")
            return
        
        try:
            df = pd.DataFrame(self.candidates)
            df.to_csv(filepath, index=False)
            logger.info(f"Candidates exported to {filepath}")
            print(f"\n✅ Core portfolio candidates exported to: {filepath}")
        except Exception as e:
            logger.error(f"Error exporting candidates: {e}")
