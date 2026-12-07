"""Zufall: SplitMix64 gegen eine frisch geschriebene Ganzzahl-Fassung, Ströme je Zweck, Mittel und Streuung der Bedienzeit-Verteilungen."""

import numpy as np
import pytest

import slp_constants as C
import slp_rng as R
import slp_zufall as Z

MASK = (1 << 64) - 1


def _splitmix(seed, n):
    """Schulbuchfassung von SplitMix64 mit Python-Ganzzahlen (Zustand wächst um die goldene Konstante)."""
    z, aus = seed & MASK, []
    for _ in range(n):
        z = (z + 0x9E3779B97F4A7C15) & MASK
        x = z
        x = ((x ^ (x >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        x = ((x ^ (x >> 27)) * 0x94D049BB133111EB) & MASK
        aus.append(x ^ (x >> 31))
    return aus


def test_splitmix_gleich_schulbuchfassung_und_bekannter_wert():
    assert _splitmix(0, 1)[0] == 0xE220A8397B1DCDAF                      # bekannter erster Wert zum Startwert 0
    for start in (0, 1, 12345, R.schluessel(7001, 3)):
        assert [int(x) for x in R.u64(start, 50)] == _splitmix(start, 50)


def test_gleichverteilte_zahlen_liegen_in_null_bis_eins_und_haben_53_bit():
    u = R.gleich(99, 100000)
    assert u.min() >= 0.0 and u.max() < 1.0
    assert u.mean() == pytest.approx(0.5, abs=0.005)
    assert u[0] == (_splitmix(99, 1)[0] >> 11) / float(1 << 53)


def test_stroeme_sind_je_zweck_unabhaengig_und_reproduzierbar():
    a = Z.ziehungen("exp", 0.5, 5, 1000)
    b = Z.ziehungen("exp", 0.5, 5, 1000)
    assert all(np.array_equal(x, y) for x, y in zip(a, b))
    c = Z.ziehungen("h2_4", 0.5, 5, 1000)
    assert np.array_equal(a[0], c[0]) and np.array_equal(a[2], c[2])      # gleiche Ankünfte und Münzwürfe bei anderer Verteilung (gemeinsame Zufallszahlen)
    assert not np.array_equal(a[1], c[1])
    d = Z.ziehungen("exp", 0.5, 6, 1000)
    assert not np.array_equal(a[0], d[0])
    assert R.schluessel(1, 2) != R.schluessel(2, 1) and R.schluessel(1, 2) != R.schluessel(1, 3)


def test_auswahl_und_umkehr_laufen_auf_verschiedenen_zufalls_seeds():
    auswahl = {C.WHITT_SEED + r for r in range(C.WHITT_LAEUFE)}
    umkehr = {C.UMKEHR_SEED + r for r in range(C.WHITT_LAEUFE)}
    assert not auswahl & umkehr


def test_ankunftsrate_ist_zwei_rho():
    t, _s, _u = Z.ziehungen("exp", 0.8, 3, 200000)
    assert len(t) / t[-1] == pytest.approx(1.6, rel=0.01)


@pytest.mark.parametrize("name", [n for n in C.VERTEILUNGEN if C.VERTEILUNGEN[n][1] != "ln"])
def test_bedienzeit_mittel_eins_und_streuung_wie_angegeben(name):
    s = Z.bedienzeiten(name, R.schluessel(3, 1), 1_000_000)
    cv2 = C.VERTEILUNGEN[name][3]
    assert Z.cv2_von(name) == pytest.approx(cv2, rel=1e-9)
    assert s.mean() == pytest.approx(1.0, abs=0.02 + 0.03 * np.sqrt(cv2))
    assert s.var() == pytest.approx(cv2, rel=0.08, abs=0.01)
    assert s.min() >= 0.0


@pytest.mark.parametrize("name", ["ln2", "ln5"])
def test_lognormal_mittel_eins_und_logarithmus_normalverteilt(name):
    s = Z.bedienzeiten(name, R.schluessel(3, 1), 1_000_000)
    cv = C.VERTEILUNGEN[name][2][0]
    sigma2 = np.log1p(cv**2)
    logs = np.log(s)
    assert logs.var() == pytest.approx(sigma2, rel=0.01)
    assert logs.mean() == pytest.approx(-0.5 * sigma2, abs=0.01)
    assert s.mean() == pytest.approx(1.0, rel=0.05 if name == "ln2" else 0.3)    # cv 5: Mittel konvergiert langsam (Tail)
    assert Z.cv2_von(name) == pytest.approx(cv**2)


def test_zweipunkt_werte_und_wahrscheinlichkeiten():
    for name in C.ZWEIPUNKT:
        p, s0 = C.VERTEILUNGEN[name][2]
        lang = Z.zweipunkt_lang(p, s0)
        assert (1 - p) * s0 + p * lang == pytest.approx(1.0)
        s = Z.bedienzeiten(name, R.schluessel(3, 1), 400000)
        assert set(np.unique(s)) == {s0, lang}
        assert (s == lang).mean() == pytest.approx(p, abs=0.003)
    assert [round(Z.zweipunkt_lang(*C.VERTEILUNGEN[n][2]), 4) for n in C.ZWEIPUNKT] == [5.5, 9.1, 18.1, 9.91]


def test_zweipunkt_verhaeltnis_der_namen():
    for name in C.ZWEIPUNKT:
        p, s0 = C.VERTEILUNGEN[name][2]
        verhaeltnis = Z.zweipunkt_lang(p, s0) / s0
        assert str(round(verhaeltnis)) in name
