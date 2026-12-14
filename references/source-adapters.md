# Market Source Adapters

The core workflow is market-neutral. Source adapters provide evidence and translate it to [`data-contract.md`](data-contract.md); they do not change the workflow or screening rules.

## United States

The optional built-in runtime implements an SEC ticker-directory + submissions + XBRL companyfacts adapter. See [`runtime.md`](runtime.md). It is a filings/fundamentals retrieval path, not a quote feed.

1. Resolve ticker to legal issuer and CIK; identify share class and exchange listing.
2. Use [SEC EDGAR filings](https://www.sec.gov/edgar/search/) for 10-K/10-Q/8-K, proxy statements, registration statements, and ownership filings. Use the [SEC submissions and XBRL APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) for filing history and company facts; verify material facts in the filing itself. SEC's public data APIs do not require an API key; follow its published access policy and identify automated requests appropriately.
3. Use the issuer's investor relations reports as a navigation copy, then corroborate reported fundamentals and auditor language against EDGAR.
4. Obtain quote, volume, market capitalization inputs, corporate actions, and spreads from an exchange or chosen market-data provider. SEC is not a quote feed. Record source, venue, price type, and as-of time.
5. Treat OTC, foreign issuer, ADR, and non-SEC-reporting status as a coverage distinction; do not imply SEC coverage if absent.

## India

The optional runtime downloads an explicitly selected NSE/BSE official filing URL and preserves the original bytes with a SHA-256 manifest. It does not crawl exchange pages or parse PDFs. See [`runtime.md`](runtime.md).

1. Resolve the company, NSE/BSE symbols, ISIN, share class, listing segment, and any dual listing.
2. Find annual reports, financial results, shareholding patterns, announcements, auditor reports, and corporate actions in [NSE corporate filings](https://www.nseindia.com/companies-listing/corporate-filings-announcements) and [BSE corporate filings](https://www.bseindia.com/corporates/corporatefilings.html). Use the actual filing document and label whether figures are standalone or consolidated.
3. Cross-check important filing dates and issuer notices against the other exchange when dual-listed. Preserve NSE and BSE quote/volume rows separately.
4. Use the official exchange/issuer quote for market data where accessible, or a named provider. State whether the quote is delayed, official close, or an aggregator value. Never merge venue-specific volumes without a clear consolidation method.
5. For SME listings or limited public float, assess exchange segment, trading frequency, disclosure history, and available shareholder data. Do not assume the SME label alone means a scam or an investment opportunity.

## Adding a market-data or filings provider

Implement a thin adapter that outputs the documented fields in [`data-contract.md`](data-contract.md). Keep retrieval, provider credentials, rate limits, licensing/redistribution terms, symbol mapping, and source freshness inside the adapter guide. The core accepts normalized records and evidence links. Add a provider-specific setup page and fixtures; do not fork screening logic. Review the provider's legal terms and field definitions before use. Never claim a provider API is free, complete, real-time, or redistributable without verifying its current terms.

## Source priority when evidence conflicts

For financial statements use the regulator/exchange filed report and its audit opinion first, then issuer IR. Use secondary aggregators to locate or cross-check, not silently override a primary filing. For quotes, prefer the exact exchange's data or a clearly named provider; report differences with venue/time/source. If the conflict cannot be reconciled by period, units, venue, or consolidation basis, preserve both values and mark the affected conclusion unresolved.
