# Changelog

## 1.2.0 — 2026-12-14

- Added optional Python runtime with SEC ticker resolution, filings index and XBRL companyfacts retrieval, dated source links, and Markdown evidence output.
- Added a raw official NSE/BSE filing URL downloader with redirect-domain validation and SHA-256 provenance manifest.
- Added manual CSV preflight checks for missing columns, blank values, stale prices, invalid dates, and nonpositive volume.
- Added deterministic adapter tests, live read-only smoke evidence, runtime setup documentation, and CI coverage.
- Clarified that runtime support is independent of model-platform skills; it needs a Python shell, filesystem, and HTTPS access. No quote feed is bundled.
