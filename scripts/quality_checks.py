"""Small, provider-neutral checks for stale quotes, low liquidity, and conflicts."""

from collections import defaultdict
from datetime import date


def stale_price_rows(prices, as_of_date, max_age_days):
    cutoff = date.fromisoformat(as_of_date)
    findings = []
    for row in prices:
        quote_date = date.fromisoformat(row["date"])
        age = (cutoff - quote_date).days
        if age < 0:
            findings.append({"ticker": row["ticker"], "issue": "future_quote_date", "age_days": age})
        elif age > max_age_days:
            findings.append({"ticker": row["ticker"], "issue": "stale_quote", "age_days": age})
    return findings


def low_liquidity_rows(prices, minimum_traded_value):
    findings = []
    for row in prices:
        value = row.get("traded_value")
        if value is None:
            findings.append({"ticker": row["ticker"], "issue": "traded_value_unknown"})
        elif value < minimum_traded_value:
            findings.append({"ticker": row["ticker"], "issue": "below_traded_value_floor", "traded_value": value})
        if row.get("volume") == 0:
            findings.append({"ticker": row["ticker"], "issue": "zero_volume"})
    return findings


def conflicting_financial_rows(rows):
    groups = defaultdict(list)
    for row in rows:
        key = tuple(row.get(field) for field in (
            "ticker", "exchange", "period_end", "statement", "metric", "currency", "unit", "basis"
        ))
        groups[key].append(row)
    findings = []
    for key, items in groups.items():
        values = {item.get("value") for item in items}
        if len(values) > 1:
            findings.append({"key": key, "values": sorted(values, key=str), "sources": [item.get("source") for item in items]})
    return findings


def missing_required_periods(universe, financial_rows, expected_period_end_by_ticker):
    present = {(row.get("ticker"), row.get("period_end")) for row in financial_rows}
    findings = []
    for security in universe:
        ticker = security["ticker"]
        expected = expected_period_end_by_ticker.get(ticker)
        if expected and (ticker, expected) not in present:
            findings.append({"ticker": ticker, "issue": "required_period_missing", "expected_period_end": expected})
    return findings
