# Live Data-Source Adapter Smoke Evidence

Read-only smoke runs executed on **December 14, 2026** from the local runtime. These prove the endpoints were reachable during this run; they do not prove continuous availability, completeness, or research conclusions.

## SEC EDGAR (US issuer profile, filings, and XBRL)

- Command: `python -m research_runtime.cli sec-issuer NWPX --out evidence/nwpx.json --report evidence/nwpx.md`
- Result: passed. Resolved **NWPX Infrastructure, Inc.**, CIK **0001001385**; response included the SEC issuer submissions index and companyfacts data (1,002 recent-index entries and 605 matching normalized fact observations at retrieval).
- Retrieved at: `2026-12-14T17:18:02Z`.
- Endpoints: [SEC ticker directory](https://www.sec.gov/files/company_tickers.json), [CIK submissions JSON](https://data.sec.gov/submissions/CIK0001001385.json), [companyfacts JSON](https://data.sec.gov/api/xbrl/companyfacts/CIK0001001385.json).
- The generated evidence bundle and Markdown retrieval report were saved outside the repository workspace. Contact information used in the SEC request is intentionally not recorded here.
- Boundary: SEC filings and tagged facts only. This smoke did not obtain a quote, trading volume, spread, or market capitalization.

## BSE India selected filing download

- Command: `python -m research_runtime.cli exchange-filing <selected BSE filing URL> --out-dir evidence/india --manifest evidence/bse-download.json`
- Result: passed. Retrieved the BSE-hosted D-Link (India) Limited board-meeting outcome and audited results document for the year ended March 31, 2025.
- Retrieved at: `2026-12-14T17:16:06Z`; MIME type `application/pdf`; **3,843,038 bytes**.
- Official source: [BSE-hosted filing PDF](https://www.bseindia.com/xml-data/corpfiling/AttachHis/2c469028-6212-4863-9e89-8f2073737c46.pdf).
- SHA-256 of saved raw bytes: `527a088b41b0d9fd1f5eb40525024b44f0805d77ce68cc7237720b3c444672c8`.
- Boundary: this tests retrieval and byte preservation only. The runtime does not parse or interpret this PDF and does not crawl the exchange site.

## Manual-input preflight

Ran `preflight-csv prices fixtures/manual/prices.csv`; result **pass**, one row, all required columns present, no freshness/liquidity warnings. The fixture is synthetic. Deterministic edge-case tests separately verify stale-date and zero-volume flags.

## Alpha Vantage daily price adapter

- The adapter is implemented against Alpha Vantage's documented `TIME_SERIES_DAILY` request/response shape and tested with deterministic responses, including key redaction and provider error cases.
- A live quote was not obtained: the official demo key returned its documented demo-only notice, and no personal provider key is committed or available to CI. Use `ALPHAVANTAGE_API_KEY` with a provider-covered US/India symbol for a live run; check date freshness and terms. This feature is **documented and unit-tested, but live account access is untested**.
- Provider documentation and terms: [API docs](https://www.alphavantage.co/documentation/), [terms](https://www.alphavantage.co/terms_of_service/).

## Reproducing the checks

The SEC request needs `SEC_USER_AGENT` with an identifying name and real contact email. Alpha Vantage requests need a personal provider API key. Run the commands in [`../references/runtime.md`](../references/runtime.md). GitHub Actions uses mocked deterministic provider responses and never contacts live providers or needs credentials.
