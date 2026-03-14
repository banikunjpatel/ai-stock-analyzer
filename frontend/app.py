#!/usr/bin/env python3
"""
AI Stock Portfolio Advisor - Streamlit Frontend

This Streamlit application provides a user-friendly interface for the AI Stock Analyzer,
allowing users to input their portfolio and get AI-powered investment advice.
"""

import streamlit as st
import pandas as pd
import requests
import json
from datetime import datetime
from typing import Dict, Any, List
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# API Configuration
API_BASE_URL = "http://localhost:8000"
PORTFOLIO_ADVICE_ENDPOINT = "/api/v1/portfolio/advice"
MARKET_REGIME_ENDPOINT = "/api/v1/market/regime"
SCANNER_ENDPOINT = "/api/v1/scanner/top-stocks"

# Page configuration
st.set_page_config(
    page_title="AI Stock Portfolio Advisor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main Streamlit application."""
    
    # Title and header
    st.title("📈 AI Stock Portfolio Advisor")
    st.markdown("---")
    st.markdown("**Get AI-powered portfolio analysis and investment recommendations**")
    
    # Sidebar for navigation
    with st.sidebar:
        st.header("🎯 Navigation")
        page = st.selectbox(
            "Choose Analysis Type",
            ["Portfolio Analysis", "Market Overview", "Stock Scanner"]
        )
    
    if page == "Portfolio Analysis":
        portfolio_analysis_page()
    elif page == "Market Overview":
        market_overview_page()
    else:
        stock_scanner_page()

def portfolio_analysis_page():
    """Portfolio analysis page with capital input and portfolio table."""
    
    st.header("💼 Portfolio Analysis")
    
    # Section 1: Capital Input
    st.subheader("1. Investment Capital")
    capital = st.number_input(
        "Total Investment Capital (₹)",
        min_value=10000,
        value=500000,
        step=10000,
        help="Enter your total investment capital in Indian Rupees"
    )
    
    st.markdown("---")
    
    # Section 2: Existing Portfolio Table
    st.subheader("2. Current Portfolio Holdings")
    st.markdown("Add your existing stock holdings below:")
    
    # Initialize session state for portfolio data
    if 'portfolio_data' not in st.session_state:
        st.session_state.portfolio_data = pd.DataFrame({
            "symbol": ["TCS", "INFY"],
            "quantity": [50, 30],
            "avg_price": [3500.0, 1500.0]
        })
    
    # Portfolio data editor
    portfolio_df = st.data_editor(
        st.session_state.portfolio_data,
        column_config={
            "symbol": st.column_config.TextColumn(
                "Stock Symbol",
                help="Enter stock symbol (e.g., TCS, INFY, RELIANCE)",
                max_chars=20
            ),
            "quantity": st.column_config.NumberColumn(
                "Quantity",
                help="Number of shares owned",
                min_value=0,
                step=1
            ),
            "avg_price": st.column_config.NumberColumn(
                "Average Price (₹)",
                help="Average purchase price per share",
                min_value=0.0,
                step=0.01,
                format="₹%.2f"
            )
        },
        num_rows="dynamic",
        use_container_width=True
    )
    
    # Update session state
    st.session_state.portfolio_data = portfolio_df
    
    # Show portfolio summary
    if not portfolio_df.empty:
        total_investment = (portfolio_df['quantity'] * portfolio_df['avg_price']).sum()
        st.info(f"💰 **Current Portfolio Value**: ₹{total_investment:,.2f}")
    
    st.markdown("---")
    
    # Section 3: Analyze Button
    st.subheader("3. AI Analysis")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        analyze_button = st.button(
            "🤖 Analyze Portfolio",
            type="primary",
            use_container_width=True,
            help="Get AI-powered portfolio analysis and recommendations"
        )
    
    if analyze_button:
        if portfolio_df.empty:
            st.warning("⚠️ Please add at least one stock to your portfolio before analyzing.")
        else:
            analyze_portfolio(capital, portfolio_df)

def analyze_portfolio(capital: float, portfolio_df: pd.DataFrame):
    """Analyze portfolio using the API and display results."""
    
    with st.spinner("🔄 Analyzing your portfolio with AI..."):
        try:
            # Convert dataframe to API format
            portfolio = portfolio_df.to_dict("records")
            
            # Prepare API request
            request_data = {
                "capital": capital,
                "portfolio": portfolio
            }
            
            # Send request to API
            url = f"{API_BASE_URL}{PORTFOLIO_ADVICE_ENDPOINT}"
            response = requests.post(url, json=request_data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                display_portfolio_results(result)
            else:
                st.error(f"❌ API Error: {response.status_code}")
                st.error(f"Details: {response.text}")
                
        except requests.exceptions.ConnectionError:
            st.error("❌ Could not connect to AI Stock Analyzer API")
            st.error("Please ensure the API server is running on http://localhost:8000")
        except Exception as e:
            st.error(f"❌ Analysis failed: {str(e)}")

def display_portfolio_results(result: Dict[str, Any]):
    """Display portfolio analysis results with enhanced charts."""
    
    st.success("✅ Portfolio analysis completed!")
    
    # Market Regime Section
    st.markdown("---")
    st.subheader("🌍 Market Regime")
    
    market_regime = result.get("market_regime", {})
    regime = market_regime.get("regime", "UNKNOWN")
    confidence = market_regime.get("confidence", 0.0)
    
    # Color code regime
    if regime == "BULL":
        regime_color = "🟢"
        regime_desc = "Bullish market conditions"
    elif regime == "BEAR":
        regime_color = "🔴"
        regime_desc = "Bearish market conditions"
    else:
        regime_color = "🟡"
        regime_desc = "Sideways market conditions"
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Current Regime", f"{regime_color} {regime}", regime_desc)
    with col2:
        st.metric("Confidence", f"{confidence:.1%}")
    
    # Portfolio Allocation Charts Section
    st.markdown("---")
    st.subheader("📊 Portfolio Allocation Analysis")
    
    core_portfolio = result.get("core_portfolio", [])
    satellite_portfolio = result.get("satellite_portfolio", [])
    
    if core_portfolio or satellite_portfolio:
        col1, col2 = st.columns(2)
        
        # Core Portfolio Pie Chart
        with col1:
            if core_portfolio:
                st.markdown("#### 🎯 Core Portfolio Allocation")
                core_df = pd.DataFrame(core_portfolio)
                
                fig_core = px.pie(
                    core_df,
                    values='allocation',
                    names='symbol',
                    title="Core Portfolio Distribution",
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig_core.update_traces(textposition='inside', textinfo='percent+label')
                fig_core.update_layout(height=400)
                st.plotly_chart(fig_core, use_container_width=True)
            else:
                st.info("No core portfolio data for chart")
        
        # Satellite Portfolio Pie Chart
        with col2:
            if satellite_portfolio:
                st.markdown("#### 🚀 Satellite Portfolio Allocation")
                satellite_df = pd.DataFrame(satellite_portfolio)
                
                fig_satellite = px.pie(
                    satellite_df,
                    values='allocation',
                    names='symbol',
                    title="Satellite Portfolio Distribution",
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig_satellite.update_traces(textposition='inside', textinfo='percent+label')
                fig_satellite.update_layout(height=400)
                st.plotly_chart(fig_satellite, use_container_width=True)
            else:
                st.info("No satellite portfolio data for chart")
    
    # Portfolio Tables Section
    st.markdown("---")
    st.subheader("📋 Detailed Portfolio Recommendations")
    
    col1, col2 = st.columns(2)
    
    # Core Portfolio Table
    with col1:
        st.markdown("#### 🎯 Core Portfolio")
        if core_portfolio:
            core_df = pd.DataFrame(core_portfolio)
            st.dataframe(
                core_df,
                column_config={
                    "symbol": "Symbol",
                    "allocation": st.column_config.NumberColumn(
                        "Allocation (%)",
                        format="%.1f%%"
                    ),
                    "target_amount": st.column_config.NumberColumn(
                        "Amount (₹)",
                        format="₹%.0f"
                    ),
                    "rationale": "Rationale"
                },
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No core portfolio recommendations")
    
    # Satellite Portfolio Table
    with col2:
        st.markdown("#### 🚀 Satellite Portfolio")
        if satellite_portfolio:
            satellite_df = pd.DataFrame(satellite_portfolio)
            st.dataframe(
                satellite_df,
                column_config={
                    "symbol": "Symbol",
                    "allocation": st.column_config.NumberColumn(
                        "Allocation (%)",
                        format="%.1f%%"
                    ),
                    "target_amount": st.column_config.NumberColumn(
                        "Amount (₹)",
                        format="₹%.0f"
                    ),
                    "rationale": "Rationale"
                },
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No satellite portfolio recommendations")
    
    # Trading Actions Section with Bar Chart
    st.markdown("---")
    st.subheader("📊 Trading Recommendations")
    
    buy_recommendations = result.get("buy", [])
    hold_recommendations = result.get("hold", [])
    sell_recommendations = result.get("sell", [])
    
    # Trading Actions Bar Chart
    action_counts = {
        "BUY": len(buy_recommendations),
        "HOLD": len(hold_recommendations),
        "SELL": len(sell_recommendations)
    }
    
    if sum(action_counts.values()) > 0:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            # Action counts metrics
            st.metric("🟢 BUY Actions", action_counts["BUY"])
            st.metric("🟡 HOLD Actions", action_counts["HOLD"])
            st.metric("🔴 SELL Actions", action_counts["SELL"])
        
        with col2:
            # Bar chart of trading actions
            actions_df = pd.DataFrame(list(action_counts.items()), columns=['Action', 'Count'])
            
            fig_actions = px.bar(
                actions_df,
                x='Action',
                y='Count',
                title="Trading Actions Distribution",
                color='Action',
                color_discrete_map={
                    'BUY': '#28a745',
                    'HOLD': '#ffc107',
                    'SELL': '#dc3545'
                }
            )
            fig_actions.update_layout(
                height=300,
                showlegend=False,
                xaxis_title="Trading Action",
                yaxis_title="Number of Stocks"
            )
            st.plotly_chart(fig_actions, use_container_width=True)
    
    # Detailed Trading Actions
    col1, col2, col3 = st.columns(3)
    
    # BUY recommendations
    with col1:
        st.markdown("#### 🟢 BUY Recommendations")
        if buy_recommendations:
            for stock in buy_recommendations:
                st.success(f"**{stock.get('symbol', 'N/A')}**")
                st.write(f"Reason: {stock.get('reason', 'Strong fundamentals')}")
        else:
            st.info("No buy recommendations")
    
    # HOLD recommendations
    with col2:
        st.markdown("#### 🟡 HOLD Recommendations")
        if hold_recommendations:
            for stock in hold_recommendations:
                st.warning(f"**{stock.get('symbol', 'N/A')}**")
                st.write(f"Reason: {stock.get('reason', 'Maintain position')}")
        else:
            st.info("No hold recommendations")
    
    # SELL recommendations
    with col3:
        st.markdown("#### 🔴 SELL Recommendations")
        if sell_recommendations:
            for stock in sell_recommendations:
                st.error(f"**{stock.get('symbol', 'N/A')}**")
                st.write(f"Reason: {stock.get('reason', 'Risk management')}")
        else:
            st.info("No sell recommendations")
    
    # Portfolio Risk Summary Section
    st.markdown("---")
    st.subheader("⚠️ Portfolio Risk Summary")
    
    # Calculate or extract risk metrics
    capital_used = calculate_capital_used(result, core_portfolio, satellite_portfolio)
    expected_return = calculate_expected_return(result, core_portfolio, satellite_portfolio)
    risk_score = calculate_risk_score(result, regime, confidence)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "💰 Capital Used",
            f"₹{capital_used:,.0f}",
            f"{(capital_used / result.get('total_capital', capital_used)) * 100:.1f}% of total"
        )
    
    with col2:
        st.metric(
            "📈 Expected Return",
            f"{expected_return:.1f}%",
            "Annual estimate"
        )
    
    with col3:
        risk_color = "🟢" if risk_score < 30 else "🟡" if risk_score < 70 else "🔴"
        st.metric(
            "⚠️ Portfolio Risk",
            f"{risk_color} {risk_score:.0f}/100",
            get_risk_description(risk_score)
        )
    
    with col4:
        diversification_score = calculate_diversification_score(core_portfolio, satellite_portfolio)
        div_color = "🟢" if diversification_score > 70 else "🟡" if diversification_score > 40 else "🔴"
        st.metric(
            "🎯 Diversification",
            f"{div_color} {diversification_score:.0f}/100",
            "Portfolio spread"
        )
    
    # Monte Carlo Risk Analysis Section
    st.markdown("---")
    st.subheader("🎲 Monte Carlo Risk Analysis")
    
    # Monte Carlo controls
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown("**Advanced risk simulation using Monte Carlo analysis**")
        st.write("Simulates thousands of possible portfolio outcomes to assess risk")
    
    with col2:
        num_simulations = st.selectbox(
            "Simulations",
            [1000, 5000, 10000],
            index=1,
            help="Number of Monte Carlo simulations to run"
        )
    
    with col3:
        run_monte_carlo = st.button(
            "🎲 Run Analysis",
            type="secondary",
            help="Run Monte Carlo risk simulation"
        )
    
    # Run Monte Carlo simulation
    if run_monte_carlo:
        with st.spinner("🔄 Running Monte Carlo simulation..."):
            try:
                monte_carlo_results = run_monte_carlo_simulation(
                    core_portfolio, 
                    satellite_portfolio, 
                    capital_used,
                    num_simulations
                )
                
                if monte_carlo_results:
                    display_monte_carlo_results(monte_carlo_results)
                else:
                    st.warning("⚠️ Could not run Monte Carlo simulation with current portfolio data")
                    
            except Exception as e:
                st.error(f"❌ Monte Carlo simulation failed: {str(e)}")
                st.info("💡 This feature requires historical trade data for accurate simulation")
    
    # Show sample Monte Carlo results if no simulation run
    else:
        st.info("💡 Click 'Run Analysis' to perform Monte Carlo risk simulation on your portfolio")
        
        # Show what Monte Carlo analysis provides
        with st.expander("📊 What does Monte Carlo analysis show?"):
            st.write("""
            **Monte Carlo simulation provides:**
            
            • **Probability of Loss**: Chance of losing money over the investment period
            • **Expected Portfolio Return**: Average return across all simulated scenarios  
            • **Worst Case Drawdown**: Maximum potential loss in adverse scenarios
            • **Return Distribution**: Histogram showing range of possible outcomes
            • **Value at Risk (VaR)**: Potential loss at 95% and 99% confidence levels
            • **Risk-Adjusted Metrics**: Sharpe and Sortino ratios for risk assessment
            
            This analysis helps you understand the range of possible outcomes and make informed decisions about portfolio risk.
            """)
    
    # Risk Analysis Chart
    if capital_used > 0:
        st.markdown("#### 📊 Risk-Return Analysis")
        
        # Create risk-return scatter plot
        portfolio_data = []
        
        # Add core portfolio stocks
        for stock in core_portfolio:
            portfolio_data.append({
                'Symbol': stock.get('symbol', 'Unknown'),
                'Type': 'Core',
                'Allocation': stock.get('allocation', 0),
                'Expected_Return': stock.get('expected_return', expected_return * 0.8),  # Conservative estimate
                'Risk_Score': stock.get('risk_score', risk_score * 0.7)  # Lower risk for core
            })
        
        # Add satellite portfolio stocks
        for stock in satellite_portfolio:
            portfolio_data.append({
                'Symbol': stock.get('symbol', 'Unknown'),
                'Type': 'Satellite',
                'Allocation': stock.get('allocation', 0),
                'Expected_Return': stock.get('expected_return', expected_return * 1.2),  # Higher return potential
                'Risk_Score': stock.get('risk_score', risk_score * 1.3)  # Higher risk for satellite
            })
        
        if portfolio_data:
            risk_df = pd.DataFrame(portfolio_data)
            
            fig_risk = px.scatter(
                risk_df,
                x='Risk_Score',
                y='Expected_Return',
                size='Allocation',
                color='Type',
                hover_name='Symbol',
                title="Risk-Return Profile by Stock",
                labels={
                    'Risk_Score': 'Risk Score (0-100)',
                    'Expected_Return': 'Expected Return (%)',
                    'Allocation': 'Allocation (%)'
                },
                color_discrete_map={
                    'Core': '#1f77b4',
                    'Satellite': '#ff7f0e'
                }
            )
            fig_risk.update_layout(height=400)
            st.plotly_chart(fig_risk, use_container_width=True)
    
    # Additional insights
    if "insights" in result:
        st.markdown("---")
        st.subheader("💡 AI Insights")
        st.info(result["insights"])

def calculate_capital_used(result: Dict[str, Any], core_portfolio: List, satellite_portfolio: List) -> float:
    """Calculate total capital used in recommendations."""
    total_used = 0.0
    
    for stock in core_portfolio:
        total_used += stock.get('target_amount', 0)
    
    for stock in satellite_portfolio:
        total_used += stock.get('target_amount', 0)
    
    return total_used

def calculate_expected_return(result: Dict[str, Any], core_portfolio: List, satellite_portfolio: List) -> float:
    """Calculate weighted expected return."""
    # Base return estimates based on market regime
    market_regime = result.get("market_regime", {})
    regime = market_regime.get("regime", "SIDEWAYS")
    
    if regime == "BULL":
        base_return = 15.0  # 15% in bull market
    elif regime == "BEAR":
        base_return = 5.0   # 5% in bear market
    else:
        base_return = 10.0  # 10% in sideways market
    
    # Adjust based on portfolio composition
    core_weight = len(core_portfolio) / max(len(core_portfolio) + len(satellite_portfolio), 1)
    satellite_weight = 1 - core_weight
    
    # Core portfolio: more conservative returns
    # Satellite portfolio: higher potential returns
    expected_return = (base_return * 0.8 * core_weight) + (base_return * 1.3 * satellite_weight)
    
    return expected_return

def calculate_risk_score(result: Dict[str, Any], regime: str, confidence: float) -> float:
    """Calculate portfolio risk score (0-100)."""
    base_risk = 50.0  # Base risk score
    
    # Adjust based on market regime
    if regime == "BULL":
        regime_risk = 30.0  # Lower risk in bull market
    elif regime == "BEAR":
        regime_risk = 70.0  # Higher risk in bear market
    else:
        regime_risk = 50.0  # Moderate risk in sideways market
    
    # Adjust based on confidence
    confidence_adjustment = (1 - confidence) * 20  # Lower confidence = higher risk
    
    # Calculate final risk score
    risk_score = (regime_risk + confidence_adjustment) / 2
    
    return min(max(risk_score, 0), 100)  # Clamp between 0-100

def calculate_diversification_score(core_portfolio: List, satellite_portfolio: List) -> float:
    """Calculate diversification score based on number of holdings."""
    total_holdings = len(core_portfolio) + len(satellite_portfolio)
    
    if total_holdings >= 15:
        return 90.0  # Excellent diversification
    elif total_holdings >= 10:
        return 75.0  # Good diversification
    elif total_holdings >= 6:
        return 60.0  # Moderate diversification
    elif total_holdings >= 3:
        return 40.0  # Limited diversification
    else:
        return 20.0  # Poor diversification

def run_monte_carlo_simulation(core_portfolio: List, satellite_portfolio: List, capital_used: float, num_simulations: int) -> Dict:
    """Run Monte Carlo simulation on portfolio data."""
    
    try:
        # Import Monte Carlo engine
        import sys
        from pathlib import Path
        
        # Add project root to path
        project_root = Path(__file__).parent.parent
        sys.path.append(str(project_root))
        
        from risk.monte_carlo_engine import MonteCarloEngine
        
        # Generate simulated trade data based on portfolio
        trades = generate_portfolio_trades(core_portfolio, satellite_portfolio)
        
        if not trades:
            return None
        
        # Initialize Monte Carlo engine
        monte_carlo = MonteCarloEngine(
            initial_capital=capital_used,
            num_simulations=num_simulations
        )
        
        # Run simulation
        results = monte_carlo.run_simulation(trades)
        
        # Add additional data for visualization
        results['final_capitals'] = monte_carlo.final_capitals
        results['max_drawdowns'] = monte_carlo.max_drawdowns
        results['simulation_count'] = num_simulations
        
        return results
        
    except Exception as e:
        st.error(f"Monte Carlo simulation error: {e}")
        return None

def generate_portfolio_trades(core_portfolio: List, satellite_portfolio: List) -> List[Dict]:
    """Generate simulated trade data for Monte Carlo analysis."""
    
    trades = []
    
    # Generate trades for core portfolio (more conservative)
    for stock in core_portfolio:
        symbol = stock.get('symbol', 'UNKNOWN')
        allocation = stock.get('allocation', 0)
        
        # Generate multiple trades per stock based on allocation
        num_trades = max(1, int(allocation / 5))  # More trades for higher allocation
        
        for _ in range(num_trades):
            # Core stocks: more conservative returns, lower volatility
            base_return = np.random.normal(8, 12)  # 8% mean, 12% std dev
            trades.append({
                'symbol': symbol,
                'profit_percent': base_return,
                'type': 'core'
            })
    
    # Generate trades for satellite portfolio (more aggressive)
    for stock in satellite_portfolio:
        symbol = stock.get('symbol', 'UNKNOWN')
        allocation = stock.get('allocation', 0)
        
        # Generate multiple trades per stock
        num_trades = max(1, int(allocation / 5))
        
        for _ in range(num_trades):
            # Satellite stocks: higher potential returns, higher volatility
            base_return = np.random.normal(12, 20)  # 12% mean, 20% std dev
            trades.append({
                'symbol': symbol,
                'profit_percent': base_return,
                'type': 'satellite'
            })
    
    # Ensure minimum number of trades for meaningful simulation
    while len(trades) < 20:
        # Add some random market trades
        market_return = np.random.normal(10, 15)
        trades.append({
            'symbol': 'MARKET',
            'profit_percent': market_return,
            'type': 'market'
        })
    
    return trades

def display_monte_carlo_results(results: Dict):
    """Display Monte Carlo simulation results with charts."""
    
    st.success("✅ Monte Carlo simulation completed!")
    
    # Key Risk Metrics
    st.markdown("#### 🎯 Key Risk Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        prob_loss = results.get('probability_of_loss', 0)
        loss_color = "🟢" if prob_loss < 20 else "🟡" if prob_loss < 40 else "🔴"
        st.metric(
            "Probability of Loss",
            f"{loss_color} {prob_loss:.1f}%",
            "Chance of negative return"
        )
    
    with col2:
        expected_return = results.get('average_return', 0)
        return_color = "🟢" if expected_return > 10 else "🟡" if expected_return > 0 else "🔴"
        st.metric(
            "Expected Return",
            f"{return_color} {expected_return:.1f}%",
            "Average simulated return"
        )
    
    with col3:
        worst_drawdown = results.get('worst_drawdown', 0)
        drawdown_color = "🟢" if worst_drawdown < 15 else "🟡" if worst_drawdown < 30 else "🔴"
        st.metric(
            "Worst Drawdown",
            f"{drawdown_color} {worst_drawdown:.1f}%",
            "Maximum potential loss"
        )
    
    with col4:
        sharpe_ratio = results.get('sharpe_ratio', 0)
        sharpe_color = "🟢" if sharpe_ratio > 1 else "🟡" if sharpe_ratio > 0.5 else "🔴"
        st.metric(
            "Sharpe Ratio",
            f"{sharpe_color} {sharpe_ratio:.2f}",
            "Risk-adjusted return"
        )
    
    # Simulation Results Charts
    st.markdown("#### 📊 Simulation Results")
    
    col1, col2 = st.columns(2)
    
    # Histogram of Returns
    with col1:
        if 'final_capitals' in results:
            final_capitals = results['final_capitals']
            initial_capital = results.get('initial_capital', 100000)
            
            # Convert to returns
            returns = [(capital - initial_capital) / initial_capital * 100 for capital in final_capitals]
            
            fig_hist = px.histogram(
                x=returns,
                nbins=50,
                title="Distribution of Portfolio Returns",
                labels={'x': 'Return (%)', 'y': 'Frequency'},
                color_discrete_sequence=['#1f77b4']
            )
            
            # Add vertical lines for key statistics
            fig_hist.add_vline(x=0, line_dash="dash", line_color="red", annotation_text="Break-even")
            fig_hist.add_vline(x=expected_return, line_dash="dash", line_color="green", annotation_text="Expected")
            
            fig_hist.update_layout(height=400)
            st.plotly_chart(fig_hist, use_container_width=True)
    
    # Drawdown Distribution
    with col2:
        if 'max_drawdowns' in results:
            drawdowns = results['max_drawdowns']
            
            fig_drawdown = px.histogram(
                x=drawdowns,
                nbins=30,
                title="Distribution of Maximum Drawdowns",
                labels={'x': 'Drawdown (%)', 'y': 'Frequency'},
                color_discrete_sequence=['#ff7f0e']
            )
            
            # Add vertical line for average drawdown
            avg_drawdown = results.get('avg_max_drawdown', 0)
            fig_drawdown.add_vline(x=avg_drawdown, line_dash="dash", line_color="red", annotation_text="Average")
            
            fig_drawdown.update_layout(height=400)
            st.plotly_chart(fig_drawdown, use_container_width=True)
    
    # Detailed Statistics
    st.markdown("#### 📈 Detailed Statistics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Return Statistics**")
        st.write(f"• Average Return: {results.get('average_return', 0):.2f}%")
        st.write(f"• Median Return: {results.get('median_return', 0):.2f}%")
        st.write(f"• Best Case: {results.get('best_return', 0):.2f}%")
        st.write(f"• Worst Case: {results.get('worst_return', 0):.2f}%")
        st.write(f"• Standard Deviation: {results.get('std_return', 0):.2f}%")
    
    with col2:
        st.markdown("**Risk Metrics**")
        st.write(f"• Value at Risk (95%): {results.get('var_95', 0):.2f}%")
        st.write(f"• Value at Risk (99%): {results.get('var_99', 0):.2f}%")
        st.write(f"• Expected Shortfall: {results.get('expected_shortfall_95', 0):.2f}%")
        st.write(f"• Sortino Ratio: {results.get('sortino_ratio', 0):.2f}")
        st.write(f"• Average Drawdown: {results.get('avg_max_drawdown', 0):.2f}%")
    
    # Risk Assessment
    st.markdown("#### ⚠️ Risk Assessment")
    
    # Determine risk level based on metrics
    risk_factors = []
    
    if prob_loss > 40:
        risk_factors.append("High probability of loss")
    if worst_drawdown > 30:
        risk_factors.append("Significant drawdown risk")
    if results.get('var_95', 0) < -20:
        risk_factors.append("High Value at Risk")
    if sharpe_ratio < 0.5:
        risk_factors.append("Poor risk-adjusted returns")
    
    if risk_factors:
        st.warning("⚠️ **Risk Concerns Identified:**")
        for factor in risk_factors:
            st.write(f"• {factor}")
    else:
        st.success("✅ **Risk Profile Acceptable:**")
        st.write("• Portfolio shows reasonable risk characteristics")
        st.write("• Monte Carlo results within acceptable ranges")
    
    # Investment Recommendations
    st.markdown("#### 💡 Investment Recommendations")
    
    if prob_loss < 25 and expected_return > 8:
        st.success("🚀 **Aggressive Strategy Suitable**: Low loss probability with good expected returns")
    elif prob_loss < 35 and expected_return > 5:
        st.info("⚖️ **Balanced Strategy Recommended**: Moderate risk with reasonable returns")
    else:
        st.warning("🛡️ **Conservative Approach Advised**: Consider reducing risk or adjusting allocation")
    
    # Simulation Details
    with st.expander("🔍 Simulation Details"):
        st.write(f"**Simulation Parameters:**")
        st.write(f"• Number of simulations: {results.get('simulation_count', 0):,}")
        st.write(f"• Initial capital: ₹{results.get('initial_capital', 0):,.0f}")
        st.write(f"• Simulation method: Monte Carlo with random trade shuffling")
        st.write(f"• Analysis includes: Return distribution, drawdown analysis, VaR calculation")

def get_risk_description(risk_score: float) -> str:
    """Get risk description based on score."""
    if risk_score < 30:
        return "Low risk"
    elif risk_score < 70:
        return "Moderate risk"
    else:
        return "High risk"

def market_overview_page():
    """Market overview page showing current market conditions."""
    
    st.header("🌍 Market Overview")
    
    # Get market regime data
    with st.spinner("📊 Loading market data..."):
        try:
            url = f"{API_BASE_URL}{MARKET_REGIME_ENDPOINT}"
            response = requests.get(url, timeout=15)
            
            if response.status_code == 200:
                market_data = response.json()
                display_market_overview(market_data)
            else:
                st.error(f"❌ Failed to load market data: {response.status_code}")
                
        except Exception as e:
            st.error(f"❌ Error loading market data: {str(e)}")

def display_market_overview(market_data: Dict[str, Any]):
    """Display market overview information with enhanced visualizations."""
    
    regime = market_data.get("regime", "UNKNOWN")
    confidence = market_data.get("confidence", 0.0)
    volatility = market_data.get("volatility", 0.0)
    
    # Main metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if regime == "BULL":
            st.metric("Market Regime", "🟢 BULL", "Bullish conditions")
        elif regime == "BEAR":
            st.metric("Market Regime", "🔴 BEAR", "Bearish conditions")
        else:
            st.metric("Market Regime", "🟡 SIDEWAYS", "Range-bound")
    
    with col2:
        st.metric("Confidence", f"{confidence:.1%}")
    
    with col3:
        st.metric("Volatility", f"{volatility:.2f}%")
    
    # Market Regime Confidence Gauge
    st.markdown("---")
    st.subheader("📊 Market Confidence Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Confidence gauge chart
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = confidence * 100,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Regime Confidence (%)"},
            delta = {'reference': 50},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 25], 'color': "lightgray"},
                    {'range': [25, 50], 'color': "gray"},
                    {'range': [50, 75], 'color': "lightgreen"},
                    {'range': [75, 100], 'color': "green"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        fig_gauge.update_layout(height=300)
        st.plotly_chart(fig_gauge, use_container_width=True)
    
    with col2:
        # Volatility trend (simulated historical data)
        import numpy as np
        dates = pd.date_range(end=pd.Timestamp.now(), periods=30, freq='D')
        # Simulate volatility trend around current value
        base_vol = volatility
        vol_trend = base_vol + np.random.normal(0, base_vol * 0.1, 30)
        vol_trend = np.maximum(vol_trend, 0)  # Ensure non-negative
        
        vol_df = pd.DataFrame({
            'Date': dates,
            'Volatility': vol_trend
        })
        
        fig_vol = px.line(
            vol_df,
            x='Date',
            y='Volatility',
            title='30-Day Volatility Trend (Simulated)',
            labels={'Volatility': 'Volatility (%)'}
        )
        fig_vol.add_hline(y=volatility, line_dash="dash", line_color="red", 
                         annotation_text="Current")
        fig_vol.update_layout(height=300)
        st.plotly_chart(fig_vol, use_container_width=True)
    
    # Additional metrics if available
    additional_metrics = market_data.get("additional_metrics", {})
    if additional_metrics:
        st.markdown("---")
        st.subheader("📈 Detailed Market Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            trend_strength = additional_metrics.get("trend_strength", 0)
            trend_color = "🟢" if trend_strength > 0 else "🔴" if trend_strength < -2 else "🟡"
            st.metric("Trend Strength", f"{trend_color} {trend_strength:.2f}")
        
        with col2:
            momentum = additional_metrics.get("market_momentum", 0)
            momentum_color = "🟢" if momentum > 1 else "🔴" if momentum < -1 else "🟡"
            st.metric("Market Momentum", f"{momentum_color} {momentum:.2f}")
        
        with col3:
            vol_percentile = additional_metrics.get("volatility_percentile", 0)
            vol_color = "🟢" if vol_percentile < 30 else "🟡" if vol_percentile < 70 else "🔴"
            st.metric("Volatility Percentile", f"{vol_color} {vol_percentile:.0f}%")
        
        with col4:
            breadth = additional_metrics.get("market_breadth", 0)
            breadth_color = "🟢" if breadth > 0.6 else "🟡" if breadth > 0.4 else "🔴"
            st.metric("Market Breadth", f"{breadth_color} {breadth:.2f}")
        
        # Market Metrics Radar Chart
        st.markdown("#### 🎯 Market Health Radar")
        
        # Normalize metrics for radar chart (0-100 scale)
        metrics_data = {
            'Metric': ['Confidence', 'Trend Strength', 'Momentum', 'Breadth', 'Volatility (Inv)'],
            'Value': [
                confidence * 100,
                max(0, min(100, (trend_strength + 10) * 5)),  # Normalize trend strength
                max(0, min(100, (momentum + 5) * 10)),        # Normalize momentum
                breadth * 100,
                max(0, 100 - vol_percentile)  # Invert volatility (lower is better)
            ]
        }
        
        fig_radar = px.line_polar(
            pd.DataFrame(metrics_data),
            r='Value',
            theta='Metric',
            line_close=True,
            title="Market Health Indicators (0-100 scale)"
        )
        fig_radar.update_traces(fill='toself')
        fig_radar.update_layout(height=400)
        st.plotly_chart(fig_radar, use_container_width=True)
    
    # Market Regime History (Simulated)
    st.markdown("---")
    st.subheader("📅 Market Regime Timeline")
    
    # Simulate regime history
    regime_history = []
    current_date = pd.Timestamp.now()
    
    # Create simulated regime changes over past 6 months
    regimes = ['BULL', 'SIDEWAYS', 'BEAR']
    regime_colors = {'BULL': '#28a745', 'SIDEWAYS': '#ffc107', 'BEAR': '#dc3545'}
    
    for i in range(6):
        date = current_date - pd.DateOffset(months=i)
        # Simulate regime based on current regime with some randomness
        if i == 0:
            sim_regime = regime
        else:
            sim_regime = np.random.choice(regimes, p=[0.4, 0.4, 0.2] if regime == 'BULL' 
                                        else [0.2, 0.4, 0.4] if regime == 'BEAR' 
                                        else [0.3, 0.4, 0.3])
        
        regime_history.append({
            'Date': date.strftime('%Y-%m'),
            'Regime': sim_regime,
            'Confidence': np.random.uniform(0.6, 0.9)
        })
    
    regime_df = pd.DataFrame(regime_history[::-1])  # Reverse to show chronologically
    
    fig_timeline = px.bar(
        regime_df,
        x='Date',
        y='Confidence',
        color='Regime',
        title='6-Month Market Regime History (Simulated)',
        color_discrete_map=regime_colors,
        labels={'Confidence': 'Confidence Level'}
    )
    fig_timeline.update_layout(height=300)
    st.plotly_chart(fig_timeline, use_container_width=True)
    
    # Trading recommendations based on regime
    st.markdown("---")
    st.subheader("💡 Market-Based Investment Strategy")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if regime == "BULL":
            st.success("🚀 **Bullish Market Strategy**")
            strategy_items = [
                "• Consider growth and momentum stocks",
                "• Increase equity allocation to 70-80%",
                "• Focus on quality large-caps",
                "• Look for breakout opportunities",
                "• Reduce cash holdings"
            ]
        elif regime == "BEAR":
            st.error("🛡️ **Defensive Market Strategy**")
            strategy_items = [
                "• Focus on defensive sectors (FMCG, Pharma)",
                "• Reduce equity exposure to 40-50%",
                "• Consider quality dividend stocks",
                "• Increase cash and bond allocation",
                "• Avoid high-beta stocks"
            ]
        else:
            st.warning("⚖️ **Neutral Market Strategy**")
            strategy_items = [
                "• Stock picking over market timing",
                "• Sector rotation opportunities",
                "• Balanced allocation (60% equity)",
                "• Focus on value stocks",
                "• Maintain diversification"
            ]
        
        for item in strategy_items:
            st.write(item)
    
    with col2:
        # Risk-Return Expectations Chart
        risk_return_data = {
            'Strategy': ['Conservative', 'Balanced', 'Aggressive'],
            'Expected_Return': [8, 12, 18] if regime == 'BULL' else [4, 6, 10] if regime == 'BEAR' else [6, 9, 14],
            'Risk_Level': [15, 25, 40]
        }
        
        fig_risk_return = px.scatter(
            pd.DataFrame(risk_return_data),
            x='Risk_Level',
            y='Expected_Return',
            size='Expected_Return',
            color='Strategy',
            title=f'Risk-Return Expectations ({regime} Market)',
            labels={
                'Risk_Level': 'Risk Level (%)',
                'Expected_Return': 'Expected Return (%)'
            }
        )
        fig_risk_return.update_layout(height=300)
        st.plotly_chart(fig_risk_return, use_container_width=True)
    
    # Market Alerts and Warnings
    st.markdown("---")
    st.subheader("⚠️ Market Alerts")
    
    alerts = []
    
    if confidence < 0.5:
        alerts.append("🟡 **Low Confidence**: Market regime detection has low confidence. Exercise caution.")
    
    if volatility > 30:
        alerts.append("🔴 **High Volatility**: Extreme market volatility detected. Consider defensive positioning.")
    elif volatility > 20:
        alerts.append("🟡 **Elevated Volatility**: Above-normal volatility. Use appropriate position sizing.")
    
    if additional_metrics.get("volatility_percentile", 0) > 90:
        alerts.append("🔴 **Volatility Spike**: Volatility in top 10% of historical range.")
    
    trend_strength = additional_metrics.get("trend_strength", 0)
    if abs(trend_strength) > 5:
        direction = "upward" if trend_strength > 0 else "downward"
        alerts.append(f"📈 **Strong Trend**: Significant {direction} trend detected.")
    
    if alerts:
        for alert in alerts:
            st.warning(alert)
    else:
        st.info("✅ **No Major Alerts**: Market conditions appear stable.")

def stock_scanner_page():
    """Stock scanner page showing top opportunities."""
    
    st.header("🔍 Stock Scanner")
    
    # Controls
    col1, col2 = st.columns([1, 3])
    
    with col1:
        limit = st.selectbox("Number of stocks", [5, 10, 15, 20], index=1)
    
    with col2:
        if st.button("🔄 Refresh Scanner Results", type="primary"):
            st.rerun()
    
    # Get scanner data
    with st.spinner("🔍 Scanning market for opportunities..."):
        try:
            url = f"{API_BASE_URL}{SCANNER_ENDPOINT}"
            response = requests.get(url, params={"limit": limit}, timeout=60)
            
            if response.status_code == 200:
                scanner_data = response.json()
                display_scanner_results(scanner_data)
            else:
                st.error(f"❌ Failed to load scanner data: {response.status_code}")
                
        except Exception as e:
            st.error(f"❌ Error loading scanner data: {str(e)}")

def display_scanner_results(scanner_data: Dict[str, Any]):
    """Display stock scanner results with enhanced visualizations."""
    
    top_stocks = scanner_data.get("top_stocks", [])
    summary = scanner_data.get("summary", {})
    
    if not top_stocks:
        st.warning("No stocks found in scanner results")
        return
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Stocks Scanned", scanner_data.get("count", 0))
    
    with col2:
        avg_score = summary.get("avg_score", 0)
        st.metric("Average Score", f"{avg_score:.1f}")
    
    with col3:
        buy_signals = summary.get("buy_signals", 0)
        st.metric("Buy Signals", buy_signals)
    
    with col4:
        strong_buy_signals = summary.get("strong_buy_signals", 0)
        st.metric("Strong Buy", strong_buy_signals)
    
    # Enhanced Charts Section
    st.markdown("---")
    st.subheader("📊 Market Analysis Charts")
    
    # Convert to DataFrame for analysis
    stocks_df = pd.DataFrame(top_stocks)
    stocks_df['rank'] = range(1, len(stocks_df) + 1)
    
    col1, col2 = st.columns(2)
    
    # Score Distribution Histogram
    with col1:
        st.markdown("#### 📈 Score Distribution")
        fig_scores = px.histogram(
            stocks_df,
            x="score",
            nbins=min(10, len(stocks_df)),
            title="Distribution of Stock Scores",
            labels={"score": "Stock Score", "count": "Number of Stocks"},
            color_discrete_sequence=['#1f77b4']
        )
        fig_scores.update_layout(height=350)
        st.plotly_chart(fig_scores, use_container_width=True)
    
    # Signal Distribution Pie Chart
    with col2:
        st.markdown("#### 🎯 Signal Distribution")
        signal_counts = stocks_df['signal'].value_counts()
        
        fig_signals = px.pie(
            values=signal_counts.values,
            names=signal_counts.index,
            title="Trading Signals Distribution",
            color_discrete_map={
                'STRONG_BUY': '#28a745',
                'BUY': '#20c997',
                'HOLD': '#ffc107',
                'SELL': '#fd7e14',
                'STRONG_SELL': '#dc3545'
            }
        )
        fig_signals.update_traces(textposition='inside', textinfo='percent+label')
        fig_signals.update_layout(height=350)
        st.plotly_chart(fig_signals, use_container_width=True)
    
    # Price vs Score Scatter Plot
    st.markdown("#### 💰 Price vs Score Analysis")
    fig_scatter = px.scatter(
        stocks_df,
        x="score",
        y="price",
        color="signal",
        size="score",
        hover_name="symbol",
        title="Stock Price vs AI Score",
        labels={
            "score": "AI Score (0-100)",
            "price": "Stock Price (₹)",
            "signal": "Trading Signal"
        },
        color_discrete_map={
            'STRONG_BUY': '#28a745',
            'BUY': '#20c997',
            'HOLD': '#ffc107',
            'SELL': '#fd7e14',
            'STRONG_SELL': '#dc3545'
        }
    )
    fig_scatter.update_layout(height=400)
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    # Top Performers Bar Chart
    st.markdown("#### 🏆 Top 10 Performers")
    top_10 = stocks_df.head(10)
    
    fig_top = px.bar(
        top_10,
        x="symbol",
        y="score",
        color="signal",
        title="Top 10 Stocks by AI Score",
        labels={
            "symbol": "Stock Symbol",
            "score": "AI Score",
            "signal": "Trading Signal"
        },
        color_discrete_map={
            'STRONG_BUY': '#28a745',
            'BUY': '#20c997',
            'HOLD': '#ffc107',
            'SELL': '#fd7e14',
            'STRONG_SELL': '#dc3545'
        }
    )
    fig_top.update_layout(height=400, xaxis_tickangle=-45)
    st.plotly_chart(fig_top, use_container_width=True)
    
    # Detailed Stock Table
    st.markdown("---")
    st.subheader("📋 Detailed Stock Analysis")
    
    # Reorder columns for display
    display_df = stocks_df[['rank', 'symbol', 'score', 'signal', 'price']].copy()
    
    st.dataframe(
        display_df,
        column_config={
            "rank": st.column_config.NumberColumn("Rank", width="small"),
            "symbol": st.column_config.TextColumn("Symbol", width="medium"),
            "score": st.column_config.NumberColumn(
                "AI Score",
                format="%.1f",
                width="small"
            ),
            "signal": st.column_config.TextColumn("Signal", width="medium"),
            "price": st.column_config.NumberColumn(
                "Price (₹)",
                format="₹%.2f",
                width="medium"
            )
        },
        use_container_width=True,
        hide_index=True
    )
    
    # Market Sentiment Analysis
    st.markdown("---")
    st.subheader("🌡️ Market Sentiment Analysis")
    
    # Calculate sentiment metrics
    total_stocks = len(top_stocks)
    buy_ratio = summary.get('buy_signals', 0) / total_stocks if total_stocks > 0 else 0
    strong_buy_ratio = summary.get('strong_buy_signals', 0) / total_stocks if total_stocks > 0 else 0
    avg_score = summary.get('avg_score', 0)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Sentiment gauge
        sentiment_score = (buy_ratio * 50) + (strong_buy_ratio * 30) + (avg_score / 100 * 20)
        
        if sentiment_score > 70:
            sentiment = "🟢 Very Bullish"
            sentiment_desc = "Strong buying opportunities"
        elif sentiment_score > 50:
            sentiment = "🟡 Bullish"
            sentiment_desc = "Moderate buying interest"
        elif sentiment_score > 30:
            sentiment = "🟠 Neutral"
            sentiment_desc = "Mixed market signals"
        else:
            sentiment = "🔴 Bearish"
            sentiment_desc = "Limited opportunities"
        
        st.metric("Market Sentiment", sentiment, sentiment_desc)
    
    with col2:
        st.metric("Buy Signal Ratio", f"{buy_ratio:.1%}", "Of scanned stocks")
    
    with col3:
        st.metric("Quality Score", f"{avg_score:.1f}/100", "Average AI score")
    
    # Trading Recommendations
    st.markdown("#### 💡 Trading Insights")
    
    if strong_buy_ratio > 0.2:
        st.success("🚀 **Strong Market**: Multiple strong buy signals detected. Consider aggressive positioning.")
    elif buy_ratio > 0.4:
        st.info("📈 **Positive Market**: Good buying opportunities available. Selective positioning recommended.")
    elif buy_ratio > 0.2:
        st.warning("⚖️ **Mixed Market**: Limited opportunities. Focus on quality picks.")
    else:
        st.error("🛡️ **Defensive Market**: Few opportunities. Consider defensive positioning.")
    
    # Price Range Analysis
    if len(top_stocks) > 1:
        prices = [s['price'] for s in top_stocks]
        min_price = min(prices)
        max_price = max(prices)
        median_price = sorted(prices)[len(prices)//2]
        
        st.markdown("#### 💰 Price Range Insights")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Lowest Price", f"₹{min_price:.2f}")
        with col2:
            st.metric("Median Price", f"₹{median_price:.2f}")
        with col3:
            st.metric("Highest Price", f"₹{max_price:.2f}")
        
        # Price categories
        affordable_count = len([p for p in prices if p < 500])
        mid_range_count = len([p for p in prices if 500 <= p < 2000])
        premium_count = len([p for p in prices if p >= 2000])
        
        st.write(f"**Price Categories**: {affordable_count} affordable (< ₹500), {mid_range_count} mid-range (₹500-2000), {premium_count} premium (> ₹2000)")

if __name__ == "__main__":
    main()