"""Shared paths used by all scripts (see salp_config.py for the SALP settings)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "results" / "figures"
TABLES = ROOT / "results" / "tables"
