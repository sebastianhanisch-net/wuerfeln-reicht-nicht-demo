"""Permalink (Begrenzen, Einrasten) und Schnellstart. Ein Preset setzt die vier Regler beider Reiter."""

import math
from dataclasses import dataclass
from typing import Callable

import streamlit as st

import wrn_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: Callable
    default: object
    lo: float
    hi: float


def _ganz(value):
    x = float(value)
    if not math.isfinite(x):
        raise ValueError(value)
    return int(round(x))


def _eps(value):
    """Auf den Schritt des Reglers einrasten."""
    x = float(value)
    if not math.isfinite(x):
        raise ValueError(value)
    return round(round(x / C.EPS_STEP) * C.EPS_STEP, 2)


SETTING_SPECS = {
    "l_slider": SettingSpec("l", _ganz, C.DEFAULT_L, C.L_MIN, C.L_MAX),
    "eps_slider": SettingSpec("eps", _eps, C.DEFAULT_EPS, C.EPS_MIN, C.EPS_MAX),
    "lz_slider": SettingSpec("lz", _ganz, C.DEFAULT_LZ, C.LZ_MIN, C.LZ_MAX),
    "seed_slider": SettingSpec("seed", _ganz, C.DEFAULT_SEED, C.SEED_MIN, C.SEED_MAX),
}
PRESET_KEYS = {"l": "l_slider", "eps": "eps_slider", "lz": "lz_slider", "seed": "seed_slider"}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt; Unlesbares wird ignoriert."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError, OverflowError):
                continue
            st.session_state[state_key] = type(spec.default)(min(spec.hi, max(spec.lo, value)))
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt jeden Regler; ein Preset ohne Eintrag für einen Regler meint dessen Standardwert."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte genau den aktuellen Einstellungen entsprechen, sonst None."""
    for name, preset in C.PRESETS.items():
        if all(st.session_state.get(sk, SETTING_SPECS[sk].default) == preset.get(k, SETTING_SPECS[sk].default) for k, sk in PRESET_KEYS.items()):
            return name
    return None


def sidebar_presets():
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispiel laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")
