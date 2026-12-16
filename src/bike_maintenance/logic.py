"""Business logic for ride logging and maintenance planning."""

from datetime import date
from typing import Dict, List

from .models import Bike, Ride, ServiceEntry


DEFAULT_INTERVALS = {
    "chain_mi": 1500,
    "tires_mi": 2000,
    "pads_mi": 3000,
}

DEFAULT_COSTS = {
    "chain": 25.0,
    "tires": 40.0,
    "pads": 60.0,
}

DEFAULT_ENDPOINT = "http://localhost:11434/v1/messages"


class MaintenancePlanner:
    """Tracks bikes and flags upcoming maintenance."""

    def __init__(self, bikes: Dict[str, Bike]) -> None:
        self.bikes = bikes

    def add_bike(self, name: str) -> bool:
        if name in self.bikes:
            return False
        self.bikes[name] = Bike(name=name)
        return True

    def add_ride(self, bike_name: str, ride_date: str, distance: float,
                 chain_miles=None, tire_miles=None) -> bool:
        bike = self.bikes.get(bike_name)
        if bike is None:
            return False
        ride = Ride(
            date=ride_date,
            bike_name=bike_name,
            distance_mi=distance,
            chain_miles=chain_miles,
            tire_miles=tire_miles,
        )
        bike.add_ride(ride)
        return True

    def add_service(self, bike_name: str, service_date: str,
                    description: str) -> bool:
        bike = self.bikes.get(bike_name)
        if bike is None:
            return False
        bike.add_service(ServiceEntry(
            date=service_date,
            bike_name=bike_name,
            description=description,
        ))
        return True

    def check_maintenance(self, bike_name: str,
                          chain_mi: int = 1500,
                          tires_mi: int = 2000,
                          pads_mi: int = 3000) -> List[str]:
        bike = self.bikes.get(bike_name)
        if bike is None:
            return []
        return bike.due_tasks(chain_mi, tires_mi, pads_mi)

    def check_all(self, chain_mi: int = 1500,
                  tires_mi: int = 2000,
                  pads_mi: int = 3000) -> Dict[str, List[str]]:
        return {
            name: bike.due_tasks(chain_mi, tires_mi, pads_mi)
            for name, bike in self.bikes.items()
        }

    def cost_per_mile(self, bike_name: str,
                      chain_cost: float = 25.0,
                      tire_cost: float = 40.0,
                      pad_cost: float = 60.0,
                      chain_mi: int = 1500,
                      tires_mi: int = 2000,
                      pads_mi: int = 3000) -> dict:
        bike = self.bikes.get(bike_name)
        if bike is None:
            return {}
        return bike.cost_per_mile(chain_cost, tire_cost, pad_cost,
                                  chain_mi, tires_mi, pads_mi)

    def today(self) -> str:
        return date.today().isoformat()

    def export_csv(self) -> str:
        lines = ["bike,date,distance_mi,chain_miles,tire_miles"]
        for bike in self.bikes.values():
            for ride in bike.rides:
                lines.append(
                    f"{ride.bike_name},{ride.date},{ride.distance_mi},"
                    f"{(ride.chain_miles if ride.chain_miles is not None else '')},"
                    f"{(ride.tire_miles if ride.tire_miles is not None else '')}"
                )
        return "\n".join(lines)

    def export_markdown(self) -> str:
        lines = [
            "# Bike Maintenance Log",
            "",
            "| Bike | Date | Distance (mi) | Chain wear | Tire wear |",
            "|------|------|---------------|------------|-----------|",
        ]
        for bike in self.bikes.values():
            for ride in bike.rides:
                lines.append(
                    f"| {ride.bike_name} | {ride.date} | {ride.distance_mi} | "
                    f"{ride.chain_miles or '-'} | {ride.tire_miles or '-'} |"
                )
        lines.append("")
        return "\n".join(lines)


def summarize_with_endpoint(text: str, endpoint: str) -> str:
    """Send text to an OpenAI-compatible endpoint (default Ollama) for a summary.

    Works offline via urllib; if the endpoint cannot be reached the raw text
    is returned with a note so the tool still runs without network access.
    """
    import json
    import urllib.request

    payload = {
        "model": "llama3",
        "messages": [
            {"role": "system", "content": "Summarize service notes concisely."},
            {"role": "user", "content": text},
        ],
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode("utf-8")
            return body.strip() or text
    except Exception as exc:  # noqa: BLE001
        return f"(endpoint unavailable offline: {exc})\n\n{text}"
