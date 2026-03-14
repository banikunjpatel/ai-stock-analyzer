"""Data storage and caching."""
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine
import os


class DataStorage:
    """Handle data persistence."""
    
    def __init__(self, db_url: str = None):
        self.db_url = db_url or os.getenv("DATABASE_URL", "sqlite:///data/stocks.db")
        self.engine = create_engine(self.db_url)
    
    def save_prices(self, symbol: str, df: pd.DataFrame):
        """Save price data to database."""
        df.to_sql(f"prices_{symbol}", self.engine, if_exists="replace")
    
    def load_prices(self, symbol: str) -> pd.DataFrame:
        """Load price data from database."""
        try:
            return pd.read_sql(f"prices_{symbol}", self.engine)
        except:
            return pd.DataFrame()
