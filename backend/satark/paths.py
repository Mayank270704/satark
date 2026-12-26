import os
from pathlib import Path

ROOT = Path(os.getenv("SATARK_ROOT", Path(__file__).resolve().parents[2]))
DATA = ROOT / "data"
RAW = DATA / "raw"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"
PROMPTS = Path(__file__).parent / "prompts"
