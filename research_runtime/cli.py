"""Command line interface for reproducible evidence retrieval and preflight."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from .providers import SourceError, alpha_vantage_daily_price, csv_preflight, download_exchange_filing, sec_company


def _write_json(data: Any, path: str | None) -> None:
    encoded = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if path:
        target = Path(path); target.parent.mkdir(parents=True, exist_ok=True); target.write_text(encoded, encoding="utf-8")
        print(f"Wrote {target}")
    else:
        print(encoded, end="")


def _sec_report(bundle: dict[str, Any]) -> str:
    identity = bundle["identity"]
    filings = bundle["filings"]
    facts = bundle["financial_facts"]
    lines = [f"# Evidence retrieval: {identity.get('legal_name')} ({identity['ticker']})", "",
             f"Retrieved: {bundle['retrieved_at']}  ", f"SEC CIK: {identity['cik']}  ",
             f"Exchange values in SEC profile: {', '.join(identity.get('exchanges') or []) or 'not reported'}", "",
             "> This is an evidence bundle, not a completed investment analysis. No market price, market capitalization, liquidity, or valuation data is supplied by SEC EDGAR.", "",
             "## Recent filings", "", "| Filed | Form | Period | Filing link |", "|---|---|---|---|"]
    for filing in filings[:20]:
        lines.append(f"| {filing['filing_date']} | {filing['form']} | {filing.get('report_date') or '—'} | [source]({filing['url']}) |")
    lines += ["", "## XBRL facts available", "", "The rows below are directly sourced XBRL observations. They are not yet reconciled, annualized, or judged; inspect the linked filing and confirm accounting basis before comparing.", "",
              "| Metric | Value | Unit | Period | Filed | Form | Tag | Source |", "|---|---:|---|---|---|---|---|---|"]
    seen = set()
    for fact in facts:
        key = (fact["metric"], fact.get("period_end"), fact.get("period_start"), fact.get("form"))
        if key in seen: continue
        seen.add(key)
        val = fact.get("value")
        lines.append(f"| {fact['metric']} | {val if val is not None else 'unknown'} | {fact.get('unit') or 'unknown'} | {fact.get('period_start') or 'instant'} to {fact.get('period_end') or 'unknown'} | {fact.get('filing_date') or 'unknown'} | {fact.get('form') or 'unknown'} | `{fact['tag']}` | [filing]({fact.get('source_url') or ''}) |")
    if not seen: lines.append("| No matching standard XBRL tags in retrieved recent filings | — | — | — | — | — | — | — |")
    lines += ["", "## Coverage gaps to resolve", ""] + [f"- {lim}" for lim in bundle["limitations"]]
    lines += ["- Obtain a dated quote/volume and shares outstanding from a named provider; calculate market capitalization with the stated share class and date.",
              "- Inspect annual and quarterly filing PDFs/HTML for auditor opinion, revenue concentration, dilution, ownership, related parties, and cash/debt definitions.",
              "- Compare every presented value on matching period, units, currency, and consolidated/standalone basis.", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="msr", description="Evidence-oriented small-cap research retrieval and preflight tools")
    sub = parser.add_subparsers(dest="command", required=True)
    sec = sub.add_parser("sec-issuer", help="Fetch issuer identity, SEC filing index, and XBRL company facts")
    sec.add_argument("ticker"); sec.add_argument("--user-agent", help="Identify product and real contact email; SEC_USER_AGENT also supported")
    sec.add_argument("--out", default="evidence/issuer.json"); sec.add_argument("--report", default="evidence/issuer-evidence.md")
    fetch = sub.add_parser("exchange-filing", help="Download an explicitly selected official NSE/BSE filing as an unchanged artifact")
    fetch.add_argument("url"); fetch.add_argument("--out-dir", default="evidence/exchange-filings"); fetch.add_argument("--manifest", default="evidence/exchange-download.json")
    price = sub.add_parser("daily-price", help="Fetch the latest Alpha Vantage daily close and venue volume")
    price.add_argument("symbol", help="Provider symbol, such as IBM or a provider-verified international symbol")
    price.add_argument("--ticker", required=True, help="Your normalized ticker used in the research CSV")
    price.add_argument("--exchange", required=True, help="Specific listing venue; do not merge venue volumes")
    price.add_argument("--currency", required=True, help="ISO currency code for the listing")
    price.add_argument("--out", default="evidence/daily-price.json")
    check = sub.add_parser("preflight-csv", help="Check manual CSV inputs for required fields and obvious data-quality flags")
    check.add_argument("kind", choices=("universe", "prices", "financials")); check.add_argument("file"); check.add_argument("--out")
    args = parser.parse_args(argv)
    try:
        if args.command == "sec-issuer":
            result = sec_company(args.ticker, args.user_agent)
            _write_json(result, args.out)
            report = Path(args.report); report.parent.mkdir(parents=True, exist_ok=True); report.write_text(_sec_report(result), encoding="utf-8")
            print(f"Wrote {report}")
        elif args.command == "exchange-filing":
            result = download_exchange_filing(args.url, args.out_dir)
            _write_json(result, args.manifest)
        elif args.command == "daily-price":
            result = alpha_vantage_daily_price(args.symbol, args.ticker, args.exchange, args.currency)
            _write_json(result, args.out)
        else:
            result = csv_preflight(args.file, args.kind)
            _write_json(result, args.out)
            if result["status"] == "fail": return 2
        return 0
    except (SourceError, OSError) as exc:
        parser.exit(2, f"msr: error: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
