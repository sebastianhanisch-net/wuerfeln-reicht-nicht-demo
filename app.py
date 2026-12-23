"""Würfeln reicht nicht - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Erste Demo der Reihe „Erkunden bei seltener Belohnung“: Wie lange dauert es, bis Ausprobieren ohne Anreiz eine seltene Belohnung findet,
und ändert das ε daran etwas?

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import os

# BLAS auf einen Thread: muss vor dem ersten numpy-Import stehen.
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

import streamlit as st

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import wrn_constants as C
import wrn_evaluation as E
import wrn_exakt as X
import wrn_figuren as F
import wrn_tabellen as T
import wrn_texte as TX
from wrn_beobachten import beobachte
from wrn_layout import dunkles_design, kopf_css
from wrn_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Würfeln reicht nicht – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _quantile(L):
    return X.quantil(L, 0.5), X.quantil(L, 0.9)


@st.cache_data(show_spinner=False)
def _optimistisch():
    return T.optimistisch_mediane(0.0)


@st.cache_data(show_spinner=False)
def _spanne_max():
    return max(E.eps_spanne(L) for L in range(C.L_MIN, C.L_MAX + 1))


@st.cache_data(show_spinner=False, max_entries=30)
def _lauf(L, seed):
    return beobachte(L, seed)


@st.cache_data(show_spinner=False)
def _tabellen():
    return {"erste": TX.tabelle_erste(), "p0": TX.tabelle_gemessen(0.0), "p1": TX.tabelle_gemessen(0.1), "nie": TX.tabelle_nie(), "budget": TX.tabelle_budget(),
            "satz": TX.satz_rutschen()}


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in wrn_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🎲 Würfeln reicht nicht")
st.markdown(TX.INTRO)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/wuerfeln-reicht-nicht-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Ein Roboter steht in einem Gang. An jedem Feld gibt es zwei Richtungen: Eine führt weiter, die andere zurück an den Anfang. Belohnt wird er erst ganz am Ende.

Solange er noch nie eine Belohnung gesehen hat, weiß er nichts und muss raten. Ob er dabei absichtlich würfelt oder seinen Notizen folgt, macht keinen Unterschied, denn die Notizen sind alle gleich leer. Er braucht so viele richtige Würfe hintereinander, wie der Gang Felder hat.

Darum dauert es mit jedem weiteren Feld fast doppelt so lange. Helfen kann ein Anreiz von außen, etwa hohe Anfangswerte, die Unprobiertes verlockend machen.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/wuerfeln-reicht-nicht-erklaert.html)
        """
    )
# erklaerseite:einfach:end
st.markdown(
    f"Erste Demo der Reihe **Erkunden bei seltener Belohnung**. Weiter: [Woher kommt der Antrieb?]({TX.ZOO}), [Das Unbekannte zuerst: R-Max]({TX.RMAX}), "
    f"[Suchen oder bleiben?]({TX.VORWISSEN}), [Neugier und das Flackerlicht]({TX.NEUGIER}) und [Welches Verfahren, wenn die Belohnung selten ist?]({TX.WAHL})."
)

with st.expander("So funktioniert die Demo", expanded=True):
    st.markdown(TX.AUFBAU)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Beispiel zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()

tab1, tab2 = st.tabs(["1 · Wie lange dauert es?", "2 · Zuschauen"])

# --- Reiter 1 ---------------------------------------------------------------------------------------------------------------------------------
with tab1:
    c1, c2 = st.columns(2)
    L = c1.slider("Länge des Gangs L", *bounds("l_slider"), key="l_slider", help="Zahl der Felder, die hintereinander richtig sein müssen.")
    eps = c2.slider("Zufallsanteil ε", *bounds("eps_slider"), step=C.EPS_STEP, format="%.2f", key="eps_slider",
                    help="Anteil der Schritte, in denen der Roboter rein zufällig wählt. ε = 1: er würfelt immer.")
    m1, m2 = st.columns(2)
    m1.metric("Erwartete Schritte bis zur ersten Belohnung", E.zahl(X.erste_belohnung(int(L))), help="Exakt gerechnet: 2^(L+1) − 2. Unabhängig von ε.")
    m2.metric("Erwartete Schritte bis „gelöst“", E.zahl(X.geloest(int(L), float(eps))), help="Exakt gerechnet als Markov-Kette, ohne Rutschen und mit Startwert 0.")
    art, text = E.verdict_wartezeit(int(L), float(eps))
    getattr(st, art)(text)
    st.plotly_chart(F.wartezeit(int(L), float(eps), _optimistisch()), width="stretch", key="bild_wartezeit", config={"displayModeBar": False})
    median, q90 = _quantile(int(L))
    st.caption(
        f"**ε verschiebt die rote Kurve um höchstens {E.zahl(_spanne_max(), 1)} % (über alle Längen), sichtbar also nicht. Das ist der Befund.** "
        f"Bei L = {L} ist die Wartezeit bis zur ersten Belohnung im Median {E.zahl(median)} Schritte, 9 von 10 Läufen brauchen höchstens {E.zahl(q90)}: "
        f"Ein einzelner Lauf kann weit daneben liegen. "
        f"Grün: **optimistischer Start**, das heißt: Die Schätzwerte beginnen über 0, sodass Unprobiertes verlockend aussieht. Median aus 30 Läufen, vorgerechnet, "
        f"nur gerade Längen bis 14, Anfangswert je Länge abgestimmt. Warum das wirkt, zeigen die Demos [Woher kommt der Antrieb?]({TX.ZOO}) "
        f"und [Spärlich oder dicht?]({TX.SPARSE})."
    )

# --- Reiter 2 ---------------------------------------------------------------------------------------------------------------------------------
with tab2:
    st.markdown("Ein Lauf ohne Rutschen, vom ersten Schritt bis zur ersten Belohnung. Bis dahin ist jede Wahl ein Münzwurf, egal welches ε eingestellt wäre.")
    c1, c2 = st.columns(2)
    lz = c1.slider("Länge des Gangs L", *bounds("lz_slider"), key="lz_slider", help="Höchstens 12: längere Läufe wären zu lang zum Zeigen.")
    seed = c2.slider("Zufalls-Seed", *bounds("seed_slider"), key="seed_slider", help="Legt die richtigen Richtungen und die Würfe fest; derselbe Seed gibt denselben Lauf.")
    lauf = _lauf(int(lz), int(seed))
    median_z, q90_z = _quantile(int(lz))
    m1, m2, m3 = st.columns(3)
    m1.metric("Erste Belohnung nach", f"{E.zahl(lauf.treffer)} Schritten")
    m2.metric("Erwartet (Mittel über alle Läufe)", f"{E.zahl(X.erste_belohnung(int(lz)))} Schritten")
    m3.metric("Zurück an den Anfang geworfen", f"{E.zahl(lauf.rueckwuerfe)} mal", help="Wie oft er schon mindestens ein Feld weit war und wieder ganz vorn beginnen musste.")
    st.plotly_chart(F.lauf(lauf.positionen, int(lz)), width="stretch", key="bild_lauf", config={"displayModeBar": False})
    art, text = E.verdict_lauf(int(lz), lauf.treffer, median_z, q90_z)
    getattr(st, art)(text)
    st.caption("Die grüne Linie ist der Rekord: wie weit er bis hierher je gekommen ist. Bei langen Läufen zeigt die blaue Linie nur das höchste Feld je Abschnitt.")

sync_query_params({"l_slider": int(L), "eps_slider": float(eps), "lz_slider": int(lz), "seed_slider": int(seed)})

tab = _tabellen()

with st.expander("🧊 Mit Rutschen: ohne Erkunden bleibt er oft hängen"):
    st.markdown(TX.RUTSCHEN_EINLEITUNG)
    st.markdown(tab["satz"])
    st.markdown("**Anteil ungelöster Läufe bei ε = 0** (Budget 200 000 Schritte):")
    st.markdown(tab["nie"])
    st.caption(TX.RUTSCHEN_NIE_HINWEIS)
    st.markdown("**Wie viel ein größeres Budget ändert** (α = 1, ε = 0; alle drei Spalten aus denselben 100 Läufen):")
    st.markdown(tab["budget"])
    st.markdown("**Median der Schritte bis gelöst mit 10 % Rutschen** (ε = 0 zum Vergleich; Budget 200 000; wo ein Lauf ungelöst blieb, steht es daneben):")
    st.markdown(tab["p1"])
    st.caption(TX.GEMESSEN_HINWEIS)

with st.expander("🔬 Fachteil: Messungen, ohne Rückfall, Literatur"):
    st.markdown("**Erste Belohnung, exakt gerechnet:**")
    st.markdown(tab["erste"])
    st.markdown("**Bis gelöst, ohne Rutschen, gemessen** (Median):")
    st.markdown(tab["p0"])
    st.caption(TX.GEMESSEN_HINWEIS + " Die Unterschiede zwischen den Spalten mit ε sind Streuung: Die exakten Erwartungswerte liegen höchstens "
               f"{E.zahl(_spanne_max(), 1)} % auseinander.")
    st.markdown(TX.ohne_rueckfall_text())
    st.markdown(TX.LITERATUR)

with st.expander("🚧 Wo die Annahmen enden"):
    st.markdown(TX.GRENZEN)

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/wuerfeln-reicht-nicht-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist ein Gang mit L Feldern; auf jedem Feld ist eine von zwei Richtungen richtig. Gesucht ist die erwartete Zahl der Schritte bis zur ersten Belohnung und bis „gelöst“.

| Symbol | Bedeutung |
|---|---|
| $L$ | Länge des Gangs (Zahl der Felder) |
| $k$ | Zahl der Richtungen (hier 2, genau eine richtig) |
| $\varepsilon$ | Anteil der zufälligen Wahlen |
| $\alpha$ | Schrittweite des Lernens |
| $\gamma = 0{,}99$ | Abzinsung |
| $T_i$ | erwartete Schritte ab Feld $i$ bis zum Ereignis |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/wuerfeln-reicht-nicht-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(TX.MATHE)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Erkunden bei seltener Belohnung](https://sebastianhanisch.net/konzepte-erkunden.html)."
)
