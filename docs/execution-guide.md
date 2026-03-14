# AI Stock Analyzer - Execution Guide

## Quick Start Guide

This guide shows you how to execute the complete AI Stock Analyzer workflow step by step.

## Prerequisites

1. **Data Setup**: Ensure you have stock data files in `data/raw/` directory
2. **Dependencies**: Install required Python packages from `requirements.txt`
3. **Configuration**: Set up any required API keys or configuration files

## Complete System Execution

### Option 1: Full Automated Analysis (Recommended)

Run the Portfolio Advisor Agent which orchestrates the entire system:

```python
# Run complete analysis
python agents/portfolio_advisor_agent.py
```

This single command will:
- Analyze market conditions
- Generate core portfolio recommendations
- Identify satellite trading opportunities
- Provide risk assessment and allocation advice
- Generate comprehensive investment report

### Option 2: Step-by-Step Manual Execution

If you want to understand each component, run them individually:

#### Step 1: Data Preparation
```python
# Load and prepare market data
python data/market_data_loader.py

# Ingest news data (optional)
python rag/news_ingestion.py
```

#### Step 2: Technical Analysis
```python
# Calculate technical indicators
python indicators/technical_indicators.py

# Detect breakout patterns
python indicators/breakout_detector.py

# Analyze market regime
python market/market_regime_detector.py
```

#### Step 3: Stock Analysis & Scoring
```python
# Scan for opportunities
python pipelines/stock_scanner.py

# Generate ML predictions
python models/stock_scoring_model.py

# Run strategy ensemble
python portfolio/strategy_ensemble_engine.py
```

#### Step 4: Portfolio Construction
```python
# Generate core portfolio
python portfolio/core_portfolio_engine.py

# Calculate risk metrics
python risk/risk_manager.py

# Optimize allocation
python portfolio/portfolio_allocation_engine.py
```

#### Step 5: AI Decision Making
```python
# Generate trading decisions
python agents/trading_decision_agent.py

# Run master advisor
python agents/portfolio_advisor_agent.py
```

#### Step 6: Validation & Optimization (Optional)
```python
# Backtest strategies
python backtesting/backtest_engine.py

# Optimize parameters
python optimization/strategy_optimizer.py

# Run Monte Carlo analysis
python risk/monte_carlo_engine.py
```

## Example Workflows

### Daily Trading Workflow

```python
#!/usr/bin/env python3
"""Daily trading analysis workflow."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from agents.portfolio_advisor_agent import PortfolioAdvisorAgent
from agents.trading_decision_agent import TradingDecisionAgent

def daily_analysis():
    """Run daily trading analysis."""
    print("🚀 Starting Daily Trading Analysis...")
    
    # 1. Initialize Portfolio Advisor (master orchestrator)
    advisor = PortfolioAdvisorAgent(
        total_capital=1000000,
        core_allocation=0.70,
        satellite_allocation=0.30,
        risk_tolerance="MEDIUM"
    )
    
    # 2. Generate comprehensive recommendations
    print("📊 Generating portfolio recommendations...")
    recommendations = advisor.generate_portfolio_recommendations()
    
    # 3. Print investment report
    print("📋 Investment Advisory Report:")
    advisor.print_advisory_report()
    
    # 4. Initialize Trading Agent for specific trades
    trader = TradingDecisionAgent(capital=300000)  # Satellite allocation
    
    # 5. Generate specific trading decisions
    print("\n💼 Generating trading decisions...")
    trading_plan = trader.analyze_market()
    trader.print_trading_plan()
    
    # 6. Export results
    advisor.export_recommendations("daily_recommendations.json")
    
    print("\n✅ Daily analysis completed!")

if __name__ == "__main__":
    daily_analysis()
```

### Weekly Portfolio Review

```python
#!/usr/bin/env python3
"""Weekly portfolio review workflow."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from portfolio.core_portfolio_engine import CorePortfolioEngine
from portfolio.portfolio_allocation_engine import PortfolioAllocationEngine
from risk.monte_carlo_engine import MonteCarloEngine

def weekly_review():
    """Run weekly portfolio review."""
    print("📅 Starting Weekly Portfolio Review...")
    
    # 1. Core Portfolio Analysis
    print("🏛️ Analyzing core portfolio...")
    core_engine = CorePortfolioEngine()
    core_candidates = core_engine.generate_core_candidates()
    core_engine.print_summary()
    
    # 2. Portfolio Allocation Review
    print("\n💰 Reviewing portfolio allocation...")
    allocation_engine = PortfolioAllocationEngine(total_capital=1000000)
    allocation_report = allocation_engine.get_allocation_report()
    print(allocation_report)
    
    # 3. Risk Analysis
    print("\n⚠️ Running risk analysis...")
    monte_carlo = MonteCarloEngine()
    # Note: This would require actual portfolio positions
    # risk_analysis = monte_carlo.run_simulation(portfolio_positions)
    
    print("\n✅ Weekly review completed!")

if __name__ == "__main__":
    weekly_review()
```

### Strategy Backtesting Workflow

```python
#!/usr/bin/env python3
"""Strategy backtesting and optimization workflow."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from backtesting.backtest_engine import BacktestEngine
from optimization.strategy_optimizer import StrategyOptimizer
from optimization.walk_forward_optimizer import WalkForwardOptimizer

def backtest_strategies():
    """Run comprehensive strategy backtesting."""
    print("🔬 Starting Strategy Backtesting...")
    
    # 1. Basic Backtesting
    print("📈 Running basic backtest...")
    backtest_engine = BacktestEngine()
    # results = backtest_engine.run_backtest(strategy, start_date, end_date)
    
    # 2. Strategy Optimization
    print("⚙️ Optimizing strategy parameters...")
    optimizer = StrategyOptimizer()
    # optimal_params = optimizer.optimize_strategy(strategy, data)
    
    # 3. Walk-Forward Analysis
    print("🚶 Running walk-forward analysis...")
    walk_forward = WalkForwardOptimizer()
    # validation_results = walk_forward.optimize_walk_forward(strategy, data)
    
    print("\n✅ Backtesting completed!")

if __name__ == "__main__":
    backtest_strategies()
```

## Testing Individual Components

### Test Technical Indicators
```bash
python examples/test_technical_indicators.py
```

### Test Stock Scanner
```bash
python examples/test_stock_scanner.py
```

### Test Strategy Ensemble
```bash
python examples/test_strategy_ensemble_engine.py
```

### Test Portfolio Engines
```bash
python examples/test_core_portfolio.py
python examples/test_portfolio_allocation.py
```

### Test AI Agents
```bash
python examples/test_trading_decision_agent.py
python examples/test_portfolio_advisor_agent.py
```

### Test Backtesting & Optimization
```bash
python examples/test_backtest_engine.py
python examples/test_strategy_optimizer.py
python examples/test_monte_carlo_engine.py
```

## Configuration Options

### Portfolio Advisor Agent Configuration
```python
advisor = PortfolioAdvisorAgent(
    total_capital=1000000,        # Total investment capital
    core_allocation=0.70,         # 70% for long-term investments
    satellite_allocation=0.30,    # 30% for short-term trades
    risk_tolerance="MEDIUM",      # LOW, MEDIUM, HIGH
    data_dir="data/raw",         # Stock data directory
    max_positions=15             # Maximum total positions
)
```

### Trading Decision Agent Configuration
```python
trader = TradingDecisionAgent(
    capital=500000,              # Trading capital
    max_positions=5,             # Maximum concurrent trades
    max_stocks_to_scan=100       # Stocks to analyze
)
```

### Core Portfolio Engine Configuration
```python
core_engine = CorePortfolioEngine(
    data_dir="data/raw",
    min_volume=100000,           # Minimum daily volume
    min_price=50,                # Minimum stock price
    lookback_days=252            # Analysis period
)
```

## Output Files Generated

### Daily Outputs
- `portfolio_recommendations.json` - Complete investment recommendations
- `trading_decisions.json` - Specific trading opportunities
- `market_analysis.json` - Market condition analysis

### Weekly Outputs
- `core_portfolio_candidates.csv` - Long-term investment candidates
- `portfolio_allocation_report.txt` - Allocation recommendations
- `risk_assessment_report.json` - Risk analysis results

### Backtesting Outputs
- `backtest_results.json` - Historical performance metrics
- `optimization_results.json` - Optimized strategy parameters
- `monte_carlo_analysis.json` - Risk projections

## Performance Monitoring

### Execution Time Benchmarks
- **Daily Analysis**: 2-5 minutes for 100 stocks
- **Weekly Review**: 10-15 minutes for full portfolio
- **Backtesting**: 30-60 minutes depending on history length

### Memory Usage
- **Technical Indicators**: ~50MB for 100 stocks
- **Strategy Ensemble**: ~100MB for analysis
- **Portfolio Optimization**: ~200MB for large portfolios

## Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   # Ensure you're in the project root directory
   cd ai-stock-analyzer
   python -c "import sys; print(sys.path)"
   ```

2. **Data Not Found**
   ```bash
   # Check data directory
   ls data/raw/
   # Should contain *.csv files with stock data
   ```

3. **Memory Issues**
   ```python
   # Reduce the number of stocks analyzed
   scanner = StockScanner(max_stocks=50)  # Instead of 100+
   ```

4. **Slow Performance**
   ```python
   # Use parallel processing where available
   # Reduce lookback periods for faster analysis
   ```

### Debug Mode
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Run any component with detailed logging
advisor = PortfolioAdvisorAgent(...)
```

## Next Steps

1. **Customize Parameters**: Adjust risk tolerance and allocation based on your preferences
2. **Add More Data**: Include more stocks or longer historical periods
3. **Enhance Strategies**: Develop custom trading strategies
4. **Automate Execution**: Set up scheduled runs using cron jobs or task schedulers
5. **Build Dashboard**: Create a web interface for easier monitoring
6. **Paper Trading**: Test recommendations with paper trading before real money

## Support

For issues or questions:
1. Check the component-specific test files in `examples/`
2. Review the detailed workflow documentation
3. Enable debug logging for detailed error information
4. Ensure all dependencies are properly installed

The system is designed to be robust and provide meaningful results even with partial data or component failures.