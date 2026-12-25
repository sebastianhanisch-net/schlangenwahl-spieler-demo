# Jeder rechnet richtig, die Schlange ist trotzdem zu lang – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-schlangenwahl-spieler-demo.streamlit.app/)**

Fall-Demo für die Website „Sebastian Hanisch – Operations Research und Machine Learning“ (`demos.html`), Seite „Handel und Filiale“. **Anwendungsbeispiel, keine Beratung; alle Daten sind erfunden.** Eine erfundene Filiale hat eine geöffnete Kasse; die Kundschaft sieht, wie viele Menschen anwesend sind, und entscheidet einzeln, ob sie sich anstellt. Zwei Reiter: **Anstellen oder gehen** (eine Kasse, Beitritt nach sichtbarer Länge, Modell von Naor) und **Welche Schlange?** (zwei Kassen, Wahl nach Köpfen, gegenfaktische Wartezeit). Rechenwege: Formeln in exakten Brüchen, Aufzählung der Ketten, Simulation (live) und eingefrorene Messtabellen mit einer exakten Kette als Gegenprobe.

## Warum dieses Problem

Jeder, der sich anstellt, rechnet richtig: er bezahlt seine eigene Wartezeit. Die zusätzliche Wartezeit aller, die nach ihm kommen, bezahlt er nicht. Die **Selbstoptimierung (self-optimization)** stellt sich deshalb mindestens so weit an, auf dem Raster meist weiter (152 von 169 Zellen), als es für alle zusammen am besten wäre (**Sozialoptimum**). Die Demo misst, wie weit die beiden Schwellen auseinanderliegen, was die beste **Obergrenze** an abgewiesener Kundschaft kostet (Naor erreicht dieselbe Schwelle mit einer Gebühr, der Maut) und wann das Argument nicht gilt: „zu lang“ gilt hier für die **Wohlfahrt der Kundschaft** bei sichtbarer Länge, gleichen Kunden und Bedienung nach Ankunft. Wie groß der Verlust ist, hängt stark an der Auslastung: bei gleichem Abstand der Schwellen (n_e − n\* = 5) reicht er auf dem Raster von 0 bis 84 %. Der zweite Reiter fragt bei zwei Kassen, ob „die kürzere Schlange nehmen“ stimmt.

## Befunde und Korrekturen gegenüber dem Plan

Gegenüber `PLAN-spieler.md` (mit der Nachprüfung vom 2026-12-06) gilt:

* **Verlust bis ρ = 0,5:** „höchstens 3,1 %“ gilt nur auf dem Raster mit halbzahligem a (a = 1,5 / 2,5 / …). Bei ganzzahligem a ist die Kundschaft bei Gleichstand noch beigetreten: ρ = 0,5, a = 2 gibt 14,29 % (n_e = 2, n\* = 1). Die App sagt die Bedingung dazu (`slp_evaluation.verdict_raster`).
* **Abgewiesen:** 5,95 % bei freiem Beitritt (nicht 6,0 %) gegen 16,02 % bei Obergrenze 4 (ρ = 0,9, a = 9,5).
* **Marge der Filiale:** zwei Schwellen statt einer. k₁ = (f(n_e − 1) − a)/a: darüber greift die Obergrenze nicht mehr (n_tot ≥ n_e); k₂ = (f(n_e) − a)/a: erst darüber sind für Kundschaft und Filiale zusammen mehr Anwesende besser, als die Kundschaft von sich aus zulässt. Beide stehen in App und Test.
* **Whitt-Grenze:** nur als gemessenes Raster, nicht als Regel „ab Verhältnis 91“: In den drei gemessenen Fällen mit Gegenbeispielen ordnet das Verhältnis die Zahl der Gegenbeispiele nicht (die Wahrscheinlichkeit der langen Bedienung und die Streuung cv² unterscheiden sich ebenfalls; welche Größe entscheidet, ist nicht geprüft). Der Gewinn der Umkehr ist der einer einfachen Regel, keine Obergrenze für die beste Politik. Lognormal gibt es hier nur für cv 2 und 5; „bis cv 12 nicht nachweisbar“ steht nicht in der Demo.
* **Neu gemessen, andere Stellen als im Plan** (eigener Generator, andere Zufalls-Seeds, mindestens 3.000 Beobachtungen je Zustand): Gegenbeispiele bei Zweipunkt (0,1 / 9,1) und ρ = 0,5: 3 Zustände (Plan: 4); Gewinn der Umkehr dort −0,50 % ± 0,05 (Plan: höchstens −0,67 %); größter Gewinn −2,99 % ± 0,07 (Plan: −3,04 %); Rückblick-Fehlgriff exponentiell 6,69 / 18,35 / 25,38 / 31,14 % (Plan: 6,7 / 18,4 / 25,5 / 31,3 %); Bereuen im Beispiellauf 7,9 % (Plan: 7,8 %, anderer Zufalls-Seed).
* **Nicht gebaut:** Reiter 3 (zwei Kunden, Ankunftszeit; zurückgestellt, Entscheidung des Nutzers 2026-12-06), PDF-Export, Lognormal bei cv 0,5 / 3 / 8 / 12, Zweipunkt mit Verhältnis 14 und 46 (der Plan nennt sie, die Demo misst die vier Zweipunkt-Fälle 11 / 91 / 181 / 991).

## Modell

Reiter 1 hat die zehn Annahmen von Naor (App, Expander „Annahmen, Grenzen und bekannte Probleme“): Poisson-Ankünfte, **eine** Bedienstelle, exponentielle Bedienzeit, fester Nutzen R, Kostensatz C je Zeit im System, risikoneutral, gleiche Kunden, R·μ ≥ C, Reihenfolge der Ankunft, Beitritt unwiderruflich, sichtbare Länge. Normiert: μ = 1 und C = 1, ρ = λ/μ (Auslastungsangebot; ρ ≥ 1 ist erlaubt, die Schlange bleibt wegen der Schwelle endlich), a = R·μ/C (Wartebereitschaft in mittleren Bedienzeiten). Die **Schwelle n** ist die höchste Zahl Anwesender nach dem Beitritt (die Person an der Kasse zählt mit); die Kundschaft tritt bei einer Ankunft mit q Anwesenden bei, wenn a − (q + 1) ≥ 0 gilt (Gleichstand tritt bei), also n_e = ⌊a⌋. Die Wohlfahrt je Zeit S(n) = λ(1 − p_n)·R − C·L_n zählt keine Zahlungen; je Kunde statt je Zeit wäre n = 1 immer am besten (Handbeispiel H2).

* **Beste Schwelle:** S(n + 1) − S(n) hat das Vorzeichen von a − f(n), f(n) = Σ (n + 1 − i)·ρ^i (i = 0..n). f wächst streng, S ist eingipflig, n\* ist das **kleinste** n mit f(n) ≥ a (bei f(n\*) = a sind zwei Schwellen gleich gut). Wegen f(n) ≥ n + 1 gilt n\* ≤ n_e. Strikt (n\* < n_e) gilt das genau dann, wenn f(n_e − 1) ≥ a und a > 1 (bei a = 1 ist n\* = n_e = 1, weil n\* ≥ 1 gilt).
* **Maut und Obergrenze:** jede Maut aus (a − n − 1, a − n] wirkt wie die harte Obergrenze n; wer abgewiesen wird, geht ohne Einkauf. Gleich sind beide in der Summe S(n), in der Zahlungen nicht zählen; die Kundschaft allein steht mit einer Maut in der Stoßzeit (ρ = 0,9, a = 9,5) schlechter da als bei freiem Beitritt (höchstens 1,99 gegen 4,39 je Bedienzeit), solange sie das Geld nicht zurückbekommt. Verlust = (S(n\*) − S(n_e))/S(n\*), Gewinn der Obergrenze = (S(n\*) − S(n_e))/S(n_e): zwei Bezüge, beide stehen in der App mit Namen.
* **Marge der Filiale (eigene Modellerweiterung, ohne Literaturbeleg):** zählt die Gesamtrechnung zusätzlich k·R je Bedienung, gilt dieselbe Formel mit a(1 + k).
* **Unsichtbare Länge:** jeder tritt mit derselben Wahrscheinlichkeit bei, Gleichgewicht x_e = min(ρ, 1 − 1/a).
* **Reiter 2:** zwei Kassen, je eine Schlange, Ankunftsrate 2ρ, Bedienzeit mit Mittel 1, FCFS, kein Wechseln, Wahl nach der Zahl der Anwesenden (Gleichstand: Münzwurf). Wartezeit = Zeit bis zum Beginn der eigenen Bedienung, gegenfaktisch in beiden Schlangen aus demselben Pfad. Ein **Gegenbeispiel** ist ein Zustand (n_kurz ≥ 1) mit mittlerer Differenz (längere minus kürzere Schlange) < 0 und z < −3 bei mindestens 3.000 Beobachtungen.

Die vollständige Formulierung steht im 📐-Expander der App.

## Methodik

| Verfahren | Wofür | Wo |
|---|---|---|
| Formeln in exakten Brüchen (`fractions`) | alle Zahlen in Reiter 1 | `slp_formeln.py` |
| Aufzählung der Ketten M/M/1/n, n = 0..50, aus den globalen Bilanzgleichungen (lineares System) | zweiter Rechenweg, eigener Tab mit Button | `slp_kette.py` |
| Simulation einer Kasse (Obergrenze, „Bereuen“) | Live in der App, mit Zufalls-Seed | `slp_sim.py` |
| Simulation zweier Kassen mit gegenfaktischer Wartezeit | eingefrorene Tabelle (10 Läufe zu je 600.000 Ankünften je Zelle) | `slp_sim.py`, `tools/slp_make_tabellen.py` |
| Exakte Kette mit zwei Phasen (hyperexponentiell), dünnbesetztes lineares System | Gegenprobe für exponentielle und hyperexponentielle Zellen | `slp_exakt.py` |
| SplitMix64, vektorisiert (numpy), je Zweck ein eigener Strom | Zufall; gleiche Ankünfte und Münzwürfe bei anderer Verteilung | `slp_rng.py`, `slp_zufall.py` |

Die Vorlage `rng_splitmix64_exact.py` rechnet Logarithmen mit `decimal`; das brauchte bei einer einmaligen Messung auf dem Entwicklungsrechner rund 43 µs je exponentieller Ziehung (nicht Teil der Tests) und wäre für Millionen Zahlen zu langsam. Die Ganzzahlfolge ist dieselbe (Test gegen eine Schulbuchfassung); die Gleitkomma-Umformungen kommen aus numpy, deshalb sind Simulationszahlen in den Tests **Bänder**, auf anderen Plattformen können letzte Stellen abweichen.

## Befunde (gemessen, keine Behauptungen)

Reiter 1 ist exakt gerechnet (kein Zufalls-Seed); Reiter 2 liest eingefrorene Messungen. Alle Zahlen sind Modellrechnung mit erfundenen Parametern; die Tests stehen in `tests/test_claims.py` (Funktion `test_kNN_…`), sofern keine andere Datei steht.

| Frage | Befund | Test |
|---|---|---|
| Liegt die Schwelle der Kundschaft über der besten? | Auf dem Raster (ρ 0,1 bis 5, a 1,5 bis 49,5 mit 2 / 3 / 4, 169 Zellen) gilt n_m ≤ n\* ≤ n_e in 169 Zellen, n\* < n_e in 152, n_m < n\* in 96; 4 Zellen mit Gleichstand (die kleinste optimale Schwelle gilt). Die Ordnung n_m ≤ n\* ist gezählt, nicht bewiesen. | `test_k6_…`, `test_oracle_naor.py::test_ordnung_…` |
| Stoßzeit (ρ = 0,9, a = 9,5)? | n_e = 9, n\* = 4, n_m = 2; Wohlfahrt 4,395 gegen 5,390; Verlust 18,46 %, Gewinn der Obergrenze 22,64 % | `test_k1_…` |
| Was kostet die Obergrenze? | Abgewiesen 5,95 % bei freiem Beitritt, 16,02 % bei Obergrenze 4; eine Maut von 0,47 bis 0,58 R wirkt wie diese Obergrenze | `test_k1_…`, `test_oracle_naor.py::test_maut_wirkt_wie_obergrenze` |
| Weitere Beispielzellen | ρ = 0,5, a = 3,5: 3 / 2, Verlust 3,08 %; ρ = 0,5, a = 19,5: 19 / 10, Verlust 0,0069 % bei 0,049 % Abgewiesenen; ρ = 1,2, a = 9,5: 9 / 3, Verlust 46,57 %; ρ = 0,95, a = 19,5: 19 / 6, Verlust 24,6 %, abgewiesen 2,9 % und 12,2 % | `test_k2_…`, `test_k18_…` |
| Wie groß ist der Verlust über das Raster? | Raster mit halbzahligem a (130 Zellen): 0,00 % bis 98,4 % (am größten bei ρ = 5, a = 49,5), in 73 Zellen mindestens 10 %; Median je ρ: 0,03 % (0,5), 14,28 % (0,9), 81,72 % (3). Bei ganzzahligem a = 2, 3, 4: größter Wert 90,3 %; ρ = 0,5, a = 2: 14,29 % | `test_k5_…` |
| Will die Filiale dasselbe? (eigene Modellerweiterung) | Stoßzeit: k₁ = 2,67, k₂ = 3,36 (in Anteilen von R); mit k = 4 ist n_tot = 10 > n_e = 9. In neun Zellen (ρ 0,5 / 0,9 / 0,95, a 4,5 / 9,5 / 19,5) liegt k₂ zwischen 0,79 und 7,01 | `test_k8_…`, `test_k17_…` |
| Länge zeigen? | Stoßzeit: Kundenwohlfahrt 4,395 mit gegen 0 ohne Anzeige, Verkäufe 0,846 mit gegen 0,895 ohne. Über 21 Zellen (ρ 0,5 bis 2, a 4,5 / 9,5 / 19,5): Kundenwohlfahrt mit Anzeige nie niedriger (21 von 21), Verkäufe höher in 12, niedriger in 9: das Vorzeichen hängt an ρ und a | `test_k9_…`, `test_k16_…` |
| Beispiellauf einer Kasse (Zufalls-Seed 7001, 100.000 Ankünfte, 95.000 gezählt) | Wohlfahrt 4,35 ± 0,03 bei freiem Beitritt, 5,37 ± 0,02 bei Obergrenze 4; Bereuen 7,9 % gegen 0,4 %; Abgewiesen 6,1 % gegen 16,0 % | `test_k10_…`, `test_oracle_naor.py::test_simulation_einer_kasse_gegen_exakte_werte` |
| Aufzählung in Gleitkomma gegen Formel | gleiche beste Schwelle in 162 von 169 Zellen; in 7 Zellen (ρ = 0,1 und 0,3, große a) sind benachbarte Wohlfahrten kleiner als 10⁻⁹: „nicht auflösbar“, dort entscheidet die Formel in Brüchen | `test_oracle_naor.py::test_aufzaehlung_in_gleitkomma_…` |
| Ist die kürzere Schlange im Mittel immer besser? | Kein Gegenbeispiel bei exponentiell, fest, lognormal (cv 2 und 5), hyperexponentiell (cv² 4 und 10) und Zweipunkt mit Verhältnis 11, in allen vier Auslastungen (ρ je Kasse 0,5 / 0,8 / 0,9 / 0,95). Gegenbeispiele nur bei Zweipunkt: Verhältnis 91: 3 / 1 / 0 / 0; 181: 24 / 26 / 7 / 0; 991: 16 / 23 / 16 / 9 Zustände, zusammen 125 von 3.661 ausgewerteten. Die Zahlen hängen an der Schwelle (z < −3 bei zehn Läufen) und am Zufalls-Seed: 85 weitere Zustände haben eine negative Mitte mit z ≥ −3 (210 Zustände mit negativer Mitte insgesamt); Fälle ohne Gegenbeispiel in dieser Messung beweisen nicht, dass es keines gibt | `test_k11_…`, `test_k20_…` |
| Ist sie im Einzelfall besser? | Im Rückblick war die kürzere Schlange in 6,69 % (ρ = 0,5) bis 31,14 % (ρ = 0,95) der Ankünfte mit ungleichen Schlangen die langsamere (exponentiell); bei fester Dauer in 0 %; Zweipunkt 991: 16,34 % bis 39,19 %. Über alle Verteilungen außer der festen Dauer reicht der Fehlgriff von 6,69 % bis 39,19 %. Der Fehlgriff steigt mit der Auslastung | `test_k12_…`, `test_k21_…` |
| Gewinn der Umkehr | „In den Gegenbeispiel-Zuständen die längere Schlange nehmen“ (Auswahl und Bewertung auf getrennten Zufalls-Seeds, paarweise): −0,50 % ± 0,05 der mittleren Wartezeit (Zweipunkt 91, ρ = 0,5), −1,27 % ± 0,07 (181, ρ = 0,5), −2,99 % ± 0,07 (991, ρ = 0,5; größter der neun bewerteten Werte); bei höherer Auslastung kleiner (991, ρ = 0,8: −1,14 %), bei ρ = 0,95 und 991 rund 0. Bewertet sind nur die Zustände über der z-Schwelle | `test_k13_…` |
| Exakte Kette gegen Simulation | In 362 von 385 Vergleichen (neun Zellen: exponentiell und hyperexponentiell bei ρ = 0,5 / 0,8 / 0,9) liegt die Simulation innerhalb von zwei Standardfehlern; kleinste exakte Differenz 1,000 (exponentiell, genau die Zahl der Köpfe), 1,65 (cv² 4) und 2,21 (cv² 10) bei ρ = 0,9; Rand der Kette höchstens 3·10⁻³ | `test_k14_…`, `test_oracle_whitt.py` |

Die Handbeispiele H1 bis H5 stehen in `tests/test_handbeispiele.py` (H6, Ankunftszeit, gehört zum zurückgestellten Reiter).

## Ehrliche Grenzen

* **Erfundenes Modell:** keine Handelsdaten, keine Feldzahlen; keine Aussage, dass Kundschaft so rechnet, dass eine Filiale eine Maut erheben könnte oder welche Bedienzeit-Verteilung echte Kassen haben. Die Obergrenze ist Modell, keine Empfehlung.
* **Bekannt, nicht neu:** die Schwelle der Kundschaft und die Maut stehen seit Naor (1969) in der Literatur und im Lehrbuch von Hassin/Haviv (2003); dass es Bedienzeitverteilungen gibt, bei denen die Wahl nach Köpfen nicht die beste ist, ist bekannt. Gemessen sind hier die Zahlen, die Gegenfälle und die Zählungen; Neuheit gegenüber der Literatur wird nicht behauptet.
* **Quellen:** Gelesen: Hassin/Haviv, *To Queue or Not to Queue* (2003), die hier gebrauchten Stellen zu Naors Modell (Schwellen, Gebühr, Monopolist) und zur Wahl der kürzeren Schlange (S. 42). Nach diesem Buch zitiert: Naor, Econometrica 37(1), 1969 (Schwellen, Gebühr, die Ordnung n_m ≤ n\* ≤ n_e, S. 31) und W. Whitt, *Deciding which queue to join: some counterexamples*, Oper. Res. 34, 1986, S. 55–62 (wer nur die Zahl der Anwesenden sieht und die bisherige Bedienzeit nicht kennt, ist mit der kürzesten Schlange nicht unbedingt am besten bedient). Welche Verteilungen hier Gegenbeispiele liefern, ist gemessen, nicht zitiert. Alle Zahlen sind eigene Rechnung.
* **Whitt-Reiter:** die gefundene Grenze gilt nur für die vier gemessenen Zweipunkt-Fälle (das Verhältnis der langen zur kurzen Bedienzeit ordnet die Zahl der Gegenbeispiele nicht; welche Größe entscheidet, ist nicht geprüft). Dass die längere Schlange bei zweigipfligen Bedienzeiten im Mittel schneller sein kann, ist gemessen; **warum**, ist nicht geprüft. Der Gewinn der Umkehr ist der einer einfachen Regel, keine Obergrenze für die beste Politik; ein Gegenbeispiel im Erwartungswert je Zustand ist noch kein großer Gewinn.
* **Simulation gegen exakte Kette:** die Simulation liegt im Mittel leicht unter der exakten Kette (mittleres z der 385 Vergleiche zwischen −0,4 und −0,1; je Zelle zwischen −0,6 und +0,05). Die Ursache ist nicht untersucht; die Zustände sind nicht unabhängig, ein Verzerrungstest fehlt.
* **Nicht gemessen:** ungleiche Kunden, mehrere Bedienstellen und nicht exponentielle Bedienzeiten im Beitrittsmodell, Abbruch und Wechseln, zustandsabhängige Maut, mehr als zwei Kassen, Zustände mit mehr als 24 Anwesenden in der längeren Schlange einzeln.
* **Plattform:** die eingefrorenen Simulationszahlen sind mit numpy unter Windows gerechnet; auf anderen Plattformen können letzte Stellen abweichen (die Tests vergleichen auf 10⁻⁹ relativ und als Bänder). Der Linux-Lauf steht aus.

## Verifikation

* **Orakel** (`tests/test_oracle_naor.py`, `tests/test_oracle_whitt.py`): Formel gegen die Gauß-Lösung der Bilanzgleichungen in Brüchen, gegen die Aufzählung in Gleitkomma, gegen ein Markov-Entscheidungsproblem (beste Zulassungsregel); Maut gleich Obergrenze; Marge gegen das Maximum der Gauß-Reihe; Gleichgewicht ohne Anzeige aus einer Suche über alle Beitrittsraten; Simulation einer Kasse gegen exakte Werte und gegen eine Referenz mit Listen (Gleichheit auf 40 Zufallsinstanzen); zwei Kassen gegen eine Referenz mit Listen, exakte Kette (exponentiell: Differenz genau die Zahl der Köpfe) und eine frisch gerechnete Zelle gegen die eingefrorene Tabelle.
* **Handbeispiele** (`tests/test_handbeispiele.py`): H1 bis H5 von Hand: ρ = 1/2, a = 7/2 mit S(1) = 5/6, S(2) = 13/14, S(3) = 9/10, Verlust 2/65, Maut, Abweisung, Monopolist; Schwellenformel und Gleichstand; Marge 3/4; verborgene Länge; fünf Ankünfte an zwei Kassen mit gegenfaktischen Wartezeiten.
* **Verdikte** (`tests/test_verdicts.py`): jeder Zweig, Zahlenformat (Dezimalkomma, Tausenderpunkt nur an der Zahl), keine verbotenen Wörter, Pflichtaussagen. **Zufall** (`tests/test_zufall.py`): SplitMix64 gegen eine Schulbuchfassung, Mittel und Streuung jeder Verteilung, getrennte Ströme. **Claims** (`tests/test_claims.py`): jede Zahl der Befunde-Tabelle und die Kennzahlen; nicht getestet sind die Zeitangaben, die Plan-Gegenüberstellungen und die Literaturangaben.
* **Presets, Randfälle, Layout, Oberfläche** (`tests/test_presets.py`, `tests/test_edge_cases.py`, `tests/test_layout.py`, `tests/test_app.py`, `tests/test_app_ansichten.py`, `tests/test_footer.py`): Reglergrenzen, a = 1, ρ = 1, Schnellstart oben, jede Änderung eines Reglers hebt die Markierung auf (beide Ansichten), AppTest-Rauchtest, Laufzeit-Importe, `modul_frisch`.

Die Suite hat 217 Tests, davon 32 Orakel-Tests und 13 Handbeispiele; sie läuft seriell in knapp einer Minute (gemessen 56 Sekunden auf dem Entwicklungsrechner). Die eingefrorenen Tabellen entstehen mit `python tools/slp_make_tabellen.py` (rund vier Minuten, ein Rechenkern); `--check` rechnet neu und vergleicht.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App: zwei Ansichten (`st.segmented_control`), Kernfragen, Expander |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `slp_constants.py` | Regler-Grenzen, Raster, Verteilungen, Farben, Presets |
| `slp_evaluation.py` | Zahlenformate, Verdikte (reine Funktionen), Datenaufbereitung |
| `slp_exakt.py` | exakte Kette mit zwei Phasen für zwei Kassen |
| `slp_formeln.py` | Formeln des Beitrittsmodells in exakten Brüchen |
| `slp_frozen.py` | liest die eingefrorenen Tabellen |
| `slp_kette.py` | Aufzählung der Ketten, Gauß in Brüchen, Markov-Entscheidungsproblem |
| `slp_layout.py` | Fester Kopf (Stylesheet) |
| `slp_presets.py` | Permalink, Presets (Schnellstart in der Seitenleiste), Zufalls-Seed-Button, Werte der nicht gezeichneten Regler |
| `slp_rng.py`, `slp_zufall.py` | SplitMix64 (vektorisiert), Zufallsströme und Bedienzeit-Verteilungen |
| `slp_sim.py` | Simulation einer und zweier Kassen |
| `slp_tab_whitt.json`, `slp_tab_exakt.json` | eingefrorene Tabellen zu Reiter 2 |
| `slp_texts.py` | Texte (Einleitung, Annahmen, Grenzen, Formelblock) |
| `slp_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `tools/slp_make_tabellen.py` | erzeugt und prüft die eingefrorenen Tabellen |
| `tests/` | Handbeispiele, Orakel, Claims, Verdikte, Zufall, Presets, Randfälle, Layout, AppTest, Footer, Laufzeit-Importe |

## Bewusst nicht umgesetzt

Ungleiche Kunden; mehrere Bedienstellen im Beitrittsmodell; nicht exponentielle Bedienzeit im Beitrittsmodell; Abbruch und Wechseln; zustandsabhängige Maut; mehr als zwei Kassen; der Reiter „Wann komme ich?“ (zwei Kunden, Ankunftszeit-Spiel); ein Reiter für das Bedienertempo (die Linie dazu steht in `power-of-d-demo`); Feldzahlen zur Wartebereitschaft; PDF-Export.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy und SciPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zum Thema: [Handel und Filiale](https://sebastianhanisch.net/handel-filiale-optimierung.html).
