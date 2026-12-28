# km_wachter.py
# KM-Waechter decides when a Vossberg Mobility car needs a service.
# Written in 2013.

SERVICE_INTERVAL_KM = 15000
WARN_AT_PERCENT = 80


def wear_percent(km_since_service: float, interval: float) -> float:
    """Return how much of the service interval is used up, as a percentage."""
    ratio = km_since_service / interval   # fraction of the interval used up
    return ratio * 100


def needs_service(car: dict) -> bool:
    """Return True if the car has reached the warning level (80% worn)."""
    last = car.get("last_service_km")
    if last is None:                       # no reading: we cannot say it is worn
        return False
    km_since = car["odometer"] - last
    pct = wear_percent(km_since, SERVICE_INTERVAL_KM)
    return pct >= WARN_AT_PERCENT


def check_fleet(fleet: list[dict]) -> list[str]:
    """Return the ids of all cars that need service, printing each one."""
    flagged = []
    for car in fleet:
        if needs_service(car):
            flagged.append(car["id"])
            print(f"SERVICE DUE: {car['id']}")
    return flagged
