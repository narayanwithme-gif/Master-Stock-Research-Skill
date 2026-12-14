<div align="center">
  <a href="#start-here"><img src="assets/research-hero.svg" alt="Master Stock Research Skill — evidence first, patient investing" width="100%"></a>

  <p><strong>A portable, evidence-led research workflow for long-term small-cap and penny-stock companies.</strong></p>

  <p>
    <a href="SKILL.md"><img alt="Portable skill" src="https://img.shields.io/badge/Portable-Agent%20Skill-173B38?style=for-the-badge&logo=readthedocs&logoColor=white"></a>
    <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/License-MIT-C89B55?style=for-the-badge"></a>
    <a href="https://github.com/narayanwithme-gif/Master-Stock-Research-Skill/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/narayanwithme-gif/Master-Stock-Research-Skill?style=for-the-badge&color=557C71"></a>
    <a href="references/source-adapters.md"><img alt="US and India sources" src="https://img.shields.io/badge/Markets-US%20%2B%20India-294C67?style=for-the-badge"></a>
    <a href="https://github.com/narayanwithme-gif/Master-Stock-Research-Skill/actions/workflows/validate.yml"><img alt="CI validation" src="https://github.com/narayanwithme-gif/Master-Stock-Research-Skill/actions/workflows/validate.yml/badge.svg"></a>
    <img alt="Research only" src="https://img.shields.io/badge/Focus-Research%20only-49566A?style=for-the-badge">
  </p>

  <p><sub>Discover candidates · investigate evidence · compare a shortlist</sub></p>
</div>

---

## Explore the workflow

Choose a visual card to jump into that part of the guide.

<p align="center">
  <a href="#discover-candidates"><img src="assets/card-discover.svg" alt="Discover candidates: transparent screens, country and horizon" width="24%"></a>
  <a href="#research-a-company"><img src="assets/card-research.svg" alt="Research a company: filings, fundamentals, risks" width="24%"></a>
  <a href="#compare-a-shortlist"><img src="assets/card-compare.svg" alt="Compare a shortlist: evidence side by side" width="24%"></a>
  <a href="#choose-your-setup"><img src="assets/card-setup.svg" alt="Choose your setup: tool-enabled or manual mode" width="24%"></a>
</p>

<details>
<summary><strong>What makes this workflow different?</strong></summary>
<br>

It separates a low share price from small market capitalization and from an undervalued business. Material claims carry sources and dates; missing or conflicting evidence stays visible. A screen can return zero candidates. The skill supports research and comparison, never trade execution.
</details>

## Start here

1. Read the [portable skill instructions](SKILL.md).
2. Choose **discover candidates**, **research a company**, or **compare a shortlist**.
3. Provide a **country or exchange** and **investment horizon**. The workflow asks if either is missing.
4. Pick [tool-enabled or manual mode](#choose-your-setup). The optional Python runtime retrieves SEC issuer filings/XBRL, selected official NSE/BSE filings, daily prices through a configured Alpha Vantage key, and checks manual CSVs.
5. Review the cited evidence, data-quality flags, and [report template](references/report-template.md).

> **Project homepage:** [Open the premium workflow guide](https://narayanwithme-gif.github.io/Master-Stock-Research-Skill/). Browse the [repository](https://github.com/narayanwithme-gif/Master-Stock-Research-Skill) for source, issues, and releases.

## Discover candidates

Set transparent inclusion thresholds before screening. Define market-cap range, minimum reporting history, liquidity floor, and any exclusions. Do not use a low nominal share price as a proxy for value. Review the [screening criteria](references/screening-criteria.md) and [source adapters](references/source-adapters.md) first.

## Research a company

The report explains the business, why it passed the screen, the strongest case for and against it, thesis breakers, and facts that still need verification. It checks revenue quality, operating cash flow, debt and runway, dilution, ownership and governance, valuation, and trading liquidity. It flags missing filings, auditor concerns, repeated reverse splits, and promotion only when the evidence supports the flag.

## Compare a shortlist

Compare companies using the same reporting periods, currency, and market-data cutoff where possible. Keep unavailable values and accounting differences visible instead of filling gaps with guesses. See the [report template](references/report-template.md) and [worked examples](examples/worked-examples.md).

## Choose your setup

| Mode | What you provide | What the workflow can do |
|---|---|---|
| **Tool-enabled** | A host with browsing, file access, and any optional provider tools you choose | Locate official filings, inspect supplied files, and cite dated market data. The host—not the skill—supplies these capabilities. |
| **Manual** | Official filings plus CSVs matching the [data contract](references/data-contract.md) | Analyze provided evidence, check internal consistency, and report gaps without requiring live connections. |

### Run the optional research runtime

Python 3.10+; runtime uses only the standard library. From the repository root:

```powershell
python -m research_runtime.cli --help
$env:SEC_USER_AGENT = "Your Project Name contact you@example.org"
python -m research_runtime.cli sec-issuer NWPX --out evidence/nwpx.json --report evidence/nwpx.md
python -m research_runtime.cli exchange-filing "https://www.bseindia.com/.../filing.pdf" --out-dir evidence/india
$env:ALPHAVANTAGE_API_KEY = "your-provider-key"
python -m research_runtime.cli daily-price NWPX --ticker NWPX --exchange NASDAQ --currency USD --out evidence/nwpx-price.json
python -m research_runtime.cli preflight-csv prices prices.csv --out evidence/prices-preflight.json
```

Use a real contact address in `SEC_USER_AGENT`, as required by SEC automated access guidance. The daily price adapter uses Alpha Vantage's documented end-of-day API and requires your own key; confirm ticker mapping, quote date, currency, coverage, and current provider terms. The SEC adapter retrieves the SEC ticker directory, submissions history, and company XBRL facts. The NSE/BSE adapter downloads only a filing URL you select from the exchange; it does not crawl exchange pages or interpret the filing. Runtime output is a research input with limitations, not a completed recommendation. See [runtime and adapter guide](references/runtime.md).

<details>
<summary><strong>Platform setup: ChatGPT, Claude, Gemini, Hermes, and Ollama</strong></summary>
<br>

Follow the platform-specific installation and capability notes in [`references/platform-setup.md`](references/platform-setup.md). Ollama needs a host application or agent runner such as Hermes Agent for web, file, or tool access; the model server alone does not provide them.
</details>

## What is inside

| Guide | Use it for |
|---|---|
| [`SKILL.md`](SKILL.md) | Portable core instructions and mode routing |
| [`CHANGELOG.md`](CHANGELOG.md) | Release history |
| [`references/screening-criteria.md`](references/screening-criteria.md) | Configurable thresholds and evidence-based flags |
| [`references/source-adapters.md`](references/source-adapters.md) | US SEC EDGAR and India NSE/BSE sources; provider extension contract |
| [`references/data-contract.md`](references/data-contract.md) | CSV fields for manual analysis and provider adapters |
| [`references/runtime.md`](references/runtime.md) | Executable CLI, live adapters, output contract, and extension points |
| [`research_runtime/`](research_runtime/) | Standard-library SEC and exchange-filing adapters plus manual-input preflight |
| [`schemas/`](schemas/) | Machine-readable request and CSV-row JSON Schemas |
| [`fixtures/`](fixtures/) | Synthetic valid and edge-case request/data fixtures |
| [`references/platform-setup.md`](references/platform-setup.md) | ChatGPT, Claude, Gemini, Hermes Agent, and Ollama setup |
| [`references/report-template.md`](references/report-template.md) | Plain-English research and comparison report structure |
| [`references/reuse-and-attribution.md`](references/reuse-and-attribution.md) | Reviewed repositories, dependencies, licenses, and reuse notes |
| [`examples/worked-examples.md`](examples/worked-examples.md) | Index to complete US and India research reports |
| [`validation/scenarios.md`](validation/scenarios.md) | CI checks, scenario coverage, platform test evidence, and support status |

## Community

- [Contributing guide](CONTRIBUTING.md) — scope, evidence expectations, and local validation commands.
- [Code of Conduct](CODE_OF_CONDUCT.md) — community standards and private reporting route.
- [Support and funding](SUPPORT.md) — help channels, privacy guidance, and current funding status.
- Pull requests use the [contribution template](.github/pull_request_template.md).
- [Open a bug report](https://github.com/narayanwithme-gif/Master-Stock-Research-Skill/issues/new?template=bug_report.yml) or [request a feature](https://github.com/narayanwithme-gif/Master-Stock-Research-Skill/issues/new?template=feature_request.yml).

## Source standards

Primary sources take priority: regulator filings, audited financial statements, and exchange disclosures. Market data must state its source, currency, exchange, and as-of date. The US and India guides start with [SEC EDGAR](https://www.sec.gov/search-filings/edgar-application-programming-interfaces), [NSE filings](https://www.nseindia.com/companies-listing/corporate-filings-announcements), and [BSE corporate filings](https://www.bseindia.com/corporates/corporatefilings.html).

## CI and compatibility

GitHub Actions validates schemas, representative valid/invalid inputs, runtime adapter unit tests, stale-price/liquidity/conflict checks, skill metadata, links, assets, issue forms, the PR template, support/funding statement, community documents, and homepage accessibility on each push and pull request. The compatibility guide distinguishes automated package checks from real platform smoke tests and untested platform-native integrations. Read the [CI workflow and platform evidence](validation/scenarios.md).

Current release: [v1.2.1](https://github.com/narayanwithme-gif/Master-Stock-Research-Skill/releases/latest) · [latest CI run](https://github.com/narayanwithme-gif/Master-Stock-Research-Skill/actions/workflows/validate.yml)

## License and scope

The research workflow remains portable Markdown. An optional Python standard-library runtime is provided for evidence retrieval and CSV preflight; it includes no executable code from the reviewed trading repositories. Licensed under MIT; see [`LICENSE`](LICENSE) and the [reuse and attribution notes](references/reuse-and-attribution.md).

This skill screens and explains evidence. It does not place orders, connect to brokerages, produce entry or exit signals, or treat a low share price as proof of value.
