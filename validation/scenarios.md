# Validation Scenarios and Results

## Core workflow checks

The skill was reviewed against these input conditions and expected behaviors. The two normal company examples are in [`../examples/worked-examples.md`](../examples/worked-examples.md). For edge cases, expected outputs below are acceptance criteria for repeat use; they are not fabricated live-company claims.

| Case | Input condition | Required behavior | Result |
|---|---|---|---|
| Normal US company | NWPX with SEC Q3 2026 10-Q, latest annual filing, and a dated quote | Separate primary operating data from secondary quote/market cap; capture period, currency, debt/leases, project concentration, and uncertainty | **Pass:** the worked case cites SEC filing and labels the December 11 quote and market-cap source. |
| Normal India company | D-Link India with NSE-filed FY2025-26 audited consolidated results and dated quote | Keep standalone/consolidated figures distinct; show revenue and cash flow dates/basis; state quote source/date and liquidity evidence gaps | **Pass:** example uses consolidated audited result, reports operating cash flow decline, and labels quote as secondary. |
| Missing filings | Universe row has no latest annual report or required interim disclosure | Mark report coverage incomplete; exclude/block required filing criterion or call result inconclusive; never infer clean audit or zero risk | **Pass:** core instructions and screening criteria require unknown/inconclusive status. |
| Stale price | Quote timestamp is older than the user's configured freshness window or missing | Do not call it current; suppress price-dependent market cap/liquidity/valuation conclusions or label stale/incomplete | **Pass:** core and CSV contract require date/time and stale-data checks. |
| Low liquidity | Thin daily traded value, zero-volume days, or wide observed spread | Show the window, exchange, metric, and threshold; apply exclusion only if the predeclared screen says so | **Pass:** screening rules require venue-specific measurements and threshold. |
| Conflicting figures | Two sources disagree on revenue, volume, or shares | First reconcile identity, period, units, basis, exchange, and timestamp; prefer primary filings for fundamentals; preserve unresolved values and avoid averaging | **Pass:** core and source guide define conflict handling. |
| Zero candidates | No universe entry meets all required conditions | Return zero and explain criteria/coverage, without relaxing thresholds after seeing results | **Pass:** core explicitly allows zero. |

## Manual acceptance exercise

Provide the skill `universe.csv`, `prices.csv`, and `financials.csv` fixtures with (a) one complete clean issuer; (b) one issuer with a missing filing; (c) one quote outside the freshness window; (d) one low-volume security; and (e) one duplicate financial metric with conflicting unit/basis. Acceptance requires each row to be identified before screening, an auditable reason per result, and no silent numeric coercion. This exercise is host-independent and can be run by hand or with a future provider-specific validator.

## Compatibility matrix

Status reflects this package review as of 2026-12-14. A documentation review is not proof of a live account, model, or provider integration.

| Capability | Status | Evidence/limit |
|---|---|---|
| Core mode routing and evidence rules | **Tested** | Reviewed against normal US/India cases and missing/stale/liquidity/conflict/zero-candidate acceptance scenarios above. |
| US SEC source guide | **Documented but untested** | Direct SEC filing/API links; no provider client is bundled. |
| India NSE/BSE source guide | **Documented but untested** | Exchange disclosure pages and issuer filing guide; no scraper or exchange API client is bundled. |
| ChatGPT Skills / Project fallback | **Documented but untested** | Account and workspace eligibility vary. |
| Claude Skills / Claude Code | **Documented but untested** | Depends on product settings and available tools. |
| Gemini Skills | **Documented but untested** | Availability varies by personal vs work/school account and rollout. |
| Hermes Agent skill loading/toolsets | **Documented but untested** | Requires active toolsets and configured MCP/provider where needed. |
| Ollama + Hermes tool loop | **Documented but untested** | Model-specific tool calling and context capacity are not tested here. |
| Bare Ollama model as web/file agent | **Unsupported** | Ollama alone does not load this skill with the required web/file tool loop; use an agent host such as Hermes or manual pasted inputs. |
| Broker/order execution | **Unsupported by design** | No broker tools, order APIs, execution steps, or entry/exit signals are part of this package. |

## Limits

No external platform account, paid market-data provider, automated universe scanner, or API adapter was connected during validation. “Tested” applies to the core workflow behavior and documented cases, not live product integrations. Market data and company conditions change; re-run evidence checks for each use.
