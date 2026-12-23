"""Verdikte als reine Funktionen: Schwellen und jede Zahl im Text."""

import wrn_evaluation as E
import wrn_exakt as X

N = E.NBSP


def test_wartezeit_nennt_die_exakten_zahlen():
    art, text = E.verdict_wartezeit(8, 0.1)
    assert art == "info"
    assert "510 Schritte" in text and f"1{N}023 Schritte" in text and "ε = 0,1" in text
    assert round(E.eps_spanne(8), 1) == 1.1 and "1,1 %" in text
    assert round(X.geloest(8, 0.1)) == 1023


def test_wartezeit_bei_kurzem_gang_ohne_unterschied():
    art, text = E.verdict_wartezeit(2, 0.0)
    assert "6 Schritte" in text and "8 Schritte" in text and "0,0 %" in text and "ε = 0 " in text


def test_lauf_schwellen():
    median, q90 = 356, 1166
    assert E.verdict_lauf(8, 355, median, q90)[0] == "success"
    assert E.verdict_lauf(8, 356, median, q90)[0] == "info"          # Median selbst ist gewöhnlich
    assert E.verdict_lauf(8, 1166, median, q90)[0] == "info"         # Grenze gehört noch dazu
    assert E.verdict_lauf(8, 1167, median, q90)[0] == "warning"
    assert "1 167" in E.verdict_lauf(8, 1167, median, q90)[1].replace(N, " ")


def test_zahlenformat():
    assert E.zahl(2097150) == f"2{N}097{N}150"
    assert E.zahl(1.5, 1) == "1,5"
    assert E.zahl(8) == "8"
    assert E.eps_text(0.1) == "0,1" and E.eps_text(0.05) == "0,05" and E.eps_text(0.0) == "0" and E.eps_text(1.0) == "1"
