"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben.

Die Hervorhebung ist zustandslos (`aktives_preset` vergleicht jeden Regler aus SETTING_SPECS mit dem Preset). Die Tests unten stellen sicher, dass JEDER Regler der
Seitenleiste dort steht (in beiden Ansichten) und dass jede Änderung die Markierung aufhebt. Jede Ansicht zeigt nur ihre eigenen Regler; die Werte der anderen merkt
`slp_presets.werte_sichern`."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import slp_constants as C
import slp_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")
AUSWAHL_IM_HAUPTBEREICH = ("slp_ansicht",)          # segmented_control: der Zustand wird direkt gesetzt
ERSTES = next(iter(C.PRESETS))


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    """Button-Typ je Preset-Name (die Preset-Buttons der Seitenleiste)."""
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    return None


def _anderer_wert(spec, aktuell):
    if spec.choices is not None:
        return next(w for w in spec.choices if w != aktuell)
    return spec.hi if aktuell != spec.hi else spec.lo


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)  # die ersten Buttons der Seitenleiste
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))  # das Stylesheet setzt an der Klasse des Containers an
    assert at.title[0].value


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    typen = _typen(_app())
    assert [name for name, typ in typen.items() if typ == "primary"] == [ERSTES]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_bleibt_es_im_naechsten_lauf(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception, [str(e) for e in at.exception]
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    at.run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    assert at.session_state["slp_ansicht"] == C.PRESETS[name]["ansicht"]


@pytest.mark.parametrize("ansicht_preset", ["Stoßzeit (Voreinstellung)", "Gleichförmige Bedienzeiten"])
def test_jeder_regler_der_seitenleiste_steht_in_setting_specs(ansicht_preset):
    at = _app()
    at.sidebar.button(key=f"preset_{ansicht_preset}").click().run()
    schluessel = {w.key for art in REGLER_ARTEN for w in getattr(at.sidebar, art) if w.key}
    assert schluessel
    fehlt = schluessel - set(P.SETTING_SPECS)
    assert not fehlt, f"Regler {sorted(fehlt)} fehlen in SETTING_SPECS: ihre Änderung hebt das aktive Preset nicht auf"


def test_jede_ansicht_zeigt_nur_ihre_eigenen_regler():
    at = _app()
    naor = {w.key for art in REGLER_ARTEN for w in getattr(at.sidebar, art) if w.key}
    assert {"rho_slider", "a_slider", "k_slider", "seed_input", "og_select"} <= naor and not {"vt_select", "rw_select"} & naor
    at.sidebar.button(key="preset_Gleichförmige Bedienzeiten").click().run()
    whitt = {w.key for art in REGLER_ARTEN for w in getattr(at.sidebar, art) if w.key}
    assert whitt == {"vt_select", "rw_select"}


@pytest.mark.parametrize("state_key", list(P.SETTING_SPECS))
def test_jede_aenderung_eines_reglers_hebt_die_hervorhebung_auf(state_key):
    at = _app()
    spec = P.SETTING_SPECS[state_key]
    regler = None if state_key in AUSWAHL_IM_HAUPTBEREICH else _regler(at, state_key)
    if regler is None:                                   # Auswahl im Hauptbereich oder Regler einer anderen Ansicht: Zustand direkt setzen
        if state_key in ("vt_select", "rw_select"):
            at.session_state["slp_ansicht"] = "whitt"
            at.run()
            regler = _regler(at, state_key)
        if regler is None:
            at.session_state[state_key] = _anderer_wert(spec, at.session_state[state_key])
            at.run()
    if regler is not None:
        regler.set_value(_anderer_wert(spec, regler.value)).run()
    assert not at.exception, [str(e) for e in at.exception]
    assert _typen(at)[ERSTES] != "primary"
    assert list(_typen(at).values()).count("primary") <= 1
    # erneutes Anklicken markiert wieder
    at.sidebar.button(key=f"preset_{ERSTES}").click().run()
    assert _typen(at)[ERSTES] == "primary"


def test_werte_der_anderen_ansicht_bleiben_beim_wechsel_erhalten():
    at = _app()
    at.sidebar.slider(key="rho_slider").set_value(1.5).run()
    at.session_state["slp_ansicht"] = "whitt"
    at.run()
    at.sidebar.selectbox(key="vt_select").set_value("zp181").run()
    at.session_state["slp_ansicht"] = "naor"
    at.run()
    assert at.sidebar.slider(key="rho_slider").value == 1.5
    at.session_state["slp_ansicht"] = "whitt"
    at.run()
    assert at.sidebar.selectbox(key="vt_select").value == "zp181"
    assert not at.exception, [str(e) for e in at.exception]


def test_adresse_spiegelt_die_konfiguration():
    at = _app()
    at.sidebar.slider(key="a_slider").set_value(14.5).run()
    assert at.query_params["a"] == ["14.5"] or at.query_params["a"] == "14.5"
    assert "ansicht" in at.query_params
