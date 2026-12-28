# test_fleet_report.py
import pytest

from fleet_report import fleet_summary
from fleet_utils import km_to_miles

SAMPLE = [
    {"id": "VOS-4471", "odometer": 14900, "last_service_km": 0},
    {"id": "VOS-2210", "odometer": 48400, "last_service_km": 45000},
]


def test_summary_counts_due_cars():
    # Only VOS-4471 is nearly worn, so exactly one car is due.
    assert fleet_summary(SAMPLE)["due"] == 1


def test_summary_survives_missing_reading():
    # VOS-7788 has no "last_service_km" reading: the report must not crash or flag it.
    fleet = SAMPLE + [{"id": "VOS-7788", "odometer": 92000}]
    s = fleet_summary(fleet)
    assert s["count"] == 3
    assert s["due"] == 1


def test_average_wear_is_not_floored():
    fleet = [
        {"id": "A", "odometer": 14900, "last_service_km": 0},
        {"id": "B", "odometer": 3000, "last_service_km": 0},
    ]
    assert fleet_summary(fleet)["average_wear"] == pytest.approx(59.67, abs=0.01)


def test_average_ignores_cars_without_reading():
    fleet = SAMPLE + [{"id": "VOS-7788", "odometer": 92000}]
    assert fleet_summary(fleet)["average_wear"] == pytest.approx((99.33 + 22.67) / 2, abs=0.01)


def test_empty_fleet_does_not_crash():
    assert fleet_summary([]) == {"count": 0, "due": 0, "average_wear": 0.0}


def test_km_to_miles():
    assert km_to_miles(100) == pytest.approx(62.14, abs=0.01)
