"""Data models for bike maintenance tracking."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Ride:
    """A single ride entry with optional explicit wear values."""
    date: str
    bike_name: str
    distance_mi: float
    chain_miles: Optional[float] = None  # absolute chain wear after this ride
    tire_miles: Optional[float] = None  # absolute tire wear after this ride

    def to_dict(self) -> dict:
        return {
            "date": self.date,
            "bike_name": self.bike_name,
            "distance_mi": self.distance_mi,
            "chain_miles": self.chain_miles,
            "tire_miles": self.tire_miles,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Ride":
        return cls(
            date=data["date"],
            bike_name=data["bike_name"],
            distance_mi=data["distance_mi"],
            chain_miles=data.get("chain_miles"),
            tire_miles=data.get("tire_miles"),
        )


@dataclass
class ServiceEntry:
    """A service/maintenance note."""
    date: str
    bike_name: str
    description: str

    def to_dict(self) -> dict:
        return {"date": self.date, "bike_name": self.bike_name, "description": self.description}

    @classmethod
    def from_dict(cls, data: dict) -> "ServiceEntry":
        return cls(
            date=data["date"],
            bike_name=data["bike_name"],
            description=data["description"],
        )


@dataclass
class Bike:
    """A tracked bike with accumulated stats."""
    name: str
    total_miles: float = 0.0
    chain_miles: float = 0.0
    tire_miles: float = 0.0
    pad_miles: float = 0.0
    rides: List[Ride] = field(default_factory=list)
    services: List[ServiceEntry] = field(default_factory=list)

    def add_ride(self, ride: Ride) -> None:
        self.rides.append(ride)
        self.total_miles += ride.distance_mi
        # Chain: if explicit chain_miles given, set it (overwrite); else accumulate.
        if ride.chain_miles is not None:
            self.chain_miles = ride.chain_miles
        else:
            self.chain_miles += ride.distance_mi
        # Tire: same logic.
        if ride.tire_miles is not None:
            self.tire_miles = ride.tire_miles
        else:
            self.tire_miles += ride.distance_mi
        # Pads: always add to total mileage.
        self.pad_miles += ride.distance_mi

    def add_service(self, entry: ServiceEntry) -> None:
        self.services.append(entry)

    def due_tasks(self,
                  chain_interval: float = 1500.0,
                  tire_interval: float = 2000.0,
                  pad_interval: float = 3000.0) -> List[str]:
        """Return list of tasks that are due for this bike."""
        due = []
        if self.chain_miles >= chain_interval:
            due.append(f"Chain replacement due ({self.chain_miles:.0f} mi >= {chain_interval} mi)")
        if self.tire_miles >= tire_interval:
            due.append(f"Tire rotation due ({self.tire_miles:.0f} mi >= {tire_interval} mi)")
        if self.pad_miles >= pad_interval:
            due.append(f"Brake pad replacement due ({self.pad_miles:.0f} mi >= {pad_interval} mi)")
        return due

    def cost_per_mile(self,
                      chain_cost: float = 25.0,
                      tire_cost: float = 40.0,
                      pad_cost: float = 60.0,
                      chain_interval: float = 1500.0,
                      tire_interval: float = 2000.0,
                      pad_interval: float = 3000.0) -> dict:
        """Estimated cost per mile for each wear item and total."""
        chain_cpm = chain_cost / chain_interval
        tire_cpm = tire_cost / tire_interval
        pad_cpm = pad_cost / pad_interval
        total = chain_cpm + tire_cpm + pad_cpm
        return {
            "chain": chain_cpm,
            "tires": tire_cpm,
            "pads": pad_cpm,
            "total": total,
        }

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "total_miles": self.total_miles,
            "chain_miles": self.chain_miles,
            "tire_miles": self.tire_miles,
            "pad_miles": self.pad_miles,
            "rides": [r.to_dict() for r in self.rides],
            "services": [s.to_dict() for s in self.services],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Bike":
        bike = cls(
            name=data["name"],
            total_miles=data.get("total_miles", 0.0),
            chain_miles=data.get("chain_miles", 0.0),
            tire_miles=data.get("tire_miles", 0.0),
            pad_miles=data.get("pad_miles", 0.0),
        )
        bike.rides = [Ride.from_dict(r) for r in data.get("rides", [])]
        bike.services = [ServiceEntry.from_dict(s) for s in data.get("services", [])]
        return bike
