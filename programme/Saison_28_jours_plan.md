# Une saison en 28 jours : étude

Étude préparée le 30/11/2026 à la demande de Guillaume (« étudier l'idée d'un changement de saison vers 28 jours, pour le
site »), à partir de sa feuille « Snapline — programmation d'une saison en 1 mois » (Claude Sheets, onglets Calendrier,
Matchs, Équipes, Créneaux). **Rien n'est fait : c'est une étude.** Les points à décider sont à la fin.

## 1. Aujourd'hui et demain, côte à côte

| | Aujourd'hui (une saison = une semaine) | Proposition (une saison = 28 jours) |
|---|---|---|
| Durée | du lundi au dimanche | du vendredi au jeudi, 4 semaines ; la saison suivante démarre le vendredi d'après |
| Saison régulière | 276 matchs (chaque équipe rencontre les 23 autres une fois), lundi → vendredi | 204 matchs en 17 journées (jours 1 à 17), 17 matchs par équipe |
| Matchs par jour | 60 (36 le vendredi), un coup d'envoi toutes les 30 min de 10:00 à 22:00 | 12, un par heure : 11:00 → 20:00 (10 matchs), puis 2 vedettes, 21:00 (Europe) et 02:00 la nuit (20:00 à New York) |
| Matchs par équipe et par jour | 2 à 3 | 1 (chaque journée est une ronde complète : les 24 équipes jouent) |
| Composition des 17 matchs | 23 adversaires, une fois chacun | 10 dans sa division (2 fois chaque rival), 3 contre l'autre division de sa conférence, 4 contre l'autre conférence |
| Playoffs | 4 qualifiés : demi-finales le samedi, Grand Final le dimanche | 8 qualifiés (4 champions de division + 4 meilleurs bilans) : quarts les jours 21-22, demi-finales le jour 23, Grande Finale le jour 24 (dimanche 21:00) |
| Temps morts | le week-end est une émission (Week in review, Sunday Classic) | jours 18-20 : pause (classement final, trophées, présentation des quarts) ; jours 25-28 : hors-saison (bilan, transferts / draft, classement d'avant-saison, présentation) |
| Matchs par saison | 279 | 211 (dont 41 vedettes en direct) |
| Saisons par mois | ~4,3 | ~1,1 |

**Vérifié sur la feuille (les 211 lignes de l'onglet Matchs, lues en entier)** : 24 équipes ; 144 affiches différentes, aucune
plus de 2 fois ; aucune équipe ne joue deux fois le même jour ; la même répartition 10 / 3 / 4 pour toutes les équipes. Les
divisions A, B, C, D de la feuille correspondent aux quatre divisions du site : A et B forment une conférence (Nexus :
Circuit, Grid), C et D l'autre (Frontier : Horizon, Summit). **Un défaut** : domicile / extérieur va de 7 / 10 à 10 / 7
(8 équipes sur 24 à 7 / 10 ou 10 / 7) ; avec 17 matchs, on peut viser 8 / 9 ou 9 / 8 pour tout le monde.

## 2. Ce que ça change pour les visiteurs

- **Moins de matchs, plus de rendez-vous.** 12 matchs par jour au lieu de 60 : chaque match compte plus, les deux vedettes
  deviennent les rendez-vous du jour (rappels, paris mis en avant, chat). C'est l'esprit d'une vraie ligue.
- **Un récit sur un mois** : course aux playoffs sur 17 journées, une pause qui fait monter l'attente, des quarts de finale,
  puis un vrai hors-saison (draft, transferts) au lieu d'un week-end. Plus proche de la NFL, plus facile à suivre.
- **Le direct à heure fixe** : 02:00 à Bruxelles = 20:00 à New York, le prime time américain, chaque nuit.
- **Le risque** : 4 jours par mois sans aucun match (hors-saison) et 3 de pause. Il faut du contenu ces jours-là
  (classements, trophées, draft, rediffusions, Week in review), sinon le site paraît vide.

## 3. Ce qui est touché, domaine par domaine

Le mot « semaine » est partout : 320 lignes du serveur et 333 du site le contiennent ; une semaine est un dossier
`data/weeks/week_<lundi>/` (calendrier, classement, verrou, playoffs, cotes, futures, blessures, draft, vote des supporters).
Taille : **gros** = plusieurs PR ; **moyen** = une PR ; **petit** = quelques lignes.

| Domaine | Ce qui change | Taille |
|---|---|---|
| **Calendrier (moteur, section 14.1)** | Un générateur de saison de 28 jours (17 journées d'une ronde de 12, playoffs à 8), créneaux 11:00-20:00, 21:00 et 02:00. Les 4 divisions et 2 conférences existent déjà. | moyen |
| **Calcul (generer_semaine.py, semaine.yml)** | Voir § 4 : tout d'un coup une fois par mois, ou par morceaux. | moyen à gros |
| **Données** | Un dossier par saison au lieu d'un par semaine ; `schema` passe de `season-week/1` à une nouvelle version ; `week.index` devient un numéro de saison. ~115 Mo par saison (211 matchs) au lieu de 151 Mo par semaine : le dépôt grossit 4 fois moins vite. | moyen |
| **Serveur : la semaine** | `current_week`, `season_weeks`, le verrou du vendredi (`standings_locked_at`), les playoffs (`semifinal`, `ai_bowl` → quarts, demies, finale), l'heure de 02:00 qui appartient à la journée de la veille. | gros |
| **Paris et portefeuille** | Aujourd'hui 1 000 $ par semaine + report + recharge. Sur 28 jours : un portefeuille par saison, ou garder un « classement de la semaine » par semaine calendaire dans la saison (à décider). Les cotes et futures restent par saison. | moyen |
| **Classements** | « Week » et « Season » du classement des joueurs, ligues privées : la « semaine » des parieurs devient soit la semaine calendaire, soit la saison. | moyen |
| **Front office (vote des supporters, draft)** | Le vote hebdomadaire (verrou du vendredi) et la draft supposent une semaine. Sur 28 jours : la draft dans le hors-saison (jours 25-28, déjà prévu par la feuille), le vote une fois par saison, ou chaque semaine si le calcul se fait par morceaux (§ 4). | moyen |
| **Blessures, progression, ajustement des staffs** | Comptés en semaines (`weeks_left`), appliqués entre deux semaines. Sur 28 jours : comptés en journées ; progression et ajustement en fin de saison (ou par morceaux). | moyen |
| **Émissions** | Week in review (le week-end), Sunday Classic, Road to the Final : à recaler sur les jours 18-20 (pause) et 25-28 (hors-saison). | moyen |
| **News, Tracking, Insights, vidéos** | Construits sur les matchs terminés d'une semaine : ils marchent par matchs, peu de changement ; l'historique « semaine par semaine » devient « journée par journée » ou « saison par saison ». | petit à moyen |
| **Badges** | Season ticket et On a streak comptent des semaines actives (garder la semaine calendaire, c'est neutre) ; Opening day (lundi d'ouverture → jour 1, un vendredi) ; Grand Final night (inchangé) ; Top 10 / Top of the league (fin de semaine → fin de semaine calendaire ou de saison). | petit |
| **Rappels, chat, direct** | Marchent par match et par heure : rien à changer, sauf la journée du match de 02:00. | petit |
| **Notebook (cellule 427), audit, tests** | `audit_moteur.py` contrôle une semaine ; les tests serveur et navigateur supposent lundi → dimanche (horloge de démo, playoffs le week-end). | gros (en volume) |

## 4. Le calcul : la décision qui commande le reste

Aujourd'hui, la semaine entière (279 matchs, playoffs compris) est calculée d'avance le samedi, ~75 min sur les machines de
GitHub, et le serveur révèle chaque action à l'heure. Trois façons de faire une saison de 28 jours :

| | A. Toute la saison d'avance | B. Par semaine (4 calculs) | C. Chaque jour (28 calculs) |
|---|---|---|---|
| Quand | une fois, ~2 jours avant le jour 1 | avant chaque semaine (jours 1, 8, 15, puis les playoffs) | chaque nuit, la journée suivante |
| Durée d'un calcul | ~60 min (211 matchs) + préparation du notebook | ~20-25 min | ~15-20 min, surtout la préparation du notebook (~15 min) |
| Blessures, forme, vote des supporters pendant la saison | figés d'avance (ce qu'on a aujourd'hui) | pris en compte chaque semaine | pris en compte chaque jour |
| Risque si un calcul échoue (comme ce week-end) | une fois par mois, avec 2 jours de marge | 4 fois par mois | 28 fois par mois, peu de marge |
| Travail | le plus petit | moyen : reprendre l'état d'une semaine à l'autre, comme aujourd'hui | le plus gros |

**Recommandation : A pour commencer** (le moteur sait déjà calculer une saison entière d'avance, c'est le moins risqué),
avec un calcul de secours le lendemain comme aujourd'hui. B ensuite, si on veut que le vote des supporters et les
blessures vivent pendant la saison.

## 5. Les étapes proposées (une conversation et une PR par étape, comme le reste)

- **S-0 — Décisions** (ce fichier) : les points du § 7.
- **S-1 — Le calendrier dans le moteur** : `moteur/saison28.py` (pur, testé) qui produit les 17 journées, les créneaux et
  les playoffs à 8 ; même structure que la feuille (10 / 3 / 4), domicile / extérieur à 8-9 ; la feuille sert de référence
  dans les tests. Rien ne change sur le site.
- **S-2 — Une saison de 28 jours d'essai** : le notebook (section 14.1-14.2) calcule une saison avec ce calendrier, sur une
  date de démonstration ; contrôle par `audit_moteur.py` ; pas en ligne.
- **S-3 — Le serveur** : la « saison » à la place de la « semaine » (dates, verrou, journée du match de 02:00, playoffs à 8),
  les semaines déjà jouées restant lisibles (historique, classements, badges) ; `GC_SAISON28` pour basculer.
- **S-4 — Le site** : calendrier par journée, classement par division / conférence, tableau des playoffs à 8, compte à
  rebours des vedettes, pages de pause et de hors-saison ; captures avant validation.
- **S-5 — Le reste** : paris et portefeuille, Front office (draft du hors-saison, vote), émissions, badges, vidéos ; tests
  navigateur recalés.
- **S-6 — Le calcul en ligne et la bascule** : `semaine.yml` devient `saison.yml` (calcul du mois, secours le lendemain),
  date de la première saison, annonce aux visiteurs.

Ordre de grandeur : 6 à 8 PR, dont S-3 et S-5 les plus lourdes.

## 6. Risques

- **La bascule** : les semaines déjà jouées (week_2026-09-28 → …) sont des « saisons d'une semaine ». Il faut les garder
  lisibles (historique, Insights, badges) sans les convertir.
- **Le site pendant l'examen AdSense** : tout le travail peut se faire derrière un interrupteur, sans rien changer en ligne
  avant la bascule.
- **Les jours sans match** (7 par mois) : prévoir le contenu avant la bascule, pas après.
- **L'heure de 02:00** : le match est le lendemain sur le calendrier ; tout ce qui compte « par jour » (badges, récaps,
  rappels, « aujourd'hui ») doit le rattacher à la journée de la veille.
- **Le changement d'heure** : la feuille le note (5 h d'écart Bruxelles–New York certaines semaines) ; les vedettes se calent
  sur l'heure de New York, donc 21:00 et 02:00 peuvent bouger d'une heure.
- **La NFL** : la feuille signale les soirs où une vedette tombe face à la NFL (dimanche, lundi, jeudi soir, de septembre à
  janvier) ; à garder comme alerte, pas comme règle.

## 7 bis. Décidé (Guillaume, 30/11/2026)

- **Départ le vendredi 04/12/2026** (« tant pis pour cette semaine » : la semaine 10 s'arrête le jeudi 03/12 au soir, ses
  matchs du vendredi, ses demi-finales et sa finale ne sont pas joués sur le site ; les paris déjà posés dessus se règlent
  sur le résultat du moteur, comme toujours). L'examen AdSense est mis de côté : les PR reprennent.
- **Calcul B, une semaine à la fois** : la semaine reste l'unité de calcul et de stockage (`week_<vendredi>`), du vendredi
  au jeudi ; une saison = 4 semaines. Ce qui évolue d'une semaine à l'autre aujourd'hui continue de le faire : **paris
  (cotes), forme des joueurs, scouting, performances, départs en retraite** (reportés de semaine en semaine comme
  aujourd'hui : `players_next_week`, `scouting_next_week`, `staffs_next_week`, blessures, draft). Ensuite, si possible,
  **jour par jour** à l'intérieur de la semaine (la semaine est calculée journée après journée : la forme et les blessures
  peuvent changer entre deux journées, étape S-7).
- **Portefeuille par semaine calendaire** (du vendredi au jeudi) ; la recharge reste possible dès qu'un joueur tombe sous la
  mise minimale, sans pari ouvert (déjà le cas : `refill_ok`).

### Le découpage d'une saison en 4 semaines

| Semaine | Jours | Dates (saison 1) | Contenu | Calcul (au plus tard) |
|---|---|---|---|---|
| 1 | 1-7 | ven 04/12 → jeu 10/12 | journées 1 à 7 (84 matchs) | mer 02/12 |
| 2 | 8-14 | ven 11/12 → jeu 17/12 | journées 8 à 14 (84 matchs), classement cumulé de la saison | mer 09/12 |
| 3 | 15-21 | ven 18/12 → jeu 24/12 | journées 15 à 17 (36 matchs), pause (jours 18-20), quarts 1 et 4 (jour 21) | mer 16/12 |
| 4 | 22-28 | ven 25/12 → jeu 31/12 | quarts 2 et 3, demi-finales, Grande Finale (dim 27/12), hors-saison : draft, retraites, bilan | mer 23/12 |

### Ce qu'il faut pour chaque échéance

- **Pour le 04/12 (semaine 1)** : le calendrier (S-1) ; le notebook qui calcule une semaine commençant un vendredi, 12 matchs
  par jour aux nouvelles heures, sans playoffs (S-2) ; le générateur et `semaine.yml` qui produisent la semaine suivante
  le mercredi (secours le jeudi) ; le serveur et le site qui acceptent une semaine sans demi-finale ni finale, et
  l'ouvrent le vendredi 00:00 en fermant la semaine 10.
- ✅ **Pour le 04/12** : S-1 et S-2 (PR #186, fusionnée le 30/11 ; README section 137).
- **Pour le 11/12 (semaine 2)** : ✅ S-3 (README section 138) ; le classement cumulé de la saison (notebook, serveur, site), « Season 1 · Week 2 ».
- **Pour le 18/12 (semaine 3)** : la pause, les têtes de série à 8 et les quarts de finale. Site prêt (S-4, README section 139 : calendrier par journée, pause, « Playoff picture », tableau à 8) ; reste le notebook (pause, têtes de série, quarts) et le serveur (`teams_known` des quarts et demi-finales).
- **Pour le 25/12 (semaine 4)** : demi-finales, Grande Finale, hors-saison (draft, retraites, bilan), la saison 2 qui
  démarre le vendredi 01/01/2027.

## 7 ter. Une saison vivante : S-5 (décidé par Guillaume, 01/12/2026)

L'idée : après chaque fin de semaine, des retraites, des drafts et des votes qui s'intègrent à la saison et en changent
légèrement la dynamique. Le moteur fait déjà vieillir les joueurs d'un an toutes les 4 semaines (`developpement.
SEMAINES_PAR_AN = 4`) : une saison de 28 jours = une année de carrière. Déjà en place (calcul B) : forme,
développement et blessures reportés ; retraites annoncées et draft des supporters (3 profils) ; un levier de jeu voté par
semaine ; effet le vendredi suivant. Mais seulement 0 ou 1 retraite par semaine dans la ligue, et une draft ouverte
11 h 30 (mardi 12:00 → 23:30).

- **S-5a — le cycle des semaines 1→2 et 2→3** (avant le 08/12, première fenêtre de draft ; fait, README section 140 — le vote des supporters était déjà ouvert toute la semaine, seule la draft passe au dimanche 12:00) :
  - **2 à 4 titulaires à la retraite par semaine** dans la ligue (âge et déclin), le garde-fou d'équilibre (± 0,15 de
    force) restant en place ;
  - **annonces visibles dès le vendredi ; draft et vote du dimanche 12:00 au mardi 23:30** ;
  - **le bilan de la semaine visible le vendredi** (retraites, recrues, choix des supporters) dans News et sur la fiche
    de la franchise.
- **Semaine 3** (avant le 16/12, bloquant) : pause, têtes de série, quarts (notebook et serveur). Fait le 01/12 avec S-5b (README section 142).
- **S-5b — playoffs et hors-saison** (fait le 01/12, README section 142 ; draft d'été : « recrue au banc », décision du 01/12) :
  - **effectifs gelés pendant les playoffs** (aucune retraite de la semaine 3 à la finale) ; le vote de la semaine 3→4
    devient un vote de plan de jeu des playoffs, pour les 8 qualifiés ;
  - **hors-saison** (jours 25-28) : grande vague de **8 à 12 retraites** révélée après la finale ; **draft de la nouvelle
    saison : un choix par franchise, les moins bonnes équipes d'abord** (meilleur prospect) ; vote de l'identité de jeu
    de la saison suivante ; bilan de saison (champion, meilleurs joueurs, retraités célèbres). Vote jusqu'au mardi 23:30
    du hors-saison, calcul le mercredi, saison 2 le vendredi.
- **S-5c — le reste** : **paris de saison** (faits le 01/12, README section 141, ouverts dès que fusionnés) ; Week in review, badges de saison, vidéo de fin de saison, test navigateur : faits le 01/12 (README section 143) (champion, vainqueurs de division, tête de série n° 1 ; ouverts semaines 1 à
  3, réglés à la finale ; saison 2 si on manque le début de la saison 1) ; « Week in review » en fin de chaque semaine et
  rétrospective au hors-saison ; badges de saison ; vidéo de fin de saison ; tests navigateur recalés.

- **S-6 — la bascule** (02/12/2026, README section 144) : calculs du samedi et du dimanche retirés (« ils ne servent plus
  à rien », Guillaume) — mercredi, secours le jeudi ; bandeau « One season, 28 days » sur Live (de la publication de la
  semaine 1 à sa fin) ; article « New season » dans News à l'ouverture de la semaine 1 de chaque saison ; textes du site
  (« a full season every 28 days »). `semaine.yml` garde son nom : la semaine reste l'unité de calcul (calcul B).
  **S-6b (fait, 02/12)** : History par saison de 28 jours (README section 145) ; la semaine 10 y est « arrêtée ».
  **Reste** : S-7 (évolution jour par jour), découpé au § 7 quater.

## 7 quater. S-7 : l'évolution jour par jour (décidé par Guillaume, 03/12/2026)

Ce qui évoluait déjà pendant une semaine : un blessé « de semaines » ne rejoue pas les matchs suivants (décision du
23/10), classement et futures après chaque journée. Ce qui restait figé : forme et notes, énergie (chaque match
repartait de joueurs frais alors qu'une équipe joue 17 jours d'affilée), cotes.

- **Cotes figées** pour la semaine (calculées le mercredi, paris ouverts dès la publication) : seul le jeu évolue au fil
  des journées, comme pour les blessures aujourd'hui.
- **Découpage** (une PR par étape, chacune derrière un interrupteur `GC_S7_*`, éteint jusqu'à l'activation ;
  activation proposée au début de la saison 2, vendredi 01/01/2027, calcul du mercredi 30/12) :
  - **S-7a** — la brique : l'état des joueurs d'une journée à l'autre (`moteur/journees.py`), branchée avant et après
    chaque journée de `run_week28` et reportée d'une semaine à l'autre (`day_state_next_week`) ; sans nouvelle règle :
    matchs identiques (contrôlé) ; durée de chaque journée mesurée (`day_state.seconds_per_day`).
  - **S-7b** — la fatigue d'une journée à l'autre (`GC_S7_FATIGUE`) : énergie de départ selon la charge récente,
    récupération chaque nuit, vrai repos aux jours 18-20 ; rotation et risque de blessure qui suivent ; calibrage
    (équilibre 40-60 %, blessures comme aujourd'hui). **Fait (03/12/2026)** : énergie de départ = 100 − (effort des
    3 derniers jours × coût du poste au-delà de 200, × 0,05) − (jours d'affilée au-delà de 4, 1 point par jour, au plus
    6), au plus 22 en moins ; cotes calculées sans la fatigue. Semaine du 11/12 recalculée : blessures 0,37 par match
    (0,36 sans), domicile 43 % (41 %), points 53,6 (52,0) ; au 7e jour, DT 85,5 en moyenne (plancher 78), EDGE 88,
    OL 92-96, QB 98,5. README, section 147.
  - **S-7c** — la forme au jour le jour (`GC_S7_FORME`) : petit ajustement après chaque journée ; l'anti-inflation reste
    hebdomadaire. **Fait (04/12/2026)** : forme du jour = 0,6 point par écart-type de performance des 3 dernières
    journées × la participation, ± 1 au plus, en plus de la forme de la semaine ; recentrée à zéro par groupe de la
    ligue, moyenne d'une équipe à ± 0,1, × 0,6 par jour sans match ; cotes calculées sans elle. Semaine du 11/12
    recalculée : cotes identiques, points 52,2 (52,0), blessures 0,37 (0,36) ; au 14e jour, 852 joueurs avec une forme
    du jour, 248 à ± 0,5 ou plus. README, section 148.
  - **S-7d** — cotes : rien (cotes figées).
  - **S-7e** — le site : blessés par journée, flèches de forme, fraîcheur des titulaires, une ligne dans News.
    **Fait (05/12/2026)** : `day_state.days` (énergie de départ, forme du jour) révélé au premier coup d'envoi de chaque
    journée ; page d'équipe « Freshness & form », fiche joueur « Today », article « Freshness watch », blessés de la
    semaine par journée. Captures validées le 05/12. README, section 149.
  - **S-7f** — contrôle d'une saison entière hors ligne (équilibre, blessures, séries, durée du calcul sur GitHub). **Fait (07/12/2026)** : fin de la saison 1 et semaine 1 de la saison 2 calculées sans et avec S-7. Trois
    défauts corrigés : limite par cellule du calcul portée à 2 h (la semaine du 25/12 frôlait 60 min sur GitHub et
    n'aurait pas été produite le 23/12), recrues sans nom déjà porté (la semaine du 01/01 s'arrêtait au contrôle des
    rosters), fatigue qui suit le calendrier après la pause (quarts du jour 22). Avec S-7, jours 8-17 : blessures 0,47
    (0,44 sans), points 53,4 (51,8), domicile 46 % (45 %), écart entre équipes un peu resserré ; au jour 17, DT 83,
    plancher 78 tenu. Rien ne s'oppose à l'activation au 01/01/2027. README, section 150.
  - **Activation** (décidée le 07/12/2026) : `GC_S7_FATIGUE` et `GC_S7_FORME` à `2027-01-01` dans `semaine.yml` ;
    première semaine avec S-7 : celle du 01/01/2027 (calcul du 30/12). README, section 151.

## 7. Points à décider (Guillaume)

1. **La date de la première saison.** La feuille dit vendredi 04/12/2026 : c'est dans 4 jours, pendant la semaine 10 et
   l'examen AdSense. Proposition : vendredi **08/01/2027** (première saison du 8 janvier au 4 février), en gardant les
   semaines actuelles jusque-là.
2. **Le calcul** : A (tout d'avance), B (par semaine) ou C (chaque jour) — § 4. Proposition : A, puis B.
3. **Le portefeuille et le classement des parieurs** : 1 000 $ par saison de 28 jours, ou par semaine calendaire dans la
   saison (report et recharge comme aujourd'hui) ? Proposition : par semaine calendaire, pour garder un rendez-vous
   hebdomadaire et les badges tels quels.
4. **Le vote des supporters et la draft** : la draft dans le hors-saison (jours 25-28), le vote une fois par saison (si A)
   ou chaque semaine (si B).
5. **Domicile / extérieur à 8-9 pour tout le monde** au lieu de 7-10 (la feuille) : oui ?
6. **Les playoffs** : 8 qualifiés classés de 1 à 8 toutes conférences confondues (la feuille), ou un tableau par conférence
   (4 par conférence, la finale entre les deux conférences, comme le Super Bowl) ?
7. **Les créneaux** : 10 matchs de 11:00 à 20:00 puis 21:00 et 02:00 (la feuille) — le match de 02:00 en direct chaque nuit
   est-il voulu tous les jours, pauses et playoffs compris ?
