import sys
from pathlib import Path
import pandas as pd

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from indicators.technical_indicators import TechnicalIndicators
from models.stock_scoring_model import StockScoringModel


def test_scoring_model():
    """Test the stock scoring model with detailed breakdown."""
    
    # Load sample stock data
    file_path = "data/raw/RELIANCE.csv"
    
    print("=" * 80)
    print("STOCK SCORING MODEL - DETAILED BREAKDOWN TEST")
    print("=" * 80)
    print()
    
    # Load and prepare data
    df = pd.read_csv(file_path, skiprows=[1], index_col=0, parse_dates=True)
    df = df.dropna(subset=['Close'])
    
    numeric_cols = ['Close', 'High', 'Low', 'Open', 'Volume']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    df = df.dropna()
    
    # Calculate indicators
    indicator_engine = TechnicalIndicators(df)
    df = indicator_engine.add_all_indicators()
    
    # Initialize scoring model
    model = StockScoringModel(data=df)
    
    # Calculate final score
    result = model.calculate_final_score()
    
    print(f"Stock: RELIANCE")
    print(f"Current Price: ₹{df.iloc[-1]['Close']:.2f}")
    print()
    
    print("-" * 80)
    print(f"FINAL SCORE: {result['final_score']:.2f}/100")
    print(f"RATING: {result['rating']}")
    print("-" * 80)
    print()
    
    print("COMPONENT SCORES:")
    print()
    
    # Momentum Score
    momentum = result['momentum']
    print(f"1. Momentum Score: {momentum['score']:.2f}/100 (Weight: 30%)")
    print(f"   - RSI Score: {momentum['rsi_score']:.2f}")
    print(f"   - MACD Score: {momentum['macd_score']:.2f}")
    print(f"   - ROC Score: {momentum['roc_score']:.2f}")
    if 'details' in momentum:
        if 'rsi' in momentum['details']:
            print(f"   - RSI Value: {momentum['details']['rsi']:.2f}")
        if 'roc' in momentum['details']:
            print(f"   - ROC: {momentum['details']['roc']:.2f}%")
    print()
    
    # Trend Score
    trend = result['trend']
    print(f"2. Trend Score: {trend['score']:.2f}/100 (Weight: 35%)")
    print(f"   - MA Alignment Score: {trend['ma_alignment_score']:.2f}")
    print(f"   - Trend Strength Score: {trend['trend_strength_score']:.2f}")
    print(f"   - Consistency Score: {trend['consistency_score']:.2f}")
    if 'details' in trend:
        if 'ma_alignment' in trend['details']:
            print(f"   - MA Alignment: {trend['details']['ma_alignment']}")
        if 'trend_slope' in trend['details']:
            print(f"   - Trend Slope: {trend['details']['trend_slope']:.2f}%")
    print()
    
    # Volume Score
    volume = result['volume']
    print(f"3. Volume Score: {volume['score']:.2f}/100 (Weight: 20%)")
    print(f"   - Volume Trend Score: {volume['volume_trend_score']:.2f}")
    print(f"   - Accumulation Score: {volume['accumulation_score']:.2f}")
    print(f"   - Relative Volume Score: {volume['relative_volume_score']:.2f}")
    if 'details' in volume:
        if 'volume_ratio' in volume['details']:
            print(f"   - Volume Ratio: {volume['details']['volume_ratio']:.2f}x")
    print()
    
    # Breakout Score
    breakout = result['breakout']
    print(f"4. Breakout Score: {breakout['score']:.2f}/100 (Weight: 15%)")
    print(f"   - Resistance Breakout Score: {breakout['resistance_breakout_score']:.2f}")
    print(f"   - Consolidation Score: {breakout['consolidation_score']:.2f}")
    print(f"   - Volume Confirmation Score: {breakout['volume_confirmation_score']:.2f}")
    if 'details' in breakout:
        if 'resistance_breakout' in breakout['details']:
            print(f"   - Resistance Breakout: {breakout['details']['resistance_breakout']}")
        if 'consolidating' in breakout['details']:
            print(f"   - Consolidating: {breakout['details']['consolidating']}")
    print()
    
    print("=" * 80)
    print("INTERPRETATION:")
    print("=" * 80)
    
    if result['rating'] == 'STRONG_BUY':
        print("Strong bullish signals across multiple factors.")
        print("Consider for aggressive entry.")
    elif result['rating'] == 'BUY':
        print("Positive momentum with good trend support.")
        print("Suitable for accumulation.")
    elif result['rating'] == 'HOLD':
        print("Mixed signals. Wait for clearer direction.")
        print("Monitor for breakout or breakdown.")
    elif result['rating'] == 'SELL':
        print("Weak momentum and trend deterioration.")
        print("Consider reducing exposure.")
    else:  # STRONG_SELL
        print("Strong bearish signals. High risk.")
        print("Exit or avoid entry.")
    
    print("=" * 80)


if __name__ == "__main__":
    test_scoring_model()
