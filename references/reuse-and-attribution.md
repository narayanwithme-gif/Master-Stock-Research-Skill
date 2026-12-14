# Source Review, Reuse, and Attribution

The repositories below were reviewed on 2026-12-14. The package adopts methods and workflow patterns, not source files, scripts, dependency stacks, ratings, or trading outputs. This avoids importing platform-specific code and limits the package to original wording.

| Repository | Useful ideas adopted | Excluded | License/dependency review |
|---|---|---|---|
| [tradermonty/claude-trading-skills](https://github.com/tradermonty/claude-trading-skills) | Staged research, screens, checklists, data-source labeling, and comparisons | Technical setup scoring, entry/exit planning, API-gated screener behavior | MIT. Its `pyproject.toml` lists `jsonschema`, `packaging`, `PyYAML`, `requests`, `scipy`, and `yfinance` plus optional extras. None are included. |
| [brainbytes-dev/everything-claude-trading](https://github.com/brainbytes-dev/everything-claude-trading) | Quantitative sanity checks, data quality, stress/scenario framing | Large Claude Code agent/command/skill collection, strategy backtesting, brokerage/execution | MIT in `LICENSE` and `package.json`. No npm package or script is copied; no runtime dependency is included. |
| [Jakeschincariol/day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill) | Explicit universe hygiene, dated quote checks, and liquidity-aware screening | Intraday charts, alerting, entry/exit, stops, time-machine simulation, broker flows | MIT. README describes plain Python tools using public Yahoo/Nasdaq/SEC sources; no code or provider assumptions are imported. The submitted URL redirects to the fork `LtheKid/Jakeschincariol-day-trader-skill`, whose license file is MIT. |
| [zubair-trabzada/ai-trading-claude](https://github.com/zubair-trabzada/ai-trading-claude) | Multi-angle company examination, side-by-side comparisons, readable reports | Composite Trade Score, buy/sell language, technical/sentiment trade signal, five-agent architecture | MIT. `requirements.txt` lists `reportlab>=4.0`; no PDF dependency or code is included. |

## Attribution and licenses

No substantial repository text, scripts, or assets have been copied into this package. The table above acknowledges the sources of adapted ideas and makes the review auditable. If future changes copy any substantial source portion, preserve its copyright and MIT permission notice with that portion and update this file. Do not imply the referenced projects endorse this package.

This package's original material is under the repository's MIT license. External websites, filings, and market-data providers retain their own rights and terms. Links do not grant data redistribution rights.
