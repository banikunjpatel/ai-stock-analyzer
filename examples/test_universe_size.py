#!/usr/bin/env python3
"""
Test to verify the actual size of NSE universe available.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.market_data_loader import MarketDataLoader
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_universe_size():
    """Test the actual size of available stock universe."""
    
    print("🔍 NSE STOCK UNIVERSE ANALYSIS")
    print("=" * 50)
    
    loader = MarketDataLoader()
    
    # Get the full universe
    universe = loader.get_nse_universe()
    
    print(f"Total stocks available: {len(universe)}")
    print(f"Source: NSE India Nifty 500 list")
    
    # Show first 10 and last 10 stocks
    print(f"\nFirst 10 stocks:")
    for i, symbol in enumerate(universe[:10], 1):
        print(f"  {i:2d}. {symbol}")
    
    print(f"\nLast 10 stocks:")
    for i, symbol in enumerate(universe[-10:], len(universe)-9):
        print(f"  {i:3d}. {symbol}")
    
    # Estimate analysis time
    print(f"\n⏱️ ESTIMATED ANALYSIS TIME:")
    avg_time_per_stock = 0.04  # seconds (based on parallel processing)
    total_time = len(universe) * avg_time_per_stock
    
    print(f"With parallel processing (10 workers):")
    print(f"  Estimated time: {total_time:.1f} seconds ({total_time/60:.1f} minutes)")
    print(f"  Throughput: {len(universe)/total_time:.1f} stocks/second")
    
    # Memory estimation
    print(f"\n💾 MEMORY REQUIREMENTS:")
    data_per_stock = 0.5  # MB (estimated)
    total_memory = len(universe) * data_per_stock
    print(f"  Estimated memory usage: {total_memory:.1f} MB ({total_memory/1024:.1f} GB)")
    
    return len(universe)

if __name__ == "__main__":
    universe_size = test_universe_size()
    
    if universe_size >= 500:
        print(f"\n✅ READY FOR FULL-SCALE ANALYSIS")
        print(f"System can analyze {universe_size} stocks from NSE universe")
    else:
        print(f"\n⚠️ LIMITED UNIVERSE")
        print(f"Only {universe_size} stocks available - check data source")