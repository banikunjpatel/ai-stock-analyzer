# Data Ingestion Pipeline

This module handles fetching historical stock price data from various sources.

## StockDataIngestion Class

The `StockDataIngestion` class provides methods to download OHLCV (Open, High, Low, Close, Volume) data for NSE stocks using the yfinance library.

### Features

- Fetch historical data for single or multiple stocks
- Parallel processing for batch downloads
- Automatic retry logic for failed downloads
- Data validation and quality checks
- Save data to CSV files
- Fetch additional stock information (fundamentals)

### Usage

#### Single Stock Download

```python
from pipelines.data_ingestion import StockDataIngestion

# Initialize
ingestion = StockDataIngestion()

# Fetch data
data = ingestion.fetch_stock_data('RELIANCE.NS', period='1y')

# Save to CSV
ingestion.save_to_csv(data, 'RELIANCE')
```

#### Multiple Stocks Download

```python
# List of symbols
symbols = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'HDFCBANK.NS']

# Download in parallel
results = ingestion.download_multiple_stocks(
    symbols=symbols,
    period='6mo',
    save_csv=True,
    parallel=True
)
```

#### Fetch Stock Information

```python
# Get fundamental data
info = ingestion.fetch_stock_info('RELIANCE.NS')
print(f"Market Cap: {info.get('marketCap')}")
print(f"P/E Ratio: {info.get('trailingPE')}")
```

### Parameters

**fetch_stock_data()**
- `symbol`: Stock symbol (e.g., 'RELIANCE.NS' for NSE)
- `period`: Data period - 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
- `interval`: Data interval - 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo
- `auto_adjust`: Adjust OHLC automatically (default: True)

**download_multiple_stocks()**
- `symbols`: List of stock symbols
- `period`: Data period (default: '1y')
- `interval`: Data interval (default: '1d')
- `save_csv`: Auto-save to CSV (default: True)
- `parallel`: Use parallel processing (default: True)

### Data Output

Downloaded data is saved to `data/raw/` directory with the following structure:

```
data/raw/
├── RELIANCE_20260311_095030.csv
├── TCS_20260311_095031.csv
└── INFY_20260311_095032.csv
```

Each CSV contains:
- Date (index)
- Open, High, Low, Close prices
- Volume
- Dividends
- Stock Splits
- Symbol

### Error Handling

The module includes:
- Automatic retry logic (3 attempts by default)
- Comprehensive logging
- Data validation checks
- Graceful failure handling

### Examples

Run the example script:

```bash
cd ai-stock-analyzer
python examples/test_data_ingestion.py
```

### Configuration

```python
ingestion = StockDataIngestion(
    raw_data_dir='data/raw',      # Output directory
    max_workers=10,                # Parallel workers
    retry_attempts=3               # Retry attempts
)
```

## NSE Stock Symbols

For NSE stocks, append `.NS` to the symbol:
- Reliance: `RELIANCE.NS`
- TCS: `TCS.NS`
- Infosys: `INFY.NS`

For BSE stocks, append `.BO`:
- Reliance: `RELIANCE.BO`

## Dependencies

- yfinance
- pandas
- concurrent.futures (built-in)
