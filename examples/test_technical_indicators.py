"""Example script demonstrating TechnicalIndicators usage."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from indicators.technical_indicators import TechnicalIndicators
from pipelines.data_ingestion import StockDataIngestion
import logging
import pandas as pd

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def example_basic_indicators():
    """Example: Calculate basic indicators."""
    logger.info("=== Example 1: Basic Indicators ===")
    
    # First, fetch some data
    ingestion = StockDataIngestion()
    data = ingestion.fetch_stock_data('RELIANCE.NS', period='1y')
    
    if data is None:
        print("Failed to fetch data")
        return
    
    # Initialize indicators
    indicators = TechnicalIndicators(data=data)
    
    # Calculate individual indicators
    rsi = indicators.calculate_rsi(period=14)
    print(f"\nLatest RSI: {rsi.iloc[-1]:.2f}")
    
    macd_data = indicators.calculate_macd()
    print(f"Latest MACD: {macd_data['macd'].iloc[-1]:.2f}")
    print(f"Latest MACD Signal: {macd_data['signal'].iloc[-1]:.2f}")
    
    mas = indicators.calculate_moving_averages([20, 50, 200])
    print(f"\nMoving Averages:")
    print(f"  SMA 20: {mas[20].iloc[-1]:.2f}")
    print(f"  SMA 50: {mas[50].iloc[-1]:.2f}")
    print(f"  SMA 200: {mas[200].iloc[-1]:.2f}")
    
    bb = indicators.calculate_bollinger_bands()
    print(f"\nBollinger Bands:")
    print(f"  Upper: {bb['upper'].iloc[-1]:.2f}")
    print(f"  Middle: {bb['middle'].iloc[-1]:.2f}")
    print(f"  Lower: {bb['lower'].iloc[-1]:.2f}")


def example_all_indicators():
    """Example: Calculate all indicators at once."""
    logger.info("=== Example 2: All Indicators ===")
    
    # Fetch data
    ingestion = StockDataIngestion()
    data = ingestion.fetch_stock_data('TCS.NS', period='6mo')
    
    if data is None:
        print("Failed to fetch data")
        return
    
    # Initialize and calculate all indicators
    indicators = TechnicalIndicators(data=data)
    df_enriched = indicators.add_all_indicators()
    
    print(f"\nOriginal columns: {len(data.columns)}")
    print(f"Enriched columns: {len(df_enriched.columns)}")
    print(f"\nNew indicator columns:")
    
    indicator_cols = [col for col in df_enriched.columns 
                     if col not in ['Open', 'High', 'Low', 'Close', 'Volume', 
                                   'Dividends', 'Stock Splits', 'Symbol']]
    for col in indicator_cols:
        print(f"  - {col}")
    
    # Display last 5 rows with selected indicators
    print(f"\nLast 5 rows (selected indicators):")
    selected_cols = ['Close', 'RSI_14', 'MACD', 'SMA_20', 'SMA_50', 'BB_upper', 'BB_lower']
    print(df_enriched[selected_cols].tail())


def example_latest_signals():
    """Example: Get latest indicator signals."""
    logger.info("=== Example 3: Latest Signals ===")
    
    # Fetch data
    ingestion = StockDataIngestion()
    data = ingestion.fetch_stock_data('INFY.NS', period='3mo')
    
    if data is None:
        print("Failed to fetch data")
        return
    
    # Calculate indicators
    indicators = TechnicalIndicators(data=data)
    indicators.add_all_indicators()
    
    # Get latest signals
    signals = indicators.get_latest_signals()
    
    print(f"\n=== Latest Signals for INFY.NS ===")
    print(f"Close Price: {data['Close'].iloc[-1]:.2f}")
    print(f"\nMomentum Indicators:")
    print(f"  RSI (14): {signals.get('RSI_14', 'N/A'):.2f}")
    print(f"  MACD: {signals.get('MACD', 'N/A'):.2f}")
    print(f"  MACD Signal: {signals.get('MACD_signal', 'N/A'):.2f}")
    
    print(f"\nTrend Indicators:")
    print(f"  SMA 20: {signals.get('SMA_20', 'N/A'):.2f}")
    print(f"  SMA 50: {signals.get('SMA_50', 'N/A'):.2f}")
    print(f"  SMA 200: {signals.get('SMA_200', 'N/A'):.2f}")
    
    print(f"\nVolatility Indicators:")
    print(f"  BB Upper: {signals.get('BB_upper', 'N/A'):.2f}")
    print(f"  BB Lower: {signals.get('BB_lower', 'N/A'):.2f}")
    print(f"  ATR (14): {signals.get('ATR_14', 'N/A'):.2f}")
    
    # Trading signals
    print(f"\n=== Trading Signals ===")
    
    close = data['Close'].iloc[-1]
    rsi = signals.get('RSI_14', 50)
    sma_20 = signals.get('SMA_20', close)
    sma_50 = signals.get('SMA_50', close)
    bb_upper = signals.get('BB_upper', close)
    bb_lower = signals.get('BB_lower', close)
    
    # RSI signals
    if rsi > 70:
        print("⚠️  RSI indicates OVERBOUGHT condition")
    elif rsi < 30:
        print("✅ RSI indicates OVERSOLD condition")
    else:
        print("➡️  RSI in neutral zone")
    
    # Trend signals
    if close > sma_20 > sma_50:
        print("📈 Strong UPTREND (Price > SMA20 > SMA50)")
    elif close < sma_20 < sma_50:
        print("📉 Strong DOWNTREND (Price < SMA20 < SMA50)")
    else:
        print("↔️  Mixed trend signals")
    
    # Bollinger Bands signals
    if close > bb_upper:
        print("⚠️  Price above upper Bollinger Band (overbought)")
    elif close < bb_lower:
        print("✅ Price below lower Bollinger Band (oversold)")
    else:
        print("➡️  Price within Bollinger Bands")


def example_save_indicators():
    """Example: Save enriched data to CSV."""
    logger.info("=== Example 4: Save Indicators ===")
    
    # Fetch data
    ingestion = StockDataIngestion()
    data = ingestion.fetch_stock_data('HDFCBANK.NS', period='1y')
    
    if data is None:
        print("Failed to fetch data")
        return
    
    # Calculate indicators
    indicators = TechnicalIndicators(data=data)
    df_enriched = indicators.add_all_indicators()
    
    # Save to processed folder
    output_path = 'data/processed/HDFCBANK_indicators.csv'
    indicators.save_to_csv(output_path)
    
    print(f"\nEnriched data saved to: {output_path}")
    print(f"Total rows: {len(df_enriched)}")
    print(f"Total columns: {len(df_enriched.columns)}")


def example_load_from_csv():
    """Example: Load data from CSV and calculate indicators."""
    logger.info("=== Example 5: Load from CSV ===")
    
    # First ensure we have a CSV file
    ingestion = StockDataIngestion()
    data = ingestion.fetch_stock_data('RELIANCE.NS', period='6mo')
    
    if data is not None:
        csv_path = 'data/raw/RELIANCE_temp.csv'
        data.to_csv(csv_path)
        
        # Now load and process
        indicators = TechnicalIndicators()
        indicators.load_from_csv(csv_path)
        
        df_enriched = indicators.add_all_indicators()
        
        print(f"\nLoaded from CSV: {csv_path}")
        print(f"Data shape: {df_enriched.shape}")
        print(f"\nSample data with indicators:")
        print(df_enriched[['Close', 'RSI_14', 'MACD', 'SMA_50']].tail(3))


if __name__ == "__main__":
    print("Technical Indicators Examples\n")
    
    # Run examples
    try:
        example_basic_indicators()
        print("\n" + "="*70 + "\n")
        
        example_all_indicators()
        print("\n" + "="*70 + "\n")
        
        example_latest_signals()
        print("\n" + "="*70 + "\n")
        
        example_save_indicators()
        print("\n" + "="*70 + "\n")
        
        example_load_from_csv()
        
    except KeyboardInterrupt:
        print("\n\nExecution interrupted by user")
    except Exception as e:
        logger.error(f"Error in examples: {e}", exc_info=True)
