import os
import yfinance as yf
import pandas as pd


class StockDataIngestion:

    def __init__(self, data_dir="data/raw"):
        self.data_dir = data_dir

        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def fetch_stock_data(self, symbol, period="1y"):
        """
        Fetch historical stock data from Yahoo Finance
        """

        ticker = f"{symbol}.NS"

        try:
            data = yf.download(ticker, period=period)

            if data.empty:
                print(f"No data found for {symbol}")
                return None

            return data

        except Exception as e:
            print(f"Error fetching {symbol}: {e}")
            return None

    def save_to_csv(self, data, symbol):
        """
        Save stock data to CSV
        """

        file_path = os.path.join(self.data_dir, f"{symbol}.csv")

        data.to_csv(file_path)

        print(f"Saved data for {symbol}")

    def download_multiple_stocks(self, symbols):
        """
        Download data for multiple stocks
        """

        for symbol in symbols:

            print(f"Downloading {symbol}")

            data = self.fetch_stock_data(symbol)

            if data is not None:
                self.save_to_csv(data, symbol)


if __name__ == "__main__":

    symbols = [
        "RELIANCE",
        "TCS",
        "INFY",
        "HDFCBANK",
        "ICICIBANK"
    ]

    ingestion = StockDataIngestion()

    ingestion.download_multiple_stocks(symbols)