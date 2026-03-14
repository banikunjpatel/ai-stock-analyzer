import pandas as pd
import ta


class TechnicalIndicators:

    def __init__(self, df):
        self.df = df

    def calculate_rsi(self):

        self.df["RSI"] = ta.momentum.RSIIndicator(
            close=self.df["Close"],
            window=14
        ).rsi()

        return self.df

    def calculate_macd(self):

        macd = ta.trend.MACD(self.df["Close"])

        self.df["MACD"] = macd.macd()
        self.df["MACD_SIGNAL"] = macd.macd_signal()

        return self.df

    def calculate_moving_averages(self):

        self.df["MA20"] = self.df["Close"].rolling(window=20).mean()
        self.df["MA50"] = self.df["Close"].rolling(window=50).mean()
        self.df["MA200"] = self.df["Close"].rolling(window=200).mean()

        return self.df

    def calculate_bollinger_bands(self):

        bollinger = ta.volatility.BollingerBands(
            close=self.df["Close"],
            window=20,
            window_dev=2
        )

        self.df["BB_HIGH"] = bollinger.bollinger_hband()
        self.df["BB_LOW"] = bollinger.bollinger_lband()

        return self.df

    def calculate_volume_average(self):

        self.df["VOL_MA20"] = self.df["Volume"].rolling(window=20).mean()

        return self.df

    def add_all_indicators(self):

        self.calculate_rsi()
        self.calculate_macd()
        self.calculate_moving_averages()
        self.calculate_bollinger_bands()
        self.calculate_volume_average()

        return self.df