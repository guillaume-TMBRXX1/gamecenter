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

Python pur, déterministe (aucun hasard ici), aucun import du notebook.
"""
import os

VERSION = "journees-1"

JOURS_CHARGE = 3            # fenêtre de la charge récente (snaps des 3 dernières journées jouées)
ENERGIE_PLEINE = 100.0


def _on(nom):
    return (os.environ.get(nom) or "off").strip().lower() in ("on", "1", "oui", "yes", "true")


def fatigue_on():
    """S-7b : la fatigue passe d'une journée à la suivante (GC_S7_FATIGUE=on)."""
    return _on("GC_S7_FATIGUE")


def forme_on():
    """S-7c : la forme évolue au jour le jour (GC_S7_FORME=on)."""
    return _on("GC_S7_FORME")


def etat_vide(saison=None):
    """État de départ d'une saison : aucun joueur, aucune journée jouée."""
    return {"version": VERSION, "season": saison, "day": None, "players": {}}


def charger(doc, saison):
    """L'état laissé par la semaine d'avant (son week.json, « day_state_next_week ») s'il s'agit de la même saison,
    sinon un état vide. Un état illisible ou d'une autre version repart à vide (jamais d'erreur)."""
    e = (doc or {}).get("day_state_next_week")
    if not isinstance(e, dict) or e.get("season") != saison or not isinstance(e.get("players"), dict):
        return etat_vide(saison)
    out = etat_vide(saison)
    out["day"] = e.get("day")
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


def energie_depart(etat, pid, jour):
    """Énergie d'un joueur au coup d'envoi de la journée `jour`. S-7a : toujours pleine (S-7b la calculera)."""
    return ENERGIE_PLEINE


def forme_du_jour(etat, pid, jour):
    """Ajustement de forme (points sur ses notes) pour la journée `jour`. S-7a : toujours nul (S-7c le calculera)."""
    return 0.0


def compact(etat):
    """L'état à écrire dans week.json (« day_state_next_week ») : valeurs arrondies, ordre stable."""
    return {"version": VERSION, "season": etat.get("season"), "day": etat.get("day"),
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
            "fatigue": fatigue_on(), "form": forme_on()}
