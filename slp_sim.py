"""Simulationen: (1) Beitritt mit Obergrenze an einer Kasse (Reiter 1, E2) und (2) zwei Kassen mit Wahl nach Köpfen und gegenfaktischer Wartezeit (Reiter 2).

Beide Läufe sind Ereignislisten über vorgezogene Zufallsströme (`slp_zufall`); die Funktionen nehmen die Ströme als Eingabe, damit eine Mini-Instanz von
Hand nachgerechnet werden kann (tests/test_handbeispiele.py, H5)."""

import warnings
from collections import deque

import numpy as np

import slp_constants as C
import slp_zufall as Z
from slp_rng import exponential, schluessel

# ---- Reiter 1: eine Kasse, Obergrenze n ------------------------------------------------------------------------------------------------------


def beitritt_lauf(t, s, a: float, n: int, einschwing: int = 0):
    """Eine Kasse (FCFS), Ankunftszeiten t, Bedienzeiten s. Wer bei einer Ankunft schon n Anwesende findet, geht (Obergrenze n).

    Gibt je Ankunft zurück: beigetreten (Wahrheitswert) und Verweilzeit (Wartezeit plus Bedienzeit, 0 bei Abweisung). Die ersten `einschwing` Ankünfte
    laufen mit (leerer Start), werden von den Auswertungen aber nicht gezählt."""
    abgang = deque()
    letzte = 0.0
    beigetreten = [False] * len(t)
    verweil = [0.0] * len(t)
    for k, tk in enumerate(t):
        while abgang and abgang[0] <= tk:
            abgang.popleft()
        if len(abgang) >= n:
            continue
        start = tk if tk > letzte else letzte
        letzte = start + s[k]
        abgang.append(letzte)
        beigetreten[k] = True
        verweil[k] = letzte - tk
    return np.array(beigetreten), np.array(verweil)


def beitritt_auswertung(rho: float, a: float, n: int, ankuenfte: int, seed: int) -> dict:
    """Ein Lauf mit `ankuenfte` Ankünften: geschätzte Wohlfahrt je Zeit mit Standardfehler (Blöcke), abgewiesener Anteil, Durchsatz, Anteil Bereuender.

    Wohlfahrt je Zeit = (a·Beigetretene − Summe der Verweilzeiten) / Zeitspanne (μ = C = 1). Die ersten 5 % der Ankünfte zählen nicht."""
    ia = exponential(schluessel(seed, C.SIM_SEED_ZWECK, Z.ZWECK_NAOR_ANKUNFT), ankuenfte)
    s = exponential(schluessel(seed, C.SIM_SEED_ZWECK, Z.ZWECK_NAOR_BEDIENUNG), ankuenfte)
    t = np.cumsum(ia) / rho
    join, w = beitritt_lauf(t.tolist(), s.tolist(), a, n)
    k0 = int(C.SIM_EINSCHWING * ankuenfte)
    grenzen = np.linspace(k0, ankuenfte, C.SIM_BLOECKE + 1).astype(int)
    werte = []
    for lo, hi in zip(grenzen[:-1], grenzen[1:]):
        dauer = t[hi - 1] - t[lo - 1]
        werte.append((a * join[lo:hi].sum() - w[lo:hi].sum()) / dauer)
    werte = np.array(werte)
    j, wj = join[k0:], w[k0:]
    return {
        "wohlfahrt": float(werte.mean()), "se": float(werte.std(ddof=1) / np.sqrt(len(werte))),
        "abgewiesen": float(1.0 - j.mean()), "durchsatz": float(rho * j.mean()),
        "bereuen": float((a - wj[j] < 0).mean()) if j.any() else 0.0, "ankuenfte": int(ankuenfte - k0),
    }


# ---- Reiter 2: zwei Kassen, Wahl nach Köpfen ---------------------------------------------------------------------------------------------------


def zwei_spuren(t, s, u, einschwing: int, cap: int = C.WHITT_CAP, umkehr=frozenset()):
    """Zwei FCFS-Kassen, je eine Schlange, kein Wechseln. Wahl nach der Zahl der Anwesenden (Gleichstand: Münzwurf mit u < 1/2 → Kasse 1).

    Bei jeder Ankunft mit ungleichen Schlangen wird **gegenfaktisch** die Wartezeit (Zeit bis zum Beginn der eigenen Bedienung) in beiden Schlangen
    festgehalten: die eigene Wahl ändert sie für die Ankunft nicht, spätere Ankünfte stören bei FCFS nicht. Aufgezählt nach (n_kurz, n_lang) mit n_lang ≤ cap.
    `umkehr`: Menge von Zuständen (n_kurz, n_lang), in denen die LÄNGERE Schlange genommen wird (nur für die Bewertung der Umkehr, E5).

    Rückgabe: dict mit cnt, summe, quadrate (je (cap+1)×(cap+1)), n_diff (Ankünfte mit ungleichen Schlangen nach dem Einschwingen), fehlgriffe
    (davon im Rückblick: die kürzere Schlange hatte die längere Wartezeit), wartesumme (Wartezeit der tatsächlichen Wahl, über alle gezählten Ankünfte),
    gezaehlt, umgekehrt."""
    d1, d2 = deque(), deque()
    ende1 = ende2 = 0.0
    cnt = [[0] * (cap + 1) for _ in range(cap + 1)]
    summe = [[0.0] * (cap + 1) for _ in range(cap + 1)]
    quad = [[0.0] * (cap + 1) for _ in range(cap + 1)]
    n_diff = fehl = gezaehlt = umgekehrt = 0
    wartesumme = 0.0
    for k, tk in enumerate(t):
        while d1 and d1[0] <= tk:
            d1.popleft()
        while d2 and d2[0] <= tk:
            d2.popleft()
        n1, n2 = len(d1), len(d2)
        w1 = ende1 - tk if ende1 > tk else 0.0
        w2 = ende2 - tk if ende2 > tk else 0.0
        zaehlt = k >= einschwing
        if zaehlt and n1 != n2:
            if n1 < n2:
                kurz_w, lang_w, a, b = w1, w2, n1, n2
            else:
                kurz_w, lang_w, a, b = w2, w1, n2, n1
            diff = lang_w - kurz_w
            n_diff += 1
            if kurz_w > lang_w:
                fehl += 1
            if b <= cap:
                cnt[a][b] += 1
                summe[a][b] += diff
                quad[a][b] += diff * diff
        if n1 < n2:
            wahl1 = True
        elif n1 > n2:
            wahl1 = False
        else:
            wahl1 = u[k] < 0.5
        if umkehr and n1 != n2 and (min(n1, n2), max(n1, n2)) in umkehr:
            wahl1 = not wahl1
            if zaehlt:
                umgekehrt += 1
        if zaehlt:
            wartesumme += w1 if wahl1 else w2
            gezaehlt += 1
        if wahl1:
            ende1 = (tk if tk > ende1 else ende1) + s[k]
            d1.append(ende1)
        else:
            ende2 = (tk if tk > ende2 else ende2) + s[k]
            d2.append(ende2)
    return {"cnt": np.array(cnt), "summe": np.array(summe), "quadrate": np.array(quad), "n_diff": n_diff, "fehlgriffe": fehl,
            "wartesumme": wartesumme, "gezaehlt": gezaehlt, "umgekehrt": umgekehrt}


def whitt_zelle(name: str, rho: float, laeufe: int = C.WHITT_LAEUFE, ankuenfte: int = C.WHITT_ANKUENFTE, einschwing: int = C.WHITT_EINSCHWING,
                seed0: int = C.WHITT_SEED) -> dict:
    """Mehrere unabhängige Läufe einer Zelle (Verteilung, ρ) und die Auswertung je Zustand.

    Je Zustand mit mindestens C.WHITT_MIN_BEOB Beobachtungen: mittlere Differenz (Wartezeit der längeren minus der kürzeren Schlange), Standardfehler
    über die Läufe (Läufe mit mindestens 30 Beobachtungen im Zustand) und z = Mittel / Standardfehler. Ein Gegenbeispiel ist ein Zustand mit mittlerer
    Differenz < 0 und z < −3."""
    erg = []
    for r in range(laeufe):
        t, s, u = Z.ziehungen(name, rho, seed0 + r, ankuenfte)
        erg.append(zwei_spuren(t.tolist(), s.tolist(), u.tolist(), einschwing))
    cnt = np.array([e["cnt"] for e in erg], dtype=float)                # Läufe × (cap+1) × (cap+1)
    summe = np.array([e["summe"] for e in erg])
    gesamt = cnt.sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)            # Zustände mit weniger als zwei brauchbaren Läufen haben keinen Standardfehler (NaN, werden aussortiert)
        je_lauf = summe / cnt
        mittel = summe.sum(axis=0) / np.where(gesamt > 0, gesamt, np.nan)
        genug = np.sum(cnt >= 30, axis=0)
        se = np.nanstd(np.where(cnt >= 30, je_lauf, np.nan), axis=0, ddof=1) / np.sqrt(genug)
    n_diff = sum(e["n_diff"] for e in erg)
    fehl_anteile = np.array([e["fehlgriffe"] / e["n_diff"] for e in erg])
    zustaende = []
    cap = C.WHITT_CAP
    for a in range(cap + 1):
        for b in range(a + 1, cap + 1):
            if gesamt[a, b] >= C.WHITT_MIN_BEOB and np.isfinite(se[a, b]) and se[a, b] > 0:
                zustaende.append([a, b, int(gesamt[a, b]), float(mittel[a, b]), float(se[a, b])])
    return {"zustaende": zustaende, "n_diff": int(n_diff), "fehlgriff": float(fehl_anteile.mean()),
            "fehlgriff_se": float(fehl_anteile.std(ddof=1) / np.sqrt(len(fehl_anteile))), "laeufe": laeufe, "ankuenfte": ankuenfte}


def gegenbeispiele(zustaende, z_grenze: float = C.WHITT_Z_GRENZE, ab_kurz: int = 1) -> list:
    """Zustände (n_kurz ≥ 1) mit mittlerer Differenz < 0 und z < z_grenze, als Liste [a, b, beob, mittel, se, z].

    Bei n_kurz = 0 wartet die Ankunft in der leeren Schlange nicht (Wartezeit 0), die Differenz kann dort nicht negativ sein."""
    aus = []
    for a, b, n, m, se in zustaende:
        if a >= ab_kurz and m < 0 and m / se < z_grenze:
            aus.append([a, b, n, m, se, m / se])
    return aus


def umkehr_gewinn(name: str, rho: float, zustaende, laeufe: int = C.WHITT_LAEUFE, ankuenfte: int = C.WHITT_ANKUENFTE,
                  einschwing: int = C.WHITT_EINSCHWING, seed0: int = C.UMKEHR_SEED) -> dict:
    """Bewertung der einfachen Umkehrregel „in diesen Zuständen die längere Schlange nehmen“ gegen die Wahl nach Köpfen (JSQ).

    Paarweise mit denselben Zufallszahlen, auf anderen Zufalls-Seeds als die Auswahl der Zustände. Rückgabe: mittlere Wartezeit je Ankunft bei JSQ, Unterschied
    (Umkehr minus JSQ) mit Standardfehler über die Läufe, Anteil der Ankünfte, die umgekehrt werden."""
    menge = frozenset((int(a), int(b)) for a, b in zustaende)
    basis, diffs, anteile = [], [], []
    for r in range(laeufe):
        t, s, u = Z.ziehungen(name, rho, seed0 + r, ankuenfte)
        tl, sl, ul = t.tolist(), s.tolist(), u.tolist()
        b = zwei_spuren(tl, sl, ul, einschwing)
        m = zwei_spuren(tl, sl, ul, einschwing, umkehr=menge)
        basis.append(b["wartesumme"] / b["gezaehlt"])
        diffs.append(m["wartesumme"] / m["gezaehlt"] - b["wartesumme"] / b["gezaehlt"])
        anteile.append(m["umgekehrt"] / m["gezaehlt"])
    diffs = np.array(diffs)
    return {"jsq": float(np.mean(basis)), "unterschied": float(diffs.mean()), "unterschied_se": float(diffs.std(ddof=1) / np.sqrt(len(diffs))),
            "umgekehrt": float(np.mean(anteile)), "laeufe": laeufe, "ankuenfte": ankuenfte}
