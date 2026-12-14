# Data Contract for Manual Inputs and Providers

Use UTF-8 CSV with one header row. Keep original source files unchanged and cite their filename and page/row in the output. Dates use ISO `YYYY-MM-DD`; timestamps use ISO 8601 with timezone. Do not mix units in a column.

For machine validation, use the JSON Schemas in [`../schemas/`](../schemas/). They define equivalent JSON arrays of row objects for the three CSV tables and a mode-specific request object. The JSON fixtures in [`../fixtures/`](../fixtures/) are synthetic test data, not real company data. Validate a JSON input with `python scripts/validate_inputs.py --schema schemas/prices.schema.json prices.json`, or a CSV directly with `python scripts/validate_inputs.py --csv --schema schemas/prices.schema.json prices.csv`, after installing `requirements-dev.txt`.

## `universe.csv` (one security per row)

Required: `company_name,ticker,exchange,country,currency,security_type,identifier`

Recommended: `sector,share_class,listing_status,source_url,as_of_date`

Use CIK for SEC issuers, ISIN where available, and company plus exchange plus ticker for other venues. Store distinct exchange listings as distinct records.

## `prices.csv` (one security, venue, and session per row)

Required: `ticker,exchange,date,currency,close,volume,source,source_url`

Recommended: `open,high,low,adjusted_close,traded_value,spread,price_type,timestamp,timezone,split_adjusted,shares_outstanding,shares_date`

`close` must be a session close, unless `price_type` says otherwise. `volume` is shares traded on that exchange only. `traded_value` must specify currency. A provider must document whether historical prices and volume are split adjusted. Never describe a quote as current without a timestamp.

## `financials.csv` (one reported value per row)

Required: `ticker,exchange,period_start,period_end,filing_date,statement,metric,value,currency,unit,basis,source,source_url`

Recommended: `filing_type,reported_or_derived,notes,source_page,provider_updated_at`

Examples for `basis`: `consolidated`, `standalone`, or `issuer-reported-segment`. Use statement labels such as `income`, `balance_sheet`, `cash_flow`, `ownership`, `corporate_action`, or `auditor`. Preserve negative values and nulls. Do not convert values without retaining the original value, scale, currency, and the conversion date/rate as notes or a second row.

## Evidence fields in provider adapters

Every adapter must map source data to: security identity; source document or quote URL; as-of/reporting period; publication or filing date; currency and scale; consolidated/standalone basis; venue; data freshness; and a quality/status note. Providers must disclose coverage limits and adjustments. A provider may supply files, an API/MCP tool, or structured search results; the research workflow must not depend on one provider's field names.

## Preflight checks

- Reject or quarantine rows without resolvable security identity, period/date, or units.
- Detect duplicate keys, missing periods, impossible dates, currency/unit drift, stale quotes, negative/zero volume, and inconsistent split adjustments.
- Match fundamental comparisons by period end and accounting basis. Match market capitalization price and share count by security class and dates.
- Keep the raw value and source beside any derived metric. Identify formula and inputs for ratios, growth, traded value, and market cap.
- Treat blank as **unknown**, not zero. A blank filing/price row is not evidence of no risk or no trading.
