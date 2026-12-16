"""Local JSON storage for bikes, rides, and services."""

import json
import os
from typing import Dict, Optional

from .models import Bike


DEFAULT_FILE = os.path.join(os.path.expanduser("~"), ".bike_maintenance_log.json")


class Storage:
    """Persist bike state as JSON on disk."""

    def __init__(self, path: str = None) -> None:
        self.path = path or DEFAULT_FILE

    def load(self) -> Dict[str, Bike]:
        if not os.path.exists(self.path):
            return {}
        with open(self.path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return {name: Bike.from_dict(b) for name, b in data.items()}

    def save(self, bikes: Dict[str, Bike]) -> None:
        data = {name: bike.to_dict() for name, bike in bikes.items()}
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
