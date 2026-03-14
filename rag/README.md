# Market News RAG Module

This module provides Retrieval-Augmented Generation (RAG) capabilities for the AI Stock Analyzer, enabling contextual explanations for trading signals by integrating financial news and sentiment analysis.

## Features

- **Multi-source News Ingestion**: Fetches financial news from RSS feeds including Moneycontrol, Economic Times, Reuters, Yahoo Finance, Business Standard, and LiveMint
- **Vector Storage**: Uses ChromaDB for efficient storage and retrieval of news embeddings
- **Stock-specific News**: Extracts and retrieves news relevant to specific stock symbols
- **Sentiment Analysis**: Analyzes market sentiment from news content
- **Enhanced Trading Decisions**: Integrates news context with technical analysis for comprehensive trading explanations
- **Real-time Updates**: Continuously updates news database with latest articles

## Components

### 1. MarketNewsRAG (`market_news_rag.py`)
Core RAG system that handles:
- RSS feed parsing from multiple financial news sources
- Stock symbol extraction using pattern matching
- News embedding generation using SentenceTransformers
- Vector storage and similarity search with ChromaDB
- Relevance scoring and news ranking

### 2. EnhancedTradingAgent (`trading_rag_integration.py`)
Integration layer that combines:
- Technical analysis from TradingDecisionAgent
- News context from MarketNewsRAG
- Sentiment-based confidence adjustments
- Enhanced reasoning for trading decisions

### 3. NewsArticle (Data Class)
Structured representation of news articles with:
- Title, summary, URL, publication date
- Source attribution and symbol associations
- Sentiment and relevance scoring

## Installation

Install required dependencies:

```bash
pip install -r requirements.txt
```

Key dependencies:
- `sentence-transformers>=2.2.0` - For text embeddings
- `chromadb>=0.4.0` - Vector database
- `feedparser>=6.0.0` - RSS feed parsing
- `requests>=2.28.0` - HTTP requests

## Quick Start

### Basic Usage

```python
from rag.market_news_rag import MarketNewsRAG

# Initialize RAG system
rag = MarketNewsRAG()

# Update news database
new_articles = rag.update_news_database()
print(f"Added {new_articles} new articles")

# Get stock-specific news
news = rag.get_stock_news("RELIANCE", max_results=5)
for item in news:
    print(f"- {item}")

# Generate enhanced explanation
explanation = rag.generate_reason(
    symbol="RELIANCE",
    technical_signal="Breakout above resistance with high volume"
)
print(f"Combined reasoning: {explanation['combined_reason']}")
```

### Enhanced Trading Agent

```python
from rag.trading_rag_integration import EnhancedTradingAgent

# Initialize enhanced agent
agent = EnhancedTradingAgent(
    capital=1000000,
    max_positions=5,
    enable_news_rag=True
)

# Perform enhanced analysis
result = agent.analyze_market_with_news()

# Print enhanced trading plan
agent.print_enhanced_trading_plan(result)
```

## API Reference

### MarketNewsRAG

#### Methods

- `update_news_database()` - Fetch latest news from all RSS sources
- `get_stock_news(symbol, max_results=5)` - Get relevant news for a stock
- `generate_reason(symbol, technical_signal)` - Create enhanced explanations
- `get_market_sentiment()` - Analyze overall market sentiment
- `cleanup_old_news(days_old=7)` - Remove old articles from database

#### Configuration

```python
rag = MarketNewsRAG(
    chroma_path="./chroma_db",           # ChromaDB storage path
    embedding_model="all-MiniLM-L6-v2", # SentenceTransformer model
    max_articles_per_source=50          # Articles per RSS source
)
```

### EnhancedTradingAgent

#### Methods

- `analyze_market_with_news()` - Comprehensive analysis with news integration
- `update_news_database()` - Update news database
- `print_enhanced_trading_plan(result)` - Display enhanced trading recommendations

#### Configuration

```python
agent = EnhancedTradingAgent(
    capital=500000,              # Trading capital
    max_positions=5,             # Maximum positions
    max_stocks_to_scan=None,     # Stocks to analyze (None = all)
    enable_news_rag=True,        # Enable news integration
    chroma_path="./news_db"      # News database path
)
```

## News Sources

The system fetches news from these RSS feeds:

- **Moneycontrol**: Business news and market updates
- **Economic Times**: Indian financial markets coverage
- **Reuters**: Global business news
- **Yahoo Finance**: Market headlines and analysis
- **Business Standard**: Indian business and markets
- **LiveMint**: Financial news and market insights

## Stock Symbol Detection

The system recognizes Indian stock symbols using pattern matching:

- **NSE Format**: `SYMBOL.NS` or `SYMBOL stock/shares`
- **BSE Format**: `SYMBOL.BO`
- **Major Stocks**: Direct recognition of major Indian stocks (RELIANCE, TCS, INFY, etc.)

## Sentiment Analysis

Simple keyword-based sentiment analysis:

- **Positive Keywords**: growth, profit, expansion, bullish, positive, gain, rise, strong
- **Negative Keywords**: loss, decline, bearish, negative, fall, weak, concern, risk

Confidence adjustments:
- Aligned signals (positive news + BUY): +3 to +10 points
- Conflicting signals (negative news + BUY): -5 to -10 points

## Testing

Run the test scripts to verify functionality:

```bash
# Basic RAG functionality
python examples/simple_rag_demo.py

# Comprehensive RAG testing
python examples/test_market_news_rag.py

# Enhanced trading agent testing
python examples/test_enhanced_trading_agent.py
```

## Performance

Typical performance metrics:
- News update: ~5-10 seconds for 200+ articles
- Stock news retrieval: ~0.1-0.5 seconds per query
- Enhanced analysis overhead: ~2-5 seconds additional time
- Memory usage: ~100-500MB for embeddings and database

## Database Management

ChromaDB automatically manages:
- Persistent storage of news embeddings
- Duplicate article detection
- Efficient similarity search
- Metadata indexing

Clean up old articles periodically:

```python
rag.cleanup_old_news(days_old=7)  # Remove articles older than 7 days
```

## Error Handling

The system gracefully handles:
- RSS feed unavailability
- Network connectivity issues
- Missing or malformed news articles
- ChromaDB initialization failures
- Embedding model loading errors

## Limitations

- **Language**: Primarily designed for English financial news
- **Markets**: Optimized for Indian stock markets (NSE/BSE)
- **Sentiment**: Basic keyword-based sentiment analysis
- **Real-time**: Depends on RSS feed update frequency
- **Accuracy**: News relevance based on keyword matching

## Future Enhancements

Potential improvements:
- Advanced NLP models for better sentiment analysis
- Multi-language support
- Real-time news streaming
- Social media sentiment integration
- Fundamental analysis integration
- Custom news source configuration

## Troubleshooting

Common issues and solutions:

1. **ChromaDB initialization fails**
   - Check disk space and permissions
   - Ensure ChromaDB dependencies are installed

2. **No news articles fetched**
   - Verify internet connectivity
   - Check RSS feed URLs are accessible
   - Review firewall/proxy settings

3. **Poor news relevance**
   - Update stock symbol patterns
   - Adjust relevance scoring parameters
   - Add company name variations

4. **High memory usage**
   - Reduce `max_articles_per_source`
   - Clean up old articles regularly
   - Use smaller embedding models

## Contributing

To contribute to the RAG module:

1. Follow the existing code structure
2. Add comprehensive tests for new features
3. Update documentation and examples
4. Ensure compatibility with existing components

## License

This module is part of the AI Stock Analyzer project and follows the same licensing terms.