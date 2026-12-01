"""Paris de saison (S-5c, README section 141) : moteur/futures_saison.py et le serveur.

  Forces       ajustées sur les probabilités du moteur (une équipe forte a une force plus grande)
  Simulation   probabilités cohérentes (somme 1 pour le champion et le n° 1, 4 pour les divisions), déterministe,
               une équipe déjà assurée de sa division ; têtes de série connues : division non cotée
  Cotes        1 / (p × 1,08), bornées ; rien sous P_MIN
  Serveur      cotes dans une semaine de saison (quote « sfut:… »), fermeture, refus en combiné, règlement à la fin de la
               journée 17 (division, n° 1) et de la Grande Finale (champion) d'après le classement et le résultat

    python -m unittest moteur.tests.test_futures_saison        (depuis « gamecenter_serveur (1) »)
"""
import json
import os
import shutil
import tempfile
import unittest

from moteur import futures_saison as F
from moteur import saison28 as S28

STRUCTURE = {"Nexus": {"Circuit": [f"A{i}" for i in range(1, 7)], "Grid": [f"B{i}" for i in range(1, 7)]},
             "Frontier": {"Horizon": [f"C{i}" for i in range(1, 7)], "Summit": [f"D{i}" for i in range(1, 7)]}}
EQUIPES = [t for c in STRUCTURE.values() for ts in c.values() for t in ts]


class Moteur(unittest.TestCase):
    def test_forces(self):
        m = [("A1", "B1", 0.8), ("B1", "A1", 0.25), ("A1", "C1", 0.75), ("C1", "B1", 0.5)]
        f, h = F.forces(m, EQUIPES)
        self.assertGreater(f["A1"], f["B1"])
        self.assertGreater(f["A1"], f["C1"])
        self.assertAlmostEqual(sum(f.values()), 0.0, places=6)

    def test_simulation(self):
        f = {a: (1.5 if a == "A1" else 0.0) for a in EQUIPES}
        a_jouer = [(x, y, None) for i, x in enumerate(EQUIPES) for y in EQUIPES[i + 1:]]
        P = F.simuler(STRUCTURE, [], a_jouer, f, 0.0, n=800, graine=3)
        self.assertAlmostEqual(sum(P["champion"].values()), 1.0, places=6)
        self.assertAlmostEqual(sum(P["seed1"].values()), 1.0, places=6)
        self.assertAlmostEqual(sum(P["division"].values()), 4.0, places=6)
        self.assertEqual(max(P["champion"], key=P["champion"].get), "A1")
        self.assertEqual(P, F.simuler(STRUCTURE, [], a_jouer, f, 0.0, n=800, graine=3))       # déterministe
        # A1 a déjà gagné tous ses matchs, il ne reste qu'un match entre deux autres : la division est à lui
        joues = [m for i in range(2, 7) for m in (("A1", f"A{i}", 30, 0), (f"A{i}", "A1", 0, 30))]
        P2 = F.simuler(STRUCTURE, joues, [("A2", "A3", 0.5)], f, 0.0, n=300, graine=1)
        self.assertEqual(P2["division"]["A1"], 1.0)
        seeds = ["A1", "B1", "C1", "D1", "A2", "B2", "C2", "D2"]
        P3 = F.simuler(STRUCTURE, joues, [], f, 0.0, n=200, graine=1, seeds_connues=seeds)
        self.assertIsNone(P3["division"])
        self.assertEqual(P3["seed1"]["A1"], 1.0)

    def test_cotes(self):
        self.assertEqual(F.cote(0.5), round(1 / (0.5 * 1.08), 2))
        self.assertEqual(F.cote(0.999), F.COTE_MIN)
        self.assertLessEqual(F.cote(0.0041), F.COTE_MAX)
        self.assertIsNone(F.cote(0.001))
        self.assertIsNone(F.cote(None))


try:
    from moteur.tests import test_serveur as ts
    serveur = ts.serveur
except Exception:                                   # pragma: no cover
    ts = serveur = None


@unittest.skipUnless(serveur is not None and ts and ts.SEMAINES, "serveur.py non importable ou pas de semaine")
class Serveur(unittest.TestCase):
    """Une semaine de saison d'essai : la dernière semaine du dépôt (avec sa Grande Finale), habillée en semaine 3 de la
    saison 1 (son dernier créneau de saison régulière = la journée 17)."""
    @classmethod
    def setUpClass(cls):
        src = ts.SEMAINES[-1]
        cls.tmp = tempfile.mkdtemp(prefix="gc-sfut-")
        dst = os.path.join(cls.tmp, "week_2026-12-18")
        os.mkdir(dst)
        os.symlink(os.path.join(src, "games"), os.path.join(dst, "games"))
        with open(os.path.join(src, "week.json"), encoding="utf-8") as fh:
            d = json.load(fh)
        nreg = max(g["slot"] for g in d["schedule"] if g["phase"] == "regular")
        for g in d["schedule"]:
            if g["phase"] == "regular":
                g["journee"] = 17 if g["slot"] == nreg else 16
        d["season"] = {"number": 77, "start": "2026-12-04", "week": 3, "days": list(range(15, 22))}
        d["season_results"] = []
        cls.doc = d
        with open(os.path.join(dst, "week.json"), "w", encoding="utf-8") as fh:
            json.dump(d, fh)
        cls.w = serveur.Week(dst)
        cls.sauve = dict(serveur._WEEKS)
        serveur._WEEKS["2026-12-18-essai"] = cls.w

    @classmethod
    def tearDownClass(cls):
        serveur._WEEKS.clear()
        serveur._WEEKS.update(cls.sauve)
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_cotes_et_fermeture(self):
        w, t = self.w, self.w.sched[0]["ko"] - 60_000
        w.open = 0
        d = serveur.saison_futures(w, t)
        self.assertEqual(set(d["markets"]), set(F.MARCHES))
        self.assertAlmostEqual(sum(v["p"] for v in d["markets"]["champion"].values()), 1.0, places=2)
        a = max(d["markets"]["champion"], key=lambda x: d["markets"]["champion"][x]["p"])
        q = w.quote(f"sfut:champion:{a}", t)
        self.assertEqual(q["price_dec"], d["markets"]["champion"][a]["price_dec"])
        self.assertIsNone(q["locked"])
        self.assertIs(serveur.saison_futures(w, t + 1000), d)                     # rien n'a changé : mêmes cotes
        self.assertIsNone(w.quote("sfut:inconnu:" + a, t))
        tard = serveur._sfut_cloture(w.season, "division")
        self.assertEqual(w.quote(f"sfut:division:{a}", tard)["locked"], "closed")
        self.assertIsNone(w.settle_leg(f"sfut:champion:{a}", None, t)[0])         # pas encore réglé

    def test_reglement(self):
        w, d = self.w, self.doc
        fin = next(g for g in w.sched if g["phase"] == "ai_bowl")
        apres = fin["end"] + 1
        L = d["week"]["league"]
        table = max(d["standings_by_slot"], key=lambda x: x["after_slot"])["table"]
        ordre = [r["team"] for r in sorted(table, key=lambda r: r["rank"])]
        seeds = S28.tetes_de_serie(ordre, L)
        res, at = w.settle_leg(f"sfut:seed1:{seeds[0]}", None, apres)
        self.assertEqual(res, "won")
        self.assertEqual(at, max(g["end"] for g in w.reg if g.get("journee") == 17))
        self.assertEqual(w.settle_leg(f"sfut:seed1:{seeds[1]}", None, apres)[0], "lost")
        champ_div = {d_: min(ts_, key=ordre.index) for _, d_, ts_ in S28.divisions(L)}
        for dv, a in champ_div.items():
            self.assertEqual(w.settle_leg(f"sfut:division:{a}", None, apres)[0], "won", dv)
        r = fin["result"]
        champ = fin["home"] if r["home"] > r["away"] else fin["away"]
        self.assertEqual(w.settle_leg(f"sfut:champion:{champ}", None, apres), ("won", fin["end"]))
        perdant = fin["away"] if champ == fin["home"] else fin["home"]
        self.assertEqual(w.settle_leg(f"sfut:champion:{perdant}", None, apres)[0], "lost")
        self.assertIsNone(w.settle_leg(f"sfut:champion:{champ}", None, fin["end"] - 1)[0])
        b = {"key": f"sfut:champion:{champ}", "price_dec": 4.0, "line": None, "stake": 10.0, "legs": None}
        self.assertEqual(w.settle(b, apres), ("won", 40.0))


    def test_paris_des_semaines_precedentes(self):
        """« My bets » : un pari de saison pris en semaine 3 apparaît dans la semaine 4, réglé par sa semaine."""
        w = self.w
        dst = os.path.join(self.tmp, "week_2026-12-25")
        os.mkdir(dst)
        os.symlink(os.path.join(ts.SEMAINES[-1], "games"), os.path.join(dst, "games"))
        d = json.loads(json.dumps(self.doc))
        d["week"]["start"] = "2099-01-01"
        d["season"]["week"] = 4
        with open(os.path.join(dst, "week.json"), "w", encoding="utf-8") as fh:
            json.dump(d, fh)
        w4 = serveur.Week(dst)
        fin = next(g for g in w.sched if g["phase"] == "ai_bowl")
        r = fin["result"]
        champ = fin["home"] if r["home"] > r["away"] else fin["away"]
        with serveur.db() as c:
            c.execute("INSERT INTO bets(id, player, week, key, price_dec, line, stake, pt, title, sub) "
                      "VALUES('sf-essai', 'joueur-sfut', ?, ?, 5.0, NULL, 10, ?, 't', 's')",
                      (w.start, f"sfut:champion:{champ}", w.sched[0]["ko"] - 1))
        try:
            out = serveur.paris_de_saison_reportes("joueur-sfut", w4, fin["end"] + 1)
            self.assertEqual([(b["id"], b["st"], b["ret"], b["season_week"]) for b in out], [("sf-essai", "won", 50.0, 3)])
            self.assertEqual(serveur.paris_de_saison_reportes("joueur-sfut", w, fin["end"] + 1), [])   # pas sa propre semaine
        finally:
            with serveur.db() as c:
                c.execute("DELETE FROM bets WHERE id='sf-essai'")


@unittest.skipUnless(serveur is not None, "serveur.py non importable")
class Combines(unittest.TestCase):
    def test_pas_en_combine(self):
        import inspect
        self.assertIn('"sfut:"', inspect.getsource(serveur.api_bets))


if __name__ == "__main__":
    unittest.main()
