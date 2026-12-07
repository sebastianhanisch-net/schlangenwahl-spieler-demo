"""Einstellungen, Permalink, Presets und Zufalls-Seed-Button.

Jede Ansicht (Reiter) zeigt nur ihre eigenen Regler. Streamlit verwirft den Zustand eines nicht gezeichneten Reglers; deshalb stehen alle Werte
zusätzlich unter KEPT und werden vor jedem Lauf von dort zurückgeholt (`werte_sichern`). Gleitkommaregler laufen auf ihr Raster (zwei Dezimalstellen)."""

import random
from dataclasses import dataclass

import streamlit as st

import slp_constants as C

KEPT = "slp_werte"


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    choices: tuple | None = None


SETTING_SPECS = {
    "slp_ansicht": SettingSpec("ansicht", str, C.ANSICHTEN[0], choices=C.ANSICHTEN),
    "rho_slider": SettingSpec("rho", float, C.DEFAULT_RHO, C.RHO_MIN, C.RHO_MAX),
    "a_slider": SettingSpec("a", float, C.DEFAULT_A, C.A_MIN, C.A_MAX),
    "og_select": SettingSpec("og", str, C.DEFAULT_OG, choices=C.OG_WAHL),
    "n_slider": SettingSpec("n", int, C.DEFAULT_N_FREI, C.N_FREI_MIN, C.N_FREI_MAX),
    "k_slider": SettingSpec("k", float, C.DEFAULT_K, C.K_MIN, C.K_MAX),
    "seed_input": SettingSpec("seed", int, C.DEFAULT_SEED, 0, C.SEED_MAX),
    "vt_select": SettingSpec("vt", str, C.DEFAULT_VT, choices=C.WHITT_VERTEILUNGEN),
    "rw_select": SettingSpec("rw", float, C.DEFAULT_RW, choices=C.WHITT_RHO),
}
PRESET_KEYS = {"ansicht": "slp_ansicht", "rho": "rho_slider", "a": "a_slider", "og": "og_select", "n": "n_slider", "k": "k_slider",
               "seed": "seed_input", "vt": "vt_select", "rw": "rw_select"}
SCHRITT = {"rho_slider": C.RHO_SCHRITT, "a_slider": C.A_SCHRITT, "k_slider": C.K_SCHRITT}   # Raster der Gleitkommaregler


def auf_raster(state_key: str, wert):
    """Wert eines Gleitkommareglers auf sein Raster (zwei Dezimalstellen); andere Regler unverändert."""
    if state_key in SCHRITT:
        spec = SETTING_SPECS[state_key]
        schritt = SCHRITT[state_key]
        return round(round((float(wert) - spec.lo) / schritt) * schritt + spec.lo, 2)
    return wert


def preset_werte(name) -> dict:
    """Vollständige Einstellungen eines Presets: {state_key: Wert}; fehlende Angaben sind die Standardwerte."""
    angaben = {PRESET_KEYS[k]: v for k, v in C.PRESETS[name].items()}
    return {state_key: angaben.get(state_key, spec.default) for state_key, spec in SETTING_SPECS.items()}


def werte_sichern():
    """Vor dem Zeichnen: Werte gezeichneter Regler merken, Werte verworfener Regler zurückholen."""
    gemerkt = st.session_state.setdefault(KEPT, {})
    for key, spec in SETTING_SPECS.items():
        wert = st.session_state.get(key)
        if wert is not None:
            gemerkt[key] = wert
        st.session_state[key] = gemerkt.get(key, spec.default)


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def aus_adresse(spec: SettingSpec, text: str):
    """Wert eines Adressparameters, auf Grenzen bzw. Auswahl beschränkt; None, wenn er unbrauchbar ist."""
    try:
        wert = spec.caster(text)
    except (ValueError, TypeError):
        return None
    if spec.choices is not None:
        return next((c for c in spec.choices if c == wert), None)
    if wert != wert:                                            # "nan"
        return None
    if spec.lo is not None:
        wert = max(spec.lo, wert)
    if spec.hi is not None:
        wert = min(spec.hi, wert)
    return spec.caster(wert)


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen (auf Grenzen und Raster gebracht)."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            wert = aus_adresse(spec, qp[spec.url_param])
            if wert is not None:
                st.session_state[state_key] = auf_raster(state_key, wert)
    st.session_state["permalink_loaded"] = True


def sync_query_params():
    """Die Adresszeile spiegelt die Konfiguration (nur Werte, die vom Standard abweichen, dazu die Ansicht)."""
    try:
        neu = {}
        for state_key, spec in SETTING_SPECS.items():
            wert = st.session_state[state_key]
            if not _gleich(wert, spec.default) or state_key == "slp_ansicht":
                neu[spec.url_param] = str(wert)
        if dict(st.query_params) != neu:
            st.query_params.from_dict(neu)
    except Exception:
        pass


def _gleich(a, b) -> bool:
    if isinstance(a, float) or isinstance(b, float):
        try:
            return abs(float(a) - float(b)) < 1e-9
        except (TypeError, ValueError):
            return False
    return a == b


def apply_preset(name):
    gemerkt = st.session_state.setdefault(KEPT, {})
    for state_key, wert in preset_werte(name).items():
        st.session_state[state_key] = gemerkt[state_key] = wert


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None (jeder Eintrag in SETTING_SPECS zählt)."""
    for name in C.PRESETS:
        soll = preset_werte(name)
        if all(_gleich(st.session_state.get(state_key, spec.default), soll[state_key]) for state_key, spec in SETTING_SPECS.items()):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    gemerkt = st.session_state.setdefault(KEPT, {})
    st.session_state["seed_input"] = gemerkt["seed_input"] = random.randint(0, C.SEED_MAX)
