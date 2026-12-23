"""Orakel: die exakten Rechnungen gegen einen anderen Rechenweg (Gleichungssystem in Brüchen bzw. per numpy, Rekursion auf der
Verteilung) und gegen Läufe des Kerns."""

import math
from fractions import Fraction

import numpy as np
import pytest

import wrn_exakt as X
from ek_lerner import q_lauf
from ek_welt import gang


def loese(M, b):
    """Gauß-Elimination mit Brüchen (M x = b)."""
    n = len(b)
    A = [list(M[i]) + [b[i]] for i in range(n)]
    for k in range(n):
        p = next(i for i in range(k, n) if A[i][k] != 0)
        A[k], A[p] = A[p], A[k]
        for i in range(n):
            if i != k and A[i][k] != 0:
                f = A[i][k] / A[k][k]
                A[i] = [x - f * y for x, y in zip(A[i], A[k])]
    return [A[i][n] / A[i][i] for i in range(n)]


def kette_geloest(L, eps):
    """Erwartete Schritte bis "gelöst" aus dem vollen Gleichungssystem je Phase (anderer Aufbau als wrn_exakt)."""
    eins = Fraction(1)
    gesamt, start = Fraction(0), 0
    for f in range(L):
        j = L - 1 - f
        M = [[Fraction(int(r == c)) for c in range(L)] for r in range(L)]
        for i in range(L):
            q = eins / 2 if i <= j else eins - eps / 2
            if i == j:
                M[i][0] -= eins - q
            else:
                M[i][i + 1 if i < L - 1 else 0] -= q
                M[i][0] -= eins - q
        gesamt += loese(M, [eins] * L)[start]
        start = j + 1 if j + 1 < L else 0
    return gesamt


@pytest.mark.parametrize("eps", [Fraction(0), Fraction(1, 10), Fraction(1, 2), Fraction(1)])
def test_kette_gegen_gleichungssystem_in_bruechen(eps):
    for L in range(1, 7):
        assert X.geloest(L, eps) == kette_geloest(L, eps), L


def test_gleitkomma_kette_gegen_bruechen():
    for L in (5, 12, 20):
        for eps in (0.0, 0.3, 1.0):
            exakt = float(X.geloest(L, Fraction(eps).limit_denominator(100)))
            assert abs(X.geloest(L, eps) - exakt) <= 1e-9 * exakt, (L, eps)


@pytest.mark.parametrize("k", [2, 3, 4])
def test_erste_belohnung_gegen_gleichungssystem(k):
    for L in range(1, 9):
        M = [[Fraction(int(r == c)) for c in range(L)] for r in range(L)]
        for s in range(L):
            M[s][0] -= Fraction(k - 1, k)
            if s + 1 < L:
                M[s][s + 1] -= Fraction(1, k)
        assert loese(M, [Fraction(1)] * L)[0] == X.erste_belohnung(L, k)


def test_ohne_rueckfall_gegen_gleichungssystem():
    for L in range(1, 21):
        M = [[Fraction(int(r == c)) for c in range(L)] for r in range(L)]
        for s in range(L):
            M[s][max(s - 1, 0)] -= Fraction(1, 2)
            if s + 1 < L:
                M[s][s + 1] -= Fraction(1, 2)
        assert loese(M, [Fraction(1)] * L)[0] == X.ohne_rueckfall(L), L


def test_ueberleben_und_quantile_gegen_rekursion():
    for L in (2, 4, 7):
        v = np.zeros(L)
        v[0] = 1.0
        verteilung = []
        for _ in range(3000):
            neu = np.zeros(L)
            neu[0] = v.sum() / 2
            neu[1:] += v[:-1] / 2
            v = neu
            verteilung.append(v.sum())
        for n in (1, 5, 50, 500):
            assert abs(X.ueberleben(L, n) - verteilung[n - 1]) < 1e-12
        for q in (0.5, 0.9):
            n = next(i + 1 for i, s in enumerate(verteilung) if s <= 1 - q)
            assert X.quantil(L, q) == n, (L, q)


@pytest.mark.parametrize("eps,L", [(0.0, 4), (0.1, 6), (1.0, 4), (1.0, 6), (0.5, 4)])
def test_kette_gegen_laeufe_des_kerns(eps, L):
    werte = [q_lauf(gang(L, 0.0, s), s, 1_000_000, alpha=0.5, eps=eps)["geloest_nach"] for s in range(3000, 4500)]
    m = sum(werte) / len(werte)
    se = math.sqrt(sum((x - m) ** 2 for x in werte) / (len(werte) - 1) / len(werte))
    assert abs(m - X.geloest(L, eps)) < 4 * se, (m, X.geloest(L, eps), se)
