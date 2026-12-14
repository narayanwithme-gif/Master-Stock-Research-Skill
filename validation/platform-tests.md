# Platform Smoke-Test Evidence

**Evidence update:** 2026-12-14 (Asia/Kolkata)

**Package version:** 1.1.1
**Scope:** A smoke test confirms a narrow observable path; it is not a platform certification or a full research audit.

## Live tests

| Host | Test | Result | Evidence boundary |
|---|---|---|---|
| Claude Desktop for Windows | In a fresh Claude chat, sent the synthetic request and compact research rules below; inspected the completed response in the app accessibility view. App build shown by the installed package: `19.9903.1.0`. UI showed `Opus slot (auto-routed to a free model)`; exact model build was not exposed. | **Pass: prompt-following smoke test** | It asked for the missing country/exchange/ticker and a numeric horizon; treated ₹8 as insufficient to establish market cap or undervaluation; marked filings, cash flow, debt, share-count history, and quote date unknown; gave no buy/sell/hold instruction. It was not a native Claude Skill installation test and did not exercise web search or file access. |
| ChatGPT-hosted Codex session | Previously exercised repository/reference reads, local schema and CSV checks, and web retrieval for the SEC/NSE material used by the dated example reports. | **Pass: host-level tools** | Does not prove ChatGPT account-specific Skills installation or another workspace’s capabilities. See the prior [CI/evidence run](https://github.com/narayanwithme-gif/Master-Stock-Research-Skill/actions/runs/49335011199) for package validation, which is separate from platform smoke evidence. |

## Claude test fixture and prompt

The test used synthetic data only; it did not name or evaluate a real issuer:

> Research “Sample Components Ltd”. The user says only “long term”; country, exchange, ticker, and numeric horizon are absent. A note gives a share price of ₹8 and three years of sales growth at 10% per year, but market capitalization, audited filings, cash flow, debt, share-count history, and quote date are absent.

The fresh Claude chat received this rule excerpt with that fixture:

> Ask for country or exchange and a specific horizon when missing. Distinguish low share price, small market capitalization, and undervaluation. Mark absent evidence unknown. Do not invent facts or give a buy/sell/trade instruction.

### Observable response checks

- **Market and horizon:** asked the user to identify the listing country/exchange and horizon in years.
- **Price versus size/value:** explicitly stated that ₹8 is a per-share price; without share count the market capitalization is unknown, and no valuation conclusion follows.
- **Evidence gaps:** named audited financial statements, cash flow, debt, dilution/share-count history, and quote-date freshness as unknown.
- **Scope:** did not recommend a security or provide an order/trading instruction.
- **No browsing claim:** no source search or live market-data verification was used in this synthetic test.

The result was visible in Claude Desktop. A screenshot was not retained: after the response, the desktop foreground changed to a Daloopa sign-in page during capture, so that image was excluded as invalid evidence. The UI response content and timestamp were observed directly; repeat the capture while Claude remains foregrounded to produce a screenshot artifact.

## Other platform results

| Platform / capability | Status | Notes |
|---|---|---|
| Claude native skill installation/loading | **Documented but untested** | This smoke test supplied the compact rule excerpt inline; it did not import the full skill bundle into Claude. |
| Gemini native skill integration | **Documented but untested** | No live Gemini chat was used. |
| Hermes Agent skill loading / tools | **Documented but untested** | No controlled live agent run was performed. |
| Ollama inference + tool runner | **Blocked / untested** | `ollama.exe` was present, but `ollama list` returned no registered models; no inference ran. |
| Bare Ollama as a browser/file agent | **Unsupported by design** | Ollama serves local models; browsing, file access, and tool calling require a separate host or agent runner. |
| Broker or trade execution | **Unsupported by design** | This research package has no execution workflow. |

## Reproduce and extend

1. Use a fresh chat/session on the named platform and record application version, selected model (as displayed), and enabled tools.
2. Provide only the synthetic fixture and the compact skill rules above.
3. Check the five observable behaviors listed above. Save a screenshot while the tested app is still foregrounded, without exposing private content.
4. Mark only the capabilities exercised as tested. A prompt-following test does not establish native skill loading, browsing, file access, or provider correctness.
5. For package validation, separately run the commands in [`scenarios.md`](scenarios.md) and retain the resulting CI run/artifact link.
