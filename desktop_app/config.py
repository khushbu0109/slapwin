from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv


load_dotenv()


def _resource_base() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def _user_data_dir() -> Path:
    base = Path(os.getenv("APPDATA", str(Path.home())))
    path = base / "SlapWin"
    path.mkdir(parents=True, exist_ok=True)
    return path


@dataclass
class DesktopSettings:
    app_name: str = "SlapWin"
    api_base_url: str = os.getenv("DESKTOP_API_URL", "http://127.0.0.1:8000")
    auto_start_listening: bool = True
    default_threshold: float = 0.30
    default_cooldown_ms: int = 450
    default_volume: float = 0.80
    free_usage_limit: int = 50
    resource_dir: Path = field(default_factory=_resource_base)
    user_data_dir: Path = field(default_factory=_user_data_dir)

    @property
    def sounds_dir(self) -> Path:
        return self.resource_dir / "sounds"

    @property
    def assets_dir(self) -> Path:
        return self.resource_dir / "assets"

    @property
    def app_state_file(self) -> Path:
        return self.user_data_dir / "app_state.json"

    @property
    def custom_sounds_dir(self) -> Path:
        path = self.user_data_dir / "custom_sounds"
        path.mkdir(parents=True, exist_ok=True)
        return path


DEFAULT_STATE: Dict[str, Any] = {
    "enabled": True,
    "selected_sound": "free/clap_pop.wav",
    "sensitivity": 0.30,
    "volume": 0.80,
    "token": "",
    "user_email": "",
    "user_phone": "",
    "is_premium": False,
    "premium_unlocked_at": "",
    "usage_count": 0,
    "trigger_count": 0,
    "install_tracked": False,
    "auto_start_listening": True,
}


def load_app_state(settings: DesktopSettings) -> Dict[str, Any]:
    settings.user_data_dir.mkdir(parents=True, exist_ok=True)
    if not settings.app_state_file.exists():
        return DEFAULT_STATE.copy()
    try:
        data = json.loads(settings.app_state_file.read_text(encoding="utf-8"))
        merged = DEFAULT_STATE.copy()
        merged.update(data)
        return merged
    except (json.JSONDecodeError, OSError):
        return DEFAULT_STATE.copy()


def save_app_state(settings: DesktopSettings, state: Dict[str, Any]) -> None:
    settings.user_data_dir.mkdir(parents=True, exist_ok=True)
    settings.app_state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
