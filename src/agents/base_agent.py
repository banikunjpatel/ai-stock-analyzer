"""Base agent class for AI decision making."""
from abc import ABC, abstractmethod
from typing import Dict, List


class BaseAgent(ABC):
    """Base class for AI agents."""
    
    def __init__(self, name: str):
        self.name = name
    
    @abstractmethod
    def decide(self, data: Dict) -> Dict:
        """Make a decision based on input data."""
        pass
    
    def evaluate(self, stocks: List[Dict]) -> List[Dict]:
        """Evaluate multiple stocks."""
        return [self.decide(stock) for stock in stocks]
