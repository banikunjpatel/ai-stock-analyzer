"""Main entry point for AI Stock Analyzer."""
import logging
from pathlib import Path
from dotenv import load_dotenv

from src.data.fetcher import DataFetcher
from src.analysis.analyzer import StockAnalyzer
from src.portfolio.generator import PortfolioGenerator

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    """Run the stock analysis pipeline."""
    logger.info("Starting AI Stock Analyzer")
    
    # Initialize components
    fetcher = DataFetcher()
    analyzer = StockAnalyzer()
    portfolio_gen = PortfolioGenerator()
    
    # Fetch stock data
    logger.info("Fetching stock data...")
    stocks = fetcher.get_nse_stocks()
    
    # Analyze stocks
    logger.info(f"Analyzing {len(stocks)} stocks...")
    results = analyzer.analyze_batch(stocks)
    
    # Generate portfolios
    logger.info("Generating portfolios...")
    core = portfolio_gen.generate_core_portfolio(results)
    satellite = portfolio_gen.generate_satellite_portfolio(results)
    
    logger.info(f"Core Portfolio: {len(core)} stocks")
    logger.info(f"Satellite Portfolio: {len(satellite)} stocks")


if __name__ == "__main__":
    main()
