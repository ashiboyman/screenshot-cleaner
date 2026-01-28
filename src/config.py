"""
Configuration Module
Handles loading and saving user configuration.
"""

import json
import os
from pathlib import Path
from typing import Optional


CONFIG_FILE = "config.json"
DEFAULT_SCREENSHOT_PATH = str(Path.home() / "Pictures" / "Screenshots")


def get_config_path() -> Path:
    """Get the path to the config file (same directory as main.py)."""
    # Get the directory where the app is running from
    if getattr(sys, 'frozen', False):
        # Running as compiled exe
        app_dir = Path(sys.executable).parent
    else:
        # Running as script
        app_dir = Path(__file__).parent.parent

    return app_dir / CONFIG_FILE


def load_config() -> dict:
    """Load configuration from config.json or create default."""
    config_path = get_config_path()

    if config_path.exists():
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass

    # Return default config
    return {
        "screenshot_folder": DEFAULT_SCREENSHOT_PATH
    }


def save_config(config: dict) -> bool:
    """Save configuration to config.json."""
    config_path = get_config_path()

    try:
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except IOError:
        return False


def get_screenshot_folder() -> str:
    """Get the configured screenshot folder path."""
    config = load_config()
    return config.get("screenshot_folder", DEFAULT_SCREENSHOT_PATH)


def set_screenshot_folder(path: str) -> bool:
    """Set the screenshot folder path."""
    config = load_config()
    config["screenshot_folder"] = path
    return save_config(config)


# Need sys for frozen check
import sys
