"""Layout: fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import wrn_constants as C
import wrn_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
ANDERER_WERT = {"l_slider": 6, "eps_slider": 0.5, "lz_slider": 5, "seed_slider": 9}


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=300)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))
    assert at.title[0].value == "🎲 Würfeln reicht nicht"


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    assert [n for n, typ in _typen(_app()).items() if typ == "primary"] == [next(iter(C.PRESETS))]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_setzt_jeden_regler_und_bleibt_hervorgehoben(name):
    at = _app()
    for key, wert in ANDERER_WERT.items():
        at.slider(key=key).set_value(wert)
    at.run()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    for key, state_key in P.PRESET_KEYS.items():
        assert at.slider(key=state_key).value == C.PRESETS[name][key], (name, state_key)
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]
    at.run()
    assert [n for n, typ in _typen(at).items() if typ == "primary"] == [name]


@pytest.mark.parametrize("key", list(P.SETTING_SPECS))
def test_jede_aenderung_eines_reglers_hebt_die_hervorhebung_auf(key):
    at = _app()
    at.slider(key=key).set_value(ANDERER_WERT[key]).run()
    assert not at.exception
    assert "primary" not in _typen(at).values()


def test_jeder_regler_steht_in_setting_specs():
    at = _app()
    assert {s.key for s in at.slider} == set(P.SETTING_SPECS)
