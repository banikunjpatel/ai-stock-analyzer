"""Example script demonstrating CorePortfolioEngine usage."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from portfolio.core_portfolio_engine import CorePortfolioEngine
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def example_generate_core_portfolio():
    """Example: Generate core portfolio candidates."""
    logger.info("=== Example 1: Generate Core Portfolio ===")
    
    print("\n" + "="*80)
    print("CORE PORTFOLIO GENERATION")
    print("="*80)
    
    # Initialize engine
    engine = CorePortfolioEngine(
        data_folder='data/raw',
        min_data_points=200,
        rsi_min=50.0,
        rsi_max=65.0
    )
    
    # Load stock files
    print("\nLoading stock files...")
    files = engine.load_stock_files()
    print(f"Found {len(files)} stock files")
    
    # Generate candidates
    print("\nAnalyzing stocks for core portfolio suitability...")
    print("Applying criteria:")
    print("  ✓ MA50 > MA200 (Golden Cross)")
    print("  ✓ RSI between 50-65")
    print("  ✓ No recent breakdown")
    print("  ✓ Volume accumulation")
    print("  ✓ Strong trend strength")
    print()
    
    candidates = engine.generate_core_candidates(max_stocks=10, min_score=60.0)
    
    # Print summary
    engine.print_summary(candidates)
    
    # Export results
    if candidates:
        engine.export_candidates('data/processed/core_portfolio_candidates.csv')


def example_analyze_single_stock():
    """Example: Analyze a single stock in detail."""
    logger.info("=== Example 2: Detailed Stock Analysis ===")
    
    engine = CorePortfolioEngine()
    files = engine.load_stock_files()
    
    if not files:
        print("No stock files found")
        return
    
    # Analyze first stock
    result = engine.analyze_stock(files[0])
    
    if result:
        print("\n" + "="*80)
        print(f"DETAILED ANALYSIS: {result['symbol']}")
        print("="*80)
        
        print(f"\nQualifies for Core Portfolio: {'✅ YES' if result['qualifies'] else '❌ NO'}")
        print(f"Overall Score: {result['score']:.2f}/100")
        print(f"Current Price: ₹{result['current_price']:.2f}")
        
        print(f"\n1. Golden Cross (MA50 > MA200):")
        print(f"   Status: {'✅ PASS' if result['golden_cross'] else '❌ FAIL'}")
        if result['ma50'] and result['ma200']:
            print(f"   MA50: ₹{result['ma50']:.2f}")
            print(f"   MA200: ₹{result['ma200']:.2f}")
            print(f"   Separation: {result['ma_strength']:.2f}%")
        
        print(f"\n2. RSI Range (50-65):")
        print(f"   Status: {'✅ PASS' if result['rsi_in_range'] else '❌ FAIL'}")
        if result['rsi']:
            print(f"   RSI: {result['rsi']:.2f}")
            print(f"   Quality: {result['rsi_quality']:.2%}")
        
        print(f"\n3. No Recent Breakdown:")
        print(f"   Status: {'✅ PASS' if result['no_breakdown'] else '❌ FAIL'}")
        print(f"   Distance from Low: {result['distance_from_low']:.2f}%")
        
        print(f"\n4. Volume Accumulation:")
        print(f"   Status: {'✅ PASS' if result['volume_accumulation'] else '❌ FAIL'}")
        print(f"   Volume Trend: {result['volume_trend']:.2f}%")
        print(f"   Above Average: {result['volume_above_avg_pct']:.1f}%")
        
        print(f"\n5. Trend Strength:")
        print(f"   Strength: {result['trend_strength']:.2%}")
        print(f"   Consistency: {result['trend_consistency']:.2%}")
        print(f"   Direction: {result['trend_direction']}")
        
        print("\n" + "="*80)
        
        if result['qualifies']:
            print("✅ RECOMMENDATION: SUITABLE FOR CORE PORTFOLIO")
            print("   This stock meets all criteria for long-term investment.")
        else:
            print("❌ RECOMMENDATION: NOT SUITABLE FOR CORE PORTFOLIO")
            print("   This stock does not meet all required criteria.")
        
        print("="*80)


def example_compare_stocks():
    """Example: Compare multiple stocks."""
    logger.info("=== Example 3: Compare Multiple Stocks ===")
    
    engine = CorePortfolioEngine()
    files = engine.load_stock_files()
    
    print("\n" + "="*80)
    print("STOCK COMPARISON FOR CORE PORTFOLIO")
    print("="*80)
    
    print(f"\n{'Symbol':<12} {'Qualifies':<12} {'Score':<8} {'Golden Cross':<14} {'RSI':<8} {'Trend':<18}")
    print("-" * 80)
    
    for filepath in files[:10]:  # Analyze first 10 stocks
        result = engine.analyze_stock(filepath)
        
        if result:
            qualifies = '✅ YES' if result['qualifies'] else '❌ NO'
            gc = '✅' if result['golden_cross'] else '❌'
            rsi_status = '✅' if result['rsi_in_range'] else '❌'
            
            print(f"{result['symbol']:<12} {qualifies:<12} {result['score']:<8.1f} "
                  f"{gc:<14} {rsi_status:<8} {result['trend_direction']:<18}")
    
    print("\n" + "="*80)


def example_filter_by_criteria():
    """Example: Filter stocks by specific criteria."""
    logger.info("=== Example 4: Filter by Criteria ===")
    
    engine = CorePortfolioEngine()
    engine.load_stock_files()
    
    # Generate all candidates (lower threshold)
    all_results = []
    for filepath in engine.stock_files:
        result = engine.analyze_stock(filepath)
        if result:
            all_results.append(result)
    
    print("\n" + "="*80)
    print("FILTERED RESULTS")
    print("="*80)
    
    # Filter 1: Stocks with golden cross
    golden_cross_stocks = [r for r in all_results if r['golden_cross']]
    print(f"\n1. Stocks with Golden Cross: {len(golden_cross_stocks)}")
    for stock in golden_cross_stocks[:5]:
        print(f"   {stock['symbol']:<12} MA Strength: {stock['ma_strength']:.2f}%")
    
    # Filter 2: Stocks with perfect RSI range
    perfect_rsi = [r for r in all_results if r['rsi_in_range'] and r['rsi_quality'] > 0.8]
    print(f"\n2. Stocks with Perfect RSI: {len(perfect_rsi)}")
    for stock in perfect_rsi[:5]:
        print(f"   {stock['symbol']:<12} RSI: {stock['rsi']:.2f}")
    
    # Filter 3: Stocks with strong volume accumulation
    strong_volume = [r for r in all_results if r['volume_accumulation'] and r['volume_trend'] > 10]
    print(f"\n3. Stocks with Strong Volume Accumulation: {len(strong_volume)}")
    for stock in strong_volume[:5]:
        print(f"   {stock['symbol']:<12} Volume Trend: {stock['volume_trend']:.2f}%")
    
    # Filter 4: Stocks meeting all criteria
    all_criteria = [r for r in all_results if r['qualifies']]
    print(f"\n4. Stocks Meeting ALL Criteria: {len(all_criteria)}")
    for stock in all_criteria[:5]:
        print(f"   {stock['symbol']:<12} Score: {stock['score']:.2f}")
    
    print("\n" + "="*80)


def example_score_breakdown():
    """Example: Show score breakdown for top candidates."""
    logger.info("=== Example 5: Score Breakdown ===")
    
    engine = CorePortfolioEngine()
    candidates = engine.generate_core_candidates(max_stocks=5, min_score=60.0)
    
    if not candidates:
        print("\nNo candidates found meeting the criteria.")
        return
    
    print("\n" + "="*80)
    print("SCORE BREAKDOWN - TOP CANDIDATES")
    print("="*80)
    
    for i, stock in enumerate(candidates, 1):
        print(f"\n{i}. {stock['symbol']} - Overall Score: {stock['score']:.2f}/100")
        print("-" * 80)
        
        # Component scores (approximate breakdown)
        print(f"   Golden Cross:        {'✅' if stock['golden_cross'] else '❌':<3} "
              f"(Strength: {stock['ma_strength']:.2f}%)")
        print(f"   RSI Range:           {'✅' if stock['rsi_in_range'] else '❌':<3} "
              f"(RSI: {stock['rsi']:.2f}, Quality: {stock['rsi_quality']:.2%})")
        print(f"   No Breakdown:        {'✅' if stock['no_breakdown'] else '❌':<3} "
              f"(Distance: {stock['distance_from_low']:.2f}%)")
        print(f"   Volume Accumulation: {'✅' if stock['volume_accumulation'] else '❌':<3} "
              f"(Trend: {stock['volume_trend']:.2f}%)")
        print(f"   Trend Strength:      {stock['trend_strength']:.2%} "
              f"(Consistency: {stock['trend_consistency']:.2%})")
        
        print(f"\n   Current Price: ₹{stock['current_price']:.2f}")
        print(f"   Trend Direction: {stock['trend_direction']}")
    
    print("\n" + "="*80)


if __name__ == "__main__":
    print("Core Portfolio Engine Examples\n")
    
    # Run examples
    try:
        example_generate_core_portfolio()
        print("\n" + "="*80 + "\n")
        
        example_analyze_single_stock()
        print("\n" + "="*80 + "\n")
        
        example_compare_stocks()
        print("\n" + "="*80 + "\n")
        
        example_filter_by_criteria()
        print("\n" + "="*80 + "\n")
        
        example_score_breakdown()
        
    except KeyboardInterrupt:
        print("\n\nExecution interrupted by user")
    except Exception as e:
        logger.error(f"Error in examples: {e}", exc_info=True)
