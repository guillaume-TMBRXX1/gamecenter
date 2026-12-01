"""Saison de 28 jours (S-2) : le serveur avec une semaine sans demi-finale ni finale (semaines 1 à 3 d'une saison).

  Chargement   une semaine sans playoffs se charge (pas de finale) ; elle se termine à la fin de son dernier match
  État         public_state : pas de champion, la saison (season) transmise ; standings à la fin des créneaux
  Futures      fermés (« na ») et réglés « push » : aucun futures sans playoffs
  Ouverture    la semaine d'après s'ouvre après le dernier match d'une semaine sans finale ; une semaine du vendredi
               coupe celle du lundi d'avant (passage aux saisons de 28 jours, 04/12/2026)
  Draft (S-5a) la draft d'une semaine de saison ouvre le dimanche 12:00 (verrou du mardi 23:30)
  News (S-5a) l'article « Front office » : retraites, recrues, choix des supporters
  Site (S-4)   chaque match transmet sa journée (journee) et s'il est en vedette (featured)
  Générateur   le début de la semaine suivante : lundi + 7 jusqu'au 04/12, puis le vendredi ; --lundi accepte un vendredi

    python -m unittest moteur.tests.test_saison28_serveur        (depuis « gamecenter_serveur (1) »)
"""
import json
import os
import shutil
import tempfile
import unittest
from datetime import date

from moteur.tests import test_serveur as ts

serveur = ts.serveur


@unittest.skipUnless(serveur is not None and ts.SEMAINES, "serveur.py non importable ou pas de semaine")
class SemaineSansPlayoffs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        src = ts.SEMAINES[-1]
        cls.tmp = tempfile.mkdtemp(prefix="gc-s28-")
        dst = os.path.join(cls.tmp, "week_2026-12-04")
        os.mkdir(dst)
        os.symlink(os.path.join(src, "games"), os.path.join(dst, "games"))
        with open(os.path.join(src, "week.json"), encoding="utf-8") as fh:
            d = json.load(fh)
        reg = [g for g in d["schedule"] if g["phase"] == "regular" and g["slot"] <= 2]
        for g in reg:
            g["journee"], g["featured"] = g["slot"], g["kickoff"][11:16] == "21:00"
        reg[0]["featured"] = True
        d["schedule"] = reg
        d["standings_by_slot"] = d["standings_by_slot"][:2]
        d["futures"] = d["futures"][:3]
        d["champion"] = d["runner_up"] = d["seeds"] = None
        d["season"] = {"number": 1, "start": "2026-12-04", "week": 1, "days": list(range(1, 8))}
        with open(os.path.join(dst, "week.json"), "w", encoding="utf-8") as fh:
            json.dump(d, fh)
        cls.w = serveur.Week(dst)
        cls.full = serveur.Week(src)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_chargement_et_fin(self):
        w = self.w
        self.assertIsNone(w.final)
        self.assertEqual(w.semis, [])
        self.assertEqual(w.last["end"], max(g["end"] for g in w.sched))
        self.assertFalse(w.fini(w.last["end"] - 1))
        self.assertTrue(w.fini(w.last["end"]))
        self.assertEqual(w.season["number"], 1)

    def test_etat_public(self):
        w = self.w
        t = w.last["end"] + 1000
        st = w.public_state(t)
        self.assertIsNone(st["champion"])
        self.assertEqual(st["season"]["week"], 1)
        self.assertIsNotNone(st["standings"])                       # tous les créneaux de la semaine joués
        self.assertEqual(len(w.public_state(w.sched[0]["ko"] - 1)["schedule"]), len(w.sched))
        g0 = w.public_state(w.sched[0]["ko"] - 1)["schedule"][0]             # S-4 : journée et vedette pour le site
        self.assertEqual((g0["journee"], g0["featured"]), (w.sched[0]["slot"], True))

    def test_futures_fermes(self):
        w = self.w
        team = next(iter(w.doc["teams"]))
        q = w.quote(f"fut:ai_bowl:{team}", w.sched[0]["ko"] - 60_000)
        self.assertEqual(q["locked"], "na")
        self.assertEqual(w.settle_leg(f"fut:ai_bowl:{team}", None, w.last["end"] + 1), ("push", 0))
        g = w.reg[0]
        res, at = w.settle_leg(f"{g['id']}:ml:home", None, g["end"])
        self.assertIn(res, ("won", "lost", "push"))

    def test_draft_du_dimanche(self):
        """S-5a : la draft d'une semaine de saison ouvre deux jours avant le verrou (dimanche 12:00 → mardi 23:30) ;
        celle d'une semaine du lundi reste le jour du verrou à 12:00."""
        from datetime import datetime, timedelta
        o, f = serveur.draft_fenetre(self.w)
        lock = datetime.fromtimestamp(self.w.lock / 1000, serveur.TZ)
        att = (lock - timedelta(days=2)).replace(hour=12, minute=0, second=0, microsecond=0)
        self.assertEqual((o, f), (int(att.timestamp() * 1000), self.w.lock))
        o2, _ = serveur.draft_fenetre(self.full)
        l2 = datetime.fromtimestamp(self.full.lock / 1000, serveur.TZ)
        self.assertEqual(o2, int(l2.replace(hour=12, minute=0, second=0, microsecond=0).timestamp() * 1000))

    def test_ouverture_apres_le_dernier_match(self):
        sauve = dict(serveur._WEEKS)
        try:
            serveur._WEEKS.clear()
            serveur._WEEKS.update({"a": self.full, "b": self.w})
            serveur._assign_opens()
            # la semaine du vendredi s'ouvre au plus tard le vendredi 00:00, avant la finale de celle du lundi
            self.assertEqual(self.w.open, min(self.w.monday, self.full.final["end"] + serveur.OPEN_AFTER_FINAL_MIN * 60_000))
        finally:
            serveur._WEEKS.clear()
            serveur._WEEKS.update(sauve)
            serveur._assign_opens()


class DeuxSemainesDeSaison(unittest.TestCase):
    """Le match de 02:00 du jeudi soir (jour 7) se joue le vendredi : la semaine dure jusqu'à sa fin, la suivante ouvre
    30 min après lui (et pas le vendredi 00:00, ce qui l'aurait fait disparaître)."""
    @classmethod
    def setUpClass(cls):
        src = ts.SEMAINES[-1]
        cls.tmp = tempfile.mkdtemp(prefix="gc-s28b-")
        with open(os.path.join(src, "week.json"), encoding="utf-8") as fh:
            base = json.load(fh)
        cls.ws = []
        for k, debut in ((1, "2026-12-04"), (2, "2026-12-11")):
            dst = os.path.join(cls.tmp, f"week_{debut}")
            os.mkdir(dst)
            os.symlink(os.path.join(src, "games"), os.path.join(dst, "games"))
            d = json.loads(json.dumps(base))
            reg = [g for g in d["schedule"] if g["phase"] == "regular" and g["slot"] == 1][:3]
            jours = ["2026-12-10T20:00:00+01:00", "2026-12-10T21:00:00+01:00", "2026-12-11T02:00:00+01:00"] if k == 1 else \
                    ["2026-12-11T11:00:00+01:00", "2026-12-11T12:00:00+01:00", "2026-12-11T13:00:00+01:00"]
            for g, ko in zip(reg, jours):
                g["kickoff"] = ko
            d["schedule"] = reg
            d["week"]["start"] = debut
            d["standings_by_slot"] = d["standings_by_slot"][:1]
            d["futures"] = d["futures"][:2]
            d["champion"] = d["runner_up"] = d["seeds"] = None
            d["season"] = {"number": 1, "start": "2026-12-04", "week": k, "days": list(range(7 * k - 6, 7 * k + 1))}
            with open(os.path.join(dst, "week.json"), "w", encoding="utf-8") as fh:
                json.dump(d, fh)
            cls.ws.append(serveur.Week(dst))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_fin_et_ouverture(self):
        a, b = self.ws
        self.assertGreater(a.last["end"], b.monday)                  # le match de 02:00 finit après le vendredi 00:00
        self.assertGreaterEqual(a.reset, a.last["end"])
        sauve = dict(serveur._WEEKS)
        try:
            serveur._WEEKS.clear()
            serveur._WEEKS.update({"a": a, "b": b})
            serveur._assign_opens()
            self.assertEqual(b.open, a.last["end"] + serveur.OPEN_AFTER_FINAL_MIN * 60_000)
            self.assertIs(serveur.current_week(a.last["ko"] + 60_000), a)  # pendant le match de 02:00 : la semaine 1
            self.assertIs(serveur.current_week(b.open + 1000), b)
        finally:
            serveur._WEEKS.clear()
            serveur._WEEKS.update(sauve)
            serveur._assign_opens()


class FrontOffice(unittest.TestCase):
    """S-5a : le bilan du front office (News), à l'ouverture d'une semaine de saison."""
    def test_article(self):
        import actualites as A
        teams = {"CTD": {"name": "Citadel Rams"}, "VEC": {"name": "Vector Strikers"}, "MNL": {"name": "Monolith Rhinos"}}
        doc = {"teams": teams, "week": {"start": "2026-12-11"}, "season": {"number": 1, "week": 2},
               "drafted": [{"id": "CTD_RB1", "team": "CTD", "pos": "RB", "retired": "Calvin Booker", "profile": "pret",
                            "name": "Zane Esposito", "source": "fans", "votes": 12}],
               "fans": {"lever": "blitz", "label": "Blitz",
                        "applied": {"VEC": {"choice": "plus", "source": "fans", "votes": 9},
                                    "MNL": {"choice": "coordinateur", "source": "coordinators", "votes": 0}}}}
        prev = {"progression": {"retirements": [
            {"id": "CTD_RB1", "team": "CTD", "pos": "RB", "retired": "Calvin Booker", "age": 35, "rookie": "Zane Esposito"},
            {"id": "MNL_LB3", "team": "MNL", "pos": "LB", "retired": "Old Backup", "age": 36, "rookie": "Young Guy"}]}}
        a = A.front_office(doc, prev, 1_000, 2)
        self.assertEqual(a["kind"], "frontoffice")
        self.assertEqual(a["title"], "2 retirements, 1 rookie drafted · fans set the plan for 1 team")
        self.assertEqual(len(a["body"]), 3)
        self.assertIn("picked by the fans (12 votes)", a["body"][0])
        self.assertIn("“Blitz more”", a["body"][2])
        self.assertEqual(a["teams"], ["CTD", "MNL", "VEC"])
        self.assertEqual(a["visual"]["rows"][0]["by"], "fans")
        self.assertIsNone(A.front_office({"teams": teams, "week": {}}, None, 1_000, 2))


class Generateur(unittest.TestCase):
    def test_passage_au_vendredi(self):
        import generer_semaine as G
        self.assertEqual(G.next_week_start(date(2026, 11, 23)), date(2026, 11, 30))
        self.assertEqual(G.next_week_start(date(2026, 11, 30)), date(2026, 12, 4))
        self.assertEqual(G.next_week_start(date(2026, 12, 4)), date(2026, 12, 11))
        self.assertTrue(G.week_start_ok(date(2026, 12, 4)))
        self.assertFalse(G.week_start_ok(date(2026, 12, 7)))
        self.assertTrue(G.week_start_ok(date(2026, 11, 30)))


if __name__ == "__main__":
    unittest.main()
