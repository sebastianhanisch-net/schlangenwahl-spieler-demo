"""Eingefrorene Tabellen lesen (erzeugt von tools/slp_make_tabellen.py) und für die Anzeige aufbereiten."""

import json
from functools import lru_cache
from pathlib import Path

ORDNER = Path(__file__).resolve().parent


@lru_cache(maxsize=None)
def _lade(name: str):
    return json.loads((ORDNER / name).read_text(encoding="utf-8"))


def whitt() -> dict:
    return _lade("slp_tab_whitt.json")


def exakt() -> dict:
    return _lade("slp_tab_exakt.json")


def whitt_zelle(vt: str, rho: float):
    """Zelle (Verteilung, ρ) der Simulationstabelle oder None."""
    return next((z for z in whitt()["zellen"] if z["vt"] == vt and abs(z["rho"] - rho) < 1e-9), None)


def exakt_zelle(rho: float, cv2: float):
    """Zelle (ρ, cv²) der exakten Kette oder None (nur für ρ = 0,5 / 0,8 / 0,9 und cv² = 1 / 4 / 10)."""
    return next((z for z in exakt()["zellen"] if abs(z["rho"] - rho) < 1e-9 and abs(z["cv2"] - cv2) < 1e-9), None)


def zellen_zu_rho(rho: float) -> list:
    """Alle Zellen der Simulationstabelle zu einem ρ, in der Reihenfolge der Verteilungen."""
    return [z for z in whitt()["zellen"] if abs(z["rho"] - rho) < 1e-9]
