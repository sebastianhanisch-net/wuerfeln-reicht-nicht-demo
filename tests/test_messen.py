"""Stichproben der Messreihe: Die Zeilen in daten/ werden mit dem Kern neu gerechnet. Die Läufe (außer Softmax) verwenden nur
Grundrechenarten und SplitMix64, die Schrittzahlen sind deshalb auf jedem Rechner gleich. Dazu die Abstimmung einer kleinen Zelle."""

import pytest

import wrn_tabellen as T
from ek_mess import MESS, TUNE_SICHER, abstimmen_sicher, lauf
from ek_lerner import q_lauf
from ek_raster import ALPHA, RASTER
from ek_welt import gang

KLEIN = (2, 4, 6, 8)


@pytest.mark.slow
@pytest.mark.parametrize("p", [0.0, 0.1])
@pytest.mark.parametrize("L", KLEIN)
def test_zellen_mit_eps_und_optimistischem_start_werden_nachgerechnet(p, L):
    zellen = [z for (pp, ll, v, _), z in T.zellen().items() if pp == p and ll == L and v in ("eps", "opt")]
    assert len(zellen) == (4 if p == 0.0 else 6)          # je ε eine Zelle und der optimistische Start
    for z in zellen:
        cfg = dict(alpha=z.alpha, eps=z.eps) if z.verfahren == "eps" else dict(alpha=z.alpha, q0=z.q0)
        neu = [lauf(z.verfahren, cfg, ("gang", L, p), s, z.budget) for s in MESS]
        assert tuple(r["geloest_nach"] for r in neu) == z.werte, (p, L, z.verfahren, z.eps)
        assert tuple(r["treffer"] for r in neu) == z.treffer


@pytest.mark.slow
@pytest.mark.parametrize("L", KLEIN)
def test_laeufe_ohne_erkunden_unter_rutschen_werden_nachgerechnet(L):
    for alpha in (1.0, 0.3):
        werte = T.nie_laeufe()[(L, alpha, 200_000)]
        for i in range(0, 10):
            neu = q_lauf(gang(L, 0.1, 3000 + i), 3000 + i, 200_000, alpha=alpha, eps=0.0)["geloest_nach"]
            assert neu == werte[i], (L, alpha, 3000 + i)


@pytest.mark.slow
@pytest.mark.parametrize("L", [2, 4])
def test_abstimmung_waehlt_dieselbe_einstellung(L):
    z = T.zelle(0.1, L, "opt")
    cfg, _, _ = abstimmen_sicher(lambda c, s: lauf("opt", c, ("gang", L, 0.1), s, z.budget), RASTER["opt"], seeds=TUNE_SICHER)
    assert cfg == dict(alpha=z.alpha, q0=z.q0)


def test_die_messreihe_ist_vollstaendig():
    assert T.laengen() == [2, 4, 6, 8, 10, 12, 14]
    zellen = T.zellen()
    for L in T.laengen():
        for e in (0.0, 0.1, 1.0):
            assert zellen[(0.0, L, "eps", e)].n == 30
        for e in (0.0, 0.01, 0.1, 0.5, 1.0):
            assert zellen[(0.1, L, "eps", e)].n == 30
        for p in (0.0, 0.1):
            assert zellen[(p, L, "opt", None)].n == 30 and zellen[(p, L, "softmax", None)].n == 30
    assert T.nie_alphas() == sorted(ALPHA, reverse=True)
    for L in T.laengen():
        for alpha in ALPHA:
            assert T.nie_anzahl(L, alpha, 200_000)[1] == 500
    for L in (8, 14):
        assert T.nie_anzahl(L, 1.0, 2_000_000)[1] == 100


@pytest.mark.parametrize("name", ["wrn_laeufe.csv", "wrn_abstimmung.csv", "wrn_nie.csv", "wrn_softmax.csv", "wrn_softmax_abstimmung.csv"])
def test_datendateien_haben_lf(name):
    assert b"\r\n" not in (T.DATEN / name).read_bytes()
