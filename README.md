# Würfeln reicht nicht

**[→ Demo live ausprobieren](https://sebastianhanisch-wuerfeln-reicht-nicht-demo.streamlit.app/)** · [GitHub](https://github.com/sebastianhanisch-net/wuerfeln-reicht-nicht-demo)

Wie lange dauert es, bis Ausprobieren ohne Anreiz eine seltene Belohnung findet, und ändert das ε daran etwas? Ein Roboter steht am Anfang eines **Gangs aus L Feldern**. Auf jedem Feld gibt es zwei Richtungen, genau eine führt weiter, die andere wirft ihn zurück an den Anfang. Nur wer L-mal hintereinander richtig wählt, bekommt die Belohnung. Er lernt mit Q-Learning, **ε** ist der Anteil der zufälligen Wahlen.

Teil der Reihe „Erkunden bei seltener Belohnung“: [Woher kommt der Antrieb?](https://github.com/sebastianhanisch-net/zaehler-oder-optimismus-demo), [Das Unbekannte zuerst: R-Max](https://github.com/sebastianhanisch-net/rmax-demo), [Suchen oder bleiben?](https://github.com/sebastianhanisch-net/vorwissen-beim-erkunden-demo), [Neugier und das Flackerlicht](https://github.com/sebastianhanisch-net/neugier-flackerlicht-demo) und [Welches Verfahren, wenn die Belohnung selten ist?](https://github.com/sebastianhanisch-net/erkunden-verfahrenswahl-demo).

## Kernaussage

Im Gang mit Rückfall verdoppelt jedes zusätzliche Feld die erwartete Wartezeit bis zur ersten Belohnung fast genau: 2^(L+1) − 2 Schritte. ε und die Softmax-Temperatur ändern daran nichts, weil bis dahin alle Schätzwerte 0 sind und jede Wahl gleichverteilt ist.

Voraussetzungen: Gang mit Rückfall, zwei Richtungen je Feld, genau eine richtig, Belohnung nur am Ende, Startwert 0, Gleichstände werden gleichverteilt aufgelöst. Ohne Rückfall gilt die Verdopplung nicht.

Bei 5 Feldern sind es im Mittel 62 Schritte, bei 10 Feldern 2 046, bei 20 Feldern 2 097 150. Führt jeder Fehlgriff an den Anfang zurück, kommt reines Ausprobieren bei 20 richtigen Entscheidungen in Folge im Mittel auf rund 2 Millionen Schritte; dann braucht es Vorwissen oder einen Anreiz, etwa einen hohen Startwert.

## Was man sieht

1. **Wie lange dauert es?** Erwartete Schritte über die Gang-Länge L (2 bis 20), exakt gerechnet: bis zur ersten Belohnung und bis „gelöst“ beim gewählten ε; dazu gemessen der Median eines optimistischen Starts.
2. **Zuschauen:** ein Lauf ohne Rutschen bis zur ersten Belohnung (L bis 12), mit dem weitesten erreichten Feld.
3. **Mit Rutschen** (Expander): ohne Erkunden bleibt der Roboter in vielen Läufen hängen.

## Befunde

### Erste Belohnung (exakt)

| Länge L | 2 | 4 | 6 | 8 | 10 | 12 | 14 | 20 |
|---|---|---|---|---|---|---|---|---|
| Mittel | 6 | 30 | 126 | 510 | 2 046 | 8 190 | 32 766 | 2 097 150 |
| Median | 4 | 22 | 89 | 356 | 1 421 | 5 680 | 22 715 | 1 453 639 |

Die Wartezeiten sind sehr ungleich verteilt: Bei L = 8 braucht die Hälfte der Läufe höchstens 356 Schritte, 9 von 10 höchstens 1 166.

### Bis „gelöst“, ohne Rutschen (exakt und gemessen)

„Gelöst“ heißt: Er hat die Belohnung gesehen und die höhere Schätzung wählt auf jedem Feld richtig. Gerechnet als Markov-Kette kostet das bei L = 12 im Mittel 16 411 Schritte ohne Erkunden (ε = 0) und 16 374 beim reinen Würfeln (ε = 1). Über L = 1 bis 20 liegt ε = 0 höchstens 1,6 % über ε = 1. Bei L = 20 sind es 4 194 431 Schritte, rund das Doppelte der ersten Belohnung.

Gemessene Mediane über 30 Läufe (Zufalls-Seeds 3000 bis 3029; bei ε-gierig hängt ohne Rutschen kein Lauf an der Schrittweite α):

| L | 2 | 4 | 6 | 8 | 10 | 12 | 14 |
|---|---|---|---|---|---|---|---|
| ε = 0 | 5 | 43 | 223 | 870,5 | 3 421 | 13 364 | 76 455 |
| ε = 0,1 | 6 | 41 | 238 | 778,5 | 3 910 | 15 151 | 60 740,5 |
| ε = 1 (Würfeln) | 6 | 46 | 201 | 703,5 | 3 914,5 | 16 001 | 60 417,5 |
| Softmax, abgestimmt | 6,5 | 44,5 | 175 | 974 | 3 620,5 | 15 615,5 | 57 866 |
| optimistischer Start | 4 | 14 | 32 | 73,5 | 93 | 135 | 182 |

Die Unterschiede zwischen den Zeilen mit ε sind Streuung: Die exakten Erwartungswerte liegen höchstens 1,6 % auseinander.

### Mit Rutschen (10 %)

Rutscht der Roboter mit Wahrscheinlichkeit 10 % in die andere Richtung, bleibt die Wartezeit bis zur ersten Belohnung in Verteilung gleich. Ohne Erkunden (ε = 0) bleibt er dann aber oft hängen. Anteil der Läufe, die innerhalb von 200 000 Schritten nicht gelöst haben (500 Läufe je Zelle):

| L | α = 1 | α = 0,5 | α = 0,3 | α = 0,1 |
|---|---|---|---|---|
| 2 | 97 von 500 | 97 von 500 | 97 von 500 | 97 von 500 |
| 4 | 113 von 500 | 170 von 500 | 170 von 500 | 170 von 500 |
| 6 | 147 von 500 | 218 von 500 | 218 von 500 | 218 von 500 |
| 8 | 191 von 500 | 276 von 500 | 276 von 500 | 276 von 500 |
| 10 | 209 von 500 | 325 von 500 | 325 von 500 | 325 von 500 |
| 12 | 255 von 500 | 354 von 500 | 354 von 500 | 354 von 500 |
| 14 | 429 von 500 | 380 von 500 | 380 von 500 | 380 von 500 |

Von 500 Läufen blieben je Zelle mindestens 97 und höchstens 429 ungelöst. Die Läufe mit α = 0,5, 0,3 und 0,1 brauchten in jeder der sieben Längen einzeln gleich viele Schritte.

Wie viel ein größeres Budget ändert, hängt an der Länge. Bei L = 8 und α = 1 sind es bis 20 000 Schritte 40 von 100, bis 200 000 40 von 100 und bis 2 000 000 37 von 100 (dieselben 100 Läufe). Bei L = 14 und α = 1 sind es bis 20 000 Schritte 100 von 100, bis 200 000 86 von 100 und bis 2 000 000 42 von 100.

Mit ε > 0 (0,01 bis 1) blieb von 30 Läufen je Zelle höchstens 1 ungelöst.

### Optimistischer Start (Vergleichslinie)

Beginnen die Schätzwerte über 0, sieht Unprobiertes verlockend aus. Bei L = 12 ohne Rutschen braucht er im Median 135 Schritte, ε = 0,1 braucht 15 151. Mit 10 % Rutschen: 6, 19,5, 53, 96,5, 159,5, 253,5 und 430 Schritte für L = 2 bis 14, ohne ungelösten Lauf. Er ist hier nur Vergleich; woher der Antrieb kommt, zeigt [Woher kommt der Antrieb?](https://github.com/sebastianhanisch-net/zaehler-oder-optimismus-demo), den Effekt des Anfangswerts auch die Demo [Spärlich oder dicht?](https://sebastianhanisch-sparse-dicht-demo.streamlit.app/).

## Methodik

* **Zählart:** Schritte in der Umgebung bis „gelöst“, nachdem die Belohnung einmal gesehen wurde. Abzinsung 0,99.
* **Abstimmen** auf den Zufalls-Seeds 1100 bis 1129 (zuerst die wenigsten Läufe ohne Lösung, dann der kleinste Median), **Messen** auf 3000 bis 3029. Bei ε-gierig wird α aus {1; 0,5; 0,3; 0,1} abgestimmt (ohne Rutschen hängt kein Lauf an α), beim optimistischen Start auch der Anfangswert aus {0,3; 1; 3; 10; 30; 100}, bei Softmax auch die Temperatur aus {0,03; 0,1; 0,3; 1; 3}.
* **Budgets:** ohne Rutschen 2 000 000 Schritte, mit Rutschen 200 000, beim optimistischen Start 200 000.
* **Vorgerechnet** sind alle gemessenen Läufe (`daten/`, erzeugt mit `tools/wrn_messen.py`); live rechnen die exakten Kurven und der Lauf zum Zuschauen.
* **Softmax** ist nur vorgerechnet: Die Exponentialfunktion kann je nach Rechner im letzten Bit abweichen.

## Ehrliche Grenzen

* **Der Rückfall macht das Wachstum exponentiell.** Führt die falsche Richtung nur ein Feld zurück (am Anfang: stehen bleiben), braucht reines Würfeln im Mittel L · (L + 1) Schritte, bei L = 12 also 156 statt 8 190.
* Die Formeln gelten für diesen Gang, nicht für ein Lager mit Räumen.
* Startwert 0 ist Voraussetzung.
* „Gelöst“ ist bis L = 20 dasselbe wie „mindestens 95 % des bestmöglichen Werts“; ab L = 21 gilt das nicht mehr.
* Mediane aus 30 Läufen streuen stark; für den Vergleich zwischen ε taugt die exakte Rechnung.

Literatur (in Teilen gelesen, die genutzten Stellen am Volltext):

* Koenig, Simmons (1996), *The Effect of Representation and Knowledge on Goal-Directed Exploration with Reinforcement-Learning Algorithms*, Machine Learning 22: warum Q-Learning mit Startwert 0 bis zur ersten Belohnung wie ein Zufallslauf läuft und dafür exponentiell lange brauchen kann.
* Osband, Van Roy, Russo, Wen (2019), *Deep Exploration via Randomized Value Functions*, JMLR 20: ein Beispiel mit Episoden, in dem ε-gieriges Erkunden exponentiell viele Episoden braucht.

## Bewusst nicht umgesetzt

Zählboni, R-Max, Posterior-Sampling und Neugier gehören in die anderen Demos der Reihe; diese Demo zeigt die Größe des Problems und vergleicht nur mit dem hohen Startwert.

## Tests

```bash
pip install -r requirements-dev.txt
pytest tests/ -q
```

Die Suite hat 140 Tests: Handrechnung, ein zweiter Rechenweg für die exakten Werte, Eigenschaften, die App mit AppTest, Stichproben der Messreihe und die Zahlen dieser README gegen die Rechnung und `daten/`.

## Messreihe neu rechnen

```bash
python tools/wrn_messen.py alles
```

Die Läufe nutzen drei Prozesse.

## Dateistruktur

| Datei | Inhalt |
|---|---|
| `app.py` | Streamlit-Oberfläche |
| `rw_rng.py`, `ek_welt.py`, `ek_lerner.py`, `ek_mess.py`, `ek_bonus.py`, `ek_mbie.py`, `ek_raster.py` | gemeinsamer Kern der Reihe (Zufall, Gang und Lager, Lerner, Abstimmung) |
| `wrn_exakt.py` | Formel, Verteilung und Markov-Kette |
| `wrn_beobachten.py` | der Lauf zum Zuschauen |
| `wrn_softmax.py` | Q-Learning mit Softmax (nur vorgerechnet) |
| `wrn_tabellen.py`, `daten/` | vorgerechnete Läufe |
| `wrn_evaluation.py`, `wrn_texte.py`, `wrn_figuren.py`, `wrn_presets.py`, `wrn_layout.py`, `wrn_constants.py` | Verdikte, Texte, Bilder, Schnellstart und Permalink, Layout, feste Werte |
| `modul_frisch.py` | lädt Hilfsmodule nach einem Update neu |
| `tools/wrn_messen.py` | erzeugt die Dateien unter `daten/` |

## Lokal ausführen

```bash
pip install -r requirements.txt
streamlit run app.py
```

Gebaut mit Streamlit, Plotly und NumPy, Python 3.12.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Erkunden bei seltener Belohnung](https://sebastianhanisch.net/konzepte-erkunden.html).
