"""
RAG (Retrieval-Augmented Generation) Module for AI Stock Analyzer

This module provides news and sentiment analysis capabilities to enhance
trading decisions with contextual information from financial news sources.

Components:
- MarketNewsRAG: Core RAG system for news retrieval and analysis
- EnhancedTradingAgent: Integration with trading decision system
- News ingestion from multiple RSS feeds
- Vector storage with ChromaDB
- Sentiment analysis and contextual explanations

Author: AI Stock Analyzer
Date: 2026-03-11
"""

from .news_ingestion import NewsIngestion
from .embedding_pipeline import EmbeddingPipeline
from .vector_store import VectorStore
from .market_news_rag import MarketNewsRAG, NewsArticle

# Try to import integration module (may fail if dependencies not available)
try:
    from .trading_rag_integration import EnhancedTradingAgent
    __all__ = ['NewsIngestion', 'EmbeddingPipeline', 'VectorStore', 'MarketNewsRAG', 'NewsArticle', 'EnhancedTradingAgent']
except ImportError:
    __all__ = ['NewsIngestion', 'EmbeddingPipeline', 'VectorStore', 'MarketNewsRAG', 'NewsArticle']
