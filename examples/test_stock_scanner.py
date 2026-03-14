"""Example script demonstrating StockScanner usage."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pipelines.stock_scanner import StockScanner
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def example_basic_scan():
    """Example: Basic stock scanning."""
    logger.info("=== Example 1: Basic Stock Scan ===")
    
    # Initialize scanner
    scanner = StockScanner()
    
    # Load stock files
    files = scanner.load_stock_files()
    print(f"\nFound {len(files)} stock files:")
    for f in files:
        print(f"  - {f.name}")
    
    # Scan all stocks
    print("\nScanning stocks...")
    results = scanner.scan_all_stocks()
    
    print(f"\nSuccessfully analyzed {len(results)} stocks")
    
    # Print summary
    scanner.print_summary()


def example_top_momentum():
    """Example: Get top momentum stocks."""
    logger.info("=== Example 2: Top Momentum Stocks ===")
    
    scanner = StockScanner()
    scanner.scan_all_stocks()
    
    # Get top 5 momentum stocks
    top_stocks = scanner.get_top_momentum_stocks(limit=5)
    
    print("\n" + "="*70)
    print("TOP 5 MOMENTUM STOCKS")
    print("="*70)
    
    for i, stock in enumerate(top_stocks, 1):
        print(f"\n{i}. {stock['symbol']}")
        print(f"   Close Price: ₹{stock['close']:.2f}")
        print(f"   Momentum Score: {stock['momentum_score']:.1f}/100")
        print(f"   Overall Signal: {stock['overall_signal']}")
        print(f"   Trend: {stock['trend']}")
        print(f"   RSI: {stock['rsi']:.2f} ({stock['rsi_signal']})")
        print(f"   MACD: {stock['macd_crossover']}")
        print(f"   Volume Breakout: {'Yes' if stock['volume_breakout'] else 'No'}")


def example_buy_signals():
    """Example: Get stocks with buy signals."""
    logger.info("=== Example 3: Buy Signals ===")
    
    scanner = StockScanner()
    scanner.scan_all_stocks()
    
    # Get buy signals
    buy_stocks = scanner.get_buy_signals()
    
    print("\n" + "="*70)
    print(f"STOCKS WITH BUY SIGNALS ({len(buy_stocks)} found)")
    print("="*70)
    
    if buy_stocks:
        print(f"\n{'Symbol':<15} {'Price':>10} {'Score':>8} {'Signal':<15} {'RSI':>6}")
        print("-" * 70)
        
        for stock in buy_stocks:
            print(f"{stock['symbol']:<15} "
                  f"₹{stock['close']:>9.2f} "
                  f"{stock['momentum_score']:>8.1f} "
                  f"{stock['overall_signal']:<15} "
                  f"{stock['rsi']:>6.1f}")
    else:
        print("\nNo buy signals detected at this time.")


def example_detailed_analysis():
    """Example: Detailed analysis of a single stock."""
    logger.info("=== Example 4: Detailed Stock Analysis ===")
    
    scanner = StockScanner()
    files = scanner.load_stock_files()
    
    if not files:
        print("No stock files found")
        return
    
    # Analyze first stock in detail
    result = scanner.analyze_stock(files[0])
    
    if result:
        print("\n" + "="*70)
        print(f"DETAILED ANALYSIS: {result['symbol']}")
        print("="*70)
        
        print(f"\nPrice Information:")
        print(f"  Current Price: ₹{result['close']:.2f}")
        print(f"  MA 20: ₹{result['ma20']:.2f}" if result['ma20'] else "  MA 20: N/A")
        print(f"  MA 50: ₹{result['ma50']:.2f}" if result['ma50'] else "  MA 50: N/A")
        print(f"  MA 200: ₹{result['ma200']:.2f}" if result['ma200'] else "  MA 200: N/A")
        
        print(f"\nMomentum Indicators:")
        print(f"  RSI: {result['rsi']:.2f} - {result['rsi_signal']}")
        print(f"  MACD: {result['macd']:.4f}")
        print(f"  MACD Signal: {result['macd_signal']:.4f}")
        print(f"  MACD Crossover: {result['macd_crossover']}")
        
        print(f"\nVolume Analysis:")
        print(f"  Current Volume: {result['volume']:,.0f}")
        print(f"  Volume Breakout: {'YES' if result['volume_breakout'] else 'NO'}")
        
        print(f"\nTrend Analysis:")
        print(f"  Trend: {result['trend']}")
        print(f"  MA Crossover: {result['ma_crossover']}")
        
        print(f"\nOverall Assessment:")
        print(f"  Momentum Score: {result['momentum_score']:.1f}/100")
        print(f"  Trading Signal: {result['overall_signal']}")
        
        # Trading recommendation
        print(f"\n{'='*70}")
        print("RECOMMENDATION:")
        print(f"{'='*70}")
        
        if result['overall_signal'] in ['STRONG_BUY', 'BUY']:
            print(f"✅ {result['overall_signal']}")
            print("Consider buying this stock based on positive momentum indicators.")
        elif result['overall_signal'] in ['STRONG_SELL', 'SELL']:
            print(f"❌ {result['overall_signal']}")
            print("Consider selling or avoiding this stock based on negative indicators.")
        else:
            print(f"⏸️  {result['overall_signal']}")
            print("Hold current position or wait for clearer signals.")


def example_export_results():
    """Example: Export scan results to CSV."""
    logger.info("=== Example 5: Export Results ===")
    
    scanner = StockScanner()
    scanner.scan_all_stocks()
    
    # Export to CSV
    output_file = 'data/processed/scan_results.csv'
    scanner.export_results(output_file)
    
    print(f"\n✅ Results exported to: {output_file}")
    print(f"Total stocks: {len(scanner.results)}")


def example_filter_by_criteria():
    """Example: Filter stocks by custom criteria."""
    logger.info("=== Example 6: Custom Filtering ===")
    
    scanner = StockScanner()
    scanner.scan_all_stocks()
    
    # Custom filters
    print("\n" + "="*70)
    print("CUSTOM FILTERS")
    print("="*70)
    
    # Filter 1: High momentum + Uptrend
    high_momentum_uptrend = [
        r for r in scanner.results
        if r['momentum_score'] > 60 and 'UPTREND' in r['trend']
    ]
    
    print(f"\n1. High Momentum + Uptrend: {len(high_momentum_uptrend)} stocks")
    for stock in high_momentum_uptrend[:5]:
        print(f"   {stock['symbol']:<15} Score: {stock['momentum_score']:.1f}")
    
    # Filter 2: RSI Oversold
    oversold = [
        r for r in scanner.results
        if r['rsi_signal'] == 'OVERSOLD'
    ]
    
    print(f"\n2. RSI Oversold: {len(oversold)} stocks")
    for stock in oversold:
        print(f"   {stock['symbol']:<15} RSI: {stock['rsi']:.1f}")
    
    # Filter 3: MACD Bullish Crossover
    macd_bullish = [
        r for r in scanner.results
        if r['macd_crossover'] == 'BULLISH'
    ]
    
    print(f"\n3. MACD Bullish Crossover: {len(macd_bullish)} stocks")
    for stock in macd_bullish:
        print(f"   {stock['symbol']:<15} Signal: {stock['overall_signal']}")
    
    # Filter 4: Volume Breakout
    volume_breakout = [
        r for r in scanner.results
        if r['volume_breakout']
    ]
    
    print(f"\n4. Volume Breakout: {len(volume_breakout)} stocks")
    for stock in volume_breakout:
        print(f"   {stock['symbol']:<15} Trend: {stock['trend']}")


if __name__ == "__main__":
    print("Stock Scanner Examples\n")
    
    # Run examples
    try:
        example_basic_scan()
        print("\n" + "="*70 + "\n")
        
        example_top_momentum()
        print("\n" + "="*70 + "\n")
        
        example_buy_signals()
        print("\n" + "="*70 + "\n")
        
        example_detailed_analysis()
        print("\n" + "="*70 + "\n")
        
        example_export_results()
        print("\n" + "="*70 + "\n")
        
        example_filter_by_criteria()
        
    except KeyboardInterrupt:
        print("\n\nExecution interrupted by user")
    except Exception as e:
        logger.error(f"Error in examples: {e}", exc_info=True)
