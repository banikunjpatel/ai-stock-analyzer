#!/usr/bin/env python3
"""
Simple API Server using Flask instead of FastAPI for Python 3.13 compatibility.
This provides real AI-powered analysis instead of mock data.
"""

import sys
import os
from pathlib import Path
from datetime import datetime
import json
import logging
from typing import Dict, Any, List

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

try:
    from flask import Flask, request, jsonify
    from flask_cors import CORS
except ImportError:
    print("Flask not installed. Installing...")
    os.system("pip install flask flask-cors")
    from flask import Flask, request, jsonify
    from flask_cors import CORS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Global state
app_state = {
    "startup_time": datetime.now(),
    "request_count": 0
}

@app.route('/', methods=['GET'])
def root():
    """Root endpoint."""
    app_state["request_count"] += 1
    return jsonify({
        "message": "AI Stock Analyzer API Running (Real)",
        "version": "1.0.0",
        "status": "active",
        "startup_time": app_state["startup_time"].isoformat(),
        "request_count": app_state["request_count"],
        "endpoints": {
            "health": "/health",
            "portfolio_advice": "/api/v1/portfolio/advice",
            "market_regime": "/api/v1/market/regime",
            "scanner": "/api/v1/scanner/top-stocks"
        }
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    try:
        # Check if core modules can be imported
        from agents.portfolio_advisor_agent import PortfolioAdvisorAgent
        from market.market_regime_detector import MarketRegimeDetector
        from pipelines.stock_scanner import StockScanner
        
        return jsonify({
            "status": "ok",
            "health": "healthy",
            "timestamp": datetime.now().isoformat(),
            "modules_loaded": True
        })
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            "status": "error",
            "health": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 503

@app.route('/api/v1/market/regime', methods=['GET'])
def get_market_regime():
    """Get current market regime using real AI analysis."""
    try:
        from market.market_regime_detector import MarketRegimeDetector
        
        # Initialize detector
        detector = MarketRegimeDetector()
        
        # Run detection
        regime_data = detector.detect_market_regime()
        
        # Add additional metrics
        response = {
            "regime": regime_data["regime"],
            "confidence": regime_data["confidence"],
            "volatility": regime_data["volatility"],
            "timestamp": datetime.now().isoformat(),
            "additional_metrics": {
                "trend_strength": regime_data.get("trend_strength", 0.0),
                "market_momentum": regime_data.get("market_momentum", 0.0),
                "volatility_percentile": regime_data.get("volatility_percentile", 50),
                "market_breadth": regime_data.get("market_breadth", 0.5)
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Market regime detection failed: {e}")
        return jsonify({
            "error": "Market regime detection failed",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/api/v1/scanner/top-stocks', methods=['GET'])
def get_top_stocks():
    """Get top stocks using real AI scanner."""
    try:
        from pipelines.stock_scanner import StockScanner
        
        # Get limit parameter
        limit = request.args.get('limit', 20, type=int)
        
        # Initialize scanner
        scanner = StockScanner()
        
        # Run scan
        results = scanner.scan_market()
        
        # Format response
        top_stocks = []
        for i, (symbol, data) in enumerate(results.items()):
            if i >= limit:
                break
                
            top_stocks.append({
                "symbol": symbol,
                "score": data.get("score", 0),
                "signal": data.get("signal", "HOLD"),
                "price": data.get("price", 0.0)
            })
        
        # Calculate summary
        scores = [stock["score"] for stock in top_stocks]
        signals = [stock["signal"] for stock in top_stocks]
        
        summary = {
            "avg_score": sum(scores) / len(scores) if scores else 0,
            "top_score": max(scores) if scores else 0,
            "buy_signals": len([s for s in signals if s in ["BUY", "STRONG_BUY"]]),
            "strong_buy_signals": len([s for s in signals if s == "STRONG_BUY"])
        }
        
        response = {
            "timestamp": datetime.now().isoformat(),
            "top_stocks": top_stocks,
            "count": len(top_stocks),
            "summary": summary
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Stock scanner failed: {e}")
        return jsonify({
            "error": "Stock scanner failed",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/api/v1/portfolio/advice', methods=['POST'])
def get_portfolio_advice():
    """Get portfolio advice using real AI analysis."""
    try:
        from agents.portfolio_advisor_agent import PortfolioAdvisorAgent
        from market.market_regime_detector import MarketRegimeDetector
        
        # Get request data
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        capital = data.get("capital", 0)
        portfolio = data.get("portfolio", [])
        
        if capital <= 0:
            return jsonify({"error": "Invalid capital amount"}), 400
        
        # Initialize components
        advisor = PortfolioAdvisorAgent()
        regime_detector = MarketRegimeDetector()
        
        # Get market regime
        market_regime = regime_detector.detect_market_regime()
        
        # Generate portfolio advice
        advice = advisor.generate_portfolio_advice(
            capital=capital,
            current_portfolio=portfolio,
            market_regime=market_regime["regime"]
        )
        
        # Format response
        response = {
            "market_regime": {
                "regime": market_regime["regime"],
                "confidence": market_regime["confidence"]
            },
            "core_portfolio": advice.get("core_portfolio", []),
            "satellite_portfolio": advice.get("satellite_portfolio", []),
            "buy": advice.get("buy_recommendations", []),
            "hold": advice.get("hold_recommendations", []),
            "sell": advice.get("sell_recommendations", []),
            "total_capital": capital,
            "insights": advice.get("insights", "AI-powered portfolio analysis completed.")
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Portfolio advice failed: {e}")
        return jsonify({
            "error": "Portfolio advice failed",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        "error": "Endpoint not found",
        "message": f"The requested endpoint was not found",
        "available_endpoints": [
            "/",
            "/health",
            "/api/v1/market/regime",
            "/api/v1/scanner/top-stocks",
            "/api/v1/portfolio/advice"
        ]
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle internal server errors."""
    logger.error(f"Internal server error: {error}")
    return jsonify({
        "error": "Internal server error",
        "message": "An unexpected error occurred",
        "timestamp": datetime.now().isoformat()
    }), 500

def main():
    """Start the Flask API server."""
    PORT = 8000
    
    print("=" * 60)
    print("AI Stock Analyzer - Real API Server (Flask)")
    print("=" * 60)
    print(f"🚀 Starting real API server on port {PORT}...")
    print(f"📡 Server URL: http://localhost:{PORT}")
    print(f"🔗 Health check: http://localhost:{PORT}/health")
    print(f"📊 Market regime: http://localhost:{PORT}/api/v1/market/regime")
    print(f"📈 Stock scanner: http://localhost:{PORT}/api/v1/scanner/top-stocks")
    print(f"💼 Portfolio advice: POST http://localhost:{PORT}/api/v1/portfolio/advice")
    print()
    print("💡 This server provides real AI-powered analysis")
    print("⏹️  Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        app.run(host='0.0.0.0', port=PORT, debug=False)
    except KeyboardInterrupt:
        print(f"\n🛑 Real API server stopped")

if __name__ == "__main__":
    main()