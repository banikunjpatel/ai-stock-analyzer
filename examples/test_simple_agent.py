#!/usr/bin/env python3
"""
Simple test for Trading Decision Agent to isolate issues.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.market_data_loader import MarketDataLoader
from pipelines.stock_scanner import StockScanner
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_components():
    """Test individual components."""
    
    print("Testing MarketDataLoader...")
    loader = MarketDataLoader()
    
    # Test get_nse_universe
    universe = loader.get_nse_universe()
    print(f"Universe type: {type(universe)}")
    print(f"Universe length: {len(universe)}")
    print(f"First 5 symbols: {universe[:5]}")
    
    # Test with small subset
    print("\nTesting StockScanner with small subset...")
    test_symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]
    
    scanner = StockScanner()
    results = scanner.scan_specific_stocks(test_symbols)
    
    print(f"Scanner results: {len(results) if results else 0}")
    
    if results:
        for result in results:
            print(f"Symbol: {result['symbol']}, Signal: {result['signal']}, Score: {result['score']:.1f}")

if __name__ == "__main__":
    test_components()