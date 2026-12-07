"""Beide Ansichten der App im AppTest (die Vorlage `test_app.py` prüft nur die Voreinstellung): jeder Button und jeder Regler beider Reiter an seinen Grenzen,
jede Auswahl der Whitt-Ansicht, dazu die Inhalte: Kennzahlen der Voreinstellung, Verdikte unter den Kernfragen, die Tabs mit eigenem Button (Aufzählung, Simulation)
und der Whitt-Reiter mit der Gegenprobe."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import slp_constants as C
import slp_evaluation as E
import slp_frozen as Fz

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer; Umgebungsvariable zum Anpassen
AUTOPLAY_MARKER = "▶"  # Auto-Play-Buttons (Animation mit sleep) im Smoke-Test auslassen


def _fresh_app(ansicht="naor") -> AppTest:
    at = AppTest.from_file(APP_PATH)
    if ansicht != "naor":
        at.session_state["slp_ansicht"] = ansicht
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _texte(at):
    return [e.value for e in list(at.info) + list(at.warning) + list(at.success) + list(at.error)]


def test_app_loads_without_exception():
    _fresh_app()
    _fresh_app("whitt")


def test_every_button_click_does_not_raise():
    for ansicht in C.ANSICHTEN:
        labels = [b.label for b in _fresh_app(ansicht).button]
        assert labels, "keine Buttons gefunden"
        for index, label in enumerate(labels):
            if AUTOPLAY_MARKER in label:
                continue
            at = _fresh_app(ansicht)
            at.button[index].click().run(timeout=TIMEOUT)
            assert not at.exception, (ansicht, label, [str(e) for e in at.exception])


@pytest.mark.parametrize("ansicht", C.ANSICHTEN)
def test_every_slider_at_its_min_and_max_does_not_raise(ansicht):
    labels = [s.label for s in _fresh_app(ansicht).slider]
    for index, label in enumerate(labels):
        for edge in ("min", "max"):
            at = _fresh_app(ansicht)
            slider = at.slider[index]
            value = slider.min if edge == "min" else slider.max
            if isinstance(slider.value, int):
                value = int(value)
            slider.set_value(value).run(timeout=TIMEOUT)
            assert not at.exception, (label, edge, [str(e) for e in at.exception])


def test_jede_auswahl_der_whitt_ansicht_laeuft():
    at = _fresh_app("whitt")
    for vt in C.WHITT_VERTEILUNGEN:
        at.selectbox(key="vt_select").set_value(vt).run(timeout=TIMEOUT)
        assert not at.exception, (vt, [str(e) for e in at.exception])
        for rho in C.WHITT_RHO:
            at.select_slider(key="rw_select").set_value(rho).run(timeout=TIMEOUT)
            assert not at.exception, (vt, rho, [str(e) for e in at.exception])


def test_voreinstellung_zeigt_die_zahlen_der_stosszeit():
    at = _fresh_app()
    werte = {m.label: m.value for m in at.metric}
    assert werte["Schwelle der Kundschaft n_e"] == "9" and werte["Beste Obergrenze n*"] == "4"
    assert werte["Verlust ohne Obergrenze"] == "18,46 %" and werte["Abgewiesen bei n*"] == "16,0 %"
    texte = " ".join(_texte(at))
    assert "bis 9 Anwesende bei, am besten wären 4" in texte and "+22,6 %" in texte and "Anwendungsbeispiel" in " ".join(m.value for m in at.markdown)
    assert [h.value for h in at.get("markdown") if "E1:" in h.value]


def test_obergrenze_frei_wirkt_auf_die_verdikte():
    at = _fresh_app()
    at.radio(key="og_select").set_value("frei").run(timeout=TIMEOUT)
    at.slider(key="n_slider").set_value(6).run(timeout=TIMEOUT)
    assert not at.exception
    assert any("Obergrenze 6 statt 9" in t for t in _texte(at))
    at.slider(key="n_slider").set_value(20).run(timeout=TIMEOUT)
    assert any("wirkt nicht" in t for t in _texte(at))


def test_marge_regler_wirkt():
    at = _fresh_app()
    at.slider(key="k_slider").set_value(4.0).run(timeout=TIMEOUT)
    assert any("Obergrenze 10 am besten" in e.value for e in at.warning)


def test_aufzaehlung_hat_eigenen_button_und_zeigt_ergebnis():
    at = _fresh_app()
    assert not any("Aufzählung findet" in t for t in _texte(at))
    at.button(key="exakt_start").click().run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert any("dieselbe beste Schwelle wie die Formel: n* = 4" in t for t in _texte(at))
    at.slider(key="rho_slider").set_value(1.0).run(timeout=TIMEOUT)             # anderes Szenario: das alte Ergebnis steht nicht mehr da
    assert not any("dieselbe beste Schwelle wie die Formel: n* = 4" in t for t in _texte(at))


def test_simulation_hat_eigenen_button_und_zeigt_zufalls_seed():
    at = _fresh_app()
    assert not any(t.startswith("In diesem Lauf") for t in _texte(at))
    at.button(key="sim_start").click().run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    treffer = [t for t in _texte(at) if t.startswith("In diesem Lauf")]
    assert treffer and "Zufalls-Seed 7001" in treffer[0] and "7,9 %" in treffer[0]
    at.number_input(key="seed_input").set_value(7002).run(timeout=TIMEOUT)        # anderer Zufalls-Seed: erst nach neuem Klick ein neuer Lauf
    assert not any(t.startswith("In diesem Lauf") for t in _texte(at))


def test_whitt_ansicht_zahlen_und_gegenprobe():
    at = _fresh_app("whitt")
    werte = {m.label: m.value for m in at.metric}
    zelle = Fz.whitt_zelle("exp", 0.8)
    assert werte["Ausgewertete Zustände"] == str(len(zelle["zustaende"])) == "35" and werte["Gegenbeispiele"] == "0"
    assert werte["Fehlgriff im Rückblick"] == E.prozent(zelle["fehlgriff"]) and werte["Umkehrregel"] == "–"
    assert any("zwei Phasen" in m.value for m in at.markdown)
    at.sidebar.button(key="preset_Zweigipflige Bedienzeiten").click().run(timeout=TIMEOUT)
    werte = {m.label: m.value for m in at.metric}
    assert werte["Gegenbeispiele"] == "3" and werte["Umkehrregel"] == "-0,50 %"
    assert any("16 der 48" in t or "3 der 42" in t for t in _texte(at))
