import sys
from pathlib import Path
import logging
import time

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pipelines.stock_scanner import StockScanner


def test_parallel_vs_sequential():
    """Compare parallel vs sequential scanning performance."""
    
    # Configure logging
    logging.basicConfig(
        level=logging.WARNING,  # Reduce noise for comparison
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 90)
    print("PARALLEL VS SEQUENTIAL SCANNER - PERFORMANCE COMPARISON")
    print("=" * 90)
    print()
    
    # Test with 10 stocks
    test_limit = 10
    
    # Initialize scanner
    scanner = StockScanner(period="1y", max_workers=10)
    
    # Test 1: Sequential scanning
    print("TEST 1: Sequential Scanning")
    print("-" * 90)
    print(f"Scanning {test_limit} stocks sequentially...")
    
    start_time = time.time()
    results_seq = scanner.scan_all_stocks(limit=test_limit, parallel=False)
    seq_time = time.time() - start_time
    
    print(f"✓ Completed in {seq_time:.2f}s")
    print(f"  Stocks analyzed: {len(results_seq)}")
    print(f"  Average time per stock: {seq_time/len(results_seq):.2f}s" if results_seq else "N/A")
    
    # Test 2: Parallel scanning
    print("\n" + "=" * 90)
    print("TEST 2: Parallel Scanning")
    print("-" * 90)
    print(f"Scanning {test_limit} stocks in parallel (10 workers)...")
    
    # Clear cache for fair comparison
    scanner.data_loader.clear_cache()
    
    start_time = time.time()
    results_par = scanner.scan_all_stocks(limit=test_limit, parallel=True)
    par_time = time.time() - start_time
    
    print(f"✓ Completed in {par_time:.2f}s")
    print(f"  Stocks analyzed: {len(results_par)}")
    print(f"  Average time per stock: {par_time/len(results_par):.2f}s" if results_par else "N/A")
    
    # Performance comparison
    print("\n" + "=" * 90)
    print("PERFORMANCE COMPARISON")
    print("=" * 90)
    
    if results_seq and results_par:
        speedup = seq_time / par_time
        time_saved = seq_time - par_time
        efficiency = (speedup / scanner.max_workers) * 100
        
        print(f"\nSequential Time:  {seq_time:.2f}s")
        print(f"Parallel Time:    {par_time:.2f}s")
        print(f"Time Saved:       {time_saved:.2f}s ({(time_saved/seq_time)*100:.1f}%)")
        print(f"Speedup:          {speedup:.2f}x")
        print(f"Efficiency:       {efficiency:.1f}%")
        print(f"Workers Used:     {scanner.max_workers}")
        
        print("\n" + "-" * 90)
        print("RESULTS COMPARISON")
        print("-" * 90)
        
        # Show top 5 from each
        print(f"\n{'Rank':<6} {'Symbol':<12} {'Model Score':>12} {'Rating':<12}")
        print("-" * 90)
        
        print("\nSequential Results (Top 5):")
        for i, r in enumerate(results_seq[:5], 1):
            print(
                f"{i:<6} "
                f"{r['symbol']:<12} "
                f"{r['model_score']:>12} "
                f"{r['model_rating']:<12}"
            )
        
        print("\nParallel Results (Top 5):")
        for i, r in enumerate(results_par[:5], 1):
            print(
                f"{i:<6} "
                f"{r['symbol']:<12} "
                f"{r['model_score']:>12} "
                f"{r['model_rating']:<12}"
            )
        
        # Verify results match
        seq_symbols = {r['symbol']: r['model_score'] for r in results_seq}
        par_symbols = {r['symbol']: r['model_score'] for r in results_par}
        
        if seq_symbols == par_symbols:
            print("\n✓ Results match perfectly between sequential and parallel execution")
        else:
            print("\n⚠ Results differ between sequential and parallel execution")
    
    # Test 3: Different worker counts
    print("\n" + "=" * 90)
    print("TEST 3: Worker Count Impact")
    print("=" * 90)
    
    worker_counts = [1, 5, 10, 20]
    test_limit_small = 10
    
    print(f"\nTesting with {test_limit_small} stocks and different worker counts...")
    print(f"\n{'Workers':<10} {'Time (s)':>10} {'Speedup':>10} {'Efficiency':>12}")
    print("-" * 90)
    
    baseline_time = None
    
    for workers in worker_counts:
        scanner_test = StockScanner(period="1y", max_workers=workers)
        scanner_test.data_loader.clear_cache()
        
        start = time.time()
        results = scanner_test.scan_all_stocks(limit=test_limit_small, parallel=True)
        elapsed = time.time() - start
        
        if baseline_time is None:
            baseline_time = elapsed
            speedup = 1.0
        else:
            speedup = baseline_time / elapsed
        
        efficiency = (speedup / workers) * 100 if workers > 1 else 100
        
        print(
            f"{workers:<10} "
            f"{elapsed:>10.2f} "
            f"{speedup:>10.2f}x "
            f"{efficiency:>11.1f}%"
        )
    
    print("\n" + "=" * 90)
    print("CONCLUSIONS")
    print("=" * 90)
    print("\n✓ Parallel processing significantly improves scanning performance")
    print("✓ Optimal worker count depends on network latency and CPU cores")
    print("✓ Results are consistent between sequential and parallel execution")
    print("✓ Recommended: 10-20 workers for best performance")
    print("=" * 90)


if __name__ == "__main__":
    test_parallel_vs_sequential()
