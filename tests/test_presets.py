"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, Hilfetexte gegen die Rechnung; Permalink-Grenzen."""

import pytest

import slp_constants as C
import slp_formeln as F
import slp_frozen as Fz
import slp_presets as P


def test_jedes_preset_hat_hilfetext_und_nur_bekannte_schluessel():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name
        assert "ansicht" in preset and preset["ansicht"] in C.ANSICHTEN, name
        assert C.PRESET_HELP[name]


def test_preset_werte_liegen_in_den_reglergrenzen_und_auswahlen():
    for name in C.PRESETS:
        for state_key, wert in P.preset_werte(name).items():
            spec = P.SETTING_SPECS[state_key]
            if spec.choices is not None:
                assert wert in spec.choices, (name, state_key)
            else:
                assert spec.lo <= wert <= spec.hi, (name, state_key)
                assert P.auf_raster(state_key, wert) == pytest.approx(wert), (name, state_key)


def test_standard_preset_ist_die_standardeinstellung():
    erstes = next(iter(C.PRESETS))
    assert erstes.endswith("(Voreinstellung)")
    assert P.preset_werte(erstes) == {k: s.default for k, s in P.SETTING_SPECS.items()}


def test_setting_specs_decken_jeden_preset_schluessel_ab():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_presets_unterscheiden_sich_paarweise():
    werte = [tuple(sorted(P.preset_werte(n).items())) for n in C.PRESETS]
    assert len(set(werte)) == len(werte)


def test_hilfetexte_der_presets_stimmen_mit_der_rechnung():
    stoss = F.naor(*[C.PRESETS["Stoßzeit (Voreinstellung)"][k] for k in ("rho", "a")])
    assert (stoss.n_e, stoss.n_star) == (9, 4)
    assert "bis 9 Anwesende an, am besten wären 4" in C.PRESET_HELP["Stoßzeit (Voreinstellung)"]
    ruhig = F.naor(0.5, 3.5)
    assert (ruhig.n_e, ruhig.n_star) == (3, 2) and ruhig.verlust < 0.05
    geduld = F.naor(0.5, 19.5)
    assert geduld.n_e - geduld.n_star >= 5 and geduld.verlust < F.q(0.001)           # „weit auseinander“, „winzig“
    ueber = F.naor(1.2, 9.5)
    assert ueber.rho > 1 and ueber.n_star < ueber.n_e
    marge = C.PRESETS["Hohe Marge"]["k"]
    assert marge == 4.0 and F.naor(0.9, 9.5, marge).n_tot > F.naor(0.9, 9.5).n_e         # „mehr Anwesende, als die Kundschaft von sich aus zulässt“
    assert Fz.whitt_zelle("fest", 0.8)["fehlgriff"] == 0.0 and not Fz.whitt_zelle("fest", 0.8)["gegenbeispiele"]
    assert all(abs(d - (b - a)) < 1e-9 for z in Fz.exakt()["zellen"] if z["cv2"] == 1.0 for a, b, _p, d in z["zustaende"])
    zp = Fz.whitt_zelle("zp91", 0.5)
    assert zp["gegenbeispiele"] and C.VERTEILUNGEN["zp91"][2] == (0.1, 0.1)             # Bedienzeit fast immer 0,1, selten 9,1


def test_permalink_grenzen_und_auswahl():
    spec = P.SETTING_SPECS["rho_slider"]
    assert P.aus_adresse(spec, "99") == C.RHO_MAX and P.aus_adresse(spec, "-3") == C.RHO_MIN
    assert P.aus_adresse(spec, "nan") is None and P.aus_adresse(spec, "abc") is None and P.aus_adresse(spec, "") is None
    assert P.aus_adresse(P.SETTING_SPECS["slp_ansicht"], "whitt") == "whitt" and P.aus_adresse(P.SETTING_SPECS["slp_ansicht"], "x") is None
    assert P.aus_adresse(P.SETTING_SPECS["vt_select"], "zp181") == "zp181" and P.aus_adresse(P.SETTING_SPECS["vt_select"], "zp1") is None
    assert P.aus_adresse(P.SETTING_SPECS["rw_select"], "0.9") == 0.9 and P.aus_adresse(P.SETTING_SPECS["rw_select"], "0.7") is None
    assert P.aus_adresse(P.SETTING_SPECS["n_slider"], "500") == C.N_FREI_MAX
    assert P.aus_adresse(P.SETTING_SPECS["seed_input"], "-5") == 0


def test_raster_der_gleitkommaregler():
    assert P.auf_raster("rho_slider", 0.8999999) == 0.9
    assert P.auf_raster("rho_slider", 0.93) == 0.95
    assert P.auf_raster("a_slider", 9.4) == 9.5
    assert P.auf_raster("k_slider", 3.99) == 4.0
    assert P.auf_raster("n_slider", 7) == 7
