"""Main stock analysis orchestrator."""
import logging
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed

from src.analysis.technical import TechnicalAnalyzer
from src.analysis.fundamental import FundamentalAnalyzer
from src.ml.predictor import MLPredictor

logger = logging.getLogger(__name__)


class StockAnalyzer:
    """Orchestrate stock analysis."""
    
    def __init__(self, max_workers: int = 10):
        self.technical = TechnicalAnalyzer()
        self.fundamental = FundamentalAnalyzer()
        self.predictor = MLPredictor()
        self.max_workers = max_workers
    
    def analyze_stock(self, symbol: str) -> Dict:
        """Analyze a single stock."""
        tech_score = self.technical.analyze(symbol)
        fund_score = self.fundamental.analyze(symbol)
        ml_score = self.predictor.predict(symbol)
        
        return {
            "symbol": symbol,
            "technical_score": tech_score,
            "fundamental_score": fund_score,
            "ml_score": ml_score,
            "combined_score": (tech_score + fund_score + ml_score) / 3
        }
    
    def analyze_batch(self, symbols: List[str]) -> List[Dict]:
        """Analyze multiple stocks in parallel."""
        results = []
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(self.analyze_stock, sym): sym for sym in symbols}
            for future in as_completed(futures):
                try:
                    results.append(future.result())
                except Exception as e:
                    logger.error(f"Error analyzing {futures[future]}: {e}")
        return results
