# app.py
# FleetPulse: a one-page dashboard for KM-Waechter, served with Python's built-in web server.
# It reuses the real code of this repo: needs_service / wear_percent (km_wachter),
# fleet_summary / car_wear (fleet_report) and the risk score (analyze).
#
# Run:  python app.py        then open  http://127.0.0.1:8000

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pandas as pd

import analyze
from fleet_report import car_wear, fleet_summary
from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT, needs_service, wear_percent

HERE = Path(__file__).parent
RADAR_RISK = 60          # risk score from which Breakdown Radar raises a flag


def status_of(due: bool, wear: float | None, radar: bool) -> str:
    """Name the car's state for the dashboard colour."""
    if wear is None:
        return "no_reading"
    if due:
        return "due"
    return "radar" if radar else "ok"


def build_fleet() -> dict:
    """Load fleet_history.csv and return cars, summary and risk weights."""
    df = pd.read_csv(HERE / analyze.HISTORY_FILE)
    weights = analyze.pick_features(df)
    df = analyze.add_risk_score(df, weights)

    cars = []
    for row in df.itertuples():
        last = int(row.odometer_km - row.km_since_service)
        car = {"id": row.car_id, "odometer": int(row.odometer_km)}
        if last >= 0:                       # last < 0 is impossible data: treat as no reading
            car["last_service_km"] = last
        wear = car_wear(car)
        due = needs_service(car)
        radar = row.risk_score >= RADAR_RISK
        cars.append({
            **car,
            "km_since_service": int(row.km_since_service),
            "avg_daily_km": int(row.avg_daily_km),
            "wear": None if wear is None else round(wear, 1),
            "due": due,
            "risk": int(row.risk_score),
            "status": status_of(due, wear, radar),
            "broke_down": int(row.broke_down),
        })

    summary = fleet_summary([{k: c[k] for k in ("id", "odometer", "last_service_km") if k in c}
                             for c in cars])
    caught = [c for c in cars if c["status"] == "radar"]
    quiet = [c for c in cars if c["status"] in ("ok", "radar")]   # cars the 80% rule did not flag
    summary.update({
        "average_wear": round(summary["average_wear"], 1),
        "no_reading": sum(c["status"] == "no_reading" for c in cars),
        "radar_flags": len(caught),
        "radar_hits": sum(c["broke_down"] for c in caught),
        "quiet_rate": round(100 * sum(c["broke_down"] for c in quiet) / len(quiet)),
    })
    return {
        "rules": {"interval_km": SERVICE_INTERVAL_KM, "warn_at_percent": WARN_AT_PERCENT,
                  "radar_risk": RADAR_RISK},
        "weights": {k: round(v, 2) for k, v in weights.items()},
        "summary": summary,
        "cars": cars,
    }


def check_car(params: dict) -> dict:
    """Run the real service rule and the risk score on one car typed into the page."""
    odometer = int(params["odometer"][0])
    daily = int(params.get("daily", ["0"])[0] or 0)
    last_text = params.get("last", [""])[0]
    car = {"id": "YOUR-CAR", "odometer": odometer}
    if last_text != "":
        car["last_service_km"] = int(last_text)
    wear = car_wear(car)

    df = pd.read_csv(HERE / analyze.HISTORY_FILE)
    weights = analyze.pick_features(df)
    risk = None
    if wear is not None and daily > 0:
        km_since = odometer - car["last_service_km"]
        # percentile of this car against the 120 known cars, same weights as the fleet score
        risk = round(100 * sum(
            float((df[col] <= value).mean()) * w
            for col, w, value in ((c, w, {"km_since_service": km_since, "avg_daily_km": daily}[c])
                                  for c, w in weights.items())))
    return {
        "wear": None if wear is None else round(wear, 1),
        "due": needs_service(car),
        "risk": risk,
        "radar": risk is not None and risk >= RADAR_RISK,
        "note": "no last-service reading: cannot judge wear" if wear is None else "",
    }


class Handler(BaseHTTPRequestHandler):
    """Serve the JSON API (and, from step 2 on, the dashboard page)."""

    def send(self, code: int, body: bytes, content_type: str) -> None:
        """Send a complete response."""
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, payload: dict, code: int = 200) -> None:
        """Send a JSON response."""
        self.send(code, json.dumps(payload).encode(), "application/json")

    def do_GET(self) -> None:  # noqa: N802 (name fixed by BaseHTTPRequestHandler)
        """Route GET requests."""
        url = urlparse(self.path)
        if url.path == "/api/fleet":
            self.send_json(build_fleet())
        elif url.path == "/api/check":
            try:
                self.send_json(check_car(parse_qs(url.query)))
            except (KeyError, ValueError):
                self.send_json({"error": "odometer must be a number"}, 400)
        elif url.path == "/":
            self.send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        else:
            self.send_json({"error": "not found"}, 404)

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        """Keep the console quiet."""


def main() -> None:
    """Start the server on the port given as first argument (default 8000)."""
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"FleetPulse running at http://127.0.0.1:{port}  (Ctrl+C to stop)")
    server.serve_forever()


if __name__ == "__main__":
    main()
