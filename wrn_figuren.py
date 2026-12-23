"""Plotly-Bilder der Demo (alle Achsen fest, damit Touch-Scrollen nicht am Bild hängen bleibt)."""

import math

import plotly.graph_objects as go

import wrn_constants as C
import wrn_exakt as X
from wrn_evaluation import eps_text, zahl

LAENGEN_RECHNUNG = tuple(range(C.L_MIN, C.L_MAX + 1))


def wartezeit(L_gewaehlt: int, eps: float, optimistisch: list) -> go.Figure:
    """Erwartete Schritte über die Gang-Länge (logarithmisch): erste Belohnung und "gelöst" exakt, optimistischer Start gemessen."""
    xs = list(LAENGEN_RECHNUNG)
    erste = [float(X.erste_belohnung(L)) for L in xs]
    geloest = [X.geloest(L, float(eps)) for L in xs]
    fig = go.Figure()
    fig.add_vline(x=L_gewaehlt, line=dict(color=C.COLOR_MARKE, dash="dot"))
    fig.add_trace(go.Scatter(x=xs, y=erste, mode="lines+markers", name="erste Belohnung (exakt)", line=dict(color=C.COLOR_ERSTE),
                             customdata=[zahl(v) for v in erste], hovertemplate="L = %{x}: %{customdata} Schritte<extra>erste Belohnung</extra>"))
    fig.add_trace(go.Scatter(x=xs, y=geloest, mode="lines+markers", name=f"gelöst bei ε = {eps_text(eps)} (exakt)", line=dict(color=C.COLOR_GELOEST, dash="dash"),
                             customdata=[zahl(v) for v in geloest], hovertemplate="L = %{x}: %{customdata} Schritte<extra>gelöst</extra>"))
    fig.add_trace(go.Scatter(x=[L for L, _ in optimistisch], y=[m for _, m in optimistisch], mode="lines+markers", name="optimistischer Start (Median)",
                             line=dict(color=C.COLOR_OPT), customdata=[zahl(m, 0 if m == int(m) else 1) for _, m in optimistisch],
                             hovertemplate="L = %{x}: Median %{customdata} Schritte<extra>optimistischer Start</extra>"))
    hoch = math.log10(max(erste + geloest)) + 0.3
    fig.update_layout(
        height=430, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        xaxis=dict(title="Länge des Gangs L", fixedrange=True, dtick=2, range=[C.L_MIN - 0.5, C.L_MAX + 0.5]),
        yaxis=dict(title="Schritte (logarithmisch)", type="log", range=[0.3, hoch], fixedrange=True, exponentformat="power"),
    )
    return fig


def abschnitte(positionen: tuple, hoechstens: int = C.BALKEN_MAX) -> tuple:
    """Lange Läufe je Abschnitt zusammenfassen: (Schrittzahl je Abschnitt, x = Ende des Abschnitts, höchstes Feld darin)."""
    n = len(positionen) - 1                  # positionen[0] ist der Start
    breite = max(1, math.ceil(n / hoechstens))
    xs, ys = [0], [positionen[0]]
    for anfang in range(1, n + 1, breite):
        teil = positionen[anfang:anfang + breite]
        xs.append(min(anfang + breite - 1, n))
        ys.append(max(teil))
    return breite, xs, ys


def lauf(positionen: tuple, L: int) -> go.Figure:
    breite, xs, ys = abschnitte(positionen)
    rekord = []
    for y in ys:
        rekord.append(y if not rekord else max(rekord[-1], y))
    ende = len(positionen) - 1
    name = "Feld nach jedem Schritt" if breite == 1 else f"höchstes Feld je {zahl(breite)} Schritte"
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=name, line=dict(color=C.COLOR_POS, width=1), line_shape="hv" if breite == 1 else "linear",
                             hovertemplate="Schritt %{x}: Feld %{y}<extra></extra>"))
    fig.add_trace(go.Scatter(x=xs, y=rekord, mode="lines", name="bisher höchstes Feld", line=dict(color=C.COLOR_OPT, width=2), line_shape="hv",
                             hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[ende], y=[L], mode="markers", name="erste Belohnung", marker=dict(symbol="star", size=14, color=C.COLOR_GELOEST),
                             hovertemplate=f"Schritt {zahl(ende)}: Belohnung<extra></extra>"))
    fig.update_layout(
        height=380, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        xaxis=dict(title="Schritt", fixedrange=True, range=[-ende * 0.02, ende * 1.03]),
        yaxis=dict(title=f"Feld (0 = Anfang, {L} = Ziel)", fixedrange=True, range=[-0.3, L + 0.6], dtick=1),
    )
    return fig
