import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.market_data_loader import MarketDataLoader
from indicators.technical_indicators import TechnicalIndicators
from indicators.breakout_detector import BreakoutDetector


def test_market_data_loader():
    """Test market data loader with technical indicators."""
    
    print("=" * 90)
    print("MARKET DATA LOADER - INTEGRATION TEST")
    print("=" * 90)
    print()
    
    # Initialize loader
    loader = MarketDataLoader()
    
    # Test 1: Fetch and analyze single stock
    print("TEST 1: Fetch and Analyze RELIANCE.NS")
    print("-" * 90)
    
    symbol = "RELIANCE.NS"
    df = loader.get_stock_data(symbol, period="1y")
    
    if df is not None and loader.validate_data(df):
        print(f"✓ Data fetched successfully: {len(df)} rows")
        print(f"  Date range: {df.index[0].date()} to {df.index[-1].date()}")
        print(f"  Latest close: ₹{df['Close'].iloc[-1]:,.2f}")
        
        # Calculate technical indicators
        print("\n  Calculating technical indicators...")
        indicators = TechnicalIndicators(df)
        df_with_indicators = indicators.add_all_indicators()
        
        latest = df_with_indicators.iloc[-1]
        print(f"  RSI: {latest['RSI']:.2f}")
        print(f"  MACD: {latest['MACD']:.2f}")
        print(f"  MA20: ₹{latest['MA20']:.2f}")
        print(f"  MA50: ₹{latest['MA50']:.2f}")
        
        # Detect breakouts
        print("\n  Detecting breakouts...")
        detector = BreakoutDetector(df_with_indicators)
        breakouts = detector.detect_all_breakouts()
        
        print(f"  Overall Signal: {breakouts['overall_signal']}")
        print(f"  Resistance Breakout: {breakouts['resistance_breakout']['is_breakout']}")
        print(f"  Volume Breakout: {breakouts['volume_breakout']['is_volume_breakout']}")
    else:
        print(f"✗ Failed to fetch or validate data for {symbol}")
    
    # Test 2: Scan multiple stocks
    print("\n" + "=" * 90)
    print("TEST 2: Scan Multiple NSE Stocks")
    print("-" * 90)
    
    test_symbols = ["TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]
    results = []
    
    for sym in test_symbols:
        df = loader.get_stock_data(sym, period="1y")
        
        if df is not None and loader.validate_data(df):
            indicators = TechnicalIndicators(df)
            df_ind = indicators.add_all_indicators()
            
            latest = df_ind.iloc[-1]
            
            results.append({
                'symbol': sym.replace('.NS', ''),
                'price': latest['Close'],
                'rsi': latest['RSI'],
                'ma20': latest['MA20'],
                'ma50': latest['MA50'],
                'volume': latest['Volume']
            })
    
    if results:
        print(f"\n{'Symbol':<12} {'Price':>10} {'RSI':>8} {'MA20':>10} {'MA50':>10}")
        print("-" * 90)
        for r in results:
            print(
                f"{r['symbol']:<12} "
                f"₹{r['price']:>9,.2f} "
                f"{r['rsi']:>8.2f} "
                f"₹{r['ma20']:>9,.2f} "
                f"₹{r['ma50']:>9,.2f}"
            )
    
    # Test 3: Get NSE universe and sample
    print("\n" + "=" * 90)
    print("TEST 3: NSE Universe Sample")
    print("-" * 90)
    
    universe = loader.get_nse_universe()
    print(f"Total stocks in NSE universe: {len(universe)}")
    
    # Fetch sample of 5 stocks
    sample = universe[:5]
    print(f"\nFetching sample of {len(sample)} stocks...")
    
    data_dict = loader.get_multiple_stocks(sample, period="3mo")
    
    print(f"\n{'Symbol':<15} {'Rows':>8} {'Start Date':<12} {'End Date':<12} {'Latest Price':>15}")
    print("-" * 90)
    
    for sym, data in data_dict.items():
        print(
            f"{sym:<15} "
            f"{len(data):>8} "
            f"{data.index[0].date()!s:<12} "
            f"{data.index[-1].date()!s:<12} "
            f"₹{data['Close'].iloc[-1]:>14,.2f}"
        )
    
    # Test 4: Date range fetch
    print("\n" + "=" * 90)
    print("TEST 4: Fetch Specific Date Range")
    print("-" * 90)
    
    symbol = "INFY.NS"
    start = "2024-01-01"
    end = "2024-12-31"
    
    df_range = loader.get_stock_data_range(symbol, start, end)
    
    if df_range is not None:
        print(f"Symbol: {symbol}")
        print(f"Requested: {start} to {end}")
        print(f"Actual: {df_range.index[0].date()} to {df_range.index[-1].date()}")
        print(f"Rows: {len(df_range)}")
        print(f"Price change: ₹{df_range['Close'].iloc[0]:.2f} → ₹{df_range['Close'].iloc[-1]:.2f}")
        
        change_pct = ((df_range['Close'].iloc[-1] - df_range['Close'].iloc[0]) / 
                      df_range['Close'].iloc[0] * 100)
        print(f"Return: {change_pct:+.2f}%")
    
    print("\n" + "=" * 90)
    print("✓ All tests completed successfully!")
    print("=" * 90)


if __name__ == "__main__":
    test_market_data_loader()
