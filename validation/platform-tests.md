# Platform Smoke Test Evidence

**Test date:** 2026-12-14 (Asia/Kolkata)  
**Package version:** 1.1.0
**Purpose:** Confirm a real host can use the research instructions, supplied input files, and live source tools. This is a smoke test, not a full product certification.

## Results

| Host | What was exercised | Result | Evidence and boundary |
|---|---|---|---|
| ChatGPT-hosted Codex session | Read skill/references and local CSV/JSON fixtures; ran schema and data-quality checks; used web search to retrieve SEC EDGAR and NSE/issuer filing material plus dated secondary quote data for the two reports. | **Pass for host-level tools** | Local run: 9 unit tests pass, 4 schemas validate, CSV and JSON examples validate, stale/liquidity/conflict/missing-period flags are exercised. Live sources used include the [SEC NWPX Q3 2026 filing](https://www.sec.gov/Archives/edgar/data/1001385/000143774926033927/nwpx20260930_10q.htm), [SEC NWPX 2025 10-K](https://www.sec.gov/Archives/edgar/data/1001385/000143774926005861/nwpx20251231_10k.htm), and [NSE D-Link results](https://nsearchives.nseindia.com/corporate/DLINKINDIA_09052026160055_Results_2025_26.pdf). The report files preserve sources and dates. This did not exercise ChatGPT's account-specific native Skills upload/install flow. |
| Claude Desktop | App/window availability check only | **Not run** | App existed, but its window was minimized and there was no active chat reachable for a controlled prompt test. |
| Gemini | No live session | **Not run** | No authenticated Gemini session was established or used. |
| Hermes Agent | Application inventory check only | **Not run** | App was not running; no CLI command was found in the inspected shell. |
| Ollama | Executable and local model inventory | **Blocked: no registered model** | `ollama.exe` was found, but `ollama list` returned an empty model list. No prompt or tool loop was run. |

## ChatGPT smoke-test procedure

1. Read `SKILL.md`, the source adapter and report template, and the schemas.
2. Validate the synthetic discover/research/compare request examples and the manual CSV/JSON inputs using the exact commands documented in [`scenarios.md`](scenarios.md).
3. Exercise a stale quote, zero-volume/low-traded-value row, conflicting reported values, and missing required reporting period. Confirm each warning stays explicit and conflicting values remain distinct.
4. Use the live host's web lookup to inspect primary filing records and market-data pages; use that evidence in the dated NWPX and D-Link reports. Market quote data stays labeled secondary.
5. Inspect output sections and local links; the suite verifies the required report dimensions and the package validator verifies every local link and SVG.

## Reproducible local results

```text
Ran 9 tests — OK
skill_name: master-stock-research-skill
json_schemas: 4
local_markdown_links: 47
svg_assets: 5
result: PASS
```

The public GitHub Actions run for v1.1.0 commit [`9b3daa9`](https://github.com/narayanwithme-gif/Master-Stock-Research-Skill/actions/runs/49334813945) completed successfully and uploaded a [`validation-summary` artifact](https://github.com/narayanwithme-gif/Master-Stock-Research-Skill/actions/runs/49334813945). Its single job completed all seven steps successfully. The current smoke test is tied to the host and date above. Repeat it after platform, model, tool, schema, or provider changes. A native platform test should record application/model version, account surface, enabled tools, test fixture, result, and a screenshot of the visible run before it is marked tested.
