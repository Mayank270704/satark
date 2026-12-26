"""Versioned prompts. To change one, add a new file and point active.yaml at it.

Old versions stay, so a bad change is undone by editing one line, and every saved check records
which versions produced it.
"""

import yaml

from ..paths import PROMPTS


def active_versions() -> dict[str, str]:
    return yaml.safe_load((PROMPTS / "active.yaml").read_text(encoding="utf-8"))


def load_prompt(name: str) -> dict:
    path = PROMPTS / f"{name}.{active_versions()[name]}.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))
