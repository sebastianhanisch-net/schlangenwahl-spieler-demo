"""Randfälle: Reglergrenzen, Gleichstände, Annahme a ≥ 1, ρ = 1, Rundung der Reglerwerte, Abbildungen an den Rändern, Zustand der eingefrorenen Tabellen."""

from fractions import Fraction as Fr

import pytest

import slp_constants as C
import slp_evaluation as E
import slp_formeln as F
import slp_frozen as Fz
import slp_kette as K
import slp_visualization as V


def test_wartebereitschaft_unter_eins_ist_verboten():
    assert F.annahme_erfuellt(1.0) and not F.annahme_erfuellt(0.99)
    with pytest.raises(ValueError):
        F.naor(0.5, 0.5)
    assert F.n_selbst(0.5) == 0 and C.A_MIN == 1.0


def test_wartebereitschaft_genau_eins():
    r = F.naor(0.5, 1.0)
    assert (r.n_e, r.n_star) == (1, 1) and r.s_e == 0 and r.verlust is None and r.gewinn is None
    assert r.maut == 0
    assert "fallen" in E.verdict_schwellen(r)[1]


def test_rho_gleich_eins_gleichverteilung_der_kette():
    kt = F.kette(Fr(1))
    assert [kt.abgewiesen[n] for n in (1, 2, 5)] == [Fr(1, 2), Fr(1, 3), Fr(1, 6)]
    assert kt.laenge[4] == Fr(2)
    r = F.naor(1.0, 9.5)
    assert r.n_e == 9 and 1 <= r.n_star <= 9


def test_reglerwerte_werden_zu_genauen_bruechen():
    schritte = [round(C.RHO_MIN + i * C.RHO_SCHRITT, 2) for i in range(int(round((C.RHO_MAX - C.RHO_MIN) / C.RHO_SCHRITT)) + 1)]
    assert len(schritte) == 59
    for x in schritte:
        assert F.q(x) == Fr(str(x))
    for x in [C.A_MIN + i * C.A_SCHRITT for i in range(98)]:
        assert F.q(x) == Fr(str(x))
    assert F.q(0.1 + 0.2) == Fr(3, 10)


def test_kleinster_und_groesster_regler_an_allen_ecken():
    for rho in (C.RHO_MIN, C.RHO_MAX):
        for a in (C.A_MIN, C.A_MAX):
            for k in (C.K_MIN, C.K_MAX):
                r = F.naor(rho, a, k)
                assert 1 <= r.n_star <= r.n_e <= C.NMAX and r.n_tot >= 1
                for n_c in (1, r.n_star, r.n_e, C.N_FREI_MAX):
                    assert E.verdict_obergrenze(r, n_c)[1]
                E.verdict_marge(r), E.verdict_anzeige(r), E.verdict_schwellen(r)
                for fig in (V.wohlfahrt(r, min(r.n_e, 4)), V.anzeige(r), V.verlust_raster(r)):
                    assert fig.data
                ks = [0.0, C.K_MAX]
                assert V.marge(r, ks, F.gesamt_schwellen_kurve(rho, a, ks)).data
                if r.n_e > 1:
                    assert V.abweisung(r, 1).data


def test_obergrenze_ueber_der_schwelle_der_kundschaft_aendert_nichts():
    r = F.naor(0.9, 9.5)
    assert V.wohlfahrt(r, 30).data
    assert "wirkt nicht" in E.verdict_obergrenze(r, 50)[1]


def test_abbildungen_haben_feste_achsen():
    r = F.naor(0.9, 9.5)
    for fig in (V.wohlfahrt(r, 4), V.abweisung(r, 4), V.anzeige(r), V.verlust_raster(r), V.whitt(Fz.whitt_zelle("zp991", 0.5)), V.marge(r, [0, 1], [4, 5])):
        assert fig.layout.xaxis.fixedrange is True and fig.layout.yaxis.fixedrange is True


def test_marke_fuer_gewaehltes_raster_nur_wenn_im_raster():
    im = V.verlust_raster(F.naor(0.9, 9.5))
    ausser = V.verlust_raster(F.naor(0.85, 9.0))
    assert len(im.data) == 2 and len(ausser.data) == 1


def test_whitt_abbildung_markiert_nur_gegenbeispiele_mit_kreuz():
    assert len(V.whitt(Fz.whitt_zelle("exp", 0.5)).data) == 1
    fig = V.whitt(Fz.whitt_zelle("zp181", 0.5))
    assert len(fig.data) == 2 and len(fig.data[1].x) == 24


def test_gleichstand_zellen_im_raster_nennen_die_kleinste_schwelle():
    zellen = [(rho, a) for rho in C.RASTER_RHO for a in C.RASTER_A if F.gleichstand(rho, a)]
    assert len(zellen) == 4
    for rho, a in zellen:
        r = F.naor(rho, a)
        assert F.wohlfahrt(rho, a, r.n_star) == F.wohlfahrt(rho, a, r.n_star + 1)
        assert F.f(r.n_star, rho) == F.q(a)


def test_tabellen_sind_vollstaendig_und_wohlgeformt():
    w = Fz.whitt()
    assert {(z["vt"], z["rho"]) for z in w["zellen"]} == {(vt, rho) for vt in C.WHITT_VERTEILUNGEN for rho in C.WHITT_RHO}
    for z in w["zellen"]:
        for a, b, n, m, se in z["zustaende"]:
            assert 0 <= a < b <= C.WHITT_CAP and se > 0 and n >= C.WHITT_MIN_BEOB
    assert {(z["rho"], z["cv2"]) for z in Fz.exakt()["zellen"]} == set(C.EXAKT_FAELLE)
    assert Fz.whitt_zelle("exp", 0.7) is None and Fz.exakt_zelle(0.5, 3.0) is None
    assert [z["rho"] for z in Fz.zellen_zu_rho(0.5)] == [0.5] * len(C.WHITT_VERTEILUNGEN)


def test_aufzaehlung_nicht_aufloesbar_wird_erkannt():
    s = K.aufzaehlung(0.1, 49.5)["S"]
    klein, _ = K.beste_schwellen(s)
    assert not K.aufloesbar(s, klein, False)
    s = K.aufzaehlung(0.9, 9.5)["S"]
    assert K.aufloesbar(s, K.beste_schwellen(s)[0], False)


def test_whitt_uebersicht_zeilen():
    zeilen = E.whitt_uebersicht(0.5)
    assert [z["Verteilung"] for z in zeilen] == [C.VERTEILUNG_NAMEN[v] for v in C.WHITT_VERTEILUNGEN]
    assert zeilen[0]["cv²"] == 1.0 and zeilen[1]["cv²"] == 0.0
    assert sum(z["Gegenbeispiele"] for z in zeilen) == 3 + 24 + 16
    assert [z["Umkehr (% der Wartezeit)"] for z in zeilen if z["Gegenbeispiele"]] == [-0.5, -1.27, -2.99]
