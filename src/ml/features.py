"""Feature engineering for ML models."""
import pandas as pd
import numpy as np


class FeatureEngine:
    """Generate features for ML models."""
    
    def create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create feature set from price data."""
        features = pd.DataFrame()
        
        # Price-based features
        features['returns'] = df['Close'].pct_change()
        features['volatility'] = features['returns'].rolling(20).std()
        features['momentum'] = df['Close'] / df['Close'].shift(20) - 1
        
        # Volume features
        features['volume_ratio'] = df['Volume'] / df['Volume'].rolling(20).mean()
        
        return features.fillna(0)
