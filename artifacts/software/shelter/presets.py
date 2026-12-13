"""Named user presets stored locally (not a multi-user or remote storage solution)."""
import json
import os
from pathlib import Path
from .filters import AnimalFilters, FilterValidationError

class PresetStore:
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        if not self.path.exists():
            return {}
        try:
            content = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(content, dict):
                raise ValueError("Preset file must contain an object")
            return content
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            raise ValueError("Preset data could not be read. Restore or remove the invalid preset file.") from exc

    def save(self, name, criteria):
        name = str(name or "").strip()
        if not (1 <= len(name) <= 40) or any(ord(c) < 32 for c in name):
            raise FilterValidationError("Preset name must be 1–40 printable characters.")
        if not isinstance(criteria, AnimalFilters):
            raise TypeError("criteria must be validated AnimalFilters")
        presets = self.load()
        if name not in presets and len(presets) >= 30:
            raise FilterValidationError("A maximum of 30 presets may be saved.")
        presets[name] = criteria.as_dict()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(self.path.name + ".tmp")
        try:
            with tmp.open("w", encoding="utf-8") as handle:
                json.dump(presets, handle, indent=2)
            os.replace(tmp, self.path)
        finally:
            if tmp.exists():
                tmp.unlink()
        return presets

    def get(self, name):
        entry = self.load().get(name)
        if entry is None:
            raise FilterValidationError("Select a saved preset.")
        if not isinstance(entry, dict):
            raise FilterValidationError("This preset has an invalid format.")
        try:
            return AnimalFilters.from_values(**entry)
        except (TypeError, FilterValidationError) as exc:
            raise FilterValidationError("This preset contains invalid filters.") from exc
