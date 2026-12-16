"""Tests for Bike Maintenance Log."""

import json
import os
import tempfile
from pathlib import Path

import pytest

from bike_maintenance.models import Bike, Ride, ServiceEntry
from bike_maintenance.storage import Storage
from bike_maintenance.logic import (
    MaintenancePlanner,
    summarize_with_endpoint,
    DEFAULT_ENDPOINT,
)


# --- Models tests ---

def test_ride_to_from_dict():
    r = Ride(date="2026-01-15", bike_name="Road", distance_mi=12.5,
             chain_miles=1200.0, tire_miles=1800.0)
    d = r.to_dict()
    assert d["date"] == "2026-01-15"
    assert d["chain_miles"] == 1200.0
    r2 = Ride.from_dict(d)
    assert r2.chain_miles == 1200.0


def test_ride_from_dict_with_none():
    d = {"date": "2026-01-15", "bike_name": "Road", "distance_mi": 12.5,
         "chain_miles": None, "tire_miles": None}
    r = Ride.from_dict(d)
    assert r.chain_miles is None
    assert r.tire_miles is None


def test_service_entry_to_from_dict():
    s = ServiceEntry(date="2026-01-15", bike_name="Road", description="Chain replaced")
    d = s.to_dict()
    s2 = ServiceEntry.from_dict(d)
    assert s2.description == "Chain replaced"


def test_bike_add_ride_accumulates():
    bike = Bike(name="Road")
    bike.add_ride(Ride(date="2026-01-15", bike_name="Road", distance_mi=10.0))
    bike.add_ride(Ride(date="2026-01-16", bike_name="Road", distance_mi=15.0))
    assert bike.total_miles == 25.0
    assert bike.chain_miles == 25.0
    assert bike.tire_miles == 25.0
    assert bike.pad_miles == 25.0


def test_bike_add_ride_explicit_wear():
    bike = Bike(name="Road")
    bike.add_ride(Ride(date="2026-01-15", bike_name="Road", distance_mi=10.0,
                       chain_miles=1200.0, tire_miles=1800.0))
    assert bike.total_miles == 10.0
    assert bike.chain_miles == 1200.0
    assert bike.tire_miles == 1800.0
    assert bike.pad_miles == 10.0
    # Next ride without explicit -> accumulates
    bike.add_ride(Ride(date="2026-01-16", bike_name="Road", distance_mi=5.0))
    assert bike.total_miles == 15.0
    assert bike.chain_miles == 1205.0
    assert bike.tire_miles == 1805.0
    assert bike.pad_miles == 15.0


def test_bike_due_tasks():
    bike = Bike(name="Road", chain_miles=1600, tire_miles=1900, pad_miles=3100)
    due = bike.due_tasks(chain_interval=1500, tire_interval=2000, pad_interval=3000)
    assert any("Chain" in t for t in due)
    assert not any("Tire" in t for t in due)  # 1900 < 2000
    assert any("Brake" in t for t in due)


def test_bike_cost_per_mile():
    bike = Bike(name="Road")
    cpm = bike.cost_per_mile(
        chain_cost=25, tire_cost=40, pad_cost=60,
        chain_interval=1500, tire_interval=2000, pad_interval=3000,
    )
    expected_total = 25/1500 + 40/2000 + 60/3000
    assert abs(cpm["total"] - expected_total) < 1e-9


def test_bike_to_from_dict_roundtrip():
    bike = Bike(name="Road", total_miles=100.0, chain_miles=50.0)
    bike.add_ride(Ride(date="2026-01-15", bike_name="Road", distance_mi=10.0))
    bike.add_service(ServiceEntry(date="2026-01-15", bike_name="Road",
                                  description="Chain lube"))
    d = bike.to_dict()
    bike2 = Bike.from_dict(d)
    assert bike2.name == "Road"
    assert bike2.total_miles == 110.0  # from_dict keeps stored total; add_ride adds again
    assert len(bike2.rides) == 1
    assert bike2.services[0].description == "Chain lube"


# --- Storage tests ---

def test_storage_load_save_roundtrip():
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "bikes.json"
        storage = Storage(path=str(path))

        bike = Bike(name="Road")
        bike.add_ride(Ride(date="2026-01-15", bike_name="Road", distance_mi=10.0))
        bike.add_service(ServiceEntry(date="2026-01-15", bike_name="Road",
                                      description="Chain replaced"))
        storage.save({"Road": bike})

        loaded = storage.load()
        assert "Road" in loaded
        b = loaded["Road"]
        assert b.name == "Road"
        assert len(b.rides) == 1
        assert len(b.services) == 1


def test_storage_load_empty():
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "nonexistent.json"
        storage = Storage(path=str(path))
        loaded = storage.load()
        assert loaded == {}


# --- Logic/Planner tests ---

def test_planner_add_bike():
    planner = MaintenancePlanner({})
    ok = planner.add_bike("Road")
    assert ok
    assert "Road" in planner.bikes
    ok2 = planner.add_bike("Road")
    assert not ok2


def test_planner_add_ride():
    planner = MaintenancePlanner({})
    planner.add_bike("Road")
    ok = planner.add_ride("Road", "2026-01-15", 12.5)
    assert ok
    bike = planner.bikes["Road"]
    assert bike.total_miles == 12.5
    assert len(bike.rides) == 1


def test_planner_add_ride_not_found():
    planner = MaintenancePlanner({})
    ok = planner.add_ride("Unknown", "2026-01-15", 10.0)
    assert not ok


def test_planner_add_service():
    planner = MaintenancePlanner({})
    planner.add_bike("Road")
    ok = planner.add_service("Road", "2026-01-15", "Chain replaced")
    assert ok
    assert len(planner.bikes["Road"].services) == 1


def test_planner_check_maintenance():
    planner = MaintenancePlanner({})
    planner.add_bike("Road")
    planner.add_ride("Road", "2026-01-15", 1600.0, chain_miles=1600.0, tire_miles=100.0)
    due = planner.check_maintenance("Road", chain_mi=1500, tires_mi=2000, pads_mi=3000)
    assert any("Chain" in t for t in due)


def test_planner_check_all():
    planner = MaintenancePlanner({})
    planner.add_bike("Road")
    planner.add_ride("Road", "2026-01-15", 1600.0, chain_miles=1600.0, tire_miles=100.0)
    planner.add_bike("Gravel")
    planner.add_ride("Gravel", "2026-01-15", 500.0)
    all_due = planner.check_all(chain_mi=1500, tires_mi=2000, pads_mi=3000)
    assert "Road" in all_due
    assert any("Chain" in t for t in all_due["Road"])
    assert all_due["Gravel"] == []


def test_planner_cost_per_mile():
    planner = MaintenancePlanner({})
    planner.add_bike("Road")
    res = planner.cost_per_mile(
        "Road", chain_cost=25, tire_cost=40, pad_cost=60,
        chain_mi=1500, tires_mi=2000, pads_mi=3000,
    )
    expected_total = 25/1500 + 40/2000 + 60/3000
    assert abs(res["total"] - expected_total) < 1e-9


def test_planner_export_csv():
    planner = MaintenancePlanner({})
    planner.add_bike("Road")
    planner.add_ride("Road", "2026-01-15", 12.5)
    csv_text = planner.export_csv()
    lines = csv_text.splitlines()
    assert lines[0] == "bike,date,distance_mi,chain_miles,tire_miles"
    assert "Road,2026-01-15,12.5," in lines[1]


def test_planner_export_markdown():
    planner = MaintenancePlanner({})
    planner.add_bike("Road")
    planner.add_ride("Road", "2026-01-15", 12.5)
    md_text = planner.export_markdown()
    assert "# Bike Maintenance Log" in md_text
    assert "Road" in md_text
    assert "12.5" in md_text


def test_summarize_with_endpoint_offline():
    """Summarize should return the original text with a note when offline."""
    result = summarize_with_endpoint("Chain snapped at 2500 mi", "http://invalid")
    assert "(endpoint unavailable offline" in result
    assert "Chain snapped" in result


# --- CLI integration tests ---

from bike_maintenance.cli import main


def _make_temp_storage_path(tmp_path):
    return str(tmp_path / "bikes.json")


def test_cli_add_bike(monkeypatch, tmp_path):
    monkeypatch.setenv("BIKE_LOG_FILE", _make_temp_storage_path(tmp_path))
    assert main(["add-bike", "Road"]) == 0
    assert main(["add-bike", "Road"]) == 1  # duplicate not allowed


def test_cli_ride_and_check(monkeypatch, tmp_path):
    monkeypatch.setenv("BIKE_LOG_FILE", _make_temp_storage_path(tmp_path))
    assert main(["add-bike", "Road"]) == 0
    assert main(["ride", "2026-06-01", "Road", "12.5"]) == 0
    assert main(["ride", "2026-06-02", "Road", "100.0", "1600.0", "200.0"]) == 0
    assert main(["maintenance-check", "Road"]) == 0
    assert main(["maintenance-check", "Road", "--chain-mi", "1500"]) == 0
    assert main(["maintenance-check", "Road", "--tires-mi", "100"]) == 0
    assert main(["maintenance-check", "Road", "--pads-mi", "100"]) == 0


def test_cli_cost_per_mile(monkeypatch, tmp_path):
    monkeypatch.setenv("BIKE_LOG_FILE", _make_temp_storage_path(tmp_path))
    assert main(["add-bike", "Road"]) == 0
    assert main(["cost-per-mile", "Road"]) == 0


def test_cli_export(monkeypatch, tmp_path):
    monkeypatch.setenv("BIKE_LOG_FILE", _make_temp_storage_path(tmp_path))
    assert main(["add-bike", "Road"]) == 0
    assert main(["ride", "2026-06-01", "Road", "12.5"]) == 0
    csv_path = tmp_path / "out.csv"
    assert main(["export-csv", str(csv_path)]) == 0
    content = csv_path.read_text()
    assert "Road" in content
    assert "12.5" in content


def test_cli_summarize(monkeypatch):
    monkeypatch.setenv("BIKE_LOG_FILE", str(Path(tempfile.mkdtemp()) / "bikes.json"))
    assert main(["summarize", "Chain snapped at 2500 mi"]) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
