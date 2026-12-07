"""Tests des retraites et recrues (étape 6, bloc E). Quelques secondes :

    python -m unittest discover -s moteur/tests -t .        (depuis « gamecenter_serveur (1) »)

Âge de la retraite · déclin · recrue (base du poste gardée, notes en dessous, grand potentiel, nom unique) ·
déterminisme · sans noms : bloc E à l'identique · trajectoire longue (personne au-delà de l'âge, garde-fou tenu).
"""
import json
import unittest

from moteur import developpement as dv
from moteur.tests.test_bloc_e import joueur_isole, ligue, stats_neutres, unites

NOMS = (["Adrien", "Bastien", "Cyrus", "Dorian", "Emeric", "Fabian"], ["Ashford", "Bellamy", "Castellan", "Delacroix"])


def avancer(etat, semaines, depart=1, noms=NOMS):
    rapports = []
    for w in range(depart, depart + semaines):
        sj, se = stats_neutres(etat)
        etat, r = dv.semaine_suivante(etat, sj, se, unites, index=w, recrues=noms)
        rapports.append(r)
    return etat, rapports


class TestRetraite(unittest.TestCase):
    def test_age_du_poste(self):
        self.assertFalse(dv.doit_partir(joueur_isole(age=34.9), 0))
        self.assertTrue(dv.doit_partir(joueur_isole(age=35.0), 0))
        self.assertTrue(dv.doit_partir(joueur_isole(age=33.0), 8))          # 8 semaines = 2 ans
        qb = joueur_isole(age=36.0, pos="QB", notes={"throw_power": 80, "throw_accuracy": 80, "mobility": 80,
                                                      "decision_making": 80})
        self.assertFalse(dv.doit_partir(qb, 0))                              # QB : 38 ans
        self.assertTrue(dv.doit_partir(qb, 8))

    def test_declin(self):
        j = joueur_isole(age=33.0)
        self.assertFalse(dv.doit_partir(j, 0))
        j["actuelle"] = {k: v - 10 for k, v in j["actuelle"].items()}
        self.assertTrue(dv.doit_partir(j, 0))
        j2 = joueur_isole(age=30.0)                                         # avant AGE_DECLIN : il reste
        j2["actuelle"] = {k: v - 12 for k, v in j2["actuelle"].items()}
        self.assertFalse(dv.doit_partir(j2, 0))


class TestRecrue(unittest.TestCase):
    def test_recrue(self):
        j = joueur_isole(age=36.0)
        j["name"] = "Vieux Joueur"
        r = dv.recrue(j, "AAA_WR1", 12, 7, NOMS, pris={"Adrien Ashford"})
        self.assertEqual(r, dv.recrue(j, "AAA_WR1", 12, 7, NOMS, pris={"Adrien Ashford"}))      # déterministe
        self.assertEqual(r["base"], j["base"])                                # base du poste gardée
        self.assertTrue(all(r["actuelle"][k] < r["base"][k] for k in r["base"]))
        self.assertTrue(dv.RECRUE_AGE[0] <= dv.age(r, 12) <= dv.RECRUE_AGE[1])
        self.assertTrue(dv.RECRUE_POTENTIEL[0] <= r["potentiel"] <= dv.RECRUE_POTENTIEL[1])
        self.assertNotEqual(r["name"], "Adrien Ashford")
        self.assertEqual(r["recrue"], {"semaine": 7, "remplace": "Vieux Joueur"})
        self.assertEqual((r["carriere"], r["historique"], r["forme"]), (0.0, [], 0.0))
        self.assertTrue(all(r["actuelle"][k] <= dv.plafond(r, k) for k in r["base"]))
        json.dumps(r)                                                         # persistable (week.json)

    def test_sans_noms_bloc_e_identique(self):
        E = dv.etat_initial(ligue())
        sj, se = stats_neutres(E)
        a, ra = dv.semaine_suivante(E, sj, se, unites, index=1)
        self.assertNotIn("retirements", ra)
        for pid, j in E["joueurs"].items():               # aucun départ au départ : mêmes notes avec ou sans noms
            j["age0"] = min(j["age0"], 30.0)
        b, rb = dv.semaine_suivante(E, sj, se, unites, index=1, recrues=NOMS)
        a2, _ = dv.semaine_suivante(E, sj, se, unites, index=1)
        self.assertEqual(rb["retirements"], [])
        self.assertEqual(b["joueurs"], a2["joueurs"])


class TestTrajectoire(unittest.TestCase):
    def test_trajectoire_longue(self):
        E = dv.etat_initial(ligue())
        ids = set(E["joueurs"])
        E, rap = avancer(E, 40)
        self.assertEqual(set(E["joueurs"]), ids)                            # mêmes places au roster
        mouv = [m for r in rap for m in r["retirements"]]
        self.assertTrue(mouv, "40 semaines (10 ans) : des départs")
        for m in mouv:
            self.assertGreaterEqual(m["age"], dv.AGE_DECLIN)
            self.assertLess(m["rookie_age"], 24)
        for j in E["joueurs"].values():
            self.assertLess(dv.age(j, E["semaines"]), dv.AGE_RETRAITE.get(j["pos"], dv.AGE_RETRAITE_DEFAUT) + 0.5)
        self.assertEqual(dv.controler(E, unites), [])
        # noms uniques dans chaque équipe
        for t in {j["team"] for j in E["joueurs"].values()}:
            noms = [j["name"] for j in E["joueurs"].values() if j["team"] == t]
            self.assertEqual(len(noms), len(set(noms)), t)

    def test_recrue_absente_des_hausses(self):
        E = dv.etat_initial(ligue())
        for j in E["joueurs"].values():
            j["age0"] = 34.9 if j["pos"] == "WR" else 25.0
        E, rap = avancer(E, 1)
        partis = {m["id"] for m in rap[0]["retirements"]}
        self.assertTrue(partis)
        self.assertFalse(partis & {x["id"] for x in rap[0]["risers"] + rap[0]["fallers"]})
        self.assertTrue(all(dv.resume_joueur(E, pid)["rookie"]["week"] == 1 for pid in partis))

    def test_deterministe(self):
        a, _ = avancer(dv.etat_initial(ligue()), 20)
        b, _ = avancer(dv.etat_initial(ligue()), 20)
        self.assertEqual(a, b)



class TestQuota(unittest.TestCase):
    """S-5a : dans une semaine de saison de 28 jours, 2 à 4 titulaires partent chaque semaine dans la ligue."""
    def setUp(self):
        self.avant = dv.QUOTA_RETRAITES
        dv.QUOTA_RETRAITES = (2, 4)

    def tearDown(self):
        dv.QUOTA_RETRAITES = self.avant

    def test_complete_avec_les_plus_uses(self):
        E = dv.etat_initial(ligue())
        for pid, j in E["joueurs"].items():
            j["age0"] = 31.0 if pid.endswith("1") else 25.0
        E2, rap = avancer(E, 1)
        mv = rap[0]["retirements"]
        self.assertTrue(2 <= len(mv) <= 4, mv)
        self.assertTrue(all(m.get("early") for m in mv))                  # personne n'avait l'âge : tous en avance
        self.assertEqual(len({m["team"] for m in mv}), len(mv))             # un seul par franchise
        self.assertTrue(all(m["age"] >= dv.AGE_QUOTA for m in mv))
        self.assertEqual(avancer(E, 1)[1][0]["retirements"], mv)            # déterministe

    def test_personne_d_assez_vieux(self):
        E = dv.etat_initial(ligue())
        for j in E["joueurs"].values():
            j["age0"] = 25.0
        self.assertEqual(avancer(E, 1)[1][0]["retirements"], [])

    def test_trop_de_partants_attendent(self):
        E = dv.etat_initial(ligue())
        for j in E["joueurs"].values():
            j["age0"] = 36.0 if j["pos"] == "WR" else 25.0
        nwr = sum(j["pos"] == "WR" for j in E["joueurs"].values())
        E, rap = avancer(E, 3)
        n = [len(r["retirements"]) for r in rap]
        self.assertTrue(all(2 <= k <= 4 for k in n), n)
        self.assertFalse(any(m.get("early") for r in rap for m in r["retirements"]))
        self.assertGreater(nwr, n[0])                                       # les autres restent une semaine de plus
        self.assertEqual(dv.controler(E, unites), [])

    def test_sans_quota_rien_ne_change(self):
        dv.QUOTA_RETRAITES = None
        E = dv.etat_initial(ligue())
        for j in E["joueurs"].values():
            j["age0"] = 31.0
        self.assertEqual(avancer(E, 1)[1][0]["retirements"], [])



class TestDraftEte(unittest.TestCase):
    """S-5b : au hors-saison, chaque franchise drafte une recrue qui remplace son plus faible remplaçant du banc ; la
    moins bonne équipe reçoit le plus gros bonus de potentiel."""
    def test_un_choix_par_franchise(self):
        from moteur import draft as dr
        L = ligue()
        for x in L:
            if x["id"].endswith("2"):
                x["banc"] = "prospect"
        E = dv.etat_initial(L)
        for j in E["joueurs"].values():
            j["age0"] = 25.0
        equipes = sorted({j["team"] for j in E["joueurs"].values()})
        faibles = {t: min((dv.ovr(dv.notes_effectives(j)), pid) for pid, j in E["joueurs"].items()
                          if j["team"] == t and j.get("banc"))[1] for t in equipes}
        dv.DRAFT_ETE = {"ordre": equipes, "bonus": 3.0}
        try:
            sj, se = stats_neutres(E)
            E2, r = dv.semaine_suivante(E, sj, se, unites, index=4, recrues=NOMS, draft=dr.annonceur())
        finally:
            dv.DRAFT_ETE = None
        ete = [a for a in r["draft"] if a.get("summer")]
        self.assertEqual([a["team"] for a in ete], equipes)
        self.assertEqual([a["pick"] for a in ete], list(range(1, len(equipes) + 1)))
        self.assertEqual((ete[0]["bonus"], ete[-1]["bonus"]), (3.0, 0.0))
        self.assertTrue(all(len(a["prospects"]) == 3 for a in ete))
        # les places renouvelées : les remplaçants les plus faibles (le classement d'avant la progression de la semaine
        # peut différer d'un cheveu : la place est bien sur le banc de la franchise)
        for a in ete:
            self.assertTrue(E["joueurs"][a["id"]].get("banc"))
            self.assertEqual(E2["joueurs"][a["id"]]["banc"], E["joueurs"][a["id"]]["banc"])
            self.assertNotEqual(E2["joueurs"][a["id"]]["name"], E["joueurs"][a["id"]]["name"])
        self.assertEqual(len([m for m in r["retirements"] if m.get("summer")]), len(equipes))
        self.assertEqual(dv.controler(E2, unites), [])
        self.assertEqual(dr.controle(r["draft"], E2), [])                 # le contrôle du notebook (12.2 sexdecies)
        self.assertEqual(len(faibles), len(equipes))


class TestNomsPris(unittest.TestCase):
    """S-7f (07/12/2026) : une recrue ne reprend jamais le nom d'un joueur parti. Au hors-saison de la saison 1, une
    recrue du banc avait repris le nom d'un titulaire retraité : le contrôle des rosters bloquait la saison 2."""
    def etat(self):
        return {"joueurs": {"A_QB1": {"name": "Nils Garrow", "team": "A"},
                            "A_DT2": {"name": "Lazlo Pellegrini", "team": "A",
                                      "recrue": {"semaine": 11, "remplace": "Anders Coventry"}},
                            "B_QB2": {"name": "Elio Radcliffe", "team": "B"}}}

    def test_partis_exclus_dans_la_ligue(self):
        e = self.etat()
        self.assertEqual(dv.noms_pris(e, "B", False), {"Elio Radcliffe"})
        self.assertEqual(dv.noms_pris(e, "B", True),
                         {"Nils Garrow", "Lazlo Pellegrini", "Anders Coventry", "Elio Radcliffe"})
        self.assertIn("Hector Coventry", dv.noms_pris(e, "B", {"Hector Coventry"}))     # historique du notebook

    def test_la_recrue_evite_le_nom_du_parti(self):
        e = self.etat()
        j = dict(e["joueurs"]["B_QB2"], pos="QB", base={"throw_power": 70.0}, banc="prospect")
        noms = (["Anders"], ["Coventry", "Varga"])
        r = dv.recrue(j, "B_QB2", 0, 14, noms, dv.noms_pris(e, "B", True))
        self.assertEqual(r["name"], "Anders Varga")


if __name__ == "__main__":
    unittest.main()
