#!/usr/bin/env python3
"""
Demo of AI Trading Decision Agent with comprehensive analysis.
Shows the complete workflow from market analysis to trading decisions.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.trading_decision_agent import TradingDecisionAgent
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def demo_trading_decision_agent():
    """Comprehensive demo of the Trading Decision Agent."""
    
    print("🤖 AI TRADING DECISION AGENT - COMPREHENSIVE DEMO")
    print("=" * 80)
    
    # Scenario 1: Conservative Investor
    print("\n📊 SCENARIO 1: CONSERVATIVE INVESTOR (FULL ANALYSIS)")
    print("-" * 50)
    
    conservative_agent = TradingDecisionAgent(
        capital=300000,  # 3 Lakh INR
        max_positions=3,  # Conservative approach
        max_stocks_to_scan=None  # Analyze ALL stocks
    )
    
    result = conservative_agent.analyze_market()
    
    if result['success']:
        print("✅ Conservative analysis completed")
        
        # Show market context
        regime = result['regime']
        print(f"\n🌍 Market Context:")
        print(f"Regime: {regime['regime']} (Confidence: {regime['confidence']:.1%})")
        print(f"Strategy: {regime.get('strategy', 'Defensive approach')}")
        
        # Show summary
        if 'portfolio_summary' in result:
            summary = result['portfolio_summary']
            print(f"\n💼 Portfolio Summary:")
            print(f"Positions: {summary['total_positions']}")
            print(f"Capital Used: ₹{summary['total_capital_allocated']:,.0f}")
            print(f"Risk Level: {summary['portfolio_risk_percent']:.2f}%")
        else:
            print(f"\n💼 Portfolio Summary:")
            print(f"Positions: 0")
            print(f"Capital Used: ₹0")
            print(f"Risk Level: 0.00%")
        
        if result['trading_decisions']:
            print(f"\n🎯 Top Recommendation:")
            top = result['trading_decisions'][0]
            print(f"Symbol: {top['symbol']}")
            print(f"Signal: {top['signal']} (Score: {top['confidence']:.1f})")
            print(f"Entry: ₹{top['entry']:.2f} | Stop: ₹{top['stop_loss']:.2f}")
            print(f"Investment: ₹{top['capital_required']:,.0f}")
            print(f"Reasons: {', '.join(top['reasons'])}")
        else:
            print("ℹ️ No trading opportunities in current market conditions")
    
    # Scenario 2: Aggressive Investor
    print(f"\n{'=' * 80}")
    print("📊 SCENARIO 2: AGGRESSIVE INVESTOR (FULL ANALYSIS)")
    print("-" * 50)
    
    aggressive_agent = TradingDecisionAgent(
        capital=1000000,  # 10 Lakh INR
        max_positions=8,   # More aggressive approach
        max_stocks_to_scan=None  # Analyze ALL stocks
    )
    
    result2 = aggressive_agent.analyze_market()
    
    if result2['success']:
        print("✅ Aggressive analysis completed")
        
        if 'portfolio_summary' in result2:
            summary2 = result2['portfolio_summary']
            print(f"\n💼 Portfolio Summary:")
            print(f"Positions: {summary2['total_positions']}")
            print(f"Capital Used: ₹{summary2['total_capital_allocated']:,.0f}")
            print(f"Capital Utilization: {summary2['capital_utilization']:.1f}%")
            print(f"Portfolio Risk: {summary2['portfolio_risk_percent']:.2f}%")
        else:
            print(f"\n💼 Portfolio Summary:")
            print(f"Positions: 0")
            print(f"Capital Used: ₹0")
            print(f"Capital Utilization: 0.0%")
            print(f"Portfolio Risk: 0.00%")
        
        if result2['trading_decisions']:
            print(f"\n📋 All Recommendations:")
            for i, decision in enumerate(result2['trading_decisions'], 1):
                print(f"{i}. {decision['symbol'].replace('.NS', '')} - {decision['signal']}")
                print(f"   Score: {decision['confidence']:.1f} | "
                      f"Entry: ₹{decision['entry']:.2f} | "
                      f"Investment: ₹{decision['capital_required']:,.0f}")
        else:
            print("ℹ️ No trading opportunities found")
    
    # Show system capabilities
    print(f"\n{'=' * 80}")
    print("🔧 SYSTEM CAPABILITIES DEMONSTRATED")
    print("=" * 80)
    
    capabilities = [
        "✅ Market Regime Detection (BULL/BEAR/SIDEWAYS)",
        "✅ Dynamic Stock Scanning (Nifty 500 universe)",
        "✅ Multi-factor Scoring Model",
        "✅ Risk-based Position Sizing",
        "✅ Portfolio Risk Management",
        "✅ Market-adaptive Risk Adjustment",
        "✅ Comprehensive Trading Reasons",
        "✅ Real-time Data Integration",
        "✅ Parallel Processing (10 workers)",
        "✅ Professional Trading Reports"
    ]
    
    for capability in capabilities:
        print(capability)
    
    print(f"\n{'=' * 80}")
    print("📈 TRADING WORKFLOW SUMMARY")
    print("=" * 80)
    
    workflow = [
        "1. Market Regime Detection → Identifies overall market condition",
        "2. Stock Universe Scanning → Analyzes 100+ stocks in parallel",
        "3. Signal Filtering → Identifies BUY/STRONG_BUY opportunities",
        "4. Risk Assessment → Calculates stop losses and position sizes",
        "5. Portfolio Construction → Optimizes capital allocation",
        "6. Decision Generation → Creates actionable trading plan",
        "7. Report Generation → Provides comprehensive analysis"
    ]
    
    for step in workflow:
        print(step)
    
    print(f"\n{'=' * 80}")
    print("🎯 NEXT STEPS FOR IMPLEMENTATION")
    print("=" * 80)
    
    next_steps = [
        "• Connect to live trading platform API",
        "• Implement automated order execution",
        "• Add real-time portfolio monitoring",
        "• Integrate news sentiment analysis",
        "• Add backtesting capabilities",
        "• Implement performance tracking",
        "• Add mobile notifications",
        "• Create web dashboard interface"
    ]
    
    for step in next_steps:
        print(step)

if __name__ == "__main__":
    demo_trading_decision_agent()