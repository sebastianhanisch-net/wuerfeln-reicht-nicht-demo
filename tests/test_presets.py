"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen."""

import wrn_constants as C
import wrn_presets as P


def test_jedes_preset_hat_hilfe_und_alle_schluessel():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_werte_liegen_innerhalb_der_regler():
    for preset in C.PRESETS.values():
        for key, state_key in P.PRESET_KEYS.items():
            lo, hi = P.bounds(state_key)
            assert lo <= preset[key] <= hi, (key, preset[key])


def test_erstes_preset_ist_der_standard():
    erstes = next(iter(C.PRESETS.values()))
    assert all(erstes[k] == P.SETTING_SPECS[s].default for k, s in P.PRESET_KEYS.items())


def test_setting_specs_und_preset_keys_passen_zusammen():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_eps_rastet_auf_den_schritt_ein():
    assert P.SETTING_SPECS["eps_slider"].caster("0.524") == 0.5
    assert P.SETTING_SPECS["eps_slider"].caster("0.53") == 0.55
