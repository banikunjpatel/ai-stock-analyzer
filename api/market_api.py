#!/usr/bin/env python3
"""
Market API Router - FastAPI endpoints for market analysis and regime detection.

This module provides REST API endpoints for market condition analysis,
regime detection, and market sentiment evaluation.
"""

import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Import AI Stock Analyzer components
try:
    from market.market_regime_detector import MarketRegimeDetector
    from indicators.technical_indicators import TechnicalIndicators
    from rag.market_news_rag import MarketNewsRAG
except ImportError as e:
    logging.warning(f"Could not import market components: {e}")

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/v1/market", tags=["Market"])

# Pydantic models
class MarketAnalysisRequest(BaseModel):
    """Request model for market analysis."""
    lookback_days: int = Field(default=252, gt=0, le=1000, description="Analysis period in days")
    include_sentiment: bool = Field(default=True, description="Include sentiment analysis")
    include_technical: bool = Field(default=True, description="Include technical indicators")

class SentimentRequest(BaseModel):
    """Request model for sentiment analysis."""
    symbols: Optional[List[str]] = Field(default=None, description="Specific symbols for sentiment")
    lookback_days: int = Field(default=7, gt=0, le=30, description="News lookback period")
    sources: Optional[List[str]] = Field(default=None, description="News sources to analyze")

class TechnicalIndicatorsRequest(BaseModel):
    """Request model for market technical indicators."""
    index_symbol: str = Field(default="NIFTY", description="Market index symbol")
    indicators: List[str] = Field(default=["RSI", "MACD", "VIX"], description="Indicators to calculate")
    lookback_days: int = Field(default=100, gt=0, le=500, description="Analysis period")

class MarketRegimeResponse(BaseModel):
    """Response model for market regime detection."""
    regime: str = Field(description="Market regime: BULL, BEAR, or SIDEWAYS")
    confidence: float = Field(description="Confidence level (0.0 to 1.0)")
    volatility: float = Field(description="Market volatility measure")
    timestamp: str = Field(description="Analysis timestamp")
    additional_metrics: Optional[Dict[str, Any]] = Field(default=None, description="Additional regime metrics")

# Global cache for market data
market_cache = {}

@router.get("/", summary="Market API Information")
async def market_info():
    """Get information about available market endpoints."""
    return {
        "message": "AI Stock Analyzer - Market API",
        "version": "1.0.0",
        "endpoints": {
            "regime": "GET /regime - Get current market regime analysis",
            "indicators": "POST /indicators - Get market technical indicators",
            "sentiment": "POST /sentiment - Get market sentiment analysis",
            "analysis": "POST /analysis - Get comprehensive market analysis",
            "overview": "GET /overview - Get market overview and summary"
        }
    }

@router.get("/regime", response_model=MarketRegimeResponse, summary="Get Market Regime Detection")
async def get_market_regime_detection(
    lookback_days: int = Query(default=252, gt=0, le=1000, description="Analysis period in days"),
    include_metrics: bool = Query(default=True, description="Include additional metrics")
) -> MarketRegimeResponse:
    """
    Detect current market regime using AI-powered analysis.
    
    This endpoint uses the Market Regime Detector to analyze market conditions and classify
    the current regime as BULL, BEAR, or SIDEWAYS market with confidence levels.
    
    Args:
        lookback_days: Number of days to analyze for regime detection
        include_metrics: Whether to include additional regime metrics
        
    Returns:
        Market regime classification with confidence and volatility measures
        
    Raises:
        HTTPException: If regime detection fails
    """
    try:
        logger.info(f"Detecting market regime (lookback: {lookback_days} days)")
        
        # Initialize Market Regime Detector
        detector = MarketRegimeDetector()
        
        # Run regime detection
        regime_data = detector.detect_market_regime()
        
        # Extract core regime information
        regime = regime_data.get("regime", "UNKNOWN")
        confidence = regime_data.get("confidence", 0.5)
        volatility = regime_data.get("details", {}).get("volatility", 0.02)
        
        # Prepare additional metrics if requested
        additional_metrics = None
        if include_metrics:
            additional_metrics = {
                "trend_strength": regime_data.get("trend_strength", 0.5),
                "market_momentum": regime_data.get("momentum", 0.0),
                "volatility_percentile": _calculate_volatility_percentile(volatility),
                "regime_duration": regime_data.get("regime_duration", "unknown"),
                "support_resistance": regime_data.get("support_resistance", {}),
                "market_breadth": regime_data.get("market_breadth", 0.5)
            }
        
        # Create response
        response = MarketRegimeResponse(
            regime=regime,
            confidence=confidence,
            volatility=volatility,
            timestamp=datetime.now().isoformat(),
            additional_metrics=additional_metrics
        )
        
        logger.info(f"Market regime detected: {regime} (confidence: {confidence:.2f})")
        return response
        
    except Exception as e:
        logger.error(f"Market regime detection failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to detect market regime: {str(e)}"
        )

@router.get("/regime", summary="Get Market Regime Analysis")
async def get_market_regime(
    lookback_days: int = Query(default=252, gt=0, le=1000, description="Analysis period in days"),
    include_confidence: bool = Query(default=True, description="Include confidence metrics")
) -> Dict[str, Any]:
    """
    Get current market regime analysis (Bull/Bear/Sideways).
    
    Args:
        lookback_days: Period for regime analysis
        include_confidence: Whether to include confidence metrics
        
    Returns:
        Market regime classification and analysis
    """
    try:
        # Check cache
        cache_key = f"regime_{lookback_days}_{include_confidence}"
        if cache_key in market_cache:
            cached_result = market_cache[cache_key]
            cache_time = datetime.fromisoformat(cached_result["timestamp"])
            if (datetime.now() - cache_time).seconds < 900:  # 15 minute cache
                logger.info("Returning cached market regime")
                return cached_result
        
        # Initialize market regime detector
        regime_detector = MarketRegimeDetector()
        
        # Detect current regime
        logger.info(f"Detecting market regime (lookback: {lookback_days} days)")
        regime_data = regime_detector.detect_market_regime()
        
        # Enhance with additional analysis
        result = {
            "timestamp": datetime.now().isoformat(),
            "parameters": {
                "lookback_days": lookback_days,
                "include_confidence": include_confidence
            },
            "regime_analysis": regime_data,
            "current_regime": regime_data.get("regime", "UNKNOWN"),
            "volatility_level": _assess_volatility_level(regime_data.get("volatility", 0.02)),
            "trend_strength": regime_data.get("trend_strength", 0.5),
            "market_summary": _generate_market_summary(regime_data)
        }
        
        # Add confidence metrics if requested
        if include_confidence:
            result["confidence_metrics"] = {
                "regime_confidence": regime_data.get("confidence", 0.5),
                "volatility_confidence": _calculate_volatility_confidence(regime_data),
                "trend_confidence": regime_data.get("trend_strength", 0.5)
            }
        
        # Cache result
        market_cache[cache_key] = result
        
        return result
        
    except Exception as e:
        logger.error(f"Market regime analysis failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get market regime: {str(e)}"
        )

@router.post("/indicators", summary="Get Market Technical Indicators")
async def get_market_indicators(request: TechnicalIndicatorsRequest) -> Dict[str, Any]:
    """
    Get technical indicators for market indices.
    
    Args:
        request: Technical indicators parameters
        
    Returns:
        Market technical indicators and analysis
    """
    try:
        # Check if index data exists
        data_file = Path("data/raw") / f"{request.index_symbol}.csv"
        if not data_file.exists():
            # Try common index names
            for symbol in ["NIFTY50", "NIFTY_50", "^NSEI"]:
                alt_file = Path("data/raw") / f"{symbol}.csv"
                if alt_file.exists():
                    data_file = alt_file
                    break
        
        if not data_file.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Market index data not found for {request.index_symbol}"
            )
        
        # Initialize technical indicators
        tech_indicators = TechnicalIndicators()
        
        # Calculate indicators
        logger.info(f"Calculating market indicators for {request.index_symbol}")
        indicators_data = tech_indicators.calculate_all_indicators(str(data_file))
        
        # Filter requested indicators
        if request.indicators:
            filtered_data = {}
            for indicator in request.indicators:
                indicator_upper = indicator.upper()
                if indicator_upper in indicators_data:
                    filtered_data[indicator_upper] = indicators_data[indicator_upper]
                # Handle special cases
                elif indicator.upper() == "VIX" and "VOLATILITY" in indicators_data:
                    filtered_data["VIX"] = indicators_data["VOLATILITY"]
            indicators_data = filtered_data
        
        # Calculate market signals
        market_signals = _calculate_market_signals(indicators_data)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "index_symbol": request.index_symbol,
            "parameters": request.dict(),
            "indicators": indicators_data,
            "market_signals": market_signals,
            "summary": {
                "indicators_calculated": len(indicators_data),
                "bullish_signals": market_signals.get("bullish_count", 0),
                "bearish_signals": market_signals.get("bearish_count", 0),
                "overall_signal": market_signals.get("overall_signal", "NEUTRAL")
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Market indicators analysis failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get market indicators: {str(e)}"
        )

@router.post("/sentiment", summary="Get Market Sentiment Analysis")
async def get_market_sentiment(request: SentimentRequest) -> Dict[str, Any]:
    """
    Get market sentiment analysis from news and social media.
    
    Args:
        request: Sentiment analysis parameters
        
    Returns:
        Market sentiment scores and analysis
    """
    try:
        # Initialize news RAG system
        try:
            news_rag = MarketNewsRAG()
            
            # Get sentiment for specific symbols or general market
            if request.symbols:
                sentiment_results = {}
                for symbol in request.symbols:
                    sentiment_data = news_rag.get_sentiment_analysis(
                        symbol, 
                        lookback_days=request.lookback_days
                    )
                    sentiment_results[symbol] = sentiment_data
            else:
                # General market sentiment
                sentiment_results = news_rag.get_market_sentiment(
                    lookback_days=request.lookback_days
                )
            
            # Calculate aggregate sentiment
            aggregate_sentiment = _calculate_aggregate_sentiment(sentiment_results)
            
        except Exception as e:
            logger.warning(f"News RAG not available: {e}")
            # Fallback to basic sentiment analysis
            sentiment_results = _get_basic_sentiment()
            aggregate_sentiment = {"score": 0.0, "label": "NEUTRAL"}
        
        return {
            "timestamp": datetime.now().isoformat(),
            "parameters": request.dict(),
            "sentiment_analysis": sentiment_results,
            "aggregate_sentiment": aggregate_sentiment,
            "sentiment_summary": {
                "overall_score": aggregate_sentiment.get("score", 0.0),
                "sentiment_label": aggregate_sentiment.get("label", "NEUTRAL"),
                "confidence": aggregate_sentiment.get("confidence", 0.5),
                "news_sources_analyzed": len(request.sources) if request.sources else "default"
            }
        }
        
    except Exception as e:
        logger.error(f"Market sentiment analysis failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get market sentiment: {str(e)}"
        )

@router.post("/analysis", summary="Get Comprehensive Market Analysis")
async def get_comprehensive_analysis(request: MarketAnalysisRequest) -> Dict[str, Any]:
    """
    Get comprehensive market analysis including regime, indicators, and sentiment.
    
    Args:
        request: Market analysis parameters
        
    Returns:
        Complete market analysis report
    """
    try:
        analysis_result = {
            "timestamp": datetime.now().isoformat(),
            "parameters": request.dict(),
            "analysis_type": "comprehensive"
        }
        
        # Get market regime
        regime_analysis = await get_market_regime(
            lookback_days=request.lookback_days,
            include_confidence=True
        )
        analysis_result["regime_analysis"] = regime_analysis
        
        # Get technical indicators if requested
        if request.include_technical:
            try:
                indicators_analysis = await get_market_indicators(
                    TechnicalIndicatorsRequest(
                        lookback_days=min(request.lookback_days, 200)
                    )
                )
                analysis_result["technical_analysis"] = indicators_analysis
            except Exception as e:
                logger.warning(f"Technical analysis failed: {e}")
                analysis_result["technical_analysis"] = {"error": str(e)}
        
        # Get sentiment analysis if requested
        if request.include_sentiment:
            try:
                sentiment_analysis = await get_market_sentiment(
                    SentimentRequest(lookback_days=min(request.lookback_days, 30))
                )
                analysis_result["sentiment_analysis"] = sentiment_analysis
            except Exception as e:
                logger.warning(f"Sentiment analysis failed: {e}")
                analysis_result["sentiment_analysis"] = {"error": str(e)}
        
        # Generate overall market assessment
        analysis_result["market_assessment"] = _generate_market_assessment(analysis_result)
        
        return analysis_result
        
    except Exception as e:
        logger.error(f"Comprehensive market analysis failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get comprehensive analysis: {str(e)}"
        )

@router.get("/overview", summary="Get Market Overview")
async def get_market_overview() -> Dict[str, Any]:
    """
    Get quick market overview and summary.
    
    Returns:
        Market overview with key metrics and status
    """
    try:
        # Get basic regime info
        regime_detector = MarketRegimeDetector()
        regime_data = regime_detector.detect_market_regime()
        
        # Calculate key metrics
        current_regime = regime_data.get("regime", "UNKNOWN")
        volatility = regime_data.get("volatility", 0.02)
        trend_strength = regime_data.get("trend_strength", 0.5)
        
        # Determine market status
        market_status = _determine_market_status(current_regime, volatility, trend_strength)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "market_overview": {
                "current_regime": current_regime,
                "market_status": market_status,
                "volatility_level": _assess_volatility_level(volatility),
                "trend_strength": trend_strength,
                "last_updated": datetime.now().isoformat()
            },
            "key_metrics": {
                "regime_confidence": regime_data.get("confidence", 0.5),
                "volatility_percentage": volatility * 100,
                "trend_score": trend_strength
            },
            "trading_environment": {
                "risk_level": "HIGH" if volatility > 0.03 else "MEDIUM" if volatility > 0.015 else "LOW",
                "opportunity_level": "HIGH" if current_regime == "BULL" else "MEDIUM" if current_regime == "SIDEWAYS" else "LOW",
                "recommended_strategy": _recommend_strategy(current_regime, volatility)
            }
        }
        
    except Exception as e:
        logger.error(f"Market overview failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get market overview: {str(e)}"
        )

# Helper functions
def _calculate_volatility_percentile(volatility: float) -> float:
    """Calculate volatility percentile based on historical ranges."""
    # Historical volatility ranges for Indian markets (approximate)
    # Low: 0.01-0.015, Medium: 0.015-0.03, High: 0.03+
    if volatility <= 0.015:
        return min(volatility / 0.015 * 50, 50)  # 0-50th percentile
    elif volatility <= 0.03:
        return 50 + ((volatility - 0.015) / 0.015 * 40)  # 50-90th percentile
    else:
        return min(90 + ((volatility - 0.03) / 0.02 * 10), 100)  # 90-100th percentile

def _assess_volatility_level(volatility: float) -> str:
    """Assess volatility level from numeric value."""
    if volatility > 0.03:
        return "HIGH"
    elif volatility > 0.015:
        return "MEDIUM"
    else:
        return "LOW"

def _calculate_volatility_confidence(regime_data: Dict[str, Any]) -> float:
    """Calculate confidence in volatility assessment."""
    volatility = regime_data.get("volatility", 0.02)
    # Higher confidence for extreme values
    if volatility > 0.04 or volatility < 0.01:
        return 0.9
    elif volatility > 0.03 or volatility < 0.015:
        return 0.7
    else:
        return 0.5

def _generate_market_summary(regime_data: Dict[str, Any]) -> str:
    """Generate human-readable market summary."""
    regime = regime_data.get("regime", "UNKNOWN")
    volatility = regime_data.get("volatility", 0.02)
    
    if regime == "BULL":
        if volatility > 0.03:
            return "Bull market with high volatility - opportunities with caution"
        else:
            return "Stable bull market - favorable for growth investments"
    elif regime == "BEAR":
        if volatility > 0.03:
            return "Bear market with high volatility - defensive positioning recommended"
        else:
            return "Bear market - focus on quality and defensive stocks"
    else:
        return "Sideways market - stock picking and sector rotation strategies"

def _calculate_market_signals(indicators_data: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate market signals from technical indicators."""
    signals = {"bullish_count": 0, "bearish_count": 0, "neutral_count": 0}
    
    # Analyze RSI
    if "RSI" in indicators_data:
        rsi_values = indicators_data["RSI"]
        if isinstance(rsi_values, list) and rsi_values:
            latest_rsi = rsi_values[-1]
            if latest_rsi > 70:
                signals["bearish_count"] += 1
            elif latest_rsi < 30:
                signals["bullish_count"] += 1
            else:
                signals["neutral_count"] += 1
    
    # Analyze MACD
    if "MACD" in indicators_data:
        macd_data = indicators_data["MACD"]
        if isinstance(macd_data, dict) and "signal" in macd_data:
            macd_line = macd_data.get("macd", [])
            signal_line = macd_data.get("signal", [])
            if macd_line and signal_line:
                if macd_line[-1] > signal_line[-1]:
                    signals["bullish_count"] += 1
                else:
                    signals["bearish_count"] += 1
    
    # Determine overall signal
    if signals["bullish_count"] > signals["bearish_count"]:
        signals["overall_signal"] = "BULLISH"
    elif signals["bearish_count"] > signals["bullish_count"]:
        signals["overall_signal"] = "BEARISH"
    else:
        signals["overall_signal"] = "NEUTRAL"
    
    return signals

def _get_basic_sentiment() -> Dict[str, Any]:
    """Get basic sentiment when news RAG is not available."""
    return {
        "sentiment_score": 0.0,
        "sentiment_label": "NEUTRAL",
        "confidence": 0.3,
        "source": "fallback",
        "note": "News sentiment analysis not available"
    }

def _calculate_aggregate_sentiment(sentiment_results: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate aggregate sentiment from multiple sources."""
    if not sentiment_results:
        return {"score": 0.0, "label": "NEUTRAL", "confidence": 0.0}
    
    # Simple aggregation - can be enhanced
    if isinstance(sentiment_results, dict):
        if "sentiment_score" in sentiment_results:
            score = sentiment_results["sentiment_score"]
        else:
            # Average scores from multiple symbols
            scores = [v.get("sentiment_score", 0) for v in sentiment_results.values() if isinstance(v, dict)]
            score = sum(scores) / len(scores) if scores else 0.0
    else:
        score = 0.0
    
    # Convert to label
    if score > 0.2:
        label = "POSITIVE"
    elif score < -0.2:
        label = "NEGATIVE"
    else:
        label = "NEUTRAL"
    
    return {
        "score": score,
        "label": label,
        "confidence": min(abs(score) * 2, 1.0)
    }

def _generate_market_assessment(analysis_result: Dict[str, Any]) -> Dict[str, Any]:
    """Generate overall market assessment from all analyses."""
    regime = analysis_result.get("regime_analysis", {}).get("current_regime", "UNKNOWN")
    
    # Basic assessment logic
    if regime == "BULL":
        assessment = "POSITIVE"
        recommendation = "Consider growth and momentum strategies"
    elif regime == "BEAR":
        assessment = "NEGATIVE"
        recommendation = "Focus on defensive positioning and quality stocks"
    else:
        assessment = "NEUTRAL"
        recommendation = "Stock picking and sector rotation opportunities"
    
    return {
        "overall_assessment": assessment,
        "investment_recommendation": recommendation,
        "risk_level": "MEDIUM",  # Default
        "confidence": 0.7
    }

def _determine_market_status(regime: str, volatility: float, trend_strength: float) -> str:
    """Determine overall market status."""
    if regime == "BULL" and volatility < 0.02:
        return "STRONG_BULL"
    elif regime == "BULL":
        return "VOLATILE_BULL"
    elif regime == "BEAR" and volatility > 0.03:
        return "VOLATILE_BEAR"
    elif regime == "BEAR":
        return "BEAR"
    else:
        return "SIDEWAYS"

def _recommend_strategy(regime: str, volatility: float) -> str:
    """Recommend trading strategy based on market conditions."""
    if regime == "BULL":
        if volatility > 0.03:
            return "Momentum with tight stops"
        else:
            return "Growth and momentum"
    elif regime == "BEAR":
        return "Defensive and quality focus"
    else:
        return "Stock picking and sector rotation"