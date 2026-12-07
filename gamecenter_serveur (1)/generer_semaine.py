"""Produit une semaine pour le serveur en exécutant le notebook (section 15.1) sans l'ouvrir.

    python generer_semaine.py --lundi 2026-10-12            # reprend la semaine précédente si elle existe
    python generer_semaine.py --lundi 2026-10-05 --premiere # semaine 1 (staffs de départ)

Variables : GC_NOTEBOOK (chemin du notebook, défaut ./NFL_Sim_GameCenter.ipynb), GC_DATA (défaut ./data).
FO-3 : les choix des supporters de la semaine, data/fans/fans_<lundi>.json (récupérés par outils/ci/votes_supporters.py),
sont passés au notebook (GC_FANS) quand le fichier existe ; sans fichier, les coordinateurs décident.
Durée : l'exécution complète du notebook, ≈ 15 à 20 minutes (tests et démonstrations compris).
"""
import argparse, os, sys, tempfile
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
NOTEBOOK = os.environ.get("GC_NOTEBOOK", os.path.join(HERE, "NFL_Sim_GameCenter.ipynb"))
DATA = os.environ.get("GC_DATA", os.path.join(HERE, "data"))
TZ = ZoneInfo("Europe/Brussels")


def fans_file(weeks_dir, monday):
    """FO-3 : le fichier des choix des supporters de la semaine (data/fans/fans_<lundi>.json), ou None s'il manque."""
    p = os.path.join(os.path.dirname(os.path.abspath(weeks_dir)), "fans", f"fans_{monday}.json")
    return p if os.path.isfile(p) else None


def notebook_env(monday, weeks_dir, prev_week_json=None):
    """Variables d'environnement passées au notebook (section 15.1)."""
    fans = fans_file(weeks_dir, monday)
    return {"GC_WEEK_START": str(monday), "GC_OUT": os.path.abspath(weeks_dir),
            "GC_PREV_WEEK": os.path.abspath(prev_week_json) if prev_week_json else "",
            "GC_MOTEUR_DIR": os.environ.get("GC_MOTEUR_DIR") or HERE,      # modules moteur/ (ENGINE INTELLIGENCE, V22)
            "GC_FANS": fans or ""}                                         # FO-3 : choix des supporters (facultatif)


def run_notebook(monday, weeks_dir, prev_week_json=None, notebook=NOTEBOOK, timeout=7200):
    """timeout : par cellule. 7200 s depuis le 07/12/2026 (S-7f) : la cellule 15.1 d'une semaine de playoffs
    (25/12 : demi-finales, finale, hors-saison) prend ≈ 33 min ici, ≈ 60 min sur les machines de GitHub ; la limite
    du job (semaine.yml, 150 min) reste le garde-fou."""
    import nbformat
    from nbclient import NotebookClient
    os.makedirs(weeks_dir, exist_ok=True)
    env = notebook_env(monday, weeks_dir, prev_week_json)
    print("Choix des supporters :", env["GC_FANS"] or "aucun fichier (les coordinateurs décident)")
    old = {k: os.environ.get(k) for k in env}
    os.environ.update(env)                        # le noyau hérite de l'environnement
    try:
        nb = nbformat.read(notebook, as_version=4)
        with tempfile.TemporaryDirectory() as tmp:
            NotebookClient(nb, timeout=timeout, kernel_name="python3", resources={"metadata": {"path": tmp}}).execute()
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    out = os.path.join(weeks_dir, f"week_{monday}", "week.json")
    if not os.path.exists(out):
        raise RuntimeError(f"le notebook n'a pas écrit {out}")
    return out


def _weeks(weeks_dir):
    return sorted(n[5:] for n in os.listdir(weeks_dir) if n.startswith("week_") and os.path.exists(os.path.join(weeks_dir, n, "week.json"))) if os.path.isdir(weeks_dir) else []


def saison28_debut():
    """Premier jour (un vendredi) des saisons de 28 jours (programme/Saison_28_jours_plan.md) ; None si coupé
    (GC_SAISON28=off). Le notebook (section 14.3) lit les mêmes variables."""
    if (os.environ.get("GC_SAISON28") or "on").strip().lower() in ("off", "0", "non", "no"):
        return None
    return date.fromisoformat(os.environ.get("GC_SAISON28_DEBUT") or "2026-12-04")


def week_start_ok(d):
    """Une semaine commence un lundi, ou un vendredi à partir du début des saisons de 28 jours."""
    s28 = saison28_debut()
    return d.weekday() == 4 if s28 and d >= s28 else d.weekday() == 0


def next_week_start(last):
    """Le début de la semaine qui suit celle commencée le `last` : 7 jours plus tard, sauf au passage aux saisons de
    28 jours (la semaine du lundi d'avant s'arrête là : 04/12/2026, décision de Guillaume du 30/11)."""
    nxt = last + timedelta(days=7)
    s28 = saison28_debut()
    if s28 and last < s28 <= nxt:
        return s28
    return nxt


def week_to_produce(weeks_dir, now_ms, lead_hours=48):
    """(début de la semaine à produire, début de la dernière semaine) si la dernière semaine se termine dans moins de
    `lead_hours` et que la suivante manque ; sinon None. Partagé avec outils/ci/votes_supporters.py (FO-3). Une semaine
    commence un lundi, ou un vendredi à partir du début des saisons de 28 jours (saison28_debut)."""
    ws = _weeks(weeks_dir)
    if not ws:
        return None
    last = date.fromisoformat(ws[-1])
    nxt = next_week_start(last)
    today = datetime.fromtimestamp(now_ms / 1000, TZ).date()
    s28 = saison28_debut()
    if s28 and today >= s28:
        this_start = today - timedelta(days=(today.weekday() - 4) % 7)      # le vendredi de la semaine en cours
    else:
        this_start = today - timedelta(days=today.weekday())
    if nxt < this_start:           # serveur resté éteint plusieurs semaines : on saute à la semaine en cours
        nxt = this_start           # (staffs repris de la dernière semaine jouée)
    reset = datetime(nxt.year, nxt.month, nxt.day, tzinfo=TZ).timestamp() * 1000
    if reset - now_ms > lead_hours * 3600 * 1000:
        return None
    return nxt, last


def generate_next(weeks_dir, now_ms, lead_hours=48):
    """Si la dernière semaine se termine dans moins de `lead_hours` et que la suivante manque, on la produit."""
    w = week_to_produce(weeks_dir, now_ms, lead_hours)
    if w is None:
        return None
    nxt, last = w
    return run_notebook(nxt, weeks_dir, os.path.join(weeks_dir, f"week_{last}", "week.json"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lundi", help="début de la semaine (AAAA-MM-JJ) : un lundi, ou un vendredi à partir des saisons "
                                    "de 28 jours")
    ap.add_argument("--suivante", action="store_true",
                    help="mode automatique (GitHub) : produit la semaine qui suit la dernière de data/weeks, "
                         "seulement si elle commence dans moins de 72 h ; sinon ne fait rien")
    ap.add_argument("--premiere", action="store_true", help="semaine 1 : ne pas reprendre la semaine précédente")
    ap.add_argument("--data", default=DATA)
    ap.add_argument("--notebook", default=NOTEBOOK)
    a = ap.parse_args()
    if a.suivante:
        import time
        weeks_dir = os.path.join(a.data, "weeks")
        out = generate_next(weeks_dir, int(time.time() * 1000), lead_hours=72)
        print("écrit :", out) if out else print("Rien à faire : la semaine suivante n'est pas encore à produire "
                                               f"(semaines présentes : {', '.join(_weeks(weeks_dir)) or 'aucune'}).")
        sys.exit(0)
    if not a.lundi:
        sys.exit("indiquez --lundi AAAA-MM-JJ (ou --suivante)")
    monday = date.fromisoformat(a.lundi)
    if not week_start_ok(monday):
        sys.exit("--lundi doit être un lundi (ou un vendredi à partir des saisons de 28 jours)")
    weeks_dir = os.path.join(a.data, "weeks")
    avant = [w for w in _weeks(weeks_dir) if date.fromisoformat(w) < monday]
    prev = os.path.join(weeks_dir, f"week_{avant[-1]}", "week.json") if avant else ""
    prev = None if a.premiere or not os.path.exists(prev) else prev
    print("Semaine", monday, "· reprise de", prev or "staffs de départ", "· notebook", a.notebook)
    print("écrit :", run_notebook(monday, weeks_dir, prev, a.notebook))
