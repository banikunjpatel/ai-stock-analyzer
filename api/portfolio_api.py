#!/usr/bin/env python3
"""
Portfolio API Router - FastAPI endpoints for portfolio management.

This module provides REST API endpoints for portfolio analysis, recommendations,
and management functionality.
"""

import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from pydantic import BaseModel, Field

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Import AI Stock Analyzer components
try:
    from agents.portfolio_advisor_agent import PortfolioAdvisorAgent
    from portfolio.core_portfolio_engine import CorePortfolioEngine
    from portfolio.portfolio_allocation_engine import PortfolioAllocationEngine
except ImportError as e:
    logging.warning(f"Could not import portfolio components: {e}")

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/v1/portfolio", tags=["Portfolio"])

# Pydantic models for request/response
class PortfolioRequest(BaseModel):
    """Request model for portfolio analysis."""
    total_capital: float = Field(default=1000000, gt=0, description="Total investment capital")
    core_allocation: float = Field(default=0.70, ge=0, le=1, description="Core portfolio allocation (0-1)")
    satellite_allocation: float = Field(default=0.30, ge=0, le=1, description="Satellite portfolio allocation (0-1)")
    risk_tolerance: str = Field(default="MEDIUM", description="Risk tolerance: LOW, MEDIUM, HIGH")
    max_positions: int = Field(default=15, gt=0, le=50, description="Maximum number of positions")

class PortfolioResponse(BaseModel):
    """Response model for portfolio recommendations."""
    timestamp: str
    market_insight: Dict[str, Any]
    core_portfolio: List[Dict[str, Any]]
    satellite_portfolio: List[Dict[str, Any]]
    allocation_advice: Dict[str, Any]
    overall_recommendation: Dict[str, Any]
    risk_assessment: Dict[str, Any]

class PortfolioHolding(BaseModel):
    """Model for individual portfolio holding."""
    symbol: str = Field(description="Stock symbol")
    quantity: int = Field(gt=0, description="Number of shares")
    avg_price: float = Field(gt=0, description="Average purchase price")

class PortfolioAdviceRequest(BaseModel):
    """Request model for AI portfolio advice."""
    capital: float = Field(gt=0, description="Total available capital")
    portfolio: List[PortfolioHolding] = Field(description="Current portfolio holdings")

class PortfolioAdviceResponse(BaseModel):
    """Response model for AI portfolio advice."""
    timestamp: str
    market_regime: str
    portfolio_analysis: Dict[str, Any]
    core_portfolio: List[Dict[str, Any]]
    satellite_portfolio: List[Dict[str, Any]]
    recommendations: Dict[str, List[Dict[str, Any]]]  # buy, hold, sell
    risk_assessment: Dict[str, Any]
    allocation_advice: Dict[str, Any]

class CorePortfolioRequest(BaseModel):
    """Request model for core portfolio analysis."""
    min_score: float = Field(default=7.0, ge=0, le=10, description="Minimum core score")
    max_candidates: int = Field(default=10, gt=0, le=20, description="Maximum candidates")
    data_dir: str = Field(default="data/raw", description="Data directory path")

# Global cache for performance
portfolio_cache = {}

@router.get("/", summary="Portfolio API Information")
async def portfolio_info():
    """Get information about available portfolio endpoints."""
    return {
        "message": "AI Stock Analyzer - Portfolio API",
        "version": "1.0.0",
        "endpoints": {
            "advice": "POST /advice - Get AI portfolio advice for existing portfolio",
            "recommendations": "POST /recommendations - Get comprehensive portfolio recommendations",
            "core": "POST /core - Get core portfolio candidates",
            "satellite": "GET /satellite - Get satellite trading opportunities", 
            "allocation": "POST /allocation - Get portfolio allocation advice",
            "analysis": "POST /analysis - Run complete portfolio analysis"
        }
    }

@router.post("/advice", response_model=PortfolioAdviceResponse, summary="Get AI Portfolio Advice")
async def get_portfolio_advice(
    request: PortfolioAdviceRequest,
    background_tasks: BackgroundTasks
) -> PortfolioAdviceResponse:
    """
    Generate AI-powered portfolio advice based on existing holdings.
    
    This endpoint analyzes your current portfolio and provides intelligent advice including:
    - Current portfolio analysis and performance assessment
    - Market regime analysis and its impact on your holdings
    - Buy/Hold/Sell recommendations for existing positions
    - New core portfolio opportunities
    - Satellite trading opportunities
    - Risk assessment and allocation advice
    
    Args:
        request: Portfolio advice parameters including capital and current holdings
        background_tasks: Background task queue for async operations
        
    Returns:
        Comprehensive AI portfolio advice with actionable recommendations
        
    Raises:
        HTTPException: If analysis fails or invalid parameters provided
    """
    try:
        logger.info(f"Generating AI portfolio advice for ${request.capital:,.0f} capital with {len(request.portfolio)} holdings")
        
        # Convert portfolio holdings to dictionary format
        existing_portfolio = []
        total_portfolio_value = 0
        
        for holding in request.portfolio:
            position_value = holding.quantity * holding.avg_price
            total_portfolio_value += position_value
            
            existing_portfolio.append({
                "symbol": holding.symbol,
                "quantity": holding.quantity,
                "avg_price": holding.avg_price,
                "current_value": position_value,
                "weight": 0  # Will be calculated below
            })
        
        # Calculate portfolio weights
        for position in existing_portfolio:
            position["weight"] = position["current_value"] / total_portfolio_value if total_portfolio_value > 0 else 0
        
        # Initialize Portfolio Advisor Agent
        advisor = PortfolioAdvisorAgent(
            total_capital=request.capital,
            core_allocation=0.70,  # Default allocation
            satellite_allocation=0.30,
            risk_tolerance="MEDIUM"  # Default risk tolerance
        )
        
        # Analyze market conditions
        market_insight = advisor.analyze_market_conditions()
        
        # Generate new portfolio recommendations
        recommendations = advisor.generate_portfolio_recommendations()
        
        # Analyze existing portfolio
        portfolio_analysis = await _analyze_existing_portfolio(existing_portfolio, market_insight)
        
        # Generate buy/hold/sell recommendations
        position_recommendations = await _generate_position_recommendations(
            existing_portfolio, market_insight, advisor
        )
        
        # Get new opportunities
        core_opportunities = recommendations.get("core_portfolio", [])
        satellite_opportunities = recommendations.get("satellite_portfolio", [])
        
        # Generate allocation advice
        allocation_advice = _generate_portfolio_allocation_advice(
            request.capital, total_portfolio_value, existing_portfolio, 
            core_opportunities, satellite_opportunities, market_insight
        )
        
        # Assess portfolio risk
        risk_assessment = _assess_existing_portfolio_risk(existing_portfolio, market_insight)
        
        # Compile comprehensive advice
        advice_response = {
            "timestamp": datetime.now().isoformat(),
            "market_regime": market_insight.regime,
            "portfolio_analysis": portfolio_analysis,
            "core_portfolio": core_opportunities[:10],  # Limit to top 10
            "satellite_portfolio": satellite_opportunities[:5],  # Limit to top 5
            "recommendations": position_recommendations,
            "risk_assessment": risk_assessment,
            "allocation_advice": allocation_advice
        }
        
        # Schedule background cleanup
        background_tasks.add_task(cleanup_cache)
        
        logger.info("AI portfolio advice generated successfully")
        return PortfolioAdviceResponse(**advice_response)
        
    except Exception as e:
        logger.error(f"Portfolio advice generation failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate portfolio advice: {str(e)}"
        )

@router.post("/recommendations", response_model=PortfolioResponse, summary="Get Portfolio Recommendations")
async def get_portfolio_recommendations(
    request: PortfolioRequest,
    background_tasks: BackgroundTasks
) -> PortfolioResponse:
    """
    Generate comprehensive portfolio recommendations using the Portfolio Advisor Agent.
    
    This endpoint orchestrates the complete portfolio analysis workflow including:
    - Market condition analysis
    - Core portfolio candidate selection
    - Satellite opportunity identification
    - Risk assessment and allocation advice
    
    Args:
        request: Portfolio analysis parameters
        background_tasks: Background task queue for async operations
        
    Returns:
        Complete portfolio recommendations with market analysis
        
    Raises:
        HTTPException: If analysis fails or invalid parameters provided
    """
    try:
        # Validate allocation percentages
        if abs(request.core_allocation + request.satellite_allocation - 1.0) > 0.01:
            raise HTTPException(
                status_code=400,
                detail="Core and satellite allocations must sum to 1.0"
            )
        
        # Check cache for recent analysis
        cache_key = f"{request.total_capital}_{request.core_allocation}_{request.risk_tolerance}"
        if cache_key in portfolio_cache:
            cached_result = portfolio_cache[cache_key]
            cache_time = datetime.fromisoformat(cached_result["timestamp"])
            if (datetime.now() - cache_time).seconds < 300:  # 5 minute cache
                logger.info("Returning cached portfolio recommendations")
                return PortfolioResponse(**cached_result)
        
        # Initialize Portfolio Advisor Agent
        advisor = PortfolioAdvisorAgent(
            total_capital=request.total_capital,
            core_allocation=request.core_allocation,
            satellite_allocation=request.satellite_allocation,
            risk_tolerance=request.risk_tolerance,
            max_positions=request.max_positions
        )
        
        # Generate recommendations
        logger.info(f"Generating portfolio recommendations for ${request.total_capital:,.0f}")
        recommendations = advisor.generate_portfolio_recommendations()
        
        # Cache results
        portfolio_cache[cache_key] = recommendations
        
        # Schedule background cleanup of old cache entries
        background_tasks.add_task(cleanup_cache)
        
        return PortfolioResponse(**recommendations)
        
    except Exception as e:
        logger.error(f"Portfolio recommendations failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate portfolio recommendations: {str(e)}"
        )

@router.post("/core", summary="Get Core Portfolio Candidates")
async def get_core_portfolio(request: CorePortfolioRequest) -> Dict[str, Any]:
    """
    Get core portfolio candidates for long-term investment.
    
    Args:
        request: Core portfolio analysis parameters
        
    Returns:
        List of core portfolio candidates with scores and analysis
    """
    try:
        # Initialize Core Portfolio Engine
        core_engine = CorePortfolioEngine(
            data_dir=request.data_dir,
            min_volume=100000,
            min_price=50
        )
        
        # Generate core candidates
        logger.info(f"Generating core portfolio candidates (min_score: {request.min_score})")
        candidates = core_engine.generate_core_candidates(
            min_score=request.min_score,
            max_candidates=request.max_candidates
        )
        
        return {
            "timestamp": datetime.now().isoformat(),
            "parameters": request.dict(),
            "candidates_count": len(candidates),
            "candidates": candidates,
            "summary": {
                "avg_score": sum(c.get("core_score", 0) for c in candidates) / len(candidates) if candidates else 0,
                "top_score": max(c.get("core_score", 0) for c in candidates) if candidates else 0,
                "sectors_represented": len(set(c.get("sector", "Unknown") for c in candidates))
            }
        }
        
    except Exception as e:
        logger.error(f"Core portfolio analysis failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate core portfolio: {str(e)}"
        )

@router.get("/satellite", summary="Get Satellite Trading Opportunities")
async def get_satellite_opportunities(
    min_score: float = Query(default=3.0, ge=0, le=10, description="Minimum opportunity score"),
    max_opportunities: int = Query(default=5, gt=0, le=20, description="Maximum opportunities")
) -> Dict[str, Any]:
    """
    Get satellite trading opportunities for short-term trades.
    
    Args:
        min_score: Minimum score threshold for opportunities
        max_opportunities: Maximum number of opportunities to return
        
    Returns:
        List of satellite trading opportunities with analysis
    """
    try:
        # Import scanner here to avoid startup issues
        from pipelines.stock_scanner import StockScanner
        
        # Initialize Stock Scanner
        scanner = StockScanner(data_dir="data/raw")
        
        # Scan for opportunities
        logger.info(f"Scanning for satellite opportunities (min_score: {min_score})")
        results = scanner.scan_stocks(max_stocks=100)
        
        # Filter and limit results
        opportunities = [
            result for result in results 
            if result.get("total_score", 0) >= min_score
        ][:max_opportunities]
        
        return {
            "timestamp": datetime.now().isoformat(),
            "parameters": {
                "min_score": min_score,
                "max_opportunities": max_opportunities
            },
            "opportunities_count": len(opportunities),
            "opportunities": opportunities,
            "summary": {
                "avg_score": sum(o.get("total_score", 0) for o in opportunities) / len(opportunities) if opportunities else 0,
                "top_score": max(o.get("total_score", 0) for o in opportunities) if opportunities else 0,
                "breakout_count": sum(1 for o in opportunities if o.get("breakout_strength", 0) > 0.7)
            }
        }
        
    except Exception as e:
        logger.error(f"Satellite opportunities scan failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get satellite opportunities: {str(e)}"
        )

@router.post("/allocation", summary="Get Portfolio Allocation Advice")
async def get_allocation_advice(
    total_capital: float = Query(gt=0, description="Total investment capital"),
    core_allocation: float = Query(default=0.70, ge=0, le=1, description="Core allocation percentage"),
    satellite_allocation: float = Query(default=0.30, ge=0, le=1, description="Satellite allocation percentage")
) -> Dict[str, Any]:
    """
    Get portfolio allocation advice and optimization.
    
    Args:
        total_capital: Total investment capital
        core_allocation: Percentage for core portfolio
        satellite_allocation: Percentage for satellite portfolio
        
    Returns:
        Portfolio allocation recommendations and analysis
    """
    try:
        # Validate allocations
        if abs(core_allocation + satellite_allocation - 1.0) > 0.01:
            raise HTTPException(
                status_code=400,
                detail="Core and satellite allocations must sum to 1.0"
            )
        
        # Initialize Portfolio Allocation Engine
        allocation_engine = PortfolioAllocationEngine(
            total_capital=total_capital,
            core_allocation=core_allocation,
            satellite_allocation=satellite_allocation
        )
        
        # Generate allocation report
        logger.info(f"Generating allocation advice for ${total_capital:,.0f}")
        allocation_report = allocation_engine.get_allocation_report()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "parameters": {
                "total_capital": total_capital,
                "core_allocation": core_allocation,
                "satellite_allocation": satellite_allocation
            },
            "allocation_report": allocation_report,
            "capital_breakdown": {
                "core_capital": total_capital * core_allocation,
                "satellite_capital": total_capital * satellite_allocation,
                "total_allocated": total_capital
            }
        }
        
    except Exception as e:
        logger.error(f"Allocation advice failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate allocation advice: {str(e)}"
        )

@router.post("/analysis", summary="Run Complete Portfolio Analysis")
async def run_portfolio_analysis(
    request: PortfolioRequest,
    background_tasks: BackgroundTasks,
    include_backtest: bool = Query(default=False, description="Include backtesting analysis")
) -> Dict[str, Any]:
    """
    Run complete portfolio analysis including all components.
    
    This is a comprehensive endpoint that runs the full analysis workflow
    and can optionally include backtesting results.
    
    Args:
        request: Portfolio analysis parameters
        background_tasks: Background task queue
        include_backtest: Whether to include backtesting analysis
        
    Returns:
        Complete portfolio analysis results
    """
    try:
        # Get portfolio recommendations
        recommendations = await get_portfolio_recommendations(request, background_tasks)
        
        # Get additional analysis components
        core_analysis = await get_core_portfolio(
            CorePortfolioRequest(data_dir="data/raw")
        )
        
        satellite_analysis = await get_satellite_opportunities()
        
        analysis_result = {
            "timestamp": datetime.now().isoformat(),
            "analysis_type": "complete",
            "parameters": request.dict(),
            "portfolio_recommendations": recommendations.dict(),
            "core_analysis": core_analysis,
            "satellite_analysis": satellite_analysis
        }
        
        # Add backtesting if requested
        if include_backtest:
            # Schedule backtesting as background task
            background_tasks.add_task(
                run_backtest_analysis, 
                request.dict(), 
                analysis_result["timestamp"]
            )
            analysis_result["backtest_status"] = "scheduled"
        
        return analysis_result
        
    except Exception as e:
        logger.error(f"Complete portfolio analysis failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to run complete analysis: {str(e)}"
        )

# Helper functions for portfolio advice
async def _analyze_existing_portfolio(portfolio: List[Dict], market_insight) -> Dict[str, Any]:
    """Analyze existing portfolio holdings."""
    try:
        total_value = sum(pos["current_value"] for pos in portfolio)
        num_positions = len(portfolio)
        
        # Calculate portfolio metrics
        largest_position = max(portfolio, key=lambda x: x["weight"]) if portfolio else None
        concentration_risk = largest_position["weight"] if largest_position else 0
        
        # Analyze sector diversification (simplified)
        sectors = set()  # In real implementation, would map symbols to sectors
        for pos in portfolio:
            sectors.add("UNKNOWN")  # Placeholder - would use actual sector mapping
        
        # Performance assessment based on market regime
        performance_outlook = "POSITIVE" if market_insight.regime == "BULL" else "NEGATIVE" if market_insight.regime == "BEAR" else "NEUTRAL"
        
        return {
            "total_value": total_value,
            "num_positions": num_positions,
            "concentration_risk": concentration_risk,
            "largest_position": largest_position["symbol"] if largest_position else None,
            "sector_diversification": len(sectors),
            "performance_outlook": performance_outlook,
            "market_alignment": _assess_market_alignment(portfolio, market_insight),
            "rebalancing_needed": concentration_risk > 0.25 or num_positions < 5
        }
        
    except Exception as e:
        logger.error(f"Portfolio analysis failed: {e}")
        return {"error": str(e)}

async def _generate_position_recommendations(
    portfolio: List[Dict], 
    market_insight, 
    advisor
) -> Dict[str, List[Dict]]:
    """Generate buy/hold/sell recommendations for existing positions."""
    try:
        recommendations = {"buy": [], "hold": [], "sell": []}
        
        for position in portfolio:
            symbol = position["symbol"]
            
            # Load stock data if available
            stock_file = Path("data/raw") / f"{symbol}.csv"
            
            if stock_file.exists():
                try:
                    import pandas as pd
                    stock_data = pd.read_csv(stock_file)
                    
                    if len(stock_data) > 50:
                        # Get strategy ensemble signal
                        ensemble_result = advisor.strategy_ensemble.generate_signal(stock_data)
                        signal = ensemble_result.get("final_signal", "HOLD")
                        confidence = ensemble_result.get("confidence", 0.5)
                        
                        # Adjust signal based on market regime and position size
                        adjusted_signal = _adjust_signal_for_position(
                            signal, position, market_insight, confidence
                        )
                        
                        recommendation = {
                            "symbol": symbol,
                            "current_weight": position["weight"],
                            "signal": adjusted_signal,
                            "confidence": confidence,
                            "reasoning": _generate_position_reasoning(
                                adjusted_signal, position, market_insight, ensemble_result
                            )
                        }
                        
                        if adjusted_signal == "BUY":
                            recommendations["buy"].append(recommendation)
                        elif adjusted_signal == "SELL":
                            recommendations["sell"].append(recommendation)
                        else:
                            recommendations["hold"].append(recommendation)
                    
                    else:
                        # Insufficient data - default to hold
                        recommendations["hold"].append({
                            "symbol": symbol,
                            "current_weight": position["weight"],
                            "signal": "HOLD",
                            "confidence": 0.3,
                            "reasoning": ["Insufficient data for analysis"]
                        })
                        
                except Exception as e:
                    logger.warning(f"Failed to analyze {symbol}: {e}")
                    recommendations["hold"].append({
                        "symbol": symbol,
                        "current_weight": position["weight"],
                        "signal": "HOLD",
                        "confidence": 0.2,
                        "reasoning": [f"Analysis failed: {str(e)}"]
                    })
            else:
                # No data available - suggest review
                recommendations["hold"].append({
                    "symbol": symbol,
                    "current_weight": position["weight"],
                    "signal": "HOLD",
                    "confidence": 0.1,
                    "reasoning": ["No data available - manual review recommended"]
                })
        
        return recommendations
        
    except Exception as e:
        logger.error(f"Position recommendations failed: {e}")
        return {"buy": [], "hold": [], "sell": [], "error": str(e)}

def _generate_portfolio_allocation_advice(
    total_capital: float,
    current_portfolio_value: float,
    existing_portfolio: List[Dict],
    core_opportunities: List[Dict],
    satellite_opportunities: List[Dict],
    market_insight
) -> Dict[str, Any]:
    """Generate allocation advice for the portfolio."""
    
    available_cash = total_capital - current_portfolio_value
    portfolio_utilization = current_portfolio_value / total_capital if total_capital > 0 else 0
    
    # Determine recommended cash buffer based on market regime
    if market_insight.regime == "BEAR":
        recommended_cash_buffer = 0.20  # 20% cash in bear market
    elif market_insight.regime == "BULL":
        recommended_cash_buffer = 0.05  # 5% cash in bull market
    else:
        recommended_cash_buffer = 0.10  # 10% cash in sideways market
    
    recommended_cash = total_capital * recommended_cash_buffer
    
    return {
        "current_portfolio_value": current_portfolio_value,
        "available_cash": available_cash,
        "portfolio_utilization": portfolio_utilization,
        "recommended_cash_buffer": recommended_cash_buffer,
        "recommended_cash_amount": recommended_cash,
        "investment_capacity": max(0, available_cash - recommended_cash),
        "rebalancing_suggestions": _generate_rebalancing_suggestions(
            existing_portfolio, market_insight
        ),
        "new_investment_priorities": _prioritize_new_investments(
            core_opportunities, satellite_opportunities, available_cash
        )
    }

def _assess_existing_portfolio_risk(portfolio: List[Dict], market_insight) -> Dict[str, Any]:
    """Assess risk of existing portfolio."""
    
    num_positions = len(portfolio)
    max_weight = max(pos["weight"] for pos in portfolio) if portfolio else 0
    
    # Concentration risk
    if max_weight > 0.30:
        concentration_risk = "HIGH"
    elif max_weight > 0.20:
        concentration_risk = "MEDIUM"
    else:
        concentration_risk = "LOW"
    
    # Diversification risk
    if num_positions < 5:
        diversification_risk = "HIGH"
    elif num_positions < 10:
        diversification_risk = "MEDIUM"
    else:
        diversification_risk = "LOW"
    
    # Market risk based on regime
    if market_insight.regime == "BEAR":
        market_risk = "HIGH"
    elif market_insight.volatility == "HIGH":
        market_risk = "MEDIUM"
    else:
        market_risk = "LOW"
    
    return {
        "concentration_risk": concentration_risk,
        "diversification_risk": diversification_risk,
        "market_risk": market_risk,
        "overall_risk": _calculate_overall_risk(concentration_risk, diversification_risk, market_risk),
        "risk_factors": _identify_portfolio_risk_factors(portfolio, market_insight),
        "risk_mitigation": _suggest_risk_mitigation(concentration_risk, diversification_risk, market_risk)
    }

def _assess_market_alignment(portfolio: List[Dict], market_insight) -> str:
    """Assess how well portfolio aligns with market conditions."""
    # Simplified assessment - in real implementation would analyze sector allocation
    if market_insight.regime == "BULL":
        return "WELL_ALIGNED" if len(portfolio) >= 5 else "UNDER_DIVERSIFIED"
    elif market_insight.regime == "BEAR":
        return "DEFENSIVE_NEEDED"
    else:
        return "NEUTRAL"

def _adjust_signal_for_position(signal: str, position: Dict, market_insight, confidence: float) -> str:
    """Adjust trading signal based on position size and market conditions."""
    weight = position["weight"]
    
    # If position is too large (>25%), consider reducing regardless of signal
    if weight > 0.25 and signal == "BUY":
        return "HOLD"  # Don't add to overweight positions
    
    # In bear market, be more conservative
    if market_insight.regime == "BEAR" and signal == "BUY" and confidence < 0.7:
        return "HOLD"
    
    # In bull market, be more aggressive with high-confidence signals
    if market_insight.regime == "BULL" and signal == "HOLD" and confidence > 0.8:
        return "BUY"
    
    return signal

def _generate_position_reasoning(signal: str, position: Dict, market_insight, ensemble_result: Dict) -> List[str]:
    """Generate reasoning for position recommendation."""
    reasoning = []
    
    if signal == "BUY":
        reasoning.append(f"Strong technical signals from strategy ensemble")
        if market_insight.regime == "BULL":
            reasoning.append("Favorable bull market conditions")
        if position["weight"] < 0.10:
            reasoning.append("Position size allows for accumulation")
    
    elif signal == "SELL":
        reasoning.append("Weak technical signals suggest exit")
        if market_insight.regime == "BEAR":
            reasoning.append("Bear market conditions favor defensive positioning")
        if position["weight"] > 0.20:
            reasoning.append("Large position size increases concentration risk")
    
    else:  # HOLD
        reasoning.append("Mixed signals suggest maintaining current position")
        if market_insight.regime == "SIDEWAYS":
            reasoning.append("Sideways market favors patience")
    
    # Add strategy-specific reasoning
    strategy_votes = ensemble_result.get("strategy_votes", {})
    if strategy_votes:
        reasoning.append(f"Strategy consensus: {dict(strategy_votes)}")
    
    return reasoning

def _generate_rebalancing_suggestions(portfolio: List[Dict], market_insight) -> List[str]:
    """Generate portfolio rebalancing suggestions."""
    suggestions = []
    
    # Check for overweight positions
    for pos in portfolio:
        if pos["weight"] > 0.25:
            suggestions.append(f"Consider reducing {pos['symbol']} position (currently {pos['weight']:.1%})")
    
    # Check for under-diversification
    if len(portfolio) < 5:
        suggestions.append("Consider adding more positions for better diversification")
    
    # Market-specific suggestions
    if market_insight.regime == "BEAR":
        suggestions.append("Consider increasing defensive positions and cash allocation")
    elif market_insight.regime == "BULL":
        suggestions.append("Consider increasing growth-oriented positions")
    
    return suggestions

def _prioritize_new_investments(core_opportunities: List[Dict], satellite_opportunities: List[Dict], available_cash: float) -> Dict[str, Any]:
    """Prioritize new investment opportunities."""
    
    if available_cash <= 0:
        return {"message": "No available cash for new investments"}
    
    priorities = []
    
    # Prioritize core opportunities for long-term growth
    for i, opp in enumerate(core_opportunities[:3]):  # Top 3 core opportunities
        priorities.append({
            "type": "core",
            "symbol": opp.get("symbol"),
            "priority": i + 1,
            "suggested_allocation": min(available_cash * 0.15, 50000),  # Max 15% of cash or 50k
            "reasoning": "Long-term core holding opportunity"
        })
    
    # Add satellite opportunities for shorter-term gains
    for i, opp in enumerate(satellite_opportunities[:2]):  # Top 2 satellite opportunities
        priorities.append({
            "type": "satellite",
            "symbol": opp.get("symbol"),
            "priority": len(priorities) + 1,
            "suggested_allocation": min(available_cash * 0.10, 30000),  # Max 10% of cash or 30k
            "reasoning": "Short-term trading opportunity"
        })
    
    return {
        "investment_priorities": priorities,
        "total_suggested_investment": sum(p["suggested_allocation"] for p in priorities),
        "remaining_cash": available_cash - sum(p["suggested_allocation"] for p in priorities)
    }

def _calculate_overall_risk(concentration_risk: str, diversification_risk: str, market_risk: str) -> str:
    """Calculate overall portfolio risk level."""
    risk_scores = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
    
    total_score = (
        risk_scores[concentration_risk] + 
        risk_scores[diversification_risk] + 
        risk_scores[market_risk]
    )
    
    if total_score >= 8:
        return "HIGH"
    elif total_score >= 5:
        return "MEDIUM"
    else:
        return "LOW"

def _identify_portfolio_risk_factors(portfolio: List[Dict], market_insight) -> List[str]:
    """Identify specific risk factors in the portfolio."""
    risk_factors = []
    
    # Concentration risks
    max_weight = max(pos["weight"] for pos in portfolio) if portfolio else 0
    if max_weight > 0.30:
        risk_factors.append(f"High concentration in single position ({max_weight:.1%})")
    
    # Diversification risks
    if len(portfolio) < 5:
        risk_factors.append("Insufficient diversification (less than 5 positions)")
    
    # Market risks
    if market_insight.regime == "BEAR":
        risk_factors.append("Bear market environment increases downside risk")
    
    if market_insight.volatility == "HIGH":
        risk_factors.append("High market volatility increases uncertainty")
    
    return risk_factors

def _suggest_risk_mitigation(concentration_risk: str, diversification_risk: str, market_risk: str) -> List[str]:
    """Suggest risk mitigation strategies."""
    suggestions = []
    
    if concentration_risk == "HIGH":
        suggestions.append("Reduce position sizes in overweight holdings")
    
    if diversification_risk == "HIGH":
        suggestions.append("Add more positions across different sectors")
    
    if market_risk == "HIGH":
        suggestions.append("Increase cash allocation and defensive positions")
        suggestions.append("Consider stop-loss orders for volatile positions")
    
    return suggestions

# Background tasks
async def cleanup_cache():
    """Clean up old cache entries."""
    try:
        current_time = datetime.now()
        keys_to_remove = []
        
        for key, value in portfolio_cache.items():
            cache_time = datetime.fromisoformat(value["timestamp"])
            if (current_time - cache_time).seconds > 1800:  # 30 minutes
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del portfolio_cache[key]
            
        logger.info(f"Cleaned up {len(keys_to_remove)} cache entries")
        
    except Exception as e:
        logger.error(f"Cache cleanup failed: {e}")

async def run_backtest_analysis(parameters: Dict[str, Any], analysis_id: str):
    """Run backtesting analysis as background task."""
    try:
        logger.info(f"Starting backtest analysis for {analysis_id}")
        
        # This would integrate with the backtesting engine
        # For now, just log the request
        logger.info(f"Backtest analysis completed for {analysis_id}")
        
    except Exception as e:
        logger.error(f"Backtest analysis failed for {analysis_id}: {e}")

# Note: Exception handlers are handled at the app level, not router level