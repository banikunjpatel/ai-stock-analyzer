"""Portfolio allocation engine for capital distribution."""

import os
import sys
from pathlib import Path
import pandas as pd
from typing import Dict, List, Optional, Tuple
import logging

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from portfolio.core_portfolio_engine import CorePortfolioEngine
from pipelines.stock_scanner import StockScanner
from market.market_regime_detector import MarketRegimeDetector

logger = logging.getLogger(__name__)


class PortfolioAllocationEngine:
    """
    Responsible for allocating capital between core and satellite portfolios.
    
    This class handles:
    - Selecting stocks for core portfolio (long-term compounders)
    - Selecting stocks for satellite portfolio (swing trades)
    - Allocating capital with 70% to core, 30% to satellite
    - Position sizing within each portfolio
    - Risk management and diversification
    
    Portfolio Strategy:
        Core Portfolio (70%): Monthly rebalancing, 5-10 stocks, hold 3-12 months
        Satellite Portfolio (30%): Weekly opportunities, 3-5 stocks, hold 1-4 weeks
    
    Attributes:
        total_capital (float): Total investment capital
        core_allocation (float): Percentage allocated to core (default 0.70)
        satellite_allocation (float): Percentage allocated to satellite (default 0.30)
        data_folder (str): Path to stock data files
        max_core_positions (int): Maximum positions in core portfolio
        max_satellite_positions (int): Maximum positions in satellite portfolio
    
    Example:
        >>> engine = PortfolioAllocationEngine(total_capital=1000000)
        >>> allocation = engine.allocate_capital()
        >>> print(f"Core: ₹{allocation['core_capital']:.2f}")
        >>> print(f"Satellite: ₹{allocation['satellite_capital']:.2f}")
    """
    
    def __init__(
        self,
        total_capital: float,
        core_allocation: float = 0.70,
        satellite_allocation: float = 0.30,
        data_folder: str = "data/raw",
        max_core_positions: int = 10,
        max_satellite_positions: int = 5,
        use_regime_detection: bool = True
    ):
        """
        Initialize the PortfolioAllocationEngine.
        
        Args:
            total_capital: Total investment capital
            core_allocation: Default percentage for core portfolio (default 0.70)
            satellite_allocation: Default percentage for satellite portfolio (default 0.30)
            data_folder: Path to stock data files
            max_core_positions: Maximum positions in core portfolio
            max_satellite_positions: Maximum positions in satellite portfolio
            use_regime_detection: Whether to use market regime detection for dynamic allocation
        """
        self.total_capital = total_capital
        self.default_core_allocation = core_allocation
        self.default_satellite_allocation = satellite_allocation
        self.core_allocation = core_allocation
        self.satellite_allocation = satellite_allocation
        self.data_folder = data_folder
        self.max_core_positions = max_core_positions
        self.max_satellite_positions = max_satellite_positions
        self.use_regime_detection = use_regime_detection
        
        # Initialize market regime detector
        if use_regime_detection:
            try:
                self.regime_detector = MarketRegimeDetector()
                logger.info("Market regime detection enabled")
            except Exception as e:
                logger.warning(f"Failed to initialize regime detector: {e}")
                self.regime_detector = None
                self.use_regime_detection = False
        else:
            self.regime_detector = None
        
        # Validate allocations
        if abs(core_allocation + satellite_allocation - 1.0) > 0.01:
            raise ValueError("Core and satellite allocations must sum to 1.0")
        
        logger.info(f"PortfolioAllocationEngine initialized with capital: ₹{total_capital:,.2f}")
        logger.info(f"Default allocation - Core: {core_allocation:.0%}, Satellite: {satellite_allocation:.0%}")
        logger.info(f"Regime detection: {'Enabled' if use_regime_detection else 'Disabled'}")
    
    def select_core_portfolio(self) -> List[Dict]:
        """
        Select stocks for core portfolio using CorePortfolioEngine.
        
        Core portfolio focuses on:
        - Long-term trend strength
        - Consistent momentum
        - Quality technical setup
        - Lower volatility
        
        Returns:
            List of dictionaries containing core portfolio candidates with:
                - symbol: Stock symbol
                - price: Current price
                - score: Quality score
                - allocation: Suggested allocation percentage
                - shares: Number of shares to buy
                - investment: Total investment amount
        
        Example:
            >>> core_stocks = engine.select_core_portfolio()
            >>> for stock in core_stocks:
            ...     print(f"{stock['symbol']}: ₹{stock['investment']:.2f}")
        """
        logger.info("Selecting core portfolio candidates...")
        
        core_engine = CorePortfolioEngine(data_folder=self.data_folder)
        candidates = core_engine.generate_core_candidates()
        
        if not candidates:
            logger.warning("No core portfolio candidates found")
            return []
        
        # Sort by score and select top candidates
        candidates = sorted(candidates, key=lambda x: x['score'], reverse=True)
        selected = candidates[:self.max_core_positions]
        
        logger.info(f"Selected {len(selected)} stocks for core portfolio")
        
        # Calculate equal weight allocation for core stocks
        core_capital = self.total_capital * self.core_allocation
        
        if selected:
            allocation_per_stock = core_capital / len(selected)
            
            for stock in selected:
                stock['allocation'] = allocation_per_stock / core_capital  # Percentage
                stock['investment'] = allocation_per_stock
                stock['shares'] = int(allocation_per_stock / stock['price'])
                stock['actual_investment'] = stock['shares'] * stock['price']
        
        return selected
    
    def select_satellite_portfolio(self, min_score: float = 3.0) -> List[Dict]:
        """
        Select stocks for satellite portfolio using StockScanner.
        
        Satellite portfolio focuses on:
        - High momentum breakouts
        - Strong short-term signals
        - Volume confirmation
        - Higher risk/reward
        
        Args:
            min_score: Minimum model score for satellite candidates (default 3.0)
        
        Returns:
            List of dictionaries containing satellite portfolio candidates with:
                - symbol: Stock symbol
                - price: Current price
                - score: Legacy score
                - model_score: AI model score
                - model_rating: Rating (STRONG_BUY, BUY, etc.)
                - signal: Breakout signal
                - allocation: Suggested allocation percentage
                - shares: Number of shares to buy
                - investment: Total investment amount
        
        Example:
            >>> satellite_stocks = engine.select_satellite_portfolio()
            >>> for stock in satellite_stocks:
            ...     print(f"{stock['symbol']}: {stock['model_rating']}")
        """
        logger.info("Selecting satellite portfolio candidates...")
        
        scanner = StockScanner()
        all_results = scanner.scan_all_stocks()
        
        if not all_results:
            logger.warning("No satellite portfolio candidates found")
            return []
        
        # Filter for high-quality opportunities
        # Criteria: Legacy score >= min_score OR model_score >= 60 OR signal in [STRONG_BUY, BUY]
        candidates = [
            r for r in all_results
            if r["signal"] in ["STRONG_BUY", "BUY"]
        ]
        
        if not candidates:
            logger.warning("No BUY signals found. Satellite portfolio will remain empty.")
            return []
        
        # Sort by combined score (model_score primary, legacy score secondary)
        candidates = sorted(
            candidates,
            key=lambda x: (x['model_score'], x['score']),
            reverse=True
        )
        
        selected = candidates[:self.max_satellite_positions]
        
        logger.info(f"Selected {len(selected)} stocks for satellite portfolio")
        
        # Calculate allocation for satellite stocks
        # Use weighted allocation based on model scores
        satellite_capital = self.total_capital * self.satellite_allocation
        
        if selected:
            total_score = sum(s['model_score'] for s in selected)
            
            if total_score > 0:
                for stock in selected:
                    # Weight by model score
                    weight = stock['model_score'] / total_score
                    stock['allocation'] = weight
                    stock['investment'] = satellite_capital * weight
                    shares = int(stock['investment'] // stock['price'])
                    stock['shares'] = shares
                    stock['actual_investment'] = shares * stock['price']
            else:
                # Equal weight if all scores are 0
                allocation_per_stock = satellite_capital / len(selected)
                for stock in selected:
                    stock['allocation'] = 1.0 / len(selected)
                    stock['investment'] = allocation_per_stock
                    stock['shares'] = int(allocation_per_stock / stock['price'])
                    stock['actual_investment'] = stock['shares'] * stock['price']
        
        return selected
    
    def allocate_capital(self) -> Dict:
        """
        Allocate capital between core and satellite portfolios with dynamic regime-based allocation.
        
        This method:
        1. Detects current market regime (if enabled)
        2. Adjusts allocation based on market conditions
        3. Selects core portfolio stocks
        4. Selects satellite portfolio stocks
        5. Calculates position sizes
        6. Provides allocation summary
        
        Returns:
            Dictionary containing:
                - total_capital: Total investment capital
                - core_capital: Capital allocated to core
                - satellite_capital: Capital allocated to satellite
                - core_portfolio: List of core stocks with allocations
                - satellite_portfolio: List of satellite stocks with allocations
                - core_invested: Actual capital invested in core
                - satellite_invested: Actual capital invested in satellite
                - cash_remaining: Uninvested cash
                - summary: Allocation summary statistics
                - regime_data: Market regime information (if available)
        
        Example:
            >>> allocation = engine.allocate_capital()
            >>> print(f"Market Regime: {allocation['regime_data']['regime']}")
            >>> print(f"Core stocks: {len(allocation['core_portfolio'])}")
            >>> print(f"Satellite stocks: {len(allocation['satellite_portfolio'])}")
        """
        logger.info("Starting capital allocation process...")
        
        # Initialize regime data
        regime_data = None
        recommendations = None
        
        # Detect market regime and adjust allocations
        if self.use_regime_detection and self.regime_detector:
            try:
                logger.info("Detecting market regime...")
                regime_data = self.regime_detector.detect_market_regime()
                recommendations = self.regime_detector.get_regime_recommendation(regime_data)
                
                # Update allocations based on regime
                self.core_allocation = recommendations['core_allocation']
                self.satellite_allocation = recommendations['satellite_allocation']
                
                # Update position limits based on regime
                if 'max_positions' in recommendations:
                    total_positions = recommendations['max_positions']
                    # Distribute positions proportionally
                    self.max_core_positions = int(total_positions * self.core_allocation)
                    self.max_satellite_positions = int(total_positions * self.satellite_allocation)
                
                logger.info(f"Regime-adjusted allocation - Core: {self.core_allocation:.0%}, Satellite: {self.satellite_allocation:.0%}")
                logger.info(f"Max positions - Core: {self.max_core_positions}, Satellite: {self.max_satellite_positions}")
                
            except Exception as e:
                logger.error(f"Regime detection failed: {e}")
                logger.info("Using default allocations")
                # Reset to default allocations
                self.core_allocation = self.default_core_allocation
                self.satellite_allocation = self.default_satellite_allocation
        
        # Select portfolios
        core_portfolio = self.select_core_portfolio()
        satellite_portfolio = self.select_satellite_portfolio()
        
        # Calculate actual investments
        core_capital = self.total_capital * self.core_allocation
        satellite_capital = self.total_capital * self.satellite_allocation
        
        core_invested = sum(s.get('actual_investment', 0) for s in core_portfolio)
        satellite_invested = sum(s.get('actual_investment', 0) for s in satellite_portfolio)
        
        total_invested = core_invested + satellite_invested
        cash_remaining = self.total_capital - total_invested
        
        # Calculate summary statistics
        summary = {
            'total_stocks': len(core_portfolio) + len(satellite_portfolio),
            'core_stocks': len(core_portfolio),
            'satellite_stocks': len(satellite_portfolio),
            'core_utilization': (core_invested / core_capital * 100) if core_capital > 0 else 0,
            'satellite_utilization': (satellite_invested / satellite_capital * 100) if satellite_capital > 0 else 0,
            'total_utilization': (total_invested / self.total_capital * 100) if self.total_capital > 0 else 0
        }
        
        allocation = {
            'total_capital': self.total_capital,
            'core_capital': core_capital,
            'satellite_capital': satellite_capital,
            'core_portfolio': core_portfolio,
            'satellite_portfolio': satellite_portfolio,
            'core_invested': core_invested,
            'satellite_invested': satellite_invested,
            'total_invested': total_invested,
            'cash_remaining': cash_remaining,
            'summary': summary,
            'regime_data': regime_data,
            'recommendations': recommendations
        }
        
        logger.info(f"Allocation complete: {summary['total_stocks']} stocks, ₹{total_invested:,.2f} invested")
        
        return allocation
    
    def get_allocation_report(self) -> str:
        """
        Generate a formatted allocation report with market regime information.
        
        Returns:
            Formatted string with allocation details including market regime
        
        Example:
            >>> report = engine.get_allocation_report()
            >>> print(report)
        """
        allocation = self.allocate_capital()
        
        report = f"""
{'='*90}
PORTFOLIO ALLOCATION REPORT
{'='*90}
"""
        
        # Market regime section
        if allocation.get('regime_data'):
            regime = allocation['regime_data']
            recommendations = allocation.get('recommendations', {})
            
            report += f"""
MARKET REGIME ANALYSIS
----------------------
Market Regime:        {regime['regime']}
Confidence:           {regime['confidence']:.1%}
Strategy:             {recommendations.get('strategy', 'N/A')}
Risk Level:           {recommendations.get('risk_level', 'N/A')}
Trend Strength:       {regime['trend_strength']:+.2f}

Nifty 50 Metrics:
  Close:              ₹{regime['close']:,.2f}
  MA50:               ₹{regime['ma50']:,.2f}
  MA200:              ₹{regime['ma200']:,.2f}
  RSI:                {regime['rsi']:.1f}
  Close vs MA200:     {regime['details']['close_vs_ma200_pct']:+.2f}%
"""
        else:
            report += f"""
MARKET REGIME ANALYSIS
----------------------
Market Regime:        Not Available (Using Default Allocation)
Strategy:             Standard Allocation
"""
        
        report += f"""
{'='*90}
CAPITAL ALLOCATION
{'='*90}

Total Capital:        ₹{allocation['total_capital']:>15,.2f}
Core Allocation:      ₹{allocation['core_capital']:>15,.2f} ({allocation['core_capital']/allocation['total_capital']:.0%})
Satellite Allocation: ₹{allocation['satellite_capital']:>15,.2f} ({allocation['satellite_capital']/allocation['total_capital']:.0%})

INVESTMENT SUMMARY
------------------
Core Invested:        ₹{allocation['core_invested']:>15,.2f} ({allocation['summary']['core_utilization']:.1f}% utilized)
Satellite Invested:   ₹{allocation['satellite_invested']:>15,.2f} ({allocation['summary']['satellite_utilization']:.1f}% utilized)
Total Invested:       ₹{allocation['total_invested']:>15,.2f} ({allocation['summary']['total_utilization']:.1f}% utilized)
Cash Remaining:       ₹{allocation['cash_remaining']:>15,.2f}

{'='*90}
CORE PORTFOLIO ({len(allocation['core_portfolio'])} stocks)
{'='*90}
"""
        
        if allocation['core_portfolio']:
            report += f"\n{'Symbol':<12} {'Price':>10} {'Shares':>8} {'Investment':>15} {'Weight':>8}\n"
            report += "-" * 90 + "\n"
            
            for stock in allocation['core_portfolio']:
                report += (
                    f"{stock['symbol']:<12} "
                    f"₹{stock['price']:>9,.2f} "
                    f"{stock['shares']:>8} "
                    f"₹{stock['actual_investment']:>14,.2f} "
                    f"{stock['allocation']*100:>7.2f}%\n"
                )
        else:
            report += "\nNo core portfolio candidates found.\n"
        
        report += f"\n{'='*90}\n"
        report += f"SATELLITE PORTFOLIO ({len(allocation['satellite_portfolio'])} stocks)\n"
        report += f"{'='*90}\n"
        
        if allocation['satellite_portfolio']:
            report += f"\n{'Symbol':<12} {'Price':>10} {'Shares':>8} {'Investment':>15} {'Weight':>8} {'Rating':<12}\n"
            report += "-" * 90 + "\n"
            
            for stock in allocation['satellite_portfolio']:
                report += (
                    f"{stock['symbol']:<12} "
                    f"₹{stock['price']:>9,.2f} "
                    f"{stock['shares']:>8} "
                    f"₹{stock['actual_investment']:>14,.2f} "
                    f"{stock['allocation']*100:>7.2f}% "
                    f"{stock.get('model_rating', 'N/A'):<12}\n"
                )
        else:
            report += "\nNo satellite portfolio candidates found.\n"
        
        report += f"\n{'='*90}\n"
        
        # Add regime-based recommendations
        if allocation.get('recommendations'):
            rec = allocation['recommendations']
            report += f"""
REGIME-BASED RECOMMENDATIONS
-----------------------------
• Risk Level: {rec.get('risk_level', 'N/A')}
• Strategy: {rec.get('strategy', 'N/A')}
• Max Positions: {rec.get('max_positions', 'N/A')}
• Core Focus: {'Quality holdings' if rec.get('risk_level') in ['DEFENSIVE', 'MODERATE_DEFENSIVE'] else 'Growth opportunities'}
• Satellite Focus: {'Minimal exposure' if rec.get('risk_level') == 'DEFENSIVE' else 'Momentum plays'}

{'='*90}
"""
        
        return report


if __name__ == "__main__":
    # Example usage
    print("=" * 90)
    print("PORTFOLIO ALLOCATION ENGINE - TEST")
    print("=" * 90)
    print()
    
    # Initialize with 10 lakh capital
    engine = PortfolioAllocationEngine(
        total_capital=1000000,
        core_allocation=0.70,
        satellite_allocation=0.30,
        max_core_positions=10,
        max_satellite_positions=5
    )
    
    # Generate allocation report
    report = engine.get_allocation_report()
    print(report)
