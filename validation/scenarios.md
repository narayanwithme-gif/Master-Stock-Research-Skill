# CI Validation, Scenarios, and Compatibility

## Automated checks

GitHub Actions runs [`../.github/workflows/validate.yml`](../.github/workflows/validate.yml) on pushes to `main`, pull requests, and manual dispatch. It installs the pinned JSON Schema validator and runs:

- JSON Schema metaschema checks for every file in `schemas/`.
- Valid and invalid request examples for discover, research, and compare modes.
- Direct CSV and JSON validation for universe, prices, and financial input tables.
- Unit checks for stale/future quotes, zero-volume and below-floor observations, conflicting reported figures, and missing required periods.
- Unit checks for SEC response normalization, missing SEC contact identification, exchange-host allowlisting and raw artifact hashes, plus manual CSV stale-price/liquidity preflight.
- Unit checks for Alpha Vantage daily-price normalization, caller-supplied currency/venue, provider error handling, and API-key redaction from output.
- Required-section checks for both complete worked reports.
- Agent Skill frontmatter, local Markdown links, and SVG XML parsing.
- GitHub issue-form YAML structure, contributor and support documents, funding-status statement, PR template evidence/validation prompts, and homepage metadata/accessibility/anchors.

Run the same checks locally from the repository root:

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python scripts/validate_package.py
python -m research_runtime.cli --help
```

Validate user data directly:

```powershell
python scripts/validate_inputs.py --csv --schema schemas/prices.schema.json prices.csv
python scripts/validate_inputs.py --schema schemas/research-request.schema.json request.json
```

The CI workflow uploads a short text summary as an Actions artifact. A passing CI run proves package and fixture checks only; it does not prove all model platforms, accounts, brokers, market feeds, or live companies behave correctly.

## Scenario coverage

| Case | Fixture or report | Automated check | Expected behavior |
|---|---|---|---|
| Valid discover/research/compare requests | `fixtures/requests/*.json` | JSON Schema tests | All three supported modes validate; country/exchange and horizon are required. |
| Missing target market | `invalid-missing-market.json` | Negative schema test | Rejected before analysis. |
| Normal manual input | `fixtures/manual/{universe,prices,financials}.{json,csv}` | Schema tests | CSV and JSON row forms validate against matching schema. |
| Missing filing period | Test passes universe plus an expected period and no matching financial rows | `missing_required_periods` unit test | Emit an explicit missing-period flag; do not impute zero or a clean filing status. |
| Stale quote | `fixtures/manual/edge-cases.json` | `stale_price_rows` unit test | Quote is flagged by age against the supplied cutoff and maximum age. |
| Low/zero liquidity | Same synthetic edge fixture | `low_liquidity_rows` unit test | Below-floor traded value and zero volume are separately flagged. |
| Conflicting figures | Same synthetic edge fixture | `conflicting_financial_rows` unit test | Both values and source labels remain visible; no averaging. |
| Runtime provider responses | `tests/test_runtime.py` deterministic mock responses | Runtime unit tests | SEC mapping retains units/periods/source links; exchange download preserves bytes; unsafe host and missing contact are rejected. Live network availability is recorded separately. |
| Normal US and India company cases | [NWPX](../examples/us-nwpx-report.md), [D-Link India](../examples/india-dlink-report.md) | Required-section test + human source review | Dated, sourced reports cover business, screen, cash, debt, dilution, ownership, audit, liquidity, valuation, counter-case, invalidators, and verification gaps. |
| Zero candidates | Core skill instructions | Manual policy check | Report zero and disclose universe coverage; do not silently relax thresholds. |

Every fixture is synthetic except for the two separately sourced worked reports. Passing the fixtures does not establish the accuracy of an outside provider's data.

## Platform test evidence

See [`platform-tests.md`](platform-tests.md) for the host, capabilities exercised, outcome, and explicit boundaries of the live smoke test. Do not infer native platform skill installation from a successful host-level test.

## Compatibility matrix

Status as of **December 14, 2026**. “Tested” is tied to named checks and evidence, not an entire product family.

| Capability | Status | Evidence / limit |
|---|---|---|
| Package schemas, fixtures, link checks, report structure, and quality helpers | **Tested locally and in GitHub Actions** | 18 Python unit tests, 4 schemas, Markdown links, issue forms, homepage links, and community document checks passed. See the [latest successful Actions run](https://github.com/narayanwithme-gif/Master-Stock-Research-Skill/actions/workflows/validate.yml). |
| Python runtime host integration | **Tested locally** | CLI commands ran with Python 3.11 on Windows. The package does not install a native ChatGPT/Claude/Gemini plugin or grant a model shell access. |
| Runtime CLI and deterministic provider adapter tests | **Tested locally and in GitHub Actions** | `sec-issuer`, `exchange-filing`, and `preflight-csv`; mocked transport tests cover normalization, source retention, URL allowlist, raw hashes, and flags. CI tests do not establish live endpoint availability. |
| Live SEC EDGAR data retrieval | **Tested** | See [`adapter-smoke-tests.md`](adapter-smoke-tests.md) for a dated, read-only retrieval and sanitized provenance. |
| Live NSE/BSE selected-filing download | **Tested** | See [`adapter-smoke-tests.md`](adapter-smoke-tests.md); this verifies URL retrieval only, not completeness or PDF extraction. |
| Alpha Vantage daily price adapter | **Documented but untested against a personal API key** | Deterministic response tests pass; the public demo key returned a demo-only notice. A real key and provider-covered symbol are required for live retrieval. No API key is stored in this repository. |
| India exchange automated company facts/quote API | **Unsupported by built-in runtime** | Use the official filing links manually and bring a separately licensed provider for structured market data. No undocumented endpoints are called. |
| ChatGPT-hosted tool-enabled smoke | **Tested in this session** | Current ChatGPT/Codex host read repository files and used web lookup to retrieve SEC/NSE and dated market-source material. This does not test the native ChatGPT Skills upload flow or another account's entitlements. |
| ChatGPT native Skills / Project installation | **Documented but untested** | Account/workspace feature availability and upload behavior vary. |
| Claude Desktop inline-rule smoke test | **Tested** | Fresh Windows Claude Desktop chat followed the synthetic request and compact research rules; see [`platform-tests.md`](platform-tests.md). Native skill installation, browsing, and file access remain untested. |
| Gemini Skills | **Documented but untested** | No signed-in Gemini session was tested. |
| Hermes Agent skill loading | **Documented but untested** | Hermes application was not running and no CLI command was available in this host inspection. |
| Ollama model/tool loop | **Documented but untested** | Ollama executable was present; `ollama list` showed no registered models, so no inference or tool loop could be run. |
| Bare Ollama as web/file agent | **Unsupported** | A model server alone does not provide a skill loader or external tool loop. |
| Broker/order execution | **Unsupported by design** | No broker tools, order APIs, execution steps, or entry/exit signals are included. |

## Limits

The company reports are worked examples with dated public-source evidence, not automated forecasts. CI does not pull market data or validate whether a quoted price is still current. It cannot prove exchange universe coverage, audit a source provider, or test account-specific login, browsing, file access, and model tool-call behavior on every host. Re-run the evidence workflow for each use and keep unavailable values marked unknown.
