"""Load a text's parameter set from classical/params/<name>.yaml."""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
from pathlib import Path

import yaml

PARAMS_DIR = Path(__file__).parent / "params"


@dataclass(frozen=True)
class TextModel:
    name: str
    raw: dict = field(repr=False)

    @property
    def civil_days(self) -> int:
        return self.raw["civil_days_per_mahayuga"]

    @property
    def mahayuga_years(self) -> int:
        return self.raw["mahayuga_years"]

    @property
    def epoch_jd_local(self) -> float:
        return self.raw["epoch"]["jd_local"]

    @property
    def meridian_lon(self) -> float:
        return self.raw["epoch"]["meridian_lon_deg"]

    def revolutions(self, body: str) -> int:
        return self.raw["revolutions_per_mahayuga"][body]["value"]

    def is_retrograde(self, body: str) -> bool:
        return bool(self.raw["revolutions_per_mahayuga"][body].get("retrograde", False))

    @property
    def is_surya(self) -> bool:
        """True for the Sūrya Siddhānta in any revision (with or without bīja)."""
        return self.raw.get("text") == "surya_siddhanta"

    @property
    def bodies(self) -> list[str]:
        return list(self.raw["revolutions_per_mahayuga"])


def load(name: str) -> TextModel:
    """Load a parameter set. "<text>_bija" = <text> with its `bija` revolution corrections applied."""
    base = name.removesuffix("_bija")
    with open(PARAMS_DIR / f"{base}.yaml", encoding="utf-8-sig") as fh:
        raw = yaml.safe_load(fh)
    if name != base:
        raw = copy.deepcopy(raw)
        for body, delta in raw["bija"].items():
            raw["revolutions_per_mahayuga"][body]["value"] += delta
    return TextModel(name=name, raw=raw)
