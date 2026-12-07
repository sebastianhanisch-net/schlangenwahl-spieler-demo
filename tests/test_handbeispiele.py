"""Handbeispiele (H1 bis H5): von Hand gerechnete Zahlen als Tests (DEMO-PLAYBOOK §1b).

Die Handwerte stehen im Plan; die Rechnung der Handwerte läuft hier über die Gauß-Lösung der globalen Bilanzgleichungen in Brüchen (`slp_kette.stationaer_bruch`),
nicht über die Formel der Demo. Die Formel (`slp_formeln`) und die Zeit-Simulation (`slp_sim.zwei_spuren`) werden gegen diese Handwerte gehalten.
H6 des Plans (Ankunftszeit, zwei Kunden) gehört zum zurückgestellten dritten Reiter und ist nicht Teil dieser Demo."""

from fractions import Fraction as Fr

import pytest

import slp_evaluation as E
import slp_formeln as F
import slp_kette as K
import slp_sim as S

RHO, A = Fr(1, 2), Fr(7, 2)       # H1: ρ = 1/2, a = R·μ/C = 7/2 (μ = C = 1)


def _s(n, lam, a):
    return K.wohlfahrt_bruch(n, lam, a)


def test_h1_ketten_von_hand():
    assert K.stationaer_bruch(2, RHO) == [Fr(4, 7), Fr(2, 7), Fr(1, 7)]
    assert K.stationaer_bruch(3, RHO) == [Fr(8, 15), Fr(4, 15), Fr(2, 15), Fr(1, 15)]
    assert K.stationaer_bruch(1, RHO) == [Fr(2, 3), Fr(1, 3)]


def test_h1_wohlfahrt_je_schwelle():
    assert _s(1, RHO, A) == Fr(5, 6)
    assert _s(2, RHO, A) == Fr(13, 14)
    assert _s(3, RHO, A) == Fr(9, 10)
    for n, wert in ((1, Fr(5, 6)), (2, Fr(13, 14)), (3, Fr(9, 10))):    # dieselben Zahlen aus der Formel der Demo
        assert F.wohlfahrt(RHO, A, n) == wert


def test_h1_schwellen_verlust_abweisung_monopolist():
    r = F.naor(RHO, A)
    assert (r.n_e, r.n_star, r.n_m) == (3, 2, 1)
    assert r.verlust == Fr(2, 65)                                       # (S(2) − S(3)) / S(2) = 3,08 %
    assert (r.abgewiesen_e, r.abgewiesen_star) == (Fr(1, 15), Fr(1, 7))
    assert (r.durchsatz_e, r.durchsatz_star) == (Fr(7, 15), Fr(3, 7))
    assert r.maut == Fr(3, 2)                                           # höchste Maut, die n* = 2 noch zulässt: a − n*
    nutzen = [A - (q + 1) for q in range(4)]                            # Nutzen einer Ankunft, die q Anwesende sieht
    assert nutzen == [Fr(5, 2), Fr(3, 2), Fr(1, 2), Fr(-1, 2)]
    assert [A - r.maut - (q + 1) for q in range(4)] == [1, 0, -1, -2]  # mit der Maut: Gleichstand bei q = 1 (tritt bei), q = 2 nicht mehr
    # Einnahme des Monopolisten je Zeit = Durchsatz · höchste Maut (a − n): n = 1 ist am größten, also n_m = 1 ≤ n* = 2 ≤ n_e = 3
    einnahme = {n: F.kette(RHO).durchsatz[n] * (A - n) for n in (1, 2, 3)}
    assert einnahme == {1: Fr(1, 3) * Fr(5, 2), 2: Fr(3, 7) * Fr(3, 2), 3: Fr(7, 15) * Fr(1, 2)}
    assert max(einnahme, key=einnahme.get) == 1


def test_h2_schwellenformel_und_gleichstand():
    assert [F.f(n, RHO) for n in range(4)] == [1, Fr(5, 2), Fr(17, 4), Fr(49, 8)]
    for n in range(6):                                                  # S(n+1) − S(n) hat das Vorzeichen von a − f(n)
        d = _s(n + 1, RHO, A) - _s(n, RHO, A)
        assert (d > 0) == (A > F.f(n, RHO)) and (d == 0) == (A == F.f(n, RHO))
    assert F.naor(RHO, Fr(5, 2)).n_star == 1 and F.naor(RHO, Fr(5, 2)).n_star_gross == 2     # Gleichstand a = f(1): S(1) = S(2)
    assert _s(1, RHO, Fr(5, 2)) == _s(2, RHO, Fr(5, 2))
    assert F.gleichstand(RHO, Fr(5, 2)) and not F.gleichstand(RHO, A)
    s = F.naor(Fr(1, 10), Fr(5, 2))                                     # kleine Auslastung: n* = n_e = 2
    assert (s.n_e, s.n_star) == (2, 2)


def test_h2_je_kunde_statt_je_zeit_waere_ein_anderes_ziel():
    """Maximiert man den mittleren Nutzen je Kunde statt die Wohlfahrt je Zeit, gäbe es immer die kleinste Schwelle: die mittlere Verweilzeit steigt mit n."""
    wn = {}
    for n in (1, 2, 3):
        p = K.stationaer_bruch(n, RHO)
        laenge = sum(i * pi for i, pi in enumerate(p))
        wn[n] = laenge / (RHO * (1 - p[-1]))
    assert wn == {1: Fr(1), 2: Fr(4, 3), 3: Fr(11, 7)}


def test_h3_marge_gleichstand_und_kritische_marge():
    m = Fr(3, 4)                                                        # Marge je Bedienung in Einheiten von C/μ, also k = m/a = 3/14
    k = m / A
    tot = {n: _s(n, RHO, A + m) for n in (1, 2, 3, 4)}
    assert tot[2] == Fr(5, 4) and tot[3] == Fr(5, 4) and tot[2] > tot[1] and tot[4] < tot[3]
    r = F.naor(RHO, A, k)
    assert r.n_tot == 2 and F.n_gesamt(RHO, A, k) == 2                  # kleinste der beiden gleich guten Schwellen
    assert F.n_gesamt(RHO, A, k + Fr(1, 100)) == 3
    k1, k2 = r.kritisch
    assert k1 * A == m == F.f(2, RHO) - A                               # k_1·a = f(n_e − 1) − a
    assert k1 == k
    assert k2 == (F.f(3, RHO) - A) / A


def test_h4_verborgene_laenge():
    a4 = Fr(19, 2)
    x_e, kundenwohlfahrt, w = F.ohne_anzeige(Fr(9, 10), a4)
    assert x_e == Fr(17, 19) and x_e < Fr(9, 10)
    assert w == a4 and kundenwohlfahrt == 0                             # jeder ist gerade indifferent
    s9 = float(K.wohlfahrt_bruch(9, Fr(9, 10), a4))                     # sichtbare Länge: positive Wohlfahrt
    assert s9 == pytest.approx(4.3948, abs=5e-4)
    assert float(F.naor(Fr(9, 10), a4).s_e) == pytest.approx(s9, abs=1e-12)
    text = E.verdict_anzeige(F.naor(Fr(9, 10), a4))[1]
    assert "höher" in text and "sinken" in text


def test_h5_whitt_zaehlung_mini_instanz():
    """Fünf Ankünfte von Hand: gegenfaktische Wartezeiten und Zählung (Gleichstand: Kasse 1)."""
    t = [0.0, 0.4, 0.7, 1.1, 1.3]
    s = [2.0, 0.5, 1.0, 2.5, 0.6]
    res = S.zwei_spuren(t, s, [0.0] * 5, einschwing=0, cap=4)
    assert res["n_diff"] == 3 and res["fehlgriffe"] == 1                # eine Ankunft im Rückblick falsch beraten
    assert res["cnt"][0][1] == 1 and res["summe"][0][1] == pytest.approx(1.6)     # (0,1): Wartezeit 1,6 gegen 0
    assert res["cnt"][0][2] == 1 and res["summe"][0][2] == pytest.approx(1.9)
    assert res["cnt"][1][2] == 1 and res["summe"][1][2] == pytest.approx(-0.6)    # (1,2): die längere Schlange war schneller
    assert res["cnt"].sum() == 3
    assert res["quadrate"][1][2] == pytest.approx(0.36)


def test_h5_umkehr_waehlt_die_laengere_schlange():
    t = [0.0, 0.4, 0.7, 1.1, 1.3]
    s = [2.0, 0.5, 1.0, 2.5, 0.6]
    res = S.zwei_spuren(t, s, [0.0] * 5, einschwing=0, cap=4, umkehr=frozenset({(1, 2)}))
    assert res["umgekehrt"] == 1


@pytest.mark.parametrize("n", [0, 1, 2, 3])
def test_beitritt_lauf_von_hand(n):
    """Eine Kasse, Obergrenze n: vier Ankünfte, Abgänge von Hand (Bedienzeit je 1,5)."""
    t = [0.0, 0.1, 0.2, 0.3]
    s = [1.5] * 4
    join, w = S.beitritt_lauf(t, s, 10.0, n)
    erwartet = {0: [False] * 4, 1: [True, False, False, False], 2: [True, True, False, False], 3: [True, True, True, False]}[n]
    assert list(join) == erwartet
    verweil = [1.5, 2.9, 4.3]                                           # Ende 1,5 / 3,0 / 4,5 minus Ankunft 0 / 0,1 / 0,2
    assert list(w[join]) == pytest.approx(verweil[: sum(erwartet)])
