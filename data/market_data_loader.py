"""Dynamic market data loader for NSE stocks using yfinance API."""

import logging
import pandas as pd
import yfinance as yf
from typing import List, Optional, Dict
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class MarketDataLoader:
    """
    Responsible for dynamically fetching NSE stock market data using yfinance API.
    
    This class handles:
    - Fetching real-time stock price data from Yahoo Finance
    - Supporting NSE stock symbols (e.g., RELIANCE.NS, INFY.NS)
    - Returning data in format compatible with TechnicalIndicators and BreakoutDetector
    - Providing list of major NSE stocks
    - Error handling for API failures
    
    The returned dataframe format matches the existing CSV-based system:
        - Index: Date (datetime)
        - Columns: Open, High, Low, Close, Volume
    
    Attributes:
        cache (Dict): Optional cache for storing fetched data
        use_cache (bool): Whether to use caching
    
    Example:
        >>> loader = MarketDataLoader()
        >>> df = loader.get_stock_data("RELIANCE.NS", period="1y")
        >>> print(df.head())
        >>> 
        >>> universe = loader.get_nse_universe()
        >>> print(f"NSE stocks: {len(universe)}")
    """
    
    def __init__(self, use_cache: bool = True):
        """
        Initialize the MarketDataLoader.
        
        Args:
            use_cache: Whether to cache fetched data (default True)
        """
        self.use_cache = use_cache
        self.cache = {} if use_cache else None
        
        logger.info("MarketDataLoader initialized")
    
    def get_stock_data(
        self,
        symbol: str,
        period: str = "1y",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        Fetch stock price data from yfinance API.
        
        Args:
            symbol: Stock symbol (e.g., "RELIANCE.NS", "TCS.NS")
            period: Data period - valid values:
                    1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
            interval: Data interval - valid values:
                    1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo
        
        Returns:
            DataFrame with columns: Open, High, Low, Close, Volume
            Index: Date (datetime)
            Returns None if fetch fails
        
        Example:
            >>> loader = MarketDataLoader()
            >>> df = loader.get_stock_data("INFY.NS", period="6mo", interval="1d")
            >>> print(f"Rows: {len(df)}, Columns: {df.columns.tolist()}")
        """
        # Check cache first
        cache_key = f"{symbol}_{period}_{interval}"
        if self.use_cache and cache_key in self.cache:
            logger.info(f"Returning cached data for {symbol}")
            return self.cache[cache_key].copy()
        
        try:
            logger.info(f"Fetching data for {symbol} (period={period}, interval={interval})")
            
            # Create ticker object
            ticker = yf.Ticker(symbol)
            
            # Fetch historical data
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                logger.warning(f"No data returned for {symbol}")
                return None
            
            # Ensure we have required columns
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            missing_cols = [col for col in required_cols if col not in df.columns]
            
            if missing_cols:
                logger.error(f"Missing required columns for {symbol}: {missing_cols}")
                return None
            
            # Select only required columns
            df = df[required_cols]
            
            # Clean data
            df = df.dropna(subset=['Close'])
            
            # Convert to numeric (handle any string values)
            for col in required_cols:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Drop rows with NaN values
            df = df.dropna()
            
            # Ensure index is datetime
            if not isinstance(df.index, pd.DatetimeIndex):
                df.index = pd.to_datetime(df.index)
            
            # Sort by date
            df = df.sort_index()
            
            logger.info(f"Successfully fetched {len(df)} rows for {symbol}")
            
            # Cache the result
            if self.use_cache:
                self.cache[cache_key] = df.copy()
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {e}")
            return None
    
    def get_stock_data_range(
        self,
        symbol: str,
        start_date: str,
        end_date: str,
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        Fetch stock price data for a specific date range.
        
        Args:
            symbol: Stock symbol (e.g., "RELIANCE.NS")
            start_date: Start date in format "YYYY-MM-DD"
            end_date: End date in format "YYYY-MM-DD"
            interval: Data interval (default "1d")
        
        Returns:
            DataFrame with OHLCV data or None if fetch fails
        
        Example:
            >>> loader = MarketDataLoader()
            >>> df = loader.get_stock_data_range("TCS.NS", "2024-01-01", "2024-12-31")
        """
        try:
            logger.info(f"Fetching data for {symbol} from {start_date} to {end_date}")
            
            ticker = yf.Ticker(symbol)
            df = ticker.history(start=start_date, end=end_date, interval=interval)
            
            if df.empty:
                logger.warning(f"No data returned for {symbol}")
                return None
            
            # Process data same as get_stock_data
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            df = df[required_cols]
            df = df.dropna(subset=['Close'])
            
            for col in required_cols:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            df = df.dropna()
            df = df.sort_index()
            
            logger.info(f"Successfully fetched {len(df)} rows for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {e}")
            return None
    
    def get_nifty500_universe(self) -> List[str]:
        """
        Dynamically fetch Nifty 500 stock universe from NSE India.
        
        Fetches the official Nifty 500 constituent list from NSE archives
        and converts symbols to Yahoo Finance format (SYMBOL.NS).
        
        Returns:
            List of Nifty 500 stock symbols with .NS suffix
            Falls back to Nifty 50 if fetch fails
        
        Example:
            >>> loader = MarketDataLoader()
            >>> universe = loader.get_nifty500_universe()
            >>> print(f"Nifty 500 stocks: {len(universe)}")
        """
        try:
            logger.info("Fetching Nifty 500 universe from NSE India...")
            
            # NSE India Nifty 500 constituent list
            url = "https://archives.nseindia.com/content/indices/ind_nifty500list.csv"
            
            # Fetch CSV
            df = pd.read_csv(url)
            
            # Extract Symbol column
            if 'Symbol' in df.columns:
                symbols = df['Symbol'].tolist()
            elif 'symbol' in df.columns:
                symbols = df['symbol'].tolist()
            else:
                logger.error("Symbol column not found in Nifty 500 CSV")
                return self._get_nifty50_fallback()
            
            # Convert to Yahoo Finance format (add .NS suffix)
            nse_symbols = [f"{symbol}.NS" for symbol in symbols if pd.notna(symbol)]
            
            logger.info(f"Successfully loaded {len(nse_symbols)} stocks from Nifty 500")
            return nse_symbols
            
        except Exception as e:
            logger.warning(f"Failed to fetch Nifty 500 universe: {e}")
            logger.info("Falling back to Nifty 50 predefined list")
            return self._get_nifty50_fallback()
    
    def _get_nifty50_fallback(self) -> List[str]:
        """
        Get predefined Nifty 50 stock list as fallback.
        
        Returns:
            List of Nifty 50 stock symbols with .NS suffix
        """
        logger.info("Using Nifty 50 fallback list")
        
        # Nifty 50 stocks (as of 2024)
        nifty50 = [
            # Banking & Financial Services
            "HDFCBANK.NS",
            "ICICIBANK.NS",
            "KOTAKBANK.NS",
            "AXISBANK.NS",
            "SBIN.NS",
            "BAJFINANCE.NS",
            "BAJAJFINSV.NS",
            
            # IT Services
            "TCS.NS",
            "INFY.NS",
            "WIPRO.NS",
            "HCLTECH.NS",
            "TECHM.NS",
            
            # Oil & Gas
            "RELIANCE.NS",
            "ONGC.NS",
            "BPCL.NS",
            
            # Automobiles
            "MARUTI.NS",
            "M&M.NS",
            "TATAMOTORS.NS",
            "BAJAJ-AUTO.NS",
            "EICHERMOT.NS",
            
            # Pharma
            "SUNPHARMA.NS",
            "DRREDDY.NS",
            "CIPLA.NS",
            "DIVISLAB.NS",
            "APOLLOHOSP.NS",
            
            # FMCG
            "HINDUNILVR.NS",
            "ITC.NS",
            "NESTLEIND.NS",
            "BRITANNIA.NS",
            
            # Metals & Mining
            "TATASTEEL.NS",
            "HINDALCO.NS",
            "JSWSTEEL.NS",
            "COALINDIA.NS",
            
            # Infrastructure
            "LT.NS",
            "ULTRACEMCO.NS",
            "GRASIM.NS",
            "ADANIPORTS.NS",
            
            # Telecom
            "BHARTIARTL.NS",
            
            # Power
            "POWERGRID.NS",
            "NTPC.NS",
            
            # Others
            "ASIANPAINT.NS",
            "TITAN.NS",
            "INDUSINDBK.NS",
            "HEROMOTOCO.NS",
        ]
        
        logger.info(f"Fallback list contains {len(nifty50)} stocks")
        return nifty50
    
    def get_nse_universe(self) -> List[str]:
        """
        Get comprehensive NSE stock universe.
        
        Attempts to fetch Nifty 500 stocks dynamically from NSE India.
        Falls back to Nifty 50 if fetch fails.
        
        Returns:
            List of NSE ticker symbols with .NS suffix
        
        Example:
            >>> loader = MarketDataLoader()
            >>> universe = loader.get_nse_universe()
            >>> print(f"Total stocks: {len(universe)}")
            >>> for symbol in universe[:5]:
            ...     print(symbol)
        """
        return self.get_nifty500_universe()
    
    def get_multiple_stocks(
        self,
        symbols: List[str],
        period: str = "1y",
        interval: str = "1d"
    ) -> Dict[str, pd.DataFrame]:
        """
        Fetch data for multiple stocks.
        
        Args:
            symbols: List of stock symbols
            period: Data period
            interval: Data interval
        
        Returns:
            Dictionary mapping symbol to DataFrame
            Skips symbols that fail to fetch
        
        Example:
            >>> loader = MarketDataLoader()
            >>> symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]
            >>> data = loader.get_multiple_stocks(symbols, period="6mo")
            >>> print(f"Fetched data for {len(data)} stocks")
        """
        results = {}
        
        logger.info(f"Fetching data for {len(symbols)} stocks")
        
        for symbol in symbols:
            df = self.get_stock_data(symbol, period=period, interval=interval)
            if df is not None:
                results[symbol] = df
            else:
                logger.warning(f"Skipping {symbol} - fetch failed")
        
        logger.info(f"Successfully fetched {len(results)}/{len(symbols)} stocks")
        return results
    
    def validate_data(self, df: pd.DataFrame, min_rows: int = 200) -> bool:
        """
        Validate that dataframe has sufficient data for analysis.
        
        Args:
            df: DataFrame to validate
            min_rows: Minimum required rows (default 200 for MA200)
        
        Returns:
            True if data is valid, False otherwise
        
        Example:
            >>> loader = MarketDataLoader()
            >>> df = loader.get_stock_data("INFY.NS")
            >>> if loader.validate_data(df):
            ...     print("Data is valid for analysis")
        """
        if df is None or df.empty:
            logger.warning("DataFrame is None or empty")
            return False
        
        if len(df) < min_rows:
            logger.warning(f"Insufficient data: {len(df)} rows (minimum {min_rows})")
            return False
        
        required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        missing = [col for col in required_cols if col not in df.columns]
        
        if missing:
            logger.warning(f"Missing required columns: {missing}")
            return False
        
        # Check for excessive NaN values
        nan_pct = df.isnull().sum().sum() / (len(df) * len(df.columns)) * 100
        if nan_pct > 5:
            logger.warning(f"Too many NaN values: {nan_pct:.1f}%")
            return False
        
        logger.info(f"Data validation passed: {len(df)} rows")
        return True
    
    def clear_cache(self):
        """Clear the data cache."""
        if self.cache:
            self.cache.clear()
            logger.info("Cache cleared")
    
    def get_latest_price(self, symbol: str) -> Optional[float]:
        """
        Get the latest closing price for a symbol.
        
        Args:
            symbol: Stock symbol
        
        Returns:
            Latest closing price or None if fetch fails
        
        Example:
            >>> loader = MarketDataLoader()
            >>> price = loader.get_latest_price("RELIANCE.NS")
            >>> print(f"Latest price: ₹{price:.2f}")
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Try different price fields
            price = info.get('currentPrice') or info.get('regularMarketPrice')
            
            if price:
                logger.info(f"Latest price for {symbol}: ₹{price:.2f}")
                return float(price)
            
            # Fallback: get from history
            df = self.get_stock_data(symbol, period="5d", interval="1d")
            if df is not None and not df.empty:
                price = df['Close'].iloc[-1]
                logger.info(f"Latest price for {symbol}: ₹{price:.2f}")
                return float(price)
            
            logger.warning(f"Could not fetch latest price for {symbol}")
            return None
            
        except Exception as e:
            logger.error(f"Error fetching latest price for {symbol}: {e}")
            return None


if __name__ == "__main__":
    # Example usage and testing
    print("=" * 80)
    print("MARKET DATA LOADER - TEST")
    print("=" * 80)
    print()
    
    # Initialize loader
    loader = MarketDataLoader()
    
    # Test 1: Get single stock data
    print("TEST 1: Fetch single stock data")
    print("-" * 80)
    symbol = "RELIANCE.NS"
    df = loader.get_stock_data(symbol, period="1y")
    
    if df is not None:
        print(f"Symbol: {symbol}")
        print(f"Rows: {len(df)}")
        print(f"Columns: {df.columns.tolist()}")
        print(f"Date range: {df.index[0]} to {df.index[-1]}")
        print(f"\nFirst 3 rows:")
        print(df.head(3))
        print(f"\nLast 3 rows:")
        print(df.tail(3))
        print(f"\nData validation: {loader.validate_data(df)}")
    else:
        print(f"Failed to fetch data for {symbol}")
    
    print("\n" + "=" * 80)
    print("TEST 2: Get NSE universe")
    print("-" * 80)
    universe = loader.get_nse_universe()
    print(f"Total stocks in universe: {len(universe)}")
    print(f"First 10 stocks:")
    for i, stock in enumerate(universe[:10], 1):
        print(f"  {i}. {stock}")
    
    print("\n" + "=" * 80)
    print("TEST 3: Get latest price")
    print("-" * 80)
    test_symbols = ["INFY.NS", "TCS.NS", "HDFCBANK.NS"]
    for sym in test_symbols:
        price = loader.get_latest_price(sym)
        if price:
            print(f"{sym}: ₹{price:,.2f}")
    
    print("\n" + "=" * 80)
    print("TEST 4: Fetch multiple stocks")
    print("-" * 80)
    symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]
    data_dict = loader.get_multiple_stocks(symbols, period="6mo")
    print(f"Successfully fetched {len(data_dict)}/{len(symbols)} stocks")
    for sym, data in data_dict.items():
        print(f"  {sym}: {len(data)} rows")
    
    print("\n" + "=" * 80)
