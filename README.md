# AI Stock Analyzer

Automated stock analysis system for NSE stocks using technofunda analysis, machine learning, and AI agents.

## Features

- Analyze 5000+ NSE stocks
- Core Portfolio: Monthly investment opportunities
- Satellite Portfolio: Weekly swing trading opportunities
- Technofunda analysis combining technical and fundamental metrics
- ML-based prediction models
- AI agents for intelligent decision making

## Architecture

```
ai-stock-analyzer/
├── src/
│   ├── data/           # Data ingestion and storage
│   ├── analysis/       # Technical and fundamental analysis
│   ├── ml/             # Machine learning models
│   ├── agents/         # AI agents for decision making
│   ├── portfolio/      # Portfolio generation
│   └── utils/          # Utilities
├── config/             # Configuration files
├── data/               # Data storage
└── tests/              # Test suite
```

## Setup

```bash
pip install -r requirements.txt
python -m src.main
```
