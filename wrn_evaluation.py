"""Zahlenformat und Verdikte (reine Funktionen: (Art, Text); die App ruft getattr(st, Art)(Text))."""

from fractions import Fraction

import wrn_exakt as X

NBSP = "\u00a0"


def zahl(x, stellen: int = 0) -> str:
    """Deutsche Schreibweise mit geschütztem Leerzeichen als Tausendertrennung: 2 046 oder 1,5."""
    text = f"{float(x):,.{stellen}f}"
    return text.replace(",", NBSP).replace(".", ",")


def eps_text(eps: float) -> str:
    return f"{eps:.2f}".rstrip("0").rstrip(".").replace(".", ",") if eps % 1 else str(int(eps))


def eps_spanne(L: int) -> float:
    """Wie viel größer die erwartete Zahl der Schritte bis "gelöst" ohne Erkunden (eps = 0) als beim reinen Würfeln (eps = 1) ist, in Prozent."""
    g0, g1 = X.geloest(L, 0.0), X.geloest(L, 1.0)
    return 100.0 * (g0 - g1) / g1


def verdict_wartezeit(L: int, eps: float):
    erste = X.erste_belohnung(L)
    geloest = X.geloest(L, float(eps))
    spanne = eps_spanne(L)
    text = (f"Bei L = {L} dauert es im Mittel **{zahl(erste)} Schritte** bis zur ersten Belohnung und bei ε = {eps_text(eps)} **{zahl(geloest)} Schritte** "
            f"bis „gelöst“. Zwischen ε = 0 und ε = 1 liegen dabei {zahl(spanne, 1)} % Unterschied: ohne Rutschen liegt es nicht an ε.")
    return "info", text


def verdict_lauf(L: int, treffer: int, median: int, q90: int):
    basis = f"Die erste Belohnung kam nach **{zahl(treffer)} Schritten**"
    if treffer < median:
        return "success", f"{basis}: schneller als die Hälfte aller Läufe (Median {zahl(median)}). Glück, kein Können: er hat noch nichts gelernt."
    if treffer > q90:
        return "warning", f"{basis}: länger als 9 von 10 Läufen (deren Grenze liegt bei {zahl(q90)}). Reines Pech, so weit streut Warten auf Zufallstreffer."
    return "info", f"{basis}: ein gewöhnlicher Lauf (Median {zahl(median)}, 9 von 10 Läufen brauchen höchstens {zahl(q90)})."


def erste_fraktion(L: int) -> Fraction:
    return X.erste_belohnung(L)
