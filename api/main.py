#!/usr/bin/env python3
"""
AI Stock Analyzer - FastAPI Backend Service

This FastAPI application provides REST API endpoints for the AI Stock Analyzer system,
enabling web applications and external systems to access stock analysis capabilities.
"""

import sys
import os
from pathlib import Path
from datetime import datetime
import logging
from typing import Dict, Any

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Stock Analyzer API",
    description="REST API for AI-powered stock analysis and portfolio management",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state for caching and performance
app_state = {
    "startup_time": datetime.now(),
    "request_count": 0,
    "last_analysis_time": None,
    "cached_market_data": None
}

# Dependency for request counting
def increment_request_count():
    """Increment request counter for monitoring."""
    app_state["request_count"] += 1
    return app_state["request_count"]

# Root endpoint
@app.get("/", tags=["Root"])
async def root(request_count: int = Depends(increment_request_count)) -> Dict[str, Any]:
    """
    Root endpoint providing API information and status.
    
    Returns:
        Dict containing API information and basic statistics
    """
    return {
        "message": "AI Stock Analyzer API Running",
        "version": "1.0.0",
        "status": "active",
        "startup_time": app_state["startup_time"].isoformat(),
        "request_count": request_count,
        "endpoints": {
            "documentation": "/docs",
            "health": "/health",
            "portfolio": "/api/v1/portfolio",
            "portfolio_advice": "/api/v1/portfolio/advice",
            "market_regime": "/api/v1/market/regime",
            "scanner": "/api/v1/scanner", 
            "market": "/api/v1/market"
        }
    }

# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check() -> Dict[str, Any]:
    """
    Health check endpoint for monitoring and load balancers.
    
    Returns:
        Dict containing health status and system information
    """
    try:
        # Basic system checks
        uptime = datetime.now() - app_state["startup_time"]
        
        # Check if data directory exists
        data_dir = project_root / "data" / "raw"
        data_available = data_dir.exists() and len(list(data_dir.glob("*.csv"))) > 0
        
        # Check if core modules can be imported
        try:
            from agents.portfolio_advisor_agent import PortfolioAdvisorAgent
            from pipelines.stock_scanner import StockScanner
            from market.market_regime_detector import MarketRegimeDetector
            modules_available = True
        except ImportError as e:
            logger.warning(f"Module import failed: {e}")
            modules_available = False
        
        health_status = "healthy" if (data_available and modules_available) else "degraded"
        
        return {
            "status": "ok",
            "health": health_status,
            "timestamp": datetime.now().isoformat(),
            "uptime_seconds": int(uptime.total_seconds()),
            "system_checks": {
                "data_available": data_available,
                "modules_available": modules_available,
                "request_count": app_state["request_count"]
            }
        }
    
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "health": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )

# Import and include API routers
try:
    from api.portfolio_api import router as portfolio_router
    from api.scanner_api import router as scanner_router
    from api.market_api import router as market_router
    
    # Include routers
    app.include_router(portfolio_router)
    app.include_router(scanner_router)
    app.include_router(market_router)
    
    logger.info("All API routers loaded successfully")
    
except ImportError as e:
    logger.warning(f"Could not load API routers: {e}")
    
    # Fallback placeholder endpoints
    API_V1_PREFIX = "/api/v1"
    
    @app.get(f"{API_V1_PREFIX}/portfolio", tags=["Portfolio"])
    async def portfolio_placeholder():
        return {"message": "Portfolio API - Router not loaded", "error": "Import failed"}
    
    @app.get(f"{API_V1_PREFIX}/scanner", tags=["Scanner"])
    async def scanner_placeholder():
        return {"message": "Scanner API - Router not loaded", "error": "Import failed"}
    
    @app.get(f"{API_V1_PREFIX}/market", tags=["Market"])
    async def market_placeholder():
        return {"message": "Market API - Router not loaded", "error": "Import failed"}

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 errors with helpful information."""
    return JSONResponse(
        status_code=404,
        content={
            "error": "Endpoint not found",
            "message": f"The requested endpoint {request.url.path} was not found",
            "available_endpoints": [
                "/",
                "/health", 
                "/docs",
                "/api/v1/portfolio",
                "/api/v1/scanner",
                "/api/v1/market"
            ]
        }
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Handle internal server errors."""
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred. Please try again later.",
            "timestamp": datetime.now().isoformat()
        }
    )

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    logger.info("AI Stock Analyzer API starting up...")
    
    # Initialize any required services
    try:
        # Verify data directory exists
        data_dir = project_root / "data" / "raw"
        if not data_dir.exists():
            logger.warning(f"Data directory not found: {data_dir}")
        
        # Log successful startup
        logger.info("AI Stock Analyzer API started successfully")
        
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise

@app.on_event("shutdown") 
async def shutdown_event():
    """Cleanup on application shutdown."""
    logger.info("AI Stock Analyzer API shutting down...")
    
    # Cleanup any resources
    app_state.clear()
    
    logger.info("AI Stock Analyzer API shutdown complete")

# Development server configuration
if __name__ == "__main__":
    # Run the server with uvicorn
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )