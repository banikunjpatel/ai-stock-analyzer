#!/usr/bin/env python3
"""
Mock API Server for Frontend Testing

This simple HTTP server provides mock responses for testing the Streamlit frontend
when the main FastAPI server has compatibility issues.
"""

import json
import http.server
import socketserver
from urllib.parse import urlparse, parse_qs
from datetime import datetime

class MockAPIHandler(http.server.BaseHTTPRequestHandler):
    """Mock API request handler."""
    
    def do_GET(self):
        """Handle GET requests."""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            response = {
                "message": "AI Stock Analyzer API Running (Mock)",
                "version": "1.0.0",
                "status": "active"
            }
            self.wfile.write(json.dumps(response).encode())
            
        elif path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            response = {
                "status": "ok",
                "health": "healthy",
                "timestamp": datetime.now().isoformat()
            }
            self.wfile.write(json.dumps(response).encode())
            
        elif path == '/api/v1/market/regime':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            response = {
                "regime": "BULL",
                "confidence": 0.78,
                "volatility": 16.5,
                "timestamp": datetime.now().isoformat(),
                "additional_metrics": {
                    "trend_strength": 2.8,
                    "market_momentum": 1.5,
                    "volatility_percentile": 68,
                    "market_breadth": 0.75
                }
            }
            self.wfile.write(json.dumps(response).encode())
            
        elif path.startswith('/api/v1/scanner/top-stocks'):
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            
            # Parse query parameters
            query_params = parse_qs(parsed_path.query)
            limit = int(query_params.get('limit', [10])[0])
            
            # Mock stock data
            stocks = [
                {"symbol": "ASTRAL", "score": 92, "signal": "STRONG_BUY", "price": 1750.30},
                {"symbol": "ATGL", "score": 88, "signal": "STRONG_BUY", "price": 570.90},
                {"symbol": "AUROPHARMA", "score": 85, "signal": "BUY", "price": 1310.80},
                {"symbol": "ABB", "score": 82, "signal": "BUY", "price": 6290.00},
                {"symbol": "AKUMS", "score": 78, "signal": "BUY", "price": 510.25},
                {"symbol": "BALRAMCHIN", "score": 72, "signal": "HOLD", "price": 522.05},
                {"symbol": "ABSLAMC", "score": 68, "signal": "HOLD", "price": 1015.00},
                {"symbol": "BIOCON", "score": 65, "signal": "HOLD", "price": 398.35},
                {"symbol": "ANANDRATHI", "score": 62, "signal": "HOLD", "price": 3130.20},
                {"symbol": "BEL", "score": 58, "signal": "SELL", "price": 456.10}
            ]
            
            response = {
                "timestamp": datetime.now().isoformat(),
                "top_stocks": stocks[:limit],
                "count": limit,
                "summary": {
                    "avg_score": 75.0,
                    "top_score": 92,
                    "buy_signals": 5,
                    "strong_buy_signals": 2
                }
            }
            self.wfile.write(json.dumps(response).encode())
            
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {"error": "Endpoint not found"}
            self.wfile.write(json.dumps(response).encode())
    
    def do_POST(self):
        """Handle POST requests."""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == '/api/v1/portfolio/advice':
            # Read request body
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                request_data = json.loads(post_data.decode('utf-8'))
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
                self.send_header('Access-Control-Allow-Headers', 'Content-Type')
                self.end_headers()
                
                # Mock portfolio advice response
                response = {
                    "market_regime": {
                        "regime": "BULL",
                        "confidence": 0.78
                    },
                    "core_portfolio": [
                        {
                            "symbol": "TCS",
                            "allocation": 25.0,
                            "target_amount": 125000,
                            "rationale": "Strong IT fundamentals and consistent growth",
                            "expected_return": 15.0,
                            "risk_score": 25.0
                        },
                        {
                            "symbol": "RELIANCE",
                            "allocation": 20.0,
                            "target_amount": 100000,
                            "rationale": "Diversified conglomerate with energy transition",
                            "expected_return": 12.0,
                            "risk_score": 30.0
                        },
                        {
                            "symbol": "HDFC",
                            "allocation": 15.0,
                            "target_amount": 75000,
                            "rationale": "Leading private sector bank",
                            "expected_return": 14.0,
                            "risk_score": 35.0
                        }
                    ],
                    "satellite_portfolio": [
                        {
                            "symbol": "INFY",
                            "allocation": 15.0,
                            "target_amount": 75000,
                            "rationale": "Growth opportunity in digital transformation",
                            "expected_return": 18.0,
                            "risk_score": 40.0
                        },
                        {
                            "symbol": "WIPRO",
                            "allocation": 10.0,
                            "target_amount": 50000,
                            "rationale": "Momentum play in IT services",
                            "expected_return": 20.0,
                            "risk_score": 45.0
                        },
                        {
                            "symbol": "TECHM",
                            "allocation": 15.0,
                            "target_amount": 75000,
                            "rationale": "Breakout candidate with strong fundamentals",
                            "expected_return": 22.0,
                            "risk_score": 50.0
                        }
                    ],
                    "buy": [
                        {
                            "symbol": "ASIANPAINT",
                            "reason": "Strong fundamentals and growth prospects in paint sector"
                        },
                        {
                            "symbol": "NESTLEIND",
                            "reason": "Defensive quality stock with consistent performance"
                        }
                    ],
                    "hold": [
                        {
                            "symbol": "TCS",
                            "reason": "Maintain core position - stable performer"
                        },
                        {
                            "symbol": "RELIANCE",
                            "reason": "Hold for long-term energy transition benefits"
                        }
                    ],
                    "sell": [
                        {
                            "symbol": "YESBANK",
                            "reason": "Risk management - weak fundamentals and governance issues"
                        }
                    ],
                    "total_capital": request_data.get("capital", 500000),
                    "insights": "Bull market conditions favor growth-oriented allocation with 60% core and 40% satellite positioning for optimal risk-return balance."
                }
                
                self.wfile.write(json.dumps(response).encode())
                
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
                self.send_header('Access-Control-Allow-Headers', 'Content-Type')
                self.end_headers()
                response = {"error": f"Portfolio advice error: {str(e)}"}
                self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {"error": "Endpoint not found"}
            self.wfile.write(json.dumps(response).encode())
    
    def do_OPTIONS(self):
        """Handle OPTIONS requests for CORS."""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def log_message(self, format, *args):
        """Override to reduce log noise."""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}")

def main():
    """Start the mock API server."""
    PORT = 8000
    
    print("=" * 60)
    print("AI Stock Analyzer - Mock API Server")
    print("=" * 60)
    print(f"🚀 Starting mock API server on port {PORT}...")
    print(f"📡 Server URL: http://localhost:{PORT}")
    print(f"🔗 Health check: http://localhost:{PORT}/health")
    print(f"📊 Market regime: http://localhost:{PORT}/api/v1/market/regime")
    print(f"📈 Stock scanner: http://localhost:{PORT}/api/v1/scanner/top-stocks")
    print(f"💼 Portfolio advice: POST http://localhost:{PORT}/api/v1/portfolio/advice")
    print()
    print("💡 This mock server provides sample data for frontend testing")
    print("⏹️  Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        with socketserver.TCPServer(("", PORT), MockAPIHandler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print(f"\n🛑 Mock API server stopped")

if __name__ == "__main__":
    main()