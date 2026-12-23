"""Jede Zahl aus README und App gegen die exakte Rechnung bzw. daten/ (Zählungen über alle Zellen)."""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

import wrn_exakt as X
import wrn_tabellen as T
import wrn_texte as TX
from ek_mess import TUNE_SICHER
from ek_raster import ALPHA, Q0
from wrn_constants import PRESET_HELP

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8").replace("\u00a0", " ")


def zahl(x, stellen=0):
    return f"{float(x):,.{stellen}f}".replace(",", " ").replace(".", ",")


def median_text(m):
    return zahl(m) if m == int(m) else zahl(m, 1)


def tabelle(ueberschrift):
    """Zeilen der ersten Tabelle nach der Überschrift als Liste von Zellenlisten (ohne Trennzeile)."""
    teil = README.split(ueberschrift, 1)[1]
    zeilen = []
    for z in teil.splitlines():
        if z.startswith("|"):
            if not set(z) <= set("|-: "):
                zeilen.append([c.strip() for c in z.strip("|").split("|")])
        elif zeilen:
            break
    return zeilen


def test_tabelle_erste_belohnung():
    kopf, mittel, median = tabelle("### Erste Belohnung (exakt)")[:3]
    laengen = [int(x) for x in kopf[1:]]
    assert laengen == [2, 4, 6, 8, 10, 12, 14, 20]
    assert mittel[1:] == [zahl(X.erste_belohnung(L)) for L in laengen]
    assert median[1:] == [zahl(X.quantil(L, 0.5)) for L in laengen]


def test_beispiele_im_fliesstext():
    assert f"Bei 5 Feldern sind es im Mittel {zahl(X.erste_belohnung(5))} Schritte, bei 10 Feldern {zahl(X.erste_belohnung(10))}, bei 20 Feldern {zahl(X.erste_belohnung(20))}." in README
    assert X.erste_belohnung(20) > 2_000_000
    assert f"Bei L = 8 braucht die Hälfte der Läufe höchstens {zahl(X.quantil(8, 0.5))} Schritte, 9 von 10 höchstens {zahl(X.quantil(8, 0.9))}." in README


def test_geloest_exakt():
    assert f"bei L = 12 im Mittel {zahl(round(X.geloest(12, 0.0)))} Schritte ohne Erkunden (ε = 0) und {zahl(round(X.geloest(12, 1.0)))} beim reinen Würfeln" in README
    spanne = max((X.geloest(L, 0.0) - X.geloest(L, 1.0)) / X.geloest(L, 1.0) for L in range(1, 21))
    assert f"Über L = 1 bis 20 liegt ε = 0 höchstens {zahl(100 * spanne, 1)} % über ε = 1." in README
    assert f"Bei L = 20 sind es {zahl(round(X.geloest(20, 0.0)))} Schritte, rund das Doppelte der ersten Belohnung." in README
    assert abs(X.geloest(20, 0.0) / float(X.erste_belohnung(20)) - 2) < 0.01


def test_mediane_ohne_rutschen():
    zeilen = tabelle("Gemessene Mediane über 30 Läufe")
    laengen = [int(x) for x in zeilen[0][1:]]
    assert laengen == T.laengen()
    quelle = {"ε = 0": ("eps", 0.0), "ε = 0,1": ("eps", 0.1), "ε = 1 (Würfeln)": ("eps", 1.0), "Softmax, abgestimmt": ("softmax", None), "optimistischer Start": ("opt", None)}
    assert [z[0] for z in zeilen[1:]] == list(quelle)
    for z in zeilen[1:]:
        verfahren, eps = quelle[z[0]]
        erwartet = [median_text(T.zelle(0.0, L, verfahren, eps).median) for L in laengen]
        assert z[1:] == erwartet, z[0]
        assert all(T.zelle(0.0, L, verfahren, eps).nie == 0 for L in laengen)


def test_nie_tabelle_und_saetze():
    zeilen = tabelle("innerhalb von 200 000 Schritten nicht gelöst haben")
    alphas = [float(c.replace("α = ", "").replace(",", ".")) for c in zeilen[0][1:]]
    assert alphas == sorted(ALPHA, reverse=True)
    assert [int(z[0]) for z in zeilen[1:]] == T.laengen()
    for z in zeilen[1:]:
        L = int(z[0])
        assert z[1:] == [f"{T.nie_anzahl(L, a, 200_000)[0]} von 500" for a in alphas], L
    nie = [[T.nie_anzahl(L, a, 200_000)[0] / 500 for L in T.laengen()] for a in alphas]
    assert f"Von 500 Läufen blieben je Zelle mindestens {zahl(min(min(z) for z in nie) * 500)} und höchstens {zahl(max(max(z) for z in nie) * 500)} ungelöst." in README
    assert "Die Läufe mit α = 0,5, 0,3 und 0,1 brauchten in jeder der sieben Längen einzeln gleich viele Schritte." in README
    for L in T.laengen():
        assert T.nie_laeufe()[(L, 0.5, 200_000)] == T.nie_laeufe()[(L, 0.3, 200_000)] == T.nie_laeufe()[(L, 0.1, 200_000)], L
    for L in (8, 14):
        kurz, n = T.nie_anzahl(L, 1.0, 2_000_000, bis=20_000)
        mittel = T.nie_anzahl(L, 1.0, 2_000_000, bis=200_000)[0]
        lang = T.nie_anzahl(L, 1.0, 2_000_000)[0]
        assert n == 100
        assert f"Bei L = {L} und α = 1 sind es bis 20 000 Schritte {kurz} von 100, bis 200 000 {mittel} von 100 und bis 2 000 000 {lang} von 100" in README, L
        # dieselben 100 Zufalls-Seeds wie die ersten 100 Läufe mit dem kürzeren Budget
        kurz_lauf = T.nie_laeufe()[(L, 1.0, 200_000)][:100]
        lang_lauf = T.nie_laeufe()[(L, 1.0, 2_000_000)]
        assert all(a == b if a is not None else (b is None or b > 200_000) for a, b in zip(kurz_lauf, lang_lauf)), L
    assert T.nie_anzahl(8, 1.0, 2_000_000, bis=200_000)[0] - T.nie_anzahl(8, 1.0, 2_000_000)[0] <= 5          # bei L = 8 ändert mehr Budget wenig
    assert T.nie_anzahl(14, 1.0, 2_000_000, bis=200_000)[0] - T.nie_anzahl(14, 1.0, 2_000_000)[0] >= 30        # bei L = 14 viel


def test_mit_erkunden_hoechstens_wenige_ungeloest():
    nie = [z.nie for (p, _, v, e), z in T.zellen().items() if p == 0.1 and v == "eps" and e and e > 0]
    assert len(nie) == 7 * 4
    assert f"Mit ε > 0 (0,01 bis 1) blieb von 30 Läufen je Zelle höchstens {max(nie)} ungelöst." in README


def test_optimistischer_start():
    assert f"Bei L = 12 ohne Rutschen braucht er im Median {median_text(T.zelle(0.0, 12, 'opt').median)} Schritte, ε = 0,1 braucht {median_text(T.zelle(0.0, 12, 'eps', 0.1).median)}." in README
    werte = [median_text(T.zelle(0.1, L, "opt").median) for L in T.laengen()]
    assert f"Mit 10 % Rutschen: {', '.join(werte[:-1])} und {werte[-1]} Schritte für L = 2 bis 14, ohne ungelösten Lauf." in README
    assert all(T.zelle(0.1, L, "opt").nie == 0 for L in T.laengen())


def test_optimistischer_start_ist_in_jeder_zelle_schneller_als_epsilon():
    for p in (0.0, 0.1):
        for L in T.laengen():
            opt = T.zelle(p, L, "opt").median
            assert all(opt <= T.zelle(p, L, "eps", e).median for e in ((0.0, 0.1, 1.0) if p == 0.0 else (0.01, 0.1, 0.5, 1.0))), (p, L)


def test_keine_einstellung_des_optimistischen_starts_am_rand_des_anfangswerts():
    q = [z.q0 for (_, _, v, _), z in T.zellen().items() if v == "opt"]
    assert len(q) == 14 and min(Q0) < min(q) and max(q) < max(Q0)


def test_methodik_nennt_raster_und_seeds():
    assert f"Zufalls-Seeds {TUNE_SICHER[0]} bis {TUNE_SICHER[-1]}" in README and "**Messen** auf 3000 bis 3029" in README
    assert "α aus {1; 0,5; 0,3; 0,1}" in README and "aus {0,3; 1; 3; 10; 30; 100}" in README and "aus {0,03; 0,1; 0,3; 1; 3}" in README
    assert sorted(Q0) == [0.3, 1.0, 3.0, 10.0, 30.0, 100.0]
    assert "ohne Rutschen 2 000 000 Schritte, mit Rutschen 200 000, beim optimistischen Start 200 000" in README
    assert {z.budget for (p, _, v, _), z in T.zellen().items() if p == 0.0 and v != "opt"} == {2_000_000}
    assert {z.budget for (p, _, v, _), z in T.zellen().items() if p == 0.1 or v == "opt"} == {200_000}


def test_ohne_rueckfall():
    assert f"braucht reines Würfeln im Mittel L · (L + 1) Schritte, bei L = 12 also {zahl(X.ohne_rueckfall(12))} statt {zahl(X.erste_belohnung(12))}." in README


def test_zahlen_in_app_texten():
    assert X.erste_belohnung(12) == 8190 and "rund 8 000 Schritte" in PRESET_HELP["Langer Gang (12 Felder)"]
    text = TX.ohne_rueckfall_text().replace("\u00a0", " ")
    assert "bei L = 12 sind es 156 statt 8 190" in text
    satz = TX.satz_rutschen().replace("\u00a0", " ")
    assert f"{T.nie_anzahl(8, 1.0, 200_000)[0]} von 500 Läufen (L = 8)" in satz and f"{T.nie_anzahl(14, 1.0, 200_000)[0]} von 500 Läufen (L = 14)" in satz


def test_testzahl_in_der_readme():
    erg = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "tests"], cwd=ROOT, capture_output=True, text=True,
                         env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    n = int(re.search(r"(\d+) tests? collected", erg.stdout).group(1))
    assert f"Die Suite hat {n} Tests" in README
