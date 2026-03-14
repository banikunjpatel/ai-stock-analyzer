#!/usr/bin/env python3
"""
Scanner API Router - FastAPI endpoints for stock scanning and opportunity detection.

This module provides REST API endpoints for stock scanning, technical analysis,
and trading opportunity identification.
"""

import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
import asyncio
from uuid import uuid4

from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from pydantic import BaseModel, Field

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Import AI Stock Analyzer components
try:
    from pipelines.stock_scanner import StockScanner
    from indicators.technical_indicators import TechnicalIndicators
    from indicators.breakout_detector import BreakoutDetector
    from portfolio.strategy_ensemble_engine import StrategyEnsembleEngine, MomentumStrategy, TrendStrategy, BreakoutStrategy
except ImportError as e:
    logging.warning(f"Could not import scanner components: {e}")

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/v1/scanner", tags=["Scanner"])

# Pydantic models
class ScanRequest(BaseModel):
    """Request model for stock scanning."""
    max_stocks: int = Field(default=100, gt=0, le=1000, description="Maximum stocks to scan")
    min_volume: int = Field(default=100000, gt=0, description="Minimum daily volume")
    min_price: float = Field(default=10.0, gt=0, description="Minimum stock price")
    data_dir: str = Field(default="data/raw", description="Data directory path")
    filters: Optional[Dict[str, Any]] = Field(default=None, description="Additional filters")

class TechnicalAnalysisRequest(BaseModel):
    """Request model for technical analysis."""
    symbol: str = Field(description="Stock symbol to analyze")
    indicators: List[str] = Field(default=["RSI", "MACD", "BB"], description="Technical indicators to calculate")
    lookback_days: int = Field(default=252, gt=0, le=1000, description="Analysis period in days")

class BreakoutAnalysisRequest(BaseModel):
    """Request model for breakout analysis."""
    symbol: str = Field(description="Stock symbol to analyze")
    lookback_days: int = Field(default=50, gt=0, le=200, description="Lookback period for analysis")
    min_volume_ratio: float = Field(default=1.5, gt=1.0, description="Minimum volume ratio for breakout")

class StrategySignalRequest(BaseModel):
    """Request model for strategy signals."""
    symbol: str = Field(description="Stock symbol to analyze")
    strategies: List[str] = Field(default=["momentum", "trend", "breakout"], description="Strategies to run")

# Global state for scan management
active_scans = {}
scan_results = {}

@router.get("/", summary="Scanner API Information")
async def scanner_info():
    """Get information about available scanner endpoints."""
    return {
        "message": "AI Stock Analyzer - Scanner API",
        "version": "1.0.0",
        "endpoints": {
            "top_stocks": "GET /top-stocks - Get top stock scanner results",
            "opportunities": "GET /opportunities - Get current trading opportunities",
            "scan": "POST /scan - Start new stock scan",
            "results": "GET /results/{scan_id} - Get scan results",
            "technical": "POST /technical - Get technical analysis for stock",
            "breakout": "POST /breakout - Get breakout analysis for stock",
            "signals": "POST /signals - Get strategy signals for stock",
            "status": "GET /status - Get scanner system status"
        }
    }

@router.get("/top-stocks", summary="Get Top Stock Scanner Results")
async def get_top_stocks(
    limit: int = Query(default=20, gt=0, le=100, description="Number of top stocks to return")
) -> Dict[str, Any]:
    """
    Get top stock scanner results with symbol, score, signal, and price.
    
    Args:
        limit: Number of top stocks to return (default 20)
        
    Returns:
        Top stocks with symbol, score, signal, and price fields
    """
    try:
        logger.info(f"Getting top {limit} stocks from scanner")
        
        # Initialize scanner
        scanner = StockScanner()
        
        # Run market scan
        results = scanner.scan_all_stocks(limit=100)  # Scan more to get better top results
        
        # Format results with required fields
        top_stocks = []
        for result in results[:limit]:
            stock = {
                "symbol": result["symbol"],
                "score": result["model_score"],  # Use model score as primary score
                "signal": result["signal"],
                "price": result["price"]
            }
            top_stocks.append(stock)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "top_stocks": top_stocks,
            "count": len(top_stocks),
            "summary": {
                "avg_score": sum(s["score"] for s in top_stocks) / len(top_stocks) if top_stocks else 0,
                "top_score": max(s["score"] for s in top_stocks) if top_stocks else 0,
                "buy_signals": len([s for s in top_stocks if s["signal"] in ["BUY", "STRONG_BUY"]]),
                "strong_buy_signals": len([s for s in top_stocks if s["signal"] == "STRONG_BUY"])
            }
        }
        
    except Exception as e:
        logger.error(f"Get top stocks failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get top stocks: {str(e)}"
        )

@router.get("/opportunities", summary="Get Current Trading Opportunities")
async def get_opportunities(
    min_score: float = Query(default=3.0, ge=0, le=10, description="Minimum opportunity score"),
    max_results: int = Query(default=20, gt=0, le=100, description="Maximum results to return"),
    sort_by: str = Query(default="total_score", description="Sort field: total_score, breakout_strength, volume_surge")
) -> Dict[str, Any]:
    """
    Get current trading opportunities from the latest scan.
    
    Args:
        min_score: Minimum score threshold
        max_results: Maximum number of results
        sort_by: Field to sort results by
        
    Returns:
        Current trading opportunities with scores and analysis
    """
    try:
        # Initialize scanner
        scanner = StockScanner(data_dir="data/raw")
        
        # Run quick scan
        logger.info(f"Scanning for opportunities (min_score: {min_score})")
        results = scanner.scan_stocks(max_stocks=200)
        
        # Filter and sort results
        opportunities = [
            result for result in results 
            if result.get("total_score", 0) >= min_score
        ]
        
        # Sort by specified field
        if sort_by in ["total_score", "breakout_strength", "volume_surge", "momentum_score"]:
            opportunities.sort(key=lambda x: x.get(sort_by, 0), reverse=True)
        
        # Limit results
        opportunities = opportunities[:max_results]
        
        return {
            "timestamp": datetime.now().isoformat(),
            "scan_parameters": {
                "min_score": min_score,
                "max_results": max_results,
                "sort_by": sort_by
            },
            "opportunities_found": len(opportunities),
            "opportunities": opportunities,
            "summary": {
                "avg_score": sum(o.get("total_score", 0) for o in opportunities) / len(opportunities) if opportunities else 0,
                "top_score": max(o.get("total_score", 0) for o in opportunities) if opportunities else 0,
                "high_breakout_count": sum(1 for o in opportunities if o.get("breakout_strength", 0) > 0.7),
                "high_volume_count": sum(1 for o in opportunities if o.get("volume_surge", 0) > 2.0)
            }
        }
        
    except Exception as e:
        logger.error(f"Get opportunities failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get opportunities: {str(e)}"
        )

@router.post("/scan", summary="Start New Stock Scan")
async def start_scan(
    request: ScanRequest,
    background_tasks: BackgroundTasks
) -> Dict[str, Any]:
    """
    Start a new comprehensive stock scan.
    
    Args:
        request: Scan parameters
        background_tasks: Background task queue
        
    Returns:
        Scan ID and status information
    """
    try:
        # Generate unique scan ID
        scan_id = str(uuid4())
        
        # Initialize scan status
        active_scans[scan_id] = {
            "status": "started",
            "start_time": datetime.now().isoformat(),
            "parameters": request.dict(),
            "progress": 0
        }
        
        # Start scan as background task
        background_tasks.add_task(run_comprehensive_scan, scan_id, request)
        
        logger.info(f"Started scan {scan_id} with parameters: {request.dict()}")
        
        return {
            "scan_id": scan_id,
            "status": "started",
            "message": "Scan started successfully",
            "estimated_duration": "2-5 minutes",
            "check_status_url": f"/api/v1/scanner/results/{scan_id}"
        }
        
    except Exception as e:
        logger.error(f"Start scan failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start scan: {str(e)}"
        )

@router.get("/results/{scan_id}", summary="Get Scan Results")
async def get_scan_results(scan_id: str) -> Dict[str, Any]:
    """
    Get results from a specific scan.
    
    Args:
        scan_id: Unique scan identifier
        
    Returns:
        Scan results and status
    """
    try:
        # Check if scan exists
        if scan_id not in active_scans and scan_id not in scan_results:
            raise HTTPException(
                status_code=404,
                detail=f"Scan {scan_id} not found"
            )
        
        # Return results if completed
        if scan_id in scan_results:
            return scan_results[scan_id]
        
        # Return status if still running
        if scan_id in active_scans:
            return {
                "scan_id": scan_id,
                "status": active_scans[scan_id]["status"],
                "progress": active_scans[scan_id]["progress"],
                "start_time": active_scans[scan_id]["start_time"],
                "message": "Scan in progress"
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get scan results failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get scan results: {str(e)}"
        )

@router.post("/technical", summary="Get Technical Analysis")
async def get_technical_analysis(request: TechnicalAnalysisRequest) -> Dict[str, Any]:
    """
    Get technical analysis for a specific stock.
    
    Args:
        request: Technical analysis parameters
        
    Returns:
        Technical indicators and analysis
    """
    try:
        # Load stock data
        data_file = Path("data/raw") / f"{request.symbol}.csv"
        if not data_file.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Data not found for symbol {request.symbol}"
            )
        
        # Initialize technical indicators
        tech_indicators = TechnicalIndicators()
        
        # Calculate indicators
        logger.info(f"Calculating technical indicators for {request.symbol}")
        indicators_data = tech_indicators.calculate_all_indicators(str(data_file))
        
        # Filter requested indicators
        if request.indicators:
            filtered_data = {}
            for indicator in request.indicators:
                if indicator.upper() in indicators_data:
                    filtered_data[indicator.upper()] = indicators_data[indicator.upper()]
            indicators_data = filtered_data
        
        return {
            "timestamp": datetime.now().isoformat(),
            "symbol": request.symbol,
            "parameters": request.dict(),
            "indicators": indicators_data,
            "summary": {
                "indicators_calculated": len(indicators_data),
                "data_points": len(next(iter(indicators_data.values()))) if indicators_data else 0,
                "analysis_period": request.lookback_days
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Technical analysis failed for {request.symbol}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get technical analysis: {str(e)}"
        )

@router.post("/breakout", summary="Get Breakout Analysis")
async def get_breakout_analysis(request: BreakoutAnalysisRequest) -> Dict[str, Any]:
    """
    Get breakout analysis for a specific stock.
    
    Args:
        request: Breakout analysis parameters
        
    Returns:
        Breakout detection results and analysis
    """
    try:
        # Load stock data
        data_file = Path("data/raw") / f"{request.symbol}.csv"
        if not data_file.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Data not found for symbol {request.symbol}"
            )
        
        # Initialize breakout detector
        breakout_detector = BreakoutDetector()
        
        # Analyze breakouts
        logger.info(f"Analyzing breakouts for {request.symbol}")
        breakout_analysis = breakout_detector.detect_breakouts(str(data_file))
        
        return {
            "timestamp": datetime.now().isoformat(),
            "symbol": request.symbol,
            "parameters": request.dict(),
            "breakout_analysis": breakout_analysis,
            "summary": {
                "breakout_detected": breakout_analysis.get("breakout_detected", False),
                "breakout_strength": breakout_analysis.get("breakout_strength", 0),
                "volume_confirmation": breakout_analysis.get("volume_confirmation", False),
                "support_resistance_levels": len(breakout_analysis.get("levels", []))
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Breakout analysis failed for {request.symbol}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get breakout analysis: {str(e)}"
        )

@router.post("/signals", summary="Get Strategy Signals")
async def get_strategy_signals(request: StrategySignalRequest) -> Dict[str, Any]:
    """
    Get trading signals from multiple strategies for a specific stock.
    
    Args:
        request: Strategy signal parameters
        
    Returns:
        Strategy signals and ensemble decision
    """
    try:
        # Load stock data
        data_file = Path("data/raw") / f"{request.symbol}.csv"
        if not data_file.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Data not found for symbol {request.symbol}"
            )
        
        import pandas as pd
        stock_data = pd.read_csv(data_file)
        
        # Initialize strategy ensemble
        strategies = []
        weights = []
        
        if "momentum" in request.strategies:
            strategies.append(MomentumStrategy())
            weights.append(0.4)
        if "trend" in request.strategies:
            strategies.append(TrendStrategy())
            weights.append(0.4)
        if "breakout" in request.strategies:
            strategies.append(BreakoutStrategy())
            weights.append(0.2)
        
        # Normalize weights
        if weights:
            total_weight = sum(weights)
            weights = [w / total_weight for w in weights]
        
        ensemble = StrategyEnsembleEngine(strategies, weights)
        
        # Generate signals
        logger.info(f"Generating strategy signals for {request.symbol}")
        signals = ensemble.generate_signal(stock_data)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "symbol": request.symbol,
            "parameters": request.dict(),
            "signals": signals,
            "summary": {
                "final_signal": signals.get("final_signal"),
                "confidence": signals.get("confidence"),
                "strategies_used": len(strategies),
                "consensus_strength": signals.get("confidence", 0)
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Strategy signals failed for {request.symbol}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get strategy signals: {str(e)}"
        )

@router.get("/status", summary="Get Scanner System Status")
async def get_scanner_status() -> Dict[str, Any]:
    """
    Get current status of the scanner system.
    
    Returns:
        System status and statistics
    """
    try:
        # Check data availability
        data_dir = Path("data/raw")
        data_files = list(data_dir.glob("*.csv")) if data_dir.exists() else []
        
        # Count active scans
        active_scan_count = len(active_scans)
        completed_scan_count = len(scan_results)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "system_status": "operational",
            "data_status": {
                "data_directory_exists": data_dir.exists(),
                "stock_files_available": len(data_files),
                "sample_symbols": [f.stem for f in data_files[:5]]
            },
            "scan_status": {
                "active_scans": active_scan_count,
                "completed_scans": completed_scan_count,
                "total_scans": active_scan_count + completed_scan_count
            },
            "capabilities": {
                "technical_analysis": True,
                "breakout_detection": True,
                "strategy_signals": True,
                "opportunity_scanning": True
            }
        }
        
    except Exception as e:
        logger.error(f"Get scanner status failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get scanner status: {str(e)}"
        )

# Background tasks
async def run_comprehensive_scan(scan_id: str, request: ScanRequest):
    """Run comprehensive stock scan as background task."""
    try:
        logger.info(f"Starting comprehensive scan {scan_id}")
        
        # Update status
        active_scans[scan_id]["status"] = "running"
        active_scans[scan_id]["progress"] = 10
        
        # Initialize scanner
        scanner = StockScanner(
            data_dir=request.data_dir,
            min_volume=request.min_volume,
            min_price=request.min_price
        )
        
        # Update progress
        active_scans[scan_id]["progress"] = 30
        
        # Run scan
        results = scanner.scan_stocks(max_stocks=request.max_stocks)
        
        # Update progress
        active_scans[scan_id]["progress"] = 80
        
        # Process and store results
        scan_results[scan_id] = {
            "scan_id": scan_id,
            "status": "completed",
            "start_time": active_scans[scan_id]["start_time"],
            "completion_time": datetime.now().isoformat(),
            "parameters": request.dict(),
            "results": results,
            "summary": {
                "stocks_scanned": len(results),
                "opportunities_found": len([r for r in results if r.get("total_score", 0) > 3.0]),
                "avg_score": sum(r.get("total_score", 0) for r in results) / len(results) if results else 0,
                "top_score": max(r.get("total_score", 0) for r in results) if results else 0
            }
        }
        
        # Clean up active scan
        del active_scans[scan_id]
        
        logger.info(f"Completed comprehensive scan {scan_id}")
        
    except Exception as e:
        logger.error(f"Comprehensive scan {scan_id} failed: {e}")
        
        # Update status to failed
        if scan_id in active_scans:
            active_scans[scan_id]["status"] = "failed"
            active_scans[scan_id]["error"] = str(e)