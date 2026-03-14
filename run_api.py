#!/usr/bin/env python3
"""
Startup script for AI Stock Analyzer FastAPI backend.

This script starts the FastAPI server with proper configuration.
"""

import sys
import os
from pathlib import Path
import uvicorn
import logging

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def main():
    """Start the FastAPI server."""
    print("🚀 Starting AI Stock Analyzer API Server...")
    print("=" * 50)
    
    # Configuration
    host = "0.0.0.0"
    port = 8000
    reload = True  # Set to False in production
    log_level = "info"
    
    print(f"Host: {host}")
    print(f"Port: {port}")
    print(f"Reload: {reload}")
    print(f"Log Level: {log_level}")
    print()
    
    print("API Documentation will be available at:")
    print(f"  • Swagger UI: http://localhost:{port}/docs")
    print(f"  • ReDoc: http://localhost:{port}/redoc")
    print()
    
    print("API Endpoints:")
    print(f"  • Root: http://localhost:{port}/")
    print(f"  • Health: http://localhost:{port}/health")
    print(f"  • Portfolio: http://localhost:{port}/api/v1/portfolio/")
    print(f"  • Scanner: http://localhost:{port}/api/v1/scanner/")
    print(f"  • Market: http://localhost:{port}/api/v1/market/")
    print()
    
    print("Starting server...")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    try:
        # Start the server
        uvicorn.run(
            "api.main:app",
            host=host,
            port=port,
            reload=reload,
            log_level=log_level,
            access_log=True
        )
    
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    
    except Exception as e:
        print(f"\n❌ Server failed to start: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()