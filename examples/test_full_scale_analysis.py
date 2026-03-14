#!/usr/bin/env python3
"""
Full-scale analysis test for AI Trading Decision Agent.
Demonstrates analysis of the complete NSE universe (500+ stocks).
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

def test_full_scale_analysis():
    """Test the Trading Decision Agent with full NSE universe."""
    
    print("🚀 FULL-SCALE AI TRADING ANALYSIS")
    print("=" * 80)
    print("Analyzing complete NSE universe (500+ stocks)")
    print("This may take 5-10 minutes depending on network speed...")
    print("=" * 80)
    
    # Initialize agent for full-scale analysis
    agent = TradingDecisionAgent(
        capital=2000000,  # 20 Lakh INR for larger analysis
        max_positions=10,  # More positions for full analysis
        max_stocks_to_scan=None  # Analyze ALL stocks
    )
    
    start_time = time.time()
    
    # Run comprehensive analysis
    result = agent.analyze_market()
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    print(f"\n⏱️ EXECUTION METRICS:")
    print(f"Total execution time: {execution_time:.2f} seconds ({execution_time/60:.1f} minutes)")
    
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
            print(f"Average time per stock: {avg_time_per_stock:.3f} seconds")
            
            # Estimate throughput
            stocks_per_minute = 60 / avg_time_per_stock
            print(f"Analysis throughput: {stocks_per_minute:.0f} stocks/minute")
        
        # Show portfolio summary if available
        if 'portfolio_summary' in result:
            summary = result['portfolio_summary']
            print(f"\n💼 PORTFOLIO SUMMARY:")
            print(f"Total Positions: {summary['total_positions']}")
            print(f"Capital Allocated: ₹{summary['total_capital_allocated']:,.0f}")
            print(f"Portfolio Risk: {summary['portfolio_risk_percent']:.2f}%")
            print(f"Capital Utilization: {summary['capital_utilization']:.1f}%")
            
            # Show top recommendations
            if result['trading_decisions']:
                print(f"\n🎯 TOP TRADING OPPORTUNITIES:")
                print("-" * 60)
                print(f"{'Rank':<4} {'Symbol':<12} {'Signal':<10} {'Score':<6} {'Capital':<12} {'Risk%':<6}")
                print("-" * 60)
                
                for i, decision in enumerate(result['trading_decisions'][:5], 1):
                    print(f"{i:<4} "
                          f"{decision['symbol'].replace('.NS', ''):<12} "
                          f"{decision['signal']:<10} "
                          f"{decision['confidence']:<6.1f} "
                          f"₹{decision['capital_required']:<11,.0f} "
                          f"{decision['risk_percent']:<6.2f}%")
        else:
            print(f"\n💼 PORTFOLIO SUMMARY:")
            print("No trading opportunities found in current market conditions")
            print("This is normal in bear markets - the system is being conservative")
        
        # Performance analysis
        print(f"\n⚡ PERFORMANCE ANALYSIS:")
        if analysis['scanner_results'] >= 500:
            print("✅ Successfully analyzed 500+ stocks (Full NSE coverage)")
        elif analysis['scanner_results'] >= 100:
            print(f"✅ Analyzed {analysis['scanner_results']} stocks (Partial coverage)")
        else:
            print(f"⚠️ Limited analysis: {analysis['scanner_results']} stocks")
        
        if execution_time < 300:  # 5 minutes
            print("✅ Excellent performance: Analysis completed in under 5 minutes")
        elif execution_time < 600:  # 10 minutes
            print("✅ Good performance: Analysis completed in under 10 minutes")
        else:
            print("⚠️ Consider optimizing: Analysis took over 10 minutes")
        
        # System recommendations
        print(f"\n🔧 SYSTEM RECOMMENDATIONS:")
        if analysis['scanner_results'] >= 500:
            print("• System ready for production deployment")
            print("• Consider implementing real-time data feeds")
            print("• Add automated order execution capabilities")
        else:
            print("• Increase parallel workers for better throughput")
            print("• Consider upgrading network connection")
            print("• Monitor API rate limits")
        
    else:
        print(f"❌ Analysis failed: {result['error']}")
        print("This could be due to:")
        print("• Network connectivity issues")
        print("• API rate limiting")
        print("• Insufficient market data")

def test_scalability_comparison():
    """Compare performance at different scales."""
    
    print(f"\n{'=' * 80}")
    print("📈 SCALABILITY COMPARISON")
    print("=" * 80)
    
    scales = [50, 100, 200, 500]
    
    for scale in scales:
        print(f"\nTesting with {scale} stocks...")
        
        agent = TradingDecisionAgent(
            capital=1000000,
            max_positions=5,
            max_stocks_to_scan=scale
        )
        
        start_time = time.time()
        result = agent.analyze_market()
        end_time = time.time()
        
        execution_time = end_time - start_time
        
        if result['success']:
            analyzed = result['analysis_summary']['scanner_results']
            throughput = analyzed / execution_time if execution_time > 0 else 0
            
            print(f"  Analyzed: {analyzed} stocks")
            print(f"  Time: {execution_time:.1f}s")
            print(f"  Throughput: {throughput:.1f} stocks/second")
        else:
            print(f"  Failed: {result['error']}")

if __name__ == "__main__":
    test_full_scale_analysis()
    test_scalability_comparison()