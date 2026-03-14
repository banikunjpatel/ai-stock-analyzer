#!/usr/bin/env python3
"""
Test script for AI Trading Decision Agent.
Demonstrates comprehensive trading decision generation.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.trading_decision_agent import TradingDecisionAgent
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_trading_decision_agent():
    """Test the AI Trading Decision Agent with different scenarios."""
    
    print("=" * 80)
    print("🤖 TESTING AI TRADING DECISION AGENT")
    print("=" * 80)
    
    # Test Scenario 1: Standard Analysis
    print("\n📊 SCENARIO 1: STANDARD MARKET ANALYSIS")
    print("-" * 50)
    
    agent = TradingDecisionAgent(capital=500000, max_positions=5)
    
    result = agent.analyze_market()
    
    if result['success']:
        print("✅ Market analysis completed successfully")
        agent.print_trading_plan()
    else:
        print(f"❌ Analysis failed: {result['error']}")
    
    # Test Scenario 2: Conservative Approach
    print(f"\n{'=' * 80}")
    print("📊 SCENARIO 2: CONSERVATIVE APPROACH (SMALLER CAPITAL)")
    print("-" * 50)
    
    conservative_agent = TradingDecisionAgent(capital=200000, max_positions=3)
    
    result2 = conservative_agent.analyze_market()
    
    if result2['success']:
        print("✅ Conservative analysis completed")
        print(f"\nQuick Summary:")
        summary = result2['portfolio_summary']
        print(f"Positions: {summary['total_positions']}")
        print(f"Capital Used: ₹{summary['total_capital_allocated']:,.0f} ({summary['capital_utilization']:.1f}%)")
        print(f"Portfolio Risk: {summary['portfolio_risk_percent']:.2f}%")
        
        if result2['trading_decisions']:
            print(f"\nTop Recommendation:")
            top_pick = result2['trading_decisions'][0]
            print(f"Symbol: {top_pick['symbol']}")
            print(f"Signal: {top_pick['signal']} (Score: {top_pick['confidence']:.1f})")
            print(f"Entry: ₹{top_pick['entry']:.2f} | Stop: ₹{top_pick['stop_loss']:.2f}")
            print(f"Shares: {top_pick['shares']} | Capital: ₹{top_pick['capital_required']:,.0f}")
    else:
        print(f"❌ Conservative analysis failed: {result2['error']}")

def test_decision_quality():
    """Test the quality and consistency of trading decisions."""
    
    print(f"\n{'=' * 80}")
    print("🔍 TESTING DECISION QUALITY")
    print("=" * 80)
    
    agent = TradingDecisionAgent(capital=1000000, max_positions=10)
    
    result = agent.analyze_market()
    
    if not result['success']:
        print(f"❌ Analysis failed: {result['error']}")
        return
    
    decisions = result['trading_decisions']
    
    if not decisions:
        print("ℹ️ No trading decisions generated")
        return
    
    print(f"\n📈 DECISION QUALITY ANALYSIS:")
    print(f"Total Decisions: {len(decisions)}")
    
    # Analyze signal distribution
    signal_counts = {}
    score_sum = 0
    risk_sum = 0
    
    for decision in decisions:
        signal = decision['signal']
        signal_counts[signal] = signal_counts.get(signal, 0) + 1
        score_sum += decision['confidence']
        risk_sum += decision['risk_percent']
    
    print(f"\n📊 Signal Distribution:")
    for signal, count in signal_counts.items():
        print(f"  {signal}: {count} positions")
    
    print(f"\n📊 Quality Metrics:")
    print(f"Average Score: {score_sum / len(decisions):.1f}")
    print(f"Average Risk per Position: {risk_sum / len(decisions):.2f}%")
    
    # Risk-Reward Analysis
    print(f"\n⚖️ Risk-Reward Analysis:")
    for i, decision in enumerate(decisions[:3], 1):  # Top 3 positions
        entry = decision['entry']
        stop = decision['stop_loss']
        target = entry * 1.10  # Assume 10% target
        
        risk_per_share = entry - stop
        reward_per_share = target - entry
        rr_ratio = reward_per_share / risk_per_share if risk_per_share > 0 else 0
        
        print(f"  {i}. {decision['symbol'].replace('.NS', '')}: "
              f"Risk ₹{risk_per_share:.2f} | Reward ₹{reward_per_share:.2f} | "
              f"R:R = 1:{rr_ratio:.2f}")

if __name__ == "__main__":
    test_trading_decision_agent()
    test_decision_quality()