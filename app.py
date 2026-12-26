"""Jeder rechnet richtig, die Schlange ist trotzdem zu lang - interaktive Fall-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Eine erfundene Filiale mit einer Kasse: Bis zu welcher Länge stellt sich die Kundschaft an, was wäre für alle am besten, was kostet die Obergrenze, will die Filiale
dasselbe, soll die Länge sichtbar sein? Zweiter Reiter: zwei Kassen, ist die kürzere Schlange immer die bessere? Formeln in exakten Brüchen, Aufzählung der Ketten,
Simulation (live) und eingefrorene Messtabellen; Aufbau und Regeln stehen im DEMO-PLAYBOOK.md (§2).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import slp_constants as C
import slp_evaluation as E
import slp_formeln as F
import slp_frozen as Fz
import slp_kette as K
import slp_sim as S
import slp_texts as T
import slp_visualization as V
from slp_layout import dunkles_design, kopf_css
from slp_presets import bounds, load_permalink_settings, randomize_seed, sidebar_presets, sync_query_params, werte_sichern

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title=f"{T.TITEL} – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False, max_entries=64)
def _naor(rho, a, k):
    return F.naor(rho, a, k)


@st.cache_data(show_spinner=False, max_entries=8)
def _marge_kurve(rho, a):
    ks = [round(i * C.K_SCHRITT, 2) for i in range(int(round(C.K_MAX / C.K_SCHRITT)) + 1)]
    return ks, F.gesamt_schwellen_kurve(rho, a, ks)


@st.cache_data(show_spinner=False)
def _raster_figur(rho, a):
    return V.verlust_raster(F.naor(rho, a))


@st.cache_data(show_spinner=False, max_entries=16)
def _aufzaehlung(rho, a):
    return K.aufzaehlung(rho, a)


@st.cache_data(show_spinner=False, max_entries=16)
def _simulation(rho, a, n, seed):
    return S.beitritt_auswertung(rho, a, n, C.SIM_ANKUENFTE, seed)


def _melde(art_text):
    getattr(st, art_text[0])(art_text[1])


def _auswahl_name(x):
    return C.ANSICHT_NAMEN[x]


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in slp_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title(f"🚶 {T.TITEL}")
st.markdown(T.EINLEITUNG)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/alle-rechnen-richtig-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Eine erfundene Filiale hat eine geöffnete Kasse. Wer kommt, sieht, wie viele Menschen dort sind, und stellt sich an, wenn der Einkauf die eigene Wartezeit wert ist. Diese Rechnung ist für die einzelne Person richtig. Sie lässt aber aus, dass Menschen, die danach kommen, ihretwegen länger warten. Deshalb wird die Schlange meist länger, als es für die Kundschaft zusammen am besten wäre. Die Demo zeigt, wie weit beides auseinanderliegt, was eine Obergrenze bringt und kostet und wann sie kaum etwas ändert. Ein zweiter Teil fragt bei zwei Kassen, ob die kürzere Schlange immer die schnellere ist. Alle Zahlen sind erfunden; es ist ein Anwendungsbeispiel, keine Beratung.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/alle-rechnen-richtig-erklaert.html)
        """
    )
# erklaerseite:einfach:end
st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
werte_sichern()      # Werte gezeichneter Regler merken, Werte nicht gezeichneter zurückholen (jede Ansicht zeigt nur ihre eigenen Regler)

st.markdown("## 🔬 Ansicht")
ansicht = st.segmented_control("Ansicht", C.ANSICHTEN, key="slp_ansicht", format_func=_auswahl_name, label_visibility="collapsed") or C.ANSICHTEN[0]

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    if ansicht == "naor":
        st.markdown("**Die Kasse**")
        rho = st.slider("Auslastungsangebot ρ = λ/μ", *bounds("rho_slider"), step=C.RHO_SCHRITT, key="rho_slider", format="%.2f",
                        help="Ankünfte je mittlerer Bedienzeit. Über 1 kommen mehr Menschen, als die Kasse bedienen kann; die Schlange bleibt wegen der Schwelle endlich.")
        a = st.slider("Wartebereitschaft a = R·μ/C", *bounds("a_slider"), step=C.A_SCHRITT, key="a_slider", format="%.1f",
                      help="Der Nutzen des Einkaufs in mittleren Bedienzeiten (Kostensatz je Zeit im System): so lange würde man für den Einkauf höchstens im System bleiben.")
        st.markdown("**Obergrenze (E2)**")
        og = st.radio("Obergrenze", C.OG_WAHL, key="og_select", format_func=lambda x: C.OG_NAMEN[x], horizontal=True, label_visibility="collapsed")
        if og == "frei":
            st.slider("Obergrenze n_c (höchste Zahl im System nach dem Beitritt)", *bounds("n_slider"), key="n_slider")
        st.markdown("**Filiale (E3, eigene Modellerweiterung)**")
        st.slider("Marge k je Bedienung in Anteilen des Kundennutzens R", *bounds("k_slider"), step=C.K_SCHRITT, key="k_slider", format="%.2f",
                  help="Die Filiale zählt zusätzlich k·R je Bedienung; die Kundschaft entscheidet weiter nach R.")
        st.markdown("**Simulation (E2)**")
        st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1)
        st.button("🎲 Neuen Zufalls-Seed würfeln", width="stretch", on_click=randomize_seed)
    else:
        st.markdown("**Zwei Kassen**")
        st.selectbox("Bedienzeit-Verteilung (Mittel 1)", C.WHITT_VERTEILUNGEN, key="vt_select", format_func=lambda x: C.VERTEILUNG_NAMEN[x],
                     help="Verteilung der Bedienzeit jeder Kasse; der Mittelwert ist immer eine Bedienzeit, nur die Streuung ändert sich.")
        st.select_slider("Auslastung je Kasse ρ", C.WHITT_RHO, key="rw_select", format_func=E.kurz,
                         help="Die Ankunftsrate ist 2ρ, jede Kasse bedient mit Rate 1. Die Tabelle ist vorgerechnet (eingefroren); gerechnet sind nur diese vier Werte.")

sync_query_params()

# =====================================================================================================================================================
# Reiter 1: Anstellen oder gehen
# =====================================================================================================================================================

if ansicht == "naor":
    rho_v, a_v, k_v = float(st.session_state["rho_slider"]), float(st.session_state["a_slider"]), float(st.session_state["k_slider"])
    r = _naor(rho_v, a_v, k_v)
    n_c = r.n_star if st.session_state["og_select"] == "beste" else int(st.session_state["n_slider"])

    st.markdown("## 🎯 Ergebnis")
    st.caption("Alle Zahlen sind exakt gerechnet (Brüche), keine Simulation; die Filiale ist erfunden.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Schwelle der Kundschaft n_e", r.n_e, help="Höchste Zahl im System nach dem Beitritt, bei der die Kundschaft noch beitritt (Gleichstand tritt bei).")
    m2.metric("Beste Obergrenze n*", r.n_star, delta=f"{r.n_star - r.n_e:+d} gegen n_e", delta_color="off",
              help="Kleinste Schwelle mit höchster Wohlfahrt der Kundschaft.")
    m3.metric("Verlust ohne Obergrenze", "–" if r.verlust is None else E.prozent(r.verlust, 2), help="Anteil der Wohlfahrt bei Obergrenze n*, der ohne Obergrenze verloren geht.")
    m4.metric("Abgewiesen bei n*", E.prozent(r.abgewiesen_star), delta=f"{E.vorzeichen(100 * (r.abgewiesen_star - r.abgewiesen_e))} Prozentpunkte gegen n_e",
              delta_color="off", help="Anteil der Ankommenden, die bei Obergrenze n* ohne Einkauf gehen.")
    st.plotly_chart(V.wohlfahrt(r, n_c), width="stretch", key="main_chart")
    st.caption("Wohlfahrt der Kundschaft je Bedienzeit (ohne Zahlungen) über der Schwelle; die Marken zeigen die Schwelle der Kundschaft, die beste Obergrenze, die Schwelle des "
               "Monopolisten (wenn verschieden) und die in der Seitenleiste gewählte Obergrenze.")

    st.markdown("## ❓ Kernfragen")
    st.markdown(T.KERNFRAGEN_NAOR)
    st.markdown("---")

    st.markdown("### E1: Wie weit liegen die Schwellen auseinander, und was kostet das?")
    _melde(E.verdict_schwellen(r))
    st.plotly_chart(_raster_figur(rho_v, a_v), width="stretch", key="raster_chart")
    _melde(E.verdict_raster())

    st.markdown("### E2: Was kostet die Obergrenze?")
    _melde(E.verdict_obergrenze(r, n_c))
    if n_c < r.n_e:
        st.plotly_chart(V.abweisung(r, n_c), width="stretch", key="abweisung_chart")

    st.markdown("### E3: Will die Filiale dasselbe wie die Kundschaft? (eigene Modellerweiterung)")
    ks, n_tot = _marge_kurve(rho_v, a_v)
    st.plotly_chart(V.marge(r, ks, n_tot), width="stretch", key="marge_chart")
    _melde(E.verdict_marge(r))

    st.markdown("### E4: Länge zeigen oder verbergen?")
    st.plotly_chart(V.anzeige(r), width="stretch", key="anzeige_chart")
    _melde(E.verdict_anzeige(r))

    st.markdown("---")
    with st.expander("🔧 Wie wir das erreichen – vollständiger Methodenvergleich"):
        tab_formel, tab_exakt, tab_sim = st.tabs(["Formel (exakte Brüche)", "🧮 Aufzählung der Ketten", "🎲 Simulation (live)"])
        with tab_formel:
            st.markdown(T.FORMEL_TAB)
        with tab_exakt:
            st.markdown(T.EXAKT_TAB)
            # Der Tab ist selbstständig: eigener Button, Spinner und Ergebnis, gegen das aktuelle Szenario geprüft (DEMO-PLAYBOOK §2).
            if st.button("Ketten aufzählen (Schwellen 0 bis 50)", key="exakt_start"):
                st.session_state["exakt_fertig"] = (rho_v, a_v)
            if st.session_state.get("exakt_fertig") == (rho_v, a_v):
                with st.spinner("Löse 51 Ketten …"):
                    auf = _aufzaehlung(rho_v, a_v)
                _melde(E.verdict_aufzaehlung(r, auf["S"]))
                zeilen = [{"Schwelle n": n, "Wohlfahrt S(n)": round(float(auf["S"][n]), 6), "Abgewiesen p_n (%)": round(100 * float(auf["abgewiesen"][n]), 3),
                           "Mittlere Länge L_n": round(float(auf["laenge"][n]), 4)} for n in range(0, min(C.NMAX, max(r.n_e + 3, 12)) + 1)]
                st.dataframe(zeilen, hide_index=True, width="stretch")
        with tab_sim:
            st.markdown(T.SIMULATION_NAOR)
            if n_c >= r.n_e:
                st.info(f"Die gewählte Obergrenze {n_c} wirkt nicht (die Kundschaft hört von sich aus bei {r.n_e} auf): die Simulation zeigt nur den freien Beitritt.")
            seed_v = int(st.session_state["seed_input"])
            schluessel = (rho_v, a_v, n_c, seed_v)
            if st.button(f"Simulation starten ({C.SIM_ANKUENFTE:,} Ankünfte)".replace(",", "."), key="sim_start"):
                st.session_state["sim_fertig"] = schluessel
            if st.session_state.get("sim_fertig") == schluessel:
                with st.spinner("Simuliere …"):
                    frei = _simulation(rho_v, a_v, r.n_e, seed_v)
                    mit = _simulation(rho_v, a_v, min(n_c, r.n_e), seed_v)
                _melde(E.verdict_simulation(frei, mit, n_c, r.n_e, seed_v))
                st.dataframe([{"Regel": f"freier Beitritt (n = {r.n_e})", "Wohlfahrt je Bedienzeit": E.zahl(frei["wohlfahrt"], 3), "± Standardfehler": E.zahl(frei["se"], 3),
                               "Abgewiesen": E.prozent(frei["abgewiesen"]), "Bereuen": E.prozent(frei["bereuen"])},
                              {"Regel": f"Obergrenze {min(n_c, r.n_e)}", "Wohlfahrt je Bedienzeit": E.zahl(mit["wohlfahrt"], 3), "± Standardfehler": E.zahl(mit["se"], 3),
                               "Abgewiesen": E.prozent(mit["abgewiesen"]), "Bereuen": E.prozent(mit["bereuen"])}], hide_index=True, width="stretch")

# =====================================================================================================================================================
# Reiter 2: Welche Schlange?
# =====================================================================================================================================================

else:
    vt, rw = st.session_state["vt_select"], float(st.session_state["rw_select"])
    name = C.VERTEILUNG_NAMEN[vt]
    zelle = Fz.whitt_zelle(vt, rw)

    st.markdown("## 🎯 Ergebnis")
    st.caption(f"Eingefrorene Messung: {zelle['laeufe']} Läufe zu je {zelle['ankuenfte']:,} Ankünften je Zelle (Verteilung, ρ); nichts davon wird beim Anklicken neu gerechnet.".replace(",", "."))
    u = zelle.get("umkehr")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Ausgewertete Zustände", len(zelle["zustaende"]), help=f"Zustände (Anwesende kürzere / längere Schlange) mit mindestens {C.WHITT_MIN_BEOB:,} Beobachtungen.".replace(",", "."))
    m2.metric("Gegenbeispiele", len(zelle["gegenbeispiele"]), help="Zustände mit mittlerer Wartezeitdifferenz < 0 und z < −3: dort ist die längere Schlange im Mittel schneller.")
    m3.metric("Fehlgriff im Rückblick", E.prozent(zelle["fehlgriff"]), help="Anteil der Ankünfte mit ungleichen Schlangen, bei denen die kürzere Schlange im Rückblick die langsamere war.")
    m4.metric("Umkehrregel", "–" if not u else f"{E.vorzeichen(100 * u['unterschied'] / u['jsq'], 2)} %", help="Änderung der mittleren Wartezeit, wenn in den Gegenbeispiel-Zuständen die längere Schlange genommen wird.")
    st.plotly_chart(V.whitt(zelle), width="stretch", key="main_chart")
    st.caption("Mittlere Wartezeitdifferenz (längere minus kürzere Schlange, in Bedienzeiten) je Zustand. Rot: die längere Schlange ist im Mittel schneller; Kreuze: Gegenbeispiele.")

    st.markdown("## ❓ Kernfrage")
    st.markdown(T.KERNFRAGEN_WHITT)
    _melde(E.verdict_whitt(zelle, name))

    st.markdown("### Alle Verteilungen bei diesem ρ")
    st.dataframe(E.whitt_uebersicht(rw), hide_index=True, width="stretch")
    st.caption("Die Zeile der gewählten Verteilung steht in der Messung oben; „Umkehr“ ist nur für Verteilungen mit Gegenbeispielen bewertet (leer: kein Gegenbeispiel).")

    exakt = Fz.exakt_zelle(rw, C.VERTEILUNGEN[vt][3]) if vt in C.WHITT_EXAKT_VERTEILUNGEN else None
    if exakt is not None:
        st.markdown("### Gegenprobe: exakte Kette")
        zeilen = E.vergleich_exakt(zelle, exakt)
        innen, alle = E.zaehlung_exakt(zeilen)
        st.markdown(f"Für diese Verteilung gibt es die exakte Kette mit zwei Phasen (Rand der Aufzählung {exakt['rand']:.1e}). Von {alle} Zuständen, die in beiden Tabellen vorkommen, "
                    f"liegt die Simulation in {innen} innerhalb von zwei Standardfehlern der exakten Differenz; die kleinste exakte Differenz ist {E.zahl(exakt['kleinste'][0], 3)}.")
        with st.expander("Zustände im Einzelnen"):
            st.dataframe([{"kürzere Schlange": z[0], "längere Schlange": z[1], "exakt": round(z[2], 4), "Simulation": round(z[3], 4), "Standardfehler": round(z[4], 4),
                           "z": round(z[5], 2)} for z in zeilen], hide_index=True, width="stretch")
    else:
        st.info("Für diese Auswahl gibt es keine exakte Kette in der Demo (exakt gerechnet sind exponentielle und hyperexponentielle Bedienzeiten bei ρ = 0,5 / 0,8 / 0,9).")

    st.markdown("---")
    with st.expander("🔧 Wie wir das erreichen – vollständiger Methodenvergleich"):
        st.markdown(T.SIMULATION_WHITT)

# =====================================================================================================================================================
# Für beide Reiter
# =====================================================================================================================================================

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown("**Annahmen des Modells von Naor (Reiter 1)**")
    st.markdown("\n".join(f"{i}. {t}" for i, t in enumerate(T.ANNAHMEN, 1)))
    st.markdown(T.GRENZEN)

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/alle-rechnen-richtig-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind eine Kasse mit zufälligen Ankünften und zufälligen Bedienzeiten, der Nutzen eines Einkaufs und die Kosten der Zeit an der Kasse. Gesucht ist, bis zu welcher Länge sich die Kundschaft von selbst anstellt und welche Obergrenze für alle zusammen am besten ist.

| Symbol | Bedeutung |
|---|---|
| $\rho=\lambda/\mu$ | Auslastungsangebot: Ankunftsrate durch Bedienrate (Zeit in mittleren Bedienzeiten, $\mu=1$) |
| $a=R\mu/C$ | Wartebereitschaft: so viele mittlere Bedienzeiten ist der Einkauf wert |
| $n$ | Schwelle: höchste Zahl an der Kasse nach dem Beitritt, die bediente Person mitgezählt |
| $n_e$, $n^*$, $n_m$ | Schwelle der Kundschaft, beste Schwelle, Schwelle eines Betreibers, der die Einnahme maximiert |
| $p_n$, $L_n$ | Anteil abgewiesener Ankünfte und mittlere Zahl an der Kasse bei Schwelle $n$ |
| $S(n)$ | Wohlfahrt je Zeit: Nutzen der Bedienten minus Kosten der Anwesenden |
| $k$ | Marge der Filiale je Bedienung in Anteilen von $R$ |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/alle-rechnen-richtig-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(T.MATHE_LESEHILFE)
    for block in T.MATHE_BLOECKE:
        st.latex(block)
    st.markdown(T.MATHE_NACH)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zum Thema: [Handel und Filiale](https://sebastianhanisch.net/handel-filiale-optimierung.html)."
)
