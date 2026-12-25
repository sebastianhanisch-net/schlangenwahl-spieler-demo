"""Auswertung: Zahlenformate, Kennzahlen und Verdikte (reine Funktionen `verdict_*(...) -> (Art, Text)`; die App ruft `getattr(st, Art)(Text)`).

Verdikte aus einem Simulationslauf beginnen mit „In diesem Lauf (Zufalls-Seed s, N Ankünfte)“; Formelzahlen (Reiter 1) sind exakt und brauchen keinen Zufalls-Seed.
Alle Zahlen sind Modellrechnung mit erfundenen Parametern, keine Handelsdaten."""

from fractions import Fraction

import numpy as np

import slp_constants as C
import slp_formeln as F
import slp_frozen as Fz


# ---- Zahlenformate -----------------------------------------------------------------------------------------------------------------------

def zahl(x, stellen: int = 1) -> str:
    """Dezimalkomma statt Punkt; was gerundet null ist, ohne Minuszeichen."""
    x = float(x)
    text = f"{x:.{stellen}f}"
    if float(text) == 0.0:
        text = f"{0.0:.{stellen}f}"
    return text.replace(".", ",")


def prozent(anteil, stellen: int = 1) -> str:
    """Anteil (0 bis 1, Bruch oder Zahl) als Prozentzahl mit Komma und Leerzeichen vor dem Zeichen."""
    return f"{zahl(100 * float(anteil), stellen)} %"


def vorzeichen(x, stellen: int = 1) -> str:
    text = zahl(x, stellen)
    return text if text.startswith("-") or float(text.replace(",", ".")) == 0 else "+" + text


def kurz(x) -> str:
    """Zahl mit höchstens zwei Dezimalstellen, ohne überflüssige Nullen (0,9 / 0,95 / 9,5 / 10)."""
    text = f"{float(x):.2f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")


def _bedingung(r: F.Naor) -> str:
    return f"Auslastungsangebot ρ = {kurz(r.rho)}, Wartebereitschaft a = {kurz(r.a)}, exakt gerechnet"


# ---- Reiter 1: Verdikte E1 bis E4 --------------------------------------------------------------------------------------------------------

def verdict_schwellen(r: F.Naor) -> tuple:
    """E1: Schwelle der Kundschaft gegen die beste Obergrenze und der Verlust ohne Obergrenze."""
    bed = _bedingung(r)
    if r.n_e == r.n_star:
        return "info", (f"Hier fallen die Schwelle der Kundschaft und die beste Obergrenze zusammen: beide liegen bei {r.n_e} Anwesenden, "
                        f"eine Obergrenze würde nichts verbessern ({bed}).")
    abstand = r.n_e - r.n_star
    if r.verlust is None:
        return "info", f"Die Kundschaft tritt bis {r.n_e} Anwesende bei, eine Obergrenze von {r.n_star} wäre ebenso gut: die Wohlfahrt ist bei beiden null ({bed})."
    if r.verlust == 0:
        return "info", (f"Die Kundschaft tritt bis {r.n_e} Anwesende bei, am besten wären {r.n_star}, doch beide Schwellen sind gleich gut (Gleichstand der Wohlfahrt): "
                        f"der Verlust ist null ({bed}).")
    satz = (f"Die Kundschaft tritt bis {r.n_e} Anwesende bei, am besten wären {r.n_star}; das kostet {prozent(r.verlust)} der Wohlfahrt der Kundschaft "
            f"(Bezug: die Wohlfahrt bei Obergrenze {r.n_star}; {bed}).")
    if r.verlust < Fraction(1, 100):
        return "info", (f"Die Schwellen liegen {abstand} auseinander ({r.n_e} gegen {r.n_star}), der Verlust ist trotzdem nur {prozent(r.verlust, 2)}: "
                        f"so lange Schlangen kommen bei dieser Auslastung kaum vor ({bed}).")
    if r.verlust >= Fraction(1, 10):
        return "warning", satz
    return "info", satz


def verdict_obergrenze(r: F.Naor, obergrenze: int) -> tuple:
    """E2: Obergrenze n_c gegen freien Beitritt: Wohlfahrt, Abgewiesene, Maut."""
    kt = F.kette(r.rho)
    if obergrenze >= r.n_e:
        return "info", (f"Eine Obergrenze von {obergrenze} wirkt nicht: die Kundschaft tritt von sich aus nur bis {r.n_e} Anwesende bei "
                        f"({_bedingung(r)}).")
    s_c = F.wohlfahrt(r.rho, r.a, obergrenze)
    pb_c, pb_e = kt.abgewiesen[obergrenze], kt.abgewiesen[r.n_e]
    hoch = r.a - obergrenze
    tief = max(Fraction(0), hoch - 1)
    if r.s_e > 0:
        aend = f"Wohlfahrt {vorzeichen(100 * (s_c - r.s_e) / r.s_e)} % gegenüber freiem Beitritt"
    else:
        aend = f"Wohlfahrt {zahl(s_c, 3)} statt {zahl(r.s_e, 3)} je Bedienzeit"
    return "info", (f"Obergrenze {obergrenze} statt {r.n_e}: {aend}, aber {prozent(pb_c)} statt {prozent(pb_e)} der Ankommenden gehen ohne Einkauf "
                    f"(verlorene Verkäufe der Filiale, ohne Marge gerechnet). Eine Maut von {zahl(tief / r.a, 2)} bis {zahl(hoch / r.a, 2)} R führt zur selben Schwelle wie diese Obergrenze; "
                    f"die Wohlfahrt oben gilt dann für die Kundschaft nur, wenn die Gebühr an sie zurückfließt ({_bedingung(r)}).")


def verdict_simulation(sim_frei: dict, sim_cap: dict, obergrenze: int, n_e: int, seed: int) -> tuple:
    """E2: ein Simulationslauf, Anteil der Beigetretenen, deren tatsächlicher Nutzen negativ ausfiel („bereuen“)."""
    ank = f"{sim_frei['ankuenfte']:,}".replace(",", ".")                  # nur die Zahl umformatieren, nie den ganzen Satz (Tausenderpunkt-Falle)
    kopf = f"In diesem Lauf (Zufalls-Seed {seed}, {ank} Ankünfte nach dem Einschwingen)"
    if obergrenze >= n_e:
        return "info", f"{kopf} bereuen {prozent(sim_frei['bereuen'])} der Beigetretenen ihren Einkauf (tatsächlicher Nutzen R − C·Verweilzeit negativ), ohne Obergrenze."
    return "info", (f"{kopf} bereuen {prozent(sim_frei['bereuen'])} der Beigetretenen ihren Einkauf (tatsächlicher Nutzen R − C·Verweilzeit negativ) bei freiem Beitritt, "
                    f"{prozent(sim_cap['bereuen'])} bei Obergrenze {obergrenze}.")


def verdict_aufzaehlung(r: F.Naor, s) -> tuple:
    """Aufzählung der Ketten (S(n), n = 0..50, Gleitkomma) gegen die Formel: gleiche beste Schwelle oder „nicht auflösbar“. `s` ist das Feld S(0..50)."""
    import slp_kette as K
    klein, gross = K.beste_schwellen(s)
    klein_eff = max(1, klein)
    if not K.aufloesbar(s, klein, r.n_star_gross > r.n_star):
        return "info", (f"Die Aufzählung in Gleitkomma kann hier die beste Schwelle nicht von ihren Nachbarn trennen (Unterschied unter {K.AUFLOESUNG:.0e}): "
                        f"nicht auflösbar. Die Formel in Brüchen entscheidet: n* = {r.n_star} ({_bedingung(r)}).")
    if klein_eff == r.n_star:
        gl = f" (gleich gut ist auch {gross})" if gross != klein else ""
        return "success", f"Die Aufzählung findet dieselbe beste Schwelle wie die Formel: n* = {r.n_star}{gl} ({_bedingung(r)})."
    return "error", f"Die Aufzählung findet n = {klein_eff}, die Formel n* = {r.n_star}: das darf nicht sein ({_bedingung(r)})."


def verdict_marge(r: F.Naor) -> tuple:
    """E3: will die Filiale dasselbe? (Eigene Modellerweiterung, kein Beleg, dass Filialen so entscheiden.)"""
    if r.kritisch is None:
        return "warning", "Für a < 1 tritt niemand bei, die Marge ändert daran nichts."
    k1, k2 = r.kritisch
    k = r.marge
    kopf = f"Mit einer Marge von {zahl(k, 2)}·R je Bedienung ist für Kundschaft und Filiale zusammen die Obergrenze {r.n_tot} am besten"
    if k == 0:
        kopf = f"Ohne Marge zählt die Filiale nur die Kundschaft: die beste Obergrenze ist n* = {r.n_tot}"
        mitte = f" (die Kundschaft hört von sich aus bei {r.n_e} auf)"
        art = "info"
    elif r.n_tot > r.n_e:
        mitte = f", das sind mehr Anwesende als die {r.n_e}, bei denen die Kundschaft von sich aus aufhört: für beide zusammen ist eine längere Schlange besser, als die Kundschaft von sich aus zulässt"
        art = "warning"
    elif r.n_tot == r.n_e:
        mitte = f": die Obergrenze greift nicht mehr, die Kundschaft stellt sich von selbst so an ({r.n_e}), wie es mit dieser Marge für beide am besten ist"
        art = "info"
    else:
        mitte = f" (ohne Marge {r.n_star}, ohne Obergrenze {r.n_e}): auch dann bleibt eine Obergrenze für beide besser als freier Beitritt, nur höher"
        art = "info"
    if k1 == 0:
        schwellen = "Schon ohne Marge greift die Obergrenze nicht (n* = n_e)."
    else:
        schwellen = (f"Erst ab einer Marge vom {zahl(k1, 2)}-Fachen des Kundennutzens greift die Obergrenze nicht mehr (Gleichstand bei genau diesem Wert); "
                     f"mehr Anwesende, als die Kundschaft von sich aus zulässt, sind für beide zusammen erst ab dem {zahl(k2, 2)}-Fachen besser")
    return art, f"{kopf}{mitte}. {schwellen} ({_bedingung(r)}; eigene Modellerweiterung)."


def verdict_anzeige(r: F.Naor) -> tuple:
    """E4: Länge zeigen oder verbergen: Kundenwohlfahrt und Verkäufe mit und ohne Anzeige."""
    x_e, s_ohne, _ = r.ohne_anzeige
    s_mit, v_mit = r.s_e, r.durchsatz_e
    unterschied = float(s_mit - s_ohne)
    if abs(unterschied) <= 1e-12:
        wohl = f"Die Kundenwohlfahrt ist mit und ohne Anzeige gleich ({zahl(s_mit, 3)})"
    elif unterschied > 0:
        wohl = f"Mit sichtbarer Länge ist die Kundenwohlfahrt höher ({zahl(s_mit, 3)} gegen {zahl(s_ohne, 3)})"
    else:
        wohl = f"Mit sichtbarer Länge ist die Kundenwohlfahrt niedriger ({zahl(s_mit, 3)} gegen {zahl(s_ohne, 3)})"
    d = float(v_mit - x_e)
    if abs(d) <= 1e-3:
        verk = f"die Verkäufe sind gleich ({zahl(v_mit, 3)} je Bedienzeit)"
    elif d < 0:
        verk = f"die Verkäufe sinken von {zahl(x_e, 3)} auf {zahl(v_mit, 3)} je Bedienzeit"
    else:
        verk = f"die Verkäufe steigen von {zahl(x_e, 3)} auf {zahl(v_mit, 3)} je Bedienzeit"
    return "info", (f"{wohl}, {verk}. Ob die Anzeige Verkäufe kostet, hängt an ρ und a, nicht an der Anzeige allein "
                    f"({_bedingung(r)}; ohne Anzeige tritt jede Ankunft mit derselben Wahrscheinlichkeit bei).")


# ---- Reiter 2: Auswertung der gefrorenen Zellen -----------------------------------------------------------------------------------------

def kleinste_differenz(zelle: dict) -> tuple:
    """(mittlere Differenz, n_kurz, n_lang) des Zustands mit der kleinsten mittleren Differenz."""
    z = min(zelle["zustaende"], key=lambda s: s[3])
    return z[3], z[0], z[1]


def vergleich_exakt(sim: dict, exakt: dict) -> list:
    """Zeilen [n_kurz, n_lang, exakt, Simulation, Standardfehler, z] für die Zustände, die in beiden Tabellen vorkommen (exakt: Wahrscheinlichkeit ≥ 1e-8)."""
    ex = {(a, b): d for a, b, _, d in exakt["zustaende"]}
    zeilen = []
    for a, b, _, m, se in sim["zustaende"]:
        if (a, b) in ex:
            zeilen.append([a, b, ex[(a, b)], m, se, (m - ex[(a, b)]) / se])
    return zeilen


def zaehlung_exakt(zeilen: list, grenze: float = 2.0) -> tuple:
    """(innerhalb von `grenze` Standardfehlern, alle) der Vergleiche Simulation gegen exakte Kette."""
    return sum(abs(z[5]) <= grenze for z in zeilen), len(zeilen)


def verdict_whitt(zelle: dict, name: str) -> tuple:
    """E5: ist die kürzere Schlange im Mittel immer die bessere? Aus einer gefrorenen Zelle (Verteilung, ρ)."""
    ank = f"{zelle['ankuenfte']:,}".replace(",", ".")                    # nur die Zahl umformatieren, nie den ganzen Satz (Tausenderpunkt-Falle)
    kopf = f"In dieser Messung ({zelle['laeufe']} Läufe zu je {ank} Ankünften, Zufalls-Seeds ab {C.WHITT_SEED}; {name}, ρ = {zahl(zelle['rho'], 2)} je Kasse)"
    m = len(zelle["zustaende"])
    gegen = zelle["gegenbeispiele"]
    fehl = f"Im Rückblick war die kürzere Schlange in {prozent(zelle['fehlgriff'])} (± {zahl(100 * zelle['fehlgriff_se'], 2)}) der Ankünfte mit ungleichen Schlangen die langsamere."
    if not gegen:
        d, a, b = kleinste_differenz(zelle)
        if d >= 0:
            return "info", (f"{kopf} ist die kürzere Schlange in allen {m} ausgewerteten Zuständen im Mittel besser (kleinste mittlere Differenz "
                            f"{zahl(d, 3)} bei {a} gegen {b} Anwesende). {fehl}")
        z = next(x for x in zelle["zustaende"] if x[0] == a and x[1] == b)
        negativ = sum(1 for x in zelle["zustaende"] if x[3] < 0)
        return "info", (f"{kopf} gibt es kein Gegenbeispiel (mittlere Differenz < 0 und z < −3) unter {m} ausgewerteten Zuständen; in {negativ} davon ist die mittlere "
                        f"Differenz aber negativ, am kleinsten {zahl(d, 3)} bei {a} gegen {b} Anwesende (z = {zahl(d / z[4], 1)}). {fehl}")
    schlimmster = min(gegen, key=lambda g: g[3])
    satz = (f"{kopf} ist in {len(gegen)} der {m} ausgewerteten Zustände die längere Schlange im Mittel schneller (mittlere Differenz < 0 und z < −3), "
            f"am deutlichsten bei {schlimmster[0]} gegen {schlimmster[1]} Anwesende ({zahl(schlimmster[3], 2)}).")
    u = zelle.get("umkehr")
    if u:
        satz += (f" Die einfache Umkehrregel „in diesen Zuständen die längere Schlange nehmen“ ändert die mittlere Wartezeit um "
                 f"{vorzeichen(100 * u['unterschied'] / u['jsq'], 2)} % (± {zahl(100 * u['unterschied_se'] / u['jsq'], 2)}; Auswahl und Bewertung auf getrennten Zufalls-Seeds) "
                 f"und betrifft {prozent(u['umgekehrt'], 2)} der Ankünfte.")
    return "warning", f"{satz} {fehl} Ein Gegenbeispiel im Erwartungswert je Zustand ist noch kein großer Gewinn."


def whitt_uebersicht(rho: float) -> list:
    """Zeilen je Verteilung bei diesem ρ: Name, cv², Zahl ausgewerteter Zustände, Zahl Gegenbeispiele, Änderung der Wartezeit durch die Umkehr in %, Rückblick-Fehlgriff."""
    import slp_zufall as Z
    zeilen = []
    for z in Fz.zellen_zu_rho(rho):
        u = z.get("umkehr")
        zeilen.append({"Verteilung": C.VERTEILUNG_NAMEN[z["vt"]], "cv²": round(Z.cv2_von(z["vt"]), 2), "Zustände": len(z["zustaende"]),
                       "Gegenbeispiele": len(z["gegenbeispiele"]),
                       "Umkehr (% der Wartezeit)": None if not u else round(100 * u["unterschied"] / u["jsq"], 2),
                       "Fehlgriff im Rückblick (%)": round(100 * z["fehlgriff"], 1)})
    return zeilen


# ---- Datenaufbereitung für die Bilder ----------------------------------------------------------------------------------------------------

def verlauf(r: F.Naor, marge=0) -> dict:
    """S(n) und Abweisung p_n für n = 1..50 als Gleitkomma für die Abbildungen."""
    s = F.wohlfahrtsreihe(r.rho, r.a, marge)
    kt = F.kette(r.rho)
    return {"n": list(range(1, C.NMAX + 1)), "S": [float(x) for x in s[1:]], "abgewiesen": [float(x) for x in kt.abgewiesen[1:]]}


def gesamt_kurve(r: F.Naor, ks) -> list:
    """n_tot für eine Liste von Margen k (Anteile von R)."""
    return F.gesamt_schwellen_kurve(r.rho, r.a, ks)


def raster_matrix() -> tuple:
    """(ρ-Werte, a-Werte, Matrix der Verluste in Prozent) für die Abbildung in E1."""
    rho = C.RASTER_RHO
    a = C.RASTER_A
    v = F.verlust_raster(rho, a)
    return rho, a, np.array([[v[(r, x)] for x in a] for r in rho])


def raster_kennzahlen() -> dict:
    """Zahlen über das Raster aus E1: Halbzahl-Raster (a = 1,5 / 2,5 / …) und die ganzzahligen Ergänzungen (a = 2, 3, 4) getrennt, weil bei ganzzahligem a
    Gleichstand-nahe Schwellen liegen und der Verlust dort anders aussieht."""
    rho, a, m = raster_matrix()
    halb = [j for j, x in enumerate(a) if x in C.RASTER_A_HALB]
    ganz = [j for j, x in enumerate(a) if x in C.RASTER_A_GANZ]
    sub = m[:, halb]
    i, j = np.unravel_index(int(np.argmax(sub)), sub.shape)
    gi, gj = np.unravel_index(int(np.argmax(m[:, ganz])), m[:, ganz].shape)
    return {"zellen_halb": int(sub.size), "minimum_halb": float(sub.min()), "maximum_halb": float(sub.max()),
            "rho_maximum": rho[i], "a_maximum": a[halb[j]], "ab_zehn": int((sub >= 10).sum()),
            "maximum_ganz": float(m[:, ganz].max()), "rho_ganz": rho[gi], "a_ganz": a[ganz[gj]]}


def verdict_raster() -> tuple:
    """E1: der Verlust über das Raster (Auslastung × Wartebereitschaft), exakt gerechnet; Aussage nur für das Halbzahl-Raster."""
    k = raster_kennzahlen()
    return "info", (f"Auf dem Raster mit halbzahligem a ({k['zellen_halb']} Zellen aus {len(C.RASTER_RHO)} Auslastungen und {len(C.RASTER_A_HALB)} Wartebereitschaften, exakt gerechnet) "
                    f"liegt der Verlust zwischen {zahl(k['minimum_halb'], 2)} % und {zahl(k['maximum_halb'], 1)} % (am größten bei ρ = {kurz(k['rho_maximum'])} "
                    f"und a = {kurz(k['a_maximum'])}); in {k['ab_zehn']} Zellen ist er mindestens 10 %. Bei ganzzahligem a = 2, 3, 4 (dort ist n_e = a, die Kundschaft tritt bei Gleichstand noch bei) "
                    f"liegt der größte Wert bei {zahl(k['maximum_ganz'], 1)} % (ρ = {kurz(k['rho_ganz'])}, a = {kurz(k['a_ganz'])}).")
