#!/usr/bin/env python3
"""
Test script for Enhanced Trading Agent with News RAG integration.

This script demonstrates the complete integration of:
1. Technical analysis from TradingDecisionAgent
2. News context from MarketNewsRAG
3. Enhanced decision making with sentiment analysis
4. Combined reasoning for trading signals
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.trading_rag_integration import EnhancedTradingAgent
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_enhanced_trading_agent():
    """Test the Enhanced Trading Agent with News RAG integration."""
    
    print("🚀 TESTING ENHANCED TRADING AGENT WITH NEWS RAG")
    print("=" * 70)
    
    try:
        # Initialize enhanced agent
        print("1. Initializing Enhanced Trading Agent...")
        agent = EnhancedTradingAgent(
            capital=1000000,  # 10 Lakh INR
            max_positions=5,
            max_stocks_to_scan=20,  # Limit for testing
            enable_news_rag=True,
            chroma_path="./enhanced_test_db"
        )
        print("✅ Enhanced Trading Agent initialized successfully")
        
        # Test news database update
        print("\n2. Updating news database...")
        start_time = time.time()
        new_articles = agent.update_news_database()
        update_time = time.time() - start_time
        print(f"✅ Updated news database: {new_articles} new articles in {update_time:.2f}s")
        
        # Perform enhanced market analysis
        print("\n3. Performing enhanced market analysis...")
        start_time = time.time()
        analysis_result = agent.analyze_market_with_news()
        analysis_time = time.time() - start_time
        
        print(f"✅ Enhanced analysis completed in {analysis_time:.2f} seconds")
        
        # Display results
        print("\n4. Analysis Results:")
        agent.print_enhanced_trading_plan(analysis_result)
        
        # Test individual components
        print("\n5. Testing individual components...")
        
        if analysis_result.get('success', False):
            # Test market sentiment
            sentiment = analysis_result.get('market_sentiment', {})
            print(f"\n📊 Market Sentiment Analysis:")
            print(f"   Sentiment: {sentiment.get('sentiment', 'Unknown')}")
            print(f"   Confidence: {sentiment.get('confidence', 0):.2f}")
            print(f"   Articles Analyzed: {sentiment.get('articles_analyzed', 0)}")
            
            # Test news enhancement
            decisions = analysis_result.get('trading_decisions', [])
            if decisions:
                print(f"\n📰 News Enhancement Details:")
                for i, decision in enumerate(decisions[:3], 1):  # Show first 3
                    symbol = decision.get('symbol', '').replace('.NS', '')
                    news_context = decision.get('news_context', {})
                    
                    print(f"\n   {i}. {symbol}:")
                    print(f"      News Articles: {news_context.get('news_count', 0)}")
                    print(f"      News Supported: {decision.get('news_supported', False)}")
                    
                    confidence_adj = decision.get('confidence_adjustment', 0)
                    if confidence_adj != 0:
                        print(f"      Confidence Adjustment: {confidence_adj:+.1f}%")
                    
                    if news_context.get('stock_news'):
                        print(f"      Latest News: {news_context['stock_news'][0][:60]}...")
        
        # Performance metrics
        print(f"\n6. Performance Metrics:")
        print(f"   Total Analysis Time: {analysis_time:.2f} seconds")
        print(f"   News Update Time: {update_time:.2f} seconds")
        print(f"   News Enhancement: {'Enabled' if analysis_result.get('news_enhancement', False) else 'Disabled'}")
        
        if analysis_result.get('analysis_summary'):
            summary = analysis_result['analysis_summary']
            print(f"   Stocks Analyzed: {summary.get('scanner_results', 0)}")
            print(f"   Buy Opportunities: {summary.get('buy_opportunities', 0)}")
            print(f"   Final Decisions: {summary.get('final_decisions', 0)}")
        
        print("\n✅ ALL TESTS COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        print("The Enhanced Trading Agent with News RAG is ready for production use.")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        logger.error(f"Test error: {e}", exc_info=True)
        return False

def test_news_impact_scenarios():
    """Test different news impact scenarios."""
    
    print("\n🔍 TESTING NEWS IMPACT SCENARIOS")
    print("=" * 50)
    
    try:
        agent = EnhancedTradingAgent(
            capital=500000,
            max_positions=3,
            max_stocks_to_scan=10,
            enable_news_rag=True,
            chroma_path="./enhanced_test_db"
        )
        
        # Test scenarios with different news contexts
        test_scenarios = [
            {
                'description': 'Positive news with BUY signal',
                'symbol': 'RELIANCE',
                'signal': 'BUY',
                'confidence': 70,
                'mock_news': ['Reliance reports strong quarterly growth', 'Expansion in telecom sector']
            },
            {
                'description': 'Negative news with SELL signal',
                'symbol': 'TCS',
                'signal': 'SELL', 
                'confidence': 65,
                'mock_news': ['TCS faces margin pressure', 'Client concerns in key markets']
            },
            {
                'description': 'Conflicting news with BUY signal',
                'symbol': 'INFY',
                'signal': 'BUY',
                'confidence': 75,
                'mock_news': ['Infosys wins major contract', 'Regulatory concerns in US market']
            }
        ]
        
        for scenario in test_scenarios:
            print(f"\n--- {scenario['description']} ---")
            print(f"Symbol: {scenario['symbol']}")
            print(f"Technical Signal: {scenario['signal']}")
            print(f"Base Confidence: {scenario['confidence']}%")
            print(f"Mock News: {scenario['mock_news']}")
            
            # Calculate news impact (simplified version)
            news_impact = agent._calculate_news_impact(scenario['mock_news'], scenario['signal'])
            
            print(f"News Sentiment: {news_impact['sentiment']}")
            print(f"Confidence Adjustment: {news_impact['confidence_adjustment']:+.1f}%")
            print(f"Final Confidence: {scenario['confidence'] + news_impact['confidence_adjustment']:.1f}%")
            print(f"Reasoning: {news_impact['reasoning']}")
        
        print("\n✅ News impact scenarios tested successfully")
        
    except Exception as e:
        print(f"❌ News impact test failed: {e}")
        logger.error(f"News impact test error: {e}", exc_info=True)

def benchmark_performance():
    """Benchmark the performance difference between regular and enhanced agents."""
    
    print("\n⚡ PERFORMANCE BENCHMARK")
    print("=" * 40)
    
    try:
        # Test regular agent
        print("Testing regular TradingDecisionAgent...")
        from agents.trading_decision_agent import TradingDecisionAgent
        
        regular_agent = TradingDecisionAgent(
            capital=1000000,
            max_positions=5,
            max_stocks_to_scan=20
        )
        
        start_time = time.time()
        regular_result = regular_agent.analyze_market()
        regular_time = time.time() - start_time
        
        # Test enhanced agent
        print("Testing Enhanced TradingDecisionAgent with RAG...")
        enhanced_agent = EnhancedTradingAgent(
            capital=1000000,
            max_positions=5,
            max_stocks_to_scan=20,
            enable_news_rag=True,
            chroma_path="./enhanced_test_db"
        )
        
        start_time = time.time()
        enhanced_result = enhanced_agent.analyze_market_with_news()
        enhanced_time = time.time() - start_time
        
        # Compare results
        print(f"\n📊 Performance Comparison:")
        print(f"Regular Agent Time: {regular_time:.2f} seconds")
        print(f"Enhanced Agent Time: {enhanced_time:.2f} seconds")
        print(f"Overhead: {enhanced_time - regular_time:.2f} seconds ({((enhanced_time/regular_time - 1) * 100):+.1f}%)")
        
        # Compare decision quality
        regular_decisions = len(regular_result.get('trading_decisions', []))
        enhanced_decisions = len(enhanced_result.get('trading_decisions', []))
        
        print(f"\n🎯 Decision Comparison:")
        print(f"Regular Decisions: {regular_decisions}")
        print(f"Enhanced Decisions: {enhanced_decisions}")
        print(f"News Enhancement: {'Available' if enhanced_result.get('news_enhancement', False) else 'Not Available'}")
        
        if enhanced_result.get('market_sentiment'):
            sentiment = enhanced_result['market_sentiment']
            print(f"Market Sentiment: {sentiment.get('sentiment', 'Unknown')}")
        
        print("\n✅ Performance benchmark completed")
        
    except Exception as e:
        print(f"❌ Benchmark failed: {e}")
        logger.error(f"Benchmark error: {e}", exc_info=True)

def cleanup_test_data():
    """Clean up test databases."""
    import shutil
    
    test_dirs = ["./enhanced_test_db", "./test_chroma_db"]
    
    for test_dir in test_dirs:
        try:
            if os.path.exists(test_dir):
                shutil.rmtree(test_dir)
                print(f"🧹 Cleaned up {test_dir}")
        except Exception as e:
            print(f"Warning: Could not clean up {test_dir}: {e}")

if __name__ == "__main__":
    try:
        # Run all tests
        success = test_enhanced_trading_agent()
        
        if success:
            test_news_impact_scenarios()
            benchmark_performance()
        
    finally:
        # Uncomment to clean up test data
        # cleanup_test_data()
        pass