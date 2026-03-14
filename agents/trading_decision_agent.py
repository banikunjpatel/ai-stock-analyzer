#!/usr/bin/env python3
"""
AI Trading Decision Agent - Final trading decisions using all engines.

This agent integrates:
- MarketRegimeDetector: Overall market condition
- StockScanner: Stock screening and scoring
- PortfolioAllocationEngine: Portfolio construction
- RiskManager: Position sizing and risk management

Author: AI Stock Analyzer System
Date: 2026-03-11
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
from typing import Dict, List, Optional
from datetime import datetime

# Import all required engines
from market.market_regime_detector import MarketRegimeDetector
from pipelines.stock_scanner import StockScanner
from portfolio.portfolio_allocation_engine import PortfolioAllocationEngine
from risk.risk_manager import RiskManager
from data.market_data_loader import MarketDataLoader

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TradingDecisionAgent:
    """
    AI Trading Decision Agent that generates final trading decisions.
    
    Integrates all analysis engines to provide comprehensive trading recommendations
    with proper risk management and market context.
    """
    
    def __init__(self, capital: float = 500000, max_positions: int = 5, max_stocks_to_scan: int = None):
        """
        Initialize the Trading Decision Agent.
        
        Args:
            capital: Available trading capital (default: 5 Lakh INR)
            max_positions: Maximum number of positions (default: 5)
            max_stocks_to_scan: Maximum stocks to scan (None = scan all available)
        """
        self.capital = capital
        self.max_positions = max_positions
        self.max_stocks_to_scan = max_stocks_to_scan
        
        # Initialize all engines
        self.regime_detector = MarketRegimeDetector()
        self.stock_scanner = StockScanner()
        self.portfolio_engine = PortfolioAllocationEngine(total_capital=capital)
        self.risk_manager = RiskManager()
        self.data_loader = MarketDataLoader()
        
        # Trading decisions storage
        self.market_analysis = None
        self.trading_decisions = []
        self.portfolio_summary = None
        
        logger.info(f"TradingDecisionAgent initialized (Capital: ₹{capital:,.0f}, Max Positions: {max_positions}, Max Stocks: {max_stocks_to_scan or 'All'})")
    
    def analyze_market(self) -> Dict:
        """
        Comprehensive market analysis using all engines.
        
        Returns:
            Dictionary containing complete market analysis and trading decisions
        """
        logger.info("Starting comprehensive market analysis...")
        
        try:
            # Step 1: Detect market regime
            logger.info("Step 1: Detecting market regime...")
            regime_data = self.regime_detector.detect_market_regime()
            
            if not regime_data:
                logger.error("Failed to detect market regime")
                return {'success': False, 'error': 'Market regime detection failed'}
            
            logger.info(f"Market Regime: {regime_data['regime']} (Confidence: {regime_data['confidence']:.1%})")
            
            # Step 2: Get stock universe and scan
            logger.info("Step 2: Scanning stock universe...")
            symbols = self.data_loader.get_nse_universe()
            
            # Apply stock limit if specified
            if self.max_stocks_to_scan and len(symbols) > self.max_stocks_to_scan:
                symbols = symbols[:self.max_stocks_to_scan]
                logger.info(f"Limited to first {self.max_stocks_to_scan} stocks for analysis")
            
            logger.info(f"Analyzing {len(symbols)} stocks from NSE universe...")
            scanner_results = self.stock_scanner.scan_specific_stocks(symbols)
            
            if not scanner_results:
                logger.error("Stock scanning failed")
                return {'success': False, 'error': 'Stock scanning failed'}
            
            logger.info(f"Scanned {len(scanner_results)} stocks successfully")
            
            # Step 3: Filter top opportunities
            logger.info("Step 3: Filtering top opportunities...")
            buy_signals = self._filter_buy_opportunities(scanner_results, regime_data)
            
            if not buy_signals:
                logger.warning("No buy opportunities found")
                # Create analysis summary even when no opportunities found
                analysis_summary = {
                    'regime': regime_data,
                    'scanner_results': len(scanner_results),
                    'buy_opportunities': 0,
                    'final_decisions': 0
                }
                return {
                    'success': True,
                    'regime': regime_data,
                    'trading_decisions': [],
                    'portfolio_summary': {'total_positions': 0, 'total_capital_allocated': 0, 'portfolio_risk_percent': 0},
                    'analysis_summary': analysis_summary,
                    'message': 'No trading opportunities found in current market conditions'
                }
            
            logger.info(f"Found {len(buy_signals)} buy opportunities")
            
            # Step 4: Generate trading decisions with risk management
            logger.info("Step 4: Generating trading decisions with risk management...")
            trading_decisions = self._generate_trading_decisions(buy_signals, regime_data)
            
            # Step 5: Create portfolio summary
            portfolio_summary = self._create_portfolio_summary(trading_decisions, regime_data)
            
            # Store results
            self.market_analysis = {
                'regime': regime_data,
                'scanner_results': len(scanner_results),
                'buy_opportunities': len(buy_signals),
                'final_decisions': len(trading_decisions)
            }
            self.trading_decisions = trading_decisions
            self.portfolio_summary = portfolio_summary
            
            logger.info(f"Analysis complete: {len(trading_decisions)} trading decisions generated")
            
            return {
                'success': True,
                'regime': regime_data,
                'trading_decisions': trading_decisions,
                'portfolio_summary': portfolio_summary,
                'analysis_summary': self.market_analysis
            }
            
        except Exception as e:
            logger.error(f"Error in market analysis: {e}")
            return {'success': False, 'error': str(e)}

    

    def _filter_buy_opportunities(self, scanner_results: List[Dict], regime_data: Dict) -> List[Dict]:
        """Filter stocks with BUY or STRONG_BUY signals."""
        buy_signals = []
        regime = regime_data.get("regime", "SIDEWAYS")

        for result in scanner_results:
            signal = result.get("signal", "HOLD")
            score = result.get("model_score", 0)   # use AI score

            # Bull market logic
            if regime == "BULL":
                if signal in ["STRONG_BUY", "BUY"] and score >= 60:
                    buy_signals.append(result)

            # Bear market logic (relative strength)
            elif regime == "BEAR":
                if score >= 65:
                    buy_signals.append(result)

            # Sideways market logic
            else:
                if signal in ["STRONG_BUY", "BUY"] and score >= 55:
                    buy_signals.append(result)
    
    def _generate_trading_decisions(self, opportunities: List[Dict], regime_data: Dict) -> List[Dict]:
        """Generate final trading decisions with risk management."""
        decisions = []
        total_capital_allocated = 0
        
        # Adjust risk based on market regime
        regime = regime_data.get('regime', 'SIDEWAYS')
        confidence = regime_data.get('confidence', 0.5)
        
        # Risk adjustment based on market conditions
        if regime == 'BULL' and confidence > 0.7:
            max_risk_per_trade = 0.025  # 2.5% in strong bull market
        elif regime == 'BEAR' or confidence < 0.5:
            max_risk_per_trade = 0.015  # 1.5% in bear/uncertain market
        else:
            max_risk_per_trade = 0.02   # 2.0% in normal conditions
        
        logger.info(f"Using {max_risk_per_trade:.1%} max risk per trade for {regime} market")
        
        # Process top opportunities
        for i, opportunity in enumerate(opportunities[:self.max_positions * 2]):  # Check more than max positions
            if len(decisions) >= self.max_positions:
                break
                
            symbol = opportunity['symbol']
            signal = opportunity['signal']
            score = opportunity['score']
            
            logger.info(f"Analyzing position for {symbol} (Score: {score:.1f})")
            
            try:
                # Calculate position size with risk management
                remaining_capital = self.capital - total_capital_allocated
                
                if remaining_capital < self.capital * 0.1:  # Less than 10% capital remaining
                    logger.info(f"Insufficient capital remaining: ₹{remaining_capital:,.0f}")
                    break
                
                position = self.risk_manager.calculate_position_size(
                    symbol=symbol,
                    capital=remaining_capital,
                    max_risk_per_trade=max_risk_per_trade
                )
                
                if not position.get('success'):
                    logger.warning(f"Position sizing failed for {symbol}: {position.get('error')}")
                    continue
                
                # Validate position
                if position['shares'] <= 0 or position['capital_required'] > remaining_capital:
                    logger.warning(f"Invalid position for {symbol}")
                    continue
                
                # Generate trading reasons
                reasons = self._generate_trading_reasons(opportunity)
                
                # Create trading decision
                decision = {
                    'symbol': symbol,
                    'signal': signal,
                    'confidence': score,
                    'entry': position['entry'],
                    'stop_loss': position['stop_loss'],
                    'shares': position['shares'],
                    'capital_required': position['capital_required'],
                    'risk_amount': position['risk_amount'],
                    'risk_percent': position['risk_percent'],
                    'reasons': reasons,
                    'market_regime': regime,
                    'position_rank': len(decisions) + 1
                }
                
                decisions.append(decision)
                total_capital_allocated += position['capital_required']
                
                logger.info(f"Decision added for {symbol}: {position['shares']} shares, ₹{position['capital_required']:,.0f}")
                
            except Exception as e:
                logger.error(f"Error processing {symbol}: {e}")
                continue
        
        logger.info(f"Generated {len(decisions)} trading decisions, Capital allocated: ₹{total_capital_allocated:,.0f}")
        return decisions
    
    def _generate_trading_reasons(self, opportunity: Dict) -> List[str]:
        """Generate human-readable trading reasons."""
        reasons = []
        
        # Signal-based reasons
        signal = opportunity.get('signal', 'HOLD')
        if signal == 'STRONG_BUY':
            reasons.append("Strong buy signal detected")
        elif signal == 'BUY':
            reasons.append("Buy signal confirmed")
        
        # Score-based reasons
        score = opportunity.get('score', 0)
        if score >= 80:
            reasons.append("Excellent technical score")
        elif score >= 70:
            reasons.append("Strong technical indicators")
        elif score >= 60:
            reasons.append("Positive technical setup")
        
        # Technical reasons (if available in opportunity data)
        if opportunity.get('breakout_detected'):
            reasons.append("Breakout pattern detected")
        
        if opportunity.get('volume_surge'):
            reasons.append("Volume expansion confirmed")
        
        if opportunity.get('momentum_positive'):
            reasons.append("Momentum indicators positive")
        
        if opportunity.get('trend_strength', 0) > 0.7:
            reasons.append("Strong trend momentum")
        
        # Default reason if none found
        if not reasons:
            reasons.append("Technical analysis favorable")
        
        return reasons
    
    def _create_portfolio_summary(self, decisions: List[Dict], regime_data: Dict) -> Dict:
        """Create comprehensive portfolio summary."""
        if not decisions:
            return {
                'total_positions': 0,
                'total_capital_allocated': 0,
                'total_risk_amount': 0,
                'portfolio_risk_percent': 0,
                'capital_utilization': 0,
                'market_regime': regime_data.get('regime', 'UNKNOWN')
            }
        
        total_capital_allocated = sum(d['capital_required'] for d in decisions)
        total_risk_amount = sum(d['risk_amount'] for d in decisions)
        
        return {
            'total_positions': len(decisions),
            'total_capital_allocated': total_capital_allocated,
            'total_risk_amount': total_risk_amount,
            'portfolio_risk_percent': (total_risk_amount / self.capital) * 100,
            'capital_utilization': (total_capital_allocated / self.capital) * 100,
            'average_risk_per_position': (total_risk_amount / total_capital_allocated) * 100 if total_capital_allocated > 0 else 0,
            'remaining_capital': self.capital - total_capital_allocated,
            'market_regime': regime_data.get('regime', 'UNKNOWN'),
            'regime_confidence': regime_data.get('confidence', 0)
        }
    
    def print_trading_plan(self) -> None:
        """Print comprehensive trading plan."""
        if not self.trading_decisions:
            print("❌ No trading plan available. Run analyze_market() first.")
            return
        
        print("=" * 100)
        print("🤖 AI TRADING DECISION AGENT - TRADING PLAN")
        print("=" * 100)
        
        # Market Analysis Summary
        print(f"\n📊 MARKET ANALYSIS:")
        print(f"Market Regime: {self.market_analysis['regime']['regime']} "
              f"(Confidence: {self.market_analysis['regime']['confidence']:.1%})")
        print(f"Stocks Scanned: {self.market_analysis['scanner_results']}")
        print(f"Buy Opportunities: {self.market_analysis['buy_opportunities']}")
        print(f"Final Decisions: {self.market_analysis['final_decisions']}")
        
        # Portfolio Summary
        print(f"\n💼 PORTFOLIO SUMMARY:")
        summary = self.portfolio_summary
        print(f"Total Positions: {summary['total_positions']}")
        print(f"Capital Allocated: ₹{summary['total_capital_allocated']:,.0f} "
              f"({summary['capital_utilization']:.1f}% of available)")
        print(f"Total Risk Amount: ₹{summary['total_risk_amount']:,.0f} "
              f"({summary['portfolio_risk_percent']:.2f}% of capital)")
        print(f"Remaining Capital: ₹{summary['remaining_capital']:,.0f}")
        
        # Risk Assessment
        risk_level = summary['portfolio_risk_percent']
        if risk_level <= 3:
            risk_status = "🟢 CONSERVATIVE"
        elif risk_level <= 6:
            risk_status = "🟡 MODERATE"
        else:
            risk_status = "🔴 AGGRESSIVE"
        
        print(f"Risk Profile: {risk_status}")
        
        # Trading Decisions
        print(f"\n📋 TRADING DECISIONS:")
        print("-" * 100)
        print(f"{'Rank':<4} {'Symbol':<12} {'Signal':<10} {'Score':<6} {'Entry':<10} {'Stop':<10} {'Shares':<8} {'Capital':<12} {'Risk':<8}")
        print("-" * 100)
        
        for decision in self.trading_decisions:
            print(f"{decision['position_rank']:<4} "
                  f"{decision['symbol'].replace('.NS', ''):<12} "
                  f"{decision['signal']:<10} "
                  f"{decision['confidence']:<6.1f} "
                  f"₹{decision['entry']:<9.2f} "
                  f"₹{decision['stop_loss']:<9.2f} "
                  f"{decision['shares']:<8} "
                  f"₹{decision['capital_required']:<11,.0f} "
                  f"₹{decision['risk_amount']:<7.0f}")
        
        # Detailed Analysis
        print(f"\n🔍 DETAILED ANALYSIS:")
        print("-" * 100)
        
        for i, decision in enumerate(self.trading_decisions, 1):
            print(f"\n{i}. {decision['symbol'].replace('.NS', '')} - {decision['signal']}")
            print(f"   Entry: ₹{decision['entry']:.2f} | Stop Loss: ₹{decision['stop_loss']:.2f}")
            print(f"   Position: {decision['shares']} shares | Capital: ₹{decision['capital_required']:,.0f}")
            print(f"   Risk: ₹{decision['risk_amount']:.0f} ({decision['risk_percent']:.2f}%)")
            print(f"   Reasons: {', '.join(decision['reasons'])}")
        
        # Market Context
        regime = self.market_analysis['regime']
        print(f"\n🌍 MARKET CONTEXT:")
        print(f"Current Regime: {regime['regime']} market")
        print(f"Confidence Level: {regime['confidence']:.1%}")
        print(f"Strategy: {regime.get('strategy', 'Balanced approach')}")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")
        if regime['regime'] == 'BULL':
            print("• Consider increasing position sizes in strong setups")
            print("• Focus on momentum and growth stocks")
            print("• Trail stop losses to capture trends")
        elif regime['regime'] == 'BEAR':
            print("• Maintain strict stop losses")
            print("• Consider defensive positions")
            print("• Reduce position sizes and risk exposure")
        else:
            print("• Maintain balanced approach")
            print("• Focus on high-quality setups")
            print("• Use tight risk management")
        
        print(f"\n{'=' * 100}")
        print(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'=' * 100}")

# Test execution
if __name__ == "__main__":
    print("=" * 100)
    print("🤖 AI TRADING DECISION AGENT - TEST")
    print("=" * 100)
    
    # Initialize agent
    agent = TradingDecisionAgent(capital=500000, max_positions=5)
    
    # Run comprehensive analysis
    result = agent.analyze_market()
    
    if result['success']:
        # Print trading plan
        agent.print_trading_plan()
    else:
        print(f"❌ Analysis failed: {result['error']}")