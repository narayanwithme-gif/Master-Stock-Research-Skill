"""Small, auditable source adapters. Retrieval never turns evidence into a rating."""
from __future__ import annotations

import csv
import gzip
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any


SEC_TICKERS = "https://www.sec.gov/files/company_tickers.json"
SEC_SUBMISSIONS = "https://data.sec.gov/submissions/CIK{cik}.json"
SEC_FACTS = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
SEC_ARCHIVES = "https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{document}"
ALPHA_VANTAGE_QUERY = "https://www.alphavantage.co/query"

FACT_TAGS = {
    "revenue": ("RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet"),
    "operating_cash_flow": ("NetCashProvidedByUsedInOperatingActivities",),
    "cash_and_equivalents": ("CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"),
    "short_term_borrowings": ("ShortTermBorrowings",),
    "current_portion_long_term_debt": ("LongTermDebtCurrent",),
    "long_term_debt_noncurrent": ("LongTermDebtNoncurrent",),
    "shares_outstanding": ("EntityCommonStockSharesOutstanding",),
}


class SourceError(RuntimeError):
    """A retrieval or parsing failure with a user-actionable message."""


def _get_json(url: str, user_agent: str, timeout: int = 30) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate", "Host": urllib.parse.urlparse(url).netloc})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
            encoding = (response.headers.get("Content-Encoding") or "").lower()
            if encoding == "gzip": body = gzip.decompress(body)
            elif encoding == "deflate":
                import zlib
                body = zlib.decompress(body)
            return json.loads(body)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError, OSError) as exc:
        safe_url = re.sub(r"([?&]apikey=)[^&]+", r"\1[REDACTED]", url, flags=re.I)
        details = re.sub(r"([?&]apikey=)[^&\s'\"]+", r"\1[REDACTED]", str(exc), flags=re.I)
        raise SourceError(f"GET {safe_url} failed: {details}") from exc


def _sec_user_agent(value: str | None) -> str:
    ua = value or os.environ.get("SEC_USER_AGENT")
    if not ua or "@" not in ua or "example.com" in ua.lower():
        raise SourceError("Set SEC_USER_AGENT to an identifying product/contact string containing a real contact email, or pass --user-agent.")
    return ua


def sec_company(ticker: str, user_agent: str | None = None, sleep_seconds: float = 0.12) -> dict[str, Any]:
    """Resolve ticker and retrieve official SEC submissions and XBRL company facts."""
    ua = _sec_user_agent(user_agent)
    directory = _get_json(SEC_TICKERS, ua)
    matches = [x for x in directory.values() if str(x.get("ticker", "")).upper() == ticker.upper()]
    if not matches:
        raise SourceError(f"Ticker {ticker!r} was not found in the SEC ticker directory.")
    if len(matches) > 1:
        raise SourceError(f"Ticker {ticker!r} maps to multiple SEC issuers. Resolve the legal issuer/CIK manually: {matches}")
    issuer = matches[0]
    cik = int(issuer["cik_str"])
    time.sleep(sleep_seconds)
    submissions = _get_json(SEC_SUBMISSIONS.format(cik=f"{cik:010d}"), ua)
    time.sleep(sleep_seconds)
    facts = _get_json(SEC_FACTS.format(cik=f"{cik:010d}"), ua)
    return normalize_sec(ticker.upper(), issuer, submissions, facts)


def _filing_records(recent: dict[str, Any], cik: int) -> list[dict[str, Any]]:
    keys = ("form", "filingDate", "reportDate", "accessionNumber", "primaryDocument", "primaryDocDescription")
    rows = []
    for index, form in enumerate(recent.get("form", [])):
        acc = recent["accessionNumber"][index]
        doc = recent.get("primaryDocument", [""] * len(recent["form"]))[index]
        accession = acc.replace("-", "")
        rows.append({"form": form, "filing_date": recent["filingDate"][index], "report_date": recent.get("reportDate", [""] * len(recent["form"]))[index] or None,
                     "accession": acc, "document": doc or None,
                     "description": recent.get("primaryDocDescription", [""] * len(recent["form"]))[index] or None,
                     "url": SEC_ARCHIVES.format(cik=cik, accession=accession, document=urllib.parse.quote(doc)) if doc else f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/"})
    return rows


def _fact_candidates(companyfacts: dict[str, Any], tags: tuple[str, ...]) -> list[tuple[str, dict[str, Any]]]:
    output = []
    taxonomies = companyfacts.get("facts", {})
    for taxonomy in ("us-gaap", "dei"):
        concepts = taxonomies.get(taxonomy, {})
        for tag in tags:
            if tag in concepts:
                output.append((tag, concepts[tag]))
    return output


def normalize_sec(ticker: str, issuer: dict[str, Any], submissions: dict[str, Any], facts_doc: dict[str, Any]) -> dict[str, Any]:
    cik = int(issuer["cik_str"])
    recent = submissions.get("filings", {}).get("recent", {})
    filings = _filing_records(recent, cik)
    allowed_accessions = {f["accession"] for f in filings}
    facts = []
    for metric, tags in FACT_TAGS.items():
        candidates = _fact_candidates(facts_doc, tags)
        found_for_metric = False
        for tag, concept in candidates:
            for unit, observations in concept.get("units", {}).items():
                matched = [o for o in observations if o.get("accn") in allowed_accessions and o.get("form") in ("10-K", "10-Q", "20-F", "40-F")]
                for obs in matched:
                    filed = obs.get("filed")
                    period = obs.get("end")
                    accession = obs.get("accn")
                    filing = next((f for f in filings if f["accession"] == accession), None)
                    facts.append({"metric": metric, "tag": tag, "value": obs.get("val"), "unit": unit, "period_start": obs.get("start"), "period_end": period,
                                  "filing_date": filed, "form": obs.get("form"), "frame": obs.get("frame"), "accession": accession,
                                  "source_url": filing["url"] if filing else None, "basis": "SEC XBRL as filed; inspect source filing"})
                    found_for_metric = True
            if found_for_metric: break
    facts.sort(key=lambda x: (x.get("period_end") or "", x.get("filing_date") or ""), reverse=True)
    return {"schema_version": "1.0", "provider": "SEC EDGAR submissions + XBRL companyfacts", "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "market_data": None, "identity": {"ticker": ticker, "cik": f"{cik:010d}", "legal_name": submissions.get("name") or issuer.get("title"),
            "exchanges": submissions.get("exchanges", []), "sic_description": submissions.get("sicDescription")},
            "filings": filings, "financial_facts": facts, "source_urls": {"submissions": SEC_SUBMISSIONS.format(cik=f"{cik:010d}"),
            "companyfacts": SEC_FACTS.format(cik=f"{cik:010d}"), "ticker_directory": SEC_TICKERS},
            "limitations": ["SEC XBRL facts are issuer-filed tagged data and may differ by taxonomy, accounting basis, units, and amendment; inspect linked filing context.",
                            "SEC EDGAR does not provide market quotes, trading volume, spreads, float, or valuation inputs.",
                            "No automatic small-cap or penny-stock classification, valuation opinion, or investment recommendation is made."]}


def download_exchange_filing(url: str, output_dir: str | Path, timeout: int = 45) -> dict[str, Any]:
    """Download one user-selected official NSE/BSE/issuer filing URL as a raw evidence artifact."""
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    allowed = ("nseindia.com", "nseindia.in", "bseindia.com")
    if parsed.scheme != "https" or not any(host == d or host.endswith("." + d) for d in allowed):
        raise SourceError("Exchange URL must use HTTPS on nseindia.com, nseindia.in, or bseindia.com. For issuer IR documents, keep the URL in your evidence manifest and review it manually.")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 Master-Stock-Research-Skill evidence downloader", "Accept": "application/pdf,application/octet-stream,text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            body = response.read()
            content_type = response.headers.get("Content-Type", "application/octet-stream")
            final_url = response.geturl()
    except (urllib.error.URLError, TimeoutError) as exc:
        raise SourceError(f"Could not retrieve exchange filing URL: {exc}") from exc
    if not body:
        raise SourceError("Exchange returned an empty document.")
    final = urllib.parse.urlparse(final_url)
    if final.scheme != "https" or not any((final.hostname or "").lower() == d or (final.hostname or "").lower().endswith("." + d) for d in allowed):
        raise SourceError("Exchange filing redirected outside the allowed official exchange domains; no artifact was saved.")
    extension = ".pdf" if "pdf" in content_type.lower() or body.startswith(b"%PDF") else ".html" if "html" in content_type.lower() else ".bin"
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(parsed.path).name or "filing")[:100]
    if not Path(name).suffix:
        name += extension
    dest = Path(output_dir); dest.mkdir(parents=True, exist_ok=True)
    target = dest / name
    target.write_bytes(body)
    return {"requested_url": url, "final_url": final_url, "retrieved_at": datetime.now(timezone.utc).isoformat(), "content_type": content_type,
            "bytes": len(body), "saved_as": str(target), "sha256": __import__("hashlib").sha256(body).hexdigest(),
            "note": "Raw document only; verify issuer, filing date, report period, units, and standalone/consolidated basis from the document."}


def alpha_vantage_daily_price(symbol: str, ticker: str, exchange: str, currency: str, api_key: str | None = None) -> dict[str, Any]:
    """Retrieve the latest available raw daily OHLCV row from Alpha Vantage."""
    key = api_key or os.environ.get("ALPHAVANTAGE_API_KEY")
    if not key:
        raise SourceError("Set ALPHAVANTAGE_API_KEY or pass --api-key. The key is never written to output.")
    if not re.fullmatch(r"[A-Z]{3}", currency.upper()):
        raise SourceError("Provide an ISO 4217 currency code for the requested listing.")
    query = urllib.parse.urlencode({"function": "TIME_SERIES_DAILY", "symbol": symbol, "outputsize": "compact", "apikey": key})
    payload = _get_json(f"{ALPHA_VANTAGE_QUERY}?{query}", "Master-Stock-Research-Skill/1.2.1")
    if "Error Message" in payload or "Information" in payload or "Note" in payload:
        # Do not echo provider payloads: they may contain request details or operational information.
        raise SourceError("Alpha Vantage returned an error, demo-only response, or rate-limit notice. Check the symbol, API key, entitlement, and current provider limits.")
    series_key = next((k for k in payload if k.startswith("Time Series")), None)
    series = payload.get(series_key, {}) if series_key else {}
    if not isinstance(series, dict) or not series:
        raise SourceError("Alpha Vantage response did not include daily time-series data for this symbol.")
    as_of = max(series)
    values = series[as_of]
    try:
        close = float(values["4. close"])
        volume = int(values["5. volume"])
        optional_prices = {field: float(values[f"{number}. {field}"]) for number, field in (("1", "open"), ("2", "high"), ("3", "low")) if f"{number}. {field}" in values}
    except (KeyError, TypeError, ValueError) as exc:
        raise SourceError("Alpha Vantage daily row is missing a valid close or volume.") from exc
    safe_source_url = f"{ALPHA_VANTAGE_QUERY}?function=TIME_SERIES_DAILY&symbol={urllib.parse.quote(symbol, safe='')}&outputsize=compact"
    row = {"ticker": ticker, "exchange": exchange, "date": as_of, "currency": currency.upper(), "close": close, "volume": volume, **optional_prices,
           "source": "Alpha Vantage TIME_SERIES_DAILY (third-party market-data provider)", "source_url": safe_source_url,
           "price_type": "close", "timestamp": None, "timezone": payload.get("Meta Data", {}).get("5. Time Zone"), "split_adjusted": False}
    return {"schema_version": "1.0", "provider": "Alpha Vantage TIME_SERIES_DAILY", "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "symbol": symbol, "price_row": row, "market_data_note": "Daily as-traded close and venue volume, not an intraday or real-time quote. Currency and exchange were supplied by the caller; confirm symbol mapping and provider coverage.",
            "provider_terms_note": "Review Alpha Vantage's current terms, market-data entitlement, retention, and redistribution rules before use."}


def csv_preflight(path: str | Path, kind: str) -> dict[str, Any]:
    """Check contract-required columns and obvious missing/stale/deduping issues without changing source data."""
    required = {"universe": "company_name ticker exchange country currency security_type identifier".split(),
                "prices": "ticker exchange date currency close volume source source_url".split(),
                "financials": "ticker exchange period_start period_end filing_date statement metric value currency unit basis source source_url".split()}
    if kind not in required: raise SourceError("CSV type must be universe, prices, or financials.")
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        missing = sorted(set(required[kind]) - set(headers))
        rows = list(reader)
    warnings = []
    if missing: warnings.append(f"Missing required columns: {', '.join(missing)}")
    for n, row in enumerate(rows, start=2):
        for field in required[kind]:
            if field in headers and not (row.get(field) or "").strip(): warnings.append(f"Row {n}: blank {field} is unknown, never zero.")
        if kind == "prices" and row.get("date"):
            try:
                age = (date.today() - date.fromisoformat(row["date"])).days
                if age > 7: warnings.append(f"Row {n}: price is {age} days old; verify session calendar and classify as stale before analysis.")
            except ValueError: warnings.append(f"Row {n}: invalid ISO date {row['date']!r}.")
        if kind == "prices" and row.get("volume"):
            try:
                if int(float(row["volume"])) <= 0: warnings.append(f"Row {n}: zero/negative volume; liquidity is unverified or absent.")
            except ValueError: warnings.append(f"Row {n}: invalid volume {row['volume']!r}.")
    return {"file": str(path), "kind": kind, "rows": len(rows), "headers": headers, "missing_required_columns": missing, "warnings": warnings,
            "status": "fail" if missing else "review" if warnings else "pass"}
