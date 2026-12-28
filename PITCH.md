# FleetPulse (with Breakdown Radar)

A one-page fleet dashboard built on KM-Wächter, the service that decides when each car needs a
service. It shows every car at a glance and warns about cars that are likely to break down
before the 80 percent rule would flag them.

## Who it is for
- **Fleet managers** at leasing, rental and company-car fleets who today read a text report.
- **Workshops** that want to know which cars to book in first.
- **Insurers** who pay for breakdowns that a service would have prevented.

## What it does
- Shows each car as a colour-coded card: green (OK), red (due, 80 percent rule), amber (Radar
  early warning), grey (no usable service reading).
- **Try a car:** type an odometer reading, last service and daily distance, and get the real
  verdict from the same `needs_service` code that runs the nightly report.
- **Breakdown Radar:** a 0 to 100 risk score from the two factors the data says matter,
  km since last service and average daily km. Total mileage and car age showed no link to
  breakdowns (correlation 0.00), so they are left out.

## What it is worth
Fleet managers get a fixed list of cars to service first, and fewer unplanned breakdowns
for the same service budget. The pitch to a buyer: a planned service costs a fraction of a
breakdown and a lost vehicle day.

## What the numbers say today (honest version)
- On the 120-car history, 17 of 26 breakdowns were on cars the 80 percent rule had already flagged.
- Among cars the rule did not flag, 10 percent broke down. Radar picked 10 of them as high
  risk and 2 of those broke down (20 percent).
- That is a signal, not proof: 10 cars is a tiny sample, the score was built and checked on the
  same data, and some rows look wrong (4 cars have an odometer below their km since service,
  and are treated as having no reading). A pilot on a real fleet is the next step.

## How to run it
```
python app.py
```
Then open http://127.0.0.1:8000. It needs Python and pandas, nothing else.

## What is real
The dashboard calls the repository's own code: `needs_service` and `wear_percent`
(`km_wachter.py`), `fleet_summary` (`fleet_report.py`) and the risk score (`analyze.py`).
The 15000 km interval and the 80 percent limit are unchanged.
