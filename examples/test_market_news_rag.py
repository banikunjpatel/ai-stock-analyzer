#!/usr/bin/env python3
"""
Test script for Market News RAG module.

This script demonstrates:
1. Fetching news from RSS feeds
2. Storing news in vector database
3. Retrieving stock-specific news
4. Generating combined technical + news explanations
5. Market sentiment analysis
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.market_news_rag import MarketNewsRAG
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_news_rag_system():
    """Test the complete News RAG system."""
    
    print("🚀 TESTING MARKET NEWS RAG SYSTEM")
    print("=" * 60)
    
    try:
        # Initialize RAG system
        print("1. Initializing Market News RAG...")
        rag = MarketNewsRAG(
            chroma_path="./test_chroma_db",
            max_articles_per_source=20  # Limit for testing
        )
        print("✅ RAG system initialized successfully")
        
        # Update news database
        print("\n2. Fetching latest news from RSS feeds...")
        start_time = time.time()
        new_articles = rag.update_news_database()
        fetch_time = time.time() - start_time
        
        print(f"✅ Fetched and stored {new_articles} new articles in {fetch_time:.2f} seconds")
        
        if new_articles == 0:
            print("⚠️  No new articles found. This might be due to:")
            print("   - Articles already exist in database")
            print("   - RSS feeds are temporarily unavailable")
            print("   - Network connectivity issues")
        
        # Test stock-specific news retrieval
        print("\n3. Testing stock-specific news retrieval...")
        test_symbols = ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK']
        
        for symbol in test_symbols:
            print(f"\n--- News for {symbol} ---")
            news_items = rag.get_stock_news(symbol, max_results=3)
            
            if news_items:
                for i, news in enumerate(news_items, 1):
                    print(f"{i}. {news[:100]}...")
            else:
                print(f"No specific news found for {symbol}")
        
        # Test combined technical + news reasoning
        print("\n4. Testing combined technical + news explanations...")
        
        test_cases = [
            {
                'symbol': 'RELIANCE',
                'technical_signal': 'Resistance breakout detected with 2.5x volume surge'
            },
            {
                'symbol': 'TCS', 
                'technical_signal': 'MACD bullish crossover with RSI above 60'
            },
            {
                'symbol': 'INFY',
                'technical_signal': 'Support breakdown with high selling pressure'
            }
        ]
        
        for case in test_cases:
            print(f"\n--- Combined Analysis for {case['symbol']} ---")
            reason = rag.generate_reason(case['symbol'], case['technical_signal'])
            
            print(f"Symbol: {reason['symbol']}")
            print(f"Technical Signal: {reason['technical_reason']}")
            print(f"News Summary: {reason['news_summary'][:150]}...")
            print(f"Combined Reason: {reason['combined_reason'][:200]}...")
            print(f"News Articles Found: {reason['news_count']}")
        
        # Test market sentiment analysis
        print("\n5. Testing market sentiment analysis...")
        sentiment = rag.get_market_sentiment()
        
        print(f"Market Sentiment: {sentiment['sentiment']}")
        print(f"Confidence: {sentiment['confidence']:.2f}")
        print(f"Positive Signals: {sentiment.get('positive_signals', 0)}")
        print(f"Negative Signals: {sentiment.get('negative_signals', 0)}")
        print(f"Articles Analyzed: {sentiment.get('articles_analyzed', 0)}")
        print(f"Summary: {sentiment['summary']}")
        
        # Test database statistics
        print("\n6. Database Statistics...")
        try:
            collection_count = rag.collection.count()
            print(f"Total articles in database: {collection_count}")
        except Exception as e:
            print(f"Could not get collection count: {e}")
        
        print("\n✅ ALL TESTS COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("The Market News RAG system is ready for integration with trading agents.")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        logger.error(f"Test error: {e}", exc_info=True)

def test_integration_example():
    """Example of how to integrate RAG with trading decisions."""
    
    print("\n🔗 INTEGRATION EXAMPLE")
    print("=" * 40)
    
    # Simulate trading decision with RAG enhancement
    rag = MarketNewsRAG(chroma_path="./test_chroma_db")
    
    # Example trading signal
    trading_decision = {
        'symbol': 'RELIANCE',
        'signal': 'STRONG_BUY',
        'confidence': 85.0,
        'technical_reason': 'Breakout above resistance with volume confirmation',
        'entry_price': 2450.0,
        'stop_loss': 2380.0
    }
    
    # Enhance with news context
    enhanced_reason = rag.generate_reason(
        trading_decision['symbol'], 
        trading_decision['technical_reason']
    )
    
    # Create enhanced trading decision
    enhanced_decision = {
        **trading_decision,
        'news_context': enhanced_reason['news_summary'],
        'combined_reasoning': enhanced_reason['combined_reason'],
        'news_support': enhanced_reason['news_count'] > 0
    }
    
    print("Original Decision:")
    print(f"  Symbol: {trading_decision['symbol']}")
    print(f"  Signal: {trading_decision['signal']}")
    print(f"  Reason: {trading_decision['technical_reason']}")
    
    print("\nEnhanced Decision:")
    print(f"  Symbol: {enhanced_decision['symbol']}")
    print(f"  Signal: {enhanced_decision['signal']}")
    print(f"  Technical: {enhanced_decision['technical_reason']}")
    print(f"  News Context: {enhanced_decision['news_context'][:100]}...")
    print(f"  Combined: {enhanced_decision['combined_reasoning'][:150]}...")
    print(f"  News Support: {'Yes' if enhanced_decision['news_support'] else 'No'}")

def cleanup_test_data():
    """Clean up test database."""
    import shutil
    
    try:
        if os.path.exists("./test_chroma_db"):
            shutil.rmtree("./test_chroma_db")
            print("🧹 Test database cleaned up")
    except Exception as e:
        print(f"Warning: Could not clean up test database: {e}")

if __name__ == "__main__":
    try:
        test_news_rag_system()
        test_integration_example()
    finally:
        # Uncomment to clean up test data
        # cleanup_test_data()
        pass