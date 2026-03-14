"""Portfolio generation module."""
from typing import List, Dict
from src.agents.core_agent import CorePortfolioAgent
from src.agents.satellite_agent import SatellitePortfolioAgent


class PortfolioGenerator:
    """Generate investment portfolios."""
    
    def __init__(self):
        self.core_agent = CorePortfolioAgent()
        self.satellite_agent = SatellitePortfolioAgent()
    
    def generate_core_portfolio(self, stocks: List[Dict], max_stocks: int = 10) -> List[Dict]:
        """Generate monthly core portfolio."""
        decisions = self.core_agent.evaluate(stocks)
        selected = [d for d in decisions if d["selected"]]
        selected.sort(key=lambda x: x["score"], reverse=True)
        return selected[:max_stocks]
    
    def generate_satellite_portfolio(self, stocks: List[Dict], max_stocks: int = 5) -> List[Dict]:
        """Generate weekly satellite portfolio."""
        decisions = self.satellite_agent.evaluate(stocks)
        selected = [d for d in decisions if d["selected"]]
        selected.sort(key=lambda x: x["score"], reverse=True)
        return selected[:max_stocks]
