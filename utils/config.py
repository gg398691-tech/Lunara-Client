import json
import os
import keyring

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "config.json")

DEFAULT_CONFIG = {
    "model": "gemini-2.5-flash",
    "temperature": 0.7
}

KEYRING_SERVICE = "Lunara"
KEYRING_USER = "gemini_api_key"


class Config:
    def __init__(self):
        self._data = {}
        self._load()

    def _load(self):
        if os.path.exists(CONFIG_PATH):
            with open(CONFIG_PATH, "r") as f:
                self._data = json.load(f)
        else:
            self._data = DEFAULT_CONFIG.copy()
            self.save()

    def save(self):
        with open(CONFIG_PATH, "w") as f:
            json.dump(self._data, f, indent=4)

    def get_api_key(self) -> str:
        return keyring.get_password(KEYRING_SERVICE, KEYRING_USER) or ""

    def set_api_key(self, key: str):
        keyring.set_password(KEYRING_SERVICE, KEYRING_USER, key)

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value):
        self._data[key] = value
