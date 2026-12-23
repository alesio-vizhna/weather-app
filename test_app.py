"""Tests για το app.py. Εκτέλεση: python3 -m unittest -v"""
import unittest
from unittest.mock import patch

import requests

import app
import weather

SAMPLE = {
    "name": "Αθήνα", "dt": 50, "timezone": 7200,
    "sys": {"country": "GR", "sunrise": 10, "sunset": 90},
    "weather": [{"main": "Clear", "description": "αίθριος καιρός", "icon": "01d"}],
    "main": {"temp": 20.4}, "wind": {"speed": 3, "deg": 90},
}


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()

    def test_page_loads(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_returns_weather(self):
        with patch("weather.fetch_weather", return_value=SAMPLE):
            body = self.client.get("/api/weather?city=Athens").get_json()
        self.assertEqual(body["city"], "Αθήνα")
        self.assertEqual(body["wind_direction"], "E")
        self.assertEqual(body["sun_progress"], 0.5)

    def test_empty_city_is_rejected(self):
        self.assertEqual(self.client.get("/api/weather?city=%20").status_code, 400)

    def test_unknown_city(self):
        with patch("weather.fetch_weather", side_effect=RuntimeError("API error: city not found")):
            response = self.client.get("/api/weather?city=Asdfgh")
        self.assertEqual(response.status_code, 404)
        self.assertIn("Asdfgh", response.get_json()["error"])

    def test_network_error_does_not_leak_api_key(self):
        error = requests.ConnectionError("failed: /weather?appid=secret-key")
        with patch.object(weather, "API_KEY", "secret-key"), \
                patch("weather.requests.get", side_effect=error):
            response = self.client.get("/api/weather?city=no-such-cached-city")
        self.assertEqual(response.status_code, 502)
        self.assertNotIn("secret-key", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
