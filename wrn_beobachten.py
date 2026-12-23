"""Ein Lauf zum Zuschauen: Q-Learning mit Startwert 0 im Gang ohne Rutschen (Kern `q_lauf`), aufgezeichnet bis zur ersten Belohnung.

Vor der ersten Belohnung sind alle Schätzwerte 0. Jede Wahl ist deshalb ein Gleichstand, den der Zufall entscheidet. Das gilt für jedes
eps: Der Lauf sieht für jedes eps in der Verteilung gleich aus."""

from dataclasses import dataclass

from ek_lerner import q_lauf
from ek_welt import gang

BUDGET = 5_000_000


@dataclass(frozen=True)
class Lauf:
    L: int
    seed: int
    treffer: int                 # Schritt, in dem die erste Belohnung kam
    positionen: tuple            # Feld nach 0, 1, ..., treffer Schritten (L = Ziel)
    rueckwuerfe: int             # wie oft der Lauf von weiter vorn an den Anfang geworfen wurde
    richtig: tuple               # richtige Richtung (0 oder 1) je Feld


def beobachte(L: int, seed: int) -> Lauf:
    welt = gang(L, 0.0, seed)
    spur: list = []
    erg = q_lauf(welt, seed, BUDGET, alpha=1.0, eps=0.0, spur=spur)
    t = erg["treffer"]
    positionen = [0]
    rueckwuerfe = 0
    for _, s, _, s2, r, _ in spur[:t]:
        positionen.append(L if r > 0 else s2)
        if r <= 0 and s > 0 and s2 == 0:
            rueckwuerfe += 1
    return Lauf(L, seed, t, tuple(positionen), rueckwuerfe, tuple(welt.korrekt))
