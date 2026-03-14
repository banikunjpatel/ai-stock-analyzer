#!/usr/bin/env python3
"""
Market News RAG Module for AI Stock Analyzer

This module provides contextual explanations for trading signals by:
1. Fetching latest financial news from multiple RSS feeds
2. Extracting news related to specific stock symbols
3. Using embeddings to store and retrieve relevant news chunks
4. Generating combined technical + news-based explanations

Author: AI Stock Analyzer
Date: 2026-03-11
"""

import logging
import requests
import feedparser
import re
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
import chromadb
from chromadb.config import Settings
import openai
from sentence_transformers import SentenceTransformer
import numpy as np
from dataclasses import dataclass
import time
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class NewsArticle:
    """Data class for news articles."""
    title: str
    summary: str
    url: str
    published: datetime
    source: str
    symbol: Optional[str] = None
    sentiment: Optional[str] = None
    relevance_score: Optional[float] = None

class MarketNewsRAG:
    """
    Market News RAG system for providing contextual explanations for trading signals.
    
    Features:
    - Fetches news from multiple financial RSS feeds
    - Extracts symbol-specific news using keyword matching
    - Stores news chunks in ChromaDB vector database
    - Generates combined technical + news explanations
    """
    
    def __init__(self, 
                 chroma_path: str = "./chroma_db",
                 embedding_model: str = "all-MiniLM-L6-v2",
                 max_articles_per_source: int = 50):
        """
        Initialize the Market News RAG system.
        
        Args:
            chroma_path: Path to ChromaDB storage
            embedding_model: Sentence transformer model name
            max_articles_per_source: Maximum articles to fetch per RSS source
        """
        self.chroma_path = chroma_path
        self.max_articles_per_source = max_articles_per_source
        
        # Initialize embedding model
        logger.info(f"Loading embedding model: {embedding_model}")
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # Initialize ChromaDB
        self._init_chroma_db()
        
        # RSS Feed sources
        self.rss_sources = {
            "moneycontrol": "https://www.moneycontrol.com/rss/business.xml",
            "economic_times": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
            "reuters_business": "https://feeds.reuters.com/reuters/businessNews",
            "yahoo_finance": "https://feeds.finance.yahoo.com/rss/2.0/headline",
            "business_standard": "https://www.business-standard.com/rss/markets-106.rss",
            "livemint": "https://www.livemint.com/rss/markets"
        }
        
        # Stock symbol patterns for Indian markets
        self.symbol_patterns = {
            'NSE': r'\b([A-Z]{2,10})\.NS\b|\b([A-Z]{2,10})\s+(?:stock|shares|equity)\b',
            'BSE': r'\b([A-Z]{2,10})\.BO\b',
            'GENERAL': r'\b(RELIANCE|TCS|INFY|HDFCBANK|ICICIBANK|BHARTIARTL|ITC|SBIN|LT|HINDUNILVR)\b'
        }
        
        logger.info("MarketNewsRAG initialized successfully")
    
    def _init_chroma_db(self):
        """Initialize ChromaDB client and collection."""
        try:
            self.chroma_client = chromadb.PersistentClient(path=self.chroma_path)
            
            # Create or get collection
            self.collection = self.chroma_client.get_or_create_collection(
                name="market_news",
                metadata={"description": "Financial news articles for stock analysis"}
            )
            
            logger.info(f"ChromaDB initialized at {self.chroma_path}")
            
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise
    
    def fetch_rss_news(self, source_name: str, rss_url: str) -> List[NewsArticle]:
        """
        Fetch news articles from RSS feed.
        
        Args:
            source_name: Name of the news source
            rss_url: RSS feed URL
            
        Returns:
            List of NewsArticle objects
        """
        articles = []
        
        try:
            logger.info(f"Fetching news from {source_name}...")
            
            # Set headers to mimic browser request
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(rss_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Parse RSS feed
            feed = feedparser.parse(response.content)
            
            for entry in feed.entries[:self.max_articles_per_source]:
                try:
                    # Parse publication date
                    published = datetime.now()
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        published = datetime(*entry.published_parsed[:6])
                    elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                        published = datetime(*entry.updated_parsed[:6])
                    
                    # Extract summary
                    summary = ""
                    if hasattr(entry, 'summary'):
                        summary = entry.summary
                    elif hasattr(entry, 'description'):
                        summary = entry.description
                    
                    # Clean HTML tags from summary
                    summary = re.sub(r'<[^>]+>', '', summary).strip()
                    
                    article = NewsArticle(
                        title=entry.title,
                        summary=summary,
                        url=entry.link,
                        published=published,
                        source=source_name
                    )
                    
                    articles.append(article)
                    
                except Exception as e:
                    logger.warning(f"Error parsing article from {source_name}: {e}")
                    continue
            
            logger.info(f"Fetched {len(articles)} articles from {source_name}")
            
        except Exception as e:
            logger.error(f"Failed to fetch RSS from {source_name}: {e}")
        
        return articles
    
    def extract_stock_symbols(self, text: str) -> List[str]:
        """
        Extract stock symbols from text using pattern matching.
        
        Args:
            text: Text to search for stock symbols
            
        Returns:
            List of detected stock symbols
        """
        symbols = set()
        text_upper = text.upper()
        
        # Check each pattern type
        for pattern_type, pattern in self.symbol_patterns.items():
            matches = re.findall(pattern, text_upper)
            
            if pattern_type == 'NSE':
                # Handle tuple matches from NSE pattern
                for match in matches:
                    if isinstance(match, tuple):
                        for group in match:
                            if group:
                                symbols.add(group)
                    else:
                        symbols.add(match)
            else:
                symbols.update(matches)
        
        return list(symbols)
    
    def calculate_relevance_score(self, article: NewsArticle, symbol: str) -> float:
        """
        Calculate relevance score of article to a specific stock symbol.
        
        Args:
            article: NewsArticle object
            symbol: Stock symbol to check relevance for
            
        Returns:
            Relevance score between 0 and 1
        """
        score = 0.0
        symbol_upper = symbol.upper()
        
        # Check title (higher weight)
        if symbol_upper in article.title.upper():
            score += 0.6
        
        # Check summary (medium weight)
        if symbol_upper in article.summary.upper():
            score += 0.3
        
        # Check for company name variations (lower weight)
        company_names = {
            'RELIANCE': ['RELIANCE', 'RIL'],
            'TCS': ['TCS', 'TATA CONSULTANCY'],
            'INFY': ['INFOSYS', 'INFY'],
            'HDFCBANK': ['HDFC BANK', 'HDFC'],
            'ICICIBANK': ['ICICI BANK', 'ICICI']
        }
        
        if symbol_upper in company_names:
            for name in company_names[symbol_upper]:
                if name in article.title.upper() or name in article.summary.upper():
                    score += 0.2
                    break
        
        # Recency bonus (articles from last 24 hours get bonus)
        hours_old = (datetime.now() - article.published).total_seconds() / 3600
        if hours_old < 24:
            score += 0.1 * (1 - hours_old / 24)
        
        return min(score, 1.0)
    
    def update_news_database(self) -> int:
        """
        Fetch latest news from all sources and update vector database.
        
        Returns:
            Number of new articles added
        """
        all_articles = []
        
        # Fetch from all RSS sources
        for source_name, rss_url in self.rss_sources.items():
            articles = self.fetch_rss_news(source_name, rss_url)
            all_articles.extend(articles)
        
        if not all_articles:
            logger.warning("No articles fetched from any source")
            return 0
        
        # Process and store articles
        new_articles_count = 0
        
        for article in all_articles:
            try:
                # Create unique ID for article
                article_id = hashlib.md5(
                    f"{article.url}_{article.title}".encode()
                ).hexdigest()
                
                # Check if article already exists
                existing = self.collection.get(ids=[article_id])
                if existing['ids']:
                    continue
                
                # Extract symbols from article
                symbols = self.extract_stock_symbols(f"{article.title} {article.summary}")
                
                # Create embedding for article content
                content = f"{article.title} {article.summary}"
                embedding = self.embedding_model.encode(content).tolist()
                
                # Store in ChromaDB
                metadata = {
                    "title": article.title,
                    "url": article.url,
                    "source": article.source,
                    "published": article.published.isoformat(),
                    "symbols": ",".join(symbols) if symbols else "",
                    "content_length": len(content)
                }
                
                self.collection.add(
                    ids=[article_id],
                    embeddings=[embedding],
                    documents=[content],
                    metadatas=[metadata]
                )
                
                new_articles_count += 1
                
            except Exception as e:
                logger.error(f"Error storing article: {e}")
                continue
        
        logger.info(f"Added {new_articles_count} new articles to database")
        return new_articles_count
    
    def get_stock_news(self, symbol: str, max_results: int = 5) -> List[str]:
        """
        Get relevant news for a specific stock symbol.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE', 'TCS')
            max_results: Maximum number of news items to return
            
        Returns:
            List of relevant news summaries
        """
        try:
            # Create query embedding
            query = f"{symbol} stock India news financial market"
            query_embedding = self.embedding_model.encode(query).tolist()
            
            # Search in ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=max_results * 2,  # Get more to filter
                include=["documents", "metadatas", "distances"]
            )
            
            if not results['documents'] or not results['documents'][0]:
                logger.warning(f"No news found for symbol: {symbol}")
                return []
            
            # Filter and rank results
            relevant_news = []
            symbol_upper = symbol.upper()
            
            for i, (doc, metadata, distance) in enumerate(zip(
                results['documents'][0],
                results['metadatas'][0], 
                results['distances'][0]
            )):
                # Check if symbol is mentioned in the article
                if (symbol_upper in doc.upper() or 
                    symbol_upper in metadata.get('symbols', '').upper()):
                    
                    # Calculate relevance score
                    relevance = 1.0 - distance  # Convert distance to similarity
                    
                    # Add recency bonus
                    try:
                        published = datetime.fromisoformat(metadata['published'])
                        hours_old = (datetime.now() - published).total_seconds() / 3600
                        if hours_old < 24:
                            relevance += 0.1
                    except:
                        pass
                    
                    relevant_news.append({
                        'content': metadata['title'],
                        'relevance': relevance,
                        'source': metadata['source'],
                        'url': metadata['url']
                    })
            
            # Sort by relevance and return top results
            relevant_news.sort(key=lambda x: x['relevance'], reverse=True)
            
            return [item['content'] for item in relevant_news[:max_results]]
            
        except Exception as e:
            logger.error(f"Error retrieving news for {symbol}: {e}")
            return []
    
    def generate_reason(self, symbol: str, technical_signal: str) -> Dict[str, Any]:
        """
        Generate combined technical + news explanation for trading signal.
        
        Args:
            symbol: Stock symbol
            technical_signal: Technical analysis signal/reason
            
        Returns:
            Dictionary with combined explanation
        """
        try:
            # Get relevant news
            news_items = self.get_stock_news(symbol, max_results=3)
            
            # Create news summary
            if news_items:
                news_summary = " | ".join(news_items[:2])  # Top 2 news items
            else:
                news_summary = "No recent news available"
            
            # Generate combined explanation
            if news_items:
                combined_reason = f"Technical: {technical_signal}. Recent news: {news_summary}"
            else:
                combined_reason = f"Technical: {technical_signal}. No significant news impact identified."
            
            return {
                "symbol": symbol,
                "technical_reason": technical_signal,
                "news_summary": news_summary,
                "combined_reason": combined_reason,
                "news_count": len(news_items),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating reason for {symbol}: {e}")
            return {
                "symbol": symbol,
                "technical_reason": technical_signal,
                "news_summary": "Error retrieving news",
                "combined_reason": technical_signal,
                "news_count": 0,
                "timestamp": datetime.now().isoformat()
            }
    
    def get_market_sentiment(self) -> Dict[str, Any]:
        """
        Get overall market sentiment from recent news.
        
        Returns:
            Dictionary with market sentiment analysis
        """
        try:
            # Query for general market news
            query = "Indian stock market Nifty Sensex market sentiment"
            query_embedding = self.embedding_model.encode(query).tolist()
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=10,
                include=["documents", "metadatas"]
            )
            
            if not results['documents'] or not results['documents'][0]:
                return {
                    "sentiment": "NEUTRAL",
                    "confidence": 0.0,
                    "summary": "Insufficient news data for sentiment analysis"
                }
            
            # Simple sentiment analysis based on keywords
            positive_keywords = ['rally', 'surge', 'gain', 'bullish', 'positive', 'growth', 'rise']
            negative_keywords = ['fall', 'decline', 'bearish', 'negative', 'crash', 'drop', 'loss']
            
            positive_count = 0
            negative_count = 0
            total_articles = len(results['documents'][0])
            
            for doc in results['documents'][0]:
                doc_lower = doc.lower()
                positive_count += sum(1 for word in positive_keywords if word in doc_lower)
                negative_count += sum(1 for word in negative_keywords if word in doc_lower)
            
            # Determine sentiment
            if positive_count > negative_count * 1.2:
                sentiment = "POSITIVE"
                confidence = min(0.8, positive_count / (positive_count + negative_count))
            elif negative_count > positive_count * 1.2:
                sentiment = "NEGATIVE"  
                confidence = min(0.8, negative_count / (positive_count + negative_count))
            else:
                sentiment = "NEUTRAL"
                confidence = 0.5
            
            return {
                "sentiment": sentiment,
                "confidence": confidence,
                "positive_signals": positive_count,
                "negative_signals": negative_count,
                "articles_analyzed": total_articles,
                "summary": f"Market sentiment appears {sentiment.lower()} based on recent news analysis"
            }
            
        except Exception as e:
            logger.error(f"Error analyzing market sentiment: {e}")
            return {
                "sentiment": "NEUTRAL",
                "confidence": 0.0,
                "summary": "Error analyzing market sentiment"
            }
    
    def cleanup_old_news(self, days_old: int = 7):
        """
        Remove news articles older than specified days.
        
        Args:
            days_old: Number of days after which to remove articles
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days_old)
            
            # Get all articles
            all_results = self.collection.get(include=["metadatas"])
            
            old_ids = []
            for i, metadata in enumerate(all_results['metadatas']):
                try:
                    published = datetime.fromisoformat(metadata['published'])
                    if published < cutoff_date:
                        old_ids.append(all_results['ids'][i])
                except:
                    continue
            
            if old_ids:
                self.collection.delete(ids=old_ids)
                logger.info(f"Removed {len(old_ids)} old articles")
            
        except Exception as e:
            logger.error(f"Error cleaning up old news: {e}")

def main():
    """Example usage of MarketNewsRAG."""
    
    # Initialize RAG system
    rag = MarketNewsRAG()
    
    # Update news database
    print("Updating news database...")
    new_articles = rag.update_news_database()
    print(f"Added {new_articles} new articles")
    
    # Test stock news retrieval
    test_symbols = ['RELIANCE', 'TCS', 'INFY']
    
    for symbol in test_symbols:
        print(f"\n--- News for {symbol} ---")
        news = rag.get_stock_news(symbol)
        for i, item in enumerate(news, 1):
            print(f"{i}. {item}")
    
    # Test combined reasoning
    print("\n--- Combined Technical + News Reasoning ---")
    technical_signal = "Resistance breakout detected with high volume"
    reason = rag.generate_reason('RELIANCE', technical_signal)
    
    print(f"Symbol: {reason['symbol']}")
    print(f"Technical: {reason['technical_reason']}")
    print(f"News: {reason['news_summary']}")
    print(f"Combined: {reason['combined_reason']}")
    
    # Test market sentiment
    print("\n--- Market Sentiment ---")
    sentiment = rag.get_market_sentiment()
    print(f"Sentiment: {sentiment['sentiment']}")
    print(f"Confidence: {sentiment['confidence']:.2f}")
    print(f"Summary: {sentiment['summary']}")

if __name__ == "__main__":
    main()