"""L'état des joueurs d'une journée à l'autre (S-7a, saison de 28 jours, 03/12/2026).

programme/Saison_28_jours_plan.md, S-7 (décisions de Guillaume du 03/12/2026 : cotes figées pour la semaine,
découpage S-7a à S-7f). Une semaine de saison de 28 jours se joue journée après journée (run_week28, notebook 14.3) ;
jusqu'ici rien ne passait d'une journée à la suivante : chaque match repartait de joueurs frais (énergie 100, 7.3) et
la forme restait celle du début de la semaine (bloc E).

S-7a pose la BRIQUE COMMUNE, sans nouvelle règle :
  - après chaque journée, l'usage de chaque joueur est noté (équipe, snaps, part des snaps de son unité, énergie de fin
    de match) avec son historique court (jours joués d'affilée, snaps des JOURS_CHARGE dernières journées) ;
  - avant chaque journée, deux questions reçoivent une réponse : l'énergie de départ d'un joueur (energie_depart) et
    son ajustement de forme du jour (forme_du_jour). Tant que les étapes suivantes ne sont pas activées, les réponses
    sont neutres (100 et 0) : les matchs sont exactement ceux d'avant (contrôlé) ;
  - l'état passe d'une semaine à la suivante de la même saison (week.json, « day_state_next_week ») ; une nouvelle
    saison repart d'un état vide.

Interrupteurs (S-7b et S-7c, éteints par défaut) : GC_S7_FATIGUE (fatigue d'une journée à l'autre), GC_S7_FORME (forme
au jour le jour). Les cotes restent celles du mercredi (décision du 03/12).

S-7b — LA FATIGUE D'UNE JOURNÉE À L'AUTRE (GC_S7_FATIGUE=on) : une équipe joue tous les jours pendant 17 jours. Un
joueur commence la journée avec une énergie de départ sous 100 selon :
  - l'EFFORT des JOURS_CHARGE derniers jours : snaps × coût du snap de son poste (rotations.COUT : un DT s'use cinq
    fois plus qu'un QB), au-delà de EFFORT_LIBRE (ce que les nuits effacent) ;
  - les JOURS D'AFFILÉE au-delà de SERIE_LIBRE (l'usure de la série, au plus SERIE_MAX) ;
le tout borné à RESIDU_MAX. Les jours sans match comptent comme repos : la fenêtre des 3 derniers jours se vide (les
jours 18-20 de pause avant les quarts : tout le monde repart frais). Le reste passe par le moteur de 7.3, inchangé :
les notes jouées selon l'énergie (malus / bonus autour de REFERENCE 85), la rotation des DT, EDGE et RB (le remplaçant
plus frais prend plus de snaps), le risque de blessure sous 70 d'énergie (blessures.facteur_fatigue).

S-7c — LA FORME AU JOUR LE JOUR (GC_S7_FORME=on) : la forme de la semaine (bloc E, ± 3 points, tirée de la semaine
jouée) reste ; après chaque journée, une FORME DU JOUR s'y ajoute pour les journées suivantes :
  - tirée des performances des JOURS_FORME dernières journées (developpement.performances, en écarts-types dans son
    groupe, sans le bilan de l'équipe) : FORME_JOUR_PERF points par écart-type × la participation, au plus
    ± FORME_JOUR_MAX ;
  - recentrée à zéro par groupe de la ligue (l'unité, comme l'anti-inflation du bloc E) : ce que gagne un joueur en
    forme, un autre le perd, la ligue ne monte pas ;
  - la moyenne d'une équipe reste à ± FORME_JOUR_EQUIPE (le garde-fou d'équipe du bloc E, l'équilibre 40-60 %) ;
  - elle s'efface pendant les jours sans match (× FORME_JOUR_REPOS par jour : la pause avant les quarts).
L'anti-inflation et la forme de la semaine restent hebdomadaires (inchangées).

Python pur, déterministe (aucun hasard ici), aucun import du notebook (sauf developpement pour les groupes).
"""
import os

from moteur import developpement as _DEV
from moteur import rotations as _RO

VERSION = "journees-4"

JOURS_CHARGE = 3            # fenêtre de la charge récente (snaps des 3 derniers jours)
ENERGIE_PLEINE = 100.0

# S-7b : fatigue d'une journée à l'autre (calibrage : section 147 du README)
EFFORT_LIBRE = 200.0        # effort des 3 derniers jours effacé par les nuits (≈ 3 matchs d'un QB, 2 d'un OL)
PENTE_EFFORT = 0.05         # points d'énergie perdus par point d'effort au-delà
SERIE_LIBRE = 4             # jours d'affilée sans usure de série
PAR_JOUR_SERIE = 1.0        # points perdus par jour d'affilée au-delà
SERIE_MAX = 6.0             # usure de série au plus (atteinte après 10 jours d'affilée)
RESIDU_MAX = 22.0           # fatigue reportée au plus (énergie de départ ≥ 78)

# S-7c : forme au jour le jour (calibrage : section 148 du README)
JOURS_FORME = 3             # journées dont les performances font la forme du jour
FORME_JOUR_PERF = 0.6       # points de forme par écart-type de performance
FORME_JOUR_MAX = 1.0        # forme du jour au plus (en plus de la forme de la semaine, ± 3)
FORME_JOUR_EQUIPE = 0.1     # moyenne de la forme du jour d'une équipe au plus (garde-fou d'équipe)
FORME_JOUR_REPOS = 0.6      # part gardée par jour sans match


def _on(nom):
    """Interrupteur S-7 : « on » (toujours), « off » (défaut), ou une date AAAA-MM-JJ : allumé pour les semaines qui
    commencent ce jour-là ou après (GC_WEEK_START, passé au notebook par generer_semaine.py ; sans lui, éteint).
    Activation au début de la saison 2 (décision du 07/12/2026) : GC_S7_FATIGUE=GC_S7_FORME=2027-01-01 (semaine.yml)."""
    v = (os.environ.get(nom) or "off").strip().lower()
    if v in ("on", "1", "oui", "yes", "true"):
        return True
    if len(v) == 10 and v[4] == "-" and v[7] == "-":
        debut = (os.environ.get("GC_WEEK_START") or "").strip()[:10]
        return bool(debut) and debut >= v
    return False


def fatigue_on():
    """S-7b : la fatigue passe d'une journée à la suivante (GC_S7_FATIGUE=on)."""
    return _on("GC_S7_FATIGUE")


def forme_on():
    """S-7c : la forme évolue au jour le jour (GC_S7_FORME=on)."""
    return _on("GC_S7_FORME")


def etat_vide(saison=None):
    """État de départ d'une saison : aucun joueur, aucune journée jouée, pas de forme du jour."""
    return {"version": VERSION, "season": saison, "day": None, "players": {}, "form": {}, "form_day": None}


def charger(doc, saison):
    """L'état laissé par la semaine d'avant (son week.json, « day_state_next_week ») s'il s'agit de la même saison,
    sinon un état vide. Un état illisible ou d'une autre version repart à vide (jamais d'erreur)."""
    e = (doc or {}).get("day_state_next_week")
    if not isinstance(e, dict) or e.get("season") != saison or not isinstance(e.get("players"), dict):
        return etat_vide(saison)
    out = etat_vide(saison)
    out["day"] = e.get("day")
    if isinstance(e.get("form"), dict):                  # S-7c (absent des états journees-1 / -2 : pas de forme)
        out["form"] = {str(k): float(v) for k, v in e["form"].items() if isinstance(v, (int, float))}
        out["form_day"] = e.get("form_day")
    for pid, x in e["players"].items():
        if isinstance(x, dict):
            out["players"][pid] = {"team": x.get("team"), "last_day": x.get("last_day"),
                                   "snaps": int(x.get("snaps") or 0), "pct": int(x.get("pct") or 0),
                                   "energy": float(x.get("energy", ENERGIE_PLEINE)), "streak": int(x.get("streak") or 0),
                                   "load": [int(v) for v in (x.get("load") or [])][-JOURS_CHARGE:]}
    return out


def enregistrer_journee(etat, jour, usages):
    """Note l'usage des joueurs après la journée `jour` (numéro du jour de la saison, 1 à 28).

    usages : {id: {"team", "snaps", "pct", "energy"}} pour les joueurs des matchs de la journée (ceux qui n'ont pas
    joué, absents ou sans match, ne figurent pas : leur série de jours d'affilée s'arrête)."""
    if etat.get("day") is not None and jour <= etat["day"]:
        raise ValueError(f"journée {jour} déjà passée (dernière : {etat['day']})")
    P = etat["players"]
    d = etat.get("day")
    vides = min(JOURS_CHARGE, jour - 1 - d) if d is not None else 0
    if vides > 0:                                # S-7f : jours sans match (pause 18-20, playoffs) comptés à 0, pour
        for x in P.values():                     # que x["load"] suive le calendrier et non les seules journées jouées
            x["load"] = (x["load"] + [0] * vides)[-JOURS_CHARGE:]
    for pid, u in usages.items():
        snaps = int(u.get("snaps") or 0)
        x = P.get(pid) or {"team": u.get("team"), "last_day": None, "snaps": 0, "pct": 0, "energy": ENERGIE_PLEINE,
                           "streak": 0, "load": []}
        joue = snaps > 0
        x["streak"] = (x["streak"] + 1 if x.get("last_day") == jour - 1 else 1) if joue else 0
        x["team"] = u.get("team") or x.get("team")
        x["snaps"], x["pct"] = snaps, int(u.get("pct") or 0)
        x["energy"] = float(u.get("energy", ENERGIE_PLEINE))
        x["load"] = (x["load"] + [snaps])[-JOURS_CHARGE:]
        if joue:
            x["last_day"] = jour
        P[pid] = x
    for pid, x in P.items():                     # pas de match ce jour-là : la série s'arrête, la charge s'allège
        if pid not in usages:
            x["streak"] = 0
            x["load"] = (x["load"] + [0])[-JOURS_CHARGE:]
    etat["day"] = jour
    return etat


def charge(etat, pid):
    """Snaps des JOURS_CHARGE dernières journées (0 pour un joueur inconnu)."""
    return sum((etat["players"].get(pid) or {}).get("load") or [])


def poste(pid):
    """Le poste d'un id (« AEG_DT1 » → DT, « AEG_RT2 » → RT, joueur libre « AEG_FA1 » → None)."""
    p = pid.split("_", 1)[-1].rstrip("0123456789")
    return p if p in _RO.COUT else None


def fenetre(etat, x, jour):
    """Snaps des jours jour-JOURS_CHARGE … jour-1 : les dernières entrées de x["load"] (journées jouées jusqu'à
    etat["day"]), moins celles sorties de la fenêtre pendant les jours sans match (pause, semaine d'avant)."""
    d = etat.get("day")
    if d is None or jour <= d:
        return list(x.get("load") or [])
    garder = JOURS_CHARGE - (jour - 1 - d)
    return list(x.get("load") or [])[-garder:] if garder > 0 else []


def fatigue_reportee(etat, pid, jour):
    """Points d'énergie en moins au coup d'envoi de la journée `jour` (S-7b), 0 pour un joueur inconnu."""
    x = etat["players"].get(pid)
    if not x:
        return 0.0
    snaps = fenetre(etat, x, jour)
    effort = sum(snaps) * _RO.COUT.get(poste(pid), 1.5)
    serie = x.get("streak", 0) if (x.get("last_day") is not None and x["last_day"] == jour - 1) else 0
    r = PENTE_EFFORT * max(0.0, effort - EFFORT_LIBRE) + min(SERIE_MAX, PAR_JOUR_SERIE * max(0, serie - SERIE_LIBRE))
    return round(min(RESIDU_MAX, r), 2)


def energie_depart(etat, pid, jour):
    """Énergie d'un joueur au coup d'envoi de la journée `jour` : pleine, sauf avec la fatigue d'une journée à l'autre
    (S-7b, GC_S7_FATIGUE=on)."""
    if not fatigue_on():
        return ENERGIE_PLEINE
    return ENERGIE_PLEINE - fatigue_reportee(etat, pid, jour)


def forme_du_jour(etat, pid, jour):
    """Ajustement de forme (points sur toutes ses notes, en plus de la forme de la semaine) pour la journée `jour` :
    nul sauf avec la forme au jour le jour (S-7c, GC_S7_FORME=on). S'efface pendant les jours sans match."""
    if not forme_on():
        return 0.0
    f = (etat.get("form") or {}).get(pid, 0.0)
    d = etat.get("form_day")
    if not f or d is None:
        return 0.0
    return round(f * FORME_JOUR_REPOS ** max(0, jour - 1 - d), 3)


def formes_du_jour(etat, jour):
    """{id: forme du jour non nulle} pour la journée `jour` (S-7c) : ce que le notebook ajoute aux notes."""
    if not forme_on():
        return {}
    out = {}
    for pid in etat.get("form") or {}:
        f = forme_du_jour(etat, pid, jour)
        if f:
            out[pid] = f
    return out


def _recentrer(f, cles):
    """Moyenne nulle par groupe, bornée à ± FORME_JOUR_MAX (plusieurs passes, comme developpement._recentrer_forme)."""
    groupes = {}
    for pid, g in cles.items():
        groupes.setdefault(g, []).append(pid)
    for ids in groupes.values():
        for _ in range(6):
            m = sum(f[p] for p in ids) / len(ids)
            if abs(m) < 1e-6:
                break
            for p in ids:
                f[p] = max(-FORME_JOUR_MAX, min(FORME_JOUR_MAX, f[p] - m))


def calculer_forme(etat, jour, perfs, joueurs):
    """Après la journée `jour` : la forme du jour des journées suivantes (S-7c), rangée dans etat["form"].

    perfs   : {id: (participation 0-1, performance en écarts-types)} des JOURS_FORME dernières journées
              (developpement.performances, sans bilans) ;
    joueurs : l'état du bloc E ({id: {"pos", "team", "banc"?}}) — groupes de la ligue et équipes."""
    ids = [pid for pid in joueurs if pid in perfs]
    f = {pid: max(-FORME_JOUR_MAX, min(FORME_JOUR_MAX, FORME_JOUR_PERF * perfs[pid][0] * perfs[pid][1])) for pid in ids}
    groupes = {pid: _DEV.groupe_ligue(pid, joueurs[pid]) for pid in ids}
    equipes = {}
    for pid in ids:
        equipes.setdefault(joueurs[pid].get("team"), []).append(pid)
    for _ in range(4):                             # groupe de la ligue, puis garde-fou d'équipe, puis de nouveau
        _recentrer(f, groupes)
        hors = False
        for js in equipes.values():
            m = sum(f[p] for p in js) / len(js)
            if abs(m) > FORME_JOUR_EQUIPE + 1e-9:
                hors = True
                d = m - (FORME_JOUR_EQUIPE if m > 0 else -FORME_JOUR_EQUIPE)
                for p in js:
                    f[p] = max(-FORME_JOUR_MAX, min(FORME_JOUR_MAX, f[p] - d))
        if not hors:
            break
    etat["form"] = {pid: round(v, 2) for pid, v in sorted(f.items()) if round(v, 2)}
    etat["form_day"] = jour
    return etat["form"]


def compact(etat):
    """L'état à écrire dans week.json (« day_state_next_week ») : valeurs arrondies, ordre stable."""
    return {"version": VERSION, "season": etat.get("season"), "day": etat.get("day"),
            "form": {pid: round(v, 2) for pid, v in sorted((etat.get("form") or {}).items())},
            "form_day": etat.get("form_day"),
            "players": {pid: {"team": x.get("team"), "last_day": x.get("last_day"), "snaps": x.get("snaps", 0),
                              "pct": x.get("pct", 0), "energy": round(float(x.get("energy", ENERGIE_PLEINE)), 1),
                              "streak": x.get("streak", 0), "load": list(x.get("load") or [])}
                        for pid, x in sorted(etat["players"].items())}}


def resume(etat):
    """Quelques chiffres pour le journal du calcul : joueurs suivis, plus longue série, charge moyenne des titulaires."""
    P = etat["players"]
    act = [x for x in P.values() if x.get("streak")]
    return {"day": etat.get("day"), "players": len(P), "playing": len(act),
            "max_streak": max((x["streak"] for x in act), default=0),
            "avg_load": round(sum(sum(x["load"]) for x in act) / len(act), 1) if act else 0.0,
            "fatigue": fatigue_on(), "form": forme_on(), "form_players": len(etat.get("form") or {})}


def depart_journee(etat, jour):
    """Énergies de départ sous 100 de la journée `jour` (S-7b) : {id: énergie}, pour le journal et le site."""
    if not fatigue_on():
        return {}
    out = {}
    for pid in etat["players"]:
        r = fatigue_reportee(etat, pid, jour)
        if r > 0:
            out[pid] = round(ENERGIE_PLEINE - r, 1)
    return out
