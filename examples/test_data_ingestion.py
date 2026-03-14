"""Example script demonstrating StockDataIngestion usage."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pipelines.data_ingestion import StockDataIngestion
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def example_single_stock():
    """Example: Download data for a single stock."""
    logger.info("=== Example 1: Single Stock Download ===")
    
    ingestion = StockDataIngestion()
    
    # Fetch data
    symbol = 'RELIANCE.NS'
    data = ingestion.fetch_stock_data(symbol, period='1y')
    
    if data is not None:
        print(f"\nData shape: {data.shape}")
        print(f"\nFirst 5 rows:")
        print(data.head())
        
        # Validate data
        validation = ingestion.validate_data(data)
        print(f"\nValidation: {validation}")
        
        # Save to CSV
        success = ingestion.save_to_csv(data, symbol)
        print(f"\nSaved to CSV: {success}")
    else:
        print(f"Failed to fetch data for {symbol}")


def example_multiple_stocks():
    """Example: Download data for multiple stocks."""
    logger.info("=== Example 2: Multiple Stocks Download ===")
    
    ingestion = StockDataIngestion(max_workers=5)
    
    # List of symbols
    symbols = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'HDFCBANK.NS', 'ICICIBANK.NS']
    
    # Download in parallel
    results = ingestion.download_multiple_stocks(
        symbols=symbols,
        period='6mo',
        save_csv=True,
        parallel=True
    )
    
    # Print summary
    print(f"\n=== Download Summary ===")
    for symbol, data in results.items():
        if data is not None:
            print(f"{symbol}: {len(data)} rows")
        else:
            print(f"{symbol}: FAILED")


def example_stock_info():
    """Example: Fetch stock information."""
    logger.info("=== Example 3: Stock Information ===")
    
    ingestion = StockDataIngestion()
    
    symbol = 'RELIANCE.NS'
    info = ingestion.fetch_stock_info(symbol)
    
    if info:
        print(f"\n=== {symbol} Information ===")
        print(f"Company: {info.get('longName', 'N/A')}")
        print(f"Sector: {info.get('sector', 'N/A')}")
        print(f"Industry: {info.get('industry', 'N/A')}")
        print(f"Market Cap: {info.get('marketCap', 'N/A')}")
        print(f"P/E Ratio: {info.get('trailingPE', 'N/A')}")
        print(f"52 Week High: {info.get('fiftyTwoWeekHigh', 'N/A')}")
        print(f"52 Week Low: {info.get('fiftyTwoWeekLow', 'N/A')}")


def example_nse_batch():
    """Example: Download top NSE stocks."""
    logger.info("=== Example 4: NSE Batch Download ===")
    
    ingestion = StockDataIngestion(max_workers=10)
    
    # Get top 10 NSE symbols
    symbols = ingestion.get_nse_symbols(limit=10)
    print(f"\nDownloading {len(symbols)} NSE stocks...")
    
    # Download
    results = ingestion.download_multiple_stocks(
        symbols=symbols,
        period='3mo',
        save_csv=True,
        parallel=True
    )
    
    # Statistics
    successful = sum(1 for v in results.values() if v is not None)
    print(f"\nSuccessfully downloaded: {successful}/{len(symbols)}")


if __name__ == "__main__":
    print("Stock Data Ingestion Examples\n")
    
    # Run examples
    try:
        example_single_stock()
        print("\n" + "="*60 + "\n")
        
        example_multiple_stocks()
        print("\n" + "="*60 + "\n")
        
        example_stock_info()
        print("\n" + "="*60 + "\n")
        
        example_nse_batch()
        
    except KeyboardInterrupt:
        print("\n\nExecution interrupted by user")
    except Exception as e:
        logger.error(f"Error in examples: {e}", exc_info=True)
