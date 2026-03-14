# AI Stock Analyzer - Component Relationships & Dependencies

## Component Dependency Graph

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              EXTERNAL DATA SOURCES                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐           │
│  │ Yahoo       │  │ NSE APIs    │  │ News APIs   │  │ Financial   │           │
│  │ Finance     │  │             │  │             │  │ Datasets    │           │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘           │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                DATA LAYER                                        │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                    market_data_loader.py                                │   │
│  │  • Fetches OHLCV data from Yahoo Finance                              │   │
│  │  • Handles data cleaning and validation                               │   │
│  │  • Manages data storage and retrieval                                 │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                    data_ingestion.py                                   │   │
│  │  • Orchestrates data collection pipeline                              │   │
│  │  • Coordinates multiple data sources                                  │   │
│  │  • Ensures data consistency                                           │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                    news_ingestion.py                                   │   │
│  │  • Collects financial news and articles                               │   │
│  │  • Creates embeddings for semantic search                             │   │
│  │  • Manages news database                                              │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           FEATURE ENGINEERING LAYER                              │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                  technical_indicators.py                               │   │
│  │  • Calculates 50+ technical indicators                                │   │
│  │  • RSI, MACD, Bollinger Bands, Moving Averages                       │   │
│  │  • Momentum, Trend, Volume, Volatility indicators                     │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                   breakout_detector.py                                 │   │
│  │  • Identifies support/resistance levels                               │   │
│  │  • Detects breakout patterns                                          │   │
│  │  • Calculates breakout strength                                       │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                market_regime_detector.py                               │   │
│  │  • Analyzes market trends and cycles                                  │   │
│  │  • Classifies Bull/Bear/Sideways markets                              │   │
│  │  • Calculates volatility and confidence                               │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                            ANALYSIS & SCORING LAYER                              │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                     stock_scanner.py                                   │   │
│  │  • Multi-criteria stock screening                                     │   │
│  │  • Technical merit scoring                                            │   │
│  │  • Opportunity ranking                                                │   │
│  │  • Uses: technical_indicators, breakout_detector                      │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                 stock_scoring_model.py                                 │   │
│  │  • ML-based stock prediction                                          │   │
│  │  • XGBoost, Random Forest models                                      │   │
│  │  • Probability scoring                                                │   │
│  │  • Uses: technical_indicators output                                  │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │               strategy_ensemble_engine.py                              │   │
│  │  • Multi-strategy voting system                                       │   │
│  │  • Momentum, Trend, Breakout, Volume strategies                       │   │
│  │  • Weighted consensus decisions                                       │   │
│  │  • Uses: technical_indicators, market_regime_detector                 │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          PORTFOLIO CONSTRUCTION LAYER                            │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                core_portfolio_engine.py                                │   │
│  │  • Long-term investment selection                                     │   │
│  │  • Quality filters (MA cross, RSI, volume)                           │   │
│  │  • Core portfolio scoring                                             │   │
│  │  • Uses: technical_indicators, market_regime_detector                 │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │              portfolio_allocation_engine.py                            │   │
│  │  • Portfolio optimization                                             │   │
│  │  • Risk-adjusted allocation                                           │   │
│  │  • Diversification management                                         │   │
│  │  • Uses: core_portfolio_engine, stock_scanner                         │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                    risk_manager.py                                     │   │
│  │  • Stop-loss calculation                                              │   │
│  │  • Position sizing                                                    │   │
│  │  • Risk-reward analysis                                               │   │
│  │  • Uses: technical_indicators                                         │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              AI DECISION LAYER                                   │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                trading_decision_agent.py                               │   │
│  │  • Short-term trading decisions                                       │   │
│  │  • Market-aware filtering                                             │   │
│  │  • Specific trade recommendations                                     │   │
│  │  • Uses: stock_scanner, market_regime_detector, risk_manager          │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                portfolio_advisor_agent.py                              │   │
│  │  • Master orchestrator and decision maker                             │   │
│  │  • Comprehensive investment advice                                    │   │
│  │  • Market condition analysis                                          │   │
│  │  • Uses: ALL portfolio engines, strategy_ensemble, market_regime      │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │               trading_rag_integration.py                               │   │
│  │  • News-enhanced decision making                                      │   │
│  │  • Sentiment analysis integration                                     │   │
│  │  • Context-aware recommendations                                      │   │
│  │  • Uses: news_ingestion, vector_store                                 │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        OPTIMIZATION & VALIDATION LAYER                           │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                   backtest_engine.py                                   │   │
│  │  • Historical strategy validation                                     │   │
│  │  • Performance metrics calculation                                    │   │
│  │  • Risk-adjusted returns                                              │   │
│  │  • Uses: strategy_ensemble, risk_manager                              │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                 strategy_optimizer.py                                  │   │
│  │  • Parameter optimization                                             │   │
│  │  • Genetic algorithm optimization                                     │   │
│  │  • Strategy improvement                                               │   │
│  │  • Uses: backtest_engine                                              │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │              walk_forward_optimizer.py                                 │   │
│  │  • Rolling optimization and testing                                   │   │
│  │  • Robustness validation                                              │   │
│  │  • Overfitting detection                                              │   │
│  │  • Uses: strategy_optimizer, backtest_engine                          │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                        │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                monte_carlo_engine.py                                   │   │
│  │  • Portfolio risk simulation                                          │   │
│  │  • Value at Risk calculation                                          │   │
│  │  • Scenario analysis                                                  │   │
│  │  • Uses: portfolio_allocation_engine                                  │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## Key Component Dependencies

### Core Dependencies (Bottom-Up)

1. **Foundation Layer**
   - `market_data_loader.py` → No dependencies (data source)
   - `technical_indicators.py` → Depends on market_data_loader
   - `breakout_detector.py` → Depends on market_data_loader

2. **Analysis Layer**
   - `market_regime_detector.py` → Depends on technical_indicators
   - `stock_scanner.py` → Depends on technical_indicators, breakout_detector
   - `stock_scoring_model.py` → Depends on technical_indicators

3. **Strategy Layer**
   - `strategy_ensemble_engine.py` → Depends on technical_indicators, market_regime_detector

4. **Portfolio Layer**
   - `core_portfolio_engine.py` → Depends on technical_indicators, market_regime_detector
   - `risk_manager.py` → Depends on technical_indicators
   - `portfolio_allocation_engine.py` → Depends on core_portfolio_engine, stock_scanner

5. **AI Decision Layer**
   - `trading_decision_agent.py` → Depends on stock_scanner, market_regime_detector, risk_manager
   - `portfolio_advisor_agent.py` → Depends on ALL portfolio engines, strategy_ensemble

6. **Optimization Layer**
   - `backtest_engine.py` → Depends on strategy_ensemble, risk_manager
   - `strategy_optimizer.py` → Depends on backtest_engine
   - `walk_forward_optimizer.py` → Depends on strategy_optimizer
   - `monte_carlo_engine.py` → Depends on portfolio_allocation_engine

## Data Flow Patterns

### Pattern 1: Technical Analysis Flow
```
Raw Price Data → Technical Indicators → Stock Scanner → Trading Decisions
```

### Pattern 2: Portfolio Construction Flow
```
Technical Indicators → Core Portfolio Engine → Portfolio Allocation → Risk Management
```

### Pattern 3: Strategy Validation Flow
```
Strategy Ensemble → Backtest Engine → Strategy Optimizer → Walk Forward Validation
```

### Pattern 4: AI Decision Flow
```
All Components → Portfolio Advisor Agent → Final Recommendations
```

## Component Interaction Matrix

| Component | Uses | Used By | Key Outputs |
|-----------|------|---------|-------------|
| market_data_loader | None | technical_indicators, breakout_detector | OHLCV data |
| technical_indicators | market_data_loader | stock_scanner, core_portfolio, strategy_ensemble | Technical features |
| breakout_detector | market_data_loader | stock_scanner | Breakout signals |
| market_regime_detector | technical_indicators | strategy_ensemble, core_portfolio, trading_agent | Market regime |
| stock_scanner | technical_indicators, breakout_detector | portfolio_allocation, trading_agent | Stock opportunities |
| strategy_ensemble | technical_indicators, market_regime | portfolio_advisor, backtest_engine | Trading signals |
| core_portfolio_engine | technical_indicators, market_regime | portfolio_allocation, portfolio_advisor | Core candidates |
| portfolio_allocation | core_portfolio, stock_scanner | portfolio_advisor, monte_carlo | Portfolio weights |
| risk_manager | technical_indicators | trading_agent, backtest_engine | Risk metrics |
| trading_decision_agent | stock_scanner, market_regime, risk_manager | portfolio_advisor | Trading decisions |
| portfolio_advisor_agent | ALL engines | End user | Investment advice |
| backtest_engine | strategy_ensemble, risk_manager | strategy_optimizer | Performance metrics |
| strategy_optimizer | backtest_engine | walk_forward_optimizer | Optimal parameters |
| monte_carlo_engine | portfolio_allocation | portfolio_advisor | Risk projections |

## Execution Order for Complete Analysis

### Sequential Execution (Required Order)
1. **Data Collection**
   - market_data_loader.py
   - news_ingestion.py

2. **Feature Engineering**
   - technical_indicators.py
   - breakout_detector.py
   - market_regime_detector.py

3. **Analysis & Scoring**
   - stock_scanner.py
   - stock_scoring_model.py
   - strategy_ensemble_engine.py

4. **Portfolio Construction**
   - core_portfolio_engine.py
   - risk_manager.py
   - portfolio_allocation_engine.py

5. **AI Decision Making**
   - trading_decision_agent.py
   - trading_rag_integration.py
   - portfolio_advisor_agent.py (Master)

### Parallel Execution (Can Run Simultaneously)
- technical_indicators.py & breakout_detector.py (both use raw data)
- stock_scanner.py & stock_scoring_model.py (both use technical indicators)
- backtest_engine.py & monte_carlo_engine.py (validation components)

## Configuration Dependencies

### Environment Variables Required
```
DATA_DIR=data/raw
NEWS_API_KEY=your_news_api_key
OPENAI_API_KEY=your_openai_key (for RAG)
```

### File Dependencies
```
data/raw/*.csv (stock price data)
config/config.yaml (system configuration)
models/*.pkl (trained ML models)
```

## Error Handling & Fallbacks

### Component Failure Handling
1. **Data Source Failure**: Fallback to cached data
2. **Technical Indicator Failure**: Use subset of available indicators
3. **ML Model Failure**: Fallback to rule-based scoring
4. **News API Failure**: Continue without sentiment analysis
5. **Strategy Ensemble Failure**: Use individual strategy signals

### Graceful Degradation
- System continues to operate with reduced functionality
- Missing components trigger warnings, not failures
- Default values used when calculations fail
- Comprehensive logging for debugging

This component relationship structure ensures the system is robust, scalable, and maintainable while providing clear understanding of how each piece fits into the overall workflow.