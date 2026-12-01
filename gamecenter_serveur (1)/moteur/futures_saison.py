"""Paris de saison (S-5c, saison de 28 jours ; décision de Guillaume du 01/12/2026) : champion de la saison, vainqueur de
chaque division, tête de série n° 1. Le serveur les cote en simulant la fin de la saison et la règle à la fin de la saison
régulière (division, tête de série n° 1) ou de la Grande Finale (champion).

  forces        la force de chaque équipe (modèle de Bradley-Terry) ajustée sur les probabilités du moteur pour les
                matchs de la semaine (cotes d'avant-match) : P(domicile) = σ(avantage + f_dom − f_ext)
  simuler       N fins de saison : matchs déjà joués (résultats), matchs de la semaine (probabilité du moteur, en direct
                pour un match en cours), matchs des semaines suivantes (forces) ; classement (victoires, nul = ½, puis
                différence de points des matchs joués, puis tirage) ; têtes de série (saison28.tetes_de_serie) ; playoffs
                à 8 (saison28.PLAYOFFS, la meilleure tête de série reçoit)
  cotes         cote décimale = 1 / (p × (1 + MARGE)), bornée ; pas de cote sous P_MIN (trop peu de saisons simulées)

Python pur, déterministe (graine donnée par l'appelant).
"""
import math
import random

from moteur import saison28 as _s28

VERSION = "futures-saison-1"
MARCHES = ("champion", "division", "seed1")
MARGE = 0.08                 # comme les futures de la semaine
P_MIN = 0.004                # sous ce seuil : pas de cote (« na »)
COTE_MIN, COTE_MAX = 1.01, 250.0
N_SIMS = 3000


def _sig(x):
    return 1.0 / (1.0 + math.exp(-x))


def _logit(p):
    p = min(0.995, max(0.005, p))
    return math.log(p / (1.0 - p))


def forces(matchs, equipes, iterations=400, pas=0.4, ridge=0.02):
    """({équipe: force}, avantage du terrain) ajustés sur [(domicile, extérieur, p_domicile)] (moindres carrés sur les
    logits, centrés : la moyenne des forces est 0). Une équipe sans match a la force 0."""
    f = {a: 0.0 for a in equipes}
    h = 0.0
    m = [(d, e, _logit(p)) for d, e, p in matchs if d in f and e in f and p is not None]
    if not m:
        return f, 0.0
    nb = {a: ridge for a in f}
    for d, e, _ in m:
        nb[d] += 1
        nb[e] += 1
    for _ in range(iterations):
        g = {a: ridge * f[a] for a in f}
        gh = 0.0
        for d, e, y in m:
            r = (h + f[d] - f[e]) - y
            g[d] += r
            g[e] -= r
            gh += r
        for a in f:
            f[a] -= pas * g[a] / nb[a]           # pas rapporté au nombre de matchs de l'équipe : stable
        h -= pas * gh / len(m)
        moy = sum(f.values()) / len(f)
        for a in f:
            f[a] -= moy
    return f, h


def p_match(forces_, avantage, domicile, exterieur):
    return _sig(avantage + forces_.get(domicile, 0.0) - forces_.get(exterieur, 0.0))


def simuler(structure, joues, a_jouer, forces_, avantage, n=N_SIMS, graine=0, seeds_connues=None):
    """Probabilités {marché: {équipe: p}} sur n fins de saison.
    joues : [(domicile, extérieur, points dom., points ext.)] ; a_jouer : [(domicile, extérieur, p_domicile | None)]
    (None : d'après les forces) ; seeds_connues : les 8 têtes de série si la saison régulière est finie."""
    equipes = [t for _, _, ts in _s28.divisions(structure) for t in ts]
    divs = {d: ts for _, d, ts in _s28.divisions(structure)}
    v0 = {a: 0.0 for a in equipes}
    dp = {a: 0 for a in equipes}
    for d, e, sd, se in joues:
        if d not in v0 or e not in v0:
            continue
        v0[d] += 1.0 if sd > se else 0.5 if sd == se else 0.0
        v0[e] += 1.0 if se > sd else 0.5 if sd == se else 0.0
        dp[d] += sd - se
        dp[e] += se - sd
    probs = [(d, e, p if p is not None else p_match(forces_, avantage, d, e)) for d, e, p in a_jouer
             if d in v0 and e in v0]
    rng = random.Random(graine)
    champ = {a: 0 for a in equipes}
    div = {a: 0 for a in equipes}
    s1 = {a: 0 for a in equipes}
    for _ in range(n):
        if seeds_connues:
            seeds = list(seeds_connues)
            ordre = None
        else:
            v = dict(v0)
            for d, e, p in probs:
                if rng.random() < p:
                    v[d] += 1.0
                else:
                    v[e] += 1.0
            tir = {a: rng.random() for a in equipes}
            ordre = sorted(equipes, key=lambda a: (-v[a], -dp[a], tir[a]))
            seeds = _s28.tetes_de_serie(ordre, structure)
            rang = {a: i for i, a in enumerate(ordre)}
            for ts in divs.values():
                div[min(ts, key=rang.__getitem__)] += 1
        s1[seeds[0]] += 1
        rang_s = {a: i for i, a in enumerate(seeds)}
        gagnant = {}
        for cle, _jour, _heure, qui in _s28.PLAYOFFS:
            if isinstance(qui[0], int):
                x, y = seeds[qui[0] - 1], seeds[qui[1] - 1]
            else:
                x, y = gagnant[qui[0]], gagnant[qui[1]]
            dom, ext = (x, y) if rang_s[x] < rang_s[y] else (y, x)
            gagnant[cle] = dom if rng.random() < p_match(forces_, avantage, dom, ext) else ext
        champ[gagnant["FINAL"]] += 1
    out = {"champion": {a: champ[a] / n for a in equipes}, "seed1": {a: s1[a] / n for a in equipes}}
    out["division"] = {a: div[a] / n for a in equipes} if not seeds_connues else None
    return out


def cote(p, marge=MARGE):
    """Cote décimale d'une probabilité, ou None (pas de cote)."""
    if p is None or p < P_MIN:
        return None
    return round(min(COTE_MAX, max(COTE_MIN, 1.0 / (p * (1.0 + marge)))), 2)
