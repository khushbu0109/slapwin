from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

from desktop_app.config import DesktopSettings


@dataclass
class SoundOption:
    id: str
    label: str
    path: Path
    premium_only: bool = False
    is_custom: bool = False


def _label_from_name(file_path: Path) -> str:
    return file_path.stem.replace("_", " ").title()


def _build_options(folder: Path, premium_only: bool, prefix: str, is_custom: bool = False) -> List[SoundOption]:
    options: List[SoundOption] = []
    if not folder.exists():
        return options
    for file_path in sorted(folder.glob("*.wav")):
        relative_id = f"{prefix}/{file_path.name}"
        options.append(
            SoundOption(
                id=relative_id,
                label=_label_from_name(file_path),
                path=file_path,
                premium_only=premium_only,
                is_custom=is_custom,
            )
        )
    return options


def get_available_sounds(settings: DesktopSettings, is_premium: bool) -> List[SoundOption]:
    free_sounds = _build_options(settings.sounds_dir / "free", premium_only=False, prefix="free")
    premium_sounds = _build_options(settings.sounds_dir / "premium", premium_only=True, prefix="premium")
    custom_sounds = _build_options(settings.custom_sounds_dir, premium_only=True, prefix="custom", is_custom=True)
    if is_premium:
        return free_sounds + premium_sounds + custom_sounds
    return free_sounds


def resolve_sound_path(settings: DesktopSettings, sound_id: str) -> Path | None:
    for option in get_available_sounds(settings, is_premium=True):
        if option.id == sound_id:
            return option.path
    return None
