"""Q-Learning mit Softmax-Aktionswahl (Boltzmann, Temperatur tau). Nur für die vorgerechnete Vergleichszeile.

Aufbau und Zählart wie `ek_lerner.q_lauf` (dieselben Zufallsströme, `gelöst` zählt erst, nachdem die Belohnung gesehen wurde), nur die
Aktionswahl ist anders. tau = 0 heißt gierig mit Gleichstand wie im Kern und liefert dieselben Läufe wie `q_lauf` mit eps = 0.

`math.exp` kommt aus der C-Bibliothek: ein letztes Bit kann auf einer anderen Plattform eine Wahl kippen. Deshalb läuft Softmax nicht live in
der App, und kein Test nagelt Softmax-Schrittzahlen fest. Bis zur ersten Belohnung sind alle Werte 0, dann ist exp(0) = 1 exakt."""

import math

from ek_lerner import BLOCK, _standard_quelle
from ek_mess import welt
from ek_welt import GAMMA, STROM_EPS, STROM_RUTSCH, STROM_TIE


def softmax_lauf(spec, seed, budget, alpha, tau, q0=0.0):
    """Ein Lauf im Gang (spec = ('gang', L, p)); gibt treffer und geloest_nach in Schritten zurück (None = nie im Budget)."""
    w = welt(spec, seed)
    A, p = w.A, w.p
    nxt, rew, alt, korrekt = w.nxt, w.rew, w.alt, w.korrekt
    quelle = _standard_quelle(seed)
    Q = [[q0] * A for _ in range(w.S)]
    gut, offen = [False] * w.S, w.S
    geloest = treffer = geloest_nach = None
    s, t, fertig = w.start, 0, False
    while t < budget and not fertig:
        n = min(BLOCK, budget - t)
        u_tie = quelle(STROM_TIE, t, n).tolist()
        u_wahl = quelle(STROM_EPS, t, n).tolist()
        u_rut = quelle(STROM_RUTSCH, t, n).tolist() if p > 0 else None
        for i in range(n):
            qs = Q[s]
            m = max(qs)
            if tau > 0:
                g = [math.exp((x - m) / tau) for x in qs]
                z = u_wahl[i] * sum(g)
                a = 0
                c = g[0]
                while c <= z and a < A - 1:
                    a += 1
                    c += g[a]
            elif qs.count(m) == 1:
                a = qs.index(m)
            else:
                beste = [j for j in range(A) if qs[j] == m]
                a = beste[int(u_tie[i] * len(beste))]
            e = a
            if p > 0 and u_rut[i] < p:
                al = alt[a]
                e = al[int(u_rut[i] / p * len(al))]
            s2 = nxt[s][e]
            r = rew[s][e]
            if r and treffer is None:
                treffer = t + 1
            qs[a] += alpha * (r + GAMMA * max(Q[s2]) - qs[a])
            k = korrekt[s]
            ok = qs[k] > qs[1 - k]
            if ok != gut[s]:
                gut[s] = ok
                offen += -1 if ok else 1
            if offen == 0:
                if geloest is None:
                    geloest = t + 1
                if treffer is not None:
                    geloest_nach = t + 1
                    fertig = True
                    t += 1
                    break
            s = s2
            t += 1
    return {"geloest": geloest, "treffer": treffer, "geloest_nach": geloest_nach, "schritte": t}
