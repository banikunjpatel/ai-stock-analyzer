#!/usr/bin/env python3
"""
Test Portfolio Advisor Agent - Comprehensive testing suite.

This test suite validates the Portfolio Advisor Agent functionality including:
1. Agent initialization and configuration
2. Market condition analysis
3. Portfolio recommendation generation
4. Risk assessment and allocation advice
5. Integration with other portfolio engines
6. Report generation and export functionality
"""

import sys
import os
import unittest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import tempfile

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from agents.portfolio_advisor_agent import PortfolioAdvisorAgent, PortfolioRecommendation, MarketInsight


class TestPortfolioAdvisorAgent(unittest.TestCase):
    """Test cases for Portfolio Advisor Agent."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_data_dir = Path("data/raw")
        self.test_capital = 1000000
        
        # Create test agent
        self.agent = PortfolioAdvisorAgent(
            total_capital=self.test_capital,
            core_allocation=0.70,
            satellite_allocation=0.30,
            risk_tolerance="MEDIUM",
            data_dir=str(self.test_data_dir)
        )
    
    def test_agent_initialization(self):
        """Test agent initialization and configuration."""
        print("\n1. Testing agent initialization...")
        
        # Test basic initialization
        self.assertEqual(self.agent.total_capital, self.test_capital)
        self.assertEqual(self.agent.core_allocation, 0.70)
        self.assertEqual(self.agent.satellite_allocation, 0.30)
        self.assertEqual(self.agent.risk_tolerance, "MEDIUM")
        
        # Test allocation validation
        with self.assertRaises(ValueError):
            PortfolioAdvisorAgent(
                total_capital=100000,
                core_allocation=0.60,
                satellite_allocation=0.50  # Sum > 1.0
            )
        
        # Test component initialization
        self.assertIsNotNone(self.agent.core_engine)
        self.assertIsNotNone(self.agent.allocation_engine)
        self.assertIsNotNone(self.agent.regime_detector)
        self.assertIsNotNone(self.agent.scanner)
        self.assertIsNotNone(self.agent.strategy_ensemble)
        
        print("   ✅ Agent initialization successful")
    
    @patch('agents.portfolio_advisor_agent.MarketRegimeDetector')
    def test_market_analysis(self, mock_regime_detector):
        """Test market condition analysis."""
        print("\n2. Testing market analysis...")
        
        # Mock regime detector response
        mock_regime_data = {
            'regime': 'BULL',
            'volatility': 0.025,
            'confidence': 0.85,
            'trend_strength': 0.7
        }
        
        mock_detector_instance = Mock()
        mock_detector_instance.detect_regime.return_value = mock_regime_data
        mock_regime_detector.return_value = mock_detector_instance
        
        # Create agent with mocked detector
        agent = PortfolioAdvisorAgent(total_capital=100000)
        agent.regime_detector = mock_detector_instance
        
        # Test market analysis
        market_insight = agent.analyze_market_conditions()
        
        self.assertIsInstance(market_insight, MarketInsight)
        self.assertEqual(market_insight.regime, 'BULL')
        self.assertEqual(market_insight.volatility, 'MEDIUM')
        self.assertIsInstance(market_insight.key_factors, list)
        self.assertIsInstance(market_insight.risk_factors, list)
        self.assertIsInstance(market_insight.opportunities, list)
        
        print(f"   Market regime: {market_insight.regime}")
        print(f"   Volatility: {market_insight.volatility}")
        print(f"   Sentiment: {market_insight.sentiment}")
        print("   ✅ Market analysis successful")
    
    def test_volatility_assessment(self):
        """Test volatility assessment logic."""
        print("\n3. Testing volatility assessment...")
        
        # Test high volatility
        regime_data = {'volatility': 0.035}
        volatility = self.agent._assess_volatility(regime_data)
        self.assertEqual(volatility, "HIGH")
        
        # Test low volatility
        regime_data = {'volatility': 0.010}
        volatility = self.agent._assess_volatility(regime_data)
        self.assertEqual(volatility, "LOW")
        
        # Test medium volatility
        regime_data = {'volatility': 0.020}
        volatility = self.agent._assess_volatility(regime_data)
        self.assertEqual(volatility, "MEDIUM")
        
        print("   ✅ Volatility assessment working correctly")
    
    def test_sentiment_assessment(self):
        """Test sentiment assessment logic."""
        print("\n4. Testing sentiment assessment...")
        
        # Test positive sentiment (bull market)
        regime_data = {'regime': 'BULL'}
        sentiment = self.agent._assess_sentiment(regime_data)
        self.assertEqual(sentiment, "POSITIVE")
        
        # Test negative sentiment (bear market)
        regime_data = {'regime': 'BEAR'}
        sentiment = self.agent._assess_sentiment(regime_data)
        self.assertEqual(sentiment, "NEGATIVE")
        
        # Test neutral sentiment (sideways market)
        regime_data = {'regime': 'SIDEWAYS'}
        sentiment = self.agent._assess_sentiment(regime_data)
        self.assertEqual(sentiment, "NEUTRAL")
        
        print("   ✅ Sentiment assessment working correctly")
    
    def test_score_adjustment(self):
        """Test market-based score adjustment."""
        print("\n5. Testing score adjustment...")
        
        base_score = 7.0
        
        # Test bull market adjustment
        bull_insight = MarketInsight(
            regime="BULL", volatility="LOW", sentiment="POSITIVE",
            key_factors=[], risk_factors=[], opportunities=[]
        )
        adjusted_score = self.agent._adjust_score_for_market(base_score, bull_insight)
        self.assertGreater(adjusted_score, base_score)
        
        # Test bear market adjustment
        bear_insight = MarketInsight(
            regime="BEAR", volatility="HIGH", sentiment="NEGATIVE",
            key_factors=[], risk_factors=[], opportunities=[]
        )
        adjusted_score = self.agent._adjust_score_for_market(base_score, bear_insight)
        self.assertLess(adjusted_score, base_score)
        
        print("   ✅ Score adjustment working correctly")
    
    @patch('agents.portfolio_advisor_agent.CorePortfolioEngine')
    def test_core_recommendations(self, mock_core_engine):
        """Test core portfolio recommendation generation."""
        print("\n6. Testing core recommendations...")
        
        # Mock core engine response
        mock_candidates = [
            {
                'symbol': 'RELIANCE',
                'core_score': 8.5,
                'price': 2500,
                'market_cap': 1500000
            },
            {
                'symbol': 'TCS',
                'core_score': 8.2,
                'price': 3200,
                'market_cap': 1200000
            }
        ]
        
        mock_engine_instance = Mock()
        mock_engine_instance.generate_core_candidates.return_value = mock_candidates
        mock_core_engine.return_value = mock_engine_instance
        
        # Create agent with mocked engine
        agent = PortfolioAdvisorAgent(total_capital=100000)
        agent.core_engine = mock_engine_instance
        
        # Create mock market insight
        market_insight = MarketInsight(
            regime="BULL", volatility="MEDIUM", sentiment="POSITIVE",
            key_factors=[], risk_factors=[], opportunities=[]
        )
        
        # Test core recommendations
        recommendations = agent._generate_core_recommendations(market_insight)
        
        self.assertIsInstance(recommendations, list)
        self.assertGreater(len(recommendations), 0)
        
        for rec in recommendations:
            self.assertIn('symbol', rec)
            self.assertIn('market_adjusted_score', rec)
            self.assertIn('recommendation_strength', rec)
        
        print(f"   Generated {len(recommendations)} core recommendations")
        print("   ✅ Core recommendations working correctly")
    
    @patch('agents.portfolio_advisor_agent.StockScanner')
    def test_satellite_recommendations(self, mock_scanner):
        """Test satellite portfolio recommendation generation."""
        print("\n7. Testing satellite recommendations...")
        
        # Mock scanner response
        mock_opportunities = [
            {
                'symbol': 'INFY',
                'total_score': 4.2,
                'breakout_strength': 0.8,
                'volume_surge': 2.5,
                'momentum_score': 0.7
            },
            {
                'symbol': 'HDFCBANK',
                'total_score': 3.8,
                'breakout_strength': 0.6,
                'volume_surge': 1.8,
                'momentum_score': 0.6
            }
        ]
        
        mock_scanner_instance = Mock()
        mock_scanner_instance.scan_stocks.return_value = mock_opportunities
        mock_scanner.return_value = mock_scanner_instance
        
        # Create agent with mocked scanner
        agent = PortfolioAdvisorAgent(total_capital=100000)
        agent.scanner = mock_scanner_instance
        
        # Create mock market insight
        market_insight = MarketInsight(
            regime="BULL", volatility="MEDIUM", sentiment="POSITIVE",
            key_factors=[], risk_factors=[], opportunities=[]
        )
        
        # Test satellite recommendations
        recommendations = agent._generate_satellite_recommendations(market_insight)
        
        self.assertIsInstance(recommendations, list)
        
        for rec in recommendations:
            self.assertIn('symbol', rec)
            self.assertIn('market_adjusted_score', rec)
            self.assertIn('risk_level', rec)
            self.assertIn('time_horizon', rec)
        
        print(f"   Generated {len(recommendations)} satellite recommendations")
        print("   ✅ Satellite recommendations working correctly")
    
    def test_allocation_advice(self):
        """Test capital allocation advice generation."""
        print("\n8. Testing allocation advice...")
        
        # Create mock candidates
        core_candidates = [
            {'symbol': 'RELIANCE', 'market_adjusted_score': 8.5},
            {'symbol': 'TCS', 'market_adjusted_score': 8.2}
        ]
        
        satellite_opportunities = [
            {'symbol': 'INFY', 'market_adjusted_score': 4.2, 'risk_level': 'LOW'},
            {'symbol': 'HDFCBANK', 'market_adjusted_score': 3.8, 'risk_level': 'MEDIUM'}
        ]
        
        market_insight = MarketInsight(
            regime="BULL", volatility="MEDIUM", sentiment="POSITIVE",
            key_factors=[], risk_factors=[], opportunities=[]
        )
        
        # Test allocation advice
        allocation_advice = self.agent._generate_allocation_advice(
            core_candidates, satellite_opportunities, market_insight
        )
        
        self.assertIn('core_allocations', allocation_advice)
        self.assertIn('satellite_allocations', allocation_advice)
        self.assertIn('cash_buffer', allocation_advice)
        self.assertIn('total_invested', allocation_advice)
        self.assertIn('cash_reserved', allocation_advice)
        
        # Verify allocations
        core_total = sum(allocation_advice['core_allocations'].values())
        satellite_total = sum(allocation_advice['satellite_allocations'].values())
        total_invested = allocation_advice['total_invested']
        
        self.assertAlmostEqual(core_total + satellite_total, total_invested, places=2)
        self.assertLess(total_invested, self.test_capital)  # Should be less due to cash buffer
        
        print(f"   Core allocation: ${core_total:,.0f}")
        print(f"   Satellite allocation: ${satellite_total:,.0f}")
        print(f"   Cash buffer: {allocation_advice['cash_buffer']:.1%}")
        print("   ✅ Allocation advice working correctly")
    
    def test_overall_recommendation(self):
        """Test overall portfolio recommendation generation."""
        print("\n9. Testing overall recommendation...")
        
        # Create mock data
        core_candidates = [{'symbol': 'RELIANCE', 'market_adjusted_score': 8.5}]
        satellite_opportunities = [{'symbol': 'INFY', 'market_adjusted_score': 4.2}]
        
        market_insight = MarketInsight(
            regime="BULL", volatility="MEDIUM", sentiment="POSITIVE",
            key_factors=[], risk_factors=[], opportunities=[]
        )
        
        allocation_advice = {'cash_buffer': 0.1}
        
        # Test overall recommendation
        recommendation = self.agent._generate_overall_recommendation(
            core_candidates, satellite_opportunities, market_insight, allocation_advice
        )
        
        self.assertIsInstance(recommendation, PortfolioRecommendation)
        self.assertIn(recommendation.action, ['BUY', 'SELL', 'HOLD', 'REBALANCE'])
        self.assertGreaterEqual(recommendation.confidence, 0.0)
        self.assertLessEqual(recommendation.confidence, 1.0)
        self.assertIn(recommendation.risk_level, ['LOW', 'MEDIUM', 'HIGH'])
        self.assertIn(recommendation.time_horizon, ['SHORT', 'MEDIUM', 'LONG'])
        self.assertIsInstance(recommendation.reasoning, list)
        
        print(f"   Action: {recommendation.action}")
        print(f"   Confidence: {recommendation.confidence:.1%}")
        print(f"   Risk Level: {recommendation.risk_level}")
        print(f"   Expected Return: {recommendation.expected_return:.1%}")
        print("   ✅ Overall recommendation working correctly")
    
    def test_risk_assessment(self):
        """Test portfolio risk assessment."""
        print("\n10. Testing risk assessment...")
        
        # Test with few positions (high concentration risk)
        core_candidates = [{'symbol': 'RELIANCE'}]
        satellite_opportunities = [{'symbol': 'INFY'}]
        
        risk_assessment = self.agent._assess_portfolio_risk(core_candidates, satellite_opportunities)
        
        self.assertIn('concentration_risk', risk_assessment)
        self.assertIn('diversification', risk_assessment)
        self.assertIn('total_positions', risk_assessment)
        self.assertEqual(risk_assessment['total_positions'], 2)
        self.assertEqual(risk_assessment['concentration_risk'], 'HIGH')
        
        # Test with many positions (low concentration risk)
        core_candidates = [{'symbol': f'STOCK{i}'} for i in range(8)]
        satellite_opportunities = [{'symbol': f'SAT{i}'} for i in range(4)]
        
        risk_assessment = self.agent._assess_portfolio_risk(core_candidates, satellite_opportunities)
        self.assertEqual(risk_assessment['concentration_risk'], 'LOW')
        
        print(f"   Concentration risk assessment: working correctly")
        print("   ✅ Risk assessment working correctly")
    
    def test_recommendation_strength(self):
        """Test recommendation strength calculation."""
        print("\n11. Testing recommendation strength...")
        
        # Test strong recommendation
        strong_candidate = {
            'market_adjusted_score': 9.0,
            'ensemble_confidence': 0.9
        }
        strength = self.agent._calculate_recommendation_strength(strong_candidate)
        self.assertEqual(strength, "STRONG")
        
        # Test moderate recommendation
        moderate_candidate = {
            'market_adjusted_score': 7.0,
            'ensemble_confidence': 0.6
        }
        strength = self.agent._calculate_recommendation_strength(moderate_candidate)
        self.assertEqual(strength, "MODERATE")
        
        # Test weak recommendation
        weak_candidate = {
            'market_adjusted_score': 5.0,
            'ensemble_confidence': 0.3
        }
        strength = self.agent._calculate_recommendation_strength(weak_candidate)
        self.assertEqual(strength, "WEAK")
        
        print("   ✅ Recommendation strength calculation working correctly")
    
    def test_satellite_risk_assessment(self):
        """Test satellite opportunity risk assessment."""
        print("\n12. Testing satellite risk assessment...")
        
        # Test low risk opportunity
        low_risk_opp = {
            'breakout_strength': 0.9,
            'volume_surge': 2.5
        }
        risk = self.agent._assess_satellite_risk(low_risk_opp)
        self.assertEqual(risk, "LOW")
        
        # Test medium risk opportunity
        medium_risk_opp = {
            'breakout_strength': 0.6,
            'volume_surge': 1.8
        }
        risk = self.agent._assess_satellite_risk(medium_risk_opp)
        self.assertEqual(risk, "MEDIUM")
        
        # Test high risk opportunity
        high_risk_opp = {
            'breakout_strength': 0.3,
            'volume_surge': 1.0
        }
        risk = self.agent._assess_satellite_risk(high_risk_opp)
        self.assertEqual(risk, "HIGH")
        
        print("   ✅ Satellite risk assessment working correctly")
    
    @patch('agents.portfolio_advisor_agent.PortfolioAdvisorAgent._generate_core_recommendations')
    @patch('agents.portfolio_advisor_agent.PortfolioAdvisorAgent._generate_satellite_recommendations')
    @patch('agents.portfolio_advisor_agent.PortfolioAdvisorAgent.analyze_market_conditions')
    def test_full_recommendation_generation(self, mock_market, mock_satellite, mock_core):
        """Test full recommendation generation process."""
        print("\n13. Testing full recommendation generation...")
        
        # Mock market conditions
        mock_market.return_value = MarketInsight(
            regime="BULL", volatility="MEDIUM", sentiment="POSITIVE",
            key_factors=["Strong momentum"], risk_factors=["Volatility"],
            opportunities=["Growth stocks"]
        )
        
        # Mock core recommendations
        mock_core.return_value = [
            {'symbol': 'RELIANCE', 'market_adjusted_score': 8.5, 'ensemble_confidence': 0.8}
        ]
        
        # Mock satellite recommendations
        mock_satellite.return_value = [
            {'symbol': 'INFY', 'market_adjusted_score': 4.2, 'risk_level': 'LOW'}
        ]
        
        # Generate recommendations
        recommendations = self.agent.generate_portfolio_recommendations()
        
        # Verify structure
        self.assertIn('timestamp', recommendations)
        self.assertIn('market_insight', recommendations)
        self.assertIn('core_portfolio', recommendations)
        self.assertIn('satellite_portfolio', recommendations)
        self.assertIn('allocation_advice', recommendations)
        self.assertIn('overall_recommendation', recommendations)
        self.assertIn('risk_assessment', recommendations)
        self.assertIn('next_review_date', recommendations)
        
        # Verify data types
        self.assertIsInstance(recommendations['core_portfolio'], list)
        self.assertIsInstance(recommendations['satellite_portfolio'], list)
        self.assertIsInstance(recommendations['allocation_advice'], dict)
        self.assertIsInstance(recommendations['overall_recommendation'], dict)
        
        print("   ✅ Full recommendation generation working correctly")
    
    def test_export_functionality(self):
        """Test recommendation export functionality."""
        print("\n14. Testing export functionality...")
        
        # Create mock recommendations
        mock_recommendations = {
            'timestamp': datetime.now().isoformat(),
            'market_insight': {
                'regime': 'BULL',
                'volatility': 'MEDIUM',
                'sentiment': 'POSITIVE'
            },
            'core_portfolio': [],
            'satellite_portfolio': [],
            'overall_recommendation': {
                'action': 'BUY',
                'confidence': 0.75
            }
        }
        
        self.agent.last_analysis = mock_recommendations
        
        # Test export to temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            self.agent.export_recommendations(tmp_path)
            
            # Verify file was created and contains valid JSON
            self.assertTrue(os.path.exists(tmp_path))
            
            with open(tmp_path, 'r') as f:
                exported_data = json.load(f)
            
            self.assertEqual(exported_data['market_insight']['regime'], 'BULL')
            self.assertEqual(exported_data['overall_recommendation']['action'], 'BUY')
            
        finally:
            # Clean up
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
        
        print("   ✅ Export functionality working correctly")
    
    def test_edge_cases(self):
        """Test edge cases and error handling."""
        print("\n15. Testing edge cases...")
        
        # Test with no opportunities
        market_insight = MarketInsight(
            regime="BEAR", volatility="HIGH", sentiment="NEGATIVE",
            key_factors=[], risk_factors=[], opportunities=[]
        )
        
        empty_core = []
        empty_satellite = []
        
        allocation_advice = self.agent._generate_allocation_advice(
            empty_core, empty_satellite, market_insight
        )
        
        self.assertEqual(len(allocation_advice['core_allocations']), 0)
        self.assertEqual(len(allocation_advice['satellite_allocations']), 0)
        self.assertGreater(allocation_advice['cash_buffer'], 0)
        
        # Test overall recommendation with no opportunities
        recommendation = self.agent._generate_overall_recommendation(
            empty_core, empty_satellite, market_insight, allocation_advice
        )
        
        self.assertEqual(recommendation.action, "HOLD")
        self.assertLess(recommendation.confidence, 0.5)
        
        print("   ✅ Edge cases handled correctly")


def run_integration_test():
    """Run integration test with actual components (if data available)."""
    print("\n" + "="*60)
    print("INTEGRATION TEST")
    print("="*60)
    
    try:
        # Check if test data exists
        data_dir = Path("data/raw")
        if not data_dir.exists() or len(list(data_dir.glob("*.csv"))) == 0:
            print("⚠️  No test data available for integration test")
            return
        
        # Create agent
        agent = PortfolioAdvisorAgent(
            total_capital=500000,
            core_allocation=0.70,
            satellite_allocation=0.30,
            risk_tolerance="MEDIUM"
        )
        
        print("🔄 Generating portfolio recommendations...")
        
        # Generate recommendations
        recommendations = agent.generate_portfolio_recommendations()
        
        # Print summary
        print(f"\n📊 RESULTS SUMMARY:")
        print(f"   Market Regime: {recommendations['market_insight']['regime']}")
        print(f"   Core Positions: {len(recommendations['core_portfolio'])}")
        print(f"   Satellite Positions: {len(recommendations['satellite_portfolio'])}")
        print(f"   Overall Action: {recommendations['overall_recommendation']['action']}")
        print(f"   Confidence: {recommendations['overall_recommendation']['confidence']:.1%}")
        
        # Test report generation
        print("\n📋 Testing report generation...")
        agent.print_advisory_report()
        
        print("\n✅ Integration test completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Integration test failed: {e}")
        import traceback
        traceback.print_exc()


def main():
    """Run all tests."""
    print("Portfolio Advisor Agent - Test Suite")
    print("="*50)
    
    # Run unit tests
    unittest.main(argv=[''], exit=False, verbosity=0)
    
    # Run integration test
    run_integration_test()


if __name__ == "__main__":
    main()