import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from portfolio.portfolio_allocation_engine import PortfolioAllocationEngine


def test_portfolio_allocation():
    """Test portfolio allocation with different capital amounts."""
    
    print("=" * 90)
    print("PORTFOLIO ALLOCATION ENGINE - COMPREHENSIVE TEST")
    print("=" * 90)
    print()
    
    # Test 1: Standard allocation with 10 lakh
    print("TEST 1: Standard Allocation (₹10,00,000)")
    print("-" * 90)
    
    engine1 = PortfolioAllocationEngine(
        total_capital=1000000,
        core_allocation=0.70,
        satellite_allocation=0.30
    )
    
    report1 = engine1.get_allocation_report()
    print(report1)
    
    print("\n" + "=" * 90)
    print("TEST 2: Higher Capital (₹50,00,000)")
    print("-" * 90)
    
    engine2 = PortfolioAllocationEngine(
        total_capital=5000000,
        core_allocation=0.70,
        satellite_allocation=0.30
    )
    
    allocation2 = engine2.allocate_capital()
    
    print(f"\nTotal Capital: ₹{allocation2['total_capital']:,.2f}")
    print(f"Core Portfolio: {len(allocation2['core_portfolio'])} stocks, ₹{allocation2['core_invested']:,.2f}")
    print(f"Satellite Portfolio: {len(allocation2['satellite_portfolio'])} stocks, ₹{allocation2['satellite_invested']:,.2f}")
    print(f"Cash Remaining: ₹{allocation2['cash_remaining']:,.2f}")
    
    print("\n" + "=" * 90)
    print("TEST 3: Custom Allocation (60-40 split)")
    print("-" * 90)
    
    engine3 = PortfolioAllocationEngine(
        total_capital=2000000,
        core_allocation=0.60,
        satellite_allocation=0.40
    )
    
    allocation3 = engine3.allocate_capital()
    
    print(f"\nTotal Capital: ₹{allocation3['total_capital']:,.2f}")
    print(f"Core Allocation: 60% = ₹{allocation3['core_capital']:,.2f}")
    print(f"Satellite Allocation: 40% = ₹{allocation3['satellite_capital']:,.2f}")
    print(f"Core Invested: ₹{allocation3['core_invested']:,.2f} ({allocation3['summary']['core_utilization']:.1f}%)")
    print(f"Satellite Invested: ₹{allocation3['satellite_invested']:,.2f} ({allocation3['summary']['satellite_utilization']:.1f}%)")
    
    print("\n" + "=" * 90)


if __name__ == "__main__":
    test_portfolio_allocation()
