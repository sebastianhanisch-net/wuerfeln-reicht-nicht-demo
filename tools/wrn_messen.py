"""Messreihe der Demo: erzeugt die Dateien unter daten/ neu.

Aufruf (im Ordner der Demo, mit bis zu drei Prozessen):
    python tools/wrn_messen.py mediane   # daten/wrn_laeufe.csv und daten/wrn_abstimmung.csv
    python tools/wrn_messen.py softmax   # Softmax-Zeile dazu (schreibt daten/wrn_softmax.csv)
    python tools/wrn_messen.py nie       # daten/wrn_nie.csv (ohne Erkunden unter Rutschen, 500 Läufe je Zelle)
    python tools/wrn_messen.py alles

Festlegungen der Reihe: Abstimm-Seeds 1100 bis 1129, erst die wenigsten Läufe ohne Lösung, dann der kleinste Median
(ek_mess.abstimmen_sicher); gemessen auf den Seeds 3000 bis 3029; Zählart geloest_nach."""

import csv
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "1"

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ek_lerner import q_lauf  # noqa: E402
from ek_mess import MESS, TUNE_SICHER, abstimmen_sicher, lauf  # noqa: E402
from ek_raster import ALPHA, AUFGABEN, RASTER  # noqa: E402
from ek_welt import gang  # noqa: E402
from wrn_softmax import softmax_lauf  # noqa: E402

DATEN = ROOT / "daten"
PROZESSE = 3

LAENGEN = (2, 4, 6, 8, 10, 12, 14)
RUTSCHEN = (0.0, 0.1)
EPSILONS = {0.0: (0.0, 0.1, 1.0), 0.1: (0.0, 0.01, 0.1, 0.5, 1.0)}
TAUS = (0.03, 0.1, 0.3, 1.0, 3.0)
BUDGET_P = 2_000_000            # p = 0: ohne Rutschen; bis L = 12 lösen alle Läufe auch innerhalb von 200 000 Schritten
BUDGET_RUTSCH = AUFGABEN["gang12p"][1]     # p = 0,1: dasselbe Budget wie in den anderen Demos der Reihe
BUDGET_OPT = AUFGABEN["gang12"][1]

NIE_LAEUFE = 500
NIE_SEEDS = range(3000, 3000 + NIE_LAEUFE)
NIE_BUDGET = 200_000
NIE_LANG = 2_000_000             # dieselbe Messung mit zehnfachem Budget, nur alpha = 1 und L = 8, 14
NIE_LANG_LAEUFE = 100


def budget(p):
    return BUDGET_P if p == 0.0 else BUDGET_RUTSCH


def _abstimm_und_messe(auftrag):
    """Eine Zelle: (verfahren, p, L, eps). verfahren 'eps' oder 'opt'."""
    verfahren, p, L, eps = auftrag
    spec = ("gang", L, p)
    b = budget(p) if verfahren == "eps" else BUDGET_OPT
    if verfahren == "eps":
        raster = [dict(alpha=a, eps=eps) for a in ALPHA]
        if p == 0.0:
            raster = raster[:1]      # ohne Rutschen hängt der Lauf nicht an alpha (tests/test_eigenschaften.py)
    else:
        raster = RASTER["opt"]
    cfg, md, fehl = abstimmen_sicher(lambda c, s: lauf(verfahren, c, spec, s, b), raster, seeds=TUNE_SICHER)
    zeilen = []
    for seed in MESS:
        r = lauf(verfahren, cfg, spec, seed, b)
        zeilen.append((r["treffer"], r["geloest_nach"], seed))
    return auftrag, cfg, md, fehl, b, zeilen


def _softmax_zelle(auftrag):
    p, L = auftrag
    spec = ("gang", L, p)
    b = budget(p)
    raster = [dict(alpha=a, tau=t) for a in ALPHA for t in TAUS]
    cfg, md, fehl = abstimmen_sicher(lambda c, s: softmax_lauf(spec, s, b, c["alpha"], c["tau"]), raster, seeds=TUNE_SICHER)
    zeilen = []
    for seed in MESS:
        r = softmax_lauf(spec, seed, b, cfg["alpha"], cfg["tau"])
        zeilen.append((r["treffer"], r["geloest_nach"], seed))
    return auftrag, cfg, md, fehl, b, zeilen


def _nie_zelle(auftrag):
    L, alpha, b, seeds = auftrag
    zeilen = []
    for seed in seeds:
        r = q_lauf(gang(L, 0.1, seed), seed, b, alpha=alpha, eps=0.0)
        zeilen.append((L, alpha, b, seed, r["treffer"], r["geloest_nach"]))
    return auftrag, zeilen


def _leer(x):
    return "" if x is None else x


def _schreibe(name, kopf, zeilen):
    DATEN.mkdir(exist_ok=True)
    with open(DATEN / name, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(kopf)
        w.writerows([[_leer(x) for x in z] for z in zeilen])


LAUF_KOPF = ("p", "L", "verfahren", "alpha", "eps", "q0", "tau", "budget", "seed", "treffer", "geloest_nach")
ABSTIMM_KOPF = ("p", "L", "verfahren", "alpha", "eps", "q0", "tau", "budget", "abstimm_median", "abstimm_ohne_loesung")


def _zeilen(auftrag_verfahren, p, L, eps, cfg, md, fehl, b, roh):
    basis = (p, L, auftrag_verfahren, cfg.get("alpha"), eps if auftrag_verfahren == "eps" else None, cfg.get("q0"), cfg.get("tau"), b)
    laeufe = [basis + (seed, tr, gel) for tr, gel, seed in roh]
    abstimmung = basis + (None if md == float("inf") else md, fehl)
    return laeufe, abstimmung


def mediane(pool):
    auftraege = [("eps", p, L, eps) for p in RUTSCHEN for L in LAENGEN for eps in EPSILONS[p]]
    auftraege += [("opt", p, L, None) for p in RUTSCHEN for L in LAENGEN]
    # lange Zellen zuerst, damit die drei Prozesse gleichmäßig arbeiten
    auftraege.sort(key=lambda a: (-a[2], a[1], str(a[3])))
    ergebnisse = sorted(pool.map(_abstimm_und_messe, auftraege, chunksize=1), key=lambda e: (e[0][1], e[0][2], e[0][0], e[0][3] or 0))
    laeufe, abst = [], []
    for (verfahren, p, L, eps), cfg, md, fehl, b, roh in ergebnisse:
        l, a = _zeilen(verfahren, p, L, eps, cfg, md, fehl, b, roh)
        laeufe += l
        abst.append(a)
    _schreibe("wrn_laeufe.csv", LAUF_KOPF, laeufe)
    _schreibe("wrn_abstimmung.csv", ABSTIMM_KOPF, abst)


def softmax(pool):
    auftraege = [(p, L) for p in RUTSCHEN for L in LAENGEN]
    auftraege.sort(key=lambda a: -a[1])
    ergebnisse = sorted(pool.map(_softmax_zelle, auftraege, chunksize=1), key=lambda e: e[0])
    laeufe, abst = [], []
    for (p, L), cfg, md, fehl, b, roh in ergebnisse:
        l, a = _zeilen("softmax", p, L, None, cfg, md, fehl, b, roh)
        laeufe += l
        abst.append(a)
    _schreibe("wrn_softmax.csv", LAUF_KOPF, laeufe)
    _schreibe("wrn_softmax_abstimmung.csv", ABSTIMM_KOPF, abst)


def nie(pool):
    auftraege = [(L, a, NIE_BUDGET, NIE_SEEDS) for L in LAENGEN for a in ALPHA]
    auftraege += [(L, 1.0, NIE_LANG, range(3000, 3000 + NIE_LANG_LAEUFE)) for L in (8, 14)]
    auftraege.sort(key=lambda a: (-a[2], -a[0]))
    ergebnisse = sorted(pool.map(_nie_zelle, auftraege, chunksize=1), key=lambda e: (e[0][2], e[0][0], -e[0][1]))
    zeilen = [z for _, block in ergebnisse for z in block]
    _schreibe("wrn_nie.csv", ("L", "alpha", "budget", "seed", "treffer", "geloest_nach"), zeilen)


def main(was):
    t0 = time.time()
    teile = {"mediane": mediane, "softmax": softmax, "nie": nie}
    if was != "alles" and was not in teile:
        raise SystemExit("Aufruf: wrn_messen.py mediane|softmax|nie|alles")
    with Pool(PROZESSE) as pool:
        for name, fn in teile.items():
            if was in (name, "alles"):
                t = time.time()
                fn(pool)
                print(f"{name}: {time.time() - t:.0f} s", flush=True)
    print(f"gesamt {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "alles")
