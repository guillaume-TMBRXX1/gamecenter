"""S-7a : l'état des joueurs d'une journée à l'autre (moteur/journees.py) et son branchement (rotations, notebook 14.3)."""
import json
import os
import unittest
from unittest import mock

from moteur import journees as JN
from moteur import rotations as RO

ICI = os.path.dirname(os.path.abspath(__file__))
NOTEBOOK = os.path.join(ICI, "..", "..", "NFL_Sim_GameCenter.ipynb")


def u(team, snaps, pct=0, energy=80.0):
    return {"team": team, "snaps": snaps, "pct": pct, "energy": energy}


class Etat(unittest.TestCase):
    def test_journees_successives(self):
        e = JN.etat_vide(1)
        JN.enregistrer_journee(e, 1, {"A_QB1": u("AAA", 60, 100, 70), "A_QB2": u("AAA", 0)})
        JN.enregistrer_journee(e, 2, {"A_QB1": u("AAA", 55, 100, 72)})
        JN.enregistrer_journee(e, 3, {"A_QB1": u("AAA", 50, 100, 75)})
        JN.enregistrer_journee(e, 4, {"A_QB1": u("AAA", 40, 90, 78)})
        q = e["players"]["A_QB1"]
        self.assertEqual((q["streak"], q["last_day"], q["energy"], q["load"]), (4, 4, 78.0, [55, 50, 40]))
        self.assertEqual(JN.charge(e, "A_QB1"), 145)
        b = e["players"]["A_QB2"]                       # jamais sur le terrain : pas de série, charge nulle
        self.assertEqual((b["streak"], b["last_day"], b["load"]), (0, None, [0, 0, 0]))
        self.assertEqual(e["day"], 4)

    def test_serie_coupee(self):
        e = JN.etat_vide(1)
        JN.enregistrer_journee(e, 1, {"X": u("AAA", 30)})
        JN.enregistrer_journee(e, 2, {})                # absent (blessé) ou sans match
        JN.enregistrer_journee(e, 3, {"X": u("AAA", 30)})
        self.assertEqual(e["players"]["X"]["streak"], 1)
        JN.enregistrer_journee(e, 5, {"X": u("AAA", 30)})   # jours 18-20 de repos : un trou dans les journées
        self.assertEqual(e["players"]["X"]["streak"], 1)

    def test_ordre_des_journees(self):
        e = JN.etat_vide(1)
        JN.enregistrer_journee(e, 3, {})
        with self.assertRaises(ValueError):
            JN.enregistrer_journee(e, 3, {})

    def test_aller_retour_week_json(self):
        e = JN.etat_vide(2)
        JN.enregistrer_journee(e, 7, {"X": u("AAA", 41, 88, 63.456)})
        doc = {"day_state_next_week": json.loads(json.dumps(JN.compact(e)))}
        r = JN.charger(doc, 2)
        self.assertEqual((r["day"], r["players"]["X"]["energy"], r["players"]["X"]["load"]), (7, 63.5, [41]))
        JN.enregistrer_journee(r, 8, {"X": u("AAA", 30)})          # la semaine suivante continue la série
        self.assertEqual(r["players"]["X"]["streak"], 2)
        self.assertEqual(JN.charger(doc, 3), JN.etat_vide(3))      # nouvelle saison : état vide
        self.assertEqual(JN.charger({}, 2), JN.etat_vide(2))
        self.assertEqual(JN.charger({"day_state_next_week": "?"}, 2), JN.etat_vide(2))

    def test_neutre_tant_que_eteint(self):
        e = JN.etat_vide(1)
        JN.enregistrer_journee(e, 1, {"X": u("AAA", 70, 100, 20.0)})
        with mock.patch.dict(os.environ, {"GC_S7_FATIGUE": "", "GC_S7_FORME": ""}):
            self.assertFalse(JN.fatigue_on() or JN.forme_on())
        with mock.patch.dict(os.environ, {"GC_S7_FATIGUE": ""}):
            self.assertEqual(JN.energie_depart(e, "X", 2), 100.0)   # éteint : énergie pleine
        self.assertEqual(JN.forme_du_jour(e, "X", 2), 0.0)
        with mock.patch.dict(os.environ, {"GC_S7_FATIGUE": "on"}):
            self.assertTrue(JN.fatigue_on())

    def test_resume(self):
        e = JN.etat_vide(1)
        JN.enregistrer_journee(e, 1, {"X": u("AAA", 60), "Y": u("BBB", 0)})
        r = JN.resume(e)
        self.assertEqual((r["players"], r["playing"], r["max_streak"], r["avg_load"]), (2, 1, 1, 60.0))


class Fatigue(unittest.TestCase):
    """S-7b : la fatigue d'une journée à l'autre (GC_S7_FATIGUE=on)."""
    def setUp(self):
        p = mock.patch.dict(os.environ, {"GC_S7_FATIGUE": "on"})
        p.start()
        self.addCleanup(p.stop)

    def serie(self, jours, pid="VEC_DT1", snaps=50):
        e = JN.etat_vide(1)
        for d in jours:
            JN.enregistrer_journee(e, d, {pid: u("VEC", snaps)})
        return e

    def test_poste_et_cout(self):
        self.assertEqual((JN.poste("AEG_DT1"), JN.poste("AEG_RT2"), JN.poste("AEG_FA1")), ("DT", "RT", None))
        dt = self.serie((1, 2, 3), "VEC_DT1", 50)
        qb = self.serie((1, 2, 3), "VEC_QB1", 65)
        self.assertAlmostEqual(JN.fatigue_reportee(dt, "VEC_DT1", 4), 0.05 * (150 * 3.5 - 200))   # 16,25
        self.assertEqual(JN.fatigue_reportee(qb, "VEC_QB1", 4), 0.0)       # 195 × 0,7 < EFFORT_LIBRE
        self.assertEqual(JN.energie_depart(dt, "VEC_DT1", 4), 100.0 - 16.25)
        self.assertEqual(JN.energie_depart(dt, "INCONNU", 4), 100.0)

    def test_serie_et_plafond(self):
        e = self.serie(range(1, 17), "VEC_LT1", 65)          # 16 jours d'affilée, 65 snaps d'OL
        r = JN.fatigue_reportee(e, "VEC_LT1", 17)
        self.assertAlmostEqual(r, 0.05 * (195 * 1.6 - 200) + JN.SERIE_MAX)
        e = self.serie(range(1, 17), "VEC_DT1", 70)
        self.assertEqual(JN.fatigue_reportee(e, "VEC_DT1", 17), JN.RESIDU_MAX)
        self.assertEqual(JN.energie_depart(e, "VEC_DT1", 17), 100.0 - JN.RESIDU_MAX)

    def test_repos(self):
        e = self.serie(range(1, 18), "VEC_DT1", 60)          # journées 1-17, puis la pause des jours 18-20
        self.assertGreater(JN.fatigue_reportee(e, "VEC_DT1", 18), 0)
        self.assertGreater(JN.fatigue_reportee(e, "VEC_DT1", 19), 0)       # il reste 2 jours dans la fenêtre
        self.assertEqual(JN.fatigue_reportee(e, "VEC_DT1", 21), 0.0)       # quarts : frais
        self.assertEqual(JN.fenetre(e, e["players"]["VEC_DT1"], 20), [60])

    def test_playoffs_apres_la_pause(self):
        """S-7f : la charge suit le calendrier. Les jours 16-17 ne reviennent pas dans la fenêtre après la pause
        (avant le correctif, un quart de finaliste du jour 22 partait fatigué par ses matchs des jours 16-17)."""
        e = JN.etat_vide(1)
        for d in range(1, 18):                                # saison régulière : les deux équipes jouent chaque jour
            JN.enregistrer_journee(e, d, {"VEC_DT1": u("VEC", 70), "AXM_DT1": u("AXM", 70)})
        JN.enregistrer_journee(e, 21, {"VEC_DT1": u("VEC", 70)})              # quart du jour 21 : VEC seulement
        self.assertEqual(JN.fatigue_reportee(e, "AXM_DT1", 22), 0.0)          # AXM, quart du jour 22 : frais
        self.assertEqual(JN.fenetre(e, e["players"]["AXM_DT1"], 22), [0, 0, 0])
        self.assertEqual(JN.fenetre(e, e["players"]["VEC_DT1"], 22), [0, 0, 70])
        JN.enregistrer_journee(e, 22, {"AXM_DT1": u("AXM", 70)})
        self.assertEqual(JN.fenetre(e, e["players"]["VEC_DT1"], 23), [0, 70, 0])   # demi du jour 23 : jour 21 seul
        self.assertEqual(JN.fatigue_reportee(e, "VEC_DT1", 23), round(0.05 * (70 * 3.5 - 200), 2))
        JN.enregistrer_journee(e, 23, {"VEC_DT1": u("VEC", 70), "AXM_DT1": u("AXM", 70)})
        self.assertEqual(JN.fenetre(e, e["players"]["AXM_DT1"], 24), [0, 70, 70])  # finale : jours 21-23

    def test_banc_frais(self):
        e = JN.etat_vide(1)
        for d in (1, 2, 3):
            JN.enregistrer_journee(e, d, {"VEC_DT1": u("VEC", 50), "VEC_DT3": u("VEC", 20)})
        self.assertLess(JN.energie_depart(e, "VEC_DT1", 4), JN.energie_depart(e, "VEC_DT3", 4))
        self.assertEqual(JN.energie_depart(e, "VEC_DT3", 4), 99.5)        # 60 snaps × 3,5 = 210 : presque rien
        self.assertEqual(JN.depart_journee(e, 4), {"VEC_DT1": 83.8, "VEC_DT3": 99.5})

    def test_eteint(self):
        e = self.serie((1, 2, 3))
        with mock.patch.dict(os.environ, {"GC_S7_FATIGUE": "off"}):
            self.assertEqual(JN.energie_depart(e, "VEC_DT1", 4), 100.0)
            self.assertEqual(JN.depart_journee(e, 4), {})

    def test_allume_a_partir_d_une_date(self):
        """Activation au début de la saison 2 : GC_S7_*=2027-01-01 n'allume que les semaines du 01/01/2027 et après."""
        for semaine, attendu in (("2026-12-25", False), ("2027-01-01", True), ("2027-01-08", True), ("", False)):
            with mock.patch.dict(os.environ, {"GC_S7_FATIGUE": "2027-01-01", "GC_S7_FORME": "2027-01-01",
                                              "GC_WEEK_START": semaine}):
                self.assertEqual((JN.fatigue_on(), JN.forme_on()), (attendu, attendu), semaine)
        with mock.patch.dict(os.environ, {"GC_S7_FATIGUE": "n'importe quoi", "GC_WEEK_START": "2027-01-01"}):
            self.assertFalse(JN.fatigue_on())

    def test_workflow_saison_2(self):
        """semaine.yml allume S-7 pour les semaines de la saison 2 (calcul du 30/12/2026), pas avant."""
        wf = open(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".github", "workflows", "semaine.yml"),
                  encoding="utf-8").read()
        self.assertIn('GC_S7_FATIGUE: "2027-01-01"', wf)
        self.assertIn('GC_S7_FORME: "2027-01-01"', wf)


class Forme(unittest.TestCase):
    """S-7c : la forme au jour le jour (GC_S7_FORME=on)."""
    J = {f"T{t}_WR{k}": {"pos": "WR", "team": f"T{t}"} for t in (1, 2) for k in (1, 2, 3)}

    def setUp(self):
        p = mock.patch.dict(os.environ, {"GC_S7_FORME": "on"})
        p.start()
        self.addCleanup(p.stop)

    def test_recentree_et_bornee(self):
        e = JN.etat_vide(1)
        perfs = {"T1_WR1": (1.0, 1.5), "T1_WR2": (1.0, 0.5), "T1_WR3": (1.0, -1.5),
                 "T2_WR1": (1.0, 0.0), "T2_WR2": (0.2, 1.5), "T2_WR3": (1.0, -0.5)}
        f = JN.calculer_forme(e, 5, perfs, self.J)
        self.assertAlmostEqual(sum(f.values()), 0.0, places=1)            # le groupe (WR) : moyenne nulle
        self.assertTrue(all(abs(v) <= JN.FORME_JOUR_MAX for v in f.values()))
        self.assertGreater(f["T1_WR1"], f["T1_WR2"])
        self.assertGreater(f["T1_WR2"], f["T1_WR3"])
        for t in ("T1", "T2"):                                              # garde-fou d'équipe
            m = sum(v for k, v in f.items() if k.startswith(t)) / 3
            self.assertLessEqual(abs(m), JN.FORME_JOUR_EQUIPE + 0.01)
        self.assertEqual(e["form_day"], 5)

    def test_equipe_en_feu(self):
        perfs = {k: ((1.0, 1.5) if k.startswith("T1") else (1.0, -1.5)) for k in self.J}
        f = JN.calculer_forme(JN.etat_vide(1), 3, perfs, self.J)
        self.assertAlmostEqual(sum(v for k, v in f.items() if k.startswith("T1")) / 3, JN.FORME_JOUR_EQUIPE, places=2)

    def test_jour_suivant_et_repos(self):
        e = JN.etat_vide(1)
        JN.calculer_forme(e, 17, {"T1_WR1": (1.0, 1.5), "T1_WR2": (1.0, -1.5)}, self.J)
        v = e["form"]["T1_WR1"]
        self.assertEqual(JN.forme_du_jour(e, "T1_WR1", 18), v)
        self.assertAlmostEqual(JN.forme_du_jour(e, "T1_WR1", 21), round(v * JN.FORME_JOUR_REPOS ** 3, 3))
        self.assertEqual(JN.forme_du_jour(e, "INCONNU", 18), 0.0)
        self.assertEqual(set(JN.formes_du_jour(e, 18)), {"T1_WR1", "T1_WR2"})

    def test_aller_retour_et_eteint(self):
        e = JN.etat_vide(1)
        JN.enregistrer_journee(e, 4, {"T1_WR1": u("T1", 50)})
        JN.calculer_forme(e, 4, {"T1_WR1": (1.0, 1.0), "T1_WR2": (1.0, -1.0)}, self.J)
        r = JN.charger({"day_state_next_week": json.loads(json.dumps(JN.compact(e)))}, 1)
        self.assertEqual((r["form"], r["form_day"]), (e["form"], 4))
        self.assertEqual(JN.charger({"day_state_next_week": {"season": 1, "players": {}}}, 1)["form"], {})  # journees-2
        with mock.patch.dict(os.environ, {"GC_S7_FORME": "off"}):
            self.assertEqual(JN.forme_du_jour(r, "T1_WR1", 5), 0.0)
            self.assertEqual(JN.formes_du_jour(r, 5), {})


class Rotations(unittest.TestCase):
    J = [{"id": "AAA_QB1", "pos": "QB"}, {"id": "AAA_RB1", "pos": "RB"}]

    def test_depart_par_defaut(self):
        self.assertIsNone(RO.ENERGIE_DEPART)
        self.assertEqual(RO.Rotations("AAA", self.J).energie, {"AAA_QB1": 100.0, "AAA_RB1": 100.0})

    def test_depart_pose(self):
        with mock.patch.object(RO, "ENERGIE_DEPART", lambda eq, pid: 62.5 if pid == "AAA_RB1" else 140):
            self.assertEqual(RO.Rotations("AAA", self.J).energie, {"AAA_QB1": 100.0, "AAA_RB1": 62.5})   # borné


class Notebook(unittest.TestCase):
    """Le branchement dans run_week28 (cellule 14.3) : avant / après chaque journée, saison régulière et playoffs."""
    def test_branchement(self):
        with open(NOTEBOOK, encoding="utf-8") as fh:
            nb = json.load(fh)
        src = next("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"
                   and "14.3 — SAISON DE 28 JOURS" in "".join(c["source"])[:300])
        self.assertEqual(src.count("_s7_avant_journee(etat_j"), 2)
        self.assertEqual(src.count("_s7_apres_journee(etat_j"), 2)
        self.assertIn('week["day_state_next_week"] = _JN.compact(etat_j)', src)
        self.assertIn("_JN.charger(prev if meme else None, numero)", src)
        self.assertIn("RO.ENERGIE_DEPART = None", src)
        self.assertIn("_s7_sans_fatigue(lambda: engine_pregame_odds(", src)     # S-7b : cotes sans la fatigue
        self.assertIn("_s7_poser_forme(_JN.formes_du_jour(etat, jour))", src)   # S-7c : forme du jour avant
        self.assertIn("_JN.calculer_forme(etat, jour, DEV.performances(", src)  # S-7c : et après chaque journée


if __name__ == "__main__":
    unittest.main()
