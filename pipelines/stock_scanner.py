"""Stock scanner with dynamic market data loading and parallel processing."""

import sys
from pathlib import Path
import pandas as pd
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional, List, Dict

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from indicators.technical_indicators import TechnicalIndicators
from indicators.breakout_detector import BreakoutDetector
from models.stock_scoring_model import StockScoringModel
from data.market_data_loader import MarketDataLoader

logger = logging.getLogger(__name__)


class StockScanner:
    """
    Stock scanner with dynamic market data fetching.
    
    This class scans NSE stocks using real-time data from yfinance API
    instead of reading local CSV files.
    
    Features:
    - Dynamic data fetching via MarketDataLoader
    - Technical indicator calculation
    - Breakout detection
    - Multi-factor scoring
    - Error handling for API failures
    
    Attributes:
        data_loader (MarketDataLoader): Data loader instance
        period (str): Data period for fetching (default "1y")
        min_rows (int): Minimum rows required for analysis (default 200)
    
    Example:
        >>> scanner = StockScanner()
        >>> results = scanner.scan_all_stocks()
        >>> print(f"Scanned {len(results)} stocks")
    """
    
    def __init__(self, period: str = "1y", min_rows: int = 200, max_workers: int = 10):
        """
        Initialize StockScanner with MarketDataLoader.
        
        Args:
            period: Data period to fetch (default "1y")
            min_rows: Minimum rows required for analysis (default 200)
            max_workers: Maximum parallel workers for scanning (default 10)
        """
        self.data_loader = MarketDataLoader()
        self.period = period
        self.min_rows = min_rows
        self.max_workers = max_workers
        
        logger.info(f"StockScanner initialized (period={period}, min_rows={min_rows}, max_workers={max_workers})")
    
    def analyze_symbol(self, symbol: str) -> Optional[Dict]:
        """
        Analyze a single stock symbol (designed for parallel execution).
        
        This is a wrapper around analyze_stock that's optimized for
        parallel execution with ThreadPoolExecutor.
        
        Args:
            symbol: Stock symbol (e.g., "RELIANCE.NS")
        
        Returns:
            Dictionary with analysis results or None if analysis fails
        
        Example:
            >>> scanner = StockScanner()
            >>> result = scanner.analyze_symbol("INFY.NS")
        """
        return self.analyze_stock(symbol)
    
    def analyze_stock(self, symbol: str) -> Optional[Dict]:
        """
        Analyze a single stock with technical indicators and scoring.
        
        Args:
            symbol: Stock symbol (e.g., "RELIANCE.NS")
        
        Returns:
            Dictionary with analysis results or None if analysis fails
        
        Example:
            >>> scanner = StockScanner()
            >>> result = scanner.analyze_stock("INFY.NS")
            >>> if result:
            ...     print(f"{result['symbol']}: {result['model_rating']}")
        """
        try:
            logger.info(f"Analyzing {symbol}...")
            
            # Fetch stock data
            df = self.data_loader.get_stock_data(symbol, period=self.period)
            
            if df is None:
                logger.warning(f"Failed to fetch data for {symbol}")
                return None
            
            # Validate data
            if len(df) < self.min_rows:
                logger.warning(f"Insufficient data for {symbol}: {len(df)} rows (min {self.min_rows})")
                return None
            
            # Ensure required columns exist
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            if not all(col in df.columns for col in required_cols):
                logger.error(f"Missing required columns for {symbol}")
                return None
            
            # Calculate technical indicators
            indicator_engine = TechnicalIndicators(df)
            df = indicator_engine.add_all_indicators()
            
            latest = df.iloc[-1]
            
            # Detect breakouts
            breakout_engine = BreakoutDetector(df)
            breakout_results = breakout_engine.detect_all_breakouts()
            
            signal = breakout_results["overall_signal"]
            resistance_info = breakout_results["resistance_breakout"]
            volume_info = breakout_results["volume_breakout"]
            consolidation_info = breakout_results["consolidation"]
            
            # Calculate model score
            scoring_model = StockScoringModel(df, breakout_results)
            scoring_result = scoring_model.calculate_final_score()
            
            model_score = scoring_result['final_score']
            
            # Create rating based on model_score
            if model_score >= 70:
                model_rating = 'STRONG_BUY'
            elif model_score >= 50:
                model_rating = 'BUY'
            elif model_score >= 25:
                model_rating = 'HOLD'
            elif model_score >= 10:
                model_rating = 'SELL'
            else:
                model_rating = 'STRONG_SELL'
            
            # Component scores
            momentum_score = scoring_result['momentum']
            trend_score = scoring_result['trend']
            volume_score = scoring_result['volume']
            breakout_score = scoring_result['breakout']
            
            # Legacy scoring logic
            score = 0
            
            if 50 < latest["RSI"] < 70:
                score += 1
            
            if latest["MACD"] > latest["MACD_SIGNAL"]:
                score += 1
            
            if latest["MA20"] > latest["MA50"]:
                score += 1
            
            if latest["Volume"] > latest["VOL_MA20"]:
                score += 1
            
            if resistance_info["is_breakout"]:
                score += 1
            
            if volume_info["is_volume_breakout"]:
                score += 0.5
            
            # Clean symbol (remove .NS suffix for display)
            clean_symbol = symbol.replace(".NS", "")
            
            result = {
                "symbol": clean_symbol,
                "full_symbol": symbol,
                "price": float(latest["Close"]),
                "score": round(score, 2),
                "model_score": round(model_score, 2),
                "model_rating": model_rating,
                "momentum_score": round(momentum_score, 2),
                "trend_score": round(trend_score, 2),
                "volume_score": round(volume_score, 2),
                "breakout_score": round(breakout_score, 2),
                "signal": signal,
                "resistance_breakout": resistance_info["is_breakout"],
                "volume_breakout": volume_info["is_volume_breakout"],
                "consolidating": consolidation_info["is_consolidating"]
            }
            
            logger.info(f"✓ {symbol}: Score={model_score:.1f}, Rating={model_rating}")
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
            return None
    
    def scan_all_stocks(self, limit: int = None, parallel: bool = True) -> List[Dict]:
        """
        Scan all stocks in NSE universe with optional parallel processing.
        
        Args:
            limit: Optional limit on number of stocks to scan (for testing)
            parallel: Use parallel processing (default True)
        
        Returns:
            List of analysis results sorted by model score
        
        Example:
            >>> scanner = StockScanner()
            >>> results = scanner.scan_all_stocks(limit=10)  # Scan first 10 stocks
            >>> print(f"Found {len(results)} opportunities")
        """
        logger.info("Starting stock scan...")
        start_time = time.time()
        
        # Get NSE universe
        symbols = self.data_loader.get_nse_universe()
        
        if limit:
            symbols = symbols[:limit]
            logger.info(f"Limiting scan to {limit} stocks")
        
        total_stocks = len(symbols)
        logger.info(f"Scanning {total_stocks} stocks...")
        
        if parallel:
            # Parallel execution
            logger.info(f"Using parallel processing with {self.max_workers} workers")
            results = self._scan_parallel(symbols)
        else:
            # Sequential execution
            logger.info("Using sequential processing")
            results = self._scan_sequential(symbols)
        
        # Filter out None results
        results = [r for r in results if r is not None]
        
        # Sort by model score and signal
        results = sorted(
            results,
            key=lambda x: (
                x["signal"] == "STRONG_BUY",
                x["signal"] == "BUY",
                x["model_score"]
            ),
            reverse=True
        )
        
        # Calculate statistics
        elapsed_time = time.time() - start_time
        successful = len(results)
        skipped = total_stocks - successful
        
        logger.info(f"Scan complete in {elapsed_time:.2f}s: {successful} successful, {skipped} skipped, {total_stocks} total")
        logger.info(f"Average time per stock: {elapsed_time/total_stocks:.2f}s")
        
        return results
    
    def _scan_parallel(self, symbols: List[str]) -> List[Optional[Dict]]:
        """
        Scan stocks in parallel using ThreadPoolExecutor.
        
        Args:
            symbols: List of stock symbols to scan
        
        Returns:
            List of analysis results (may contain None values)
        """
        results = []
        completed = 0
        total = len(symbols)
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_symbol = {
                executor.submit(self.analyze_symbol, symbol): symbol 
                for symbol in symbols
            }
            
            # Process completed tasks
            for future in as_completed(future_to_symbol):
                symbol = future_to_symbol[future]
                completed += 1
                
                try:
                    result = future.result()
                    results.append(result)
                    
                    if result:
                        logger.info(f"[{completed}/{total}] ✓ {symbol}: Score={result['model_score']:.1f}")
                    else:
                        logger.warning(f"[{completed}/{total}] ✗ {symbol}: Failed")
                        
                except Exception as e:
                    logger.error(f"[{completed}/{total}] ✗ {symbol}: Exception - {e}")
                    results.append(None)
        
        return results
    
    def _scan_sequential(self, symbols: List[str]) -> List[Optional[Dict]]:
        """
        Scan stocks sequentially (for debugging or comparison).
        
        Args:
            symbols: List of stock symbols to scan
        
        Returns:
            List of analysis results (may contain None values)
        """
        results = []
        
        for i, symbol in enumerate(symbols, 1):
            logger.info(f"[{i}/{len(symbols)}] Processing {symbol}...")
            result = self.analyze_symbol(symbol)
            results.append(result)
            
            if result:
                logger.info(f"✓ {symbol}: Score={result['model_score']:.1f}")
            else:
                logger.warning(f"✗ {symbol}: Failed")
        
        return results
    
    def scan_specific_stocks(self, symbols: List[str], parallel: bool = True) -> List[Dict]:
        """
        Scan specific list of stocks with optional parallel processing.
        
        Args:
            symbols: List of stock symbols to scan
            parallel: Use parallel processing (default True)
        
        Returns:
            List of analysis results
        
        Example:
            >>> scanner = StockScanner()
            >>> symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]
            >>> results = scanner.scan_specific_stocks(symbols)
        """
        logger.info(f"Scanning {len(symbols)} specific stocks...")
        start_time = time.time()
        
        if parallel:
            logger.info(f"Using parallel processing with {self.max_workers} workers")
            results = self._scan_parallel(symbols)
        else:
            logger.info("Using sequential processing")
            results = self._scan_sequential(symbols)
        
        # Filter out None results
        results = [r for r in results if r is not None]
        
        # Sort results
        results = sorted(
            results,
            key=lambda x: x["model_score"],
            reverse=True
        )
        
        elapsed_time = time.time() - start_time
        logger.info(f"Scanned {len(results)}/{len(symbols)} stocks successfully in {elapsed_time:.2f}s")
        
        return results


if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 100)
    print("AI STOCK ANALYZER - PARALLEL STOCK SCANNER")
    print("=" * 100)
    print()
    
    # Initialize scanner with parallel processing
    scanner = StockScanner(period="1y", max_workers=10)
    
    # Scan limited set for testing (remove limit for full scan)
    print("Scanning NSE stocks with PARALLEL PROCESSING (limited to 20 for demo)...")
    print("Remove limit parameter to scan all stocks in universe")
    print()
    
    start_time = time.time()
    results = scanner.scan_all_stocks(limit=20, parallel=True)
    elapsed_time = time.time() - start_time
    
    if not results:
        print("No stocks found or all scans failed.")
        print("Check your internet connection and try again.")
        sys.exit(1)
    
    print("\n" + "=" * 100)
    print("TOP STOCK OPPORTUNITIES")
    print("=" * 100)
    
    print(f"\n{'Rank':<6} {'Symbol':<12} {'Legacy':<8} {'Model':<8} {'Rating':<12} {'Price':<12} {'Signal':<12}")
    print("-" * 100)
    
    for i, r in enumerate(results[:10], 1):
        print(
            f"{i:<6} "
            f"{r['symbol']:<12} "
            f"{r['score']:<8} "
            f"{r['model_score']:<8} "
            f"{r['model_rating']:<12} "
            f"₹{r['price']:<11,.2f} "
            f"{r['signal']:<12}"
        )
    
    print("\n" + "=" * 100)
    print(f"SCAN STATISTICS")
    print("=" * 100)
    print(f"Total stocks analyzed: {len(results)}")
    print(f"Total execution time: {elapsed_time:.2f}s")
    print(f"Average time per stock: {elapsed_time/len(results):.2f}s" if results else "N/A")
    print(f"Parallel workers: {scanner.max_workers}")
    print("=" * 100)
    
    print("\nLegacy Scoring System:")
    print(" +1 : RSI between 50–70 (momentum)")
    print(" +1 : MACD bullish crossover")
    print(" +1 : MA20 > MA50 (uptrend)")
    print(" +1 : Volume > Volume MA20")
    print(" +1 : Resistance breakout")
    print(" +0.5 : Volume breakout confirmation")
    
    print("\nModel Scoring System (0-100):")
    print(" • Momentum Score (30%): RSI, MACD, price momentum")
    print(" • Trend Score (35%): Moving averages, trend strength")
    print(" • Volume Score (20%): Volume patterns, accumulation")
    print(" • Breakout Score (15%): Resistance breakout, consolidation")
    
    print("\nSignals from BreakoutDetector:")
    print(" STRONG_BUY | BUY | HOLD | SELL | STRONG_SELL")
    
    print("\n" + "=" * 100)
    print("PERFORMANCE FEATURES:")
    print("  ✓ Parallel processing with ThreadPoolExecutor")
    print("  ✓ Dynamic data fetching from Yahoo Finance API")
    print("  ✓ No local CSV files required")
    print("  ✓ Real-time market data")
    print("  ✓ Comprehensive technical analysis")
    print("  ✓ Multi-factor scoring system")
    print("=" * 100)
