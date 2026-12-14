import gzip
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from research_runtime.providers import SourceError, _get_json, csv_preflight, download_exchange_filing, normalize_sec, sec_company


class RuntimeTests(unittest.TestCase):
    def test_sec_normalizes_filings_and_facts_with_source_links(self):
        issuer = {"cik_str": 123, "ticker": "ABC", "title": "Example Corp"}
        submissions = {"name": "Example Corporation", "exchanges": ["NASDAQ"], "filings": {"recent": {
            "form": ["10-K"], "filingDate": ["2026-02-01"], "reportDate": ["2025-12-31"],
            "accessionNumber": ["0000000123-26-000001"], "primaryDocument": ["annual.htm"], "primaryDocDescription": ["Annual"]}}}
        facts = {"facts": {"us-gaap": {"Revenues": {"units": {"USD": [{"val": 1250000, "end": "2025-12-31", "start": "2025-01-01", "filed": "2026-02-01", "form": "10-K", "accn": "0000000123-26-000001"}]}}}}}
        bundle = normalize_sec("ABC", issuer, submissions, facts)
        self.assertEqual(bundle["identity"]["cik"], "0000000123")
        self.assertEqual(bundle["financial_facts"][0]["value"], 1250000)
        self.assertIn("annual.htm", bundle["financial_facts"][0]["source_url"])
        self.assertIsNone(bundle["market_data"])

    def test_sec_adapter_requires_identifying_contact(self):
        with self.assertRaisesRegex(SourceError, "SEC_USER_AGENT"):
            sec_company("ABC", user_agent="")

    def test_json_transport_decodes_sec_gzip_responses(self):
        class Response:
            headers = {"Content-Encoding": "gzip"}
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def read(self): return gzip.compress(b'{"ok": true}')
        with patch("urllib.request.urlopen", return_value=Response()):
            self.assertEqual(_get_json("https://data.sec.gov/test", "test contact research@example.org"), {"ok": True})

    def test_exchange_adapter_blocks_non_exchange_domains(self):
        with self.assertRaisesRegex(SourceError, "HTTPS"):
            download_exchange_filing("https://example.org/fake.pdf", tempfile.mkdtemp())

    def test_exchange_adapter_saves_raw_document_and_hash(self):
        class Response:
            headers = {"Content-Type": "application/pdf"}
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def read(self): return b"%PDF-test"
            def geturl(self): return "https://www.bseindia.com/file.pdf"
        with tempfile.TemporaryDirectory() as d, patch("urllib.request.urlopen", return_value=Response()):
            result = download_exchange_filing("https://www.bseindia.com/file.pdf", d)
            saved = Path(result["saved_as"])
            self.assertEqual(saved.read_bytes(), b"%PDF-test")
            self.assertEqual(len(result["sha256"]), 64)

    def test_csv_preflight_flags_old_price_and_zero_volume(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "prices.csv"
            p.write_text("ticker,exchange,date,currency,close,volume,source,source_url\nABC,NASDAQ,2020-01-02,USD,1.2,0,test,https://example.org\n", encoding="utf-8")
            result = csv_preflight(p, "prices")
            self.assertEqual(result["status"], "review")
            self.assertTrue(any("price is" in warning for warning in result["warnings"]))
            self.assertTrue(any("zero/negative volume" in warning for warning in result["warnings"]))


if __name__ == "__main__":
    unittest.main()
