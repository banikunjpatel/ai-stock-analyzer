"""Agent for satellite portfolio selection."""
from typing import Dict
from src.agents.base_agent import BaseAgent


class SatellitePortfolioAgent(BaseAgent):
    """AI agent for weekly satellite portfolio opportunities."""
    
    def __init__(self):
        super().__init__("SatellitePortfolioAgent")
        self.min_score = 70
    
    def decide(self, data: Dict) -> Dict:
        """Decide if stock qualifies for satellite portfolio."""
        score = data.get("combined_score", 0)
        tech_score = data.get("technical_score", 0)
        
        # Satellite focuses more on technical signals
        decision = {
            "symbol": data.get("symbol"),
            "selected": score >= self.min_score and tech_score >= 65,
            "score": score,
            "reason": self._generate_reason(data)
        }
        return decision
    
    def _generate_reason(self, data: Dict) -> str:
        """Generate reasoning for decision."""
        return f"Score: {data.get('combined_score', 0):.2f}, Tech: {data.get('technical_score', 0):.2f}"
