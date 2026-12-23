"""Vorgerechnete Zahlen der Demo: liest daten/*.csv. Erzeugt werden die Dateien mit `tools/wrn_messen.py`.

Zählart: Schritte bis "gelöst", nachdem die Belohnung einmal gesehen wurde (`geloest_nach`); leer = nie im Budget.
Kennzahl: Median über die Läufe, dazu die Zahl der Läufe ohne Lösung."""

import csv
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from ek_mess import median

DATEN = Path(__file__).resolve().parent / "daten"


@dataclass(frozen=True)
class Zelle:
    p: float
    L: int
    verfahren: str            # 'eps' | 'opt' | 'softmax'
    eps: float | None
    alpha: float
    q0: float | None
    tau: float | None
    budget: int
    werte: tuple              # je Lauf: Schritte bis gelöst oder None
    treffer: tuple            # je Lauf: Schritt der ersten Belohnung oder None

    @property
    def median(self) -> float:
        return median(self.werte)

    @property
    def nie(self) -> int:
        return sum(v is None for v in self.werte)

    @property
    def n(self) -> int:
        return len(self.werte)


def _zahl(text, typ=float):
    return None if text == "" else typ(text)


def _lies(name):
    with open(DATEN / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=None)
def zellen() -> dict:
    """(p, L, verfahren, eps) -> Zelle; eps ist nur für verfahren 'eps' gesetzt."""
    roh: dict = {}
    for name in ("wrn_laeufe.csv", "wrn_softmax.csv"):
        for z in _lies(name):
            key = (float(z["p"]), int(z["L"]), z["verfahren"], _zahl(z["eps"]))
            roh.setdefault(key, []).append(z)
    aus = {}
    for key, zeilen in roh.items():
        e = zeilen[0]
        aus[key] = Zelle(
            p=key[0], L=key[1], verfahren=key[2], eps=key[3], alpha=float(e["alpha"]), q0=_zahl(e["q0"]), tau=_zahl(e["tau"]), budget=int(e["budget"]),
            werte=tuple(_zahl(z["geloest_nach"], int) for z in zeilen), treffer=tuple(_zahl(z["treffer"], int) for z in zeilen),
        )
    return aus


def zelle(p: float, L: int, verfahren: str, eps: float | None = None) -> Zelle:
    return zellen()[(p, L, verfahren, eps)]


def laengen() -> list:
    return sorted({k[1] for k in zellen()})


def optimistisch_mediane(p: float = 0.0) -> list:
    """[(L, Median)] des optimistischen Starts für die vorgerechneten Längen."""
    return [(L, zelle(p, L, "opt").median) for L in laengen()]


@lru_cache(maxsize=None)
def nie_laeufe() -> dict:
    """(L, alpha, Budget) -> Tupel der Läufe (geloest_nach oder None) ohne Erkunden unter Rutschen 10 %."""
    aus: dict = {}
    for z in _lies("wrn_nie.csv"):
        aus.setdefault((int(z["L"]), float(z["alpha"]), int(z["budget"])), []).append(_zahl(z["geloest_nach"], int))
    return {k: tuple(v) for k, v in aus.items()}


def nie_anzahl(L: int, alpha: float, budget: int, bis: int | None = None) -> tuple:
    """(Läufe ohne Lösung bis zu `bis` Schritten, Zahl der Läufe). `bis` ohne Angabe = Budget; `bis` <= Budget."""
    werte = nie_laeufe()[(L, alpha, budget)]
    grenze = budget if bis is None else bis
    assert grenze <= budget
    return sum(v is None or v > grenze for v in werte), len(werte)


def nie_laengen() -> list:
    return sorted({k[0] for k in nie_laeufe()})


def nie_alphas() -> list:
    return sorted({k[1] for k in nie_laeufe()}, reverse=True)


def ohne_loesung_text(z: Zelle) -> str:
    return "0" if z.nie == 0 else f"{z.nie} von {z.n}"


def anzeige_median(x: float) -> str:
    """Median für Tabellen: inf = nie, sonst ganze Zahl oder eine Nachkommastelle mit Komma."""
    if x == math.inf:
        return "nie"
    if x == int(x):
        return f"{int(x):,}".replace(",", " ")
    return f"{x:,.1f}".replace(",", " ").replace(".", ",")
