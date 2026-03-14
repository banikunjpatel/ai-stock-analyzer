# Technical Indicators Quick Reference Guide

## Indicator Descriptions and Trading Signals

### 1. RSI (Relative Strength Index)

**What it measures:** Momentum - speed and magnitude of price changes

**Range:** 0 to 100

**Interpretation:**
- **RSI > 70**: Overbought (potential reversal down)
- **RSI < 30**: Oversold (potential reversal up)
- **RSI 40-60**: Neutral zone
- **RSI crossing 50**: Momentum shift

**Trading Signals:**
- Buy: RSI crosses above 30 from below
- Sell: RSI crosses below 70 from above
- Divergence: Price makes new high but RSI doesn't (bearish)

**Best for:** Identifying overbought/oversold conditions

---

### 2. MACD (Moving Average Convergence Divergence)

**What it measures:** Trend direction and momentum

**Components:**
- MACD Line: 12 EMA - 26 EMA
- Signal Line: 9 EMA of MACD
- Histogram: MACD - Signal

**Interpretation:**
- **MACD > Signal**: Bullish momentum
- **MACD < Signal**: Bearish momentum
- **Histogram expanding**: Momentum strengthening
- **Histogram contracting**: Momentum weakening

**Trading Signals:**
- Buy: MACD crosses above signal line
- Sell: MACD crosses below signal line
- Strong buy: MACD crosses above zero line
- Strong sell: MACD crosses below zero line

**Best for:** Trend following and momentum confirmation

---

### 3. Moving Averages (SMA/EMA)

**What it measures:** Average price over time period

**Types:**
- **SMA**: Simple Moving Average (equal weights)
- **EMA**: Exponential Moving Average (recent prices weighted more)

**Common Periods:**
- **20-day**: Short-term trend
- **50-day**: Medium-term trend
- **200-day**: Long-term trend

**Interpretation:**
- **Price > MA**: Uptrend
- **Price < MA**: Downtrend
- **MA slope up**: Bullish
- **MA slope down**: Bearish

**Trading Signals:**
- **Golden Cross**: 50 MA crosses above 200 MA (bullish)
- **Death Cross**: 50 MA crosses below 200 MA (bearish)
- Buy: Price crosses above MA
- Sell: Price crosses below MA

**Best for:** Identifying trend direction and support/resistance

---

### 4. Bollinger Bands

**What it measures:** Volatility and price extremes

**Components:**
- **Upper Band**: SMA + (2 × Standard Deviation)
- **Middle Band**: 20-day SMA
- **Lower Band**: SMA - (2 × Standard Deviation)

**Interpretation:**
- **Price at upper band**: Overbought
- **Price at lower band**: Oversold
- **Bands narrow**: Low volatility (squeeze)
- **Bands wide**: High volatility

**Trading Signals:**
- Buy: Price touches lower band and bounces
- Sell: Price touches upper band and reverses
- Breakout: Price closes outside bands (strong move)
- Squeeze: Bands narrow → expect big move

**Best for:** Volatility analysis and mean reversion

---

### 5. Volume Moving Average

**What it measures:** Average trading volume

**Interpretation:**
- **Volume > MA**: High activity (strong move)
- **Volume < MA**: Low activity (weak move)
- **Volume spike**: Significant event

**Trading Signals:**
- Price up + Volume up: Strong bullish
- Price up + Volume down: Weak bullish
- Price down + Volume up: Strong bearish
- Price down + Volume down: Weak bearish

**Best for:** Confirming price movements

---

### 6. ATR (Average True Range)

**What it measures:** Market volatility

**Interpretation:**
- **High ATR**: High volatility
- **Low ATR**: Low volatility
- **Rising ATR**: Volatility increasing
- **Falling ATR**: Volatility decreasing

**Usage:**
- Set stop-loss: 2 × ATR below entry
- Position sizing: Adjust based on volatility
- Breakout confirmation: High ATR = strong move

**Best for:** Risk management and position sizing

---

### 7. OBV (On-Balance Volume)

**What it measures:** Volume flow and accumulation/distribution

**Interpretation:**
- **OBV rising**: Accumulation (buying pressure)
- **OBV falling**: Distribution (selling pressure)
- **OBV flat**: Equilibrium

**Trading Signals:**
- Buy: OBV rising while price consolidates
- Sell: OBV falling while price consolidates
- Divergence: Price up but OBV down (bearish)

**Best for:** Confirming trends with volume

---

## Combining Indicators

### Strategy 1: Trend Following
```
Conditions:
1. Price > SMA 50 > SMA 200 (uptrend)
2. MACD > Signal (momentum)
3. Volume > Volume MA (confirmation)

Signal: BUY
```

### Strategy 2: Mean Reversion
```
Conditions:
1. RSI < 30 (oversold)
2. Price touches lower Bollinger Band
3. MACD histogram turning up

Signal: BUY
```

### Strategy 3: Breakout
```
Conditions:
1. Price breaks above SMA 200
2. Volume > 2 × Volume MA
3. ATR increasing
4. MACD crosses above signal

Signal: BUY
```

### Strategy 4: Momentum
```
Conditions:
1. RSI > 50 and rising
2. MACD > 0 and rising
3. Price > all MAs (20, 50, 200)
4. OBV rising

Signal: STRONG BUY
```

---

## Risk Management Using Indicators

### Stop Loss Placement
- **ATR-based**: Entry - (2 × ATR)
- **MA-based**: Below recent MA support
- **BB-based**: Below lower Bollinger Band

### Position Sizing
- **High ATR**: Smaller position (high risk)
- **Low ATR**: Larger position (low risk)

### Exit Signals
- RSI > 70 (take profit)
- MACD crosses below signal
- Price closes below key MA
- Volume dries up

---

## Common Pitfalls

1. **Using single indicator**: Always combine multiple indicators
2. **Ignoring trend**: Don't fight the trend
3. **Over-optimization**: Keep it simple
4. **Ignoring volume**: Volume confirms price moves
5. **No risk management**: Always use stop-loss

---

## Indicator Timeframes

### Day Trading
- RSI: 9-14 period
- MACD: (8, 17, 9)
- MA: 9, 20, 50
- Timeframe: 5-min, 15-min charts

### Swing Trading
- RSI: 14 period
- MACD: (12, 26, 9)
- MA: 20, 50, 200
- Timeframe: Daily charts

### Long-term Investing
- RSI: 14-21 period
- MACD: (12, 26, 9)
- MA: 50, 100, 200
- Timeframe: Weekly/Monthly charts

---

## Example Analysis Workflow

```python
# 1. Load data and calculate indicators
indicators = TechnicalIndicators(data=df)
df_enriched = indicators.add_all_indicators()

# 2. Get latest signals
signals = indicators.get_latest_signals()

# 3. Analyze trend
if close > sma_50 > sma_200:
    trend = "UPTREND"
elif close < sma_50 < sma_200:
    trend = "DOWNTREND"
else:
    trend = "SIDEWAYS"

# 4. Check momentum
if rsi > 50 and macd > signal:
    momentum = "BULLISH"
elif rsi < 50 and macd < signal:
    momentum = "BEARISH"
else:
    momentum = "NEUTRAL"

# 5. Check volatility
if close > bb_upper:
    volatility_signal = "OVERBOUGHT"
elif close < bb_lower:
    volatility_signal = "OVERSOLD"
else:
    volatility_signal = "NORMAL"

# 6. Make decision
if trend == "UPTREND" and momentum == "BULLISH" and volatility_signal != "OVERBOUGHT":
    decision = "BUY"
elif trend == "DOWNTREND" and momentum == "BEARISH":
    decision = "SELL"
else:
    decision = "HOLD"
```

---

**Remember:** No indicator is perfect. Always:
- Use multiple indicators for confirmation
- Consider market context
- Implement proper risk management
- Backtest your strategies
- Stay disciplined
