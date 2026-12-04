import unittest

from src.app import handle_request


class TestHttpLogic(unittest.TestCase):
    def test_health(self):
        self.assertEqual(handle_request("/health"), (200, {"status": "ok"}))

    def test_add(self):
        self.assertEqual(handle_request("/add?a=2&b=3"), (200, {"result": 5}))

    def test_add_bad_number(self):
        status, _ = handle_request("/add?a=abc&b=3")
        self.assertEqual(status, 400)

    def test_add_missing_param(self):
        status, _ = handle_request("/add?a=2")
        self.assertEqual(status, 400)

    def test_unknown_path(self):
        status, _ = handle_request("/nope")
        self.assertEqual(status, 404)
