"""Texte: keine Platzhalter und internen Bezeichnungen, Tabellen gültig, Verweise auf die Geschwister, kein Dezimalpunkt in Anzeigetexten."""

import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import wrn_constants as C
import wrn_texte as TX

ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "app.py")
VERBOTEN = ("TODO", "Stück", "Vormessung", "Phase 0", "PLAN-", "C:\\", "Saatwert", "planung")


def _sichtbar():
    at = AppTest.from_file(APP, default_timeout=300)
    at.run()
    assert not at.exception
    teile = [m.value for m in at.markdown] + [c.value for c in at.caption] + [a.value for a in list(at.success) + list(at.info) + list(at.warning)]
    teile += [e.label for e in at.expander] + [m.label for m in at.metric] + [str(m.value) for m in at.metric] + [t.value for t in at.title]
    teile += [s.label for s in at.slider] + [s.help or "" for s in at.slider] + [m.help or "" for m in at.metric]
    teile += [b.label for b in at.sidebar.button]
    return "\n".join(teile + list(C.PRESET_HELP.values()))


@pytest.fixture(scope="module")
def sichtbar():
    return _sichtbar()


def test_keine_platzhalter_und_internen_bezeichnungen(sichtbar):
    for wort in VERBOTEN:
        assert wort not in sichtbar, wort
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for wort in VERBOTEN:
        assert wort not in readme, wort


def test_die_fuenf_geschwister_sind_verlinkt(sichtbar):
    for url in (TX.ZOO, TX.RMAX, TX.VORWISSEN, TX.NEUGIER, TX.WAHL):
        assert url in sichtbar
        assert url.startswith("https://github.com/sebastianhanisch-net/")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for name in ("zaehler-oder-optimismus-demo", "rmax-demo", "vorwissen-beim-erkunden-demo", "neugier-flackerlicht-demo", "erkunden-verfahrenswahl-demo",
                 "wuerfeln-reicht-nicht-demo"):
        assert f"https://github.com/sebastianhanisch-net/{name}" in readme, name
    assert "https://sebastianhanisch-wuerfeln-reicht-nicht-demo.streamlit.app/" in readme


def test_tabellen_haben_gleich_viele_spalten():
    for text in (TX.tabelle_erste(), TX.tabelle_gemessen(0.0), TX.tabelle_gemessen(0.1), TX.tabelle_nie(), TX.tabelle_budget()):
        zeilen = [z for z in text.splitlines() if z.startswith("|")]
        assert len({z.count("|") for z in zeilen}) == 1, text


def test_keine_ascii_umlaute_in_texten(sichtbar):
    ohne_links = re.sub(r"\(https?://[^)]*\)", "", sichtbar)
    assert not re.search(r"\b(fuer|ueber|waehrend|moeglich|naechste|Laenge|Schaetz|zurueck|Wuerfel)", ohne_links)


def test_keine_dezimalpunkte_in_prozentzahlen(sichtbar):
    assert not re.search(r"\d\.\d+\s?%", sichtbar)


def test_formeln_ohne_ungeschuetztes_prozent():
    for block in re.findall(r"\$[^$]*\$", TX.MATHE):
        assert "%" not in block.replace(r"\%", "")


def test_kein_server_port():
    assert "port" not in (ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8").lower()


def test_gitattributes_fuer_lf():
    assert "text=auto eol=lf" in (ROOT / ".gitattributes").read_text(encoding="utf-8")
