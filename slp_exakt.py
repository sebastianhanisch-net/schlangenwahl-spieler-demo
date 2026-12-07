"""Exakte Kette für zwei Kassen mit hyperexponentieller Bedienzeit (zwei Phasen) und Wahl nach Köpfen.

Zustand: (n1, Phase der laufenden Bedienung in Kasse 1, n2, Phase in Kasse 2). Die Phase wird bei Bedienbeginn gezogen. Die Ankunft entscheidet nur nach den
Zahlen (n1, n2), nie nach der Phase (die Dauer ist verborgen); bei Gleichstand wirft sie eine Münze. Die erwartete Wartezeit einer Ankunft in Kasse i mit
n_i Anwesenden ist die mittlere Restdauer der laufenden Bedienung (bedingt auf den Zustand) plus (n_i − 1) volle Bedienzeiten mit Mittel 1; die Zukunft
stört sie nicht (FCFS, kein Wechseln). Die Kette wird bei n = nmax abgeschnitten (Ankünfte dort blockiert); `rand` meldet die Wahrscheinlichkeit am Rand.

cv² = 1 ist die exponentielle Bedienzeit: dort ist die Differenz der erwarteten Wartezeiten genau n_lang − n_kurz (Mittel 1)."""

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


def h2_parameter(cv2: float) -> tuple:
    """(p1, μ1, μ2) einer hyperexponentiellen Verteilung mit ausgeglichenen Mittelwerten, Mittel 1 und quadriertem Variationskoeffizienten cv2."""
    if abs(cv2 - 1.0) < 1e-12:
        return 0.5, 1.0, 1.0
    p1 = 0.5 * (1.0 + np.sqrt((cv2 - 1.0) / (cv2 + 1.0)))
    return float(p1), float(2.0 * p1), float(2.0 * (1.0 - p1))


def _spur_index(n: int, phase: int) -> int:
    return 0 if n == 0 else 1 + 2 * (n - 1) + phase


def _spur_zustand(s: int) -> tuple:
    return (0, -1) if s == 0 else (1 + (s - 1) // 2, (s - 1) % 2)


def kette_bauen(rho: float, cv2: float, nmax: int):
    """Generator der abgeschnittenen Kette (dünnbesetzte Matrix) und die Zahl der Zustände je Kasse."""
    p1, mu1, mu2 = h2_parameter(cv2)
    lam = 2.0 * rho
    q = 1 + 2 * nmax
    mu, pp = (mu1, mu2), (p1, 1.0 - p1)
    zeilen, spalten, werte = [], [], []
    zust = [_spur_zustand(s) for s in range(q)]
    for s1 in range(q):
        n1, f1 = zust[s1]
        for s2 in range(q):
            n2, f2 = zust[s2]
            i = s1 * q + s2
            raus = 0.0
            # Ankunft: kürzere Schlange, bei Gleichstand Münzwurf
            pj = 1.0 if n1 < n2 else (0.0 if n1 > n2 else 0.5)
            for kasse, pr in ((1, pj), (2, 1.0 - pj)):
                if pr <= 0.0:
                    continue
                r = lam * pr
                n = n1 if kasse == 1 else n2
                if n >= nmax:
                    continue                                          # blockiert (abgeschnitten)
                if n == 0:
                    for k in (0, 1):
                        ns = _spur_index(1, k)
                        j = ns * q + s2 if kasse == 1 else s1 * q + ns
                        zeilen.append(i); spalten.append(j); werte.append(r * pp[k])
                else:
                    ns = _spur_index(n + 1, f1 if kasse == 1 else f2)
                    j = ns * q + s2 if kasse == 1 else s1 * q + ns
                    zeilen.append(i); spalten.append(j); werte.append(r)
                raus += r
            # Abgang in Kasse 1 und 2
            for kasse, n, f in ((1, n1, f1), (2, n2, f2)):
                if n < 1:
                    continue
                r = mu[f]
                if n == 1:
                    j = 0 * q + s2 if kasse == 1 else s1 * q + 0
                    zeilen.append(i); spalten.append(j); werte.append(r)
                else:
                    for k in (0, 1):
                        ns = _spur_index(n - 1, k)
                        j = ns * q + s2 if kasse == 1 else s1 * q + ns
                        zeilen.append(i); spalten.append(j); werte.append(r * pp[k])
                raus += r
            zeilen.append(i); spalten.append(i); werte.append(-raus)
    zahl = q * q
    return sp.csr_matrix((werte, (zeilen, spalten)), shape=(zahl, zahl)), q


def zelle_exakt(rho: float, cv2: float, nmax: int) -> dict:
    """Stationäre Verteilung, erwartete Wartezeitdifferenzen und Randmasse für (ρ, cv²), abgeschnitten bei nmax.

    Rückgabe: `diff[a][b]` (a < b) = erwartete Wartezeit in der längeren minus in der kürzeren Schlange bei Zuständen (a, b); `p[a][b]` = Wahrscheinlichkeit
    des Zustands (a, b) mit a < b; `rand` = Wahrscheinlichkeit, dass eine Schlange die Länge nmax hat; `verweilzeit` = mittlere Zeit im System."""
    gen, q = kette_bauen(rho, cv2, nmax)
    zahl = q * q
    a = gen.T.tolil()
    a[zahl - 1, :] = 1.0
    b = np.zeros(zahl)
    b[-1] = 1.0
    pi = spla.spsolve(a.tocsc(), b)
    pi = np.maximum(pi, 0.0)
    pi /= pi.sum()
    pi = pi.reshape(q, q)
    p1, mu1, mu2 = h2_parameter(cv2)
    rest = (1.0 / mu1, 1.0 / mu2)
    p = np.zeros((nmax + 1, nmax + 1))
    er1 = np.zeros((nmax + 1, nmax + 1))
    er2 = np.zeros((nmax + 1, nmax + 1))
    for s1 in range(q):
        n1, f1 = _spur_zustand(s1)
        for s2 in range(q):
            n2, f2 = _spur_zustand(s2)
            m = pi[s1, s2]
            p[n1, n2] += m
            if n1 >= 1:
                er1[n1, n2] += m * rest[f1]
            if n2 >= 1:
                er2[n1, n2] += m * rest[f2]
    with np.errstate(invalid="ignore", divide="ignore"):
        er1 = np.where(p > 0, er1 / p, 0.0)
        er2 = np.where(p > 0, er2 / p, 0.0)
    ns = np.arange(nmax + 1)
    d1 = np.where(ns[:, None] >= 1, er1 + (ns[:, None] - 1), 0.0)           # Wartezeit bei Wahl von Kasse 1
    d2 = np.where(ns[None, :] >= 1, er2 + (ns[None, :] - 1), 0.0)
    diff = d2 - d1                                                           # längere (Kasse 2) minus kürzere (Kasse 1), gültig für n1 < n2
    laenge = float((p * (ns[:, None] + ns[None, :])).sum())
    block = float(p[nmax, :].sum() + p[:, nmax].sum())
    durchsatz = 2.0 * rho * (1.0 - block)
    return {"diff": diff, "p": p, "rand": block, "verweilzeit": laenge / durchsatz, "nmax": nmax}


def zustands_tabelle(z: dict, a_max: int = 8, b_max: int = 12, p_min: float = 1e-8) -> list:
    """Zeilen [n_kurz, n_lang, Wahrscheinlichkeit, erwartete Differenz] der Zustände a < b mit a ≤ a_max, b ≤ b_max und P > p_min."""
    zeilen = []
    for a in range(a_max + 1):
        for b in range(a + 1, b_max + 1):
            if z["p"][a, b] > p_min:
                zeilen.append([a, b, float(z["p"][a, b]), float(z["diff"][a, b])])
    return zeilen


def kleinste_differenz(z: dict, p_min: float = 1e-8) -> tuple:
    """(Differenz, n_kurz, n_lang) des Zustands a < b mit P > p_min und kleinster erwarteter Differenz."""
    nmax = z["nmax"]
    maske = np.triu(np.ones((nmax + 1, nmax + 1), dtype=bool), 1) & (z["p"] > p_min)
    d = np.where(maske, z["diff"], np.inf)
    a, b = np.unravel_index(np.argmin(d), d.shape)
    return float(d[a, b]), int(a), int(b)
