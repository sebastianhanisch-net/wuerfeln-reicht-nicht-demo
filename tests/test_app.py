"""AppTest: Standard, jeder Knopf, jeder Regler an den Grenzen (einzeln und zusammen), Permalink, Reiter und Expander."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import wrn_constants as C

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app(query=None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in (query or {}).items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _ok(at):
    assert not at.exception, [str(e) for e in at.exception]
    assert not at.error, [e.value for e in at.error]


def test_standard_laedt_ohne_fehler():
    _ok(_app())


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    _ok(at)


SLIDER = ["l_slider", "eps_slider", "lz_slider", "seed_slider"]
GRENZEN = {"l_slider": (C.L_MIN, C.L_MAX), "eps_slider": (C.EPS_MIN, C.EPS_MAX), "lz_slider": (C.LZ_MIN, C.LZ_MAX), "seed_slider": (C.SEED_MIN, C.SEED_MAX)}


@pytest.mark.parametrize("key", SLIDER)
def test_jeder_regler_an_beiden_grenzen(key):
    for wert in GRENZEN[key]:
        at = _app()
        at.slider(key=key).set_value(wert).run()
        _ok(at)


@pytest.mark.parametrize("seite", [0, 1])
def test_alle_regler_zugleich_an_derselben_grenze(seite):
    at = _app()
    for key in SLIDER:
        at.slider(key=key).set_value(GRENZEN[key][seite])
    at.run()
    _ok(at)


def test_genau_zwei_regler_je_reiter():
    at = _app()
    assert [s.key for s in at.tabs[0].slider] == ["l_slider", "eps_slider"]
    assert [s.key for s in at.tabs[1].slider] == ["lz_slider", "seed_slider"]
    assert not list(at.sidebar.slider)


def test_permalink_setzt_die_regler():
    at = _app({"l": "14", "eps": "0.52", "lz": "99", "seed": "7"})
    assert at.slider(key="l_slider").value == 14
    assert at.slider(key="eps_slider").value == 0.5      # auf den Schritt 0,05 eingerastet
    assert at.slider(key="lz_slider").value == C.LZ_MAX  # auf die Grenze begrenzt
    assert at.slider(key="seed_slider").value == 7


def test_permalink_ignoriert_unlesbares():
    at = _app({"l": "abc", "eps": "nan", "lz": "inf", "seed": ""})
    assert at.slider(key="l_slider").value == C.DEFAULT_L and at.slider(key="eps_slider").value == C.DEFAULT_EPS
    assert at.slider(key="lz_slider").value == C.DEFAULT_LZ and at.slider(key="seed_slider").value == C.DEFAULT_SEED


def test_expander_in_reihenfolge():
    at = _app()
    labels = [e.label for e in at.expander]
    assert labels[:2] == ["💬 In einfachen Worten", "So funktioniert die Demo"]
    assert labels[-3:] == ["🔬 Fachteil: Messungen, ohne Rückfall, Literatur", "🚧 Wo die Annahmen enden", "📐 Mathematische Formulierung"]
    assert "🧊 Mit Rutschen: ohne Erkunden bleibt er oft hängen" in labels


def test_beide_reiter_haben_ihr_bild():
    at = _app()
    assert len(at.tabs[0].get("plotly_chart")) == 1 and len(at.tabs[1].get("plotly_chart")) == 1
