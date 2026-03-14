#!/usr/bin/env python3
"""
Simple demonstration of the Market News RAG system.

This script shows basic usage of the RAG system for:
1. Fetching financial news
2. Getting stock-specific news
3. Generating enhanced trading explanations
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.market_news_rag import MarketNewsRAG

def simple_rag_demo():
    """Simple demonstration of RAG functionality."""
    
    print("📰 SIMPLE MARKET NEWS RAG DEMO")
    print("=" * 50)
    
    # Initialize RAG system
    print("Initializing RAG system...")
    rag = MarketNewsRAG(chroma_path="./simple_demo_db")
    
    # Update news database
    print("\nFetching latest financial news...")
    new_articles = rag.update_news_database()
    print(f"Added {new_articles} new articles to database")
    
    # Test stock news retrieval
    test_symbols = ['RELIANCE', 'TCS', 'INFY']
    
    for symbol in test_symbols:
        print(f"\n--- Latest news for {symbol} ---")
        news = rag.get_stock_news(symbol, max_results=2)
        
        if news:
            for i, item in enumerate(news, 1):
                print(f"{i}. {item}")
        else:
            print("No specific news found")
    
    # Generate enhanced trading explanation
    print("\n--- Enhanced Trading Explanation ---")
    technical_signal = "Strong breakout above resistance with high volume"
    explanation = rag.generate_reason('RELIANCE', technical_signal)
    
    print(f"Symbol: {explanation['symbol']}")
    print(f"Technical Analysis: {explanation['technical_reason']}")
    print(f"News Context: {explanation['news_summary']}")
    print(f"Combined Explanation: {explanation['combined_reason']}")
    
    # Market sentiment
    print("\n--- Market Sentiment ---")
    sentiment = rag.get_market_sentiment()
    print(f"Overall Sentiment: {sentiment['sentiment']}")
    print(f"Confidence: {sentiment['confidence']:.2f}")
    print(f"Summary: {sentiment['summary']}")
    
    print("\n✅ Demo completed successfully!")

if __name__ == "__main__":
    try:
        simple_rag_demo()
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()