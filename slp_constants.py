"""Konstanten: Regler-Grenzen, feste Annahmen, Verteilungen, Farben und Presets.

Alles in „mittleren Bedienzeiten“: μ = 1 und C = 1 (Kostensatz je Bedienzeit im System), die Wartebereitschaft a = R·μ/C ist der Nutzen R
des Einkaufs in diesen Einheiten. Alle Zahlen sind Modellannahmen (erfundene Filiale), keine Handelsdaten."""

# ---- Ansichten (Reiter) -------------------------------------------------------------------------------------------------------------------
ANSICHTEN = ("naor", "whitt")
ANSICHT_NAMEN = {"naor": "Anstellen oder gehen", "whitt": "Welche Schlange?"}

# ---- Reiter 1: Beitritt nach sichtbarer Länge (eine Kasse) ---------------------------------------------------------------------------------
RHO_MIN, RHO_MAX, DEFAULT_RHO, RHO_SCHRITT = 0.1, 3.0, 0.9, 0.05          # Auslastungsangebot λ/μ
A_MIN, A_MAX, DEFAULT_A, A_SCHRITT = 1.0, 49.5, 9.5, 0.5                  # Wartebereitschaft a = R·μ/C (Annahme 7: a ≥ 1)
K_MIN, K_MAX, DEFAULT_K, K_SCHRITT = 0.0, 8.0, 0.0, 0.05                  # Marge der Filiale je Bedienung, in Anteilen des Kundennutzens
N_FREI_MIN, N_FREI_MAX, DEFAULT_N_FREI = 1, 50, 4                         # freie Obergrenze
NMAX = 50                                                                  # Aufzählung der Ketten: Schwellen 0 bis 50
OG_WAHL = ("beste", "frei")
OG_NAMEN = {"beste": "beste Obergrenze n*", "frei": "frei wählen"}
DEFAULT_OG = "beste"
SEED_MAX, DEFAULT_SEED = 999999, 7001
SIM_ANKUENFTE = 100000                                                     # Ankünfte der Live-Simulation (E2)
SIM_EINSCHWING = 0.05                                                      # Anteil der ersten Ankünfte, der nicht zählt (leerer Start)
SIM_BLOECKE = 10                                                           # Blöcke für den Standardfehler
SIM_SEED_ZWECK = 11

# Raster der Vormessung (Verlust gegen Auslastung, E1): Halbzahl-Raster von a plus ganzzahlige Ergänzungen
RASTER_RHO = (0.1, 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.0, 1.2, 1.5, 2.0, 3.0, 5.0)
RASTER_A_HALB = (1.5, 2.5, 3.5, 4.5, 6.5, 9.5, 14.5, 19.5, 29.5, 49.5)
RASTER_A_GANZ = (2.0, 3.0, 4.0)
RASTER_A = tuple(sorted(RASTER_A_HALB + RASTER_A_GANZ))

# ---- Reiter 2: Welche Schlange? (zwei Kassen, Wahl nach Köpfen) -----------------------------------------------------------------------------
# Name -> (Anzeigename, Art, Parameter, quadrierter Variationskoeffizient der Bedienzeit mit Mittel 1)
VERTEILUNGEN = {
    "exp": ("Exponentiell", "exp", (), 1.0),
    "fest": ("Feste Dauer", "fest", (), 0.0),
    "ln2": ("Lognormal, cv = 2", "ln", (2.0,), 4.0),
    "ln5": ("Lognormal, cv = 5", "ln", (5.0,), 25.0),
    "h2_4": ("Hyperexponentiell, cv² = 4", "h2", (4.0,), 4.0),
    "h2_10": ("Hyperexponentiell, cv² = 10", "h2", (10.0,), 10.0),
    "zp11": ("Zweipunkt 0,5 / 5,5 (Verhältnis 11)", "zp", (0.1, 0.5), 2.25),
    "zp91": ("Zweipunkt 0,1 / 9,1 (Verhältnis 91)", "zp", (0.1, 0.1), 7.29),
    "zp181": ("Zweipunkt 0,1 / 18,1 (Verhältnis 181)", "zp", (0.05, 0.1), 15.39),
    "zp991": ("Zweipunkt 0,01 / 9,91 (Verhältnis 991)", "zp", (0.1, 0.01), 8.82090),
}
VERTEILUNG_NAMEN = {k: v[0] for k, v in VERTEILUNGEN.items()}
ZWEIPUNKT = tuple(k for k, v in VERTEILUNGEN.items() if v[1] == "zp")
WHITT_VERTEILUNGEN = tuple(VERTEILUNGEN)
WHITT_RHO = (0.5, 0.8, 0.9, 0.95)
DEFAULT_VT, DEFAULT_RW = "exp", 0.8
WHITT_EXAKT_VERTEILUNGEN = ("exp", "h2_4", "h2_10")                        # hier gibt es die exakte Kette (zwei Phasen)

# Messung des gefrorenen Whitt-Tabelle (tools/slp_make_tabellen.py), je Zelle (Verteilung, ρ)
WHITT_LAEUFE, WHITT_ANKUENFTE, WHITT_EINSCHWING = 10, 600000, 20000
WHITT_SEED, UMKEHR_SEED = 8100, 9100                                       # Auswahl der Zustände und Bewertung der Umkehr: getrennte Zufalls-Seeds
WHITT_CAP = 24                                                             # Zustände mit mehr als 24 in der längeren Schlange werden nicht einzeln geführt
WHITT_MIN_BEOB = 3000                                                      # Mindestzahl Beobachtungen je Zustand
WHITT_Z_GRENZE = -3.0                                                      # Gegenbeispiel: mittlere Differenz < 0 und z < -3
WHITT_ZWECK_AUSWAHL, WHITT_ZWECK_UMKEHR = 21, 22

# exakte Kette (zwei Phasen): (ρ, cv²) -> größte Schlangenlänge der abgeschnittenen Kette
EXAKT_FAELLE = {(0.5, 1.0): 40, (0.5, 4.0): 50, (0.5, 10.0): 60, (0.8, 1.0): 80, (0.8, 4.0): 90, (0.8, 10.0): 100,
                (0.9, 1.0): 100, (0.9, 4.0): 110, (0.9, 10.0): 120}

# ---- Darstellung --------------------------------------------------------------------------------------------------------------------------
COLOR_NE = "#c0504d"        # Schwelle der Kundschaft n_e
COLOR_NSTAR = "#2F6B65"     # beste Obergrenze n*
COLOR_NM = "#8064a2"        # Monopolist n_m
COLOR_LINE = "#4c78a8"
COLOR_TOT = "#e08e0b"

# ---- Presets ------------------------------------------------------------------------------------------------------------------------------
PRESETS = {
    "Stoßzeit (Voreinstellung)": {"ansicht": "naor", "rho": 0.9, "a": 9.5},
    "Ruhige Filiale": {"ansicht": "naor", "rho": 0.5, "a": 3.5},
    "Ruhige Filiale, viel Geduld": {"ansicht": "naor", "rho": 0.5, "a": 19.5},
    "Überlast": {"ansicht": "naor", "rho": 1.2, "a": 9.5},
    "Hohe Marge": {"ansicht": "naor", "rho": 0.9, "a": 9.5, "k": 4.0},
    "Gleichförmige Bedienzeiten": {"ansicht": "whitt", "vt": "fest", "rw": 0.8},
    "Exponentielle Bedienzeiten": {"ansicht": "whitt", "vt": "exp", "rw": 0.8},
    "Zweigipflige Bedienzeiten": {"ansicht": "whitt", "vt": "zp91", "rw": 0.5},
}
PRESET_HELP = {
    "Stoßzeit (Voreinstellung)": "Auslastungsangebot 0,9, Wartebereitschaft 9,5 Bedienzeiten: die Kundschaft stellt sich bis 9 Anwesende an, am besten wären 4.",
    "Ruhige Filiale": "Auslastungsangebot 0,5, Wartebereitschaft 3,5: die Schwellen liegen nah beieinander, der Verlust ist klein (Gegenfall).",
    "Ruhige Filiale, viel Geduld": "Auslastungsangebot 0,5, Wartebereitschaft 19,5: die Schwellen liegen weit auseinander, der Verlust ist trotzdem winzig (Gegenfall).",
    "Überlast": "Auslastungsangebot 1,2: mehr Kundschaft, als die Kasse bedienen kann; die Schlange bleibt wegen der Schwelle endlich.",
    "Hohe Marge": "Die Filiale zählt zusätzlich eine Marge von 4 Kundennutzen je Bedienung: sie würde mehr Anwesende wollen, als die Kundschaft von sich aus zulässt.",
    "Gleichförmige Bedienzeiten": "Zwei Kassen, jede Bedienung dauert genau eine Bedienzeit: die kürzere Schlange ist nie im Rückblick die langsamere.",
    "Exponentielle Bedienzeiten": "Zwei Kassen, exponentielle Bedienzeiten: die erwartete Wartezeit unterscheidet sich je Zustand genau um die Differenz der Köpfe.",
    "Zweigipflige Bedienzeiten": "Zwei Kassen, Bedienzeiten fast immer 0,1, selten 9,1: in einigen Zuständen ist die längere Schlange im Mittel schneller.",
}
