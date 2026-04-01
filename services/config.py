import json
import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

SETTINGS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "settings.json")

DEFAULT_SETTINGS = {
    "battery_critical": 20,
    "solar_capacity": 150.0,
    "wind_capacity": 80.0,
    "load_base": 100.0,
    "grid_import_limit": 100,
    "auto_optimization": True,
    "email_alerts": True,
    "push_notifications": True,
    "update_interval": 5
}

def get_settings() -> Dict[str, Any]:
    if not os.path.exists(SETTINGS_FILE):
        return DEFAULT_SETTINGS
    try:
        with open(SETTINGS_FILE, "r") as f:
            data = json.load(f)
            # Merge with defaults to ensure all keys exist
            return {**DEFAULT_SETTINGS, **data}
    except Exception:
        return DEFAULT_SETTINGS

def save_settings(data: Dict[str, Any]):
    os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
    with open(SETTINGS_FILE, "w") as f:
        json.dump(data, f, indent=2)
