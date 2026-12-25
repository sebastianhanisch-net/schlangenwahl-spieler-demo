"""Jede Zahl der Befunde-Tabelle der README und die Kennzahlen stehen hier (DEMO-PLAYBOOK §4): aus denselben Auswertungsfunktionen wie in der App, nie aus einer Handrechnung im Test.

Reiter 1 ist exakt gerechnet (Brüche), die Zahlen gelten ohne Zufalls-Seed. Reiter 2 liest die eingefrorenen Tabellen (`slp_tab_whitt.json`, `slp_tab_exakt.json`);
eine neu gerechnete Zelle gleicht der Tabelle (tests/test_oracle_whitt.py). Alle Zahlen sind Modellrechnung mit erfundenen Parametern."""

import pytest

import slp_constants as C
import slp_evaluation as E
import slp_formeln as F
import slp_frozen as Fz
import slp_sim as S


def _p(x, st=2):
    return round(100 * float(x), st)


def test_k1_stosszeit():
    r = F.naor(0.9, 9.5)
    assert (r.n_e, r.n_star, r.n_m) == (9, 4, 2)
    assert _p(r.verlust, 2) == 18.46 and _p(r.verlust, 3) == 18.461
    assert _p(r.gewinn, 2) == 22.64
    assert (_p(r.abgewiesen_e), _p(r.abgewiesen_star)) == (5.95, 16.02)
    assert (round(float((r.maut - 1) / r.a), 2), round(float(r.maut / r.a), 2)) == (0.47, 0.58)      # Maut-Bereich von n* = 4 in R
    assert round(float(r.s_e), 3) == 4.395 and round(float(r.s_star), 3) == 5.390
    # README: die Kundschaft allein zahlt die Maut (mehr als a − n* − 1) auf jeden Beitritt
    durchsatz = 0.9 * (1 - float(r.abgewiesen_star))
    assert round(float(r.s_star) - float(r.maut - 1) * durchsatz, 2) == 1.99


def test_k2_k3_k4_weitere_praesets():
    ruhig = F.naor(0.5, 3.5)
    assert (ruhig.n_e, ruhig.n_star) == (3, 2) and _p(ruhig.verlust) == 3.08
    geduld = F.naor(0.5, 19.5)
    assert (geduld.n_e, geduld.n_star) == (19, 10) and _p(geduld.verlust, 4) == 0.0069
    assert _p(geduld.abgewiesen_star, 3) == 0.049
    ueberlast = F.naor(1.2, 9.5)
    assert (ueberlast.n_e, ueberlast.n_star) == (9, 3) and _p(ueberlast.verlust) == 46.57


def test_k5_raster():
    k = E.raster_kennzahlen()
    assert k["zellen_halb"] == 130 and k["ab_zehn"] == 73
    assert round(k["minimum_halb"], 2) == 0.0 and round(k["maximum_halb"], 1) == 98.4
    assert (k["rho_maximum"], k["a_maximum"]) == (5.0, 49.5)
    assert round(k["maximum_ganz"], 1) == 90.3 and (k["rho_ganz"], k["a_ganz"]) == (5.0, 4.0)
    assert _p(F.naor(0.5, 2.0).verlust) == 14.29 and F.naor(0.5, 2.0).n_star == 1      # ganzzahliges a: Gleichstand tritt bei
    assert len(C.RASTER_RHO) * len(C.RASTER_A) == 169


def test_k5_verlust_waechst_mit_der_auslastung_im_halbzahl_raster():
    """Median des Verlusts über die zehn halbzahligen a je Auslastung (Zahlen der README)."""
    import numpy as np
    med = {rho: float(np.median([float(F.naor(rho, a).verlust or 0) * 100 for a in C.RASTER_A_HALB])) for rho in C.RASTER_RHO}
    assert round(med[0.5], 2) == 0.03 and round(med[0.9], 2) == 14.28 and round(med[3.0], 2) == 81.72
    werte = [med[r] for r in C.RASTER_RHO]
    assert werte == sorted(werte)
    maxima = {rho: max(float(F.naor(rho, a).verlust or 0) * 100 for a in C.RASTER_A_HALB) for rho in C.RASTER_RHO}
    assert round(maxima[0.5], 1) == 3.1 and round(maxima[0.9], 1) == 18.5


def test_k6_ordnung_der_schwellen_ueber_das_raster():
    zellen = [(rho, a) for rho in C.RASTER_RHO for a in C.RASTER_A]
    assert len(zellen) == 169
    r = {z: F.naor(*z) for z in zellen}
    assert sum(x.n_m <= x.n_star <= x.n_e for x in r.values()) == 169
    assert sum(x.n_star < x.n_e for x in r.values()) == 152
    assert sum(x.n_m < x.n_star for x in r.values()) == 96
    assert sum(x.n_star_gross > x.n_star for x in r.values()) == 4


def test_k8_marge():
    r = F.naor(0.9, 9.5)
    k1, k2 = r.kritisch
    assert (round(float(k1), 2), round(float(k2), 2)) == (2.67, 3.36)
    hoch = F.naor(0.9, 9.5, 4.0)
    assert (hoch.n_tot, hoch.n_e, hoch.n_star) == (10, 9, 4)
    assert F.naor(0.9, 9.5, 3.0).n_tot == 9 and F.naor(0.9, 9.5, 2.0).n_tot < 9
    assert E.verdict_marge(hoch)[0] == "warning"


def test_k9_anzeige():
    r = F.naor(0.9, 9.5)
    x_e, wohl, w = r.ohne_anzeige
    assert (round(float(x_e), 3), float(wohl), float(w)) == (0.895, 0.0, 9.5)
    assert round(float(r.durchsatz_e), 3) == 0.846 and round(float(r.s_e), 3) == 4.395


def test_k10_beispiellauf_einer_kasse_mit_zufalls_seed_7001():
    frei = S.beitritt_auswertung(0.9, 9.5, 9, C.SIM_ANKUENFTE, 7001)
    cap = S.beitritt_auswertung(0.9, 9.5, 4, C.SIM_ANKUENFTE, 7001)
    assert frei["ankuenfte"] == 95000
    assert (round(frei["wohlfahrt"], 2), round(frei["se"], 2)) == (4.35, 0.03)
    assert (round(cap["wohlfahrt"], 2), round(cap["se"], 2)) == (5.37, 0.02)
    assert (round(100 * frei["bereuen"], 1), round(100 * cap["bereuen"], 1)) == (7.9, 0.4)
    assert (round(100 * frei["abgewiesen"], 1), round(100 * cap["abgewiesen"], 1)) == (6.1, 16.0)


def test_k11_gegenbeispiele_je_verteilung():
    je = {vt: [len(Fz.whitt_zelle(vt, rho)["gegenbeispiele"]) for rho in C.WHITT_RHO] for vt in C.WHITT_VERTEILUNGEN}
    for vt in ("exp", "fest", "ln2", "ln5", "h2_4", "h2_10", "zp11"):
        assert je[vt] == [0, 0, 0, 0], vt
    assert je["zp91"] == [3, 1, 0, 0]
    assert je["zp181"] == [24, 26, 7, 0]
    assert je["zp991"] == [16, 23, 16, 9]
    assert sum(sum(v) for v in je.values()) == 125
    assert sum(len(z["zustaende"]) for z in Fz.whitt()["zellen"]) == 3661
    assert len(Fz.whitt()["zellen"]) == 40


def test_k12_fehlgriff_im_rueckblick():
    def fehl(vt):
        return [round(100 * Fz.whitt_zelle(vt, rho)["fehlgriff"], 2) for rho in C.WHITT_RHO]
    assert fehl("exp") == [6.69, 18.35, 25.38, 31.14]
    assert fehl("fest") == [0.0, 0.0, 0.0, 0.0]
    assert fehl("zp991") == [16.34, 30.48, 35.71, 39.19]
    for vt in C.WHITT_VERTEILUNGEN:                                                  # steigt mit der Auslastung
        werte = fehl(vt)
        assert werte == sorted(werte)
    for rho in C.WHITT_RHO:                                                          # Zweipunkt mit Gegenbeispielen liegt über der exponentiellen
        assert Fz.whitt_zelle("zp991", rho)["fehlgriff"] > Fz.whitt_zelle("exp", rho)["fehlgriff"]


def test_k13_umkehrregel():
    def aend(vt, rho):
        z = Fz.whitt_zelle(vt, rho)
        u = z["umkehr"]
        return round(100 * u["unterschied"] / u["jsq"], 2), round(100 * u["unterschied_se"] / u["jsq"], 2)
    assert aend("zp91", 0.5) == (-0.5, 0.05)
    assert aend("zp181", 0.5) == (-1.27, 0.07)
    assert aend("zp991", 0.5) == (-2.99, 0.07)
    assert aend("zp991", 0.95)[0] == 0.0
    assert aend("zp991", 0.8)[0] == -1.14                                              # bei höherer Auslastung kleiner
    alle = [(vt, rho) for vt in ("zp91", "zp181", "zp991") for rho in C.WHITT_RHO if Fz.whitt_zelle(vt, rho)["umkehr"]]
    assert len(alle) == 9
    assert min(aend(vt, rho)[0] for vt, rho in alle) == -2.99


def test_k14_exakte_kette_gegen_simulation():
    innen = alle = 0
    for z in Fz.exakt()["zellen"]:
        vt = {1.0: "exp", 4.0: "h2_4", 10.0: "h2_10"}[z["cv2"]]
        i, n = E.zaehlung_exakt(E.vergleich_exakt(Fz.whitt_zelle(vt, z["rho"]), z))
        innen, alle = innen + i, alle + n
    assert (innen, alle) == (362, 385)
    assert len(Fz.exakt()["zellen"]) == 9
    kleinste = {(z["rho"], z["cv2"]): z["kleinste"][0] for z in Fz.exakt()["zellen"]}
    assert all(abs(kleinste[(rho, 1.0)] - 1.0) < 1e-9 for rho in (0.5, 0.8, 0.9))        # exponentiell: kleinste Differenz genau 1
    assert round(kleinste[(0.9, 10.0)], 2) == 2.21 and round(kleinste[(0.9, 4.0)], 2) == 1.65
    assert max(z["rand"] for z in Fz.exakt()["zellen"]) < 3e-3


def test_k15_zweipunkt_zahlen_der_vier_faelle():
    import slp_zufall as Z
    assert [round(Z.cv2_von(n), 2) for n in C.ZWEIPUNKT] == [2.25, 7.29, 15.39, 8.82]
    assert [round(Z.zweipunkt_lang(*C.VERTEILUNGEN[n][2]), 2) for n in C.ZWEIPUNKT] == [5.5, 9.1, 18.1, 9.91]
    assert [C.VERTEILUNGEN[n][2][0] for n in C.ZWEIPUNKT] == [0.1, 0.1, 0.05, 0.1]      # Wahrscheinlichkeit der langen Bedienzeit


@pytest.mark.parametrize("vt,rho", [(vt, rho) for vt in C.WHITT_VERTEILUNGEN for rho in C.WHITT_RHO])
def test_jede_zelle_hat_genug_zustaende_und_laeufe(vt, rho):
    z = Fz.whitt_zelle(vt, rho)
    assert (z["laeufe"], z["ankuenfte"]) == (C.WHITT_LAEUFE, C.WHITT_ANKUENFTE)
    assert len(z["zustaende"]) >= 6
    assert all(n >= C.WHITT_MIN_BEOB for _a, _b, n, _m, _se in z["zustaende"])


def test_k16_anzeige_ueber_ein_raster():
    """Sichtbare gegen verborgene Länge: ρ = 0,5 / 0,8 / 0,9 / 1 / 1,2 / 1,5 / 2 und a = 4,5 / 9,5 / 19,5 (21 Zellen)."""
    kundschaft_besser = hoeher = niedriger = gleich = 0
    for rho in (0.5, 0.8, 0.9, 1.0, 1.2, 1.5, 2.0):
        for a in (4.5, 9.5, 19.5):
            r = F.naor(rho, a)
            x_e, wohl_ohne, _ = r.ohne_anzeige
            kundschaft_besser += r.s_e >= wohl_ohne
            d = r.durchsatz_e - x_e
            hoeher += d > 0
            niedriger += d < 0
            gleich += d == 0
            if x_e < r.rho:                                           # ohne Anzeige jeder gerade indifferent: Kundenwohlfahrt genau 0
                assert wohl_ohne == 0
    assert (kundschaft_besser, hoeher, niedriger, gleich) == (21, 12, 9, 0)


def test_k17_kritische_margen_je_zelle():
    erwartet = {(0.5, 4.5): (0.36, 0.79), (0.5, 9.5): (0.68, 0.89), (0.5, 19.5): (0.85, 0.95), (0.9, 4.5): (1.01, 1.92), (0.9, 9.5): (2.67, 3.36),
                (0.9, 19.5): (4.75, 5.2), (0.95, 4.5): (1.11, 2.12), (0.95, 9.5): (3.16, 4.0), (0.95, 19.5): (6.35, 7.01)}
    for (rho, a), (k1, k2) in erwartet.items():
        r = F.naor(rho, a)
        assert (round(float(r.kritisch[0]), 2), round(float(r.kritisch[1]), 2)) == (k1, k2), (rho, a)
        assert F.naor(rho, a, float(r.kritisch[1]) + 0.01).n_tot > r.n_e                # darüber will die Filiale mehr Anwesende als die Kundschaft


def test_k18_weitere_beispielzelle():
    r = F.naor(0.95, 19.5)
    assert (r.n_e, r.n_star, r.n_m) == (19, 6, 4)
    assert _p(r.verlust, 1) == 24.6 and (_p(r.abgewiesen_e, 1), _p(r.abgewiesen_star, 1)) == (2.9, 12.2)


def test_k19_simulation_liegt_im_vergleich_mit_der_exakten_kette_eher_etwas_darunter():
    """README (Grenzen): das mittlere z der 385 Vergleiche ist leicht negativ; die Ursache ist nicht untersucht, die Zustände sind nicht unabhängig."""
    alle, je_zelle = [], []
    for zelle in Fz.exakt()["zellen"]:
        vt = {1.0: "exp", 4.0: "h2_4", 10.0: "h2_10"}[zelle["cv2"]]
        z = [x[5] for x in E.vergleich_exakt(Fz.whitt_zelle(vt, zelle["rho"]), zelle)]
        alle += z
        je_zelle.append(sum(z) / len(z))
    assert len(alle) == 385
    assert -0.4 < sum(alle) / len(alle) < -0.1
    assert all(-0.6 < m < 0.05 for m in je_zelle)


def test_k20_gegenbeispielzahl_haengt_an_der_schwelle_und_das_verhaeltnis_ordnet_sie_nicht():
    """Nach der Aussagenprüfung: 125 Zustände mit z < −3, 210 mit negativer Mitte; je Auslastung ist die Zahl der Gegenbeispiele nicht monoton im Verhältnis."""
    negativ = ueber = 0
    for vt in C.WHITT_VERTEILUNGEN:
        for rho in C.WHITT_RHO:
            for a, _b, n, m, se in Fz.whitt_zelle(vt, rho)["zustaende"]:
                if a >= 1 and m < 0 and n >= C.WHITT_MIN_BEOB:
                    negativ += 1
                    ueber += m / se < C.WHITT_Z_GRENZE
    assert (negativ, ueber, negativ - ueber) == (210, 125, 85)
    je = {vt: [len(Fz.whitt_zelle(vt, rho)["gegenbeispiele"]) for rho in C.WHITT_RHO] for vt in ("zp11", "zp91", "zp181", "zp991")}
    assert [je[vt][0] for vt in ("zp91", "zp181", "zp991")] == [3, 24, 16]               # ρ = 0,5: Verhältnis 91 < 181 < 991, Zahl nicht monoton
    assert [je[vt][3] for vt in ("zp91", "zp181", "zp991")] == [0, 0, 9]
    assert sum(1 for v in je.values() if sum(v) > 0) == 3                                  # „drei Fälle mit Gegenbeispielen“


def test_k21_fehlgriff_spannweite_ohne_feste_dauer():
    werte = [100 * Fz.whitt_zelle(vt, rho)["fehlgriff"] for vt in C.WHITT_VERTEILUNGEN if vt != "fest" for rho in C.WHITT_RHO]
    assert (round(min(werte), 2), round(max(werte), 2)) == (6.69, 39.19)
    assert (round(min(werte)), round(max(werte))) == (7, 39)                              # „7 bis 39 %“ in der Einleitung


def test_k22_schwelle_der_kundschaft_mindestens_so_weit_meist_weiter_und_verlust_bei_gleichem_abstand():
    """Einleitung: n* ≤ n_e überall, n* < n_e in 152 von 169 Zellen; bei gleichem Abstand n_e − n* = 5 reicht der Verlust von 0 bis 84 %."""
    zellen = {(rho, a): F.naor(rho, a) for rho in C.RASTER_RHO for a in C.RASTER_A}
    assert all(x.n_star <= x.n_e for x in zellen.values())
    gleich = [z for z, x in zellen.items() if x.n_star == x.n_e]
    assert len(gleich) == 17 and 169 - len(gleich) == 152
    assert any(a == 1.5 for _rho, a in gleich)
    verluste = [100 * float(x.verlust or 0) for x in zellen.values() if x.n_e - x.n_star == 5]
    assert len(verluste) >= 2 and round(min(verluste), 1) == 0.0 and round(max(verluste)) == 84


def test_k23_marge_obergrenze_bleibt_bis_k2_besser_in_der_stosszeit():
    """Einleitung: erst ab k₂ = 3,36 will die Filiale mehr Anwesende als n_e; darunter nie mehr als n_e."""
    n_e = F.naor(0.9, 9.5).n_e
    k2 = float(F.naor(0.9, 9.5).kritisch[1])
    assert round(k2, 2) == 3.36
    assert all(F.naor(0.9, 9.5, k / 100).n_tot <= n_e for k in range(0, 336, 5))
    assert F.naor(0.9, 9.5, k2 - 0.01).n_tot == n_e and F.naor(0.9, 9.5, k2 + 0.01).n_tot == n_e + 1


def test_k25_einleitung_nennt_die_eingeschraenkten_formen():
    import slp_texts as T
    assert "mindestens so weit an, auf dem Raster meist weiter (152 von 169 Zellen)" in T.EINLEITUNG
    assert "von 0 bis 84 %" in T.EINLEITUNG and "3,36-Fachen" in T.EINLEITUNG and "7 bis 39 %" in T.EINLEITUNG
    assert "kehrt sich die Richtung um" not in T.EINLEITUNG and "nicht am Abstand" not in T.EINLEITUNG
    assert "und $a>1$" in T.FORMEL_TAB and "Hassin/Haviv" in T.GRENZEN


def test_k24_strikt_genau_dann_wenn_f_ab_und_a_groesser_eins():
    """Formelblock: n* < n_e ⇔ f(n_e − 1) ≥ a und a > 1; bei a = 1 ist n* = n_e = 1 (obwohl f(0) = 1 ≥ a)."""
    for rho in C.RASTER_RHO:
        for a in C.RASTER_A:
            r = F.naor(rho, a)
            assert (r.n_star < r.n_e) == (F.f(r.n_e - 1, rho) >= F.q(a) and a > 1), (rho, a)
        eins = F.naor(rho, 1.0)
        assert (eins.n_e, eins.n_star) == (1, 1) and F.f(0, rho) >= 1
