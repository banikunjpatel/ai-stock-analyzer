#!/usr/bin/env python3
"""
Trading RAG Integration Module

This module integrates the Market News RAG system with the Trading Decision Agent
to provide enhanced trading decisions with news context and explanations.

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.market_news_rag import MarketNewsRAG
from agents.trading_decision_agent import TradingDecisionAgent

logger = logging.getLogger(__name__)

class EnhancedTradingAgent:
    """
    Enhanced Trading Decision Agent with News RAG integration.
    
    This class wraps the original TradingDecisionAgent and adds:
    - News context for trading decisions
    - Market sentiment analysis
    - Enhanced reasoning with fundamental news
    - Risk assessment based on news sentiment
    """
    
    def __init__(self, 
                 capital: float = 500000,
                 max_positions: int = 5,
                 max_stocks_to_scan: int = None,
                 enable_news_rag: bool = True,
                 chroma_path: str = "./market_news_db"):
        """
        Initialize Enhanced Trading Agent with RAG integration.
        
        Args:
            capital: Available trading capital
            max_positions: Maximum number of positions
            max_stocks_to_scan: Maximum stocks to analyze (None = all)
            enable_news_rag: Whether to enable news RAG system
            chroma_path: Path to ChromaDB for news storage
        """
        
        # Initialize base trading agent
        self.trading_agent = TradingDecisionAgent(
            capital=capital,
            max_positions=max_positions,
            max_stocks_to_scan=max_stocks_to_scan
        )
        
        # Initialize RAG system if enabled
        self.enable_news_rag = enable_news_rag
        self.news_rag = None
        
        if enable_news_rag:
            try:
                logger.info("Initializing News RAG system...")
                self.news_rag = MarketNewsRAG(chroma_path=chroma_path)
                logger.info("News RAG system initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize News RAG: {e}")
                self.enable_news_rag = False
        
        logger.info(f"EnhancedTradingAgent initialized (RAG: {'Enabled' if self.enable_news_rag else 'Disabled'})")
    
    def update_news_database(self) -> int:
        """
        Update the news database with latest articles.
        
        Returns:
            Number of new articles added
        """
        if not self.enable_news_rag or not self.news_rag:
            logger.warning("News RAG system not available")
            return 0
        
        try:
            return self.news_rag.update_news_database()
        except Exception as e:
            logger.error(f"Error updating news database: {e}")
            return 0
    
    def analyze_market_with_news(self) -> Dict[str, Any]:
        """
        Perform comprehensive market analysis with news integration.
        
        Returns:
            Enhanced analysis results with news context
        """
        logger.info("Starting enhanced market analysis with news integration...")
        
        # Get base technical analysis
        base_analysis = self.trading_agent.analyze_market()
        
        if not base_analysis.get('success', False):
            logger.error("Base technical analysis failed")
            return base_analysis
        
        # Enhance with news if RAG is available
        if self.enable_news_rag and self.news_rag:
            try:
                # Update news database
                logger.info("Updating news database...")
                new_articles = self.update_news_database()
                logger.info(f"Added {new_articles} new articles")
                
                # Get market sentiment
                market_sentiment = self.news_rag.get_market_sentiment()
                
                # Enhance trading decisions with news context
                enhanced_decisions = []
                
                for decision in base_analysis.get('trading_decisions', []):
                    enhanced_decision = self._enhance_trading_decision(decision)
                    enhanced_decisions.append(enhanced_decision)
                
                # Add news context to analysis
                base_analysis.update({
                    'trading_decisions': enhanced_decisions,
                    'market_sentiment': market_sentiment,
                    'news_articles_processed': new_articles,
                    'news_enhancement': True,
                    'enhanced_timestamp': datetime.now().isoformat()
                })
                
                logger.info("Market analysis enhanced with news context")
                
            except Exception as e:
                logger.error(f"Error enhancing analysis with news: {e}")
                base_analysis['news_enhancement'] = False
                base_analysis['news_error'] = str(e)
        
        else:
            base_analysis['news_enhancement'] = False
            base_analysis['news_error'] = "News RAG system not available"
        
        return base_analysis
    
    def _enhance_trading_decision(self, decision: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhance a single trading decision with news context.
        
        Args:
            decision: Original trading decision
            
        Returns:
            Enhanced trading decision with news context
        """
        try:
            symbol = decision.get('symbol', '').replace('.NS', '')
            
            # Get technical reason from existing decision
            technical_reasons = decision.get('reason', [])
            technical_signal = '; '.join(technical_reasons) if technical_reasons else "Technical analysis signal"
            
            # Generate enhanced reasoning with news
            enhanced_reason = self.news_rag.generate_reason(symbol, technical_signal)
            
            # Get stock-specific news
            stock_news = self.news_rag.get_stock_news(symbol, max_results=3)
            
            # Calculate news sentiment impact
            news_impact = self._calculate_news_impact(stock_news, decision.get('signal', 'HOLD'))
            
            # Create enhanced decision
            enhanced_decision = decision.copy()
            enhanced_decision.update({
                'news_context': {
                    'summary': enhanced_reason['news_summary'],
                    'combined_reasoning': enhanced_reason['combined_reason'],
                    'news_count': enhanced_reason['news_count'],
                    'news_impact': news_impact,
                    'stock_news': stock_news[:2]  # Top 2 news items
                },
                'enhanced_reason': enhanced_reason['combined_reason'],
                'confidence_adjustment': news_impact.get('confidence_adjustment', 0),
                'news_supported': enhanced_reason['news_count'] > 0
            })
            
            # Adjust confidence based on news sentiment
            original_confidence = decision.get('confidence', 50)
            adjusted_confidence = original_confidence + news_impact.get('confidence_adjustment', 0)
            enhanced_decision['adjusted_confidence'] = max(0, min(100, adjusted_confidence))
            
            return enhanced_decision
            
        except Exception as e:
            logger.error(f"Error enhancing decision for {decision.get('symbol', 'unknown')}: {e}")
            # Return original decision if enhancement fails
            decision['news_enhancement_error'] = str(e)
            return decision
    
    def _calculate_news_impact(self, news_items: List[str], signal: str) -> Dict[str, Any]:
        """
        Calculate the impact of news on trading decision confidence.
        
        Args:
            news_items: List of news headlines/summaries
            signal: Trading signal (BUY, SELL, HOLD)
            
        Returns:
            Dictionary with news impact analysis
        """
        if not news_items:
            return {
                'sentiment': 'NEUTRAL',
                'confidence_adjustment': 0,
                'reasoning': 'No news available'
            }
        
        # Simple sentiment analysis based on keywords
        positive_keywords = ['growth', 'profit', 'expansion', 'bullish', 'positive', 'gain', 'rise', 'strong']
        negative_keywords = ['loss', 'decline', 'bearish', 'negative', 'fall', 'weak', 'concern', 'risk']
        
        positive_score = 0
        negative_score = 0
        
        for news in news_items:
            news_lower = news.lower()
            positive_score += sum(1 for word in positive_keywords if word in news_lower)
            negative_score += sum(1 for word in negative_keywords if word in news_lower)
        
        # Determine sentiment
        if positive_score > negative_score:
            sentiment = 'POSITIVE'
            confidence_adjustment = min(10, positive_score * 2)  # Max +10 points
        elif negative_score > positive_score:
            sentiment = 'NEGATIVE'
            confidence_adjustment = -min(10, negative_score * 2)  # Max -10 points
        else:
            sentiment = 'NEUTRAL'
            confidence_adjustment = 0
        
        # Adjust based on signal alignment
        if signal in ['BUY', 'STRONG_BUY'] and sentiment == 'NEGATIVE':
            confidence_adjustment -= 5  # Penalize conflicting signals
        elif signal in ['SELL', 'STRONG_SELL'] and sentiment == 'POSITIVE':
            confidence_adjustment -= 5  # Penalize conflicting signals
        elif signal in ['BUY', 'STRONG_BUY'] and sentiment == 'POSITIVE':
            confidence_adjustment += 3  # Boost aligned signals
        elif signal in ['SELL', 'STRONG_SELL'] and sentiment == 'NEGATIVE':
            confidence_adjustment += 3  # Boost aligned signals
        
        return {
            'sentiment': sentiment,
            'confidence_adjustment': confidence_adjustment,
            'positive_signals': positive_score,
            'negative_signals': negative_score,
            'reasoning': f"News sentiment is {sentiment.lower()} with {len(news_items)} articles analyzed"
        }
    
    def print_enhanced_trading_plan(self, analysis_result: Dict[str, Any]):
        """
        Print enhanced trading plan with news context.
        
        Args:
            analysis_result: Result from analyze_market_with_news()
        """
        if not analysis_result.get('success', False):
            print(f"❌ Analysis failed: {analysis_result.get('error', 'Unknown error')}")
            return
        
        print("\n🚀 ENHANCED AI TRADING ANALYSIS WITH NEWS")
        print("=" * 70)
        
        # Market regime and sentiment
        regime = analysis_result.get('regime', {})
        sentiment = analysis_result.get('market_sentiment', {})
        
        print(f"📊 Market Regime: {regime.get('regime', 'Unknown')} (Confidence: {regime.get('confidence', 0):.1%})")
        print(f"📰 Market Sentiment: {sentiment.get('sentiment', 'Unknown')} (Confidence: {sentiment.get('confidence', 0):.2f})")
        
        if analysis_result.get('news_enhancement', False):
            print(f"📈 News Articles Processed: {analysis_result.get('news_articles_processed', 0)}")
        
        # Trading decisions
        decisions = analysis_result.get('trading_decisions', [])
        
        if not decisions:
            print("\n💼 No trading opportunities found in current market conditions")
            if sentiment.get('sentiment') == 'NEGATIVE':
                print("🔍 Negative market sentiment may be limiting opportunities")
            return
        
        print(f"\n🎯 TRADING RECOMMENDATIONS ({len(decisions)} positions)")
        print("-" * 70)
        
        for i, decision in enumerate(decisions, 1):
            symbol = decision.get('symbol', '').replace('.NS', '')
            signal = decision.get('signal', 'HOLD')
            confidence = decision.get('confidence', 0)
            adjusted_confidence = decision.get('adjusted_confidence', confidence)
            
            print(f"\n{i}. {symbol} - {signal}")
            print(f"   Original Confidence: {confidence:.1f}%")
            
            if 'adjusted_confidence' in decision:
                adjustment = adjusted_confidence - confidence
                print(f"   Adjusted Confidence: {adjusted_confidence:.1f}% ({adjustment:+.1f}%)")
            
            print(f"   Entry: ₹{decision.get('entry', 0):.2f}")
            print(f"   Stop Loss: ₹{decision.get('stop_loss', 0):.2f}")
            print(f"   Shares: {decision.get('shares', 0)}")
            print(f"   Capital: ₹{decision.get('capital_required', 0):,.0f}")
            
            # News context
            news_context = decision.get('news_context', {})
            if news_context:
                print(f"   📰 News Support: {'Yes' if decision.get('news_supported', False) else 'No'}")
                print(f"   📊 News Impact: {news_context.get('news_impact', {}).get('sentiment', 'N/A')}")
                
                if news_context.get('stock_news'):
                    print("   📋 Recent News:")
                    for j, news in enumerate(news_context['stock_news'], 1):
                        print(f"      {j}. {news[:80]}...")
            
            # Enhanced reasoning
            if decision.get('enhanced_reason'):
                print(f"   💡 Analysis: {decision['enhanced_reason'][:120]}...")
        
        # Portfolio summary
        portfolio = analysis_result.get('portfolio_summary', {})
        if portfolio:
            print(f"\n💼 PORTFOLIO SUMMARY")
            print(f"   Total Positions: {portfolio.get('total_positions', 0)}")
            print(f"   Capital Allocated: ₹{portfolio.get('total_capital_allocated', 0):,.0f}")
            print(f"   Portfolio Risk: {portfolio.get('portfolio_risk_percent', 0):.2f}%")
        
        print("\n" + "=" * 70)

def main():
    """Example usage of Enhanced Trading Agent with RAG."""
    
    # Initialize enhanced agent
    agent = EnhancedTradingAgent(
        capital=1000000,  # 10 Lakh INR
        max_positions=5,
        max_stocks_to_scan=50,  # Limit for demo
        enable_news_rag=True
    )
    
    # Perform enhanced analysis
    print("Running enhanced market analysis with news integration...")
    result = agent.analyze_market_with_news()
    
    # Print results
    agent.print_enhanced_trading_plan(result)

if __name__ == "__main__":
    main()