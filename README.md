# Master Stock Research Skill

A portable, evidence-led workflow for discovering, researching, and comparing long-term small-cap and penny-stock companies. It supports **tool-enabled** research and a **manual** workflow using user-supplied filings and CSVs. It is research software, not investment advice or trade-execution software.

## Start here

1. Read [`SKILL.md`](SKILL.md).
2. Choose **Discover candidates**, **Research a company**, or **Compare a shortlist**.
3. State a country or exchange and investment horizon. If either is missing, the skill asks before screening.
4. Choose tool-enabled or manual mode. In tool-enabled mode, tell the skill which web, file, provider, or MCP tools are actually available. Manual mode accepts official filings and the CSV fields defined in [`references/data-contract.md`](references/data-contract.md).
5. Review the dated evidence, disclosed gaps, and the report in [`references/report-template.md`](references/report-template.md).

## Package map

- `SKILL.md` — portable core instructions and mode routing.
- `references/screening-criteria.md` — transparent, configurable criteria and red flags.
- `references/source-adapters.md` — US SEC EDGAR and India NSE/BSE source maps and extension contract.
- `references/data-contract.md` — CSV field definitions for manual and provider data.
- `references/platform-setup.md` — ChatGPT, Claude, Gemini, Hermes Agent, and Ollama setup/capabilities.
- `references/report-template.md` — plain-English output structure.
- `references/reuse-and-attribution.md` — reviewed source repositories, dependencies, and reuse notes.
- `examples/worked-examples.md` — dated NWPX and D-Link (India) cases.
- `validation/scenarios.md` — normal and edge-case validation outcomes and compatibility status.

## Platforms

Install the folder as an Agent Skills-compatible skill where supported. Platform-specific steps and current account limitations are in [`references/platform-setup.md`](references/platform-setup.md). A model alone does not supply browsing or local-file access: the host application must provide those tools. In particular, pair Ollama with an agent runner such as Hermes Agent for web/file/MCP tools.

## Research sources

Primary sources are preferred: regulator filings, audited financial statements, and exchange disclosures. Market data is labeled separately and carries an as-of date, exchange, currency, and source. The US and India guides start with [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces), [NSE filings](https://www.nseindia.com/companies-listing/corporate-filings-announcements), and [BSE corporate filings](https://www.bseindia.com/corporates/corporatefilings.html).

## Dependencies and license

The research core is Markdown and has no runtime dependencies. No executable code from the reviewed trading repositories is included. Platform/browser tools and an optional user-selected market-data provider are supplied by the host environment. This package is licensed under the MIT License; see [`LICENSE`](LICENSE). Third-party research inspirations and license review are documented in [`references/reuse-and-attribution.md`](references/reuse-and-attribution.md).

## Scope

The skill screens and explains evidence. It does not place orders, connect to brokerages, produce entry/exit signals, or claim a company is safe because it is cheap per share.
