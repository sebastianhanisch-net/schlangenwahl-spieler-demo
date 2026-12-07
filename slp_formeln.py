"""Formeln der Beitrittsschwelle (Modell von Naor): eine Kasse, Poisson-Ankünfte, exponentielle Bedienzeit, die Kundschaft sieht die Zahl der Anwesenden.

Alles in exakten Brüchen (`fractions`), damit Gleichstände (S(n) = S(n+1)) als Gleichstände erkannt werden und nicht an der letzten Gleitkommastelle hängen.
Normierung: μ = 1 (Zeit in mittleren Bedienzeiten), C = 1 (Wohlfahrt in Einheiten von C je Bedienzeit), R = a = R·μ/C („Wartebereitschaft“).

Schwelle n = höchste Zahl Anwesender im System **nach** dem Beitritt (Kapazität der Kette M/M/1/n). Die Kundschaft tritt bei einer Ankunft mit q Anwesenden bei,
wenn der erwartete Nutzen a − (q + 1) nicht negativ ist (Gleichstand tritt bei): n_e = ⌊a⌋.

Herleitung: S(n+1) − S(n) hat das Vorzeichen von a − f(n) mit f(n) = Σ_{i=0..n} (n + 1 − i)·ρ^i. f wächst streng, also ist S eingipflig, und die kleinste optimale
Schwelle n* ist das kleinste n mit f(n) ≥ a. Weil f(n) ≥ n + 1 ist (Summand i = 0), gilt n* ≤ n_e. Die Formel steht in `tests/test_oracle_naor.py` gegen
drei andere Rechenwege (Aufzählung der Kette, Brüche mit Gauß, Markov-Entscheidungsproblem)."""

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

import slp_constants as C

_F_GRENZE = 520        # f-Werte bis hierher: reicht für a·(1 + k) bis 49,5·9 = 445,5 (denn f(n) ≥ n + 1)


def q(x) -> Fraction:
    """Bruch zu einem Reglerwert (auf 1/10000 gerundet): ρ, a und k der Regler haben höchstens zwei Dezimalstellen, der Bruch ist dann exakt."""
    if isinstance(x, Fraction):
        return x
    return Fraction(round(float(x) * 10000), 10000)


def annahme_erfuellt(a) -> bool:
    """Annahme 7 von Naor: R·μ ≥ C, also a ≥ 1. Sonst tritt niemand bei (selbst der Erste hätte einen negativen Nutzen)."""
    return q(a) >= 1


def _f_folge(rho: Fraction):
    """f(0), f(1), ... mit f(n) = Σ_{i=0..n} (n + 1 − i)·ρ^i, rekursiv: f(n) = f(n − 1) + G_n mit G_n = Σ_{i=0..n} ρ^i."""
    g, potenz, summe = Fraction(0), Fraction(1), Fraction(0)
    while True:
        g += potenz
        summe += g
        yield summe
        potenz *= rho


@lru_cache(maxsize=256)
def f_werte(rho: Fraction, nmax: int = _F_GRENZE) -> tuple:
    """f(0) bis f(nmax)."""
    folge = _f_folge(rho)
    return tuple(next(folge) for _ in range(nmax + 1))


def f(n: int, rho) -> Fraction:
    """f(n) aus der Definition (Summe), unabhängig von der Rekursion in `f_werte`."""
    r = q(rho)
    return sum(((n + 1 - i) * r**i for i in range(n + 1)), Fraction(0))


def n_selbst(a) -> int:
    """n_e = ⌊a⌋: höchste Zahl im System, bei der die Kundschaft von sich aus noch beitritt (0, wenn a < 1)."""
    a = q(a)
    return a.numerator // a.denominator if a >= 1 else 0


def _kleinste_schwelle(rho: Fraction, ziel: Fraction, streng: bool) -> int:
    """Kleinstes n ≥ 0 mit f(n) ≥ ziel (streng: > ziel)."""
    for n, wert in zip(range(_F_GRENZE + 1), _f_folge(rho)):
        if wert > ziel if streng else wert >= ziel:
            return n
    raise ValueError("Wartebereitschaft zu groß für die Tabelle")


def n_beste(rho, a) -> int:
    """Kleinste optimale Schwelle n* (mindestens 1): kleinstes n mit f(n) ≥ a. Bei a = 1 ist S(0) = S(1) = 0, dann gilt 1."""
    return max(1, _kleinste_schwelle(q(rho), q(a), False))


def n_beste_gross(rho, a) -> int:
    """Größte optimale Schwelle: kleinstes n mit f(n) > a. Sie ist größer als n*, wenn S(n*) = S(n* + 1) (Gleichstand)."""
    return max(1, _kleinste_schwelle(q(rho), q(a), True))


def gleichstand(rho, a) -> bool:
    """Gilt S(n*) = S(n* + 1) (f(n*) = a)? Dann sind zwei Schwellen gleich gut."""
    return n_beste_gross(rho, a) > n_beste(rho, a)


@dataclass(frozen=True)
class Kette:
    """Kenngrößen der Kette M/M/1/n für n = 0..nmax bei Auslastungsangebot ρ (exakte Brüche)."""

    rho: Fraction
    durchsatz: tuple     # λ·(1 − p_n)
    laenge: tuple        # mittlere Zahl im System L_n
    abgewiesen: tuple    # p_n: Anteil der Ankünfte, die abgewiesen werden


@lru_cache(maxsize=64)
def kette(rho: Fraction, nmax: int = C.NMAX) -> Kette:
    """Geschlossene Lösung: p_i = ρ^i / G_n, G_n = Σ ρ^i; L_n = Σ i·ρ^i / G_n; p_n = ρ^n / G_n; Durchsatz = ρ·(1 − p_n) (μ = 1)."""
    thr, laenge, pb = [Fraction(0)], [Fraction(0)], [Fraction(1)]
    g, nsum, potenz = Fraction(1), Fraction(0), Fraction(1)
    for n in range(1, nmax + 1):
        potenz *= rho
        g += potenz
        nsum += n * potenz
        pb.append(potenz / g)
        laenge.append(nsum / g)
        thr.append(rho * (1 - potenz / g))
    return Kette(rho, tuple(thr), tuple(laenge), tuple(pb))


def wohlfahrt(rho, a, n: int, marge=0) -> Fraction:
    """Wohlfahrt je Zeit S(n) = Durchsatz·R·(1 + k) − L_n (k = Marge der Filiale in Anteilen von R; k = 0: nur die Kundschaft). Zahlungen zählen nicht."""
    k = kette(q(rho))
    return k.durchsatz[n] * q(a) * (1 + q(marge)) - k.laenge[n]


def wohlfahrtsreihe(rho, a, marge=0, nmax: int = C.NMAX) -> list:
    """S(0..nmax) als Brüche."""
    k = kette(q(rho))
    r = q(a) * (1 + q(marge))
    return [k.durchsatz[n] * r - k.laenge[n] for n in range(nmax + 1)]


def n_gesamt(rho, a, marge) -> int:
    """Kleinste optimale Schwelle der Gesamtrechnung (Kundschaft plus Filiale mit Marge k): kleinstes n ≥ 1 mit f(n) ≥ a·(1 + k)."""
    return max(1, _kleinste_schwelle(q(rho), q(a) * (1 + q(marge)), False))


def kritische_margen(rho, a):
    """(k_1, k_2) der Marge der Filiale in Anteilen des Kundennutzens, oder None bei a < 1.

    k_1 = max(0, (f(n_e − 1) − a)/a): ab einer Marge über k_1 ist n_e für die Gesamtrechnung mindestens so gut wie jede kleinere Schwelle, die Obergrenze
    greift nicht mehr (n_tot ≥ n_e; bei k_1 selbst S_tot(n_e − 1) = S_tot(n_e)). k_2 = (f(n_e) − a)/a: erst darüber wäre n_tot > n_e, die Filiale wollte
    mehr Anwesende, als die Kundschaft von sich aus zulässt."""
    if not annahme_erfuellt(a):
        return None
    r, a_q, ne = q(rho), q(a), n_selbst(a)
    werte = f_werte(r, ne)
    k1 = max(Fraction(0), (werte[ne - 1] - a_q) / a_q) if ne >= 1 else Fraction(0)
    k2 = (werte[ne] - a_q) / a_q
    return k1, k2


def monopol_schwelle(rho, a) -> int:
    """Schwelle n_m ≤ n_e, die die Einnahme λ·(1 − p_n)·(R − n·C/μ) des Monopolisten (höchste Maut, die n noch zulässt) größtmacht (kleinste bei Gleichstand)."""
    k, a_q = kette(q(rho)), q(a)
    beste, bester = 1, None
    for n in range(1, min(n_selbst(a), C.NMAX) + 1):
        einnahme = k.durchsatz[n] * (a_q - n)
        if bester is None or einnahme > bester:
            beste, bester = n, einnahme
    return beste


def ohne_anzeige(rho, a):
    """Unbeobachtbare Länge (jeder tritt mit derselben Wahrscheinlichkeit bei): Gleichgewicht der Beitrittsrate x_e = min(ρ, 1 − 1/a), mittlere Verweilzeit
    W = 1/(1 − x_e); Kundenwohlfahrt x_e·(a − W), Durchsatz x_e. Bei x_e < ρ ist jeder gerade indifferent: die Kundenwohlfahrt ist dann genau 0."""
    r, a_q = q(rho), q(a)
    x = min(r, 1 - 1 / a_q) if a_q >= 1 else Fraction(0)
    if x <= 0:
        return Fraction(0), Fraction(0), Fraction(1)
    w = 1 / (1 - x)
    return x, x * (a_q - w), w


@dataclass(frozen=True)
class Naor:
    """Alle Größen von Reiter 1 für ein (ρ, a, Marge k); Brüche, wo exakt gerechnet wird."""

    rho: Fraction
    a: Fraction
    marge: Fraction
    n_e: int
    n_star: int
    n_star_gross: int
    n_m: int
    n_tot: int
    s_e: Fraction
    s_star: Fraction
    verlust: Fraction | None        # (S(n*) − S(n_e)) / S(n*)
    gewinn: Fraction | None         # (S(n*) − S(n_e)) / S(n_e)
    abgewiesen_e: Fraction
    abgewiesen_star: Fraction
    durchsatz_e: Fraction
    durchsatz_star: Fraction
    maut: Fraction                  # höchste Maut, die n* noch zulässt: a − n*
    kritisch: tuple | None          # (k_1, k_2)
    ohne_anzeige: tuple             # (x_e, Kundenwohlfahrt, Verweilzeit)

    @property
    def lueckenzahl(self) -> int:
        return self.n_e - self.n_star

    @property
    def maut_anteil(self) -> Fraction:
        return self.maut / self.a


def naor(rho, a, marge=0) -> Naor:
    """Alles zu Reiter 1; `a` muss mindestens 1 sein (Annahme 7), sonst ValueError."""
    if not annahme_erfuellt(a):
        raise ValueError("Annahme 7 (a ≥ 1) verletzt: bei a < 1 tritt niemand bei")
    r, a_q, k_q = q(rho), q(a), q(marge)
    ne, ns = n_selbst(a_q), n_beste(r, a_q)
    kt = kette(r)
    s_e, s_s = wohlfahrt(r, a_q, ne), wohlfahrt(r, a_q, ns)
    return Naor(
        rho=r, a=a_q, marge=k_q, n_e=ne, n_star=ns, n_star_gross=n_beste_gross(r, a_q), n_m=monopol_schwelle(r, a_q),
        n_tot=n_gesamt(r, a_q, k_q), s_e=s_e, s_star=s_s,
        verlust=(s_s - s_e) / s_s if s_s > 0 else None,
        gewinn=(s_s - s_e) / s_e if s_e > 0 else None,
        abgewiesen_e=kt.abgewiesen[ne], abgewiesen_star=kt.abgewiesen[ns],
        durchsatz_e=kt.durchsatz[ne], durchsatz_star=kt.durchsatz[ns],
        maut=a_q - ns, kritisch=kritische_margen(r, a_q), ohne_anzeige=ohne_anzeige(r, a_q),
    )


def verlust_raster(rhos=C.RASTER_RHO, a_werte=C.RASTER_A) -> dict:
    """{(ρ, a): Verlust ohne Obergrenze in Prozent} für ein Raster (Verlust nicht definiert, wenn S(n*) = 0, dann 0)."""
    aus = {}
    for rho in rhos:
        for a in a_werte:
            v = naor(rho, a).verlust
            aus[(rho, a)] = 0.0 if v is None else float(100 * v)
    return aus


def gesamt_schwellen_kurve(rho, a, ks) -> list:
    """n_tot für mehrere Margen (für die Kurve in E3)."""
    return [n_gesamt(rho, a, k) for k in ks]
