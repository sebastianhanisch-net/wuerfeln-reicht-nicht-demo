"""Mini-Instanz von Hand: Gang mit L = 2, richtig ist auf beiden Feldern Richtung 0.

Von Hand:
  T0 = 1 + T0/2 + T1/2 und T1 = 1 + T0/2 ergeben T0 = 6 = 2^3 - 2.
  P(noch keine Belohnung nach n Schritten) = (keine zwei Richtigen hintereinander): 1, 3/4, 5/8, 1/2 für n = 1..4, Median also 4.
  Nach der ersten Belohnung fehlt nur noch Feld 0: dort ist jede Wahl ein Münzwurf, also im Mittel 2 Schritte mehr: E[gelöst] = 8.
  Spur mit alpha = 1 und festen Würfen: Schritt 1 falsch (Q bleibt 0), Schritt 2 richtig nach Feld 1 (Q bleibt 0), Schritt 3 richtig ->
  Belohnung, Q(1,0) = 1; Schritt 4 in Feld 0 richtig -> Q(0,0) = 0,99; gelöst in Schritt 4."""

from fractions import Fraction

import numpy as np

import wrn_exakt as X
from ek_lerner import q_lauf
from ek_welt import STROM_TIE, gang


def test_erste_belohnung_und_verteilung():
    assert X.erste_belohnung(2) == Fraction(6) == 2 ** 3 - 2
    for n, soll in ((1, 1.0), (2, 3 / 4), (3, 5 / 8), (4, 1 / 2)):
        assert abs(X.ueberleben(2, n) - soll) < 1e-12
    assert X.quantil(2, 0.5) == 4


def test_geloest_ist_acht_fuer_jedes_eps():
    for eps in (Fraction(0), Fraction(1, 10), Fraction(1)):
        assert X.geloest(2, eps) == Fraction(8)


def test_drei_richtungen():
    # (3^3 - 3) / 2 = 12: T0 = 1 + 2/3 T0 + T1/3, T1 = 1 + 2/3 T0
    assert X.erste_belohnung(2, 3) == Fraction(12)


def _gang_richtung_null(L):
    w = gang(L, 0.0, 0)
    w.korrekt = [0] * L
    w.nxt = [[(s + 1 if s < L - 1 else 0), 0] for s in range(L)]
    w.rew = [[(1.0 if s == L - 1 else 0.0), 0.0] for s in range(L)]
    return w


def test_spur_von_hand_mit_festen_wuerfen():
    tie = [0.7, 0.2, 0.2, 0.2, 0.2]

    def quelle(strom, t0, n):
        werte = tie if strom == STROM_TIE else []
        return np.array([werte[t] if t < len(werte) else 0.0 for t in range(t0, t0 + n)])

    spur = []
    erg = q_lauf(_gang_richtung_null(2), 0, 20, alpha=1.0, q0=0.0, quelle=quelle, spur=spur)
    soll = [(1, 0, 1, 0.0), (2, 0, 0, 0.0), (3, 1, 0, 1.0), (4, 0, 0, 0.99)]
    for (t, s, a, q), z in zip(soll, spur):
        assert (z[0], z[1], z[2]) == (t, s, a)
        assert abs(z[5] - q) < 1e-12
    assert erg["treffer"] == 3 and erg["geloest_nach"] == 4
