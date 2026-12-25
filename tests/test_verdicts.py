"""Verdikte: reine Funktionen `verdict_*(...) -> (Art, Text)`; jeder Zweig, Zahlenformat und die Wortregeln."""

import re
from fractions import Fraction as Fr
from pathlib import Path

import slp_constants as C
import slp_evaluation as E
import slp_formeln as F
import slp_frozen as Fz
import slp_kette as K
import slp_sim as S
import slp_texts as T

ARTEN = ("info", "warning", "success", "error")
ROOT = Path(__file__).resolve().parent.parent
VERBOTEN = ("trägt", "tragen", "Schwanz", "Saatwert", "garantiert", "optimal garantiert", "Whitt zeigt")


def _ok(v):
    assert isinstance(v, tuple) and len(v) == 2 and v[0] in ARTEN and isinstance(v[1], str) and v[1]
    return v


def test_schwellen_gleich_gleichstand_winzig_normal_gross():
    art, text = _ok(E.verdict_schwellen(F.naor(Fr(1, 10), Fr(5, 2))))
    assert "beste Obergrenze zusammen" in text and "2 Anwesenden" in text
    art, text = _ok(E.verdict_schwellen(F.naor(Fr(1, 2), Fr(5, 2))))
    assert "gleich gut" in text and "Verlust ist null" in text and art == "info"
    art, text = _ok(E.verdict_schwellen(F.naor(0.5, 19.5)))
    assert "9 auseinander (19 gegen 10)" in text and "0,01 %" in text and art == "info"
    art, text = _ok(E.verdict_schwellen(F.naor(0.5, 3.5)))
    assert "3,1 %" in text and "am besten wären 2" in text and art == "info"
    art, text = _ok(E.verdict_schwellen(F.naor(0.9, 9.5)))
    assert art == "warning" and "bis 9 Anwesende" in text and "18,5 %" in text and "Bezug: die Wohlfahrt bei Obergrenze 4" in text


def test_obergrenze_wirkt_nicht_oder_zeigt_gewinn_und_abweisung():
    r = F.naor(0.9, 9.5)
    assert "wirkt nicht" in E.verdict_obergrenze(r, 9)[1] and "wirkt nicht" in E.verdict_obergrenze(r, 30)[1]
    text = E.verdict_obergrenze(r, 4)[1]
    for teil in ("Obergrenze 4 statt 9", "+22,6 %", "16,0 % statt 5,9 %", "0,47 bis 0,58 R"):
        assert teil in text, teil
    assert "Maut von 0,00" not in E.verdict_obergrenze(F.naor(0.9, 9.5), 1)[1]       # tiefste Maut nie negativ


def test_simulation_verdikt_hat_zufalls_seed_und_tausenderpunkt_nur_an_der_zahl():
    frei = S.beitritt_auswertung(0.9, 9.5, 9, C.SIM_ANKUENFTE, 7001)
    cap = S.beitritt_auswertung(0.9, 9.5, 4, C.SIM_ANKUENFTE, 7001)
    text = E.verdict_simulation(frei, cap, 4, 9, 7001)[1]
    assert text.startswith("In diesem Lauf (Zufalls-Seed 7001, 95.000 Ankünfte nach dem Einschwingen)")
    assert "7,9 %" in text and "0,4 % bei Obergrenze 4" in text
    text = E.verdict_simulation(frei, frei, 12, 9, 7001)[1]
    assert "ohne Obergrenze" in text and "bei Obergrenze" not in text


def test_marge_alle_zweige():
    k0 = E.verdict_marge(F.naor(0.9, 9.5))
    assert k0[0] == "info" and "Ohne Marge" in k0[1] and "n* = 4" in k0[1] and "2,67-Fachen" in k0[1] and "3,36-Fachen" in k0[1]
    gleich = E.verdict_marge(F.naor(0.9, 9.5, 3.0))
    assert gleich[0] == "info" and "greift nicht mehr" in gleich[1] and "Obergrenze 9 am besten" in gleich[1]
    zwischen = E.verdict_marge(F.naor(0.9, 9.5, 2.0))
    assert zwischen[0] == "info" and "Obergrenze 7 am besten" in zwischen[1] and "ohne Marge 4" in zwischen[1]
    mehr = E.verdict_marge(F.naor(0.9, 9.5, 4.0))
    assert mehr[0] == "warning" and "Obergrenze 10 am besten" in mehr[1] and "längere Schlange" in mehr[1] and "für beide zusammen" in mehr[1]
    eng = E.verdict_marge(F.naor(0.1, 2.5))
    assert "n* = n_e" in eng[1]
    for v in (k0, gleich, zwischen, mehr, eng):
        assert "eigene Modellerweiterung" in v[1]


def test_anzeige_vorzeichen_der_unterschiede():
    sinkt = E.verdict_anzeige(F.naor(0.5, 3.5))[1]
    assert "höher (0,900 gegen 0,750)" in sinkt and "sinken von 0,500 auf 0,467" in sinkt
    steigt = E.verdict_anzeige(F.naor(1.2, 9.5))[1]
    assert "höher (3,208 gegen 0,000)" in steigt and "steigen von 0,895 auf 0,961" in steigt
    gleich = E.verdict_anzeige(F.naor(0.5, 1.0))[1]                                 # a = 1: beide ohne Wohlfahrt
    assert "gleich" in gleich


def test_aufzaehlung_erfolg_nicht_aufloesbar_und_fehler():
    r = F.naor(0.9, 9.5)
    s = K.aufzaehlung(0.9, 9.5)["S"]
    assert E.verdict_aufzaehlung(r, s)[0] == "success"
    assert "nicht auflösbar" in E.verdict_aufzaehlung(F.naor(0.1, 49.5), K.aufzaehlung(0.1, 49.5)["S"])[1]
    kaputt = s.copy()
    kaputt[4] -= 1.0
    assert E.verdict_aufzaehlung(r, kaputt)[0] == "error"
    gleichstand = F.naor(0.5, 2.5)
    art, text = E.verdict_aufzaehlung(gleichstand, K.aufzaehlung(0.5, 2.5)["S"])
    assert art == "success" and "gleich gut ist auch 2" in text


def test_whitt_zweige():
    art, text = E.verdict_whitt(Fz.whitt_zelle("exp", 0.5), "Exponentiell")
    assert art == "info" and "in allen 11 ausgewerteten Zuständen im Mittel besser" in text and "0,982 bei 3 gegen 4" in text
    assert "10 Läufe zu je 600.000 Ankünften, Zufalls-Seeds ab 8100; Exponentiell, ρ = 0,50 je Kasse" in text
    art, text = E.verdict_whitt(Fz.whitt_zelle("zp991", 0.5), "Zweipunkt")
    assert art == "warning" and "16 der 48" in text and "z < −3" in text and "2 gegen 4 Anwesende (-2,38)" in text
    assert "-2,99 %" in text and "5,08 %" in text and "getrennten Zufalls-Seeds" in text
    assert "noch kein großer Gewinn" in text
    art, text = E.verdict_whitt(Fz.whitt_zelle("zp91", 0.95), "Zweipunkt")                # negative Differenz ohne Gegenbeispiel
    assert art == "info" and "kein Gegenbeispiel" in text and "-0,100 bei 3 gegen 5" in text and "im Mittel besser" not in text
    art, text = E.verdict_whitt(Fz.whitt_zelle("fest", 0.5), "Feste Dauer")
    assert "6 ausgewerteten" in text and "0,0 %" in text.replace("(± 0,00)", "")


def test_raster_verdikt():
    art, text = E.verdict_raster()
    assert art == "info" and "130 Zellen aus 13 Auslastungen und 10 Wartebereitschaften" in text and "98,4 %" in text and "73 Zellen" in text and "90,3 %" in text


def test_zahlenformate():
    assert E.zahl(0.0001, 2) == "0,00" and E.zahl(-0.0001, 2) == "0,00" and E.zahl(-1.5, 1) == "-1,5"
    assert E.prozent(Fr(1, 8)) == "12,5 %" and E.prozent(0.0069, 4) == "0,6900 %"
    assert E.vorzeichen(1.234, 1) == "+1,2" and E.vorzeichen(-1.234, 1) == "-1,2" and E.vorzeichen(0.0, 1) == "0,0"
    assert [E.kurz(x) for x in (0.9, 0.95, 9.5, 10, 0.1)] == ["0,9", "0,95", "9,5", "10", "0,1"]


def _alle_verdikte():
    r = F.naor(0.9, 9.5, 4.0)
    out = [E.verdict_schwellen(r), E.verdict_obergrenze(r, 4), E.verdict_marge(r), E.verdict_anzeige(r), E.verdict_raster()]
    for z in Fz.whitt()["zellen"]:
        out.append(E.verdict_whitt(z, C.VERTEILUNG_NAMEN[z["vt"]]))
    return out


def test_keine_dezimalpunkte_in_den_verdikten():
    """Zahlen mit Komma (deutsch); ein Punkt steht nur als Tausendertrenner oder am Satzende."""
    for _art, text in _alle_verdikte():
        assert not re.search(r"\d\.\d{1,2}(?!\d)", text), text
        assert "  " not in text


def test_keine_verbotenen_woerter_in_texten_und_quellen():
    texte = [t for _a, t in _alle_verdikte()]
    texte += [T.EINLEITUNG, T.GRENZEN, T.FORMEL_TAB, T.EXAKT_TAB, T.SIMULATION_NAOR, T.SIMULATION_WHITT, T.MATHE_LESEHILFE, T.MATHE_NACH, T.KERNFRAGEN_NAOR, T.KERNFRAGEN_WHITT]
    texte += list(T.ANNAHMEN) + list(C.PRESET_HELP.values())
    for text in texte:
        for wort in VERBOTEN:
            assert wort not in text, (wort, text[:80])
    for datei in list(ROOT.glob("*.py")) + [ROOT / "README.md"]:
        inhalt = datei.read_text(encoding="utf-8")
        for wort in ("trägt", "tragen", "Schwanz", "Saatwert"):
            assert wort not in inhalt, (datei.name, wort)


def test_texte_nennen_die_pflichtaussagen():
    assert "Anwendungsbeispiel, keine Beratung; alle Daten sind erfunden." in T.EINLEITUNG
    assert "Neuheit gegenüber der Literatur wird nicht behauptet" in T.GRENZEN
    assert "zitiert" in T.GRENZEN and "Hassin/Haviv" in T.GRENZEN and "Naor" in T.GRENZEN and "Whitt" in T.GRENZEN
    assert "Marge der Filiale" in T.GRENZEN and "eigene Modellerweiterung" in T.GRENZEN
    assert len(T.ANNAHMEN) == 10


def test_mathe_bloecke_je_gleichung_ein_block_ohne_prozentzeichen():
    for block in T.MATHE_BLOECKE:
        assert "$" not in block and "%" not in block
        assert block.count("\\begin") == block.count("\\end")
    assert len(T.MATHE_BLOECKE) == 8
    assert "$$" not in T.MATHE_LESEHILFE
