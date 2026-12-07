"""Aufzählung der Beitrittsschwellen über die Kette M/M/1/n: ein anderer Rechenweg als die Formel in `slp_formeln.py`.

Für jede Schwelle n = 0..50 wird die stationäre Verteilung der Geburts-Sterbe-Kette aus den **globalen Bilanzgleichungen** (lineares System, nicht aus ρ^i)
gelöst, daraus die Wohlfahrt je Zeit S(n) = Durchsatz·R·(1 + k) − L gebildet und die beste Schwelle als Maximum gewählt. In Gleitkomma ist S(n + 1) − S(n) ~ ρ^n
bei kleinem ρ und großem n kleiner als die Rechengenauigkeit; solche Zellen heißen „nicht auflösbar“ (die Formel in Brüchen entscheidet dort). Dazu
dieselbe Rechnung in exakten Brüchen (Gauß) für kleine n und ein Markov-Entscheidungsproblem (beste Zulassungsregel) als weiterer Prüfweg."""

from fractions import Fraction

import numpy as np

import slp_constants as C

AUFLOESUNG = 1e-9       # Unterschiede unter dieser Größe zwischen S(n) und S(n + 1) gelten in Gleitkomma als nicht auflösbar


def stationaer(n: int, lam: float) -> np.ndarray:
    """Stationäre Verteilung von M/M/1/n (μ = 1) aus den globalen Bilanzgleichungen: π Q = 0, Σ π = 1."""
    if n == 0:
        return np.array([1.0])
    gen = np.zeros((n + 1, n + 1))
    for i in range(n + 1):
        if i < n:
            gen[i, i + 1] = lam
        if i > 0:
            gen[i, i - 1] = 1.0
        gen[i, i] = -gen[i].sum()
    a = gen.T.copy()
    a[-1, :] = 1.0
    b = np.zeros(n + 1)
    b[-1] = 1.0
    return np.linalg.solve(a, b)


def aufzaehlung(rho: float, a: float, marge: float = 0.0, nmax: int = C.NMAX) -> dict:
    """S(n), Durchsatz, Abweisung p_n und mittlere Länge für n = 0..nmax (μ = C = 1, R = a, Marge als Anteil k von R)."""
    s = np.zeros(nmax + 1)
    durchsatz = np.zeros(nmax + 1)
    abgewiesen = np.ones(nmax + 1)
    laenge = np.zeros(nmax + 1)
    for n in range(nmax + 1):
        p = stationaer(n, rho)
        laenge[n] = float((np.arange(n + 1) * p).sum())
        abgewiesen[n] = p[-1]
        durchsatz[n] = rho * (1.0 - p[-1])
        s[n] = durchsatz[n] * a * (1.0 + marge) - laenge[n]
    return {"S": s, "durchsatz": durchsatz, "abgewiesen": abgewiesen, "laenge": laenge}


def beste_schwellen(s: np.ndarray, tol: float = 1e-12) -> tuple:
    """(kleinste, größte) Schwelle im Rahmen der Rechengenauigkeit gleich gutes Maximum von S."""
    m = s.max()
    idx = [i for i, x in enumerate(s) if x >= m - tol * max(1.0, abs(m))]
    return idx[0], idx[-1]


def aufloesbar(s: np.ndarray, n_klein: int, gleichstand: bool) -> bool:
    """Kann die Aufzählung das Maximum bei n_klein von den Nachbarn trennen? (Sonst entscheidet die Formel in Brüchen.)"""
    hoch = s[n_klein] - s[n_klein - 1] if n_klein >= 1 else 1.0
    runter = s[n_klein] - s[n_klein + 1] if n_klein + 1 < len(s) else 1.0
    return hoch > AUFLOESUNG and (runter > AUFLOESUNG or gleichstand)


def stationaer_bruch(n: int, lam: Fraction) -> list:
    """Stationäre Verteilung von M/M/1/n (μ = 1) in exakten Brüchen: Gauß auf den globalen Bilanzgleichungen, nicht aus ρ^i."""
    lam = Fraction(lam)
    m = n + 1
    a = [[Fraction(0)] * m for _ in range(m)]
    for i in range(n):
        a[i][i] -= lam
        a[i + 1][i] += lam
    for i in range(1, m):
        a[i][i] -= 1
        a[i - 1][i] += 1
    a[-1] = [Fraction(1)] * m
    mat = [a[i][:] + [Fraction(0) if i < m - 1 else Fraction(1)] for i in range(m)]
    for c in range(m):
        piv = next(r for r in range(c, m) if mat[r][c] != 0)
        mat[c], mat[piv] = mat[piv], mat[c]
        pv = mat[c][c]
        mat[c] = [x / pv for x in mat[c]]
        for r in range(m):
            if r != c and mat[r][c] != 0:
                fac = mat[r][c]
                mat[r] = [x - fac * y for x, y in zip(mat[r], mat[c])]
    return [mat[i][m] for i in range(m)]


def wohlfahrt_bruch(n: int, lam: Fraction, a: Fraction, marge: Fraction = Fraction(0)) -> Fraction:
    """S(n) in Brüchen aus der Kette (Durchsatz·a·(1 + k) − L)."""
    p = stationaer_bruch(n, lam)
    laenge = sum(i * pi for i, pi in enumerate(p))
    return Fraction(lam) * (1 - p[-1]) * Fraction(a) * (1 + Fraction(marge)) - laenge


def mdp_optimum(rho: float, a: float, grenze: int = 60, schritte: int = 20000, tol: float = 1e-13) -> tuple:
    """Beste Zulassungsregel als Markov-Entscheidungsproblem (relative Wertiteration auf der gleichmäßig gemachten Kette).

    Zustände q = 0..grenze (Zahl im System); bei einer Ankunft darf zugelassen (Ertrag a) oder abgewiesen werden; Kosten q je Zeit. Gibt (Ertrag je Zeit,
    Schwelle) zurück; die Schwelle ist die höchste Zahl im System, bis zu der die beste Regel zulässt (nur aussagekräftig, wenn der Wert eindeutig ist)."""
    lam_u = rho + 1.0                      # Gleichmäßigkeitsrate: Ankünfte ρ plus Bedienrate 1
    q = np.arange(grenze + 1, dtype=float)
    h = np.zeros(grenze + 1)
    g = 0.0
    for _ in range(schritte):
        zu = np.append(a + h[1:], -np.inf)                                    # Zulassen: Ertrag a, Zustand q + 1 (nicht über die Grenze)
        ab = h                                                                # Abweisen: Zustand bleibt
        ankunft = np.maximum(zu, ab)
        bedienung = np.append(h[0], h[:-1])                                   # Abgang: q − 1 (bei q = 0 bleibt es 0)
        neu = (-q + rho * ankunft + 1.0 * bedienung) / lam_u
        g_neu = neu[0] - h[0]
        neu = neu - neu[0]
        if np.max(np.abs(neu - h)) < tol:
            h, g = neu, g_neu
            break
        h, g = neu, g_neu
    wert = float(g * lam_u)
    zulassen = a + h[1:] >= h[:-1] - 1e-9
    schwelle = int(np.argmin(zulassen)) if not zulassen.all() else grenze
    return wert, schwelle
