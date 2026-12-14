import json
import unittest
from pathlib import Path

from jsonschema import FormatChecker, ValidationError, validate

from scripts.quality_checks import conflicting_financial_rows, low_liquidity_rows, missing_required_periods, stale_price_rows
from scripts.validate_inputs import read_payload


ROOT = Path(__file__).resolve().parents[1]


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class SchemaTests(unittest.TestCase):
    def test_request_examples_validate(self):
        schema = load_json(ROOT / "schemas/research-request.schema.json")
        for name in ("discover.json", "research.json", "compare.json"):
            validate(load_json(ROOT / "fixtures/requests" / name), schema, format_checker=FormatChecker())

    def test_request_missing_market_is_rejected(self):
        schema = load_json(ROOT / "schemas/research-request.schema.json")
        with self.assertRaises(ValidationError):
            validate(load_json(ROOT / "fixtures/requests/invalid-missing-market.json"), schema, format_checker=FormatChecker())

    def test_manual_data_examples_validate(self):
        for name in ("universe", "prices", "financials"):
            schema = load_json(ROOT / f"schemas/{name}.schema.json")
            payload = load_json(ROOT / f"fixtures/manual/{name}.json")
            validate(payload, schema, format_checker=FormatChecker())

    def test_csv_inputs_validate_directly(self):
        for name in ("universe", "prices", "financials"):
            schema = load_json(ROOT / f"schemas/{name}.schema.json")
            payload = read_payload(ROOT / f"fixtures/manual/{name}.csv", schema, csv_mode=True)
            validate(payload, schema, format_checker=FormatChecker())


class QualityCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.edges = load_json(ROOT / "fixtures/manual/edge-cases.json")

    def test_stale_price_is_flagged(self):
        issues = stale_price_rows(self.edges["prices"], self.edges["as_of_date"], self.edges["max_quote_age_days"])
        self.assertEqual(["stale_quote"], [item["issue"] for item in issues])

    def test_low_liquidity_and_zero_volume_are_flagged(self):
        issues = low_liquidity_rows(self.edges["prices"], self.edges["minimum_traded_value"])
        self.assertEqual({"below_traded_value_floor", "zero_volume"}, {item["issue"] for item in issues})

    def test_conflicting_figures_are_preserved_and_flagged(self):
        issues = conflicting_financial_rows(self.edges["financials"])
        self.assertEqual(1, len(issues))
        self.assertEqual([1000000, 1200000], issues[0]["values"])

    def test_required_filing_period_absence_is_flagged(self):
        universe = load_json(ROOT / "fixtures/manual/universe.json")
        issues = missing_required_periods(universe, [], {"TEST": "2026-09-30"})
        self.assertEqual([{"ticker": "TEST", "issue": "required_period_missing", "expected_period_end": "2026-09-30"}], issues)


class WorkedReportTests(unittest.TestCase):
    def test_both_reports_cover_required_research_dimensions(self):
        required = ("Revenue quality", "Operating cash", "Cash and debt", "Dilution", "Ownership", "Audit", "Liquidity", "Valuation", "Thesis invalidators", "Next verification")
        for name in ("us-nwpx-report.md", "india-dlink-report.md"):
            report = (ROOT / "examples" / name).read_text(encoding="utf-8").lower()
            missing = [section for section in required if section.lower() not in report]
            self.assertFalse(missing, f"{name} missing: {missing}")


if __name__ == "__main__":
    unittest.main()
