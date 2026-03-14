#!/usr/bin/env python3
"""
Stock Scanner API Usage Example

This example demonstrates how to use the Stock Scanner API endpoint
to get top stock recommendations with scores, signals, and prices.
"""

import requests
import json
from datetime import datetime

# API configuration
BASE_URL = "http://localhost:8000"
SCANNER_ENDPOINT = "/api/v1/scanner/top-stocks"

def get_top_stocks(limit=10):
    """Get top stocks from the scanner API."""
    
    print(f"🔍 Fetching top {limit} stocks from AI Stock Analyzer...")
    
    try:
        # Make API request
        url = f"{BASE_URL}{SCANNER_ENDPOINT}"
        response = requests.get(url, params={"limit": limit}, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"✅ Successfully retrieved {data['count']} stocks")
            print(f"📊 Analysis timestamp: {data['timestamp']}")
            
            return data
        else:
            print(f"❌ API request failed: {response.status_code}")
            print(f"Error: {response.text}")
            return None
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API server")
        print("Make sure the API server is running on http://localhost:8000")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def display_top_stocks(data):
    """Display top stocks in a formatted table."""
    
    if not data or not data.get('top_stocks'):
        print("No stock data to display")
        return
    
    stocks = data['top_stocks']
    summary = data.get('summary', {})
    
    print(f"\n📈 TOP STOCK OPPORTUNITIES")
    print("=" * 70)
    print(f"{'Rank':<6} {'Symbol':<12} {'Score':<8} {'Signal':<12} {'Price':<12}")
    print("-" * 70)
    
    for i, stock in enumerate(stocks, 1):
        print(
            f"{i:<6} "
            f"{stock['symbol']:<12} "
            f"{stock['score']:<8.1f} "
            f"{stock['signal']:<12} "
            f"₹{stock['price']:<11,.2f}"
        )
    
    print("-" * 70)
    print(f"Average Score: {summary.get('avg_score', 0):.1f}")
    print(f"Top Score: {summary.get('top_score', 0):.1f}")
    print(f"Buy Signals: {summary.get('buy_signals', 0)}")
    print(f"Strong Buy Signals: {summary.get('strong_buy_signals', 0)}")

def analyze_market_sentiment(data):
    """Analyze overall market sentiment from scanner results."""
    
    if not data or not data.get('top_stocks'):
        return
    
    stocks = data['top_stocks']
    summary = data.get('summary', {})
    
    total_stocks = len(stocks)
    buy_signals = summary.get('buy_signals', 0)
    strong_buy_signals = summary.get('strong_buy_signals', 0)
    
    buy_ratio = buy_signals / total_stocks if total_stocks > 0 else 0
    strong_buy_ratio = strong_buy_signals / total_stocks if total_stocks > 0 else 0
    
    print(f"\n🎯 MARKET SENTIMENT ANALYSIS")
    print("=" * 50)
    
    if buy_ratio > 0.7:
        sentiment = "VERY BULLISH"
        recommendation = "Aggressive positioning recommended"
    elif buy_ratio > 0.5:
        sentiment = "BULLISH"
        recommendation = "Moderate aggressive positioning"
    elif buy_ratio > 0.3:
        sentiment = "MIXED"
        recommendation = "Selective stock picking"
    else:
        sentiment = "BEARISH"
        recommendation = "Defensive positioning advised"
    
    print(f"Overall Sentiment: {sentiment}")
    print(f"Buy Signal Ratio: {buy_ratio:.1%}")
    print(f"Strong Buy Ratio: {strong_buy_ratio:.1%}")
    print(f"Recommendation: {recommendation}")
    
    # Score distribution analysis
    avg_score = summary.get('avg_score', 0)
    top_score = summary.get('top_score', 0)
    
    print(f"\n📊 Score Distribution:")
    print(f"Average Score: {avg_score:.1f}/100")
    print(f"Top Score: {top_score:.1f}/100")
    
    if avg_score > 70:
        print("🟢 High quality opportunities available")
    elif avg_score > 50:
        print("🟡 Moderate quality opportunities")
    else:
        print("🔴 Limited quality opportunities")

def get_trading_insights(data):
    """Provide trading insights based on scanner results."""
    
    if not data or not data.get('top_stocks'):
        return
    
    stocks = data['top_stocks']
    
    print(f"\n💡 TRADING INSIGHTS")
    print("=" * 50)
    
    # Analyze top performers
    strong_buy_stocks = [s for s in stocks if s['signal'] == 'STRONG_BUY']
    buy_stocks = [s for s in stocks if s['signal'] == 'BUY']
    
    if strong_buy_stocks:
        print(f"🚀 Strong Buy Opportunities ({len(strong_buy_stocks)}):")
        for stock in strong_buy_stocks[:3]:  # Top 3
            print(f"   • {stock['symbol']}: Score {stock['score']:.1f}, Price ₹{stock['price']:.2f}")
    
    if buy_stocks:
        print(f"📈 Buy Opportunities ({len(buy_stocks)}):")
        for stock in buy_stocks[:3]:  # Top 3
            print(f"   • {stock['symbol']}: Score {stock['score']:.1f}, Price ₹{stock['price']:.2f}")
    
    # Price range analysis
    prices = [s['price'] for s in stocks]
    if prices:
        min_price = min(prices)
        max_price = max(prices)
        avg_price = sum(prices) / len(prices)
        
        print(f"\n💰 Price Range Analysis:")
        print(f"   Lowest: ₹{min_price:.2f}")
        print(f"   Highest: ₹{max_price:.2f}")
        print(f"   Average: ₹{avg_price:.2f}")

def main():
    """Main function to demonstrate scanner API usage."""
    
    print("AI Stock Analyzer - Scanner API Example")
    print("=" * 60)
    
    # Get top 15 stocks
    data = get_top_stocks(limit=15)
    
    if data:
        # Display results
        display_top_stocks(data)
        
        # Analyze market sentiment
        analyze_market_sentiment(data)
        
        # Get trading insights
        get_trading_insights(data)
        
        print(f"\n✅ Scanner API example completed successfully!")
        print(f"📝 Use this data for further analysis and trading decisions.")
        
    else:
        print("❌ Failed to get scanner data. Please check the API server.")

if __name__ == "__main__":
    main()