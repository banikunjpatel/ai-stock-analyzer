"""Agent for core portfolio selection."""
from typing import Dict
from src.agents.base_agent import BaseAgent


class CorePortfolioAgent(BaseAgent):
    """AI agent for monthly core portfolio opportunities."""
    
    def __init__(self):
        super().__init__("CorePortfolioAgent")
        self.min_score = 75
    
    def decide(self, data: Dict) -> Dict:
        """Decide if stock qualifies for core portfolio."""
        score = data.get("combined_score", 0)
        
        decision = {
            "symbol": data.get("symbol"),
            "selected": score >= self.min_score,
            "score": score,
            "reason": self._generate_reason(data)
        }
        return decision
    
    def _generate_reason(self, data: Dict) -> str:
        """Generate reasoning for decision."""
        return f"Score: {data.get('combined_score', 0):.2f}"
