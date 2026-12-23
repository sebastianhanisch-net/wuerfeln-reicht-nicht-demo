"""Sichtbare Texte und die Tabellen der Expander. Zahlen in Tabellen und Befundsätzen kommen aus der Rechnung oder aus daten/."""

import wrn_exakt as X
import wrn_tabellen as T
from wrn_evaluation import zahl

GH = "https://github.com/sebastianhanisch-net/"
ZOO = GH + "zaehler-oder-optimismus-demo"
RMAX = GH + "rmax-demo"
VORWISSEN = GH + "vorwissen-beim-erkunden-demo"
NEUGIER = GH + "neugier-flackerlicht-demo"
WAHL = GH + "erkunden-verfahrenswahl-demo"
SPARSE = "https://sebastianhanisch-sparse-dicht-demo.streamlit.app/"

LAENGEN_TABELLE = (2, 4, 6, 8, 10, 12, 14, 20)

INTRO = (
    "Ein Roboter steht am Anfang eines **Gangs aus L Feldern**. Auf jedem Feld gibt es zwei Richtungen: Eine führt ein Feld weiter, die andere wirft ihn "
    "**zurück an den Anfang**. Nur wer L-mal hintereinander richtig wählt, bekommt die **Belohnung**. Er weiß nicht, welche Richtung richtig ist, und lernt mit "
    "**Q-Learning**: Er führt für jedes Feld und jede Richtung eine Schätzung, wie viel sie bringt. "
    "**ε** ist der Anteil der Schritte, in denen er zufällig wählt; sonst nimmt er die höhere Schätzung, bei Gleichstand würfelt er. "
    "Wie lange dauert es bis zur ersten Belohnung, und hilft mehr oder weniger Zufall?"
)

AUFBAU = """
1. **Am Anfang sind alle Schätzwerte 0.** Solange noch nie eine Belohnung kam, ändert sich daran nichts. Jede Wahl ist ein Gleichstand, also ein Münzwurf, egal wie ε steht.
2. **Die erste Belohnung braucht L richtige Münzwürfe in Folge.** Im Mittel dauert das 2^(L+1) − 2 Schritte: Jedes weitere Feld verdoppelt die Wartezeit fast genau.
3. **Danach lernt er den Gang (ohne Rutschen) Feld für Feld von hinten.** „Gelöst“ heißt hier: Er sieht zuerst die Belohnung, danach wählt die höhere Schätzung auf jedem Feld richtig.
"""


def tabelle_erste() -> str:
    zeilen = ["| Länge L | Mittel (Erwartung) | Median | 9 von 10 Läufen höchstens |", "|---|---|---|---|"]
    for L in LAENGEN_TABELLE:
        zeilen.append(f"| {L} | {zahl(X.erste_belohnung(L))} | {zahl(X.quantil(L, 0.5))} | {zahl(X.quantil(L, 0.9))} |")
    return "\n".join(zeilen)


def _wert(z) -> str:
    text = T.anzeige_median(z.median)
    if z.nie:
        text += f" ({z.nie} von {z.n} nie)"
    return text


def tabelle_gemessen(p: float) -> str:
    """Median der Schritte bis gelöst über 30 Läufe je Zelle."""
    eps = (0.0, 0.1, 1.0) if p == 0.0 else (0.0, 0.01, 0.1, 0.5, 1.0)
    namen = [f"ε = {zahl(e, 0 if e in (0.0, 1.0) else 1 if e in (0.1, 0.5) else 2)}" for e in eps]
    kopf = ["L"] + namen + ["Softmax", "optimistischer Start"]
    zeilen = ["| " + " | ".join(kopf) + " |", "|" + "---|" * len(kopf)]
    for L in T.laengen():
        werte = [_wert(T.zelle(p, L, "eps", e)) for e in eps]
        werte += [_wert(T.zelle(p, L, "softmax")), _wert(T.zelle(p, L, "opt"))]
        zeilen.append(f"| {L} | " + " | ".join(werte) + " |")
    return "\n".join(zeilen)


def tabelle_nie() -> str:
    """Läufe ohne Lösung innerhalb des Budgets, ohne Erkunden unter Rutschen."""
    alphas = T.nie_alphas()
    zeilen = ["| L | " + " | ".join(f"α = {zahl(a, 0 if a == 1 else 1)}" for a in alphas) + " |", "|" + "---|" * (len(alphas) + 1)]
    for L in T.nie_laengen():
        werte = []
        for a in alphas:
            nie, n = T.nie_anzahl(L, a, 200_000)
            werte.append(f"{zahl(nie)} von {n}")
        zeilen.append(f"| {L} | " + " | ".join(werte) + " |")
    return "\n".join(zeilen)


def tabelle_budget() -> str:
    """Derselbe Anteil bei anderem Budget (α = 1), alle drei Spalten aus denselben 100 Läufen."""
    zeilen = ["| L | bis 20 000 Schritte | bis 200 000 Schritte | bis 2 000 000 Schritte |", "|---|---|---|---|"]
    for L in (8, 14):
        kurz = T.nie_anzahl(L, 1.0, 2_000_000, bis=20_000)
        mittel = T.nie_anzahl(L, 1.0, 2_000_000, bis=200_000)
        lang = T.nie_anzahl(L, 1.0, 2_000_000)
        zeilen.append(f"| {L} | {zahl(kurz[0])} von {kurz[1]} | {zahl(mittel[0])} von {mittel[1]} | {zahl(lang[0])} von {lang[1]} |")
    return "\n".join(zeilen)


def satz_rutschen() -> str:
    nie8, n8 = T.nie_anzahl(8, 1.0, 200_000)
    nie14, n14 = T.nie_anzahl(14, 1.0, 200_000)
    return (f"**Ohne Erkunden (ε = 0) bleibt er oft hängen:** Bei α = 1 haben innerhalb von 200 000 Schritten {zahl(nie8)} von {n8} Läufen (L = 8) und "
            f"{zahl(nie14)} von {n14} Läufen (L = 14) den Gang nicht gelöst.")


RUTSCHEN_EINLEITUNG = (
    "Jetzt rutscht der Roboter: Mit Wahrscheinlichkeit 10 % führt er die **andere** Richtung aus als gewählt. An der Wartezeit bis zur ersten Belohnung ändert das nichts, "
    "denn bei einem Münzwurf ist auch die ausgeführte Richtung ein Münzwurf (so auch in der Demo [Spärlich oder dicht?](" + SPARSE + ")). Danach, beim Lernen, macht es einen großen Unterschied, ob er überhaupt noch erkundet (ε > 0)."
)

RUTSCHEN_NIE_HINWEIS = (
    "Vorgerechnet. Ein Lauf zählt als ungelöst, wenn er innerhalb von 200 000 Schritten nicht gelöst war. Der Anteil hängt am Budget und an der Schrittweite α (wie stark ein neuer "
    "Wert den alten überschreibt); beides steht deshalb an den Zahlen. 500 Läufe je Zelle, mit denselben Zufalls-Seeds in jeder Spalte. "
    "Die Spalten mit α = 0,5, 0,3 und 0,1 sind gleich: Diese Läufe brauchten in jeder der sieben Längen einzeln gleich viele Schritte."
)

GEMESSEN_HINWEIS = (
    "Vorgerechnet: Median über 30 Läufe (Zufalls-Seeds 3000 bis 3029). α ist je Zelle auf 30 anderen Läufen (Zufalls-Seeds 1100 bis 1129) abgestimmt: zuerst die wenigsten Läufe "
    "ohne Lösung, dann der kleinste Median. Bei Softmax wird auch die Temperatur τ abgestimmt, beim optimistischen Start auch der Anfangswert."
)

OHNE_RUECKFALL = (
    "**Ohne Rückfall ist es viel leichter.** Führt die falsche Richtung nur ein Feld zurück (am Anfang: stehen bleiben), braucht reines Würfeln im Mittel nur "
    "L · (L + 1) Schritte: bei L = 12 sind es {ohne} statt {mit}. Das exponentielle Wachstum kommt vom Rückfall."
)

LITERATUR = """
**Literatur** (in Teilen gelesen, die hier genutzten Stellen am Volltext):

* Koenig, Simmons (1996), *The Effect of Representation and Knowledge on Goal-Directed Exploration with Reinforcement-Learning Algorithms*, Machine Learning 22: Q-Learning mit Startwert 0, das nur am Ziel belohnt wird, läuft bis zum ersten Zieltreffer wie ein Zufallslauf (Gleichstände gewürfelt), und dessen Erwartung kann schon in einer Welt ohne Zufall exponentiell in der Zahl der Zustände sein. Mit dem Startwert 1 oder mit Schrittkosten sind es bis dahin höchstens polynomial viele Schritte (Welt ohne Zufall, Lernrate 1, Ziel von überall erreichbar).
* Osband, Van Roy, Russo, Wen (2019), *Deep Exploration via Randomized Value Functions*, JMLR 20 (anderer Aufbau mit Episoden): ein Beispiel, in dem ε-gieriges Erkunden exponentiell viele Episoden braucht.
"""

GRENZEN = """
* **Der Rückfall macht das Wachstum exponentiell.** Führt die falsche Richtung nur ein Feld zurück, wächst die Wartezeit nur wie L · (L + 1) (Fachteil). In diesem Gang mit zwei Richtungen ist es ohne Rückfall viel leichter; bei anderen Aufgaben kommt es auf ihren Aufbau an.
* **Die Formeln gelten für diesen Gang.** Ein Lager mit Räumen oder ein Netz mit anderen Folgen braucht seine eigene Rechnung.
* **Startwert 0 ist Voraussetzung.** Ein Startwert über 0 ist schon ein Anreiz: Er ist die grüne Vergleichslinie, nicht Teil der Aussage.
* **„Gelöst“ heißt: jedes Feld richtig bewertet, nachdem die Belohnung gesehen wurde.** Bis L = 20 ist das dasselbe wie „mindestens 95 % des bestmöglichen Werts“. Ab L = 21 gilt das nicht mehr.
* **Mediane aus 30 Läufen streuen stark,** weil die Wartezeiten sehr ungleich sind. Für den Vergleich zwischen ε taugt die exakte Rechnung.
* **Softmax** ist nur vorgerechnet: Die Wahl braucht eine Exponentialfunktion, die je nach Rechner im letzten Bit abweichen kann.
"""

MATHE = r"""
**Lesehilfe.** Gegeben ist ein Gang mit L Feldern; auf jedem Feld ist eine von zwei Richtungen richtig. Gesucht ist die erwartete Zahl der Schritte bis zur ersten Belohnung und bis „gelöst“.

| Symbol | Bedeutung |
|---|---|
| $L$ | Länge des Gangs (Zahl der Felder) |
| $k$ | Zahl der Richtungen (hier 2, genau eine richtig) |
| $\varepsilon$ | Anteil der zufälligen Wahlen |
| $\alpha$ | Schrittweite des Lernens |
| $\gamma = 0{,}99$ | Abzinsung |
| $T_i$ | erwartete Schritte ab Feld $i$ bis zum Ereignis |

**Lernschritt** (Q-Learning): $Q(s,a) \leftarrow Q(s,a) + \alpha\,\bigl(r + \gamma \max_{a'} Q(s',a') - Q(s,a)\bigr)$. Start: $Q = 0$.

**Erste Belohnung.** Solange $r = 0$ war, bleibt $Q = 0$, jede Wahl ist gleichverteilt. Mit $T_L = 0$ gilt
$$T_i = 1 + \tfrac12 T_{i+1} + \tfrac12 T_0 \quad\Longrightarrow\quad T_0 = 2^{L+1} - 2 .$$
Für $k$ Richtungen: $T_0 = (k^{L+1} - k)/(k-1)$. Beispiel $L = 2$: $T_0 = 1 + T_0/2 + T_1/2$ und $T_1 = 1 + T_0/2$ ergeben $T_0 = 6$.

**Bis gelöst** (ohne Rutschen). Gelernt wird Feld für Feld von hinten; solange Feld 0 nicht gelernt ist, haben alle falschen Richtungen den Wert 0 und alle gelernten richtigen einen positiven. Die Position ist dann eine Markov-Kette: Auf ungelernten Feldern geht es mit Wahrscheinlichkeit $\tfrac12$ vor, auf gelernten mit $1 - \varepsilon/2$. Die erwartete Zeit ist die Summe der Wartezeiten, in denen jeweils das nächste Feld gelernt wird; $\alpha$ kommt darin nicht vor (nur das Vorzeichen der Schätzwerte zählt).
"""


def ohne_rueckfall_text() -> str:
    return OHNE_RUECKFALL.format(ohne=zahl(X.ohne_rueckfall(12)), mit=zahl(X.erste_belohnung(12)))
