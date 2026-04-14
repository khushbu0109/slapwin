from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

from desktop_app.config import DesktopSettings, load_app_state, save_app_state


@dataclass
class AppStateStore:
    settings: DesktopSettings

    def __post_init__(self) -> None:
        self.state = load_app_state(self.settings)

    def get(self, key: str, default: Any = None) -> Any:
        return self.state.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self.state[key] = value
        save_app_state(self.settings, self.state)

    def update(self, values: Dict[str, Any]) -> None:
        self.state.update(values)
        save_app_state(self.settings, self.state)

    def snapshot(self) -> Dict[str, Any]:
        return dict(self.state)
