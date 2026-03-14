import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from indicators.technical_indicators import TechnicalIndicators

print("Loading data from CSV...")
# Read CSV, skip the ticker row, and set proper index
df = pd.read_csv("data/raw/RELIANCE.csv", skiprows=[1], index_col=0, parse_dates=True)

# Remove any rows with NaN in Close column
df = df.dropna(subset=['Close'])

# Ensure numeric columns
numeric_cols = ['Close', 'High', 'Low', 'Open', 'Volume']
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

# Drop any remaining NaN rows
df = df.dropna()

print(f"Data loaded and cleaned. Shape: {df.shape}")
print(f"Columns: {df.columns.tolist()}")
print(f"\nFirst few rows:")
print(df.head())

print("\n" + "="*70)
print("Calculating technical indicators...")
print("="*70 + "\n")

indicator_engine = TechnicalIndicators(df)
df_enriched = indicator_engine.add_all_indicators()

print(f"\nIndicators calculated successfully!")
print(f"Enriched shape: {df_enriched.shape}")
print(f"Columns: {df_enriched.columns.tolist()}")

print("\n" + "="*70)
print("Latest data with indicators:")
print("="*70)
# Use the actual column names from the simpler version
display_cols = ['Close', 'RSI', 'MACD', 'MA20', 'MA50', 'BB_HIGH', 'BB_LOW']
available_cols = [col for col in display_cols if col in df_enriched.columns]
print(df_enriched[available_cols].tail())

print("\n" + "="*70)
print("Summary Statistics:")
print("="*70)
print(df_enriched[available_cols].describe())

print("\n✅ Test completed successfully!")