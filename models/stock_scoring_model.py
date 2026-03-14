"""Stock scoring model for multi-factor stock evaluation."""

import logging
import sys
from pathlib import Path
from typing import Dict, Optional, Tuple
import pandas as pd
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from indicators.technical_indicators import TechnicalIndicators
from indicators.breakout_detector import BreakoutDetector

logger = logging.getLogger(__name__)


class StockScoringModel:

    def __init__(self, df, breakout_results):

        self.df = df
        self.breakout = breakout_results
        self.latest = df.iloc[-1]

    # ---------------------------
    # Momentum Score
    # ---------------------------
    def calculate_momentum_score(self):

        score = 0

        rsi = self.latest["RSI"]

        if 55 < rsi < 70:
            score += 15

        macd = self.latest["MACD"]
        signal = self.latest["MACD_SIGNAL"]

        if macd > signal:
            score += 15

        return score

    # ---------------------------
    # Trend Score
    # ---------------------------
    def calculate_trend_score(self):

        score = 0

        ma20 = self.latest["MA20"]
        ma50 = self.latest["MA50"]
        ma200 = self.latest["MA200"]

        if ma20 > ma50:
            score += 15

        if ma50 > ma200:
            score += 20

        return score

    # ---------------------------
    # Volume Score
    # ---------------------------
    def calculate_volume_score(self):

        score = 0

        vol = self.latest["Volume"]
        avg_vol = self.latest["VOL_MA20"]

        if vol > avg_vol:
            score += 10

        if self.breakout["volume_breakout"]["is_volume_breakout"]:
            score += 10

        return score

    # ---------------------------
    # Breakout Score
    # ---------------------------
    def calculate_breakout_score(self):

        signal = self.breakout["overall_signal"]

        if signal == "STRONG_BUY":
            return 20

        elif signal == "BUY":
            return 15

        elif signal == "SELL":
            return -10

        elif signal == "STRONG_SELL":
            return -20

        return 0

    # ---------------------------
    # Final Score
    # ---------------------------
    def calculate_final_score(self):

        momentum = self.calculate_momentum_score()
        trend = self.calculate_trend_score()
        volume = self.calculate_volume_score()
        breakout = self.calculate_breakout_score()

        final_score = momentum + trend + volume + breakout

        final_score = max(min(final_score, 100), 0)

        return {
            "final_score": final_score,
            "momentum": momentum,
            "trend": trend,
            "volume": volume,
            "breakout": breakout
        }
