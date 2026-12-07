"""Orakel für Reiter 1 (Beitritt nach sichtbarer Länge): vier andere Rechenwege gegen die Formel der Demo (`slp_formeln`).

Die Formel rechnet in exakten Brüchen über p_i = ρ^i/G_n und die Hilfsfunktion f(n). Als Gegenstücke dienen
1. die Gauß-Lösung der globalen Bilanzgleichungen in Brüchen (`slp_kette.stationaer_bruch`: kein ρ^i, keine Formel),
2. dieselben Gleichungen in Gleitkomma (`slp_kette.aufzaehlung`),
3. ein Markov-Entscheidungsproblem (beste Zulassungsregel, relative Wertiteration), das die Schwelle nicht voraussetzt,
4. eine von Grund auf neu geschriebene Ereignislisten-Simulation (Band) und eine Referenz-Simulation mit Listen statt Warteschlange (exakte Gleichheit).
Dazu Eigenschaften (Ordnung der Schwellen, Monotonie, Eingipfligkeit) und die Gleichwertigkeit von Maut und Obergrenze."""

import random
from fractions import Fraction as Fr

import numpy as np
import pytest

import slp_constants as C
import slp_evaluation as E
import slp_formeln as F
import slp_kette as K
import slp_sim as S

RHOS = (Fr(1, 10), Fr(1, 2), Fr(9, 10), Fr(1), Fr(3, 2), Fr(3))
AS = (Fr(1), Fr(3, 2), Fr(2), Fr(7, 2), Fr(19, 2))
NMAX_GAUSS = 12


def _gauss_reihe(rho, a, marge=Fr(0), nmax=NMAX_GAUSS):
    return [K.wohlfahrt_bruch(n, rho, a, marge) for n in range(nmax + 1)]


def test_wohlfahrt_der_formel_gleich_gauss_loesung_in_bruechen():
    for rho in RHOS:
        for a in AS:
            assert [F.wohlfahrt(rho, a, n) for n in range(NMAX_GAUSS + 1)] == _gauss_reihe(rho, a), (rho, a)


def test_beste_schwelle_gleich_maximum_der_gauss_reihe():
    for rho in RHOS:
        for a in AS:
            s = _gauss_reihe(rho, a)
            m = max(s[1:])
            kleinste = next(n for n in range(1, NMAX_GAUSS + 1) if s[n] == m)
            groesste = max(n for n in range(1, NMAX_GAUSS + 1) if s[n] == m)
            assert F.n_beste(rho, a) == kleinste, (rho, a)
            if groesste < NMAX_GAUSS:
                assert F.n_beste_gross(rho, a) == groesste, (rho, a)


def test_schwelle_der_kundschaft_aus_dem_nutzen_je_ankunft():
    """n_e ist die größte Zahl im System nach dem Beitritt, bei der der Nutzen a − (q + 1) der letzten beitretenden Ankunft nicht negativ ist."""
    for a in (Fr(1), Fr(3, 2), Fr(2), Fr(5, 2), Fr(19, 2), Fr(99, 2)):
        beitritt = [q for q in range(60) if a - (q + 1) >= 0]
        assert F.n_selbst(a) == len(beitritt) == max(beitritt) + 1


def test_aufzaehlung_in_gleitkomma_gleich_formel_oder_nicht_aufloesbar():
    nicht_aufloesbar = 0
    for rho in C.RASTER_RHO:
        for a in C.RASTER_A:
            r = F.naor(rho, a)
            s = K.aufzaehlung(rho, a)["S"]
            klein, _ = K.beste_schwellen(s)
            if K.aufloesbar(s, klein, r.n_star_gross > r.n_star):
                assert max(1, klein) == r.n_star, (rho, a)
            else:
                nicht_aufloesbar += 1
    assert nicht_aufloesbar == 7                                         # README: Zellen, in denen Gleitkomma die Schwelle nicht auflöst


def test_aufzaehlung_wohlfahrt_gleich_bruchwert_wo_aufloesbar():
    for rho, a in ((0.9, 9.5), (0.5, 3.5), (1.2, 9.5), (3.0, 19.5)):
        auf = K.aufzaehlung(rho, a)
        for n in (1, 2, 5, 9, 20):
            assert auf["S"][n] == pytest.approx(float(F.wohlfahrt(rho, a, n)), rel=1e-9, abs=1e-12), (rho, a, n)
            assert auf["abgewiesen"][n] == pytest.approx(float(F.kette(F.q(rho)).abgewiesen[n]), rel=1e-9, abs=1e-15)


@pytest.mark.parametrize("rho,a", [(0.9, 9.5), (0.5, 3.5), (1.2, 9.5), (0.8, 6.5)])
def test_markov_entscheidungsproblem_findet_dieselbe_schwelle(rho, a):
    wert, schwelle = K.mdp_optimum(rho, a)
    r = F.naor(rho, a)
    assert schwelle == r.n_star
    assert wert == pytest.approx(float(r.s_star), abs=1e-9)


def test_ordnung_der_schwellen_und_hilfsfunktion_ueber_das_ganze_raster():
    for rho in C.RASTER_RHO:
        for a in C.RASTER_A:
            r = F.naor(rho, a)
            assert r.n_m <= r.n_star <= r.n_e, (rho, a)
            assert F.f(r.n_e, rho) >= r.n_e + 1
            assert F.f(r.n_star, rho) >= a and (r.n_star == 1 or F.f(r.n_star - 1, rho) < a)
    zaehl = {"strikt": 0, "monopol_strikt": 0, "gleichstand": 0}
    for rho in C.RASTER_RHO:
        for a in C.RASTER_A:
            r = F.naor(rho, a)
            zaehl["strikt"] += r.n_star < r.n_e
            zaehl["monopol_strikt"] += r.n_m < r.n_star
            zaehl["gleichstand"] += r.n_star_gross > r.n_star
    assert zaehl == {"strikt": 152, "monopol_strikt": 96, "gleichstand": 4}      # README (169 Zellen)


def test_wohlfahrt_ist_eingipflig_und_differenz_hat_das_vorzeichen_von_a_minus_f():
    for rho in RHOS:
        for a in AS:
            s = F.wohlfahrtsreihe(rho, a, nmax=C.NMAX)
            n_star = F.n_beste(rho, a)
            assert all(s[n + 1] > s[n] for n in range(1, n_star - 1))
            assert all(s[n + 1] <= s[n] for n in range(F.n_beste_gross(rho, a), C.NMAX))
            for n in range(0, 15):
                d = s[n + 1] - s[n]
                assert (d > 0) == (a > F.f(n, rho)) and (d < 0) == (a < F.f(n, rho))


def test_beste_schwelle_sinkt_mit_der_auslastung_und_steigt_mit_der_wartebereitschaft():
    for a in C.RASTER_A:
        reihe = [F.naor(rho, a).n_star for rho in C.RASTER_RHO]
        assert reihe == sorted(reihe, reverse=True), a
    for rho in C.RASTER_RHO:
        reihe = [F.naor(rho, a).n_star for a in C.RASTER_A]
        assert reihe == sorted(reihe), rho


def test_verlust_und_gewinn_definitionen():
    for rho, a in ((0.9, 9.5), (0.5, 3.5), (1.2, 9.5)):
        r = F.naor(rho, a)
        assert r.verlust == (r.s_star - r.s_e) / r.s_star and r.gewinn == (r.s_star - r.s_e) / r.s_e
        assert 0 < r.verlust < 1 and r.gewinn > r.verlust
    assert F.naor(0.5, 1.0).verlust is None                              # a = 1: Wohlfahrt null, der Verlust ist nicht definiert
    assert F.naor(0.5, 1.0).n_star == 1


def test_maut_wirkt_wie_obergrenze():
    a = Fr(19, 2)
    for n in range(1, 9):
        tief, hoch = a - n - 1, a - n
        for p in (tief + Fr(1, 1000), (tief + hoch) / 2, hoch):
            beitritt = [q for q in range(20) if a - p - (q + 1) >= 0]
            assert beitritt == list(range(n)), (n, p)                    # bei q = 0..n−1 Anwesenden: nach dem Beitritt höchstens n
        assert [q for q in range(20) if a - tief - (q + 1) >= 0] == list(range(n + 1))      # an der offenen Grenze wirkt die nächste Obergrenze
        assert [q for q in range(20) if a - (hoch + Fr(1, 1000)) - (q + 1) >= 0] == list(range(n - 1))


def test_marge_gesamtrechnung_gegen_gauss_maximum():
    for rho, a, k in ((Fr(1, 2), Fr(7, 2), Fr(3, 14)), (Fr(1, 2), Fr(7, 2), Fr(1, 5)), (Fr(1, 2), Fr(7, 2), Fr(1)), (Fr(9, 10), Fr(5, 2), Fr(1, 2)),
                      (Fr(3, 2), Fr(7, 2), Fr(2))):
        s = _gauss_reihe(rho, a, k, nmax=14)
        kleinste = next(n for n in range(1, 15) if s[n] == max(s[1:]))
        assert F.n_gesamt(rho, a, k) == kleinste, (rho, a, k)


def test_kritische_margen_sind_die_gleichstaende_zwischen_nachbarn():
    for rho, a in ((Fr(1, 2), Fr(7, 2)), (Fr(9, 10), Fr(19, 2)), (Fr(3, 2), Fr(11, 2))):
        r = F.naor(rho, a)
        k1, k2 = r.kritisch
        n_e = r.n_e
        s1 = _gauss_reihe(rho, a, k1, nmax=n_e + 2)
        assert s1[n_e - 1] == s1[n_e]
        s2 = _gauss_reihe(rho, a, k2, nmax=n_e + 2)
        assert s2[n_e] == s2[n_e + 1]
        assert F.n_gesamt(rho, a, k2 + Fr(1, 1000)) > n_e and F.n_gesamt(rho, a, k2) <= n_e
        assert F.n_gesamt(rho, a, 0) == r.n_star


def test_ohne_anzeige_gleichgewicht_aus_einer_suche_ueber_alle_beitrittsraten():
    for rho, a in ((0.9, 9.5), (0.5, 3.5), (1.2, 9.5), (0.5, 1.0), (3.0, 2.0)):
        x_e, wohl, w = F.ohne_anzeige(rho, a)
        gitter = [i / 20000 for i in range(20000)]
        # Gleichgewicht: höchste Beitrittsrate bis ρ, bei der der Nutzen a − 1/(1 − x) noch nicht negativ ist
        brauchbar = [x for x in gitter if x <= float(rho) and a - 1 / (1 - x) >= -1e-12]
        suche = max(brauchbar)
        assert float(x_e) == pytest.approx(suche, abs=1e-4), (rho, a)
        assert wohl >= 0


def test_simulation_einer_kasse_gegen_exakte_werte():
    """Band: die Wohlfahrt je Zeit liegt im Mittel von 10 Blöcken innerhalb von 4 Standardfehlern der exakten, der abgewiesene Anteil nah am exakten."""
    for rho, a, n in ((0.9, 9.5, 9), (0.9, 9.5, 4), (0.5, 3.5, 3), (1.2, 9.5, 3)):
        res = S.beitritt_auswertung(rho, a, n, 100000, 7001)
        exakt = float(F.wohlfahrt(rho, a, n))
        assert abs(res["wohlfahrt"] - exakt) <= 4 * res["se"] + 0.02 * abs(exakt), (rho, a, n, res, exakt)
        assert res["abgewiesen"] == pytest.approx(float(F.kette(F.q(rho)).abgewiesen[n]), abs=0.01)


def _referenz_beitritt(t, s, n):
    """Referenz ohne Warteschlangenobjekt: alle bisherigen Abgänge in einer Liste, Anwesende durch Zählen."""
    ende = []
    join, verweil = [], []
    letzte = 0.0
    for tk, sk in zip(t, s):
        anwesend = sum(1 for e in ende if e > tk)
        if anwesend >= n:
            join.append(False)
            verweil.append(0.0)
            continue
        start = max(tk, letzte)
        letzte = start + sk
        ende.append(letzte)
        join.append(True)
        verweil.append(letzte - tk)
    return join, verweil


def test_beitrittslauf_gleich_referenz_auf_zufallsinstanzen():
    rng = random.Random(5)
    for _ in range(40):
        m = rng.randint(1, 40)
        t = sorted(rng.uniform(0, 30) for _ in range(m))
        s = [rng.expovariate(1.0) for _ in range(m)]
        for n in (1, 2, 3, 6):
            j, w = S.beitritt_lauf(t, s, 5.0, n)
            jr, wr = _referenz_beitritt(t, s, n)
            assert list(j) == jr
            assert list(w) == pytest.approx(wr)


def test_bereuen_ist_anteil_mit_negativem_tatsaechlichem_nutzen():
    """`bereuen` = Anteil der Beigetretenen mit a − Verweilzeit < 0; neu aus denselben Ziehungen gerechnet."""
    import slp_rng as R
    import slp_zufall as Z
    rho, a, n, ank, seed = 0.9, 9.5, 9, 20000, 7001
    ia = R.exponential(R.schluessel(seed, C.SIM_SEED_ZWECK, Z.ZWECK_NAOR_ANKUNFT), ank)
    sz = R.exponential(R.schluessel(seed, C.SIM_SEED_ZWECK, Z.ZWECK_NAOR_BEDIENUNG), ank)
    t = np.cumsum(ia) / rho
    j, w = _referenz_beitritt(t.tolist(), sz.tolist(), n)
    k0 = int(C.SIM_EINSCHWING * ank)
    j, w = np.array(j)[k0:], np.array(w)[k0:]
    erwartet = float((a - w[j] < 0).mean())
    res = S.beitritt_auswertung(rho, a, n, ank, seed)
    assert res["bereuen"] == pytest.approx(erwartet, abs=1e-12)
    assert res["abgewiesen"] == pytest.approx(float(1 - j.mean()), abs=1e-12)


def test_raster_kennzahlen_gegen_neu_gerechneten_verlust():
    """Das Raster der App (`raster_kennzahlen`) gegen den Verlust aus der Gauß-Reihe, für die kleinen Zellen, in denen n* ≤ 12 gilt."""
    for rho in (0.5, 0.9, 1.5):
        for a in (1.5, 2.5, 3.5, 4.5, 6.5, 9.5):
            s = _gauss_reihe(F.q(rho), F.q(a))
            n_e = F.n_selbst(a)
            kleinste = next(n for n in range(1, NMAX_GAUSS + 1) if s[n] == max(s[1:]))
            verlust = (s[kleinste] - s[n_e]) / s[kleinste]
            assert F.naor(rho, a).verlust == verlust
    k = E.raster_kennzahlen()
    assert k["zellen_halb"] == len(C.RASTER_RHO) * len(C.RASTER_A_HALB)
