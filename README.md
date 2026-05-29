# Serenity Bottleneck Arbitrage · A-share Supply Chain v2.0

> "When everyone is digging for gold, buy the shovels. When everyone buys shovels, buy the steel for the shovels." — Serenity Methodology

## What's New in v2.0

- **Dynamic Super-Trend Detection**: No longer hardcoded to AI. Identifies the current dominant trend, then maps its physical supply chain.
- **Hot Money Sentiment Layer**: Turnover analysis, distribution vs accumulation detection.
- **News Catalyst Matrix**: Weekend risk assessment, regulatory inquiry risk, catalyst freshness scoring.
- **Pseudo-Trend Filtering**: Distinguishes real super-trends from defensive rotations (e.g., power utilities).
- **7-Factor Scoring**: Added irreplaceability weight (×2), industry stage premium, and buying-room score.
- **Multi-Chain Comparison**: Ranks super-trends against each other for capital allocation.

## Mapped Supply Chains

| Chain | Stage | Catalyst | Key L3 Bottlenecks |
|-------|-------|----------|-------------------|
| AI Infrastructure | Active | NVIDIA GB300 | Electronic gases, quartz, HVLP copper, PPO resin, MLCC nickel |
| ⚡ 800V Power | 🆕 Just launched | Jensen Huang announcement | Fluoropolymer insulation, film capacitors, HV PCB |
| 🤖 Humanoid Robots | Building | Tesla Bot mass production | RV reducers, roller screws, powder metallurgy gears |
| 💡 Optical CPO | Early | Copper→Optical transition | Specialty fiber, optical connectors, silicon photonics |

## Quick Start

```bash
pip install requests akshare
python scripts/scalp.py           # Short-term screener
python scripts/bottleneck.py      # Supply chain engine
python scripts/name_hunter.py     # Name-premium scanner
```

## 7-Factor Framework (v2.0)

| Factor | Weight | Meaning |
|--------|:------:|---------|
| Irreplaceability | ×2 | How many global suppliers? Switching cost? |
| Capacity Elasticity | ×1 | Expansion speed |
| Customer Verification | ×1 | Entered core supply chain? |
| Dilution Risk | ×1 | Share dilution probability |
| Geopolitical Risk | ×1 | Sanction exposure |
| Valuation | ×1.5 | PE + 30-day run-up premium |
| Industry Stage | ×1 | Catalyst timing window |

## Risk Rules

- Market drop >1.5% → no positions
- Volume < 700B → half positions only
- Single stock turnover >25% → avoid
- Single stock -7% → mandatory stop loss
- Friday before close → reduce positions
- Before World Cup/holidays → reduce total exposure

## License

MIT
