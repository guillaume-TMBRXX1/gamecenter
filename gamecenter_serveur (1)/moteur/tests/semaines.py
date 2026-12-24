"""Les semaines du dépôt que les tests d'avant la saison de 28 jours utilisent : celles qui ont une Grand Final.

Depuis le 04/12/2026 (programme/Saison_28_jours_plan.md), une semaine du dépôt peut n'avoir ni demi-finale ni finale
(semaines 1 à 3 d'une saison de 28 jours) ; la semaine 4 en a une, mais sans saison régulière. Les tests écrits pour la semaine du lundi au dimanche travaillent sur les
semaines qui en ont une ; les semaines de saison de 28 jours ont leurs propres tests (test_saison28*.py).
"""
import json
import os


def avec_finale(chemin):
    """chemin : dossier week_<date> ou son week.json."""
    f = chemin if chemin.endswith(".json") else os.path.join(chemin, "week.json")
    try:
        with open(f, encoding="utf-8") as fh:
            d = json.load(fh)
    except (OSError, ValueError):
        return False
    # le calendrier, pas le texte : "ai_bowl" est aussi une clé des cotes (futures) d'une semaine de saison sans finale.
    # 24/12/2026 : la semaine 4 d'une saison de 28 jours a une Grand Final mais aucun match de saison régulière : ce
    # n'est pas une semaine du lundi au dimanche (elle a ses tests dans test_saison28*.py).
    return not d.get("season") and any(g.get("phase") == "ai_bowl" for g in d.get("schedule") or [])


def filtrer(chemins):
    return [c for c in chemins if avec_finale(c)]
