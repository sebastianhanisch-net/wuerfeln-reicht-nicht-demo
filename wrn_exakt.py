"""Exakte Rechnung für den Gang mit Rückfall (zwei Richtungen je Feld, falsch führt an den Anfang), ohne Lerner und ohne Zufall.

1. Erste Belohnung: L richtige Wahlen in Folge bei Wahrscheinlichkeit 1/2 je Wahl: E = 2^(L+1) - 2 (allgemein für k Richtungen
   (k^(L+1) - k) / (k - 1)). Median und 90-%-Wert aus der Verteilung.
2. "Gelöst" für Q-Learning mit Startwert 0 ohne Rutschen als Markov-Kette: Gelernt wird Feld für Feld von hinten. Auf ungelernten
   Feldern geht es mit Wahrscheinlichkeit 1/2 vor, auf gelernten mit 1 - eps/2; Feld j wird in dem Schritt gelernt, in dem dort die
   richtige Richtung ausgeführt wird. Gelöst ist der Gang, wenn Feld 0 gelernt ist."""

from fractions import Fraction

import numpy as np


def erste_belohnung(L: int, k: int = 2) -> Fraction:
    """Erwartete Schritte bis zur ersten Belohnung bei reinem Würfeln über k Richtungen, exakt."""
    return Fraction(k ** (L + 1) - k, k - 1)


def ohne_rueckfall(L: int) -> int:
    """Erwartete Schritte bei Würfeln, wenn eine falsche Richtung nur ein Feld zurückführt (am Start: stehen bleiben): L(L + 1)."""
    return L * (L + 1)


def geloest(L: int, eps):
    """Erwartete Schritte bis "gelöst" (Zählart der Reihe). `eps` als float oder Fraction; das Ergebnis hat denselben Typ.

    Je Phase (Feld j wird als nächstes gelernt) ist T(i) = a(i) + b(i) * T(0); rückwärts aufgelöst, mit c = 1 - b als Produkt
    der Erfolgswahrscheinlichkeiten, sodass auch bei L = 20 nichts ausgelöscht wird."""
    exakt = isinstance(eps, Fraction)
    eins = Fraction(1) if exakt else 1.0
    halb = eins / 2
    gesamt = 0 * eins
    start = 0
    for f in range(L):                       # f Felder sind schon gelernt (die letzten f)
        j = L - 1 - f                        # dieses Feld wird als nächstes gelernt
        a = [None] * L
        c = [None] * L                       # c(i) = 1 - b(i)
        for i in range(L - 1, -1, -1):
            q = halb if i <= j else eins - eps / 2
            if i == j:                       # richtig -> Ereignis, falsch -> Anfang
                a[i], c[i] = eins, q
            elif i == L - 1:                 # gelerntes letztes Feld: Belohnung oder zurück, beides zum Anfang
                a[i], c[i] = eins, 0 * eins
            else:                            # richtig -> nächstes Feld, falsch -> Anfang
                a[i], c[i] = eins + q * a[i + 1], q * c[i + 1]
        t0 = a[0] / c[0]
        gesamt += a[start] + (eins - c[start]) * t0
        start = j + 1 if j + 1 < L else 0
    return gesamt


def _uebergang(L: int) -> np.ndarray:
    """Übergänge der noch nicht belohnten Felder beim Würfeln (zwei Richtungen): halb zurück an den Anfang, halb ein Feld vor."""
    M = np.zeros((L, L))
    for s in range(L):
        M[s, 0] += 0.5
        if s + 1 < L:
            M[s, s + 1] += 0.5
    return M


def ueberleben(L: int, n: int) -> float:
    """Wahrscheinlichkeit, dass nach n Schritten noch keine Belohnung da war."""
    return float(np.linalg.matrix_power(_uebergang(L), int(n))[0].sum())


def quantil(L: int, q: float) -> int:
    """Kleinste Schrittzahl n, nach der mit Wahrscheinlichkeit mindestens q die erste Belohnung da war (Verdoppeln, dann Halbieren)."""
    M = _uebergang(L)

    def fertig(n):
        return float(np.linalg.matrix_power(M, n)[0].sum()) <= 1.0 - q

    hi = 1
    while not fertig(hi):
        hi *= 2
    lo = hi // 2
    while lo + 1 < hi:
        m = (lo + hi) // 2
        if fertig(m):
            hi = m
        else:
            lo = m
    return hi
