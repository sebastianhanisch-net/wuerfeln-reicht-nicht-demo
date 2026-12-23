"""Regler-Grenzen, feste Annahmen, Farben und Voreinstellungen."""

L_MIN, L_MAX, DEFAULT_L = 2, 20, 8                     # Gang-Länge für die Rechnung (Reiter 1)
EPS_MIN, EPS_MAX, DEFAULT_EPS, EPS_STEP = 0.0, 1.0, 0.1, 0.05
LZ_MIN, LZ_MAX, DEFAULT_LZ = 2, 12, 8                  # Gang-Länge zum Zuschauen (Reiter 2)
SEED_MIN, SEED_MAX, DEFAULT_SEED = 1, 999, 1

COLOR_ERSTE = "#4c78a8"
COLOR_GELOEST = "#e45756"
COLOR_OPT = "#2F6B65"
COLOR_MARKE = "rgba(128,128,128,0.55)"
COLOR_POS = "#4c78a8"

BALKEN_MAX = 1200            # so viele Abschnitte zeigt das Bild höchstens, längere Läufe werden je Abschnitt zusammengefasst

PRESETS = {
    "Gang mit 8 Feldern": {"l": 8, "eps": 0.1, "lz": 8, "seed": 1},
    "Kurzer Gang (4 Felder)": {"l": 4, "eps": 0.1, "lz": 4, "seed": 1},
    "Langer Gang (12 Felder)": {"l": 12, "eps": 0.1, "lz": 12, "seed": 1},
    "20 Felder: nur Rechnung": {"l": 20, "eps": 0.1, "lz": 12, "seed": 1},
}
PRESET_HELP = {
    "Gang mit 8 Feldern": "Der Startfall: 8 Felder in der Rechnung und im Lauf zum Zuschauen.",
    "Kurzer Gang (4 Felder)": "Vier Felder: die erste Belohnung kommt schnell.",
    "Langer Gang (12 Felder)": "Zwölf Felder: im Mittel rund 8 000 Schritte bis zur ersten Belohnung.",
    "20 Felder: nur Rechnung": "Ein Gang mit 20 Feldern wird nur gerechnet, nicht simuliert; der Lauf zum Zuschauen bleibt bei 12 Feldern.",
}
