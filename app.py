"""Web έκδοση του weather app. Εκτέλεση: python3 app.py"""
from flask import Flask, jsonify, render_template, request

import weather

app = Flask(__name__)


def to_view(data: dict, units: str) -> dict:
    """Κρατάει από την απάντηση του API μόνο όσα χρειάζεται η σελίδα."""
    main = data.get("main", {})
    wind = data.get("wind", {})
    sun = data.get("sys", {})
    condition = (data.get("weather") or [{}])[0]
    offset = int(data.get("timezone", 0))
    now, sunrise, sunset = data.get("dt"), sun.get("sunrise"), sun.get("sunset")

    def local(seconds):
        return weather._format_local_time(int(seconds), offset) if seconds else None

    # 0 = ανατολή, 1 = δύση. Εκτός αυτού του διαστήματος είναι νύχτα.
    progress = None
    if now and sunrise and sunset and sunset > sunrise:
        progress = (now - sunrise) / (sunset - sunrise)

    return {
        "city": data.get("name"),
        "country": sun.get("country"),
        "description": condition.get("description"),
        "condition": condition.get("main"),
        "is_night": str(condition.get("icon", "")).endswith("n"),
        "temp": main.get("temp"),
        "feels_like": main.get("feels_like"),
        "temp_min": main.get("temp_min"),
        "temp_max": main.get("temp_max"),
        "humidity": main.get("humidity"),
        "pressure": main.get("pressure"),
        "wind_speed": wind.get("speed"),
        "wind_unit": "m/s" if units == "metric" else "mph",
        "wind_direction": weather._wind_direction(wind.get("deg")),
        "local_time": local(now),
        "sunrise": local(sunrise),
        "sunset": local(sunset),
        "sun_progress": progress,
    }


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/weather")
def api_weather():
    city = request.args.get("city", "").strip()
    units = request.args.get("units", "metric")
    if not city:
        return jsonify(error="Γράψε μια πόλη."), 400
    if units not in ("metric", "imperial"):
        return jsonify(error="Άγνωστες μονάδες."), 400

    try:
        data = weather.fetch_weather(city, units=units)
    except RuntimeError as e:
        if "city not found" in str(e):
            return jsonify(error=f"Δεν βρέθηκε η πόλη «{city}». Έλεγξε την ορθογραφία."), 404
        return jsonify(error=str(e)), 502
    return jsonify(to_view(data, units))


if __name__ == "__main__":
    # 8000 και όχι 5000, γιατί στο Mac την 5000 τη χρησιμοποιεί συχνά το AirPlay.
    app.run(host="127.0.0.1", port=8000)
