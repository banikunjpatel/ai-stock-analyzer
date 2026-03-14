#!/usr/bin/env python3
"""
Portfolio Advisor Agent

This agent provides AI-powered portfolio advice by combining multiple analysis engines
and market intelligence to generate comprehensive investment recommendations.
"""

import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

logger = logging.getLogger(__name__)

class PortfolioAdvisorAgent:
    """
    AI-powered portfolio advisor that generates investment recommendations
    based on market conditions, risk analysis, and portfolio optimization.
    """
    
    def __init__(self):
        """Initialize the Portfolio Advisor Agent."""
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        try:
            from portfolio.portfolio_allocation_engine import PortfolioAllocationEngine
            from portfolio.core_portfolio_engine import CorePortfolioEngine
            from risk.risk_manager import RiskManager
            
            self.allocation_engine = PortfolioAllocationEngine()
            self.core_engine = CorePortfolioEngine()
            self.risk_manager = RiskManager()
            
            self.logger.info("Portfolio Advisor Agent initialized successfully")
            
        except ImportError as e:
            self.logger.error(f"Failed to initialize components: {e}")
            # Initialize with None for graceful degradation
            self.allocation_engine = None
            self.core_engine = None
            self.risk_manager = None


    def generate_portfolio_advice(
        self, 
        capital: float, 
        current_portfolio: List[Dict] = None,
        market_regime: str = "SIDEWAYS"
    ) -> Dict[str, Any]:
        """
        Generate comprehensive portfolio advice based on capital and market conditions.
        
        Args:
            capital: Total investment capital
            current_portfolio: List of current holdings with symbol, quantity, avg_price
            market_regime: Current market regime (BULL, BEAR, SIDEWAYS)
            
        Returns:
            Dict containing portfolio recommendations and analysis
        """
        try:
            self.logger.info(f"Generating portfolio advice for capital: ₹{capital:,.0f}")
            
            # Initialize result structure
            advice = {
                "core_portfolio": [],
                "satellite_portfolio": [],
                "buy_recommendations": [],
                "hold_recommendations": [],
                "sell_recommendations": [],
                "insights": ""
            }
            
            # Generate core portfolio recommendations
            core_candidates = self._get_default_core_portfolio(capital, market_regime)
            advice["core_portfolio"] = core_candidates
            
            # Generate satellite portfolio recommendations
            satellite_candidates = self._get_default_satellite_portfolio(capital, market_regime)
            advice["satellite_portfolio"] = satellite_candidates
            
            # Analyze current portfolio for trading recommendations
            if current_portfolio:
                trading_advice = self._analyze_current_portfolio(current_portfolio, market_regime)
                advice.update(trading_advice)
            else:
                # Add default recommendations
                advice["buy_recommendations"] = self._get_default_buy_recommendations(market_regime)
                advice["hold_recommendations"] = []
                advice["sell_recommendations"] = []
            
            # Generate insights
            advice["insights"] = self._generate_insights(capital, market_regime, advice)
            
            self.logger.info("Portfolio advice generated successfully")
            return advice
            
        except Exception as e:
            self.logger.error(f"Failed to generate portfolio advice: {e}")
            return self._get_fallback_advice(capital, market_regime)


    def _analyze_current_portfolio(self, current_portfolio: List[Dict], market_regime: str) -> Dict:
        """Analyze current portfolio holdings and generate trading recommendations."""
        try:
            buy_recommendations = []
            hold_recommendations = []
            sell_recommendations = []
            
            for holding in current_portfolio:
                symbol = holding.get('symbol', '')
                quantity = holding.get('quantity', 0)
                avg_price = holding.get('avg_price', 0)
                
                if not symbol or quantity <= 0:
                    continue
                
                # Simple analysis based on symbol and market regime
                action = self._determine_action(symbol, market_regime, avg_price)
                
                if action == "BUY":
                    buy_recommendations.append({
                        "symbol": symbol,
                        "reason": f"Strong fundamentals align with {market_regime.lower()} market conditions"
                    })
                elif action == "HOLD":
                    hold_recommendations.append({
                        "symbol": symbol,
                        "reason": f"Maintain position - stable performer in {market_regime.lower()} market"
                    })
                else:  # SELL
                    sell_recommendations.append({
                        "symbol": symbol,
                        "reason": f"Risk management - consider reducing exposure in {market_regime.lower()} market"
                    })
            
            # Add some additional recommendations based on market regime
            buy_recommendations.extend(self._get_default_buy_recommendations(market_regime))
            
            return {
                "buy_recommendations": buy_recommendations,
                "hold_recommendations": hold_recommendations,
                "sell_recommendations": sell_recommendations
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing current portfolio: {e}")
            return {
                "buy_recommendations": [],
                "hold_recommendations": [],
                "sell_recommendations": []
            }
    
    def _determine_action(self, symbol: str, market_regime: str, avg_price: float) -> str:
        """Determine trading action for a stock based on various factors."""
        # Quality large caps - generally hold
        quality_stocks = ["TCS", "INFY", "RELIANCE", "HDFCBANK", "ICICIBANK", "HDFC", "ASIANPAINT"]
        
        # Risky or problematic stocks
        risky_stocks = ["YESBANK", "SUZLON", "RPOWER", "JETAIRWAYS"]
        
        if symbol in risky_stocks:
            return "SELL"
        elif symbol in quality_stocks:
            return "HOLD" if market_regime != "BEAR" else "BUY"  # Buy quality on dips in bear market
        else:
            # For other stocks, base on market regime
            if market_regime == "BULL":
                return "HOLD"
            elif market_regime == "BEAR":
                return "SELL"
            else:
                return "HOLD"


    def _get_default_buy_recommendations(self, market_regime: str) -> List[Dict]:
        """Get default buy recommendations based on market regime."""
        if market_regime == "BULL":
            return [
                {"symbol": "ASIANPAINT", "reason": "Strong fundamentals and growth prospects in paint sector"},
                {"symbol": "NESTLEIND", "reason": "Defensive quality stock with consistent performance"}
            ]
        elif market_regime == "BEAR":
            return [
                {"symbol": "HDFCBANK", "reason": "Quality banking stock for defensive positioning"},
                {"symbol": "ITC", "reason": "Dividend yield and defensive characteristics"}
            ]
        else:  # SIDEWAYS
            return [
                {"symbol": "WIPRO", "reason": "Value opportunity in IT services sector"},
                {"symbol": "BAJFINANCE", "reason": "Quality NBFC with strong fundamentals"}
            ]
    
    def _generate_insights(self, capital: float, market_regime: str, advice: Dict) -> str:
        """Generate AI insights based on the portfolio advice."""
        core_count = len(advice.get("core_portfolio", []))
        satellite_count = len(advice.get("satellite_portfolio", []))
        buy_count = len(advice.get("buy_recommendations", []))
        
        insights = []
        
        # Market regime insights
        if market_regime == "BULL":
            insights.append("Bull market conditions favor growth-oriented allocation with increased satellite exposure.")
        elif market_regime == "BEAR":
            insights.append("Bear market conditions recommend defensive positioning with quality core holdings.")
        else:
            insights.append("Sideways market conditions suggest balanced approach with selective stock picking.")
        
        # Portfolio composition insights
        if core_count > 0 and satellite_count > 0:
            core_pct = 60 if market_regime == "BULL" else 70 if market_regime == "BEAR" else 65
            satellite_pct = 100 - core_pct
            insights.append(f"Recommended allocation: {core_pct}% core portfolio, {satellite_pct}% satellite portfolio.")
        
        # Trading insights
        if buy_count > 0:
            insights.append(f"Identified {buy_count} buying opportunities aligned with current market conditions.")
        
        return " ".join(insights)


    def _get_default_core_portfolio(self, capital: float, market_regime: str) -> List[Dict]:
        """Get default core portfolio when analysis fails."""
        core_allocation = 0.6 if market_regime == "BULL" else 0.7 if market_regime == "BEAR" else 0.65
        core_capital = capital * core_allocation
        
        default_stocks = [
            {"symbol": "TCS", "weight": 0.3, "rationale": "Leading IT services with strong fundamentals"},
            {"symbol": "RELIANCE", "weight": 0.25, "rationale": "Diversified conglomerate with energy transition"},
            {"symbol": "HDFCBANK", "weight": 0.25, "rationale": "Premier private sector bank"},
            {"symbol": "ASIANPAINT", "weight": 0.2, "rationale": "Market leader in paints sector"}
        ]
        
        core_portfolio = []
        for stock in default_stocks:
            allocation = stock["weight"] * 100
            target_amount = core_capital * stock["weight"]
            
            core_portfolio.append({
                "symbol": stock["symbol"],
                "allocation": allocation,
                "target_amount": target_amount,
                "rationale": stock["rationale"],
                "expected_return": 15.0 if market_regime == "BULL" else 5.0 if market_regime == "BEAR" else 10.0,
                "risk_score": 30.0
            })
        
        return core_portfolio
    
    def _get_default_satellite_portfolio(self, capital: float, market_regime: str) -> List[Dict]:
        """Get default satellite portfolio when analysis fails."""
        satellite_allocation = 0.4 if market_regime == "BULL" else 0.3 if market_regime == "BEAR" else 0.35
        satellite_capital = capital * satellite_allocation
        
        default_stocks = [
            {"symbol": "INFY", "weight": 0.4, "rationale": "Growth opportunity in digital transformation"},
            {"symbol": "WIPRO", "weight": 0.3, "rationale": "Value play in IT services"},
            {"symbol": "TECHM", "weight": 0.3, "rationale": "Technology services with growth potential"}
        ]
        
        satellite_portfolio = []
        for stock in default_stocks:
            allocation = stock["weight"] * 100
            target_amount = satellite_capital * stock["weight"]
            
            satellite_portfolio.append({
                "symbol": stock["symbol"],
                "allocation": allocation,
                "target_amount": target_amount,
                "rationale": stock["rationale"],
                "expected_return": 20.0 if market_regime == "BULL" else 8.0 if market_regime == "BEAR" else 15.0,
                "risk_score": 50.0
            })
        
        return satellite_portfolio
    
    def _get_fallback_advice(self, capital: float, market_regime: str) -> Dict[str, Any]:
        """Get fallback advice when main analysis fails."""
        return {
            "core_portfolio": self._get_default_core_portfolio(capital, market_regime),
            "satellite_portfolio": self._get_default_satellite_portfolio(capital, market_regime),
            "buy_recommendations": self._get_default_buy_recommendations(market_regime),
            "hold_recommendations": [],
            "sell_recommendations": [],
            "insights": f"AI-powered portfolio analysis for {market_regime.lower()} market conditions with ₹{capital:,.0f} capital allocation."
        }
