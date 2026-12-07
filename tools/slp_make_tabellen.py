"""Rechnet die zwei eingefrorenen Tabellen der Demo mit demselben Code wie die App.

    python tools/slp_make_tabellen.py            # beide schreiben
    python tools/slp_make_tabellen.py whitt      # nur eine (whitt, exakt)
    python tools/slp_make_tabellen.py --check    # neu rechnen und mit den Dateien vergleichen (Zahlen relativ 1e-9, Zählungen exakt),
                                                 # Rückgabewert 1 bei Abweichung

whitt: je (Verteilung, ρ) 10 Läufe zu je 600 000 Ankünften (Einschwingen 20 000), Zufalls-Seeds ab 8100; bei Zweipunkt-Verteilungen mit Gegenbeispielen
zusätzlich die Bewertung der einfachen Umkehrregel auf anderen Zufalls-Seeds (ab 9100), paarweise mit denselben Zufallszahlen.
exakt: die abgeschnittene Kette mit zwei Phasen (hyperexponentiell) für ρ = 0,5 / 0,8 / 0,9 und cv² = 1 / 4 / 10.
Auf anderen Plattformen können sich letzte Stellen der Simulationszahlen unterscheiden (Logarithmen und Kosinus aus numpy)."""

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import slp_constants as C  # noqa: E402
import slp_exakt as X  # noqa: E402
import slp_sim as S  # noqa: E402

DATEIEN = {"whitt": "slp_tab_whitt.json", "exakt": "slp_tab_exakt.json"}


def melden(text):
    print("  " + text, flush=True)


def whitt():
    zellen = []
    for vt in C.WHITT_VERTEILUNGEN:
        for rho in C.WHITT_RHO:
            t0 = time.perf_counter()
            z = S.whitt_zelle(vt, rho)
            gegen = S.gegenbeispiele(z["zustaende"])
            zelle = {"vt": vt, "rho": rho, **z, "gegenbeispiele": gegen, "umkehr": None}
            if vt in C.ZWEIPUNKT and gegen:
                zelle["umkehr"] = S.umkehr_gewinn(vt, rho, [(g[0], g[1]) for g in gegen])
            zellen.append(zelle)
            melden(f"{vt} rho={rho}: {len(z['zustaende'])} Zustände, {len(gegen)} Gegenbeispiele ({time.perf_counter() - t0:.0f} s)")
    parameter = {"laeufe": C.WHITT_LAEUFE, "ankuenfte": C.WHITT_ANKUENFTE, "einschwing": C.WHITT_EINSCHWING, "zufalls_seed": C.WHITT_SEED,
                 "zufalls_seed_umkehr": C.UMKEHR_SEED, "cap": C.WHITT_CAP, "min_beobachtungen": C.WHITT_MIN_BEOB, "z_grenze": C.WHITT_Z_GRENZE}
    return {"parameter": parameter, "zellen": zellen}


def exakt():
    zellen = []
    for (rho, cv2), nmax in C.EXAKT_FAELLE.items():
        t0 = time.perf_counter()
        z = X.zelle_exakt(rho, cv2, nmax)
        kleinste = X.kleinste_differenz(z)
        zellen.append({"rho": rho, "cv2": cv2, "nmax": nmax, "rand": z["rand"], "verweilzeit": z["verweilzeit"],
                       "kleinste": list(kleinste), "zustaende": X.zustands_tabelle(z)})
        melden(f"rho={rho} cv2={cv2} nmax={nmax}: Rand {z['rand']:.2e}, kleinste Differenz {kleinste[0]:.4f} ({time.perf_counter() - t0:.0f} s)")
    return {"parameter": {"p_min": 1e-8, "a_max": 8, "b_max": 12}, "zellen": zellen}


RECHNER = {"whitt": whitt, "exakt": exakt}


def abweichungen(neu, alt, pfad="", tol=1e-9):
    if isinstance(neu, dict):
        if set(neu) != set(alt):
            return [f"{pfad}: Schlüssel {sorted(set(neu) ^ set(alt))}"]
        return [f for k in neu for f in abweichungen(neu[k], alt[k], f"{pfad}/{k}", tol)]
    if isinstance(neu, list):
        if len(neu) != len(alt):
            return [f"{pfad}: Länge {len(neu)} gegen {len(alt)}"]
        return [f for i, (a, b) in enumerate(zip(neu, alt)) for f in abweichungen(a, b, f"{pfad}/{i}", tol)]
    if isinstance(neu, float) or isinstance(alt, float):
        return [] if math.isclose(neu, alt, rel_tol=tol, abs_tol=1e-9) else [f"{pfad}: {neu!r} gegen {alt!r}"]
    return [] if neu == alt else [f"{pfad}: {neu!r} gegen {alt!r}"]


def main(argv):
    pruefen = "--check" in argv
    namen = [a for a in argv if a in DATEIEN] or list(DATEIEN)
    schlecht = 0
    for name in namen:
        t = time.perf_counter()
        neu = json.loads(json.dumps(RECHNER[name]()))
        ziel = ROOT / DATEIEN[name]
        if pruefen:
            fehler = abweichungen(neu, json.loads(ziel.read_text(encoding="utf-8")))
            schlecht += bool(fehler)
            print(f"{ziel.name}: {'gleich' if not fehler else f'{len(fehler)} Abweichungen, z. B. {fehler[:3]}'} ({time.perf_counter() - t:.0f} s)")
        else:
            ziel.write_text(json.dumps(neu, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
            print(f"{ziel.name} geschrieben ({time.perf_counter() - t:.0f} s)")
    return 1 if schlecht else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
