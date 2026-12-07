"""Orakel für Reiter 2 (zwei Kassen, Wahl nach Köpfen, gegenfaktische Wartezeit).

Gegenstücke zur Zeit-Simulation `slp_sim.zwei_spuren`:
1. eine Referenz mit Listen statt Warteschlangen (exakte Gleichheit der Zählungen auf Zufallsinstanzen),
2. die exakte Kette mit zwei Phasen (`slp_exakt`, dünnbesetztes lineares System): bei exponentieller Bedienzeit ist die Differenz genau n_lang − n_kurz,
   bei hyperexponentieller gegen eine frische Simulation als Band,
3. die eingefrorene Tabelle gegen eine neu gerechnete Zelle (gleiche Zufalls-Seeds, gleiche Zahlen),
4. Eigenschaften: Differenz bei leerer kurzer Schlange nie negativ, feste Dauer ohne Gegenbeispiel."""

import random

import numpy as np
import pytest

import slp_constants as C
import slp_evaluation as E
import slp_exakt as X
import slp_frozen as Fz
import slp_sim as S


def _referenz(t, s, u, cap, einschwing):
    """Zwei Kassen mit Listen der Abgangszeiten; Zustände durch Zählen; Wartezeit = Zeit bis zum Bedienbeginn."""
    abgang = [[], []]
    frei = [0.0, 0.0]
    cnt, summe, quad = {}, {}, {}
    n_diff = fehl = 0
    wartesumme = 0.0
    gezaehlt = 0
    for k, tk in enumerate(t):
        n = [sum(1 for e in abgang[i] if e > tk) for i in (0, 1)]
        w = [max(0.0, frei[i] - tk) for i in (0, 1)]
        if k >= einschwing and n[0] != n[1]:
            kurz, lang = (0, 1) if n[0] < n[1] else (1, 0)
            d = w[lang] - w[kurz]
            n_diff += 1
            fehl += w[kurz] > w[lang]
            if n[lang] <= cap:
                key = (n[kurz], n[lang])
                cnt[key] = cnt.get(key, 0) + 1
                summe[key] = summe.get(key, 0.0) + d
                quad[key] = quad.get(key, 0.0) + d * d
        wahl = 0 if n[0] < n[1] else 1 if n[0] > n[1] else (0 if u[k] < 0.5 else 1)
        if k >= einschwing:
            wartesumme += w[wahl]
            gezaehlt += 1
        start = max(tk, frei[wahl])
        frei[wahl] = start + s[k]
        abgang[wahl].append(frei[wahl])
    return cnt, summe, quad, n_diff, fehl, wartesumme, gezaehlt


def test_zwei_spuren_gleich_referenz_auf_zufallsinstanzen():
    rng = random.Random(11)
    for _ in range(40):
        m = rng.randint(5, 60)
        t = sorted(rng.uniform(0, 25) for _ in range(m))
        s = [rng.expovariate(1.0) * rng.choice((0.2, 1.0, 3.0)) for _ in range(m)]
        u = [rng.random() for _ in range(m)]
        ein = rng.randint(0, 3)
        res = S.zwei_spuren(t, s, u, ein, cap=6)
        cnt, summe, quad, n_diff, fehl, wartesumme, gezaehlt = _referenz(t, s, u, 6, ein)
        assert res["n_diff"] == n_diff and res["fehlgriffe"] == fehl and res["gezaehlt"] == gezaehlt
        assert res["wartesumme"] == pytest.approx(wartesumme)
        assert res["cnt"].sum() == sum(cnt.values())
        for (a, b), c in cnt.items():
            assert res["cnt"][a][b] == c
            assert res["summe"][a][b] == pytest.approx(summe[(a, b)])
            assert res["quadrate"][a][b] == pytest.approx(quad[(a, b)])


def test_exponentielle_bedienzeit_differenz_ist_exakt_die_zahl_der_koepfe():
    z = X.zelle_exakt(0.5, 1.0, 25)
    zeilen = X.zustands_tabelle(z, a_max=10, b_max=14)
    assert len(zeilen) > 30
    for a, b, p, d in zeilen:
        assert d == pytest.approx(b - a, abs=1e-9), (a, b)
    assert z["rand"] < 1e-6


def test_exakte_kette_ist_normiert_und_liegt_in_den_tabellen():
    for zelle in Fz.exakt()["zellen"]:
        assert sum(p for _a, _b, p, _d in zelle["zustaende"]) <= 1.0 + 1e-9
        assert zelle["rand"] < 3e-3
        assert zelle["nmax"] == C.EXAKT_FAELLE[(zelle["rho"], zelle["cv2"])]


def test_hyperexponentielle_kette_gegen_frische_simulation_als_band():
    exakt = X.zelle_exakt(0.5, 4.0, 40)
    sim = S.whitt_zelle("h2_4", 0.5, laeufe=6, ankuenfte=250000, einschwing=10000, seed0=5100)
    zeilen = []
    for a, b, _n, m, se in sim["zustaende"]:
        if exakt["p"][a, b] > 1e-8:
            zeilen.append((m - exakt["diff"][a, b]) / se)
    assert len(zeilen) >= 15
    innen = sum(abs(x) <= 3.0 for x in zeilen)
    assert innen >= 0.8 * len(zeilen), zeilen
    assert max(abs(x) for x in zeilen) < 6.0       # nur sechs Läufe: der Standardfehler ist grob (t-Verteilung mit 5 Freiheitsgraden)
    # und die Streuung der Bedienzeit zeigt sich: bei kleiner Anwesenden-Zahl liegt die Differenz über n_lang − n_kurz
    assert exakt["diff"][0, 3] > 3.0


def test_eingefrorene_zelle_laesst_sich_neu_rechnen():
    """Dieselben Zufalls-Seeds ergeben dieselben Zählungen (Zahlen auf 1e-9 relativ; auf anderen Plattformen können letzte Stellen der Logarithmen abweichen)."""
    alt = Fz.whitt_zelle("exp", 0.5)
    neu = S.whitt_zelle("exp", 0.5, laeufe=alt["laeufe"], ankuenfte=alt["ankuenfte"])
    assert [z[:3] for z in neu["zustaende"]] == [z[:3] for z in alt["zustaende"]]
    assert neu["n_diff"] == alt["n_diff"]
    for z_neu, z_alt in zip(neu["zustaende"], alt["zustaende"]):
        assert z_neu[3] == pytest.approx(z_alt[3], rel=1e-9)
        assert z_neu[4] == pytest.approx(z_alt[4], rel=1e-9)
    assert neu["fehlgriff"] == pytest.approx(alt["fehlgriff"], rel=1e-9)


def test_exakte_kette_neu_gerechnet_gleich_tabelle():
    alt = Fz.exakt_zelle(0.5, 4.0)
    neu = X.zelle_exakt(0.5, 4.0, alt["nmax"])
    assert neu["rand"] == pytest.approx(alt["rand"], rel=1e-6)
    zeilen = {(a, b): d for a, b, _p, d in X.zustands_tabelle(neu, a_max=alt["nmax"], b_max=alt["nmax"])}
    for a, b, _p, d in alt["zustaende"]:
        assert zeilen[(a, b)] == pytest.approx(d, rel=1e-7)


def test_bei_leerer_kurzer_schlange_ist_die_differenz_nie_negativ():
    for zelle in Fz.whitt()["zellen"]:
        for a, _b, _n, m, _se in zelle["zustaende"]:
            if a == 0:
                assert m > 0, (zelle["vt"], zelle["rho"])


def test_feste_dauer_hat_keinen_fehlgriff_im_rueckblick_und_kein_gegenbeispiel():
    """Bei fester Bedienzeit 1 ist die Wartezeit eine Funktion der Köpfe (bei gleichen Köpfen gleich lang): die kürzere Schlange ist nie die langsamere."""
    for rho in C.WHITT_RHO:
        z = Fz.whitt_zelle("fest", rho)
        assert z["fehlgriff"] == 0.0 and not z["gegenbeispiele"]
        assert min(m for _a, _b, _n, m, _se in z["zustaende"]) > 0


def test_gegenbeispiel_ist_mittlere_differenz_unter_null_und_z_unter_minus_drei():
    for zelle in Fz.whitt()["zellen"]:
        erwartet = [[a, b] for a, b, n, m, se in zelle["zustaende"] if a >= 1 and m < 0 and m / se < C.WHITT_Z_GRENZE and n >= C.WHITT_MIN_BEOB]
        assert [g[:2] for g in zelle["gegenbeispiele"]] == erwartet
        assert all(n >= C.WHITT_MIN_BEOB for _a, _b, n, _m, _se in zelle["zustaende"])


def test_umkehr_gewinn_nur_fuer_zellen_mit_gegenbeispielen_und_paarweise_gerechnet():
    for zelle in Fz.whitt()["zellen"]:
        assert (zelle["umkehr"] is not None) == bool(zelle["gegenbeispiele"])
    z = Fz.whitt_zelle("zp91", 0.5)
    menge = [(g[0], g[1]) for g in z["gegenbeispiele"]]
    neu = S.umkehr_gewinn("zp91", 0.5, menge, laeufe=2, ankuenfte=100000, einschwing=5000)
    assert neu["laeufe"] == 2 and 0 < neu["umgekehrt"] < 0.2
    assert abs(neu["unterschied"]) < 0.5 * neu["jsq"]
    # mit leerer Menge ändert die Umkehr nichts: gleiche Zufallszahlen, gleicher Lauf
    leer = S.umkehr_gewinn("zp91", 0.5, [], laeufe=2, ankuenfte=50000, einschwing=2000)
    assert leer["unterschied"] == 0.0 and leer["umgekehrt"] == 0.0


def test_gesamtzaehlung_exakt_gegen_simulation_wie_in_der_readme():
    innen = alle = 0
    for zelle in Fz.exakt()["zellen"]:
        vt = {1.0: "exp", 4.0: "h2_4", 10.0: "h2_10"}[zelle["cv2"]]
        zeilen = E.vergleich_exakt(Fz.whitt_zelle(vt, zelle["rho"]), zelle)
        i, n = E.zaehlung_exakt(zeilen)
        assert i >= 0.7 * n, (vt, zelle["rho"], i, n)
        assert max(abs(x[5]) for x in zeilen) < 4.5
        innen, alle = innen + i, alle + n
    assert (innen, alle) == (362, 385)
    assert np.isclose(innen / alle, 0.9403, atol=1e-4)
