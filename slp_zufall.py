"""Zufallsströme der Simulationen: Ankunftszeiten, Bedienzeiten und Münzwürfe.

Jeder Zweck hat einen eigenen Strom je (Zufalls-Seed, Zweck): eine andere Bedienzeit-Verteilung verschiebt die Ankunftszeiten nicht (gemeinsame Zufallszahlen
beim Vergleich der Verteilungen), und die Auswahl der Zustände und die Bewertung der Umkehr laufen auf verschiedenen Zufalls-Seeds."""

import numpy as np

import slp_constants as C
from slp_rng import exponential, gleich, schluessel

ZWECK_ANKUNFT, ZWECK_BEDIENUNG, ZWECK_MUENZE = 1, 2, 3
ZWECK_NAOR_ANKUNFT, ZWECK_NAOR_BEDIENUNG = 4, 5


def zweipunkt_lang(p: float, s0: float) -> float:
    """Lange Bedienzeit L der Zweipunkt-Verteilung (s0 mit Wahrscheinlichkeit 1 − p, L mit p) bei Mittel 1: L = (1 − (1 − p)·s0)/p."""
    return (1.0 - (1.0 - p) * s0) / p


def cv2_von(name: str) -> float:
    """Quadrierter Variationskoeffizient aus den Parametern (nicht aus der Tabelle in den Konstanten)."""
    art, par = C.VERTEILUNGEN[name][1], C.VERTEILUNGEN[name][2]
    if art == "exp":
        return 1.0
    if art == "fest":
        return 0.0
    if art == "ln":
        return par[0] ** 2
    if art == "h2":
        return par[0]
    p, s0 = par
    lang = zweipunkt_lang(p, s0)
    return (1 - p) * s0**2 + p * lang**2 - 1.0


def bedienzeiten(name: str, start: int, n: int) -> np.ndarray:
    """n Bedienzeiten mit Mittel 1 der Verteilung `name` (Strom mit Startwert `start`)."""
    art, par = C.VERTEILUNGEN[name][1], C.VERTEILUNGEN[name][2]
    if art == "exp":
        return exponential(start, n)
    if art == "fest":
        return np.ones(n)
    if art == "ln":                                          # lognormal mit Variationskoeffizient cv und Mittel 1
        s2 = np.log1p(par[0] ** 2)
        u = gleich(start, 2 * n).reshape(n, 2)
        z = np.sqrt(-2.0 * np.log1p(-u[:, 0])) * np.cos(2.0 * np.pi * u[:, 1])
        return np.exp(-0.5 * s2 + np.sqrt(s2) * z)
    if art == "h2":                                          # hyperexponentiell, ausgeglichene Mittel: Phase 1 mit Wahrscheinlichkeit p1
        c2 = par[0]
        p1 = 0.5 * (1.0 + np.sqrt((c2 - 1.0) / (c2 + 1.0)))
        mu1, mu2 = 2.0 * p1, 2.0 * (1.0 - p1)
        auswahl = gleich(schluessel(start, 1), n) < p1
        e = exponential(schluessel(start, 2), n)
        return np.where(auswahl, e / mu1, e / mu2)
    p, s0 = par                                              # zweipunkt
    return np.where(gleich(start, n) < p, zweipunkt_lang(p, s0), s0)


def ziehungen(name: str, rho: float, seed: int, n: int):
    """(Ankunftszeiten, Bedienzeiten, Münzwürfe) für zwei Kassen mit Ankunftsrate 2ρ und Bedienzeit-Mittel 1."""
    t = np.cumsum(exponential(schluessel(seed, ZWECK_ANKUNFT), n)) / (2.0 * rho)
    s = bedienzeiten(name, schluessel(seed, ZWECK_BEDIENUNG), n)
    u = gleich(schluessel(seed, ZWECK_MUENZE), n)
    return t, s, u
