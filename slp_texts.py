"""Texte der App: Einleitung, Annahmen, Kernfragen, Erklärungen der Verfahren und der Formelblock.

Zahlen, die aus einer Rechnung stammen, stehen nicht hier, sondern in den Verdikten (`slp_evaluation.py`); hier nur Aussagen, die ohne Zahl gelten
oder deren Zahl in der README an einen Test gebunden ist. Display-Gleichungen: je ein `$$`-Block; `%` in Formeln immer als `\\%`."""

TITEL = "Jeder rechnet richtig, die Schlange ist trotzdem zu lang"

EINLEITUNG = """
**Anwendungsbeispiel, keine Beratung; alle Daten sind erfunden.** Eine erfundene Filiale hat **eine geöffnete Kasse**. Die Kundschaft sieht, wie viele Menschen
anwesend sind, und entscheidet einzeln, ob sie sich anstellt. **Jeder, der sich anstellt, rechnet richtig. Warum ist die Schlange trotzdem zu lang?** Weil
jeder nur seine eigene Wartezeit bezahlt, nicht die zusätzliche Wartezeit aller, die nach ihm kommen: die **Selbstoptimierung (self-optimization)** der
Kundschaft stellt sich mindestens so weit an, auf dem Raster meist weiter (152 von 169 Zellen), als es für alle zusammen am besten wäre (das **Sozialoptimum**). Das folgt aus der Formel im Expander, nicht aus einer Beobachtung von Kundschaft.

Die Demo misst, wie weit die beiden Schwellen auseinanderliegen, was die beste **Obergrenze** die Filiale an abgewiesener Kundschaft kostet (Naor erreicht dieselbe Schwelle mit einer Gebühr, der Maut)
und wann das Argument nicht gilt: „zu lang“ gilt hier für die **Wohlfahrt der Kundschaft** bei sichtbarer Länge, gleichen Kunden und Bedienung nach Ankunft. Wie groß
der Verlust ist, hängt stark an der **Auslastung**: bei gleichem Abstand der Schwellen (fünf Anwesende) reicht er auf dem Raster von 0 bis 84 %. Erst bei hoher **Marge der Filiale** (eigene Modellerweiterung; in der Stoßzeit ab dem 3,36-Fachen von R je Bedienung) sind für Kundschaft und Filiale zusammen mehr Anwesende besser, als die Kundschaft von sich aus zulässt.
Der zweite Reiter fragt bei **zwei Kassen**, ob die Wahl „kürzere Schlange“ stimmt: im Mittel meist, im Einzelfall war sie im Rückblick je nach Auslastung und Bedienzeit bei 7 bis 39 % der Ankünfte mit ungleichen Schlangen die langsamere (bei fester Bedienzeit in 0 %), und ein Gegenbeispiel im Erwartungswert gibt es
bei bestimmten Bedienzeiten. Bekannt sind die Schwelle und die Maut aus der Literatur (Naor 1969; Lehrbuch von Hassin/Haviv 2003); gemessen sind hier die Größenordnungen, die Gegenfälle und die Zählungen.

Weiter unten: die **Kernfragen** und die Expander **🔧 Wie wir das erreichen – vollständiger Methodenvergleich**, **⚠️ Annahmen, Grenzen und bekannte Probleme** und
**📐 Mathematische Formulierung**.
"""

ANNAHMEN = [
    "Poisson-Ankünfte mit Rate λ, **eine** Bedienstelle.",
    "Unabhängige exponentielle Bedienzeiten mit Rate μ (in der App μ = 1: Zeit in mittleren Bedienzeiten).",
    "Fester Nutzen R je abgeschlossene Bedienung.",
    "Kostensatz C je Zeiteinheit **im System** (Warten und Bedienung).",
    "Alle sind risikoneutral.",
    "Alle Kunden sind gleich, der Nutzen ist additiv.",
    "R·μ ≥ C, also a = R·μ/C ≥ 1 (sonst tritt niemand bei).",
    "Bedienung in der Reihenfolge der Ankunft (FCFS).",
    "Der Beitritt ist unwiderruflich: kein Abbruch, kein Wechseln.",
    "Die Kundschaft sieht die Zahl der Anwesenden und tritt bei oder geht, ohne zurückzukehren.",
]
ANNAHMEN_KURZ = "Zehn Annahmen (Naor): " + " ".join(f"({i}) {t}" for i, t in enumerate(ANNAHMEN, 1))

KERNFRAGEN_NAOR = """
1. **E1:** Bis zu welcher Länge stellt sich die Kundschaft an, und was wäre für alle am besten? Wie groß ist der Verlust?
2. **E2:** Was kostet die Obergrenze: Gewinn an Wohlfahrt gegen abgewiesene Kundschaft?
3. **E3:** Will die Filiale dasselbe wie die Kundschaft? (eigene Modellerweiterung)
4. **E4:** Länge zeigen oder verbergen?
"""

KERNFRAGEN_WHITT = """
**E5:** Ist die kürzere Schlange immer die bessere? Die Frage hat zwei Lesarten, die getrennt gemessen werden: Ist sie im **Mittel** je Zustand besser (Gegenbeispiel:
ein Zustand, in dem die längere Schlange im Mittel schneller ist), und war sie im **Rückblick** bei der einzelnen Ankunft besser?
"""

FORMEL_TAB = r"""
**Die Schwelle der Kundschaft.** Eine Ankunft, die $q$ Anwesende sieht, tritt bei, wenn ihr erwarteter Nutzen $a-(q+1)$ nicht negativ ist (Gleichstand tritt bei):
sie bezahlt nur ihre eigene Verweilzeit von $q+1$ mittleren Bedienzeiten. Also ist die Schwelle $n_e=\lfloor a\rfloor$ (höchste Zahl im System nach dem Beitritt).

**Die beste Schwelle.** Mit der Wohlfahrt je Zeit $S(n)$ (Durchsatz mal Nutzen minus Kosten der Anwesenden, Zahlungen zählen nicht) gilt exakt
$S(n+1)-S(n)=\rho^{n+1}\,(a-f(n))\,/\,(G_n\,G_{n+1})$ mit $G_n=\sum_{i=0}^{n}\rho^i$ und der Hilfsfunktion $f(n)$ aus dem Formelblock. Die Differenz hat also das Vorzeichen von
$a-f(n)$; $f$ wächst streng, deshalb ist $S$ eingipflig, und die **kleinste optimale Schwelle** $n^*$ ist das kleinste $n$ mit $f(n)\ge a$. Weil schon der Summand $i=0$ den Wert
$n+1$ hat, ist $f(n)\ge n+1$, und daraus folgt $n^*\le n_e$. Strikt ($n^*<n_e$) gilt das genau dann, wenn $f(n_e-1)\ge a$ und $a>1$ (bei $a=1$ ist $n^*=n_e=1$). Bei $f(n^*)=a$ sind zwei Schwellen gleich gut
($S(n^*)=S(n^*+1)$); die App nennt dann die kleinere und weist den Gleichstand aus. $n^*$ sinkt mit der Auslastung und steigt mit der Wartebereitschaft.

**Obergrenze und Maut.** Eine Maut $p$ vor dem Beitritt lässt bei $q$ Anwesenden nur bei, wenn $a-p-(q+1)\ge0$; jede Maut aus $(a-n-1,\,a-n]$ (in Einheiten von $C/\mu$) wirkt wie die
harte Obergrenze $n$ („der Nummernautomat gibt höchstens $n$ Marken aus“). Gleich sind beide in der Summe $S(n)$, in der Zahlungen nicht zählen; die Kundschaft allein hat mit einer Maut um die gezahlte Gebühr weniger. Der **Monopolist** (Betreiber, der die Einnahme maximiert) wählt die Schwelle $n_m$, die
$\lambda(1-p_n)(a-n)$ größtmacht; es gilt $n_m\le n^*\le n_e$ (Naor 1969, zitiert nach Hassin/Haviv 2003, S. 31; auf dem Raster nachgezählt). Wer abgewiesen wird, geht ohne Einkauf: das sind verlorene
Verkäufe der Filiale, bevor eine Marge gezählt ist.

**Marge der Filiale (eigene Modellerweiterung).** Zählt die Gesamtrechnung zusätzlich eine Marge $m=k\,R$ je Bedienung, während die Kundschaft weiter nach $R$ entscheidet,
gilt dieselbe Formel mit $a(1+k)$ statt $a$: $n_{tot}=\min\{n\ge1:\ f(n)\ge a(1+k)\}$. Ab $k_1=(f(n_e-1)-a)/a$ ist $n_{tot}\ge n_e$ (die Obergrenze greift nicht mehr),
erst ab $k_2=(f(n_e)-a)/a$ ist $n_{tot}>n_e$ (für Kundschaft und Filiale zusammen sind mehr Anwesende besser, als die Kundschaft von sich aus zulässt). Ob Filialen so entscheiden, ist nicht belegt.

**Länge verborgen.** Sieht die Kundschaft die Länge nicht, tritt jede Ankunft mit derselben Wahrscheinlichkeit $x$ bei; die Verweilzeit ist dann $1/(1-x)$ (M/M/1 mit Rate $x$). Im
Gleichgewicht ist $x_e=\min(\rho,\,1-1/a)$. Ist $x_e<\rho$, ist jeder gerade indifferent, die Kundenwohlfahrt ist genau 0.
"""

EXAKT_TAB = """
**Aufzählung statt Formel.** Für jede Schwelle $n=0\\dots50$ wird die Kette „Zahl der Anwesenden“ (Geburts-Sterbe-Kette mit Kapazität $n$) als lineares Gleichungssystem
aus den **globalen Bilanzgleichungen** gelöst, nicht aus $\\rho^i$. Daraus werden Durchsatz, mittlere Länge und die Wohlfahrt $S(n)$ gebildet; die beste Schwelle ist das Maximum.
In Gleitkomma ist $S(n+1)-S(n)\\sim\\rho^{n}$ bei kleinem $\\rho$ und großem $n$ kleiner als die Rechengenauigkeit: solche Zellen heißen „nicht auflösbar“, dort entscheidet die Formel
(in exakten Brüchen). Die Tests rechnen dieselben Zellen zusätzlich in Brüchen (Gauß) und als Markov-Entscheidungsproblem (beste Zulassungsregel) nach.
"""

SIMULATION_NAOR = """
**Simulation (E2).** Eine Kasse in Ereignisfolge: Ankunftszeiten und Bedienzeiten aus dem Zufallsgenerator SplitMix64 (eigener Strom je Zweck), Obergrenze wie gewählt, die ersten
5 % der Ankünfte zählen nicht (leerer Start). Wohlfahrt je Zeit = (a·Beigetretene − Summe der Verweilzeiten)/Zeitspanne; der Standardfehler kommt aus zehn Blöcken. **Bereuen**
heißt: der tatsächliche Nutzen R − C·Verweilzeit der Beigetretenen ist negativ (die Wartezeit war länger als der Einkauf wert war).
"""

SIMULATION_WHITT = """
**Zwei Kassen (E5).** Je Kasse eine Schlange, Poisson-Ankünfte mit Rate 2ρ, Bedienzeiten mit Mittel 1, FCFS, kein Wechseln; die Kundschaft sieht nur die Zahl der Anwesenden
und nimmt die kürzere (Gleichstand: Münzwurf). Bei jeder Ankunft wird **gegenfaktisch** die Wartezeit (Zeit bis zum Beginn der eigenen Bedienung) in **beiden** Schlangen aus
demselben Pfad festgehalten; die eigene Wahl ändert die eigene Wartezeit nicht, und spätere Ankünfte stören bei FCFS nicht. Die Tabelle ist **eingefroren** (zehn Läufe je Zelle,
`tools/slp_make_tabellen.py`); die exakte Kette (zwei Phasen) ist die Gegenprobe für die hyperexponentiellen Zellen.
"""

GRENZEN = """
**Was die Demo zeigt.** Ein erfundenes Modell: eine Kasse, sichtbare Länge, die zehn Annahmen oben; im zweiten Reiter zwei Kassen und Wahl nach Köpfen. Alle Zahlen sind
Modellrechnung mit erfundenen Parametern, keine Handelsdaten, keine Feldzahlen. Es gibt keine Aussage, dass Kundschaft so rechnet, dass eine Filiale eine Maut erheben
könnte oder welche Bedienzeit-Verteilung echte Kassen haben. Die Obergrenze ist Modell, keine Empfehlung.

**Bekannt, nicht neu.** Die Schwelle der Kundschaft und die Maut stehen seit Naor (1969) in der Literatur und im Lehrbuch von Hassin/Haviv (2003); dass es Bedienzeitverteilungen gibt, bei denen die Wahl nach Köpfen nicht
die beste ist, ist bekannt (Whitt 1986, zitiert nach Hassin/Haviv 2003). Gemessen sind hier die Zahlen, die Gegenfälle und die Zählungen. Neuheit gegenüber der Literatur wird nicht behauptet.

**Quellen.** Gelesen: Hassin/Haviv, *To Queue or Not to Queue* (2003), die hier gebrauchten Stellen zu Naors Modell (Schwellen, Gebühr, Monopolist) und zur Wahl der kürzeren Schlange (S. 42). Nach diesem Buch zitiert: Naor, Econometrica 37(1), 1969 (Schwellen, Gebühr, die Ordnung $n_m\\le n^*\\le n_e$, S. 31) und W. Whitt, *Deciding which queue to join: some counterexamples*, Oper. Res. 34, 1986, S. 55–62 (wer nur die Zahl der Anwesenden sieht und die bisherige Bedienzeit nicht kennt, ist mit der kürzesten Schlange nicht unbedingt am besten bedient). Welche Verteilungen hier Gegenbeispiele liefern, ist gemessen, nicht zitiert. Alle Zahlen sind eigene Rechnung.

**Nicht gemessen.** Ungleiche Kunden (R oder C je Kunde verschieden); mehrere Bedienstellen und nicht exponentielle Bedienzeiten im Beitrittsmodell; Abbruch und Wechseln;
zustandsabhängige Maut (hier nur die konstante Maut für eine Schwelle); unbeobachtbare Länge außer dem einen Gleichgewicht; mehr als zwei Kassen im zweiten Reiter; Bedienzeiten
außer exponentiell, fest, lognormal (cv 2 und 5), hyperexponentiell (cv² 4 und 10) und vier Zweipunkt-Verteilungen; Zustände mit mehr als 24 Anwesenden in der längeren Schlange
einzeln. Das Ankunftszeit-Spiel (wann komme ich?) ist nicht Teil dieser Demo.

**Die Marge der Filiale** ist eine eigene Modellerweiterung ohne Literaturbeleg; die Marge in Einheiten von R ist ein freier Regler.

**Whitt-Reiter: Gegenbeispiel und Gewinn.** Ein Gegenbeispiel ist ein Zustand mit mittlerer Differenz < 0 und z < −3 (je Zustand mindestens 3.000 Beobachtungen). Die gefundene
Grenze für die Zweipunkt-Verteilungen gilt nur für die vier gemessenen Fälle: das Verhältnis der langen zur kurzen Bedienzeit ordnet die Zahl der Gegenbeispiele nicht (die Wahrscheinlichkeit der
langen Bedienung und die Streuung cv² unterscheiden sich ebenfalls; welche Größe entscheidet, ist nicht geprüft). Der Gewinn der Umkehr ist der einer einfachen Regel mit aus der Messung gewählten Zuständen, keine Obergrenze für die beste
Politik. Dass die längere Schlange bei zweigipfligen Bedienzeiten im Mittel schneller sein kann, ist hier gemessen; **warum**, ist nicht geprüft (Deutung: die Länge verrät etwas über die
bisher verbrachte Bedienzeit, und die Restzeit einer langen Bedienung sinkt mit der Dauer).

**Gleichstände und Auflösung.** Bei $f(n^*)=a$ sind zwei Schwellen gleich gut; die App nennt die kleinste. Die Aufzählung in Gleitkomma kann winzige Unterschiede bei kleinem $\\rho$
und großem $a$ nicht auflösen; dort gilt die Formel in Brüchen.
"""

MATHE_LESEHILFE = """
**Gegeben:** Auslastungsangebot $\\rho=\\lambda/\\mu>0$ (eine Kasse, $\\mu=1$), Wartebereitschaft $a=R\\mu/C\\ge1$, Marge $k\\ge0$. **Gesucht:** die Schwelle $n_e$ der Kundschaft, die beste
Schwelle $n^*$, die Wohlfahrt $S(n)$ und der Verlust ohne Obergrenze; im zweiten Reiter die erwartete Wartezeitdifferenz zweier Schlangen in einem Zustand. Der Formelblock ist ein
vollständiges Modell der Kette (alle Zustände $0,\\dots,n$, Raten und Zielgrößen sind genannt); für den zweiten Reiter ist er eine **Skizze**: die Bedienzeitverteilungen und die
Simulation stehen im Expander oben, nicht hier.

| Symbol | Bedeutung |
|---|---|
| $\\lambda,\\ \\mu$ | Ankunftsrate und Bedienrate der Kasse; $\\mu=1$ (Zeit in mittleren Bedienzeiten) |
| $\\rho=\\lambda/\\mu$ | Auslastungsangebot ($\\rho\\ge1$ ist erlaubt: die Schlange bleibt wegen der Schwelle endlich) |
| $R,\\ C$ | Nutzen des Einkaufs; Kostensatz je Zeit im System |
| $a=R\\mu/C$ | Wartebereitschaft: so viele mittlere Bedienzeiten ist der Einkauf wert |
| $n$ | Schwelle: höchste Zahl im System nach dem Beitritt |
| $n_e,\\ n^*,\\ n_m$ | Schwelle der Kundschaft; kleinste beste Schwelle; Schwelle des Monopolisten |
| $p_n,\\ L_n$ | Anteil abgewiesener Ankünfte; mittlere Zahl im System bei Schwelle $n$ |
| $S(n)$ | Wohlfahrt der Kundschaft je Zeit |
| $f(n)$ | Hilfsfunktion der Schwellenbedingung |
| $k=m/R$ | Marge der Filiale je Bedienung in Anteilen von $R$ |
"""

MATHE_BLOECKE = [
    r"p_i^{(n)}=\frac{\rho^{\,i}}{G_n},\qquad G_n=\sum_{j=0}^{n}\rho^{\,j},\qquad i=0,\dots,n",
    r"p_n=\frac{\rho^{\,n}}{G_n},\qquad L_n=\frac{1}{G_n}\sum_{i=0}^{n} i\,\rho^{\,i}",
    r"S(n)=\lambda\,(1-p_n)\,R\;-\;C\,L_n",
    r"S(n+1)-S(n)=\frac{\rho^{\,n+1}\,\bigl(a-f(n)\bigr)}{G_n\,G_{n+1}},\qquad f(n)=\sum_{i=0}^{n}(n+1-i)\,\rho^{\,i}",
    r"n_e=\lfloor a\rfloor,\qquad n^*=\min\{n\ge1:\ f(n)\ge a\},\qquad f(n)\ge n+1\ \Rightarrow\ n^*\le n_e",
    r"\text{Verlust}=\frac{S(n^*)-S(n_e)}{S(n^*)},\qquad \text{Gewinn der Obergrenze}=\frac{S(n^*)-S(n_e)}{S(n_e)}",
    r"n_{tot}=\min\{n\ge1:\ f(n)\ge a\,(1+k)\},\qquad k_1=\frac{f(n_e-1)-a}{a},\qquad k_2=\frac{f(n_e)-a}{a}",
    r"D(n_k,n_l)=\mathbb E\bigl[W_{\text{lang}}-W_{\text{kurz}}\mid (n_k,n_l)\bigr],\quad n_k<n_l,\qquad \text{Gegenbeispiel: }D<0",
]
MATHE_NACH = """
Im zweiten Reiter ist $W$ die Wartezeit bis zum Beginn der eigenen Bedienung, $n_k<n_l$ sind die Zahlen der Anwesenden in der kürzeren und der längeren Schlange, und der Erwartungswert
ist über den Zustand bedingt (bei exponentieller Bedienzeit ist $D=n_l-n_k$ exakt). Zahlen im Formelblock sind keine Messungen; die Messungen stehen in der README und in den Tests.
"""
