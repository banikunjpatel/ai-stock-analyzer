#!/usr/bin/env python3
"""
Streamlit Frontend Launcher for AI Stock Analyzer

This script launches the Streamlit frontend application.
"""

import subprocess
import sys
from pathlib import Path

def main():
    """Launch the Streamlit frontend."""
    
    print("🚀 Starting AI Stock Portfolio Advisor Frontend...")
    print("=" * 60)
    
    # Get the frontend directory
    frontend_dir = Path(__file__).parent / "frontend"
    app_file = frontend_dir / "app.py"
    
    if not app_file.exists():
        print(f"❌ Frontend app not found: {app_file}")
        sys.exit(1)
    
    print(f"📁 Frontend directory: {frontend_dir}")
    print(f"📄 App file: {app_file}")
    print()
    
    # Launch Streamlit
    try:
        print("🌐 Launching Streamlit application...")
        print("📱 The app will open in your default web browser")
        print("🔗 URL: http://localhost:8501")
        print()
        print("💡 Make sure the API server is running on http://localhost:8000")
        print("   Use: python -m uvicorn api.main:app --reload")
        print()
        print("⏹️  Press Ctrl+C to stop the frontend")
        print("=" * 60)
        
        # Run streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            str(app_file),
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
        
    except KeyboardInterrupt:
        print("\n🛑 Frontend stopped by user")
    except Exception as e:
        print(f"❌ Error launching frontend: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()