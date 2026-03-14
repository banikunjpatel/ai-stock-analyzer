# AI Stock Portfolio Advisor - Frontend

A Streamlit-based web interface for the AI Stock Analyzer system.

## Features

### 📊 Portfolio Analysis
- **Capital Input**: Set your total investment capital
- **Portfolio Editor**: Add/edit your current stock holdings
- **AI Analysis**: Get comprehensive portfolio recommendations
- **Enhanced Visualizations**:
  - 🥧 **Portfolio Allocation Pie Charts**: Core and satellite portfolio distributions
  - 📊 **Trading Actions Bar Chart**: BUY/HOLD/SELL counts visualization
  - 📈 **Risk-Return Scatter Plot**: Individual stock risk-return profiles
  - ⚠️ **Portfolio Risk Summary**: Capital used, expected return, risk score, diversification
- **🎲 Monte Carlo Risk Analysis**: Advanced risk simulation with:
  - **Probability of Loss**: Statistical chance of negative returns
  - **Expected Portfolio Return**: Average return across thousands of simulations
  - **Worst Case Drawdown**: Maximum potential loss scenarios
  - **Return Distribution Histogram**: Visual range of possible outcomes
  - **Risk Metrics**: VaR, Sharpe ratio, Sortino ratio calculations
  - **Interactive Controls**: Configurable simulation count (1K-10K runs)
- **Results Display**: View market regime, core/satellite portfolios, and trading actions

### 🌍 Market Overview
- **Market Regime**: Current market conditions (Bull/Bear/Sideways)
- **Enhanced Analytics**:
  - 🎯 **Confidence Gauge**: Interactive gauge showing regime confidence
  - 📈 **Volatility Trend**: 30-day volatility trend visualization
  - 🎯 **Market Health Radar**: Multi-dimensional market health indicators
  - 📅 **Regime Timeline**: Historical market regime changes
  - 💹 **Risk-Return Expectations**: Strategy-based return projections
- **Trading Strategy**: Regime-based investment recommendations
- **Market Alerts**: Automated warnings for high volatility and low confidence

### 🔍 Stock Scanner
- **Top Opportunities**: AI-ranked stock recommendations
- **Enhanced Visualizations**:
  - 📊 **Score Distribution Histogram**: Distribution of AI scores across stocks
  - 🎯 **Signal Distribution Pie Chart**: Trading signals breakdown
  - 💰 **Price vs Score Scatter Plot**: Correlation between price and AI score
  - 🏆 **Top Performers Bar Chart**: Top 10 stocks by AI score
  - 🌡️ **Market Sentiment Analysis**: Overall market sentiment gauge
- **Trading Insights**: Automated market condition analysis
- **Price Analytics**: Price range and category analysis

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r frontend/requirements.txt
   ```

2. **Start API Server** (required):
   ```bash
   python -m uvicorn api.main:app --reload
   ```

3. **Launch Frontend**:
   ```bash
   python run_frontend.py
   ```
   
   Or directly with Streamlit:
   ```bash
   streamlit run frontend/app.py
   ```

## Usage

### Portfolio Analysis Workflow

1. **Set Capital**: Enter your total investment amount
2. **Add Holdings**: Use the data editor to input your current stocks:
   - Symbol: Stock symbol (e.g., TCS, INFY, RELIANCE)
   - Quantity: Number of shares owned
   - Average Price: Your average purchase price per share
3. **Analyze**: Click "Analyze Portfolio" for AI recommendations
4. **Review Results**:
   - Market regime and confidence
   - Core portfolio recommendations (stable, long-term holdings)
   - Satellite portfolio recommendations (growth opportunities)
   - BUY/HOLD/SELL actions for existing holdings

### Market Overview

- View current market conditions
- Understand market regime (Bull/Bear/Sideways)
- Get regime-based investment strategies
- Monitor market volatility and momentum

### Stock Scanner

- Browse top-ranked stock opportunities
- Filter by number of results (5-20 stocks)
- View comprehensive scoring and signals
- Analyze market sentiment through signal distribution

## API Integration

The frontend connects to the AI Stock Analyzer API:

- **Portfolio Advice**: `POST /api/v1/portfolio/advice`
- **Market Regime**: `GET /api/v1/market/regime`
- **Stock Scanner**: `GET /api/v1/scanner/top-stocks`

## Configuration

Default API URL: `http://localhost:8000`

To change the API URL, modify the `API_BASE_URL` variable in `app.py`.

## Screenshots

### Portfolio Analysis
- Clean interface for capital and portfolio input
- Dynamic data editor for stock holdings
- **NEW**: Portfolio allocation pie charts for core and satellite portfolios
- **NEW**: Trading actions bar chart showing BUY/HOLD/SELL distribution
- **NEW**: Risk-return scatter plot for individual stock analysis
- **NEW**: Comprehensive portfolio risk summary with metrics
- **NEW**: 🎲 **Monte Carlo Risk Analysis** with:
  - Interactive simulation controls (1K-10K simulations)
  - Probability of loss calculations
  - Expected return distributions
  - Worst-case drawdown analysis
  - Return outcome histograms
  - Advanced risk metrics (VaR, Sharpe, Sortino ratios)
  - Automated risk assessment and recommendations
- Comprehensive AI analysis results

### Market Overview
- Real-time market regime detection
- **NEW**: Interactive confidence gauge with color-coded levels
- **NEW**: 30-day volatility trend visualization
- **NEW**: Market health radar chart with multiple indicators
- **NEW**: Historical regime timeline showing market changes
- **NEW**: Risk-return expectations by strategy
- **NEW**: Automated market alerts and warnings
- Strategy recommendations based on market conditions

### Stock Scanner
- Top stock opportunities with scores and signals
- **NEW**: Enhanced score distribution histogram
- **NEW**: Interactive signal distribution pie chart
- **NEW**: Price vs score correlation scatter plot
- **NEW**: Top performers bar chart with color-coded signals
- **NEW**: Market sentiment analysis with automated insights
- **NEW**: Price range and category analytics
- Interactive charts and visualizations
- Market sentiment analysis

## Technical Details

- **Framework**: Streamlit 1.28+
- **Charts**: Plotly for interactive visualizations
- **Data**: Pandas for data manipulation
- **API**: Requests for backend communication
- **Responsive**: Works on desktop and mobile browsers

## Troubleshooting

### Common Issues

1. **API Connection Error**:
   - Ensure API server is running on `http://localhost:8000`
   - Check firewall settings
   - Verify API endpoints are accessible

2. **Portfolio Analysis Fails**:
   - Check stock symbols are valid (use NSE symbols)
   - Ensure quantity and price values are positive
   - Verify API server has market data

3. **Scanner Takes Long Time**:
   - Scanner fetches real-time data, may take 30-60 seconds
   - Reduce number of stocks if needed
   - Check internet connection

### Performance Tips

- Use valid NSE stock symbols (TCS, INFY, RELIANCE, etc.)
- Keep portfolio size reasonable (< 20 stocks)
- Refresh scanner results periodically for latest data
- Ensure stable internet connection for real-time data

## Development

To modify the frontend:

1. Edit `frontend/app.py`
2. Add new pages or features as needed
3. Update requirements if adding new dependencies
4. Test with the API server running

The frontend is modular with separate functions for each page and feature.