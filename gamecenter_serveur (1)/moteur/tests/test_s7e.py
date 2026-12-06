"""S-7e : la fraîcheur et la forme du jour sur le site (saison de 28 jours, 04/12/2026).

  Serveur   week.json › day_state.days (énergie de départ sous 100, forme du jour) : chaque journée est transmise dans
            public_state › day_state à son premier coup d'envoi, jamais avant ; rien sans S-7b / S-7c
  News      l'article « Freshness watch » d'une journée : titulaires les plus usés, en forme, hors de forme
  Site      le panneau de la page d'équipe, la ligne de la fiche joueur, les blessés de la semaine par journée

    python -m unittest moteur.tests.test_s7e        (depuis « gamecenter_serveur (1) »)
"""
import json
import os
import shutil
import tempfile
import unittest

from moteur.tests import test_serveur as ts

serveur = ts.serveur
ICI = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ICI, "..", "..", "gamecenter_source.html")


@unittest.skipUnless(serveur is not None and ts.SEMAINES, "serveur.py non importable ou pas de semaine")
class Journees(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        src = ts.SEMAINES[-1]
        cls.tmp = tempfile.mkdtemp(prefix="gc-s7e-")
        dst = os.path.join(cls.tmp, "week_2026-12-04")
        os.mkdir(dst)
        os.symlink(os.path.join(src, "games"), os.path.join(dst, "games"))
        with open(os.path.join(src, "week.json"), encoding="utf-8") as fh:
            d = json.load(fh)
        reg = [g for g in d["schedule"] if g["phase"] == "regular" and g["slot"] <= 2]
        for g in reg:
            g["journee"], g["featured"] = g["slot"], False
        d["schedule"] = reg
        d["standings_by_slot"] = d["standings_by_slot"][:2]
        d["futures"] = d["futures"][:3]
        d["champion"] = d["runner_up"] = d["seeds"] = None
        d["season"] = {"number": 1, "start": "2026-12-04", "week": 1, "days": list(range(1, 8)),
                       "phases": {str(k): "regular" for k in range(1, 8)}}
        a = reg[0]["home"]
        tit = [r for r in d["teams"][a]["roster"] if r.get("depth", 1) == 1]
        cls.equipe, cls.dt, cls.qb = a, next(r for r in tit if r["pos"] == "DT"), next(r for r in tit if r["pos"] == "QB")
        d["day_state"] = {"fatigue": True, "form": True, "days": [
            {"day": 1, "energy": {}, "form": {}},
            {"day": 2, "energy": {cls.dt["id"]: 81.5}, "form": {cls.qb["id"]: 0.8, cls.dt["id"]: -0.4}}]}
        with open(os.path.join(dst, "week.json"), "w", encoding="utf-8") as fh:
            json.dump(d, fh)
        cls.doc = d
        cls.w = serveur.Week(dst)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def ko(self, j):
        return min(g["ko"] for g in self.w.sched if g["journee"] == j)

    def test_revele_au_coup_d_envoi(self):
        w = self.w
        self.assertNotIn("day_state", w.public_state(self.ko(1) - 1))
        s = w.public_state(self.ko(1))["day_state"]
        self.assertEqual([x["day"] for x in s["days"]], [1])
        self.assertTrue(s["fatigue"] and s["form"])
        self.assertEqual([x["day"] for x in w.public_state(self.ko(2) - 1)["day_state"]["days"]], [1])
        d2 = w.public_state(self.ko(2))["day_state"]["days"][-1]
        self.assertEqual((d2["day"], d2["ko"], d2["energy"]), (2, self.ko(2), {self.dt["id"]: 81.5}))

    def test_sans_s7(self):
        d = dict(self.doc)
        d.pop("day_state")
        w = serveur.Week.__new__(serveur.Week)
        w.__dict__.update(self.w.__dict__)
        w.doc = d
        self.assertEqual(w.jours_reveles(10 ** 15), [])
        self.assertNotIn("day_state", w.public_state(10 ** 15))

    def test_article(self):
        jr = self.w.jours_reveles(self.ko(2))
        self.assertIsNone(serveur._news.fraicheur(self.doc, jr[0], 1))          # journée 1 : rien à dire
        a = serveur._news.fraicheur(self.doc, jr[1], 1)
        self.assertEqual((a["kind"], a["kicker"], a["at"]), ("freshness", "Freshness watch", self.ko(2)))
        self.assertEqual(a["title"], "Matchday 2: 1 starter below 85 at kickoff")
        self.assertIn(self.dt["name"], a["dek"])
        txt = " ".join(a["body"])
        self.assertIn(f"{self.qb['name']} (QB", txt)                              # en forme
        self.assertIn("Off the boil", txt)
        self.assertEqual(a["visual"]["rows"][0]["id"], self.dt["id"])
        self.assertIn(self.equipe, a["teams"])


class Site(unittest.TestCase):
    def test_branchements(self):
        with open(SITE, encoding="utf-8") as fh:
            s = fh.read()
        for k in ("function s7TeamHTML(T)", "${s7TeamHTML(T)}", "${s7CardHTML(pl)}", "freshness:['Freshness watch','k-fresh']",
                  "if(v.type==='freshness')", "SW.day_state=st.day_state", "${s7DayName(s.journee)} (${wd})"):
            self.assertIn(k, s)


if __name__ == "__main__":
    unittest.main()
