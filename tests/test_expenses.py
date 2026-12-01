import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from expenses import Store, parse_amount, totals_by_category
from server import make_handler


class ParseAmountTest(unittest.TestCase):
    def test_valid_amounts(self):
        self.assertEqual(parse_amount("12.50"), 1250)
        self.assertEqual(parse_amount(3), 300)
        self.assertEqual(parse_amount(" 0.01 "), 1)

    def test_invalid_amounts(self):
        for bad in ("abc", "0", "-5", "1.234", "", "NaN", "Infinity", "1000000.01", "1e999999"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_amount(bad)


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Store(Path(self.tmp.name) / "data" / "expenses.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_and_load(self):
        first = self.store.add("2026-12-01", " Ana ", "food", "12.50", "Team lunch")
        second = self.store.add("2026-12-02", "Bo", "travel", 40)
        self.assertEqual((first.id, second.id), (1, 2))
        loaded = self.store.load()
        self.assertEqual([e.person for e in loaded], ["Ana", "Bo"])
        self.assertEqual(totals_by_category(loaded)["food"], 1250)
        self.assertEqual(totals_by_category(loaded)["software"], 0)

    def test_rejects_bad_input(self):
        cases = [
            ("not-a-date", "Ana", "food", "1"),
            ("2026-12-01", "  ", "food", "1"),
            ("2026-12-01", "Ana", "snacks", "1"),
            ("2026-12-01", "Ana", "food", "-1"),
        ]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                self.store.add(*case)
        self.assertEqual(self.store.load(), [])


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        store = Store(Path(self.tmp.name) / "expenses.json")
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(store))
        self.base = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def post(self, payload):
        request = urllib.request.Request(
            self.base + "/api/expenses",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        return urllib.request.urlopen(request)

    def test_add_then_list(self):
        response = self.post({"date": "2026-12-01", "person": "Ana", "category": "software", "amount": "9.99"})
        self.assertEqual(response.status, 201)
        data = json.load(urllib.request.urlopen(self.base + "/api/expenses"))
        self.assertEqual(len(data["expenses"]), 1)
        self.assertEqual(data["totals"]["software"], 999)

    def test_bad_input_is_400(self):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.post({"date": "2026-12-01", "person": "Ana", "category": "food", "amount": "0"})
        self.assertEqual(caught.exception.code, 400)

    def test_rejects_non_json_post(self):
        request = urllib.request.Request(self.base + "/api/expenses", data=b"date=2026-12-01")
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request)
        self.assertEqual(caught.exception.code, 415)

    def test_rejects_foreign_host(self):
        request = urllib.request.Request(self.base + "/api/expenses", headers={"Host": "evil.example"})
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request)
        self.assertEqual(caught.exception.code, 403)

    def test_index_page(self):
        html = urllib.request.urlopen(self.base + "/").read().decode()
        self.assertIn("Team expenses", html)


if __name__ == "__main__":
    unittest.main()
