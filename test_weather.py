"""Tests για το weather.py. Τρέχουν χωρίς internet και χωρίς API key.

Εκτέλεση: python3 -m unittest -v
"""
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import weather


class WindDirectionTests(unittest.TestCase):
    def test_main_directions(self):
        for deg, expected in [(0, "N"), (90, "E"), (180, "S"), (270, "W")]:
            with self.subTest(deg=deg):
                self.assertEqual(weather._wind_direction(deg), expected)

    def test_wraps_back_to_north(self):
        # Οι 350° είναι σχεδόν βορράς, όχι βορειοδυτικά.
        self.assertEqual(weather._wind_direction(350), "N")

    def test_missing_value(self):
        self.assertEqual(weather._wind_direction(None), "—")


class LocalTimeTests(unittest.TestCase):
    def test_offset_is_applied_once(self):
        # 0 = 1/1/1970 00:00 UTC, άρα με +2 ώρες πρέπει να δείξει 02:00.
        self.assertEqual(weather._format_local_time(0, 2 * 3600), "02:00")


class FetchWeatherTests(unittest.TestCase):
    def setUp(self):
        # Προσωρινό cache και ψεύτικο κλειδί, για να μην πειράζουμε τα αληθινά.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for name, value in [
            ("CACHE_PATH", os.path.join(tmp.name, "cache.json")),
            ("API_KEY", "fake-key"),
        ]:
            patcher = patch.object(weather, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _response(self, status, body):
        return Mock(status_code=status, json=Mock(return_value=body))

    def test_second_call_uses_cache(self):
        with patch("weather.requests.get", return_value=self._response(200, {"name": "Athens"})) as get:
            first = weather.fetch_weather("Athens")
            second = weather.fetch_weather("athens ")
        self.assertEqual(first, second)
        self.assertEqual(get.call_count, 1)

    def test_no_cache_always_calls_api(self):
        with patch("weather.requests.get", return_value=self._response(200, {"name": "Athens"})) as get:
            weather.fetch_weather("Athens", use_cache=False)
            weather.fetch_weather("Athens", use_cache=False)
        self.assertEqual(get.call_count, 2)

    def test_unknown_city_raises_error(self):
        with patch("weather.requests.get", return_value=self._response(404, {"message": "city not found"})):
            with self.assertRaisesRegex(RuntimeError, "city not found"):
                weather.fetch_weather("Asdfgh")


if __name__ == "__main__":
    unittest.main()
