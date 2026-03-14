#!/usr/bin/env python3
"""
Medium-scale test (200 stocks) to verify full analysis capability.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.trading_decision_agent import TradingDecisionAgent
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_medium_scale_analysis():
    """Test with 200 stocks to verify scalability."""
    
    print("🚀 MEDIUM-SCALE AI TRADING ANALYSIS")
    print("=" * 60)
    print("Analyzing 200 stocks from NSE universe")
    print("=" * 60)
    
    # Initialize agent for medium-scale analysis
    agent = TradingDecisionAgent(
        capital=1000000,  # 10 Lakh INR
        max_positions=8,
        max_stocks_to_scan=200  # Test with 200 stocks
    )
    
    start_time = time.time()
    
    # Run analysis
    result = agent.analyze_market()
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    print(f"\n⏱️ EXECUTION METRICS:")
    print(f"Execution time: {execution_time:.2f} seconds ({execution_time/60:.1f} minutes)")
    
    if result['success']:
        analysis = result['analysis_summary']
        regime = result['regime']
        
        print(f"\n📊 ANALYSIS RESULTS:")
        print(f"Market Regime: {regime['regime']} (Confidence: {regime['confidence']:.1%})")
        print(f"Stocks Analyzed: {analysis['scanner_results']}")
        print(f"Buy Opportunities: {analysis['buy_opportunities']}")
        print(f"Final Decisions: {analysis['final_decisions']}")
        
        if analysis['scanner_results'] > 0:
            avg_time_per_stock = execution_time / analysis['scanner_results']
            stocks_per_second = analysis['scanner_results'] / execution_time
            print(f"Average time per stock: {avg_time_per_stock:.3f} seconds")
            print(f"Analysis throughput: {stocks_per_second:.1f} stocks/second")
            
            # Extrapolate to full 500 stocks
            estimated_full_time = 500 * avg_time_per_stock
            print(f"Estimated time for 500 stocks: {estimated_full_time:.1f} seconds ({estimated_full_time/60:.1f} minutes)")
        
        # Show results summary
        if 'portfolio_summary' in result and result['trading_decisions']:
            summary = result['portfolio_summary']
            print(f"\n💼 PORTFOLIO SUMMARY:")
            print(f"Positions: {summary['total_positions']}")
            print(f"Capital Used: ₹{summary['total_capital_allocated']:,.0f}")
            print(f"Portfolio Risk: {summary['portfolio_risk_percent']:.2f}%")
            
            print(f"\n🎯 TOP OPPORTUNITIES:")
            for i, decision in enumerate(result['trading_decisions'][:3], 1):
                print(f"{i}. {decision['symbol'].replace('.NS', '')} - {decision['signal']} "
                      f"(Score: {decision['confidence']:.1f})")
        else:
            print(f"\n💼 No trading opportunities found")
            print("System is being conservative in current market conditions")
        
        print(f"\n✅ MEDIUM-SCALE TEST SUCCESSFUL")
        print("System ready for full 500-stock analysis!")
        
    else:
        print(f"❌ Analysis failed: {result['error']}")

if __name__ == "__main__":
    test_medium_scale_analysis()