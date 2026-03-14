# Technical Indicators Module

This module provides comprehensive technical analysis indicators for stock price data.

## TechnicalIndicators Class

The `TechnicalIndicators` class calculates various technical indicators using the `ta` (Technical Analysis) library.

### Supported Indicators

#### Momentum Indicators
- **RSI (Relative Strength Index)**: Measures overbought/oversold conditions (0-100)
  - RSI > 70: Overbought
  - RSI < 30: Oversold

#### Trend Indicators
- **MACD (Moving Average Convergence Divergence)**: Trend-following momentum indicator
  - MACD Line, Signal Line, Histogram
- **Moving Averages**: SMA and EMA
  - 20-day: Short-term trend
  - 50-day: Medium-term trend
  - 200-day: Long-term trend

#### Volatility Indicators
- **Bollinger Bands**: Volatility bands around moving average
  - Upper Band, Middle Band (SMA), Lower Band
  - Bandwidth indicator
- **ATR (Average True Range)**: Measures market volatility

#### Volume Indicators
- **Volume Moving Average**: Identifies unusual trading activity
- **OBV (On-Balance Volume)**: Volume-based momentum indicator

### Usage

#### Basic Usage

```python
from indicators.technical_indicators import TechnicalIndicators
import pandas as pd

# Load your data
data = pd.read_csv('data/raw/RELIANCE.csv', index_col=0, parse_dates=True)

# Initialize
indicators = TechnicalIndicators(data=data)

# Calculate individual indicators
rsi = indicators.calculate_rsi(period=14)
macd = indicators.calculate_macd()
mas = indicators.calculate_moving_averages([20, 50, 200])
bb = indicators.calculate_bollinger_bands()
```

#### Calculate All Indicators

```python
# Calculate all indicators at once
df_enriched = indicators.add_all_indicators()

# View the enriched dataframe
print(df_enriched[['Close', 'RSI_14', 'MACD', 'SMA_50', 'BB_upper']].tail())
```

#### Get Latest Signals

```python
# Get latest indicator values
signals = indicators.get_latest_signals()

print(f"Current RSI: {signals['RSI_14']:.2f}")
print(f"Current MACD: {signals['MACD']:.2f}")
print(f"SMA 50: {signals['SMA_50']:.2f}")
```

#### Load from CSV

```python
indicators = TechnicalIndicators()
indicators.load_from_csv('data/raw/RELIANCE.csv')
df_enriched = indicators.add_all_indicators()
```

#### Save Enriched Data

```python
indicators.save_to_csv('data/processed/RELIANCE_indicators.csv')
```

### Methods

#### calculate_rsi(period=14, add_to_data=True)
Calculate Relative Strength Index.

**Parameters:**
- `period`: RSI period (default: 14)
- `add_to_data`: Add column to dataframe (default: True)

**Returns:** Series with RSI values

#### calculate_macd(fast_period=12, slow_period=26, signal_period=9, add_to_data=True)
Calculate MACD indicator.

**Parameters:**
- `fast_period`: Fast EMA period (default: 12)
- `slow_period`: Slow EMA period (default: 26)
- `signal_period`: Signal line period (default: 9)
- `add_to_data`: Add columns to dataframe (default: True)

**Returns:** Dictionary with 'macd', 'signal', 'histogram'

#### calculate_moving_averages(periods=[20, 50, 200], ma_type='SMA', add_to_data=True)
Calculate moving averages.

**Parameters:**
- `periods`: List of periods (default: [20, 50, 200])
- `ma_type`: 'SMA' or 'EMA' (default: 'SMA')
- `add_to_data`: Add columns to dataframe (default: True)

**Returns:** Dictionary mapping period to Series

#### calculate_bollinger_bands(period=20, std_dev=2.0, add_to_data=True)
Calculate Bollinger Bands.

**Parameters:**
- `period`: Moving average period (default: 20)
- `std_dev`: Standard deviations (default: 2.0)
- `add_to_data`: Add columns to dataframe (default: True)

**Returns:** Dictionary with 'upper', 'middle', 'lower', 'bandwidth'

#### calculate_volume_ma(periods=[20], add_to_data=True)
Calculate volume moving averages.

**Parameters:**
- `periods`: List of periods (default: [20])
- `add_to_data`: Add columns to dataframe (default: True)

**Returns:** Dictionary mapping period to Series

#### calculate_atr(period=14, add_to_data=True)
Calculate Average True Range.

**Parameters:**
- `period`: ATR period (default: 14)
- `add_to_data`: Add column to dataframe (default: True)

**Returns:** Series with ATR values

#### calculate_obv(add_to_data=True)
Calculate On-Balance Volume.

**Parameters:**
- `add_to_data`: Add column to dataframe (default: True)

**Returns:** Series with OBV values

#### add_all_indicators(...)
Calculate and add all indicators at once.

**Parameters:**
- `rsi_period`: RSI period (default: 14)
- `macd_params`: Tuple (fast, slow, signal) (default: (12, 26, 9))
- `ma_periods`: List of MA periods (default: [20, 50, 200])
- `bb_period`: Bollinger Bands period (default: 20)
- `volume_ma_periods`: Volume MA periods (default: [20])
- `include_atr`: Include ATR (default: True)
- `include_obv`: Include OBV (default: True)

**Returns:** DataFrame with all indicators

### Output Columns

After running `add_all_indicators()`, the following columns are added:

**Momentum:**
- `RSI_14`: Relative Strength Index

**Trend:**
- `MACD`: MACD line
- `MACD_signal`: Signal line
- `MACD_histogram`: MACD histogram
- `SMA_20`, `SMA_50`, `SMA_200`: Simple Moving Averages
- `EMA_20`, `EMA_50`, `EMA_200`: Exponential Moving Averages

**Volatility:**
- `BB_upper`: Upper Bollinger Band
- `BB_middle`: Middle Bollinger Band (SMA)
- `BB_lower`: Lower Bollinger Band
- `BB_width`: Bollinger Band width
- `ATR_14`: Average True Range

**Volume:**
- `Volume_MA_20`: Volume Moving Average
- `OBV`: On-Balance Volume

### Trading Signal Interpretation

#### RSI Signals
```python
if rsi > 70:
    # Overbought - potential sell signal
elif rsi < 30:
    # Oversold - potential buy signal
```

#### MACD Signals
```python
if macd > signal:
    # Bullish - MACD above signal line
elif macd < signal:
    # Bearish - MACD below signal line
```

#### Moving Average Signals
```python
if close > sma_50 > sma_200:
    # Strong uptrend
elif close < sma_50 < sma_200:
    # Strong downtrend
```

#### Bollinger Bands Signals
```python
if close > bb_upper:
    # Overbought condition
elif close < bb_lower:
    # Oversold condition
```

### Examples

Run the example script:

```bash
cd ai-stock-analyzer
python examples/test_technical_indicators.py
```

### Integration with Data Ingestion

```python
from pipelines.data_ingestion import StockDataIngestion
from indicators.technical_indicators import TechnicalIndicators

# Fetch data
ingestion = StockDataIngestion()
data = ingestion.fetch_stock_data('RELIANCE.NS', period='1y')

# Calculate indicators
indicators = TechnicalIndicators(data=data)
df_enriched = indicators.add_all_indicators()

# Save enriched data
indicators.save_to_csv('data/processed/RELIANCE_indicators.csv')
```

### Dependencies

- pandas
- numpy
- ta (Technical Analysis library)

Install with:
```bash
pip install pandas numpy ta
```

### Notes

- All indicators handle missing data gracefully
- Indicators are calculated using the `ta` library for accuracy
- Data is validated before calculation
- Comprehensive logging for debugging
- Thread-safe for parallel processing
