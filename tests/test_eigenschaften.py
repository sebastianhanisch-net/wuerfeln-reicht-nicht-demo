"""Eigenschaften, die die Aussagen der Seite tragen: vor der ersten Belohnung sind alle Werte exakt 0, ε, α, τ und Rutschen ändern die
Wartezeit nicht, "gelöst" fällt bis L = 20 mit "jedes Feld richtig" zusammen."""

import math

import pytest

import wrn_exakt as X
from ek_lerner import q_lauf
from ek_welt import SCHWELLE, gang
from wrn_softmax import softmax_lauf


def _mittel_und_se(werte):
    m = sum(werte) / len(werte)
    return m, math.sqrt(sum((x - m) ** 2 for x in werte) / (len(werte) - 1) / len(werte))


@pytest.mark.parametrize("p,eps", [(0.0, 0.0), (0.0, 0.3), (0.1, 0.1), (0.1, 1.0)])
def test_vor_der_ersten_belohnung_sind_alle_werte_null(p, eps):
    for seed in range(3000, 3020):
        spur = []
        erg = q_lauf(gang(6, p, seed), seed, 100_000, alpha=0.5, eps=eps, spur=spur)
        t = erg["treffer"] or len(spur)
        assert all(z[5] == 0.0 for z in spur[: t - 1])


@pytest.mark.parametrize("p,eps", [(0.0, 0.0), (0.0, 0.1), (0.0, 1.0), (0.1, 0.1), (0.1, 1.0), (0.2, 0.5)])
def test_wartezeit_hat_das_mittel_der_formel_fuer_jedes_eps_und_p(p, eps):
    L = 5
    werte = [q_lauf(gang(L, p, s), s, 100_000, alpha=1.0, eps=eps)["treffer"] for s in range(3000, 4500)]
    m, se = _mittel_und_se(werte)
    assert abs(m - X.erste_belohnung(L)) < 4 * se, (m, se)


def test_softmax_wartezeit_hat_dasselbe_mittel_bei_jeder_temperatur():
    L = 5
    for tau in (0.03, 3.0):
        werte = [softmax_lauf(("gang", L, 0.0), s, 100_000, 0.5, tau)["treffer"] for s in range(3000, 4500)]
        m, se = _mittel_und_se(werte)
        assert abs(m - X.erste_belohnung(L)) < 4 * se, (tau, m, se)


def test_softmax_mit_temperatur_null_ist_der_kern_ohne_zufall():
    for p in (0.0, 0.1):
        for seed in range(3000, 3010):
            a = softmax_lauf(("gang", 6, p), seed, 200_000, 0.5, 0.0)
            b = q_lauf(gang(6, p, seed), seed, 200_000, alpha=0.5, eps=0.0)
            assert (a["treffer"], a["geloest_nach"]) == (b["treffer"], b["geloest_nach"])


def test_ohne_rutschen_haengt_kein_lauf_an_alpha():
    for eps in (0.0, 0.1, 1.0):
        for L in (4, 8):
            for seed in range(1100, 1130):
                werte = {q_lauf(gang(L, 0.0, seed), seed, 500_000, alpha=a, eps=eps)["geloest_nach"] for a in (1.0, 0.5, 0.3, 0.1)}
                assert len(werte) == 1, (eps, L, seed, werte)


def test_geloest_faellt_monoton_mit_eps_und_bleibt_unter_zwei_prozent():
    for L in range(1, 21):
        werte = [X.geloest(L, e / 20) for e in range(21)]
        assert all(b <= a * (1 + 1e-12) for a, b in zip(werte, werte[1:])), L
        assert (werte[0] - werte[-1]) / werte[-1] < 0.02, L
        assert werte[-1] >= float(X.erste_belohnung(L))


def test_geloest_kostet_bei_langen_gaengen_fast_das_doppelte():
    v = X.geloest(20, 0.0) / float(X.erste_belohnung(20))
    assert abs(v - 2.0) < 0.001


def _anteil_mit_einem_offenen_feld(L, i):
    w = gang(L, 0.0, 3)
    masken = [3 if s == i else 1 << w.korrekt[s] for s in range(L)]
    return w.wert_maske(masken) / w.vstern()


def test_bis_L20_ist_geloest_dasselbe_wie_95_prozent():
    """Jede Politik, in der auch nur ein Feld noch unentschieden ist, liegt unter der Schwelle; mehr offene oder falsche Felder sind schlechter."""
    for L in range(2, 21):
        assert max(_anteil_mit_einem_offenen_feld(L, i) for i in range(L)) < SCHWELLE, L


def test_ab_L21_genuegt_eine_politik_mit_offenem_anfangsfeld():
    assert _anteil_mit_einem_offenen_feld(21, 0) >= SCHWELLE
