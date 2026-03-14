# AI Stock Analyzer - API Documentation

## Overview

The AI Stock Analyzer FastAPI backend provides REST API endpoints for accessing all the stock analysis and portfolio management capabilities of the system. The API is designed to be RESTful, well-documented, and easy to integrate with web applications, mobile apps, or other systems.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. In production, you should implement proper authentication and authorization mechanisms.

## API Structure

The API is organized into the following main sections:

- **Root & Health**: Basic system information and health checks
- **Portfolio API**: Portfolio management and recommendations
- **Scanner API**: Stock scanning and opportunity detection
- **Market API**: Market analysis and regime detection

## Core Endpoints

### Root & Health Endpoints

#### GET /
**Description**: Root endpoint providing API information and status

**Response**:
```json
{
  "message": "AI Stock Analyzer API Running",
  "version": "1.0.0",
  "status": "active",
  "startup_time": "2026-03-11T10:30:00Z",
  "request_count": 42,
  "endpoints": {
    "documentation": "/docs",
    "health": "/health",
    "portfolio": "/api/v1/portfolio",
    "scanner": "/api/v1/scanner",
    "market": "/api/v1/market"
  }
}
```

#### GET /health
**Description**: Health check endpoint for monitoring

**Response**:
```json
{
  "status": "ok",
  "health": "healthy",
  "timestamp": "2026-03-11T10:30:00Z",
  "uptime_seconds": 3600,
  "system_checks": {
    "data_available": true,
    "modules_available": true,
    "request_count": 42
  }
}
```

## Portfolio API (`/api/v1/portfolio`)

### GET /api/v1/portfolio/
**Description**: Get information about portfolio endpoints

### POST /api/v1/portfolio/recommendations
**Description**: Generate comprehensive portfolio recommendations

**Request Body**:
```json
{
  "total_capital": 1000000,
  "core_allocation": 0.70,
  "satellite_allocation": 0.30,
  "risk_tolerance": "MEDIUM",
  "max_positions": 15
}
```

**Response**:
```json
{
  "timestamp": "2026-03-11T10:30:00Z",
  "market_insight": {
    "regime": "BULL",
    "volatility": "MEDIUM",
    "sentiment": "POSITIVE",
    "key_factors": ["Strong market momentum"],
    "risk_factors": ["Market volatility"],
    "opportunities": ["Growth stocks"]
  },
  "core_portfolio": [
    {
      "symbol": "RELIANCE",
      "core_score": 8.5,
      "market_adjusted_score": 9.35,
      "recommendation_strength": "STRONG"
    }
  ],
  "satellite_portfolio": [
    {
      "symbol": "INFY",
      "scanner_score": 4.2,
      "market_adjusted_score": 4.62,
      "risk_level": "LOW"
    }
  ],
  "allocation_advice": {
    "core_allocations": {"RELIANCE": 70000},
    "satellite_allocations": {"INFY": 30000},
    "cash_buffer": 0.10,
    "total_invested": 900000,
    "cash_reserved": 100000
  },
  "overall_recommendation": {
    "action": "BUY",
    "confidence": 0.75,
    "reasoning": ["Multiple high-quality opportunities"],
    "risk_level": "MEDIUM",
    "expected_return": 0.12,
    "time_horizon": "LONG"
  },
  "risk_assessment": {
    "concentration_risk": "LOW",
    "diversification": "GOOD",
    "total_positions": 2
  }
}
```

### POST /api/v1/portfolio/core
**Description**: Get core portfolio candidates for long-term investment

**Request Body**:
```json
{
  "min_score": 7.0,
  "max_candidates": 10,
  "data_dir": "data/raw"
}
```

### GET /api/v1/portfolio/satellite
**Description**: Get satellite trading opportunities

**Query Parameters**:
- `min_score` (float): Minimum opportunity score (default: 3.0)
- `max_opportunities` (int): Maximum opportunities to return (default: 5)

### POST /api/v1/portfolio/allocation
**Description**: Get portfolio allocation advice

**Query Parameters**:
- `total_capital` (float): Total investment capital
- `core_allocation` (float): Core allocation percentage (default: 0.70)
- `satellite_allocation` (float): Satellite allocation percentage (default: 0.30)

### POST /api/v1/portfolio/analysis
**Description**: Run complete portfolio analysis

**Query Parameters**:
- `include_backtest` (bool): Include backtesting analysis (default: false)

## Scanner API (`/api/v1/scanner`)

### GET /api/v1/scanner/
**Description**: Get information about scanner endpoints

### GET /api/v1/scanner/opportunities
**Description**: Get current trading opportunities

**Query Parameters**:
- `min_score` (float): Minimum opportunity score (default: 3.0)
- `max_results` (int): Maximum results to return (default: 20)
- `sort_by` (string): Sort field - total_score, breakout_strength, volume_surge (default: total_score)

**Response**:
```json
{
  "timestamp": "2026-03-11T10:30:00Z",
  "scan_parameters": {
    "min_score": 3.0,
    "max_results": 20,
    "sort_by": "total_score"
  },
  "opportunities_found": 5,
  "opportunities": [
    {
      "symbol": "INFY",
      "total_score": 4.2,
      "breakout_strength": 0.8,
      "volume_surge": 2.5,
      "momentum_score": 0.7
    }
  ],
  "summary": {
    "avg_score": 3.8,
    "top_score": 4.2,
    "high_breakout_count": 3,
    "high_volume_count": 2
  }
}
```

### POST /api/v1/scanner/scan
**Description**: Start a new comprehensive stock scan

**Request Body**:
```json
{
  "max_stocks": 100,
  "min_volume": 100000,
  "min_price": 10.0,
  "data_dir": "data/raw",
  "filters": {}
}
```

**Response**:
```json
{
  "scan_id": "uuid-string",
  "status": "started",
  "message": "Scan started successfully",
  "estimated_duration": "2-5 minutes",
  "check_status_url": "/api/v1/scanner/results/uuid-string"
}
```

### GET /api/v1/scanner/results/{scan_id}
**Description**: Get results from a specific scan

**Response** (when completed):
```json
{
  "scan_id": "uuid-string",
  "status": "completed",
  "start_time": "2026-03-11T10:30:00Z",
  "completion_time": "2026-03-11T10:33:00Z",
  "parameters": {...},
  "results": [...],
  "summary": {
    "stocks_scanned": 100,
    "opportunities_found": 15,
    "avg_score": 2.8,
    "top_score": 4.5
  }
}
```

### POST /api/v1/scanner/technical
**Description**: Get technical analysis for a specific stock

**Request Body**:
```json
{
  "symbol": "RELIANCE",
  "indicators": ["RSI", "MACD", "BB"],
  "lookback_days": 252
}
```

### POST /api/v1/scanner/breakout
**Description**: Get breakout analysis for a specific stock

**Request Body**:
```json
{
  "symbol": "RELIANCE",
  "lookback_days": 50,
  "min_volume_ratio": 1.5
}
```

### POST /api/v1/scanner/signals
**Description**: Get strategy signals for a specific stock

**Request Body**:
```json
{
  "symbol": "RELIANCE",
  "strategies": ["momentum", "trend", "breakout"]
}
```

### GET /api/v1/scanner/status
**Description**: Get scanner system status

## Market API (`/api/v1/market`)

### GET /api/v1/market/
**Description**: Get information about market endpoints

### GET /api/v1/market/regime
**Description**: Get current market regime analysis

**Query Parameters**:
- `lookback_days` (int): Analysis period in days (default: 252)
- `include_confidence` (bool): Include confidence metrics (default: true)

**Response**:
```json
{
  "timestamp": "2026-03-11T10:30:00Z",
  "parameters": {
    "lookback_days": 252,
    "include_confidence": true
  },
  "regime_analysis": {
    "regime": "BULL",
    "volatility": 0.025,
    "confidence": 0.85,
    "trend_strength": 0.7
  },
  "current_regime": "BULL",
  "volatility_level": "MEDIUM",
  "trend_strength": 0.7,
  "market_summary": "Stable bull market - favorable for growth investments",
  "confidence_metrics": {
    "regime_confidence": 0.85,
    "volatility_confidence": 0.7,
    "trend_confidence": 0.7
  }
}
```

### POST /api/v1/market/indicators
**Description**: Get technical indicators for market indices

**Request Body**:
```json
{
  "index_symbol": "NIFTY",
  "indicators": ["RSI", "MACD", "VIX"],
  "lookback_days": 100
}
```

### POST /api/v1/market/sentiment
**Description**: Get market sentiment analysis

**Request Body**:
```json
{
  "symbols": ["RELIANCE", "TCS"],
  "lookback_days": 7,
  "sources": ["news", "social"]
}
```

### POST /api/v1/market/analysis
**Description**: Get comprehensive market analysis

**Request Body**:
```json
{
  "lookback_days": 252,
  "include_sentiment": true,
  "include_technical": true
}
```

### GET /api/v1/market/overview
**Description**: Get quick market overview

**Response**:
```json
{
  "timestamp": "2026-03-11T10:30:00Z",
  "market_overview": {
    "current_regime": "BULL",
    "market_status": "STRONG_BULL",
    "volatility_level": "MEDIUM",
    "trend_strength": 0.7,
    "last_updated": "2026-03-11T10:30:00Z"
  },
  "key_metrics": {
    "regime_confidence": 0.85,
    "volatility_percentage": 2.5,
    "trend_score": 0.7
  },
  "trading_environment": {
    "risk_level": "MEDIUM",
    "opportunity_level": "HIGH",
    "recommended_strategy": "Growth and momentum"
  }
}
```

## Error Handling

The API uses standard HTTP status codes and returns error information in JSON format:

### 400 Bad Request
```json
{
  "detail": "Invalid parameter value: Core and satellite allocations must sum to 1.0"
}
```

### 404 Not Found
```json
{
  "error": "Endpoint not found",
  "message": "The requested endpoint /invalid was not found",
  "available_endpoints": ["/", "/health", "/docs", "..."]
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error",
  "message": "An unexpected error occurred. Please try again later.",
  "timestamp": "2026-03-11T10:30:00Z"
}
```

## Rate Limiting

Currently, no rate limiting is implemented. In production, consider implementing rate limiting based on your usage requirements.

## Caching

The API implements intelligent caching for performance:
- **Portfolio recommendations**: 5-minute cache
- **Market regime data**: 15-minute cache
- **Scan results**: Persistent until cleanup

## WebSocket Support

WebSocket endpoints for real-time updates are planned for future versions.

## SDK and Client Libraries

Client libraries for popular programming languages are planned:
- Python SDK
- JavaScript/TypeScript SDK
- Java SDK

## Examples

### Python Client Example

```python
import requests

# Get portfolio recommendations
response = requests.post(
    "http://localhost:8000/api/v1/portfolio/recommendations",
    json={
        "total_capital": 1000000,
        "core_allocation": 0.7,
        "satellite_allocation": 0.3,
        "risk_tolerance": "MEDIUM"
    }
)

recommendations = response.json()
print(f"Overall recommendation: {recommendations['overall_recommendation']['action']}")
```

### JavaScript Client Example

```javascript
// Get market overview
fetch('http://localhost:8000/api/v1/market/overview')
  .then(response => response.json())
  .then(data => {
    console.log('Market regime:', data.market_overview.current_regime);
    console.log('Recommended strategy:', data.trading_environment.recommended_strategy);
  });
```

### cURL Examples

```bash
# Get health status
curl -X GET "http://localhost:8000/health"

# Get trading opportunities
curl -X GET "http://localhost:8000/api/v1/scanner/opportunities?min_score=3.5&max_results=10"

# Start a stock scan
curl -X POST "http://localhost:8000/api/v1/scanner/scan" \
  -H "Content-Type: application/json" \
  -d '{"max_stocks": 50, "min_volume": 100000}'
```

## Development and Testing

### Running the API Server

```bash
# Method 1: Using the startup script
python run_api.py

# Method 2: Using uvicorn directly
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# Method 3: Running the main module
python api/main.py
```

### Testing the API

```bash
# Run the test suite
python test_api.py

# Access interactive documentation
# Open http://localhost:8000/docs in your browser
```

### API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Production Deployment

For production deployment, consider:

1. **Security**: Implement authentication and authorization
2. **Performance**: Use a production ASGI server like Gunicorn with Uvicorn workers
3. **Monitoring**: Add logging, metrics, and health checks
4. **Scaling**: Use load balancers and multiple instances
5. **Database**: Configure proper database connections
6. **Caching**: Implement Redis for distributed caching
7. **Rate Limiting**: Add rate limiting middleware
8. **HTTPS**: Use SSL/TLS certificates

### Production Configuration Example

```bash
# Using Gunicorn with Uvicorn workers
gunicorn api.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Support and Contributing

For issues, feature requests, or contributions:
1. Check the API documentation at `/docs`
2. Review the test suite in `test_api.py`
3. Enable debug logging for detailed error information
4. Ensure all dependencies are properly installed

The API is designed to be robust, scalable, and easy to use while providing comprehensive access to all AI Stock Analyzer capabilities.