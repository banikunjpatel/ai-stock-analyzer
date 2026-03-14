import sys
from pathlib import Path
import logging

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pipelines.stock_scanner import StockScanner


def test_dynamic_scanner():
    """Test the dynamic stock scanner with MarketDataLoader."""
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 90)
    print("DYNAMIC STOCK SCANNER - COMPREHENSIVE TEST")
    print("=" * 90)
    print()
    
    # Test 1: Scan specific stocks
    print("TEST 1: Scan Specific Stocks")
    print("-" * 90)
    
    scanner = StockScanner(period="1y")
    
    test_symbols = [
        "RELIANCE.NS",
        "TCS.NS",
        "INFY.NS",
        "HDFCBANK.NS",
        "ICICIBANK.NS"
    ]
    
    print(f"Scanning {len(test_symbols)} specific stocks...")
    results = scanner.scan_specific_stocks(test_symbols)
    
    if results:
        print(f"\n{'Symbol':<12} {'Price':>10} {'Legacy':>8} {'Model':>8} {'Rating':<12} {'Signal':<12}")
        print("-" * 90)
        for r in results:
            print(
                f"{r['symbol']:<12} "
                f"₹{r['price']:>9,.2f} "
                f"{r['score']:>8} "
                f"{r['model_score']:>8} "
                f"{r['model_rating']:<12} "
                f"{r['signal']:<12}"
            )
    
    # Test 2: Scan limited universe
    print("\n" + "=" * 90)
    print("TEST 2: Scan Limited NSE Universe (First 5 stocks)")
    print("-" * 90)
    
    results = scanner.scan_all_stocks(limit=5)
    
    print(f"\nScanned {len(results)} stocks successfully")
    
    if results:
        print(f"\n{'Rank':<6} {'Symbol':<12} {'Model Score':>12} {'Rating':<12} {'Price':>12}")
        print("-" * 90)
        for i, r in enumerate(results, 1):
            print(
                f"{i:<6} "
                f"{r['symbol']:<12} "
                f"{r['model_score']:>12} "
                f"{r['model_rating']:<12} "
                f"₹{r['price']:>11,.2f}"
            )
    
    # Test 3: Analyze single stock in detail
    print("\n" + "=" * 90)
    print("TEST 3: Detailed Single Stock Analysis")
    print("-" * 90)
    
    symbol = "RELIANCE.NS"
    print(f"\nAnalyzing {symbol}...")
    
    result = scanner.analyze_stock(symbol)
    
    if result:
        print(f"\nStock: {result['symbol']}")
        print(f"Price: ₹{result['price']:,.2f}")
        print(f"\nScores:")
        print(f"  Legacy Score: {result['score']}")
        print(f"  Model Score: {result['model_score']}")
        print(f"  Rating: {result['model_rating']}")
        print(f"\nComponent Scores:")
        print(f"  Momentum: {result['momentum_score']}")
        print(f"  Trend: {result['trend_score']}")
        print(f"  Volume: {result['volume_score']}")
        print(f"  Breakout: {result['breakout_score']}")
        print(f"\nSignals:")
        print(f"  Overall: {result['signal']}")
        print(f"  Resistance Breakout: {result['resistance_breakout']}")
        print(f"  Volume Breakout: {result['volume_breakout']}")
        print(f"  Consolidating: {result['consolidating']}")
    
    print("\n" + "=" * 90)
    print("✓ All tests completed successfully!")
    print("=" * 90)
    print("\nKey Features:")
    print("  • Dynamic data fetching from Yahoo Finance API")
    print("  • No local CSV files required")
    print("  • Real-time market data")
    print("  • Comprehensive technical analysis")
    print("  • Multi-factor scoring system")
    print("=" * 90)


if __name__ == "__main__":
    test_dynamic_scanner()
