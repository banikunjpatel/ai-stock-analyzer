"""Example script demonstrating BreakoutDetector usage."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from indicators.breakout_detector import BreakoutDetector
from pipelines.data_ingestion import StockDataIngestion
import logging
import pandas as pd

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def load_sample_data(symbol='RELIANCE.NS'):
    """Load sample stock data."""
    ingestion = StockDataIngestion()
    data = ingestion.fetch_stock_data(symbol, period='6mo')
    
    if data is None:
        # Try loading from CSV
        try:
            data = pd.read_csv(f'data/raw/{symbol.replace(".NS", "")}.csv', 
                             skiprows=[1], index_col=0, parse_dates=True)
            data = data.dropna(subset=['Close'])
            numeric_cols = ['Close', 'High', 'Low', 'Open', 'Volume']
            for col in numeric_cols:
                if col in data.columns:
                    data[col] = pd.to_numeric(data[col], errors='coerce')
            data = data.dropna()
        except:
            logger.error(f"Could not load data for {symbol}")
            return None
    
    return data


def example_resistance_breakout():
    """Example: Detect resistance breakout."""
    logger.info("=== Example 1: Resistance Breakout Detection ===")
    
    data = load_sample_data('RELIANCE.NS')
    if data is None:
        print("Failed to load data")
        return
    
    detector = BreakoutDetector(data=data, lookback_period=20)
    result = detector.detect_resistance_breakout()
    
    print("\n" + "="*70)
    print("RESISTANCE BREAKOUT ANALYSIS")
    print("="*70)
    print(f"Is Breakout: {result['is_breakout']}")
    print(f"Resistance Level: ₹{result['resistance_level']:.2f}" if result['resistance_level'] else "N/A")
    print(f"Current Price: ₹{result['current_price']:.2f}" if result['current_price'] else "N/A")
    print(f"Breakout Strength: {result['breakout_strength']:.2%}")
    print(f"Volume Confirmed: {result['volume_confirmed']}")
    print(f"Price Above Resistance: {result['price_above_resistance']:.2f}%")
    print(f"Breakout Type: {result['breakout_type']}")
    
    if result['is_breakout']:
        print("\n✅ RESISTANCE BREAKOUT DETECTED!")
        print("   Consider this a bullish signal for potential long entry.")
    else:
        print("\n➡️  No resistance breakout detected.")


def example_consolidation():
    """Example: Detect consolidation pattern."""
    logger.info("=== Example 2: Consolidation Detection ===")
    
    data = load_sample_data('TCS.NS')
    if data is None:
        print("Failed to load data")
        return
    
    detector = BreakoutDetector(data=data, consolidation_threshold=0.05)
    result = detector.detect_consolidation(min_bars=15)
    
    print("\n" + "="*70)
    print("CONSOLIDATION PATTERN ANALYSIS")
    print("="*70)
    print(f"Is Consolidating: {result['is_consolidating']}")
    print(f"Consolidation Range: {result['consolidation_range']:.2f}%")
    print(f"Support Level: ₹{result['support_level']:.2f}" if result['support_level'] else "N/A")
    print(f"Resistance Level: ₹{result['resistance_level']:.2f}" if result['resistance_level'] else "N/A")
    print(f"Mid Price: ₹{result['mid_price']:.2f}" if result['mid_price'] else "N/A")
    print(f"Duration: {result['duration']} bars")
    print(f"Tightness: {result['tightness']:.2%}")
    print(f"Support Touches: {result['support_touches']}")
    print(f"Resistance Touches: {result['resistance_touches']}")
    print(f"Pattern Type: {result['pattern_type']}")
    
    if result['is_consolidating']:
        print("\n📊 CONSOLIDATION DETECTED!")
        print("   Price is range-bound. Watch for breakout in either direction.")
        print(f"   Buy above: ₹{result['resistance_level']:.2f}")
        print(f"   Sell below: ₹{result['support_level']:.2f}")
    else:
        print("\n➡️  No consolidation pattern detected. Stock is trending.")


def example_volume_breakout():
    """Example: Detect volume breakout."""
    logger.info("=== Example 3: Volume Breakout Detection ===")
    
    data = load_sample_data('INFY.NS')
    if data is None:
        print("Failed to load data")
        return
    
    detector = BreakoutDetector(data=data, volume_multiplier=2.0)
    result = detector.detect_volume_breakout()
    
    print("\n" + "="*70)
    print("VOLUME BREAKOUT ANALYSIS")
    print("="*70)
    print(f"Is Volume Breakout: {result['is_volume_breakout']}")
    print(f"Current Volume: {result['current_volume']:,.0f}" if result['current_volume'] else "N/A")
    print(f"Average Volume: {result['average_volume']:,.0f}" if result['average_volume'] else "N/A")
    print(f"Volume Ratio: {result['volume_ratio']:.2f}x")
    print(f"Volume Strength: {result['volume_strength']:.2%}")
    print(f"Price Direction: {result['price_direction']}")
    print(f"Price Change: {result['price_change_pct']:.2f}%")
    print(f"Breakout Type: {result['breakout_type']}")
    
    if result['is_volume_breakout']:
        print(f"\n🔊 VOLUME BREAKOUT DETECTED!")
        print(f"   Volume is {result['volume_ratio']:.2f}x the average.")
        if result['price_direction'] == 'UP':
            print("   ✅ Bullish: High volume with price increase")
        elif result['price_direction'] == 'DOWN':
            print("   ❌ Bearish: High volume with price decrease")
        else:
            print("   ⚠️  Neutral: High volume without clear direction")
    else:
        print("\n➡️  No unusual volume activity detected.")


def example_range_breakout():
    """Example: Detect range breakout."""
    logger.info("=== Example 4: Range Breakout Detection ===")
    
    data = load_sample_data('HDFCBANK.NS')
    if data is None:
        print("Failed to load data")
        return
    
    detector = BreakoutDetector(data=data)
    result = detector.detect_range_breakout()
    
    print("\n" + "="*70)
    print("RANGE BREAKOUT ANALYSIS")
    print("="*70)
    print(f"Is Range Breakout: {result['is_range_breakout']}")
    print(f"Breakout Direction: {result['breakout_direction']}")
    
    if result['consolidation_info']:
        cons = result['consolidation_info']
        print(f"\nConsolidation Info:")
        print(f"  Was Consolidating: {cons['is_consolidating']}")
        print(f"  Range: {cons['consolidation_range']:.2f}%")
        print(f"  Duration: {cons['duration']} bars")
    
    if result['breakout_info']:
        bo = result['breakout_info']
        print(f"\nBreakout Info:")
        if 'resistance_level' in bo:
            print(f"  Resistance: ₹{bo['resistance_level']:.2f}")
        if 'support_level' in bo:
            print(f"  Support: ₹{bo['support_level']:.2f}")
        print(f"  Volume Confirmed: {bo.get('volume_confirmed', False)}")
    
    if result['is_range_breakout']:
        print(f"\n🚀 RANGE BREAKOUT DETECTED!")
        if result['breakout_direction'] == 'UP':
            print("   ✅ Bullish breakout above consolidation range")
        else:
            print("   ❌ Bearish breakdown below consolidation range")
    else:
        print("\n➡️  No range breakout detected.")


def example_all_breakouts():
    """Example: Detect all breakout types."""
    logger.info("=== Example 5: Comprehensive Breakout Analysis ===")
    
    data = load_sample_data('RELIANCE.NS')
    if data is None:
        print("Failed to load data")
        return
    
    detector = BreakoutDetector(data=data)
    results = detector.detect_all_breakouts()
    
    print("\n" + "="*70)
    print("COMPREHENSIVE BREAKOUT ANALYSIS")
    print("="*70)
    
    print(f"\n1. Resistance Breakout:")
    print(f"   Status: {'✅ YES' if results['resistance_breakout']['is_breakout'] else '❌ NO'}")
    if results['resistance_breakout']['is_breakout']:
        print(f"   Strength: {results['resistance_breakout']['breakout_strength']:.2%}")
    
    print(f"\n2. Support Breakdown:")
    print(f"   Status: {'✅ YES' if results['support_breakdown']['is_breakdown'] else '❌ NO'}")
    if results['support_breakdown']['is_breakdown']:
        print(f"   Strength: {results['support_breakdown']['breakdown_strength']:.2%}")
    
    print(f"\n3. Consolidation:")
    print(f"   Status: {'✅ YES' if results['consolidation']['is_consolidating'] else '❌ NO'}")
    if results['consolidation']['is_consolidating']:
        print(f"   Range: {results['consolidation']['consolidation_range']:.2f}%")
        print(f"   Tightness: {results['consolidation']['tightness']:.2%}")
    
    print(f"\n4. Volume Breakout:")
    print(f"   Status: {'✅ YES' if results['volume_breakout']['is_volume_breakout'] else '❌ NO'}")
    if results['volume_breakout']['is_volume_breakout']:
        print(f"   Ratio: {results['volume_breakout']['volume_ratio']:.2f}x")
        print(f"   Direction: {results['volume_breakout']['price_direction']}")
    
    print(f"\n5. Range Breakout:")
    print(f"   Status: {'✅ YES' if results['range_breakout']['is_range_breakout'] else '❌ NO'}")
    if results['range_breakout']['is_range_breakout']:
        print(f"   Direction: {results['range_breakout']['breakout_direction']}")
    
    print(f"\n" + "="*70)
    print(f"OVERALL SIGNAL: {results['overall_signal']}")
    print("="*70)
    
    # Trading recommendation
    signal = results['overall_signal']
    if signal == 'STRONG_BUY':
        print("\n🎯 STRONG BUY SIGNAL")
        print("   Multiple bullish breakout indicators confirmed.")
    elif signal == 'BUY':
        print("\n✅ BUY SIGNAL")
        print("   Bullish breakout detected.")
    elif signal == 'STRONG_SELL':
        print("\n⚠️  STRONG SELL SIGNAL")
        print("   Multiple bearish breakdown indicators confirmed.")
    elif signal == 'SELL':
        print("\n❌ SELL SIGNAL")
        print("   Bearish breakdown detected.")
    else:
        print("\n⏸️  HOLD SIGNAL")
        print("   No clear breakout pattern. Wait for confirmation.")


def example_multiple_stocks():
    """Example: Scan multiple stocks for breakouts."""
    logger.info("=== Example 6: Multi-Stock Breakout Scan ===")
    
    symbols = ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK']
    
    print("\n" + "="*70)
    print("MULTI-STOCK BREAKOUT SCAN")
    print("="*70)
    print(f"\n{'Symbol':<15} {'Resistance':<12} {'Volume':<12} {'Signal':<15}")
    print("-" * 70)
    
    for symbol in symbols:
        try:
            data = load_sample_data(f'{symbol}.NS')
            if data is None:
                continue
            
            detector = BreakoutDetector(data=data)
            results = detector.detect_all_breakouts()
            
            res_status = '✅' if results['resistance_breakout']['is_breakout'] else '❌'
            vol_status = '✅' if results['volume_breakout']['is_volume_breakout'] else '❌'
            
            print(f"{symbol:<15} {res_status:<12} {vol_status:<12} {results['overall_signal']:<15}")
        
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
            continue


if __name__ == "__main__":
    print("Breakout Detector Examples\n")
    
    # Run examples
    try:
        example_resistance_breakout()
        print("\n" + "="*70 + "\n")
        
        example_consolidation()
        print("\n" + "="*70 + "\n")
        
        example_volume_breakout()
        print("\n" + "="*70 + "\n")
        
        example_range_breakout()
        print("\n" + "="*70 + "\n")
        
        example_all_breakouts()
        print("\n" + "="*70 + "\n")
        
        example_multiple_stocks()
        
    except KeyboardInterrupt:
        print("\n\nExecution interrupted by user")
    except Exception as e:
        logger.error(f"Error in examples: {e}", exc_info=True)
