# Runtime and Data-Source Adapters

The portable research core stays provider-neutral. This optional Python 3.10+ runtime adds working, testable retrieval and input-preflight commands. It uses the Python standard library only; no API key or third-party package is required for the built-in adapters.

## Commands

Run from the repository root:

```console
python -m research_runtime.cli --help
python -m research_runtime.cli sec-issuer NWPX --out evidence/nwpx.json --report evidence/nwpx.md
python -m research_runtime.cli exchange-filing "https://www.bseindia.com/path/to/filing.pdf" --out-dir evidence/filings
python -m research_runtime.cli daily-price NWPX --ticker NWPX --exchange NASDAQ --currency USD --out evidence/nwpx-price.json
python -m research_runtime.cli preflight-csv prices prices.csv --out evidence/prices-check.json
python -m research_runtime.cli preflight-csv financials financials.csv
```

The CLI can be run from a terminal or any host application that exposes Python, filesystem access, and outbound HTTPS. For ChatGPT, Claude, or Gemini, run it in a connected local environment and attach the JSON/Markdown outputs; a browser-enabled chat alone does not execute this CLI. For Hermes Agent or an Ollama model, configure the host runner with shell/file/HTTP access, execute the same command, then provide the resulting evidence bundle to the model. The Ollama server by itself cannot run this workflow or retrieve sources. There are no native provider plugins or MCP servers in this package.

### SEC EDGAR adapter (US)

Set `SEC_USER_AGENT` or pass `--user-agent` with a product identifier and a real contact email. The adapter resolves an unambiguous ticker in SEC's public ticker directory, then retrieves that CIK's submissions JSON and XBRL companyfacts JSON. It retains filing dates, report dates, accession numbers, filing links, XBRL tags, values, units, periods, forms, and retrieval time. Review the linked filing: SEC-tagged facts can be amended, nonstandard, comparative, or presented on a different basis. If a ticker is ambiguous, resolve legal issuer and CIK rather than accepting a guess.

SEC EDGAR does not provide prices or liquidity. The adapter returns `market_data: null` and explicitly lists this coverage gap. Add dated quote/volume data from an exchange or a licensed market-data provider before drawing market-cap, valuation, or liquidity conclusions. The SEC requires automated requests to identify themselves and publishes fair-access guidance; keep request rates polite and never parallelize bulk downloads against the API.

Example:

```powershell
$env:SEC_USER_AGENT = "My Research Project contact analyst@example.org"
python -m research_runtime.cli sec-issuer NWPX --out evidence/nwpx.json --report evidence/nwpx.md
```

### NSE and BSE filing downloader (India)

Select a specific official filing link from the [NSE corporate filing pages](https://www.nseindia.com/companies-listing/corporate-filings-announcements) or [BSE corporate filings](https://www.bseindia.com/corporates/corporatefilings.html), then pass that URL to `exchange-filing`. The adapter allows HTTPS URLs on the exchanges' domains, saves the original bytes unchanged, and records the final URL, MIME type, retrieval time, byte count, and SHA-256 digest in a manifest. Inspect the saved source for company identity, filing date, period, currency, units, audit language, and standalone/consolidated basis.

This is deliberately a URL-based document fetcher. The exchange pages are browser-oriented, change over time, and do not have an equivalent documented public submissions/XBRL JSON API. The adapter does not scrape/crawl those pages, use undocumented exchange endpoints, extract facts from PDFs, or claim automatic filing completeness. For repeatable India coverage, preserve the official filing link and the retrieved artifact with your research run. Respect exchange site terms and data licensing.

### Daily market prices (US and India, when provider coverage is available)

The `daily-price` adapter calls Alpha Vantage's documented `TIME_SERIES_DAILY` endpoint and returns its latest available as-traded daily close and volume in a normalized price row. Obtain and provide your own key via the `ALPHAVANTAGE_API_KEY` environment variable; the CLI deliberately does not accept API keys as command-line arguments. The provider symbol must match Alpha Vantage's catalog for the specific listing; supply your own normalized ticker, exchange, and ISO 4217 currency so venue and currency remain explicit. The tool never puts the key in its output/source URL or network error message. It reports an end-of-day bar, not an intraday or real-time quote; check the returned session date for staleness. See [official API documentation](https://www.alphavantage.co/documentation/) and [provider terms](https://www.alphavantage.co/terms_of_service/).

Alpha Vantage documents global equities and daily OHLCV but coverage and real-time/delayed entitlements vary. Its terms grant personal, non-commercial use by default unless otherwise agreed. Review current rate limits, licensing, retention, and redistribution terms before use; do not redistribute provider data based only on these examples. Without a key or supported symbol, use a licensed provider of your choice or the manual CSV path. This optional provider has deterministic unit coverage; live key-based availability depends on the user's account and entitlement.

### Manual CSV adapter

`preflight-csv` checks the required columns in the [`data contract`](data-contract.md), blank fields, ISO dates, stale price dates, and nonpositive volumes. A `review` status is not a data rejection: it means a person should resolve warnings. It does not estimate a fair value, infer missing values, or replace the schema validator. Run `scripts/validate_inputs.py` against JSON/CSV for full schema validation.

## Output and reproducibility

`sec-issuer` writes a JSON evidence bundle and a Markdown retrieval report. Values remain tied to XBRL tag, unit, report period, filing date/form, and direct filing URL. `exchange-filing` writes a raw artifact plus a JSON retrieval manifest. Save the command, input URLs/files, output bundle, and retrieval timestamp alongside a report. The `evidence/` directory is only a suggested workspace; do not commit private research files unless intended.

The CLI intentionally does not calculate a composite score or automate a buy/sell decision. Screening criteria and interpretation remain in the portable core and must use transparent, user-specified thresholds. The generated retrieval report is not the full company report in [`report-template.md`](report-template.md).

## Add another provider without changing the workflow

1. Implement an adapter that emits security identity, source URL, venue, date/period, filing/publication date, original value/currency/unit, basis, freshness, and a quality note as defined in [`data-contract.md`](data-contract.md).
2. Keep provider authentication, licensing, symbols, pagination, throttling, and parsing inside that adapter.
3. Add saved representative response fixtures and deterministic unit tests; redact credentials and personal data.
4. Add an adapter command in `research_runtime/cli.py` and a concise setup section here. Do not edit the screening methodology to match provider field names.
5. Mark it tested only after a real, read-only smoke retrieval is captured with date, endpoint, and output provenance. Never store access tokens or imply a mocked test proves provider availability.
