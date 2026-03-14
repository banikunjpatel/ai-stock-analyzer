# AI Stock Analyzer – System Design

## 1. System Overview

AI Stock Analyzer is a modular system that scans all NSE stocks and produces investment insights using a combination of:

* Technical indicators
* Machine learning models
* News sentiment analysis
* AI agents for decision making

The system generates two investment outputs:

Core Portfolio – long-term opportunities
Satellite Portfolio – short-term swing trades

---

# 2. High Level Architecture

The system consists of six layers:

Data Layer
Feature Engineering Layer
Machine Learning Layer
RAG Intelligence Layer
AI Decision Agent Layer
Portfolio Generation Layer

System flow:

Market Data → Feature Engineering → ML Predictions → News Analysis → Decision Agent → Portfolio Output

---

# 3. Data Layer

Purpose:

Collect and store market data for all NSE stocks.

Data sources:

Yahoo Finance
NSE APIs
Financial datasets

Data collected:

OHLCV price data
Volume
Market cap
Sector classification

Storage:

PostgreSQL database
Local data cache

---

# 4. Feature Engineering Layer

Purpose:

Transform raw data into useful signals.

Indicators calculated:

RSI
MACD
Moving averages (20, 50, 200)
Bollinger Bands
ATR
Volume breakout detection

Libraries used:

pandas
numpy
ta library

Output:

Feature dataset for ML models and agents.

---

# 5. Machine Learning Layer

Purpose:

Predict short-term price movement.

Models:

XGBoost
LightGBM
LSTM (later stage)

Prediction targets:

Next day return
Next week return
Probability of upward movement

Output:

Prediction score for each stock.

---

# 6. RAG Intelligence Layer

Purpose:

Provide contextual information from financial news and reports.

Pipeline:

News ingestion → Text chunking → Embeddings → Vector database → Retrieval

Embedding models:

sentence-transformers

Vector database:

Chroma

The retrieved information will be used by the AI agent to enhance decision making.

---

# 7. AI Decision Agent

Agents coordinate the system and generate signals.

Agents include:

Market Data Agent
Technical Analysis Agent
Sentiment Analysis Agent
ML Prediction Agent
Decision Agent

Decision agent combines signals and produces:

Buy / Sell / Hold decision
Confidence score
Risk evaluation

---

# 8. Portfolio Engine

Two portfolios are generated:

Core Portfolio

Selection criteria:

Strong fundamentals
Sector leadership
Technical confirmation

Holding period:

1–12 months

Satellite Portfolio

Selection criteria:

Momentum breakout
Volume spike
Technical setup

Holding period:

3–10 days

The portfolio engine also calculates allocation and risk limits.

---

# 9. API Layer

Backend framework:

FastAPI

Endpoints:

/scan-stocks
/core-portfolio
/satellite-trades
/stock-analysis

The API allows integration with dashboards or automation systems.

---

# 10. Scalability

The system is designed to analyze 5000+ NSE stocks.

Scalability techniques:

Batch processing pipelines
Asynchronous tasks
Distributed computation (future)

Possible future improvements:

Kafka pipelines
Airflow scheduling
Cloud deployment
