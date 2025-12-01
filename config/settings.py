"""
Settings management for NewsBand.
Handles loading/saving user preferences to %APPDATA%/NewsBand/settings.json
"""

import json
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """Manages application settings with JSON persistence."""
    
    # Default values
    DEFAULTS = {
        "categories_enabled": ["business", "technology", "science", "general", "health", "entertainment"],
        "keywords": [],
        "refresh_interval_minutes": 10,
        "rotation_interval_seconds": 10,
        "banner_position": "bottom",  # "top" or "bottom"
        "banner_size": "medium",  # "small", "medium", "large"
        "theme": "dark",  # "light" or "dark"
        "sentiment_enabled": True,
        "hide_negative": False,
        "is_paused": False,
        "pause_until": None,  # ISO timestamp or None
    }
    
    def __init__(self):
        self._settings = dict(self.DEFAULTS)
        self._config_dir = self._get_config_dir()
        self._config_file = self._config_dir / "settings.json"
        self._ensure_config_dir()
        self.load()
    
    def _get_config_dir(self) -> Path:
        """Get the configuration directory path."""
        if os.name == 'nt':  # Windows
            appdata = os.environ.get('APPDATA', os.path.expanduser('~'))
            return Path(appdata) / "NewsBand"
        else:  # macOS/Linux
            return Path.home() / ".config" / "NewsBand"
    
    def _ensure_config_dir(self):
        """Create config directory if it doesn't exist."""
        self._config_dir.mkdir(parents=True, exist_ok=True)
    
    def load(self):
        """Load settings from JSON file."""
        if self._config_file.exists():
            try:
                with open(self._config_file, 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                    # Merge with defaults (in case new settings were added)
                    self._settings = {**self.DEFAULTS, **saved}
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load settings: {e}")
                self._settings = dict(self.DEFAULTS)
    
    def save(self):
        """Save settings to JSON file."""
        try:
            with open(self._config_file, 'w', encoding='utf-8') as f:
                json.dump(self._settings, f, indent=2)
        except IOError as e:
            print(f"Warning: Could not save settings: {e}")
    
    def get(self, key: str, default=None):
        """Get a setting value."""
        return self._settings.get(key, default)
    
    def set(self, key: str, value):
        """Set a setting value and save."""
        self._settings[key] = value
        self.save()
    
    def update(self, **kwargs):
        """Update multiple settings at once."""
        self._settings.update(kwargs)
        self.save()
    
    @property
    def categories_enabled(self) -> list:
        return self._settings["categories_enabled"]
    
    @categories_enabled.setter
    def categories_enabled(self, value: list):
        self._settings["categories_enabled"] = value
        self.save()
    
    @property
    def keywords(self) -> list:
        return self._settings["keywords"]
    
    @keywords.setter
    def keywords(self, value: list):
        self._settings["keywords"] = value
        self.save()
    
    @property
    def refresh_interval_minutes(self) -> int:
        return self._settings["refresh_interval_minutes"]
    
    @refresh_interval_minutes.setter
    def refresh_interval_minutes(self, value: int):
        self._settings["refresh_interval_minutes"] = value
        self.save()
    
    @property
    def rotation_interval_seconds(self) -> int:
        return self._settings["rotation_interval_seconds"]
    
    @rotation_interval_seconds.setter
    def rotation_interval_seconds(self, value: int):
        self._settings["rotation_interval_seconds"] = value
        self.save()
    
    @property
    def banner_position(self) -> str:
        return self._settings["banner_position"]
    
    @banner_position.setter
    def banner_position(self, value: str):
        self._settings["banner_position"] = value
        self.save()
    
    @property
    def banner_size(self) -> str:
        return self._settings["banner_size"]
    
    @banner_size.setter
    def banner_size(self, value: str):
        self._settings["banner_size"] = value
        self.save()
    
    @property
    def theme(self) -> str:
        return self._settings["theme"]
    
    @theme.setter
    def theme(self, value: str):
        self._settings["theme"] = value
        self.save()
    
    @property
    def sentiment_enabled(self) -> bool:
        return self._settings["sentiment_enabled"]
    
    @sentiment_enabled.setter
    def sentiment_enabled(self, value: bool):
        self._settings["sentiment_enabled"] = value
        self.save()
    
    @property
    def hide_negative(self) -> bool:
        return self._settings["hide_negative"]
    
    @hide_negative.setter
    def hide_negative(self, value: bool):
        self._settings["hide_negative"] = value
        self.save()
    
    @property
    def is_paused(self) -> bool:
        return self._settings["is_paused"]
    
    @is_paused.setter
    def is_paused(self, value: bool):
        self._settings["is_paused"] = value
        self.save()
    
    @property
    def pause_until(self) -> Optional[str]:
        return self._settings["pause_until"]
    
    @pause_until.setter
    def pause_until(self, value: Optional[str]):
        self._settings["pause_until"] = value
        self.save()
    
    # API Keys (from environment)
    @staticmethod
    def get_newsapi_key() -> Optional[str]:
        """Get TheNewsAPI key from environment."""
        key = os.getenv("NEWSAPI_KEY")
        if key and key not in ("your_newsapi_key_here", "your_thenewsapi_key_here"):
            return key
        return None
    
    @staticmethod
    def get_openai_key() -> Optional[str]:
        """Get OpenAI API key from environment."""
        key = os.getenv("OPENAI_API_KEY")
        if key and key != "your_openai_key_here":
            return key
        return None
    
    def get_cache_dir(self) -> Path:
        """Get the cache directory path."""
        cache_dir = self._config_dir / "cache"
        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir


# Global settings instance
settings = Settings()

