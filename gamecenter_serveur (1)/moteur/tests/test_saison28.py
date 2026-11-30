"""Une saison en 28 jours : le calendrier (moteur/saison28.py, programme/Saison_28_jours_plan.md, S-1).

  Calendrier   17 journées, les 24 équipes chaque jour ; 10 matchs de division (2 fois chaque rival), 3 dans la conférence,
               4 contre l'autre conférence (2 par division) ; domicile 8 ou 9 ; aucune affiche plus de 2 fois ; déterministe ;
               une autre saison donne d'autres affiches hors division
  Heures       10 matchs de 11:00 à 20:00, vedettes 21:00 et 02:00 la nuit suivante ; une saison commence un vendredi ;
               2 ou 3 vedettes par équipe
  Phases       régulière 1-17, pause 18-20, quarts 21-22, demies 23, finale 24, hors-saison 25-28 ; semaines du vendredi
  Playoffs     4 champions de division puis 4 meilleurs bilans ; 1-8, 4-5, 2-7, 3-6 ; la meilleure tête de série reçoit ;
               demi-finales et finale une fois les vainqueurs connus

    python -m unittest moteur.tests.test_saison28        (depuis « gamecenter_serveur (1) »)
"""
import collections
import unittest
from datetime import datetime

from moteur import saison28 as S

LIGUE = {"Nexus": {"Circuit": ["CTX", "PRM", "BST", "FRG", "CMT", "PLS"], "Grid": ["AEG", "NVA", "GLT", "TDL", "GMB", "SPK"]},
         "Frontier": {"Horizon": ["MNL", "ZPH", "ONX", "MRG", "CTD", "AXM"],
                      "Summit": ["VEC", "CPH", "LTC", "GRZ", "MRD", "APX"]}}
DIV = {t: d for c, ds in LIGUE.items() for d, ts in ds.items() for t in ts}
CONF = {t: c for c, ds in LIGUE.items() for d, ts in ds.items() for t in ts}


class Calendrier(unittest.TestCase):
    def verifier(self, saison):
        R = S.calendrier(LIGUE, saison)
        self.assertEqual([r["journee"] for r in R], list(range(1, 18)))
        paires, dom, sorte = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
        for r in R:
            eq = [t for m in r["matchs"] for t in m]
            self.assertEqual(sorted(eq), sorted(DIV), r["journee"])                 # les 24, une fois chacune
            for h, a in r["matchs"]:
                paires[frozenset((h, a))] += 1
                dom[h] += 1
                k = "div" if DIV[h] == DIV[a] else "conf" if CONF[h] == CONF[a] else "inter"
                sorte[h][k] += 1
                sorte[a][k] += 1
                self.assertEqual(r["type"] == "division", k == "div")
        for t in DIV:
            self.assertEqual(dict(sorte[t]), {"div": 10, "conf": 3, "inter": 4}, t)
            self.assertIn(dom[t], (8, 9), t)
            inter = collections.Counter(DIV[a] for p in paires for a in p if t in p and CONF[a] != CONF[t])
            self.assertEqual(sorted(inter.values()), [2, 2], t)                      # 2 contre chaque division d'en face
        self.assertLessEqual(max(paires.values()), 2)
        for p, n in paires.items():
            x, y = tuple(p)
            self.assertEqual(n == 2, DIV[x] == DIV[y])                               # rivaux de division : aller et retour
        return R

    def test_saisons(self):
        for s in (1, 2, 3, 7):
            self.verifier(s)

    def test_deterministe_et_variable(self):
        self.assertEqual(S.calendrier(LIGUE, 1), S.calendrier(LIGUE, 1))
        hors = lambda s: {frozenset(m) for r in S.calendrier(LIGUE, s) if r["type"] != "division" for m in r["matchs"]}
        self.assertNotEqual(hors(1), hors(2))

    def test_fin_en_division(self):
        types = [r["type"] for r in S.calendrier(LIGUE, 1)]
        self.assertEqual(types[14:], ["division"] * 3)
        self.assertEqual(types.count("conference"), 3)
        self.assertEqual(types.count("interconference"), 4)

    def test_structure_refusee(self):
        with self.assertRaises(ValueError):
            S.calendrier({"X": {"A": ["a", "b"]}})


class Heures(unittest.TestCase):
    def test_journee(self):
        M = S.matchs_saison_reguliere(LIGUE, "2026-12-04", 1)
        self.assertEqual(len(M), 204)
        j1 = [m for m in M if m["journee"] == 1]
        heures = [datetime.fromisoformat(m["kickoff"]).strftime("%d %H:%M") for m in j1]
        self.assertEqual(heures, [f"04 {h:02d}:00" for h in range(11, 22)] + ["05 02:00"])
        self.assertEqual([m["featured"] for m in j1], [False] * 10 + [True, True])
        self.assertEqual(datetime.fromisoformat(M[-1]["kickoff"]).strftime("%Y-%m-%d %H:%M"), "2026-12-21 02:00")
        vus = collections.Counter(t for m in M if m["featured"] for t in (m["home"], m["away"]))
        self.assertEqual(len(vus), 24)
        self.assertTrue(set(vus.values()) <= {2, 3})

    def test_vendredi_seulement(self):
        with self.assertRaises(ValueError):
            S.matchs_saison_reguliere(LIGUE, "2026-12-07", 1)

    def test_heure_d_hiver_et_d_ete(self):
        self.assertEqual(S.coup_envoi("2027-03-26", 3, "21:00").isoformat(), "2027-03-28T21:00:00+02:00")
        self.assertEqual(S.coup_envoi("2026-12-04", 1, "02:00").isoformat(), "2026-12-05T02:00:00+01:00")


class Phases(unittest.TestCase):
    def test_jours(self):
        ph = [S.phase_du_jour(j) for j in range(1, 29)]
        self.assertEqual(ph[:17], ["regular"] * 17)
        self.assertEqual(ph[17:20], ["pause"] * 3)
        self.assertEqual(ph[20:24], ["quarterfinal", "quarterfinal", "semifinal", "ai_bowl"])
        self.assertEqual(ph[24:], ["offseason"] * 4)
        self.assertEqual([S.semaine_de_saison(j) for j in (1, 7, 8, 21, 22, 28)], [1, 1, 2, 3, 4, 4])
        self.assertEqual(S.jours_de_la_semaine(3), list(range(15, 22)))

    def test_saisons_qui_se_suivent(self):
        self.assertEqual(S.debut_de_saison("2026-12-04", "2026-12-04"), (1, datetime(2026, 12, 4).date()))
        self.assertEqual(S.debut_de_saison("2026-12-31", "2026-12-04"), (1, datetime(2026, 12, 4).date()))
        self.assertEqual(S.debut_de_saison("2027-01-01", "2026-12-04"), (2, datetime(2027, 1, 1).date()))
        self.assertEqual(datetime(2027, 1, 1).weekday(), 4)


class Playoffs(unittest.TestCase):
    def test_tetes_de_serie_et_tableau(self):
        # classement fictif : Circuit puis Grid puis Horizon puis Summit, dans l'ordre de la structure
        classement = [t for c in LIGUE.values() for ts in c.values() for t in ts]
        seeds = S.tetes_de_serie(classement, LIGUE)
        self.assertEqual(seeds[:4], ["CTX", "AEG", "MNL", "VEC"])                    # les 4 champions de division
        self.assertEqual(seeds[4:], ["PRM", "BST", "FRG", "CMT"])                    # puis les meilleurs bilans
        qf = S.affiches_playoffs(seeds)
        self.assertEqual([(m["key"], m["jour"], m["heure"], m["home"], m["away"]) for m in qf],
                         [("QF1", 21, "21:00", "CTX", "CMT"), ("QF4", 21, "02:00", "VEC", "PRM"),
                          ("QF2", 22, "21:00", "AEG", "FRG"), ("QF3", 22, "02:00", "MNL", "BST")])
        tout = S.affiches_playoffs(seeds, {"QF1": "CMT", "QF4": "VEC", "QF2": "AEG", "QF3": "BST", "SF1": "VEC",
                                           "SF2": "BST"})
        sf = {m["key"]: (m["home"], m["away"], m["phase"]) for m in tout}
        self.assertEqual(sf["SF1"], ("VEC", "CMT", "semifinal"))                     # la meilleure tête de série reçoit
        self.assertEqual(sf["SF2"], ("AEG", "BST", "semifinal"))
        self.assertEqual(sf["FINAL"], ("VEC", "BST", "ai_bowl"))


if __name__ == "__main__":
    unittest.main()
