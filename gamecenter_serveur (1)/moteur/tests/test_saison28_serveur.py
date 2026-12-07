"""Saison de 28 jours (S-2) : le serveur avec une semaine sans demi-finale ni finale (semaines 1 à 3 d'une saison).

  Chargement   une semaine sans playoffs se charge (pas de finale) ; elle se termine à la fin de son dernier match
  État         public_state : pas de champion, la saison (season) transmise ; standings à la fin des créneaux
  Futures      fermés (« na ») et réglés « push » : aucun futures sans playoffs
  Ouverture    la semaine d'après s'ouvre après le dernier match d'une semaine sans finale ; une semaine du vendredi
               coupe celle du lundi d'avant (passage aux saisons de 28 jours, 04/12/2026)
  Draft (S-5a) la draft d'une semaine de saison ouvre le dimanche 12:00 (verrou du mardi 23:30)
  News (S-5a) l'article « Front office » : retraites, recrues, choix des supporters
  S-6         l'article « New season » (semaine 1 seulement) ; le bandeau du nouveau format (avant le vendredi, pendant
               la semaine 1 de la saison 1, puis plus rien) écrit dans le HTML
  Playoffs (S-5b) quarts révélés après la journée 17, demi-finales et finale après leurs matchs ; rien d'à venir dans
               « season » ; vote des playoffs ouvert après la journée 17 ; draft du hors-saison cachée jusqu'à la finale ;
               la saison suivante ouvre le vendredi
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


@unittest.skipUnless(serveur is not None and ts.SEMAINES, "serveur.py non importable ou pas de semaine")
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


@unittest.skipUnless(serveur is not None and ts.SEMAINES, "serveur.py non importable ou pas de semaine")
class Playoffs(unittest.TestCase):
    """S-5b : semaine 3 (journée 17 puis quarts 1 et 4) et semaine 4 (demi-finales, Grande Finale, hors-saison), faites
    à partir de la dernière semaine du dépôt (ses demi-finales deviennent les quarts, puis les demi-finales)."""
    @classmethod
    def setUpClass(cls):
        src = ts.SEMAINES[-1]
        cls.tmp = tempfile.mkdtemp(prefix="gc-s28po-")
        with open(os.path.join(src, "week.json"), encoding="utf-8") as fh:
            base = json.load(fh)
        nreg = max(g["slot"] for g in base["schedule"] if g["phase"] == "regular")
        seeds = [r["team"] for r in base["standings"][:8]]

        def faire(nom, doc):
            dst = os.path.join(cls.tmp, nom)
            os.mkdir(dst)
            os.symlink(os.path.join(src, "games"), os.path.join(dst, "games"))
            with open(os.path.join(dst, "week.json"), "w", encoding="utf-8") as fh:
                json.dump(doc, fh)
            return serveur.Week(dst)
        d3 = json.loads(json.dumps(base))
        semis = [g for g in d3["schedule"] if g["phase"] == "semifinal"]
        d3["schedule"] = [g for g in d3["schedule"] if g["phase"] == "regular" and g["slot"] == nreg] + semis
        for g in d3["schedule"]:
            g["journee"] = 17 if g["phase"] == "regular" else 21
        for g, k in zip(semis, ("QF1", "QF4")):
            g.update(phase="quarterfinal", playoff=k)
        d3["standings_by_slot"] = [x for x in d3["standings_by_slot"] if x["after_slot"] == nreg]
        d3["season"] = {"number": 1, "start": "2026-12-04", "week": 3, "days": list(range(15, 22)), "seeds": seeds,
                        "playoffs": {"QF1": semis[0]["home"], "QF4": semis[1]["home"]}, "champion": None}
        d3["fan_vote"] = dict(d3.get("fan_vote") or {"lever": "blitz", "week": "2026-12-25", "teams": {}},
                              playoffs=True)
        d3["fan_vote"]["teams"] = {a: {} for a in seeds}
        d3["champion"] = d3["runner_up"] = None
        cls.w3 = faire("week_2026-12-18", d3)
        d4 = json.loads(json.dumps(base))
        d4["week"]["start"] = "2026-12-25"
        semis4 = [g for g in d4["schedule"] if g["phase"] == "semifinal"]
        for g, k in zip(semis4, ("SF1", "SF2")):
            g["playoff"] = k
        fin = next(g for g in d4["schedule"] if g["phase"] == "ai_bowl")
        fin["playoff"] = "FINAL"
        d4["schedule"] = semis4 + [fin]
        d4["season"] = {"number": 1, "start": "2026-12-04", "week": 4, "days": list(range(22, 29)), "seeds": seeds,
                        "playoffs": {"QF1": "x", "SF1": semis4[0]["home"], "SF2": semis4[1]["home"],
                                     "FINAL": d4["champion"]}, "champion": d4["champion"]}
        d4["draft"] = {"announcements": [{"id": "X_WR1", "team": "AEG", "pos": "WR", "retired": "Old", "summer": True,
                                          "pick": 1, "prospects": []}], "for_week": "2027-01-01"}
        cls.w4 = faire("week_2026-12-25", d4)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_quarts_apres_la_journee_17(self):
        w = self.w3
        qf = next(g for g in w.sched if g.get("playoff") == "QF1")
        fin_reg = max(g["end"] for g in w.reg)
        self.assertEqual(w.reg_end(), fin_reg)
        self.assertFalse(w.teams_known(qf, fin_reg - 1))
        self.assertTrue(w.teams_known(qf, fin_reg))
        avant = w.public_state(fin_reg - 1)
        self.assertIsNone(avant["season"]["seeds"])                       # pas de têtes de série avant la fin
        self.assertEqual(avant["season"]["playoffs"], {})
        self.assertIsNone(next(g for g in avant["schedule"] if g["id"] == qf["id"])["home"])
        apres = w.public_state(qf["end"])
        self.assertEqual(len(apres["season"]["seeds"]), 8)
        self.assertIn("QF1", apres["season"]["playoffs"])
        self.assertEqual(next(g for g in apres["schedule"] if g["id"] == qf["id"])["playoff"], "QF1")

    def test_vote_des_playoffs(self):
        w = self.w3
        sauve = dict(serveur._WEEKS)
        try:
            serveur._WEEKS.clear()
            serveur._WEEKS.update({"w3": w})
            serveur._assign_opens()
            q = serveur.fans_question(w.reg[0]["ko"])
            self.assertEqual(q["opens"], w.reg_end())
        finally:
            serveur._WEEKS.clear()
            serveur._WEEKS.update(sauve)
            serveur._assign_opens()

    def test_semaine_de_la_finale(self):
        w = self.w4
        sf1 = next(g for g in w.sched if g.get("playoff") == "SF1")
        fin = w.final
        self.assertTrue(w.teams_known(sf1, sf1["ko"] - 10_000))           # ses quarts ont été joués la semaine d'avant
        self.assertFalse(w.teams_known(fin, fin["ko"] - 10_000) and not all(
            w.status(g, fin["ko"] - 10_000) == "final" for g in w.semis))
        self.assertIsNone(w.public_state(fin["end"] - 1)["season"]["champion"])
        self.assertEqual(w.public_state(fin["end"])["season"]["champion"], w.doc["champion"])
        self.assertEqual(w.quote("fut:ai_bowl:" + w.doc["champion"], sf1["ko"] - 1)["locked"], "na")   # pas de futures
        # le hors-saison : la draft cachée jusqu'à la fin de la finale, ouverte à ce moment-là
        self.assertTrue(serveur._draft_cachee(w, fin["end"] - 1))
        self.assertFalse(serveur._draft_cachee(w, fin["end"]))
        o, f = serveur.draft_fenetre(w)
        self.assertGreaterEqual(o, fin["end"])
        self.assertEqual(f, w.lock)

    def test_saison_2_le_vendredi(self):
        """Après la finale du dimanche, la semaine suivante ouvre le vendredi (le hors-saison reste sur la semaine 4)."""
        w4 = self.w4
        dst = os.path.join(self.tmp, "week_2027-01-01")
        os.mkdir(dst)
        os.symlink(os.path.join(ts.SEMAINES[-1], "games"), os.path.join(dst, "games"))
        d = json.loads(json.dumps(w4.doc))
        d["week"]["start"] = "2099-01-01"
        d["season"] = {"number": 2, "start": "2099-01-01", "week": 1}
        with open(os.path.join(dst, "week.json"), "w", encoding="utf-8") as fh:
            json.dump(d, fh)
        w5 = serveur.Week(dst)
        sauve = dict(serveur._WEEKS)
        try:
            serveur._WEEKS.clear()
            serveur._WEEKS.update({"a": w4, "b": w5})
            serveur._assign_opens()
            self.assertEqual(w5.open, max(w5.monday, w4.final["end"] + serveur.OPEN_AFTER_FINAL_MIN * 60_000))
            self.assertEqual(w5.open, w5.monday)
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


class NouvelleSaison(unittest.TestCase):
    """S-6 : l'article « New season » (News) à l'ouverture de la semaine 1."""
    def test_article(self):
        import actualites as A
        teams = {"CTX": {"name": "Cortex Foxes"}, "PLS": {"name": "Pulse Jackals"}}
        sch = [{"phase": "regular", "journee": 1, "featured": True, "home": "CTX", "away": "PLS",
                "kickoff": "2026-12-04T21:00:00+01:00"},
               {"phase": "regular", "journee": 2, "featured": True, "home": "PLS", "away": "CTX",
                "kickoff": "2026-12-05T21:00:00+01:00"}]
        doc = {"teams": teams, "schedule": sch, "season": {"number": 1, "week": 1, "start": "2026-12-04"}}
        a = A.nouvelle_saison(doc, 1_000, 11)
        self.assertEqual((a["id"], a["kind"], a["kicker"]), ("newseason-1", "newseason", "New format"))
        self.assertEqual(a["title"], "Snapline goes monthly: Season 1 starts Friday 4 December")
        texte = " ".join(a["body"])
        for x in ("28 days instead of one week", "Monday 21 December to Wednesday 23 December",
                  "the Grand Final on Sunday 27 December at 21:00", "Pulse Jackals at Cortex Foxes (21:00)"):
            self.assertIn(x, texte)
        self.assertNotIn("(21:00); ", texte)                     # la vedette de la journée 2 n'y est pas
        self.assertEqual(a["visual"], {"type": "calendar", "start": "2026-12-04", "number": 1})
        doc["season"] = {"number": 2, "week": 1, "start": "2027-01-01"}
        b = A.nouvelle_saison(doc, 1_000, 15)
        self.assertEqual((b["title"], b["kicker"]), ("Season 2 starts Friday 1 January", "Season preview"))
        self.assertNotIn("instead of one week", " ".join(b["body"]))
        doc["season"]["week"] = 2
        self.assertIsNone(A.nouvelle_saison(doc, 1_000, 16))
        self.assertIsNone(A.nouvelle_saison({"teams": teams}, 1_000, 10))


@unittest.skipUnless(serveur is not None, "serveur.py non importable")
class Bandeau(unittest.TestCase):
    """S-6 : le bandeau « One season, 28 days » sur Live."""
    class _W:
        def __init__(self, monday, season, final=None):
            self.monday, self.season, self.final = monday, season, final

        def status(self, g, t):
            return "upcoming" if t < g["ko"] else "live" if t < g["end"] else "final"

    def test_quand(self):
        from unittest import mock
        avant = self._W(1, None)
        s1 = self._W(2, {"number": 1, "week": 1, "start": "2026-12-04"})
        with mock.patch.object(serveur, "load_weeks", return_value={"a": avant, "b": s1}):
            self.assertEqual(serveur._s28_intro(avant), {"number": 1, "start": "2026-12-04", "live": False})
            self.assertEqual(serveur._s28_intro(s1), {"number": 1, "start": "2026-12-04", "live": True, "week": 1})
            s1w2 = {"number": 1, "week": 2, "start": "2026-12-04"}
            self.assertEqual(serveur._s28_intro(self._W(3, s1w2), 0)["live"], True)    # toute la saison 1
            gf = {"ko": 100, "end": 200}
            s1w4 = self._W(5, dict(s1w2, week=4), gf)
            self.assertIsNotNone(serveur._s28_intro(s1w4, 150))     # Grand Final en cours : encore là
            self.assertIsNone(serveur._s28_intro(s1w4, 200))        # Grand Final terminée : plus rien
            self.assertIsNone(serveur._s28_intro(self._W(6, {"number": 2, "week": 1, "start": "2027-01-01"}), 0))
        with mock.patch.object(serveur, "load_weeks", return_value={"a": avant}):
            self.assertIsNone(serveur._s28_intro(avant))           # pas de semaine 1 sur le serveur : rien

    def test_html(self):
        a, b = serveur._s28_intro_html({"number": 1, "start": "2026-12-04", "live": False})
        self.assertNotIn("hidden", a)
        self.assertIn("From Friday 4 December", b)
        self.assertIn("Grand Final on Sunday 27 December", b)
        self.assertIn("its Friday games, semi-finals and Grand Final are not played", b)
        self.assertEqual(b.count("<i></i>"), 28)
        self.assertIn("24 Dec–27 Dec", b)
        src = serveur._page_source()
        self.assertIn(serveur._INTRO_CACHE[0], src)
        self.assertIn(serveur._INTRO_CACHE[1], src)
        _, c = serveur._s28_intro_html({"number": 1, "start": "2026-12-04", "live": True})
        self.assertIn("Season 1 is under way", c)


class Generateur(unittest.TestCase):
    def test_limite_par_cellule(self):
        """S-7f : la cellule 15.1 d'une semaine de playoffs dépasse 60 min sur GitHub ; la limite par cellule doit
        rester au-dessus, et sous celle du job (semaine.yml, 150 min)."""
        import inspect
        import generer_semaine as G
        t = inspect.signature(G.run_notebook).parameters["timeout"].default
        self.assertGreaterEqual(t, 7200)
        self.assertLess(t, 150 * 60)

    def test_passage_au_vendredi(self):
        import generer_semaine as G
        self.assertEqual(G.next_week_start(date(2026, 11, 23)), date(2026, 11, 30))
        self.assertEqual(G.next_week_start(date(2026, 11, 30)), date(2026, 12, 4))
        self.assertEqual(G.next_week_start(date(2026, 12, 4)), date(2026, 12, 11))
        self.assertTrue(G.week_start_ok(date(2026, 12, 4)))
        self.assertFalse(G.week_start_ok(date(2026, 12, 7)))
        self.assertTrue(G.week_start_ok(date(2026, 11, 30)))


@unittest.skipUnless(serveur is not None, "serveur.py non importable")
class Coupure(unittest.TestCase):
    """S-6b : une semaine arrêtée par l'ouverture de la suivante (la semaine 10)."""
    class _W:
        def __init__(self, monday, open_, last_ko):
            self.monday, self.open, self.last = monday, open_, {"ko": last_ko}

    def test_coupure(self):
        w10, s1 = self._W(1, 0, 500), self._W(2, 300, 900)
        self.assertEqual(serveur._coupure(w10, s1), 300)              # ses matchs de 300 et après ne sont pas joués
        self.assertIsNone(serveur._coupure(s1, self._W(3, 1000, 2000)))   # la suivante ouvre après son dernier match


if __name__ == "__main__":
    unittest.main()
