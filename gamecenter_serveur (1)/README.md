# GameCenter — serveur de direct

> **Feuille de route du projet** : `programme/Feuille_de_route.md` à la racine du dépôt (mise à jour le 04/10/2026 —
> étape en cours : ENGINE INTELLIGENCE, blocs A → E ; blocs A, B et C allumés dans le notebook V24, prochain : bloc D).

La page servie est `gamecenter_source.html` au **design officiel « Glass éditorial »** (clair par défaut, sombre
selon l'appareil ou au choix). Le serveur garde les semaines produites par le moteur et n'envoie au public
**que ce qui s'est déjà passé** : les résultats, les scores et les affiches des playoffs ne peuvent pas fuiter.

---

## Mettre le site en ligne — version gratuite (GitHub calcule, Railway affiche)

Le calcul d'une semaine demande ≈ 3 Go de mémoire pendant ~16 min : trop pour une offre gratuite.
On le confie donc à **GitHub Actions** (gratuit : 2 000 min/mois pour un dépôt privé, il en faut ~70),
et **Railway** ne fait que servir le site (≈ 110 Mo de mémoire) : l'essai Railway (5 $ offerts, 30 jours) suffit.
Après l'essai : forfait Hobby à 5 $/mois, sans rien changer d'autre.

### 1. Préparer le dossier

Rien à faire si tu as `gamecenter_serveur.zip` : dézippe-le, c'est le dossier à envoyer.
(Pour le refaire soi-même : `pip install -r requirements.txt -r requirements-semaine.txt` puis `python3 assembler.py`.)

### 2. Dépôt GitHub privé

1. github.com → **New repository** → nom `gamecenter` → **Private** (obligatoire : les fichiers contiennent les
   résultats des matchs à venir) → *Create repository*.
2. Sur la page du dépôt vide : **uploading an existing file** → glisse **tout le contenu** du dossier dézippé,
   **y compris le dossier caché `.github`** → *Commit changes*.
   - Mac : dans le Finder, `Cmd + Maj + .` affiche les fichiers cachés ; puis `Cmd + A` et glisser.
   - Windows : le dossier `.github` est visible normalement.
3. Contrôle : onglet **Actions** du dépôt → le calcul « Semaine suivante » doit apparaître.
   S'il n'y est pas : *Add file → Create new file*, nom `.github/workflows/semaine.yml`, coller le contenu
   donné en annexe ci-dessous, *Commit*.

### 3. Railway

1. railway.com → *Login* avec GitHub → l'essai démarre (une carte peut être demandée ; rien n'est prélevé pendant l'essai).
2. **New Project → Deploy from GitHub repo** → `gamecenter` (autoriser Railway à lire ce dépôt). Il trouve le `Dockerfile`.
3. **Disque** : clic droit sur le service → **Attach volume** → chemin **`/data`**.
4. **Variables** : `GC_ADMIN_KEY` = une longue phrase secrète (20 caractères ou plus) ; `TZ` = `Europe/Brussels`.
5. **Adresse** : *Settings → Networking → Generate Domain*.

### 4. Vérifier

| Ouvrir | Attendu |
|---|---|
| `https://<adresse>/api/health` | `"ok": true`, `"weeks": ["2026-10-05"]` |
| `https://<adresse>/` | le Game Center (design Glass) |
| un pari d'avant-match, puis *My bets* | le pari, solde 990 $ ; *Leaderboard* te montre |
| le site sur le téléphone en 4G | même chose |
| GitHub → *Actions* → *Semaine suivante* → **Run workflow** | ✅ vert en ~1 min, « Rien à faire » (la semaine suivante n'est produite qu'à partir du samedi) |

### 5. Les semaines suivantes (automatique)

Chaque **samedi vers 3 h** (Bruxelles), GitHub exécute le notebook et produit la semaine suivante (≈ 45 min),
en reprenant les staffs ajustés de la semaine jouée. Il l'ajoute au dépôt ; Railway voit la mise à jour et
redémarre le site (≈ 1 min, en pleine nuit, aucun match en cours). Le dimanche à la même heure, un second
passage rattrape un échec éventuel (sinon il ne fait rien). Le lundi 00 h, le site passe à la nouvelle semaine.
En cas d'échec, une issue « calcul-semaine » est ouverte dans le dépôt (section 37).

Contrôle du samedi matin : `/api/health` liste deux semaines ; le dépôt a un commit « Nouvelle semaine … ».

**Changer de moteur** : remplacer `NFL_Sim_GameCenter.ipynb` dans le dépôt (*Add file → Upload files*, même nom).
Les semaines suivantes utiliseront le nouveau notebook. Nouveau design : remplacer `gamecenter_source.html`.

### 6. À surveiller

- **Coûts** : Railway → *Usage* (l'essai affiche ce qu'il reste). Avant la fin des 30 jours : passer en Hobby
  (5 $/mois), sinon le site s'arrête (les données du disque sont conservées un temps). GitHub : *Settings → Billing*
  → minutes Actions utilisées (~70 sur 2 000).
- **Sauvegardes** : les semaines sont déjà archivées dans GitHub. Pour les paris, une fois par semaine :
  `https://<adresse>/api/backup?key=<GC_ADMIN_KEY>` → un .zip à garder (`&only=db` : la base seule, sans les semaines
  déjà dans le dépôt). La clé est comparée sans les espaces, retours
  à la ligne et guillemets qui l'entourent (une valeur collée dans Railway en garde parfois) ; en cas de refus, le
  message dit si `GC_ADMIN_KEY` manque sur le serveur (ou fait moins de 16 caractères) ou si la clé reçue diffère
  (avec le nombre de caractères reçus, rien sur la clé attendue). Même règle pour toutes les fonctions d'administration.
- **Sécurité** : dépôt privé ; ne jamais publier `GC_ADMIN_KEY` ; pas de vrais comptes ; pas de limite de requêtes
  (à ajouter avant une grosse audience) ; argent fictif uniquement (de l'argent réel demanderait une licence de la
  Commission des jeux de hasard).

### 7. Comptes joueurs (depuis le 03/10/2026)

- **Facultatifs** : on parie en invité comme avant (clé gardée dans le navigateur). *Settings → Account* :
  **Create account** (pseudo 3-24 caractères + mot de passe de 8 caractères ou plus) pose le compte sur la clé
  du navigateur — les paris déjà faits suivent. **Sign in** sur un autre appareil redonne le même portefeuille
  (les paris faits en invité sur cet appareil passent sur le compte pour chaque semaine où le compte n'a encore rien joué).
- Mots de passe hachés (scrypt) ; 8 erreurs sur un pseudo (ou 30 depuis une même adresse) en 15 min → pause de 15 min.
  Changer de mot de passe déconnecte les autres appareils.
- **Mot de passe oublié** (pas d'e-mail) : toi seul peux le réinitialiser, avec `GC_ADMIN_KEY` :
  ```
  curl -X POST https://gridironsim.up.railway.app/api/admin/password \
       -H 'Content-Type: application/json' \
       -d '{"key":"<GC_ADMIN_KEY>","pseudo":"Pseudo du joueur","password":"nouveau-mot-de-passe"}'
  ```
- **Classement de la saison** (*My bets → Leaderboard → Season*) : comptes seulement, somme des gains nets de chaque
  semaine (retour − mise des paris réglés ; un pari compte quand il est réglé). Toutes les semaines du serveur comptent ;
  pour repartir d'une date : variable Railway `GC_SEASON_START=2026-10-05` (par exemple).

### 8. Paris plus riches (depuis le 03/10/2026)

- **Combinés** : 2 à 6 sélections, une par match, pas de futures, une seule mise (bulletin → *Combo*). Perdu dès qu'une
  sélection perd ; gagné au produit des cotes des sélections gagnées (une sélection remboursée compte 1).
- **Cash-out** (*Open bets* ou *My bets*, deux clics) : valeur juste − 5 % = mise × Π (cote prise ÷ cote du moment) × 0,95
  (sélection déjà gagnée : sa cote). Indisponible si la ligne d'un spread / total a bougé, ou sur un future pendant les matchs.
  Le serveur recalcule ; si la valeur a bougé, il renvoie la nouvelle et la page redemande confirmation. `POST /api/cashout`.
- **Historique** : *My bets* → onglets de semaine (semaines où le joueur a parié). `GET /api/history?token=…[&week=…]`.

### 9. Playbooks des franchises et recherche (depuis le 03/10/2026)

- **Notebook V19** (`NFL_Sim_GameCenter.ipynb`) : cellule 12.2 bis — 45 plays, 8 formations (TRIPS, ACE, JUMBO en plus),
  un playbook par franchise, feuille d'appel selon la situation, anti-répétition, COVER_3 et formations défensives selon la distance.
  Les semaines produites à partir du 12/10 l'utilisent ; celles du 28/09 et du 05/10 restent telles quelles.
- **Notebook V20** : cellule 12.2 ter — playbook « Roman 2014 » (49ers) : 92 plays, 11 formations (BUNCH, HEAVY, PONY en plus),
  Stick, Curl/Chuck, Champ, Dagger, Sail, Mesh, Boot/Naked, Pop, Trap, Read option, Z-Sweep, répartis selon l'identité de chaque franchise.
  La **semaine du 05/10 a été re-produite avec V20** le 03/10 (numéro 2, staffs repris du 28/09 ; aucun pari n'existait sur elle).
- **Recherche** (barre du haut, touche `/`) : équipes, joueurs, coordinateurs, matchs, pages ; ↑ ↓ Entrée, Échap.

### 10. Coordinateurs adaptatifs en direct (notebook V21, depuis le 03/10/2026)

- **Notebook V21** (`NFL_Sim_GameCenter.ipynb`) : cellule 12.2 quater — les coordinateurs s'ajustent pendant le match
  (concept ou formation mis de côté après des échecs répétés, retour à ce qui marche, hurry-up quand on est mené tard,
  course pour tuer l'horloge quand on mène, défense qui change de couverture / blitz face à ce qui fait mal), chacun
  selon son identité (CTX très adaptatif, AEG prudent et lent, VEC agressif qui force, MNL têtu sur la course mais
  hurry-up s'il est mené tard). Pertes de balle ≈ 3,6 par match (5,4 avant), Q2 / Q4 commencent à 180 s.
  Cotes en direct recalibrées (13.1 / 13.4). Utilisé à partir de la semaine du 12/10 (calcul du samedi 10/10).
- **Site** : chaque ajustement est une ligne en italique du play-by-play (« Goes hurry-up », « Shelves the Dagger »,
  « Defense rolls to deep shells »…) et le commentateur le dit au snap (`play.adjust` du GameFeed). Les semaines
  produites avant V21 n'en ont pas : rien ne change pour elles.

### 11. Audio System (V0.1, depuis le 03/10/2026)

- **Architecture** : moteur (GameFeed) → page (rejoue, écrit les phrases) → `AudioEventMapper` (événements + contexte,
  point de vue HOME = le stade) → `AudioManager` → `AudioMixer` (MASTER · COMMENTARY · CROWD · SFX · MUSIC) → Web Audio.
  Modules dans `static/audio/`, assemblés et versionnés par le serveur (`/static/audio/gc-audio.js?v=…`, cache 1 an).
- **V0.1 = même son qu'avant** : sons procéduraux et voix du navigateur déplacés tels quels (parité vérifiée sur les
  10 476 actions des semaines : 46 461 décisions identiques). Nouveau : *Settings → Sound → Mixer* (niveau par catégorie,
  muet pour la voix et la musique), enregistré dans le navigateur.
- **Retour arrière immédiat** : ajouter `?audio=legacy` à l'adresse (ou si `gc-audio.js` ne se charge pas) → l'ancien code.
- **Fichiers sons** : `audio/manifest.json` + `audio/{commentary,crowd,sfx,music}/` (vides en V0.1). Ils seront pré-générés
  hors ligne (ElevenLabs) : **aucun appel ElevenLabs pendant un match, aucune clé sur Railway ni dans le navigateur**
  (clé seulement dans un `.env` local, ignoré par Git, ou un secret GitHub).
- **Tests** : `node outils/audio/test_mapper_v01.js` (sans navigateur) ;
  `GC_TEST_HOOK=1 GC_AUDIO_DIR=<dossier vide> uvicorn serveur:app --port 8103` puis
  `node outils/audio/test_parite_v01.js data/weeks 8103` (Playwright). Sans sons enregistrés : avec les packs foule /
  effets (V0.3), l'Audio System s'écarte de l'ancien code, comme prévu. Tous les tests navigateur : section 38.

### 12. Commentaire enregistré (Audio System V0.2)

- **Principe** : le commentateur dit des appels génériques enregistrés (163 phrases en anglais, sans nom de joueur :
  `outils/audio/catalogue/commentary.json`) ; les sous-titres gardent la phrase complète (noms, yards, score).
  Ton choisi selon l'importance du moment (calme / excité / énorme : un TD ordinaire n'est pas un TD décisif à 0:30),
  variante choisie de façon contrôlée (même prise pour tous les spectateurs, jamais deux fois de suite).
  Prise absente ou trop lente (> 350 ms) → la voix de l'appareil dit la phrase complète. *Settings → Sound → Commentator voice*
  permet de garder la voix de l'appareil. iOS : le son passe même en mode silencieux quand Safari le permet.
- **Tant qu'aucune prise n'est générée, rien ne change** (le site garde la voix de l'appareil).
- **Générer les prises — tout depuis le navigateur, rien à installer** (GitHub calcule, comme pour les semaines) :
  1. Une seule fois, GitHub → dépôt → *Settings → Secrets and variables → Actions* :
     - onglet *Secrets* → *New repository secret* : nom `ELEVENLABS_API_KEY`, valeur = la clé ElevenLabs
       (chiffrée par GitHub, jamais affichée ni commitée, jamais sur Railway) ;
     - onglet *Variables* → *New repository variable* : nom `ELEVENLABS_VOICE_ID`, valeur = l'ID de la voix.
  2. *Actions → Commentaire audio → Run workflow* (mode `essai` d'abord si tu veux voir ce qui sera généré, ≈ 4 600 caractères).
     Mode `generer` : ≈ 3-5 min, les prises sont ajoutées au dépôt, Railway met le site à jour tout seul.
  3. Écouter sur `https://<site>/audio/ecoute` (téléphone ou ordinateur). Cocher les prises ratées, copier la liste,
     relancer le workflow avec le champ *Prises à refaire* : seules celles-là sont refaites.
  4. Changer de voix ou de réglages (`outils/audio/catalogue/voix.json`) → le prochain passage refait les prises concernées.
- **Tests** : `node outils/audio/test_commentaire_v02.js data/weeks 8104` avec des bips de test
  (`generer_audio.py --placeholder --audio-dir /tmp/gc-audio` et `GC_AUDIO_DIR=/tmp/gc-audio` pour le serveur).

### 13. Foule et effets enregistrés (Audio System V0.3)

- **Foule** (`outils/audio/catalogue/stade.json`, ElevenLabs Sound Effects) : fond de stade en boucle (enchaîné en fondu,
  sans couture audible), fond d'anticipation sur 3e / 4e down, zone rouge à domicile et fin de match serrée ; réactions
  (petite / moyenne / énorme acclamation, huées, déception, TD, interception, victoire). **Point de vue HOME** : un TD
  à domicile fait exploser le stade, un TD des visiteurs est hué ; taille selon l'importance du moment (un premier
  down = applaudissements polis, une course ordinaire = rien). 2 réactions au plus à la fois.
- **Effets** : snap, plaquage, impact, réception, ballon au sol, sifflet (long en fin de quart-temps), coup de pied,
  field goal, ballon perdu, changement de possession, corne de stade. Variation légère de hauteur et de niveau,
  6 effets au plus à la fois, réglages de niveau dans le catalogue (`gain`). Ambiance broadcast, pas d'arcade.
- **Secours** : tout son enregistré absent ou pas encore décodé → le son synthétisé d'avant. Sans pack « stade », rien ne change.
- **Générer** : GitHub → *Actions → Commentaire audio → Run workflow*, catégorie `stade` (42 sons, ≈ 2 min de son au
  total ; mode `essai` d'abord). Les prises de commentaire existantes ne sont pas refaites. Écoute : `/audio/ecoute`.
- **Tests** : `node outils/audio/test_stade_v03.js data/weeks 8106` (sons de test : `generer_audio.py --placeholder --cat stade`).

### 14. Musique et réglage de la foule (Audio System V0.4)

- **Musique originale, libre de droits** : 8 pièces composées par `outils/audio/composer_musique.py` (synthèse pure, aucun
  échantillon ni morceau existant → domaine public, CC0), ré mineur, 120 BPM, habillage sportif TV :
  boucles *pregame, gameplay, close_game, red_zone, final_drive, overtime* (16 s, bouclage parfait) et jingles *victory, defeat*.
  1,6 Mo au total, déjà dans `audio/music/`. Pour remplacer une pièce par un autre morceau libre de droits : même `state` dans le manifeste.
- **États** (décidés à chaque action du match à l'antenne) : avant le match et à la mi-temps → pregame ; prolongation → overtime ;
  fin de Q4 serrée → final_drive si l'attaque est menée, close_game sinon ; zone rouge → red_zone ; serré en 2e mi-temps →
  close_game ; sinon gameplay ; coup de sifflet final → jingle victory / defeat (point de vue HOME), puis silence.
  Fondus à puissance constante de 3 s ; la tension monte tout de suite mais ne redescend qu'après 20 s (pas de va-et-vient) ;
  jamais plus de 2 pièces à la fois. Musique sous la voix et la foule, baissée quand le commentateur parle ;
  coupée sur les connexions « économie de données ». *Settings → Sound → Mixer → Music* (niveau, muet).
  Niveau mesuré en replay (04/10) : musique ≈ −25 dB, au-dessus du fond de foule (−28), sous la voix ; pièces « m3 » enrichies
  en médiums pour rester audibles sur un haut-parleur de tablette ou de téléphone.
- **Foule plus présente** (mesures : fonds −28 LUFS, réactions −23 LUFS, voix ≈ −17 LUFS) : les réactions ne sont plus
  baissées sous la voix (comme à la télé, la clameur monte sous l'appel), +6 à 7 dB sur fonds et réactions, baisse sous la
  voix allégée ; limiteur de sécurité sur la sortie (jamais de saturation). Aucun son régénéré.
- **Tests** : `node outils/audio/test_musique_v04.js 8108`.

### 15. ENGINE INTELLIGENCE — bloc A (notebook V22.1, 04/10/2026, allumé)

- **Modules Python du dépôt** : `moteur/` (voir `moteur/README.md`) — progression du playbook (primaire, secondaire,
  tertiaire, checkdown), `DefensiveReactionEngine` (état post-snap : couverture homme / zone Cover 0-4, rushers,
  receveur libre / serré / couvert / double, temps avant la pression), `QBDecisionEngine` (lecture dans l'ordre ->
  cible réelle, throwaway, scramble ou sack), résolution **ajustée** (les probabilités du tirage historique sont
  modulées par la décision, puis normalisées pour garder les moyennes de V21). Flux aléatoire dédié par action.
- **Notebook V22.1** : cellule 12.2 quinquies, interrupteur `DECISIONS_ENABLED` **allumé par défaut** ; `GC_DECISIONS=0`
  le coupe (moteur de V21). `generer_semaine.py` indique au notebook où est `moteur/` (`GC_MOTEUR_DIR`) : s'il manque,
  le calcul s'arrête (jamais de semaine V21 en silence). Colab sans le dossier : décisions coupées, avec un message ;
  cloner le dépôt avant d'exécuter (en-tête de 12.2 quinquies).
- **Corrections de V22.1** : 13.2 contrôle les cotes réellement publiées (300 simulations) avec une tolérance de biais
  statistique (2,5 écarts-types, au moins 3 %) ; le porteur n'est plus jamais arrêté derrière son en-but (le moteur
  n'avait pas de safety : arrêt sur la ligne des 1 — règle du safety ajoutée en V23, section 16) ; le cache des cotes distingue décisions allumées / coupées.
- **Rapport de calibration** (1 008 matchs, mêmes graines que 12.3) : `python3 outils/moteur/rapport_calibration.py`
  (`--decisions off --sortie ref.json`, puis `--decisions on --reference ref.json` -> verdict, code 1 hors tolérance) ;
  `outils/moteur/calibrer_bloc_a.py` recalcule les facteurs de normalisation.
- **GameFeed** (additif) : `play.decision` = `{action, intended, target, read, reads, status, pressure, forced,
  throw_time, time_to_pressure, coverage, family, rushers, blitz}` ; `call.route` = route de la **cible réelle** ;
  texte « Pass thrown away », « X scramble, +7 ». **Site** : la route animée suit le receveur choisi ; « · off his
  first read » dans le play-by-play quand le QB a lancé au-delà de sa première lecture. Rien ne change pour les
  semaines produites avant (sans `play.decision`).
- **Exhibition** (retirée le 28/10/2026, section 78) : `outils/exhibition/simuler_exhibition.py` jouait avec les décisions (`--sans-decisions` : moteur V21).
  Depuis V25 : CTX @ VEC (`exh-v25-ctx-vec`, remplace MNL @ VEC V24), choisi parmi 40 candidats pour ses plans de
  jeu et ses ajustements du bloc D (quick game et protection contre le blitz, bascule hors du double, brackets et leurs
  rotations), avec les duels receveur / défenseur et les décisions du QB ; `--remplace <id>` retire l'ancienne exhibition.
- **Tests** : `python3 -m unittest discover -s moteur/tests -t .` (quelques secondes) — lancés par GitHub avant chaque
  calcul du samedi et par le workflow « Contrôle des PR » sur chaque PR (section 38).

### 16. Safety et ENGINE INTELLIGENCE — bloc B (notebook V23, 04/10/2026, allumés)

- **Safety** (règle NFL) : porteur, receveur ou QB sacké arrêté dans son propre en-but -> **2 points pour la défense**,
  puis free kick de l'équipe qui a concédé depuis sa ligne des 20 (distance tirée dans un flux dédié : le hasard du
  moteur n'est pas consommé) ; en prolongation, un safety termine le match. Fumble perdu dans son en-but : ballon sur
  la ligne des 1 (comme V22.1). ≈ 9-11 % des matchs en ont un (NFL ≈ 7 %). Interrupteur `SAFETY_ENABLED` (11.6).
  GameFeed : `result: "safety"`, `possession_change: "safety"`, `safety_via` (`run` / `complete` / `sack` : ce que le
  site anime), `highlight: "SAFETY"` ; le coup de pied suivant est un `kickoff` au texte « Free kick, N yds ».
  `audit_moteur.py` vérifie que le safety donne exactement 2 points à la défense.
- **Bloc B — intelligence du QB, poche et pression** (cellule 12.2 sexies, modules `moteur/intelligence_qb.py` et
  `moteur/decision_qb.py`, voir `moteur/README.md`) : 8 attributs (awareness, processing, coverage reading, decision
  making, pocket awareness, pressure response, anticipation, aggressiveness), dérivés des notes du QB et de l'identité
  de sa franchise, **hors OVR** (notes d'unité et cotes d'avant-match inchangées). Chrono de poche, statut **perçu**
  (erreurs de lecture), style, fin de poche : sacks et interceptions deviennent en partie la conséquence de mauvaises
  décisions. Interrupteur `QB_IQ_ENABLED` (allumé ; `GC_BLOC_B=0` : décisions du bloc A). Exhibition : `--sans-bloc-b`.
- **GameFeed** (additif) : `play.decision.{bloc, qb, perceived, misread, hurried, pocket_time}` ; `roster[].qb_iq` pour
  le QB. **Site** : scramble animé (le QB recule, la poche se referme, il s'échappe), « · under pressure » dans le
  play-by-play, stats d'équipe « Avg. time to throw », « Pressured dropbacks », « QB scrambles », fiche du QB avec
  ses 8 attributs, safety (puce, éclair, play-by-play, stats, commentaire écrit, foule et effets).
- **Commentaire enregistré** : cue `SAFETY` (4 prises dans `outils/audio/catalogue/commentary.json`) — à générer avec
  le workflow « Commentaire audio » (mode `generer`, `seulement` = `SAFETY`) ; d'ici là, sous-titre et voix de
  l'appareil.
- **Rapport de calibration** : charge jusqu'à 12.2 sexies ; `--bloc-b off` pour les décisions du bloc A ; mesure aussi
  les safeties et, bloc B, les erreurs de lecture et les stats par QB. `calibrer_bloc_a.py --bloc B` recalcule
  `CALIBRATION_B`.

### 17. ENGINE INTELLIGENCE — bloc C : intelligence des joueurs (notebook V24, 04/10/2026, allumé)

- **Receveurs et défenseurs** (cellule 12.2 septies, module `moteur/intelligence_joueurs.py`, voir `moteur/README.md`) :
  6 attributs de receveur (route IQ, release, separation, reconnaissance zone / homme, catch in traffic, contested
  catch) et 7 de défenseur (play recognition, zone IQ, man IQ, awareness, reaction, discipline, pursuit), dérivés des
  notes du roster et de l'identité de la franchise, **hors OVR** (notes d'unité et cotes d'avant-match inchangées).
  Ce qui pèse, c'est le **profil** (l'écart d'un attribut au niveau des notes du joueur, déjà dans le duel du bloc A).
- **Abstraction statistique** : chaque receveur fait face au défenseur **responsable** (homme : son vis-à-vis ; zone :
  un défenseur de la tranche attaquée). Les attributs déplacent sa séparation avant la lecture du QB (release, cassure,
  lecture de la couverture, soupape, screen), l'écart entre la route dessinée et la route courue est tiré selon le
  route IQ, et un défenseur peu discipliné laisse parfois un receveur seul (**coverage bust**, surtout sur play action
  et double move). Puis la **réception** : libre (open), serrée (catch in traffic), couverte ou doublée (contested
  catch ; un défenseur attentif intercepte plus) et les **yards après la réception** (separation contre pursuit). Le
  défenseur responsable est crédité de l'interception et de la passe défendue sur un ballon disputé. Flux aléatoire à
  part. Interrupteur `PLAYER_IQ_ENABLED` (allumé ; `GC_BLOC_C=0` : moteur V23). Exhibition : `--sans-bloc-c`.
- **GameFeed** (additif) : `play.decision.{reception, coverer, bust, busts}` ; `roster[].player_iq` (WR, TE, RB, CB,
  S, LB). **Site** : sur le terrain, le défenseur responsable colle le receveur sur un ballon disputé et personne
  n'est près de la réception sur un coverage bust ; play-by-play « · contested catch », « · caught in traffic »,
  « · X in coverage », « · coverage bust (X) » ; stats d'équipe « Contested catches » et « Coverage busts allowed » ;
  fiche joueur « Receiver intelligence » / « Coverage intelligence » ; commentaire écrit (« Broken up by X! »,
  « Coverage bust! … », contested catch). Le commentaire enregistré n'a pas de nouvelle prise (appels génériques).
- **Rapport de calibration** : charge jusqu'à 12.2 septies ; `--bloc-c off` pour le moteur V23 ; mesure aussi les
  réceptions par type et les coverage busts. `calibrer_bloc_a.py --bloc C` recalcule `CALIBRATION_C`.

### 18. ENGINE INTELLIGENCE — bloc D : adaptation en match et plan de jeu (notebook V25, 05/10/2026, allumé)

- **Plan de jeu par adversaire** (cellule 12.2 octies, module `moteur/plan_de_jeu.py`, voir `moteur/README.md`) : avant
  le match, chaque coordinateur fait le scouting de l'adversaire, sans hasard — fréquence de blitz -> part du jeu
  rapide (quick game, screens, draws) ; couvertures préférées -> concepts contre l'homme (mesh, croisements, slants) ou
  contre la zone (curl, stick, dagger, sail, champ) ; duels en homme -> **cible favorite** (meilleur mismatch, lue en
  premier une fois sur trois) ; receveurs contre safeties -> passes profondes ; notes d'unité -> léger déplacement
  course / passe. En défense : la menace principale de l'attaque adverse est brackétée plus souvent.
- **Mémoire de tendances et ajustements** (prolonge V21, section 10) : chaque camp retient ce qu'il a vu (cibles du QB,
  blitz sur 3e essai, pression, doubles, jeu rapide contre le blitz). Attaque : **quick game** contre les blitz
  répétés, un **RB qui reste protéger** (poche plus longue, une route de moins ; VEC, qui force, ne le fait pas),
  **bascule hors du double** vers WR2 / TE / RB. Défense : **bracket** sur un receveur trop ciblé et productif,
  **contre-ajustements** — le bracket suit la nouvelle cible quand l'attaque bascule, pression déguisée (deux safeties
  profonds, moins de blitz sur 3e essai) quand le jeu rapide punit le blitz. Profils : CTX réagit vite, AEG lentement et
  longtemps, VEC garde son style, MNL têtu. Interrupteur `GAMEPLAN_ENABLED` (allumé ; `GC_BLOC_D=0` : moteur V24).
  Normalisation `CALIBRATION_D` (passes jouées sous un plan de jeu). Exhibition : `--sans-bloc-d`.
- **GameFeed** (additif) : `play.adjust[].reason` (« 5 of the last 8 targets »), nouveaux `kind` (`plan_o`, `plan_d`,
  `o_quick`, `o_protect`, `o_away`, `d_bracket`, `d_rotate`, `d_disguise`), `game.gameplan` (`{home|away: {offense:
  {summary, focus, …}, defense: {summary, bracket}}}`), `play.decision.plan` (`bracket`, `bracketed`, `protection`,
  `away`, `focus`). **Site** : la raison de chaque ajustement dans le play-by-play ; onglet **« Game plan »** du Match
  centre (plan de chaque équipe, ajustements faits jusqu'à l'action affichée — pas de spoiler) ; « · into the
  bracket », « · game-plan read » ; commentaire écrit (plans, quick game, protection, bracket, rotation, pression
  déguisée) ; carte d'exhibition (ajustements du plan de jeu, contre-ajustements). Corrigé au passage : « holds it too
  long… sacked » ne s'affichait plus depuis le bloc C.
- **Commentaire enregistré** : 7 nouvelles cues (`ADJ_GAMEPLAN`, `ADJ_O_QUICK`, `ADJ_O_PROTECT`, `ADJ_O_AWAY`,
  `ADJ_D_BRACKET`, `ADJ_D_ROTATE`, `ADJ_D_DISGUISE`, 3 prises chacune dans `outils/audio/catalogue/commentary.json`) —
  à générer avec le workflow « Commentaire audio » (mode `generer`) ; d'ici là, sous-titre et voix de l'appareil.
- **Rapport de calibration** : charge jusqu'à 12.2 octies ; `--bloc-d off` pour le moteur V24 ; mesure aussi les
  ajustements par match et les passes jouées sous un plan (bracket, protection, cible évitée, cible favorite).
  `calibrer_bloc_a.py --bloc D` recalcule `CALIBRATION_D`.

### 19. ENGINE INTELLIGENCE — bloc E : progression des joueurs (notebook V26, 05/10/2026, allumé)

- **Décisions de Guillaume** (début du bloc) : une saison = une semaine, **une « année » = 4 semaines** (l'âge augmente
  d'un an toutes les 4 semaines) ; les **vraies notes** évoluent (notes d'unité, OVR et cotes suivent) ; anti-inflation
  « ligue + écart d'équipe borné » ; tout est **figé pendant la semaine** (forme comprise) : les cotes calculées avant
  la semaine restent justes.
- **Chaque joueur des franchises** (cellule 12.2 nonies, module `moteur/developpement.py`, voir `moteur/README.md`) :
  notes de **base** (roster), **actuelles** (développées), **forme** (± 3 points sur toutes ses notes, tirée de ses
  performances de la semaine jouée et du bilan de l'équipe), **potentiel**, rythme de **développement** (slow · normal ·
  fast · star), **âge**, **expérience**. Évolution **par attribut** : physique (pic vers 27-29 ans, puis régression
  rapide), technique (pic plus tard, régression lente), mental (decision_making : progresse avec l'expérience). Jouer
  fait progresser ; l'expérience donne un bonus — relatif à la ligue — aux attributs d'intelligence des blocs B et C
  (lecture du QB, route IQ, reconnaissance, zone / man IQ, discipline).
- **Anti-inflation** : (1) moyenne de chaque note, par unité, ramenée sur sa valeur de départ ; (2) plafonds (potentiel,
  99) ; (3) **écart d'équipe borné** — la **force** d'une franchise (moyenne de ses 4 notes d'unité) reste à ± 0,2 point
  de sa base par un décalage commun de ses notes (ses joueurs gardent leurs écarts entre eux), chaque note d'unité à
  ± 0,75. Bornes fixées après mesure : le moteur est très sensible (≈ 15 points de % de victoires par point de force ; à
  ± 3 par unité, la valeur proposée au départ, VEC montait à 72 % et MNL tombait à 24 % après 8 semaines).
- **Persistance** (comme `staffs_next_week`) : `week.json -> players_next_week` (état complet) et `progression`
  (dérive de la ligue, écarts d'unité, force, corrections du garde-fou, plus fortes hausses / baisses) ; la semaine
  suivante les reprend (15.1). Semaine précédente produite avant V26 : **amorce** depuis ses stats. Non publiés par
  l'API (le serveur ne sert que les champs publics de `week.json`). Interrupteur `PROGRESSION_ENABLED` (allumé ;
  `GC_BLOC_E=0` : rosters de base chaque semaine, moteur V25). Au départ, notes = roster : le moteur joue comme V25.
- **GameFeed** (additif) : `roster[].progression` (`age`, `ovr`, `ovr_base`, `potential`, `form`, `dev`, `experience`,
  `iq_bonus`, `base`, `delta`, `history` : un point par semaine). **Site** : fiche joueur — âge et potentiel sous la
  note, écart à la base sur chaque attribut (▲ / ▼), section « Development » (âge · expérience, forme, note · base ·
  potentiel, rythme, expérience sur les lectures) et **courbe de la note par semaine** (base en pointillés).
- **Audit** (`audit_moteur.py`) : notes = base + écart, 40-99, forme ± 3, **notes figées pendant la semaine** (même
  joueur, mêmes notes dans tous les matchs), `players_next_week` contrôlé (bornes, plafonds, joueurs du roster), force
  ± 0,2 et unités ± 0,75 au plus — bloquant ; dérive de la ligue > 0,5 — alerte.
- **Rapport de calibration** : charge jusqu'à 12.2 nonies ; `--semaines N` joue N semaines de progression (36 matchs
  chacune) avant le test d'équilibre, `--graine-trajectoire` change de trajectoire ; `--bloc-e off` : moteur V25.
  Exhibition : `simuler_exhibition.py` reprend aussi les notes des joueurs de la dernière semaine.
- **À décider plus tard** : retraites et recrues (avec une année = 4 semaines, les titulaires les plus âgés passent
  35 ans en quelques mois ; à traiter avec l'étape 6, plus de franchises — `developpement.completer` accueille déjà
  des joueurs nouveaux ou partis).

### 20. ENGINE INTELLIGENCE — validation complète (06/10/2026)

- `python3 outils/moteur/validation_complete.py` (≈ 30 min ; `--rapide` ≈ 6 min ; workflow manuel « Validation
  complète ») : tests unitaires, intégration (GameFeed validé et audité action par action, stats joueurs = stats
  d'équipe) pour chaque étage du moteur et après 8 à 52 semaines de progression, déterminisme (rejeu, autre processus),
  non-régression (rapports publiés à l'identique), calibration contre V21. Résultats : `programme/Feuille_de_route.md`
  (« Fin de programme ») et `outils/moteur/rapport_validation_complete.json`.
- Corrigé : l'ordre d'affichage de deux ajustements défensifs V21 simultanés dépendait du hachage de Python (GameFeed
  non reproductible octet par octet ; jeu inchangé).
- Action « GameFeeds d'exhibition » (`outils/exhibition/gamefeeds.py`, retirée le 28/10/2026, section 78) : GameFeeds du moteur complet (notes et staffs de
  la dernière semaine ; depuis le 17/10/2026 jusqu'à la dernière cellule 12.2, voir section 59) dans un artefact, à
  charger sur le site (« Load GameFeed »).

### 21. Extension du playbook V0.1 (notebook V27, 06/10/2026, allumée)

- **Source** : `programme/GRIDIRON_SIM_PLAYBOOK_EXPANSION_DATABASE_V0.1.md` (base de connaissances football de
  Guillaume). Tout ce qu'elle apporte et que le moteur n'avait pas est branché (cellule **12.2 decies**, module
  `moteur/playbook_expansion.py`, voir `moteur/README.md`) ; **aucun doublon** : ce que le moteur avait déjà, même sous un
  autre nom, est rangé en alias (131) ; sans définition sûre, en réserve (SALEM, SPILL_PROTECTION ; personnel 10 bloqué
  par la compatibilité avec des rosters à 3 WR ; équipes spéciales, hors playbook).
- **Attaque** : 22 formations (avec leur personnel 11 / 12 / 21 / 22 et leurs modificateurs : tight, Y-off, wing, stack,
  quads, trips open / tight, flex, bunch, deuce, wing pair, nasty, strong / weak, full house, wildcat…), 144 plays,
  23 concepts de course (wham, power toss, pin & pull, buck sweep, counter sweep, jet action, end around, reverses,
  QB draw / sweep, 6 options, 6 RPO), 18 concepts de passe (hitch, choice, écrans WR, mesh wheel, pivot, spot, levels,
  Y-cross, dart, double dig, flood, deep cross, double post, divide, switch verticals, PA slide / flood), 9 routes,
  motions (jet, orbit, across, return, trade) et shifts, protections (5 / 6 / 7, slides, man, chip, scat),
  enchaînements entre concepts. Méthode « Roman 2014 » : chaque nouveau concept prend une part du budget d'un concept
  existant (identités et mélange course / passe conservés) ; MNL garde ses courses à ses RB, VEC n'a ni option ni
  wildcat.
- **Défense** : 33 paquets joués à l'intérieur de l'appel du coordinateur (press / off man, robber, Cover 2 man, banjo,
  Tampa 2, Cover 2 sink, Cover 3 sky / buzz / match, match quarters, palms, Cover 6 / 8 ; pression **présentée** sans
  être jouée : sim pressure, creeper, mug drop, exchange ; vraie pression : fire zone, Cover 2 fire, 7 rushers, mug,
  overload, A / B gap, edge, corner, safety, nickel, cross dog), jeux de rush à 4, 11 fronts (4-3 over / under / even,
  bear, tite, hybrid, mint, stack, short yardage, nascar, empty) et mouvements de front.
- **Interaction** : RPO lu après l'appel défensif (boîte chargée -> le QB lance, et le jeu devient une passe décidée) ;
  option lue sur le bord (le QB garde plus quand il ferme) ; le QB se trompe plus contre une coquille déguisée, moins
  après une motion qui révèle l'homme ; un blitzeur laisse son receveur ; front, motion, shift et mouvement pèsent sur
  les courses. Chaque système tire dans son flux (`xp-…|graine|n° d'action`).
- **Mesures** (1 008 matchs, `rapport_calibration.py --reference` V26) : toutes dans les tolérances — complétion 65,4 ->
  64,1 %, sacks 8,3 -> 8,7 %, YPA 7,62 -> 7,46, yards / course 5,70 -> 5,78, points 52,7 -> 51,7, pertes de balle
  3,66 -> 3,58, passes 58,6 -> 59,7 % ; victoires CTX 54,7 · VEC 48,0 · AEG 50,7 · MNL 46,6 %. Temps : 230 ms par match
  contre 175 sans l'extension (feuille d'appel mise en cache). Semaine du 12/10 produite avec le notebook complet
  (12.3, 13.x passés) : `audit_moteur.py` 0 anomalie, 0 alerte (39 matchs, 5 415 actions) ; 49 min sur la machine de la
  session, chargée en même temps par l'exhibition (budget du job : 75 min — à surveiller au prochain samedi).
- **GameFeed** (additif) : `play.call.{personnel, motion, shift_from, protection, rpo, option, sequence}`,
  `play.call.defense.{package, presented, front, rush, movement}`. **Site** : les 22 formations dessinées (wildcat :
  snap direct au RB, QB écarté), nouvelles routes et concepts, courses du QB / receveur / TE, rôles (H-back, wing,
  fullback…), personnel et paquet réel dans la ligne de l'action, « jet motion », « RPO, pulled and thrown », « QB keeps »,
  « Fire Zone (showed mug) » dans le play-by-play (même code dans la cellule 427).
- Interrupteur `EXPANSION_ENABLED` (allumé ; `GC_EXPANSION=0` : moteur V26 à l'identique, contrôlé dans la cellule).
  Rapport : `--expansion off`. Exhibition V27 : CTX @ MNL (`exh-v27-ctx-mnl`, remplace `exh-v25-ctx-vec`) ;
  `simuler_exhibition.py --sans-expansion`.

### 22. Fin de période : field goal ou continuer (notebook V28, 06/10/2026, allumée)

- **Constat** (Guillaume, puis mesuré sur 240 matchs V27) : dans les dernières secondes du Q2 et du Q4, une équipe à
  portée de field goal jouait presque toujours une course ou une passe (dernière action du quart-temps : 4 field goals
  sur 166), même menée de 2 ou 3 points. **Cause** : `simulate_drive_franchise` (12.2) ne regardait le field goal qu'au
  4e essai, jamais l'horloge ; une action arrêtée quand l'horloge tombe à zéro ne rapporte rien.
- **Correction** (cellule **12.2 undecies**, module `moteur/fin_de_periode.py`) : dans les 45 dernières secondes du Q2 et
  du Q4, à chaque snap, le moteur **compare** « field goal maintenant » et « continuer » avec un modèle du reste de la
  période — temps d'une action (mesuré), essai et distance, touchdown / perte de balle / arrêt / gain par zone (mesurés,
  × écart des unités attaque - défense), probabilité du kicker (distance + équipes spéciales, barème du moteur),
  possibilité de tirer plus tard — et prend la meilleure valeur : **points attendus** au Q2, **probabilité de victoire**
  au Q4. Pas de règle fixe : à 40 s à la ligne des 30, on joue ; à 3 s, on tire ; mené de 2 ou 3, les 3 points
  (égalité ou victoire) ; mené de 4 et plus, il faut un touchdown ; près de la ligne de but, le touchdown peut valoir plus
  (le moteur marque plus de la moitié des actions à moins de 5 yards). Au 4e essai dans la fenêtre, la même comparaison
  remplace « go for it / field goal ». Temps morts : le moteur n'écoule pas l'horloge entre deux actions, ils ne
  changeraient rien aujourd'hui (paramètre prévu pour un futur modèle d'horloge). Déterministe.
- **Corrigé au passage** : un drive qui commençait par un field goal (possible désormais au 1er essai) plantait
  (`termination_cause` non défini).
- **Mesures** : 240 matchs — dernière action à portée : field goal 39 fois sur 145 (V27 : 4 sur 166) ; les autres :
  équipe qui a déjà gagné (68), menée de 4 et plus (13), touchdown plus rentable près de la ligne de but (25) ; 149
  field goals avant le 4e essai (135 réussis). Rapport de calibration (1 008 matchs, référence V27) : tout dans les
  tolérances — points 51,7 -> 53,2 (les 3 points ramassés), victoires CTX 50,0 · VEC 49,0 · AEG 53,0 · MNL 48,0 %,
  temps × 1,08.
- **GameFeed** (additif) : `play.clock_decision = {choice, fg, play, p_fg, distance, objective, reason, down}`.
  **Site** : « takes the points on 2nd down », « needs a touchdown » dans le play-by-play (même code dans la cellule 427).
- Interrupteur `FIN_PERIODE_ENABLED` (allumé ; `GC_FIN_PERIODE=0` : moteur V27 à l'identique). Rapport :
  `--fin-periode off`. Hors sujet, noté pour plus tard : une équipe qui mène dans les dernières secondes ne pose pas
  encore le genou (elle joue l'appel du coordinateur).

### 23. Étape 6, palier 1 : 8 franchises, retraites et recrues (notebook V29, 06/10/2026)

**Décisions de Guillaume (06/10)** : par paliers (franchises 05-08 de la bible des identités d'abord) ; noms, codes et
couleurs proposés par Claude — **validés par Guillaume le 06/10** ; moins de matchs par équipe ; **retraite + recrue générée**.

| Code | Franchise | Bible | Couleur | Coordinateurs (att. · déf.) | Ce qui se mesure (12.3) |
|---|---|---|---|---|---|
| AXM | Axiom Falcons | 05 Precision / West Coast — *Execute* | vert `#2E8A5E` | Lena Strand · Owen Achterberg | meilleure complétion de la ligue (≈ 70 %), jeu court de timing, peu d'INT |
| GLT | Glitch Hornets | 06 Blitz / Chaos — *Disrupt* | violet `#6B4FA8` | Rhys Calloway · Vera Kovac | blitz le plus fréquent (≈ 40 % des snaps), le plus de sacks, presse |
| CPH | Cipher Lynx | 07 Mobile / Option — *Deceive* | orange `#C4672B` | Mateo Quill · Selene Arkwright | le QB court (≈ 40 yds / match : read option, RPO, QB draw / sweep) |
| NVA | Nova Raptors | 08 Vertical / Big Play — *Explode* | magenta `#B03A78` | Jasper Holt · Ines Marchetti | 2e attaque la plus explosive (yards / réception, passes de 20+), défense à 2 safeties |

- **Aucun système parallèle** : chaque franchise est décrite dans les tables qui décrivent déjà les 4 de départ —
  12.1 `FRANCHISE_SPECS` (roster de 25 joueurs, bases d'unité, bonus d'attributs, coordinateurs et leurs plages), 12.2 bis
  `FRANCHISE_PLAYBOOK_STYLE`, 12.2 ter `ROMAN_SHARES` / `ROMAN_EXCLUDE`, 12.2 quater profils d'adaptation, et dans
  `moteur/` les `PROFILS` du QB, des joueurs et du plan de jeu, les tables de l'extension du playbook. Les faiblesses de la
  bible se voient dans le face-à-face : GLT punit VEC (qui ne protège pas), AXM et CPH punissent GLT (jeu rapide, QB
  mobile), MNL bat GLT et VEC.
- **Calibrage** : à notes égales, les schémas des nouvelles franchises (option, West Coast…) rapportent plus ; leurs
  notes ont été réglées sur 3 024 matchs (tolérances du programme ENGINE INTELLIGENCE, équilibre 40-60 %), forces un peu
  sous celles des 4 de départ. La défense d'AXM est « dominable physiquement » et celle de NVA « accepte les gains
  courts », comme le dit la bible (sinon MNL tombait sous 40 %).
- **Ligue de 8** : `LEAGUE_TEAMS`, `league_rounds` (12.1) ; semaine **aller-retour** : 56 matchs en **14 créneaux de 4**
  (lundi → jeudi 13 h · 18 h · 22 h, vendredi 18 h · 22 h), 14 matchs par équipe, playoffs inchangés (les 4 premiers).
  **`GC_FRANCHISES=4`** : la ligue de départ, **V28 à l'identique** (vérifié : toutes les mesures égales au notebook V28).
- **Cotes** : 150 simulations par affiche en saison régulière (56 affiches), 300 en playoffs ; calculées **en parallèle**
  (`engine_pregame_odds_many`, `GC_PROCS`, mêmes graines : cotes identiques au calcul en série). 13.2 : le contrôle Brier
  tolère le bruit des simulations et 2 écarts-types (18 matchs par affiche).
- **Feuille d'appel accélérée** (fin de 12.2 undecies) : poids des plays candidats calculés d'un coup par snap ; ≈ × 1,5
  par match, **matchs identiques** (contrôlé dans la cellule ; `GC_PB_RAPIDE=0` : les couches d'origine).
- **Retraites et recrues** (bloc E, `moteur/developpement.py`, `tests/test_retraites.py`) : voir `moteur/README.md`.
  `progression.retirements` dans week.json, `roster[].progression.rookie` (fiche joueur : « Rookie · replaced X »).
- **Site** (et cellule 427) : couleurs des 4 franchises (clair et sombre), styles, « N slots », 4 matchs en direct sur
  l'accueil (2 sur mobile, fluidité), tableau des futures transposé au-delà de 4 équipes. Serveur et audit : nombre de
  créneaux et d'affiches lus dans la semaine (4 ou 8 équipes).
- **Mesures** — rapport de calibration (1 008 matchs, graines de 12.3 ; `outils/moteur/rapport_v29_etape6.json`) : tout
  dans les tolérances contre V21 — complétion 64,2 %, sacks 8,8 %, INT 2,4 %, YPA 7,50, yards / course 5,81 (+0,17 pour
  ± 0,2), points 53,7 (+1,95 pour ± 2), actions 129,7 ; victoires CTX 50,0 · VEC 44,8 · AEG 59,7 · MNL 48,0 · AXM 46,2 ·
  GLT 50,0 · CPH 51,6 · NVA 49,6 % (sur 3 024 matchs : 43,1 à 54,4 %) ; temps × 1,11. **Semaine du 12/10 produite**
  (`generer_semaine.py`, notebook complet, 2 processus) en 35,5 min : `audit_moteur.py` **0 anomalie, 0 alerte** (59 matchs,
  8 279 actions) ; site rejoué dans Chromium (bureau et 390 px), aucune erreur.

### 24. Site : My team, fiches joueurs depuis les rosters, plein écran agrandi (06/10/2026)

Demandes de Guillaume (06/10, avant le palier 2 de l'étape 6) :
- **My team** (barre latérale, et « My team » dans la recherche sur mobile) : un compte choisit son **équipe favorite**
  (gardée sur le serveur : colonne `players.fav_team`, `POST /api/account/team {token, team}` — comptes seulement, équipe
  connue d'une semaine ; `fav_team` dans `/api/me` et les réponses de connexion). La page montre le bilan (W-L, rang,
  points marqués / encaissés, yards à la passe / à la course, sacks, interceptions, domicile / extérieur, série, 5
  derniers), les matchs **joués** (replay) et **à jouer** (direct, cotes), l'**historique de la Grand Final** (titres,
  finales, bilan et rang de chaque semaine terminée : `GET /api/teams/history`, jamais une semaine en cours — pas de
  spoiler), les coordinateurs, les unités et le roster. Sans compte : invitation à en créer un (Settings).
- **Fiche joueur depuis un roster** (Teams et My team) : un clic (ou Entrée) sur un joueur ouvre la **même tuile**
  qu'en match — attributs, intelligence (QB, receveur, défenseur : lue dans les GameFeed de la semaine), développement
  (âge, potentiel, courbe, recrue), stats de la semaine et rang. Code commun : `playerBodyHTML` / `showCardEl`.
- **Plein écran agrandi** (bouton dans l'en-tête du match, retenu sur l'appareil) : terrain plus grand avec le score,
  la ligne des jeux appelés et le commentaire (play-by-play) en haut ; probabilité de victoire, cotes et statistiques
  descendent en bas. Mobile : tout en une colonne, terrain plus haut.
- Au passage : raccourcis d'horloge selon le nombre de créneaux (« Midweek », dernier créneau), « N franchises » sur
  la page Teams.
- Vérifié dans Chromium (bureau 1440 px et mobile 390 px) : aucune erreur JS, pas de défilement horizontal ; API :
  refus sans compte (401) et équipe inconnue (400).

### 25. Étape 6, palier 2 : 12 franchises (notebook V30, 07/10/2026)

Franchises 09-12 de la bible des identités, dans les **mêmes tables** que le palier 1 (aucune logique propre à une
équipe). Noms, codes, couleurs et coordinateurs **proposés par Claude, à valider par Guillaume** :

| Code | Franchise | Bible | Couleur | Coordinateurs (att. · déf.) | Identité dans le moteur |
|---|---|---|---|---|---|
| PLS | Pulse Jackals | 09 No-Huddle / Tempo | `#1C8FC0` | Kade Ferris · Mira Solberg | tempo −3 s par action, hurry-up tôt, jeu rapide (écrans, Stick, Mesh, RPO), défense simple (Cover 3, Quarters) |
| ONX | Onyx Hawks | 10 Turnover / Ball Hawk | `#3E4A59` | Lucien Abara · Saskia Delmont | DB et LB lecteurs (zone_iq, awareness, réaction), appâts et rotations (Robber, Cover 3 Match, Mug drop, Palms), attaque prudente |
| FRG | Forge Bison | 11 Trench Warfare | `#7A4E2D` | Harlan Brody · Tamsin Okeke | OL / DL dominantes, Power / Counter / Duo et play action de poche (≈ 55 / 45), pression à quatre (interior collapse), 4e essais |
| MRD | Meridian Owls | 12 Field Position / Territory | `#6E7F2A` | Ansel Whitford · Priya Lindgren | K / P à 91, field goals longs, 4e essais rares, jeu court sûr, Cover 2 / Cover 3, horloge tuée tôt |

- **Calendrier** : à 12, **aller simple** (11 rondes, 66 matchs, 11 par équipe — 5 ou 6 à domicile), 11 créneaux de 6
  matchs du lundi au jeudi (13:00, 18:00, 22:00 ; jeudi 18:00 et 22:00) ; verrou du classement vendredi 23:30, playoffs
  inchangés. `league_rounds` (12.1) : aller-retour à 8, aller simple à partir de 12.
- **Cotes** : budget inchangé (`SEASON_ODDS_BUDGET` = 8 400 simulations) : 64 par affiche à 12 équipes.
- **Contrôles** (décision de Guillaume, 07/10 : pas d'audit ni de tests lourds avant les 24 franchises) : à 12, le test
  d'équilibre de 12.3 **signale** (⚠️) une franchise hors de 40-60 % au lieu de bloquer, et affiche les identités
  sans les contrôler ; calibrage, rapport de calibration, audit et tests repris à 24 franchises. `GC_FRANCHISES=4` /
  `8` gardent les ligues précédentes et leurs contrôles.
- Site : couleurs `--t-pls`, `--t-onx`, `--t-frg`, `--t-mrd` (thèmes clair / sombre), styles en anglais (Teams).

### 26. Étape 6, palier 3 : 16 franchises (notebook V31, 07/10/2026)

Franchises 13-16 de la bible, dans les mêmes tables (aucune logique propre à une équipe). Noms, codes, couleurs et
coordinateurs **proposés par Claude, à valider par Guillaume** :

| Code | Franchise | Bible | Couleur | Coordinateurs (att. · déf.) | Identité dans le moteur |
|---|---|---|---|---|---|
| APX | Apex Vipers | 13 Red Zone Specialist | `#D63A3A` | Dario Vance · Noor Halvorsen | feuille d'appel situationnelle renforcée, Bunch / Stack, Power / Counter, Boot / Pop, défense homme et paquets de ligne de but |
| LTC | Lattice Wolves | 14 RPO / Spread | `#4049A8` | Ilya Brandt · Freya Lund | RPO (zone intérieure / extérieure), écrans, Stick / Mesh, shotgun 3x1 / 2x2, QB qui lit vite ; défense à rotations tardives |
| ZPH | Zephyr Condors | 15 Air Raid | `#C9A21B` | Bo Kittredge · Celia Moreau | attaque la plus portée sur la passe (≈ +0,20), Empty / 4-5 WR, Mesh, Y-Cross, verticales ; QB distributeur ; couvertures multiples |
| BST | Bastion Panthers | 16 Lockdown Coverage | `#5B2C6F` | Gideon Pryce · Annika Strauss | secondaire à 90, presse et couvertures « match », brackets / doubles (plan de jeu), pression à quatre ; attaque prudente |

- **Calendrier** : à 16, aller simple : 15 rondes, 120 matchs (15 par équipe), 15 créneaux de 8 du lundi au vendredi
  (13:00, 18:00, 22:00) ; verrou vendredi 23:30, playoffs inchangés.
- **Cotes** : budget tenu à 8 400 simulations : **35 par affiche** à 16 équipes (240 affiches ; plancher abaissé de 60 à
  35 — décision de Guillaume : rester sous 75 min, quitte à réduire les simulations par affiche).
- **Contrôles** : comme au palier 2 (signalés sans bloquer, repris à 24 franchises).

### 27. Étape 6, palier 4 : 20 franchises (notebook V32, 07/10/2026)

Franchises 17-20 de la bible (les dernières qu'elle décrit), dans les mêmes tables. Noms, codes, couleurs et
coordinateurs **proposés par Claude, à valider par Guillaume** :

| Code | Franchise | Bible | Couleur | Coordinateurs (att. · déf.) | Identité dans le moteur |
|---|---|---|---|---|---|
| GRZ | Granite Grizzlies | 17 Run Defense | `#7D838F` | Silas Brennan · Hanna Kowalczyk | DL / LB qui plaquent et poursuivent, défense « contre la course » (run_focus 0,40), boîtes chargées ; attaque play action derrière les LB |
| MRG | Mirage Cobras | 18 Play-Action / Misdirection | `#E2667A` | Lionel Duquesne · Ingrid Halloran | play action, Boot, Counter, reverse, end around, jet ; QB qui lit les réactions ; défense de discipline des yeux |
| GMB | Gambit Stallions | 19 Fourth Down / Risk | `#0FA3A3` | Rocco Valente · Delphine Ashworth | 4e essais jusqu'à 5 yards dès sa ligne de 30, field goals plus courts, hurry-up tôt ; pressions choisies et presse |
| PRM | Prism Chameleons | 20 Positionless / Matchup | `#7DB82E` | Matthias Ekwueme · Sabine Rourke | formations très variées, motions, ajustements rapides en match (adaptive 0,14) ; défense hybride à toutes les couvertures |

- **Calendrier** : à 20, aller simple : 19 rondes, 190 matchs (19 par équipe), 19 créneaux de 10 : lundi-jeudi à
  11:00, 14:30, 18:00, 21:30 ; vendredi 13:00, 17:30, 22:00 ; verrou vendredi 23:30, playoffs inchangés.
- **Cotes** : budget de 8 400 tenu : **22 simulations par affiche** (380 affiches ; plancher 22 à 20 équipes).
- **Contrôles** : comme aux paliers 2 et 3. La bible décrit 20 franchises : les 21-24 restent à concevoir.

### 28. Étape 6 : franchises 21-24, ligue de 24 (notebook V33, 07/10/2026)

La bible décrit 20 franchises : les 21-24 sont **proposées par Claude** pour compléter les identités existantes (à
valider par Guillaume — noms, codes, couleurs, coordinateurs **et identités**). Deux d'entre elles s'appuient sur le
bloc E (progression) : `developpement.AGE_EQUIPE` décale l'âge tiré des joueurs d'une franchise (0 pour les autres :
leurs tirages ne changent pas).

| Code | Franchise | Identité | Couleur | Coordinateurs (att. · déf.) | Dans le moteur |
|---|---|---|---|---|---|
| SPK | Spark Kestrels | 21 Youth — « Grow » | `#FF8A3D` | Tessa Lindqvist · Oscar Bellweather | joueurs ≈ 3,5 ans plus jeunes (potentiel élevé : progresse au fil des semaines), notes de départ plus basses, vitesse ; audacieuse, presse et blitz |
| CTD | Citadel Rams | 22 Veterans — « Endure » | `#264653` | Bernard Okonkwo · Margot Delacourt | joueurs ≈ 3,5 ans plus âgés (notes hautes, déclin et retraites plus tôt), QB vétéran de poche, lecture ; zones disciplinées |
| TDL | Tidal Herons | 23 Wide Zone / Bootleg — « Flow » | `#9B5DE5` | Callum Fairweather · Petra Lindahl | zone extérieure (65 % des courses), toss, sweeps, play action en mouvement, crossers |
| CMT | Comet Stingrays | 24 Special Teams — « Ignite » | `#F15BB5` | Nadia Petrov-Lane · Gareth Mwangi | K / P à 93, field goals jusqu'à 60 yards, vitesse (retours, écrans, jet, end around) |

- **Calendrier** : à 24, aller simple : 23 rondes, 276 matchs (23 par équipe), 23 créneaux de 12 : lundi-jeudi à
  10:00, 13:00, 16:00, 19:00, 22:00 ; vendredi 13:00, 17:30, 22:00 ; verrou vendredi 23:30, playoffs inchangés.
  (Depuis le 10/10 : matchs étalés de 10:00 à 22:00, un coup d'envoi toutes les 30 min — section 35.)
- **Cotes** : budget de 8 400 tenu : 15 simulations par affiche (552 affiches).
- **Prochain** (décision de Guillaume, 07/10) : divisions / conférences (bible, section 14), calibrage des forces,
  contrôles d'identité, rapport de calibration, audit et tests — maintenant que les 24 franchises existent.

### 29. Étape 6 : divisions, calibrage, contrôles à 24 franchises (notebook V34, 08/10/2026)

Décision de Guillaume (07/10) : audits et tests repris une fois les 24 franchises créées.

**Divisions et conférences** (bible, section 14 ; répartition proposée par Claude, validée par Guillaume le 08/10) — `LEAGUE_STRUCTURE`
(12.1), une des 4 franchises de départ par division, un mélange d'identités dans chacune :

| Conférence | Division | Franchises |
|---|---|---|
| Nexus | Circuit | CTX, PRM, BST, FRG, CMT, PLS |
| Nexus | Grid | AEG, NVA, GLT, TDL, GMB, SPK |
| Frontier | Horizon | MNL, ZPH, ONX, MRG, CTD, AXM |
| Frontier | Summit | VEC, CPH, LTC, GRZ, MRD, APX |

- Calendrier inchangé (aller simple : chaque équipe rencontre les 23 autres). Playoffs : les **4 champions de division** ;
  demi-finales = **finales de conférence** ; Grand Final entre les champions de conférence (`playoff_order`, 14.1 : seeds[0]
  = meilleur bilan, seeds[3] = l'autre champion de sa conférence). Futures alignés (« Grand Final berth » = champion de
  conférence). Export : `week.league` et `conference` / `division` par équipe (le serveur les transmet tels quels).
- Site : classement par conférence et division (# = rang de la ligue) puis tableau de la ligue ; « Conference final ».
- Audit (`audit_moteur.py`) : les finales de conférence opposent les champions de division.

**Calcul du samedi** (mesuré cellule par cellule à 24 : 44 min avant, dont ≈ 15 min de contrôles et de démonstrations) :
`CONTROLES` (12.1) — avec `GC_WEEK_START` (calcul hebdomadaire) ou `GC_LEGER=1` (exhibition), le test d'équilibre
(12.3), la calibration (13.2), le match 13.3, la vérification 13.4 et la semaine d'exemple (14.2) sont sautés ; seules
les 276 affiches de la semaine sont simulées, à **50 simulations par affiche** (au lieu de 15). Mesuré : **32 min** en
local (≈ 45 min estimées sur GitHub, limite 75). Les contrôles tournent dans une exécution complète du notebook (sans
`GC_WEEK_START`), dans `outils/moteur/validation_complete.py`, ou avec `GC_CONTROLES=1`.

**Calibrage** (banc de réglage, 4 416 matchs, 8 par affiche et par terrain) : forces et tempos des 20 nouvelles
franchises (les 4 de départ inchangées : `GC_FRANCHISES=4` reste identique à V28). Défenses renforcées, tempos extrêmes
ramenés (PLS −1 ; LTC, ZPH, SPK, GMB 0), passe un peu moins dominante (ZPH 0,14), FRG / CPH / APX / CTD un peu moins
forts, MRD / PRM / SPK / GMB / CMT relevées. Résultat : **43,3 à 57,9 % de victoires** ; mesures de la ligue dans les
tolérances de la référence V21 sauf **points +2,5** (± 2 : composition de la ligue — VEC, ZPH, PLS, MRG marquent
beaucoup par identité) et **yards / course +0,2** (décision de Guillaume du 06/10 : on laisse).

**Contrôles stricts à 24** (exécution complète) : 12.3 — équilibre 40-60 % élargi d'un écart-type du bruit (184 matchs
par franchise) et identités nettes (passe ZPH / VEC, MNL min ; blitz GLT / VEC ; sacks GLT ; 4e essais GMB ; gros gains
VEC / ZPH ; course MNL ; course du QB CPH ; complétion AXM dans les 3 premiers ; défense AEG ou BST) ; 13.2, 13.4 et
14.2 bloquants comme à 4 et 8 équipes. **Exécution complète du 08/10 (43 min) : tout passe** — 12.3 : 40,2-59,5 % sur
2 208 matchs, identités nettes ; 13.2 : Brier 0,2495 (formule de notes 0,2605), z² 0,96, biais +1,2 %, spread 51,6 %,
over 50,9 %, marge −3,5 % ; 13.4 : extrêmes ±0,023, écart moyen 0,021, outsiders +4,9 % ; 14.2 : semaine validée
(279 GameFeed). Audit d'une semaine à 24 (`audit_moteur.py`) : 0 anomalie bloquante, 2 alertes (un score très élevé, un
match très long). Mémoire : 12.3 ne garde que équipes et scores après ses contrôles (2 208 matchs complets ≈ 7 Go).

**Ligue de 4 (`validation_complete.py`, 08/10)** : le jeu à 4 équipes est **identique** avant l'étape 6 (b56f600) et
maintenant (étage ABCDE, 2 graines : toutes les mesures égales, seul le temps change — 0,12 s par match contre 0,18).
**Références régénérées (08/10)** avec `validation_complete.py --regenerer-references` (moteur actuel, V27 extension du
playbook et V28 fin de période comprises) : `reference_v21.json`, `rapport_v23_safety_bloc_a.json`,
`rapport_v23_bloc_b.json`, `rapport_v24_bloc_c.json`, `rapport_v25_bloc_d.json`, `rapport_v26_bloc_e.json` (départ et
trajectoires 8 / 16 / 24 / 32 semaines) — champ `regenere` dans chaque fichier, chiffres d'origine dans l'historique git.
Le contrôle 12.2 decies (« MNL : courses toujours à ses RB ») ne compte plus les scrambles du QB sur une passe (étage AB).
Résultat : non-régression et intégration de tous les étages ✅, déterminisme ✅, calibration ✅ sauf **2 contrôles
bloquants restants, de jeu (pas des références)**, déjà présents avant l'étape 6 : E8 (trajectoire neuve de 8 semaines)
VEC 39,5 % de victoires (plage 40-60 %) ; E52 dérive de ligue 0,56 (plafond 0,5) — corrigés le 09/10 (section 31).

### 30. Validations de Guillaume et bilan dans le tableau de score (08/10/2026)

- **Validés par Guillaume (08/10)** : noms, codes, identités et couleurs des franchises 05-24, et la répartition en
  conférences et divisions (section 29).
- **Tableau de score des matchs** (tuiles de l'accueil, fenêtre du match, plein écran) : sous le code de chaque équipe,
  en petit, son **bilan et son rang dans la ligue au coup d'envoi** (« 6-8-2 · #14 » ; bilan seul avant le premier
  créneau). Calculé dans le site depuis `standings_by_slot` (`recRank`) — rien à ajouter côté serveur ni notebook.

### 31. Progression rééquilibrée et audit de l'interface des matchs (09/10/2026)

**Progression des joueurs (bloc E)** — les deux contrôles bloquants restants de la validation complète :
- *Dérive de la ligue (E52 : 0,56 pour un plafond de 0,5)* : elle venait de la **forme**, pas des notes. Recentrée une
  seule fois puis bornée à ± 3, sa moyenne restait jusqu'à ± 0,5 dans un petit groupe (4 à 8 TE ou QB). Elle est
  maintenant recentrée en plusieurs passes, et de nouveau après le garde-fou d'équipe (qui réduit aussi la forme).
  Dérive maximale mesurée : 0,19 sur 52 semaines.
- *VEC à 39,5 % après 8 semaines (plage 40-60 %)* : la moyenne des 4 unités prédit mal un match (VEC remis entièrement à
  sa base gagnait encore 43,8 % : ses adversaires avaient progressé là où VEC est faible). Bornes du garde-fou
  resserrées : **force ± 0,15** (0,2) et **unités ± 0,5** (0,75). Mesuré sur la trajectoire neuve : 46-56 % pour les 4
  franchises après 8, 16, 32 et 52 semaines (41-45 % pour VEC avec les anciennes bornes).
- Trajectoires de référence du bloc E (`rapport_v26_bloc_e.json`) régénérées avec ces bornes.
- **Validation complète (09/10, 33 min) : ✅ réussie, 0 contrôle bloquant** — E8 / E16 / E32 / E52 : 45,4-56,4 % de
  victoires, dérive ≤ 0,19, force ≤ 0,15.

**Interface des matchs (direct et replay)** — audit dans le navigateur (serveur local, horloge simulée) :
- *Fenêtre du match figée ou faux replay pendant un TD / FG* : à chaque fin de match d'un créneau, le tableau de
  l'accueil était reconstruit, y compris sous un match ouvert. La fenêtre gardait une copie orpheline du match (terrain
  figé) pendant que la nouvelle copie écrivait score, bannières et puces dedans ; si c'était le dernier match du
  créneau, elle affichait « 0-0 REPLAY » et les bannières d'un replay. Le tableau attend maintenant la fermeture.
- *Actions sautées en direct* : une action dure 6 à 7,5 s à l'écran, le serveur en révèle une toutes les 6,5 s ; à 2
  actions de retard le site sautait (≈ 1 action sur 3 jamais montrée, bannière TD / FG coupée ou restée sur l'action
  suivante). Il rattrape maintenant en accélérant un peu (jusqu'à × 2,5 selon le retard) et ne saute qu'au-delà de 8.
- *Bannière TD / FG tronquée* (« TOUCHI ») : le dégradé du texte ne couvrait pas tout le mot (CSS `repeat-x`). Durée
  de la bannière divisée par la vitesse du replay (2×, 4×) ; un saut (barre, précédent, suivant) coupe la bannière.
- *Page qui se recharge pendant un match* : (1) au passage à la nouvelle semaine, le rechargement attend que la
  fenêtre du match soit fermée ; (2) la page (53 Mo) et l'interrogation du serveur toutes les 3 s (9 Mo, dont 8,8 Mo de
  rosters inutiles) poussaient les téléphones à tuer ou recharger l'onglet : réponses compressées (gzip : page ≈ 5,6
  Mo) et rosters des 276 matchs de saison régulière retirés de `/api/delta` ; requête abandonnée après 15 s (une
  requête bloquée figeait le direct) ; (3) le match regardé est mémorisé pour l'onglet et rouvert après un rechargement.
- Aussi : classement, bilans du tableau de score et cotes des futures figés après le 18e créneau (23 à 24 équipes) ;
  une sélection de texte glissée jusqu'au fond fermait le match ; Échap ferme d'abord la fiche joueur ; le cercle rouge
  clignote aussi pendant la pause après l'action.

### 32. Bannière TD / FG en plein écran sous Safari (09/10/2026)

Signalé par Guillaume (Safari 18, Mac) : en replay, plein écran, à chaque touchdown ou field goal le son se coupe et
l'écran rétrécit. Non reproduit dans Chromium (taille du terrain, mémoire et son stables pendant la bannière, aussi avec
un écran Retina et un processeur ralenti ×6) ; les journaux du serveur montrent que la page n'est pas rechargée (le
direct continue d'interroger le serveur) mais qu'aucun commentaire n'est plus joué après le field goal.
- **Bannière allégée** : texte blanc et `text-shadow` au lieu de `background-clip:text` + 3 filtres `drop-shadow` sur tout
  le terrain, animation sur `transform` / `opacity` seulement (plus d'espacement des lettres ni de reflet animés) — Safari
  redessinait toute la bannière filtrée à chaque image.
- **Son** : si Safari met le contexte audio en pause (« interrupted » / « suspended »), il est relancé aussitôt, sinon au
  prochain clic ou à la prochaine touche.
- **Journal de diagnostic** (`/api/diag`, lignes « DIAG » des journaux Railway) : pendant un match ouvert, bannières (et
  1,5 s / 4 s après), taille de la fenêtre et du terrain, zoom, plein écran, état du son, baisse de qualité d'affichage,
  erreurs JavaScript. Rien de personnel ni stocké ; 60 envois par page au plus.

### 33. iPad : onglet rechargé en plein replay (09/10/2026)

Journal de diagnostic (section 32) de Guillaume sur iPad, Safari, Bigger field : le replay avance normalement (bannières
TD / FG correctes), puis après ≈ 9 minutes la page est rechargée sans événement de fermeture et le match repart de la
1re action — iOS tue l'onglet faute de mémoire et le recharge (pas de fuite mesurée : mémoire JavaScript stable sur tout
un replay). Le poids venait de la page (texte de la semaine ≈ 52 Mo : 32 000 actions, rosters répétés dans chaque match).
- Le texte de la semaine est libéré dès qu'il est lu ; le roster d'une équipe n'est gardé qu'une fois (558 → 24).
- En Bigger field, le site derrière le match n'est plus dessiné (`body.gc-match`) : mémoire graphique des terrains de
  l'accueil libérée.
- Sons en mémoire : budget réduit sur iPad (48 Mo au lieu de 96).
- Si l'onglet est quand même rechargé, le replay **reprend à l'action où il était** (position notée à chaque action).

### 34. iPad : page allégée (matchs terminés sans le détail des actions) (09/10/2026)

Après la section 33, l'onglet était toujours rechargé (14h50, ≈ 10 min de replay, 4 s après un touchdown) et le replay
ouvert depuis le calendrier n'était pas rouvert. Mesures (Chromium) : sans fuite JavaScript ni audio (nœuds Web Audio
créés = débranchés), la page reste lourde.
- **Page allégée** : les matchs terminés, sauf les 12 plus récents (ceux de l'accueil), n'emportent plus que ce que
  l'accueil, les classements, les stats de la saison et les moments forts lisent (résultat, yards, joueurs, texte, score,
  type d'appel) ; le détail (appel complet, décision du QB, ajustements, cotes action par action) arrive avec
  `/api/feed/{id}` à l'ouverture du replay (« Loading the replay… »). Rosters écrits une fois par équipe (`rosters`).
  Page : 53 → 20 Mo (jeudi soir ; moins encore en fin de semaine) ; mémoire JavaScript 64 → 22 Mo ; stats de la saison
  identiques (432 joueurs, 228 matchs comparés).
- **Reprise après rechargement** pour tous les replays (accueil, calendrier, recherche, moments) : à la bonne action,
  après le chargement du détail si besoin.
- Sons générés (sifflet, corne, impacts) : nœuds débranchés à la fin de chaque effet ; canevas vidés quand un terrain
  est fermé (Safari iOS ne rend leur mémoire qu'ainsi).

### 35. Calendrier : un coup d'envoi toutes les 30 min ; « AI Bowl » devient la « Grand Final » (10/10/2026)

- **Calendrier** (notebook 14.1, `season_kickoffs`) : du lundi au vendredi, coups d'envoi de 10:00 à 22:00, toutes les
  30 min (25 heures par jour, aucune vide). Volume de chaque jour inchangé : 60 matchs du lundi au jeudi (5 rondes,
  2 ou 3 matchs par heure), 36 le vendredi (3 rondes, 1 ou 2 par heure). Une ronde (`slot` : chaque équipe joue une
  fois) occupe un bloc d'heures consécutives — 10:00-12:00, 12:30-14:30, 15:00-17:00, 17:30-19:30, 20:00-22:00 ;
  vendredi 10:00-13:30, 14:00-17:30, 18:00-22:00 — et se termine avant la suivante : classement et futures après
  chaque ronde inchangés, aucun résultat connu avant la mise à jour des futures. Dans une ronde, les équipes qui ont
  joué le plus tôt jouent les premières : ≈ 2 h 40 de repos en moyenne entre deux matchs d'un jour (2 h au moins).
  Un match dure ≈ 15 min en direct (≈ 140 actions × 6,5 s) : deux heures voisines ne se chevauchent pas.
  Inchangés : verrou vendredi 23:30, finales de conférence samedi 16:00 et 20:00, finale dimanche 22:00 (samedi 18:00 et
  21:00, dimanche 18:00 depuis la semaine du 09/11/2026, section 91).
- **Grand Final** : nouveau nom affiché de la finale (site, notebook, audit, GameFeeds des semaines 1 et 2). La clé
  interne `ai_bowl` (phase du match, marché des futures, paris enregistrés) ne change pas.
- Site : « a kickoff every 30 min, 10:00–22:00 », « rounds » au lieu de « slots », raccourcis d'horloge calculés
  depuis le premier coup d'envoi.

### 36. Pauses de retransmission : fin de Q1 / Q3, mi-temps, écran final (10/10/2026)

- **Temps de présentation séparé du temps de simulation** : les actions du moteur ne changent pas (aucune action
  ajoutée, rejouée ou recalculée). Une pause suit l'action qui termine la période, repérée sur cette action seule
  (`after.status` = `half` ; horloge à 0, match en cours = fin de Q1 / Q3, ou du temps réglementaire avant une
  prolongation). Durées : **10 s** (fin de quart-temps), **40 s** (mi-temps) — `BREAK_SEC` (serveur.py), `BRK_SEC`
  (site, reçu du serveur dans `#gf-server`).
- **Ligne de temps du direct** (serveur et site, même règle) : l'action k commence à `ko + k·6,5 s + les pauses après
  les actions 0..k-1`. Le serveur révèle les actions, fixe les cotes en direct, la fin des matchs (`end`, +60 s par
  match) et le règlement des paris sur cette ligne de temps ; pendant une pause, rien de nouveau n'est révélé et les
  cotes restent celles de la fin de la période. Un tableau en direct entre dans la pause quand il y arrive et en sort à
  l'heure (sans accélérer ensuite) ; une page ouverte pendant une pause l'affiche avec le temps restant.
- **Écrans** (sur le terrain seulement : Match centre, cotes et coupon restent utilisables) :
  - fin de Q1 / Q3 : score agrandi, équipes, « 2nd quarter next », compte à rebours, sortie animée avant la reprise ;
  - mi-temps : score central, situation (« CTX lead by 3 at the half »), 3 cartes par équipe de part et d'autre
    (classement provisoire), compte à rebours ;
  - fin du match : vainqueur, score, joueur du match, 3 meilleures performances par équipe (classement définitif) ;
    l'écran reste, « Show the field » le masque (onglet « Final screen » pour le rouvrir). Le replay s'arrête dessus
    au lieu de reboucler.
  - replay : « Resume now » passe la pause ; un saut (barre, précédent / suivant) l'annule. Petits terrains : score seul.
- **Cartes** : stats du Match centre (`computeStats`, action par action, jusqu'à l'action à l'écran) selon le poste —
  QB C/ATT, YDS, TD, INT (+ temps moyen avant la passe, décisions du moteur, quand le flux les a) ; RB CAR, YDS, TD ;
  WR / TE REC, YDS, TD ; défense TKL, SCK, INT, PD ; K FG réussis / tentés, points des FG (le PAT n'est pas une action
  du flux : il n'est pas compté). Une ligne résume le reste (« 2 rec, 21 yds »). Ordre : pondération type fantasy
  (classement seulement, jamais affichée). `computeStats` compte maintenant les field goals par kicker (aussi dans
  l'onglet Players : « Kicking ») et le temps avant la passe par passeur.
- **Publicité (plus tard)** : `BRK_SLOT.half = g => html` ajoute un bloc à l'écran de mi-temps, sans toucher à l'écran.
- **Tests** : `moteur/tests/test_pauses.py` (pauses repérées sur 318 matchs, durées, ligne de temps du serveur,
  actions inchangées, même ligne de temps calculée par le site dans Node) ; `node outils/site/test_pauses.js`
  (Playwright, serveur réel : replay complet pas à pas, durées, reprise, cartes = Match centre, défense = `player_stats`
  du moteur, écran final, « Resume now », direct ouvert pendant la mi-temps).
- Déploiement : un match **en cours** au moment du déploiement recule de quelques actions (sa fin est décalée de ses
  pauses déjà passées) ; déployer hors des heures de match.

### 37. Alerte et relance du calcul du samedi (11/10/2026)

- **Job « suivi »** de `semaine.yml`, après le job « produire », qu'il ait réussi ou non (`outils/ci/alerte_semaine.py`,
  Python seul, jeton de l'exécution). En cas d'échec, il ouvre l'issue **« Semaine suivante : échec du calcul du
  samedi »** (étiquette `calcul-semaine`) ou la commente si elle est déjà ouverte : exécution, étape fautive, fin du
  log (60 lignes), relance tentée ou non, mention du propriétaire du dépôt (notification GitHub).
- **Relance unique** selon l'étape fautive :

  | Étape fautive | Relance |
  |---|---|
  | Ajouter la semaine au dépôt (push) | la semaine calculée (artefact `semaine-calculee`, 7 jours) est repoussée par « suivi » sur `main` à jour, **sans recalcul** ; l'issue est alors fermée aussitôt |
  | machine GitHub : checkout, installation, aucune étape en échec (machine perdue) | nouvelle exécution du workflow (`relance=oui`), en file derrière l'exécution en cours |
  | tests du moteur, calcul, audit ; job annulé (dépassement des 75 min, annulation à la main) | aucune : le même calcul redonnerait le même résultat |

  Jamais de relance du workflow depuis une exécution déjà relancée ni depuis une 2e tentative (pas de boucle).
- **Fermeture** : le prochain calcul réussi (relance, secours du dimanche, lancement à la main, même « Rien à faire »)
  commente et ferme l'issue ouverte.
- **Essai** (Actions → « Semaine suivante » → Run workflow, `test_echec` = `machine`, `audit` ou `push`) : échec simulé
  à cette étape, ≈ 2 min si aucune semaine n'est à produire ; l'issue le signale comme essai. En `push`, une fausse
  semaine `week_test-alerte` est commitée sur la machine puis « repoussée » en `--dry-run` : rien n'arrive dans le dépôt.
- Tests : `moteur/tests/test_alerte_semaine.py` (classement des étapes, relance unique, commandes contre une fausse API
  GitHub locale).

### 38. Contrôle des PR (11/10/2026)

- **Workflow « Contrôle des PR »** (`.github/workflows/controle.yml`) : sur chaque PR vers `main` (sauf celles qui ne
  touchent que des `.md` ou `programme/`), quatre jobs en parallèle, en lecture seule (section 117 : le site en deux) :
  - **Python** (≈ 2 min) : tests du moteur et du serveur (`unittest`, fastapi installé : les tests serveur des pauses
    et `test_serveur.py` tournent aussi), audit de toutes les semaines (`audit_moteur.py`) ;
  - **Navigateur (site)** (≈ 6 min) : AudioEventMapper, pauses de retransmission, recherche, scores des matchs terminés, transformations, coups d'envoi et retours, Game Center du notebook
    (cellule 427), musique, commentaire enregistré (dernière
    semaine), foule et effets ;
  - **Navigateur (site-2)** : la seconde moitié des tests du site (empreinte, mobile, émission, dimanche, chat,
    visibilité, publicités, mesure, première visite, cellule 427, audio) ;
  - **Navigateur (parité)** (≈ 8 min) : parité Audio System / ancien code sur la dernière semaine.
  Un nouveau push annule le contrôle en cours de la même PR. À la main (*Actions → Contrôle des PR → Run workflow*) :
  champ `semaines` (0 = toutes, ≈ 6 min de parité par semaine). Il remplace le workflow « Tests moteur ».
- **En local, la même commande** (depuis `gamecenter_serveur (1)`, Python avec `requirements.txt`, Node + Playwright, ffmpeg) :
  `bash outils/site/tests_navigateur.sh [--semaines N] [--groupe site|site-2|parite]`. Le script fabrique les sons de test,
  lance les serveurs (crochet de test) sur des copies de `data/` (le dépôt n'est pas modifié), lance tous les tests même
  après un échec et résume les résultats.
- **Tests réparés** (ils plantaient : tout `data/weeks`, ≈ 130 Mo, envoyé d'un coup à la page) : `test_parite_v01.js`,
  `test_commentaire_v02.js`, `test_stade_v03.js` envoient les matchs par lots (`outils/audio/commun.js`) et attendent le
  crochet de test au lieu d'un délai fixe (la page met ≈ 4 s à démarrer) ; `--semaines N` pour les N dernières semaines.
  Commentaire : « jamais deux fois de suite la même prise » ne vaut que pour les cues à plusieurs prises — les cues à
  une seule prise (`ADJ_SHELVE_FORM`, `ADJ_D_NOBLITZ`, `ADJ_D_PRESS`, `ADJ_D_PREVENT`, `ADJ_D_HEAT`) se répètent
  forcément et sont listées « à enrichir » (workflow « Commentaire audio » pour leur ajouter des prises) ; le test du
  repli fait taire le match à l'antenne pendant la mesure (sa phrase passait aussi par la voix de l'appareil).
- **Cellule 427 du notebook** (Game Center du notebook, `NGS_TEMPLATE` : copie allégée du site, sans serveur, recherche,
  paris en ligne ni Insights). Après un changement de rendu de `gamecenter_source.html` : `python3 outils/regen427.py`
  (essai) puis `--ecrire`. L'outil reporte les changements du site depuis le commit noté dans la cellule
  (« Synchronisé avec gamecenter_source.html @ … »), bloc par bloc, là où il retrouve leur code une seule fois ; il liste
  les blocs refusés (partie du site seulement, ou à reporter à la main). `--historique` rejoue les synchronisations
  passées : 12 sur 17 reproduites à l'identique (les autres avaient des reports à la main). Recréé le 11/10/2026 (l'ancien
  outil, hors dépôt, est perdu). Vérifier ensuite : `node outils/site/test_cellule427.js` (replay complet dans Chromium).
  Synchronisée le 11/10 avec le site du 10/10 (stats du Match centre : coups de pied, temps avant la passe,
  bannière TD allégée pour Safari) ; **pas d'écran de pause dans le notebook** (choix du 11/10 : le replay du notebook
  n'a pas la mécanique du site) — `BRK_SEC={q:0,half:RP_HALF}` y garde les pauses d'avant (mi-temps 4 s).
- **Rendre le contrôle obligatoire** (facultatif) : GitHub → *Settings → Branches → Add branch ruleset* (ou *Add rule*)
  sur `main` → *Require status checks to pass* → cocher « Python (tests, audit) », « Navigateur (site) »,
  « Navigateur (site-2) » et « Navigateur (parite) ». **Attention** : « Semaine suivante » pousse directement sur `main` ; cette règle refuserait
  son push (à exempter dans la *Bypass list*), et une PR ne touchant que des `.md` / `programme/` (aucun contrôle lancé)
  resterait bloquée. Recommandation du 11/10 : les laisser facultatifs.

### 39. Domaine snapline.live et nom « Snapline » (bloc 2, étape 1 — 11/10/2026)
- **Nom** : le site garde « GameCenter » ; « Snapline » remplace « NFL SIM » au-dessus du logo (titre de l'onglet
  « Snapline GameCenter », description sans « NFL ») ; l'étiquette du bandeau devient « Live ». Les noms internes
  (fichiers, notebook, projet Railway « NFL Sim », clés `gc-…` du navigateur) ne changent pas. Cellule 427 : même surtitre.
- **Domaine** : `snapline.live` (acheté le 11/10) est le domaine personnalisé du service Railway « gamecenter »
  (port 8080). L'offre Railway n'en permet qu'**un** par service : `www.snapline.live` est redirigé par Cloudflare
  (règle de redirection), pas par Railway.
- **DNS chez Cloudflare** : `CNAME @ → y2ud8d0o.up.railway.app` (nuage gris, « DNS only » : Railway délivre lui-même le
  certificat HTTPS) et `TXT _railway-verify → railway-verify=…` (valeur donnée par Railway, *Settings → Networking*).
  `www` : enregistrement proxifié (nuage orange) + *Rules → Redirect Rules* → `https://snapline.live${chemin}`, 301.
- **Ancienne adresse** : avec la variable Railway `GC_DOMAINE=snapline.live`, `serveur.py` redirige toute requête vers
  `*.up.railway.app` sur `https://snapline.live` (308 : chemin, paramètres et méthode gardés). Sans la variable (local,
  tests) : aucune redirection. À ne poser qu'une fois `https://snapline.live` en service (certificat délivré), sinon
  l'ancienne adresse renverrait vers une page morte. Les données du navigateur (`gc-…`) sont liées à l'adresse : un
  invité de l'ancienne adresse repart de zéro sur la nouvelle (accepté le 11/10 : pas encore de visiteurs).

### 40. Scores des matchs terminés, réglage « Hide scores » (bloc 2, étape 2 — 11/10/2026)
- **Par défaut, les scores s'affichent** : bandeau du haut (8 derniers matchs terminés, score et « FINAL »), tuiles des
  matchs terminés du tableau Live (image finale avec le score, puce « Final »), Big plays de tous les matchs terminés.
- **Réglages → Display → « Hide scores »** (désactivé par défaut, gardé dans le navigateur, `gc-settings-v1.spoil`) :
  la protection d'avant, partout — un match terminé non regardé ici n'a pas de score (« − ») dans le bandeau ni sur sa
  tuile (teaser des grosses actions, cotes d'avant-match), et ses grosses actions ne sont pas dans les Big plays. Le
  changement s'applique tout de suite (tableau, bandeau, Big plays redessinés). Une seule fonction décide : `seen(id)`.
- Calendrier, classements et fiches d'équipe montraient déjà les scores : inchangés.
- Test : `outils/site/test_bandeau.js` (groupe site de `tests_navigateur.sh`) — serveur sur une copie des données, horloge
  2 h après le premier coup d'envoi de la dernière semaine ; scores du bandeau = scores du moteur ; réglage activé,
  gardé au rechargement, désactivé.

### 41. Transformation après un touchdown : point après touchdown ou 2 points (bloc 2, étape 3 — 12/10/2026)
- **Moteur** (module `moteur/transformation.py`, tests `moteur/tests/test_transformation.py`, notebook 12.2 duodecies) :
  le touchdown vaut 6 points ; l'attaque tente ensuite une **transformation**, action à part sans temps de jeu.
  Point après touchdown : coup de pied de la ligne des 15, ≈ 94 % (± 0,4 point par point de précision du kicker).
  2 points : course (45 %) ou passe (55 %) de la ligne des 2, ≈ 47 % (± 1 point par point d'écart attaque − défense).
  Choix : tableau de Vermeil sur l'écart APRÈS le touchdown (mené de 2, 5, 9, 12 ; devant de 1, 4, 5, 12) au 4e
  quart-temps et en prolongation, dès le 3e pour un coordinateur agressif (réglages du 4e essai) ; ailleurs le point, sauf
  parfois un coordinateur agressif (5 % × agressivité). Touchdown gagnant sur la dernière action : pas de transformation.
  Non modélisés (choix du 11/10) : coup de pied contré, transformation ramenée par la défense. Tirages dans un flux dédié.
  Interrupteur `GC_TRANSFORMATION=0` : touchdown à 7 points comme avant (contrôlé dans le notebook). LEAGUE inchangé.
- **GameFeed** (additif) : résultats `pat_good`, `pat_missed`, `two_point_good`, `two_point_failed` ; appel
  `extra_point` / `two_point` ; `play.conversion = {choice, reason, play, good, points, p}` ; `try_follows` sur le
  touchdown suivi d'une transformation : **pas de pause** de fin de quart-temps entre les deux (serveur `break_kind` et site
  `brkKind`, même règle). Les anciens matchs (touchdown à 7) restent lisibles.
- **Site** : le point après touchdown est dessiné comme un field goal, les 2 points comme une course ou une passe depuis la
  ligne des 2 ; bannière (« EXTRA POINT · GOOD », « 2-PT CONVERSION »…), « EXTRA POINT » / « 2-PT TRY » à la place de
  l'essai, Match centre : lignes « Extra points » et « 2-pt conversions », kicker FG / XP / PTS. Cellule 427 : même rendu.
- **Audio** : événements `EXTRA_POINT_GOOD/MISS`, `TWO_POINT_GOOD/FAIL` (foule, effets) ; 4 répliques enregistrées à
  générer (`PAT_GOOD`, `PAT_MISS`, `TWO_POINT_GOOD`, `TWO_POINT_FAIL`, 16 prises, 2 par niveau d'intensité : workflow « Commentaire audio », mode
  `generer`) ; d'ici là, sous-titre et voix de l'appareil.
- **Audit** : saut de 1 point seulement sur `pat_good`, transformation juste après un touchdown de la même équipe, sans
  temps de jeu, touchdown à 6 points quand une transformation suit.
- **Tests** : `moteur/tests/test_transformation.py` (choix, taux, flux dédié), `test_pauses.py` (pas de pause entre le
  touchdown et la transformation), `outils/site/test_transformation.js` (groupe site : replay d'un match avec
  transformations — réel, ou complété tant que les semaines n'en ont pas — bannières, score, Match centre).

### 42. Coup d'envoi après chaque score, avec retour (bloc 2, étape 4 — 12/10/2026)
- **Moteur** (module `moteur/coup_envoi.py`, tests `moteur/tests/test_coup_envoi.py`, notebook 12.2 terdecies) : coup
  d'envoi de la ligne des 35 après chaque touchdown (après la transformation) et chaque field goal réussi — sauf quand la
  mi-temps ou la fin du match arrive, et en prolongation (départ aux 25 comme avant). Longueur selon la puissance du
  kicker ; **touchback** (≈ 42 %, départ aux 25) ou **retour** du receveur (le plus rapide des WR2, WR3, RB2 : vitesse +
  agilité, contre les équipes spéciales adverses), ≈ 25 yards en moyenne, parfois une grande chevauchée ; **touchdown sur
  retour** (≈ 0,4 % des coups d'envoi après un score) : 6 points, transformation, puis coup d'envoi en sens inverse.
  Départ moyen ≈ 25,7 (avant : 25). Les coups d'envoi du début de match, de la mi-temps et de la prolongation ont aussi un
  retour (sans touchdown possible). Pas de temps de jeu (comme avant). Non modélisés (choix du 12/10) : onside kick,
  fumble sur retour. Flux dédié ; `GC_COUP_ENVOI=0` : moteur d'avant à l'identique (contrôlé). LEAGUE inchangé.
- **GameFeed** (additif) : `play.kick_return = {kick, landing, touchback, return, td}`, porteur = le receveur, texte
  « Kickoff 66 yds · X returns 24 » / « touchback » ; touchdown sur retour = `result: touchdown` sur un appel `kickoff`
  (`try_follows`, puis transformation). `highlight: BIG` à partir de 40 yards.
- **Site** : le ballon tombe là où le receveur l'attrape, puis il remonte le terrain (genou à terre sur un touchback) ;
  bannières « TOUCHBACK », « KICKOFF · RETURN n YDS », « BIG RETURN » ; Match centre : « Kick return yards », tableau
  « Kick returns » ; commentaire. Cellule 427 : même rendu.
- **Audio** : événements `TOUCHBACK`, `KICK_RETURN_BIG`, `KICK_RETURN_TD` ; 3 répliques, **10 prises à générer**
  (workflow « Commentaire audio », mode `generer`).
- **Audit** : un coup d'envoi après chaque score (feeds avec retours), touchback = départ aux 25, touchdown sur retour
  suivi de sa transformation.
- **Tests** : `outils/site/test_retours.js` (groupe site : replay d'un match avec retours — réel, ou complété tant que les
  semaines n'en ont pas — bannières, textes, score, Match centre).

### 43. Histoire de la ligue, records et stats de carrière (bloc 2, étape 5 — 12/10/2026)
**Décisions de Guillaume (12/10)** : onglet « History » à part ; la semaine en cours compte match par match (« Hide
scores » : seulement les semaines terminées) ; la semaine 1 (4 franchises) est incluse (**changé le 14/10 : History
part de la semaine 2, section 52**) ; transformations et retours
comptent depuis qu'ils existent (semaine du 19/10), sans revenir sur les saisons précédentes.
- **Rien ne change dans le moteur ni dans le calcul du samedi** : tout se calcule sur le serveur à partir des semaines déjà
  enregistrées (`moteur/histoire.py`, bibliothèque standard ; l'image Docker copie maintenant `moteur/`). Chaque semaine
  est une saison. Feuille de match par joueur depuis les GameFeed (mêmes règles que le Match centre) : les totaux de
  saison sont **égaux aux statistiques du notebook** (`week.json`, contrôlé par les tests) — sauf les fumbles provoqués,
  absents des GameFeed (non affichés).
- **API** : `GET /api/league/history` (saisons : champion, score de la Grand Final, finaliste, meilleur bilan, leaders ;
  franchises : titres, finales, demi-finales, bilan de toujours ; records d'un match, d'une saison, top 10 de carrière) et
  `GET /api/league/career/{id}` (les carrières d'une place de roster). Matchs **terminés** seulement (rien d'un match pas
  encore joué) ; `?finished_weeks=1` : semaines dont la Grand Final est jouée. Calculé une fois par match, mis en cache
  tant qu'aucun match ne se termine (≈ 0,1 s par recalcul).
- **Carrière** = identifiant + nom : une recrue reprend la place (l'identifiant) d'un retraité, mais commence sa propre
  carrière ; la fiche dit qui tenait la place avant.
- **Site** : onglet **History** (barre latérale ; « History » dans la recherche sur mobile) — Seasons, Franchises,
  Records (Single game · Single season · Career) ; un record de la semaine en cours a son lien « Replay ». Fiche joueur
  (Teams, My team) : section **Career** — une ligne par semaine, total, rang de toujours dans la statistique du poste.
- **Tests** : `moteur/tests/test_histoire.py` (feuille de match, recrue, saison en cours, records ; totaux = `week.json`),
  `outils/site/test_histoire.js` (groupe site : API, onglet, fiche joueur, « Hide scores », mobile 390 px).

### 44. Rappel « ton équipe joue dans 10 min » (bloc 2, étape 6 — 12/10/2026)
**Décisions de Guillaume (12/10)** : tous les matchs de l'équipe favorite (playoffs compris) + une cloche sur n'importe
quel match du calendrier ; cloches aussi pour les invités (l'équipe favorite demande un compte, comme avant) ; clés
générées et posées sur Railway par Claude ; icône tirée du logo.
- **Web Push** (standard des navigateurs) : la notification arrive même site fermé — ordinateur et Android ; **iPhone /
  iPad : seulement si Snapline est ajouté à l'écran d'accueil** (iOS 16.4+ ; Partager → « Sur l'écran d'accueil »).
  D'où le manifeste (`static/manifest.webmanifest`), les icônes (`static/icons/`) et le service worker (`static/sw.js`,
  servi à la racine : `/sw.js`) — aucun cache hors ligne.
- **Serveur** (`serveur.py`) : tables `push_subs` (un abonnement par appareil), `push_bells` (cloches d'un joueur),
  `push_sent` (envois faits : aucun doublon, même après un redémarrage). Boucle toutes les 30 s (`rappels_dus`,
  `push_tour`) : un match est dû entre 10 min avant son coup d'envoi et le coup d'envoi, quand ses équipes sont connues
  (playoffs). Un abonnement refusé (404 / 410) est oublié. Texte : équipes, phase et heure — **jamais de score**. Lien :
  `/?watch=<match>` (le match s'ouvre sur le grand écran : tout de suite s'il est en direct ou terminé, au coup d'envoi
  sinon). Dépendance : `pywebpush`.
- **API** : `GET /api/push/key`, `POST /api/push/subscribe` (`fav` : « My team's games »), `POST /api/push/unsubscribe`,
  `POST /api/push/test` (« Send a test », une fois par 10 s), `GET /api/push/bells`, `POST /api/push/bell`.
- **Variables Railway** (posées le 12/10, **ne jamais les changer** : cela couperait tous les abonnements) :
  `GC_VAPID_PUBLIC`, `GC_VAPID_PRIVATE`, `GC_VAPID_SUBJECT`. Sans elles : pas de rappel (Réglages le dit).
  Tests : `GC_PUSH_FAKE=1` (envois notés, rien ne part), `GC_PUSH_LOOP=0` (boucle arrêtée), `GC_PUSH_TICK` (secondes).
- **Site** : Réglages → **Notifications** (activer sur cet appareil, « My team's games », « Send a test », explication
  iPhone) ; cloche 🔔 sur chaque match à venir du calendrier. La demande d'autorisation ne vient qu'après un geste. À la
  connexion à un compte, l'appareil le suit ; à la déconnexion, ses rappels s'arrêtent.
- **Tests** : `moteur/tests/test_rappels.py` (fenêtre, équipe favorite, cloches, playoffs, doublons, abonnement refusé,
  texte), `outils/site/test_rappels.js` (groupe site : fichiers de l'application, Réglages, cloche, rappels envoyés par le
  serveur, `?watch=`, mobile 390 px). La réception réelle se vérifie sur un appareil avec « Send a test ».

### 45. Ligues privées entre amis (bloc 2, étape 7 — 12/10/2026)
**Décisions de Guillaume (12/10)** : comptes seulement ; classement de la semaine et de la saison (les mêmes mesures que
le classement général) ; un onglet **Leagues** à part dans la barre de gauche ; 50 membres par ligue, 10 ligues par compte.
- **Serveur** (`serveur.py`) : tables `leagues` (nom, code, créateur) et `league_members`. Un compte crée une ligue et
  reçoit un **code** de 6 caractères (sans 0/O ni 1/I) ; on rejoint avec le code ou le lien `/?join=CODE`. Le créateur
  renomme, retire un membre, change le code (l'ancien lien ne marche plus) et supprime ; tout membre peut partir (le
  créateur parti, la ligue passe au membre le plus ancien ; vide, elle disparaît). Codes faux en série refusés (10 par
  joueur, 40 par adresse en 15 min). Classement : solde de la semaine / gains nets de la saison, tous les membres (ceux
  qui n'ont pas parié viennent après, sans rang) ; réservé aux membres.
- **API** : `GET /api/leagues`, `POST /api/leagues/create`, `GET /api/leagues/preview` (le lien d'invitation, sans compte
  aussi), `POST /api/leagues/join`, `…/leave`, `…/rename`, `…/code`, `…/kick`, `…/delete`, `GET /api/leagues/{id}/standings`.
- **Site** : onglet **Leagues** (« Leagues » dans la recherche sur mobile) — mes ligues, créer, rejoindre avec un code,
  code et lien à partager (partage du téléphone ou copie), classement Week / Season, gestion (créateur) ou départ (avec
  confirmation). Le lien `?join=CODE` ouvre l'invitation ; sans compte, on crée son compte et on rejoint tout de suite.
- **Tests** : `moteur/tests/test_ligues.py`, `outils/site/test_ligues.js` (groupe site).

### 46. Visibilité : vidéos pour les réseaux et référencement (bloc 2, étape 8 — 12/10/2026)
**Décisions de Guillaume (12/10)** : l'action du jour (la plus belle, une décision folle, une action incroyable) et le
résumé d'un match en 2 à 3 minutes ; le son du stade seulement (la musique se met sur le réseau) ; automatique pour
l'action du jour et pour le plus beau match de la semaine, à la demande aussi ; pas d'outil de mesure ajouté (Google
Search Console suffit).
- **Choix** (`outils/video/choisir.py`, bibliothèque standard, rien d'aléatoire) : chaque action est notée — bascule de
  la probabilité de victoire, touchdown (sur retour : plus), perte de balle, gain ou retour de 40 yards et plus,
  **« décision folle »** (4e essai tenté et réussi dans son camp ou avec 4 yards et plus à faire), 2 points réussis,
  field goal de 55 yards et plus ; ×1,5 dans les 2 dernières minutes et en prolongation (« game-winning » si elle fait
  basculer le match). **Action du jour** : la mieux notée des matchs du jour (heure de Bruxelles). **Plus beau match** :
  bascules cumulées, écart final serré, prolongation, remontée, playoffs. **Résumé** : tous les scores, les pertes de
  balle et la dernière action, complétés par les plus grosses bascules jusqu'à ≈ 2 min 30 (19 actions environ).
- **Rendu** (`outils/video/faire_video.py` + `filmer.js`) : le vrai site tourne en local (crochet de test) ; Chromium
  filme le grand terrain du replay en **1080×1920** (vertical : TikTok, Reels, Shorts), avec un bandeau en haut (match),
  un en bas (essai, horloge, texte de l'action) et des cartons (ouverture, fin de quart-temps, score final,
  snapline.live). L'action du jour passe à vitesse normale puis au **ralenti**. Son : les sons du stade du site
  (`audio/manifest.json` : ambiance, snap, coup de pied, réactions selon l'action, sifflet, klaxon), calés sur le snap
  et le résultat filmés, mixés par ffmpeg (−16 LUFS, 48 kHz). Sortie : `videos/<nom>.mp4`, `.txt` (légende anglaise
  avec mots-dièse, prête à coller) et `.json` (ce qui a été choisi).
  ```
  python outils/video/faire_video.py action [--jour AAAA-MM-JJ]       # action du jour (défaut : la journée qui finit)
  python outils/video/faire_video.py resume [--match w3-r91]          # résumé court ≈ 60 s (défaut : le plus beau match)
  python outils/video/faire_video.py resume --long [--match w3-r91]   # résumé long, 2 à 3 min (à la demande seulement)
  python outils/video/faire_video.py action --meilleure               # la plus belle action jusqu'ici (matchs terminés)
  python outils/video/faire_video.py presentation                     # « What is Snapline? » (≈ 20 s, 3 actions)
  python outils/video/faire_video.py joueur [--semaine data/weeks/…]  # le joueur de la semaine (≈ 22 s)
  python outils/video/faire_video.py champion [--semaine …]            # le champion de la Grand Final (≈ 28 s)
  python outils/video/faire_video.py chiffres [--semaine …]            # le match hors norme de la semaine (≈ 40 s)
  python outils/video/faire_video.py franchise [--semaine …]           # la franchise de la semaine (≈ 25 s)
  ```
  Il faut Python (fastapi, uvicorn), Node + Playwright avec Chromium, et ffmpeg. Tournage en local (4 cœurs) : ≈ 4 min
  pour une action, ≈ 12-15 min pour un résumé court (sur GitHub, à 2 cœurs : compter ≈ 1,5×).
- **Format TikTok (étape 8.2, 13/10)** : l'action du jour **s'ouvre sur l'action** (plus de carton fixe ; la 1re image,
  qui sert de couverture, montre déjà le terrain), avec l'**enjeu** en grand en haut (`choisir.enjeu` : « Tied 31–31 ·
  0:14 left », « AXM down 28–31 · 1:02 left », « Overtime · … », « 4th & 6 · own 35 », sinon score et horloge ; rien
  sur le résultat) ; au ralenti, la **bascule** de probabilité de victoire (`choisir.bascule` : « AEG win probability ·
  26% → 81% ») ; carton final de 2 s « Watch the next game live · snapline.live ». ≈ 20 s. **Zones sûres** : rien
  d'important dans les ≈ 215 px du haut, les ≈ 400 px du bas et les ≈ 140 px de droite (interface de TikTok, Reels,
  Shorts) ; terrain de 500 à 1 575 px, **resserré à 46 yards** (70 sur le site : joueurs ≈ 1,5× plus gros), tableau de
  score du site masqué (le résumé affiche le score en haut, action par action). **Légende** (`.txt`) : trois blocs à
  copier — TikTok, Instagram, YouTube Shorts (titre de 100 caractères au plus avec `#Shorts`) —, l'accroche en 1re
  ligne, une question selon l'action, 4-5 mots-dièse ; **aucun mot de paris** (« gamble » devient « go-for-it » ; un
  test le vérifie). **« Best play so far »** : `faire_video.py action --meilleure` — la plus belle action de toutes les
  semaines, **parmi les matchs terminés** (coup d'envoi + 2 h : la semaine en cours est calculée d'avance) ; dans le
  workflow, type `meilleure`.
- **Qualité (étape 8.3, 13/10)** : avant, le navigateur était filmé en temps réel par son « screencast », en **432×768**
  agrandi à 1080×1920, et le site baissait de lui-même la résolution du terrain (qualité adaptative : 2× → 1,5× → 1×)
  parce que la machine sans carte graphique « ramait ». Désormais : **tournage image par image** — l'horloge de la page
  est pilotée (`page.clock`, Playwright), elle avance de **1/60 s** entre deux images, quelle que soit la vitesse de la
  machine (mouvement régulier, son calé à l'image près) ; Chromium dessine **nativement à × 2,5**
  (`--force-device-scale-factor`) : images **1080×1920** sans agrandissement ; terrain dessiné à × 2,5 avec ses halos,
  sans qualité adaptative (crochet de test `__gc.fx`, dans `serveur.py` : seulement avec `GC_TEST_HOOK=1`, le site
  public ne change pas). Encodage H.264 High 4.2, **60 images/s**, `crf 17`, `preset slow`, `tune animation`.
- **Résumé court (étape 8.3)** : `faire_video.py resume` (le défaut ; post épinglé n° 3) — « Game in 60 seconds » :
  chaque touchdown (y compris sur retour), chaque perte de balle, les field goals des 2 dernières minutes et de la
  prolongation, la dernière action ; d'abord les scores, au plus ≈ 55 s d'actions (10 actions), 6 au moins
  (`choisir.resume_court`) ; s'ouvre sur la 1re action, le score en haut, sans carton de quart-temps ; carton final
  « Final … » + snapline.live. Le **résumé long** (2 à 3 min) ne se fait plus qu'à la demande (`--long`, type `long`) :
  les replays du site sont faits pour ça, les réseaux ne reçoivent que des formats courts (choix du 13/10).
- **« What is Snapline? » (étape 8.3)** : `faire_video.py presentation` (post épinglé n° 1, ≈ 20 s) — trois actions de
  trois matchs terminés (`choisir.trois_actions` : le plus beau touchdown, la plus belle perte de balle, le plus beau
  4e essai tenté), une phrase en haut de chacune (« 24 teams. 24 AI coaches. », « Every game simulated live », « A full
  season every week »), puis « Free to watch · snapline.live ».
- **Adresse visible (étape 8.4 bis, 13/10)** : sans lien cliquable sur TikTok avant 1 000 abonnés, l'adresse doit se
  lire : badge « snapline.live » (logo du site) au-dessus du texte de l'action pendant toute la vidéo (le bas de
  l'écran est sous la légende du réseau), « SNAPLINE.LIVE » sous le texte des cartons, carton final « Type it in your
  browser » ; le `.txt` a un bloc **Pinned comment (TikTok)** : le commentaire à épingler sous chaque vidéo.
- **Joueur de la semaine et champion (étape 8.6 a, 13/10)** : carton de **statistiques** aux couleurs de l'équipe
  (couleurs du site, `--t-<équipe>`), gros chiffres qui montent de 0 à leur valeur en 0,8 s (horloge pilotée : même
  rendu à chaque tournage). `faire_video.py joueur` (≈ 22 s) — le meilleur joueur de la semaine (une semaine = une
  saison) au **score fantasy** (`choisir.score_fantasy` : passe yards / 25 + 4 par TD − 2 par interception ; course et
  réception yards / 10 + 6 par TD + 0,5 par réception ; défense plaquage 1, sack 4, interception 6 ; field goal 3),
  matchs terminés seulement ; 4 chiffres selon le poste, puis ses 3 plus belles actions (touchdown ou gain de 15 yards
  qu'il porte ou lance, interception / sack / fumble en défense). `faire_video.py champion` (≈ 28 s) — après la Grand
  Final seulement : score de la finale, bilan de la saison régulière, titres de tous les temps, puis ses 4 plus belles
  actions des demi-finales et de la finale. Un match est « terminé » 1 h après son coup d'envoi (avant : 2 h ; la
  Grand Final du dimanche 22 h doit être finie au tournage de 22 h 30 UTC, même l'hiver).
- **Match hors norme et franchise (étape 8.6 b, 13/10)** : `faire_video.py chiffres` (≈ 40 s) — le match de la semaine
  (matchs terminés) qui bat un **record de tous les temps** au moment où il est joué (total des deux équipes, puis
  points d'une équipe, puis écart ; égaler ne suffit pas), sinon le plus gros total s'il atteint **100 points**
  (`choisir.match_hors_norme`, depuis les résultats du calendrier) ; carton du chiffre et du record d'avant, puis les
  actions du score en rafale (touchdowns d'abord, 8 au plus), puis le score final. Pas de match hors norme : pas de
  vidéo, sortie normale. `faire_video.py franchise` (≈ 25 s) — la franchise de la semaine, **ordre fixe** : les 24
  équipes par abréviation, une par semaine depuis la première semaine enregistrée (`choisir.franchise_de_la_semaine`) ;
  carton palmarès (saisons, bilan, titres, Grand Finals ; conférence, division, coordinateurs IA — le style et
  l'identité de la bible sont en français, la vidéo en anglais ne les montre pas), carton du **joueur légendaire**
  (meilleur score fantasy sur ses saisons avec elle, `moteur/histoire.py`), ses 2 plus belles actions de tous les
  temps.
- **Habillage « AI vs AI » (20/10/2026)** — **Décisions de Guillaume (20/10)** : refaire les vidéos (terrain tourné et
  rogné avec « Bigger field », qualité pas assez propre), plus dynamiques, plus « UGC » à la façon des médias sportifs,
  centrées sur les **agents IA qui jouent les matchs**, aux couleurs du site ; style validé sur un prototype de l'action
  du jour, puis appliqué à tous les formats.
  - **Cause du défaut** : sur un téléphone en portrait, « Bigger field » fait pivoter le match ; la vidéo le cliquait.
    Désormais la vue normale est forcée (`gc-theater-v1 = 0`, bouton relâché s'il est enfoncé) et un **garde-fou**
    arrête le tournage si le terrain est tourné, plus haut que large ou déplacé (`verifier`, à chaque match ouvert).
  - **Look du site** : thème sombre, fond en halos, polices Big Shoulders Display / Manrope / Azeret Mono, couleurs
    des équipes (`--t-<équipe>`), dégradé de la marque (cyan → violet → rose), panneaux en verre ; en haut un kicker
    « AI vs AI · … » à point rouge, le titre qui apparaît mot par mot ; **score bug** aux couleurs des deux équipes
    au-dessus du terrain (le titre du résumé et du match hors norme devient l'affiche : le score est dans le bug).
  - **Le journal de l'IA** (panneau sous le terrain, dans la zone sûre) : « AI OC <coordinateur> » de l'attaque, puis
    jusqu'à 3 lignes tapées à la machine avec curseur, tirées du GameFeed — 4e essai (probabilité de victoire en
    tentant / en bottant), lecture de la boîte et audible, « DEF AI keyed on the run (…) » et tendance cassée (étape
    5), l'appel (concept, formation, couverture) ; la **lecture du QB** (cible n° x, couverture, temps de lancer,
    pression) ne s'écrit qu'au snap ; chaque ligne tient sur une ligne (la police rétrécit, polices chargées avant
    la mesure) ; barre de probabilité de victoire qui bascule au résultat, score du bug qui saute quand il change.
  - **Dynamique** : le mot du résultat en gros (« TOUCHDOWN », « PICKED OFF », « +34 », « CONVERTED »…) avec flash,
    zoom et secousse du terrain et un impact sonore (`hit`) ; au ralenti (0,5×), l'avant-snap est sauté ; cartons
    animés (entrée, chiffres qui montent). Animations sur `requestAnimationFrame` sous horloge pilotée (même rendu à
    chaque tournage).
  - **Qualité** : `crf 14`, débit max 24 Mbit/s, image clé toutes les secondes (≈ 4 Mbit/s au lieu de 0,7) ; action
    du jour ≈ 21 s (33 avant), tournage ≈ 2 min (8 avant). **Couverture** : `videos/<nom>-cover.jpg` (image à 1,2 s :
    titre posé, terrain visible), à choisir comme couverture sur TikTok.
  - **Textes** : kickers « AI vs AI · play of the day / best play so far / game in 60 seconds / player of the week /
    road to the title / franchise story », « every call made by an AI coach », présentation « No human calls a single
    play », carton final « 24 AI coaches · 1 league · live » ; toujours **aucun mot de paris** (test).
- **Automatique** : `.github/workflows/videos.yml` (« Vidéos ») tous les soirs à 22 h 30 UTC — l'action du jour ; le
  dimanche, en plus, le **résumé court** du plus beau match de la semaine, le **champion** et le **joueur de la
  semaine** ; le mercredi, le **match hors norme** (s'il y en a un) ; le vendredi, la **franchise** (limite du job :
  90 min). Les vidéos ne vont
  **pas** dans le dépôt : onglet Actions → l'exécution → **Artifacts** → `videos-<jour>` (zip, gardé 30 jours), puis
  publication à la main. À la demande : Actions → « Vidéos » → *Run workflow* (type `action`, `resume`, `long`,
  `meilleure`, `presentation`, `joueur`, `champion`, `chiffres` ou `franchise` ; jour, match).
- **Référencement** : titre et description en anglais, adresse canonique `https://snapline.live/`, Open Graph et Twitter
  (aperçu des liens partagés, image `/og.png` 1200×630 faite par `outils/site/faire_og.js`), JSON-LD `WebSite`,
  `/robots.txt` (tout sauf `/api/`) et `/sitemap.xml`. Texte **« What is Snapline? »** en bas de l'accueil (lisible par
  les moteurs). Bouton **Share** sur le grand écran d'un match de la saison : feuille de partage du téléphone, sinon le
  lien `/?watch=<match>` est copié (il rouvre ce match).
- **Icône de l'onglet et de Google (favicon, 14/10)** : le logo sur son **dégradé** (celui de l'en-tête, de `/og.png`
  et de TikTok), déclaré dans la page d'accueil et `/legal` (`<link rel="icon">` : `/favicon.ico` 16-32-48,
  `/icons/favicon.svg`, `/icons/favicon-192.png`), fait par `node outils/site/faire_favicon.js` (à relancer seulement
  si le logo change). L'icône de l'**écran d'accueil** du téléphone (`icon-180/192/512`, manifeste) reste **bleu-vert**
  (choix du 14/10). Google remplace son globe après un nouveau passage : Search Console → *Inspection de l'URL* →
  `https://snapline.live/` → *Demander l'indexation* (quelques jours, parfois quelques semaines). Test :
  `moteur/tests/test_favicon.py`.
- **Google Search Console** (à faire une fois, par Guillaume) :
  1. search.google.com/search-console → *Ajouter une propriété* → **Domaine** → `snapline.live` ; Google donne un
     enregistrement `google-site-verification=…`.
  2. Cloudflare → `snapline.live` → **DNS** → *Add record* : type **TXT**, nom `@`, contenu = la valeur donnée par
     Google → *Save* ; puis *Valider* dans Search Console (quelques minutes, parfois plus).
  3. Search Console → **Sitemaps** → `sitemap.xml` → *Envoyer*. Puis *Inspection de l'URL* → `https://snapline.live/`
     → *Demander l'indexation*.
  Variante sans DNS : propriété **Préfixe d'URL** + méthode « balise HTML » : mettre la valeur `content` de la balise dans
  la variable Railway `GC_GOOGLE_VERIFY` (le serveur l'ajoute à la page).
- **Tests** : `moteur/tests/test_videos.py` (notes, décision folle, fin de match, bandeaux, sons ; action du jour, plus
  beau match et résumé sur la dernière semaine ; étape 8.2 : enjeu, bascule, légendes, aucun mot de paris, « Best play
  so far » sans match à venir ; étape 8.3 : résumé court, « What is Snapline? » ; étape 8.6 a : score fantasy, joueur
  de la semaine, champion après la finale seulement, titres ; étape 8.6 b : record battu ou 100 points, franchise de la
  semaine, joueur légendaire), `outils/site/test_visibilite.js` (groupe site : balises, robots, plan
  du site, image, texte d'accueil, Share sur téléphone et ordinateur, lien `?watch=`).

### 47. Publicités : Google AdSense, consentement, mentions et page légale (étape 7 — 13/10/2026)
**Décisions de Guillaume (13/10)** : régie **Google AdSense** ; emplacements **mi-temps du grand écran, accueil, bas des
onglets** ; consentement par l'**outil gratuit de Google** (Confidentialité et messages, certifié IAB TCF v2.2) ; page
**Privacy** et **`/ads.txt`**. Repris du plan du 03/10 (`Publicites_plan.md`) : mention permanente « argent fictif ·
aucun gain réel · 18+ », page de règles, mentions légales, blocage des publicités pour les jeux d'argent (interdites en
Belgique depuis le 01/07/2023), emplacements de taille fixe, jamais sur le terrain ni sur les cotes.
- **Rien ne change tant que `GC_ADSENSE_CLIENT` n'est pas posé** : aucun script de régie, aucun emplacement,
  `/ads.txt` absent (404). La mention et la page légale, elles, sont là tout de suite.
- **Variables Railway** : `GC_ADSENSE_CLIENT` (identifiant d'éditeur, `ca-pub-` + 16 chiffres : balise
  `google-adsense-account` et script AdSense dans le `<head>`, `/ads.txt` = `google.com, pub-…, DIRECT,
  f08c47fec0942fa0`) ; `GC_ADSENSE_SLOTS` (blocs d'annonces « display » créés dans AdSense, un par emplacement :
  `half=…,home=…,page=…`) — un emplacement sans bloc n'affiche rien. Mentions légales : `GC_EDITEUR` (nom),
  `GC_EDITEUR_ADRESSE` (adresse), `GC_CONTACT` (e-mail) ; sans elles, la page dit « not set ».
- **Emplacements** (site, `adShow` / `adHTML` / `adPush`) : **accueil** (sous Power rankings / Top agents, au-dessus de
  « What is Snapline? »), **bas des onglets** Schedule, Standings, Teams, History (un seul bloc, `page`) ; **mi-temps**
  du grand écran (`BRK_SLOT.half`, écran complet seulement : ni les tuiles, ni les fins de quart-temps, ni le terrain
  pendant le jeu). Taille fixe : 728×90 si la place le permet, sinon 320×100 (mobile, mi-temps) ; la place est réservée
  avant l'arrivée de l'annonce (rien ne bouge pendant le direct). Libellé « Advertisement ». Aucun bloc dans Live
  board pendant un match, le bulletin, My bets, Leagues, Settings. Un bloc n'est demandé qu'une fois par page (en
  changeant d'onglet, il reste) ; la mi-temps en demande un à chaque écran de mi-temps.
- **Mention et pages** : pied de page sur tous les onglets « **Play money · No real winnings · 18+** », lien « Rules,
  privacy & legal », bouton « **Privacy choices** » (rouvre le message de consentement de Google ; seulement avec
  AdSense) ; phrase 18+ et lien dans « What is Snapline? ». Page **`/legal`** (`static/legal.html`, anglais, thème clair
  / sombre) : règles (argent fictif, 18+, aide : aideauxjoueurs.be / gokhulp.be), politique de confidentialité (ce que
  le serveur garde : clé de joueur, compte et mot de passe haché scrypt, paris, équipe favorite, ligues, rappels,
  journaux ; le stockage du navigateur ; publicité et consentement ; droits RGPD, APD), mentions légales (éditeur des
  variables, hébergeur Railway). Ajoutée au plan du site.
- **À faire par Guillaume dans AdSense** (une fois le compte ouvert) : ajouter le site `snapline.live` ; **Confidentialité
  et messages → RGPD** : créer et publier le message de consentement (EEE, Royaume-Uni, Suisse) ; **Contrôle des
  annonces → Catégories sensibles** : bloquer « Jeux d'argent et paris » (et, au choix, les autres catégories
  sensibles) ; créer 3 blocs d'annonces « Display » à taille fixe (noms : `half`, `home`, `page`) et donner leurs
  numéros (`data-ad-slot`). Google examine le site (de quelques jours à quelques semaines) ; le contenu « paris en argent
  fictif » peut être refusé — la page `/legal` et la mention 18+ répondent aux questions habituelles.
- **Tests** : `moteur/tests/test_publicites.py` (variables, `/ads.txt`, `/legal` échappée, plan du site),
  `outils/site/test_publicites.js` (groupe site : deux serveurs, sans et avec AdSense ; script de Google remplacé par un
  bouchon local ; emplacements par onglet, tailles, place réservée, mi-temps, mobile, mode sombre, `/legal`).

### 48. Promotion sur les réseaux (étape 8 — 13/10/2026)
Plan (compte, rythme, formats, mesure) : `programme/Promotion.md` à la racine du dépôt. Les vidéos viennent du workflow
« Vidéos » (section 46) et se publient à la main.
- **Photo de profil** : `outils/promotion/photo_profil.png` (1080×1080, le logo du site sur son dégradé ; le réseau
  l'affiche en rond). À refaire seulement si le logo change : `node outils/promotion/faire_profil.js` (Playwright).
- **Vidéo « vitrine »** (04/11/2026, demande de Guillaume : la même vidéo qu'un reel de démo d'interface, avec
  snapline.live) : `bash outils/promotion/vitrine/faire_vitrine.sh [sortie]` → `snapline_vitrine_9x16.mp4`
  (1080×1920) et `snapline_vitrine_16x9.mp4` (1920×1080), ≈ 17 s, 30 images/s, dans `videos/` (non versionné).
  Le site réel est filmé image par image (`tourner.js` : serveur local à l'heure `VITRINE_AT`, horloge de la page et
  animations CSS pilotées, caméra virtuelle) : Live Now → zoom sur le match Prime Time en direct → clic → grand écran
  → Standings → Ranking → Teams → retour à Live Now ; puis `carton.js` (logo + « snapline.live ») et `monter.py`
  (recadrage sous-pixel, transitions floues, musique originale du site `final_drive` + « whoosh » et clic). Solde,
  ticket, cotes et marchés masqués (jamais de paris à l'image). ≈ 20 min ; `DRY=1 node …/tourner.js P /tmp/x` vérifie
  les sélecteurs en une minute (serveur lancé).

### 49. Fin de match dans le grand écran (14/10/2026)
**Demande de Guillaume (14/10)** : une fois un match terminé dans le grand écran, en direct ou en replay, laisser le
résultat et les statistiques jusqu'à ce que l'on quitte le grand écran ; ne pas relancer le replay.
- **Constat** : le direct et les replays ouverts depuis le calendrier restaient déjà sur l'écran final (vérifié :
  3 min en direct ; `test_pauses.js`). Seul le match **« Prime Time » de l'accueil** (replay en boucle sur sa tuile)
  recommençait à zéro 12 s après le coup de sifflet final (`RP_FINAL`) quand il était ouvert en grand écran.
- **Correctif** (`stepReplay`) : dans le grand écran, un match terminé reste sur son écran final (résultat, joueur du
  match, statistiques), le replay s'arrête ; à la fermeture du grand écran (`closeModal`), la tuile Prime Time reprend
  sa boucle au début. Le bouton lecture de l'écran final relance toujours le replay si on le demande. La cellule 427 du
  notebook n'a pas de grand écran : rien n'y change.
- **Test** : `outils/site/test_fin_de_match.js` (groupe site de `tests_navigateur.sh`).

### 50. Statistiques d'audience : Cloudflare Web Analytics (14/10/2026)
Pour mesurer l'audience réelle (visiteurs uniques, pays, pages, sources) avant de décider des offres payantes.
Cloudflare Web Analytics ne pose **aucun cookie** et n'identifie pas les visiteurs : pas de consentement à demander.
- **Rien ne change tant que `GC_CF_ANALYTICS` n'est pas posé.** Avec lui, le script
  `static.cloudflareinsights.com/beacon.min.js` est ajouté dans le `<head>` de `/` et de `/legal`.
- **Obtenir le jeton** : dash.cloudflare.com → *Analytics & Logs* → *Web Analytics* → *Add a site* → `snapline.live` →
  choisir l'installation par **JS snippet** (pas l'injection automatique, pour ne pas compter deux fois) → copier la
  valeur `token` (32 caractères hexadécimaux) → variable Railway `GC_CF_ANALYTICS`. Un jeton mal formé est ignoré.
- La page `/legal` décrit ces statistiques (section *Audience statistics* et *Services we use*).
- Tests : `moteur/tests/test_publicites.py` (`test_statistiques_cloudflare`).

### 51. Onglet « Ranking » : classement des joueurs de la semaine, poste par poste (14/10/2026)
Demande de Guillaume (14/10) : le classement de la fiche joueur (« Season rank ») pour tous les postes, sur la semaine en
cours seulement (History › Records garde toutes les semaines).
- **Site** : bouton **Ranking** dans la barre latérale (sous Standings ; « Ranking » dans la recherche sur mobile). Un
  onglet par poste — QB, RB, WR, TE, EDGE, DT, LB, CB, S, K — classé dans la statistique du poste : yards à la passe (QB),
  à la course (RB), en réception (WR, TE), sacks (EDGE, DT), plaquages (LB, CB, S), field goals réussis (K). Colonnes
  utiles du poste ; un joueur qui a joué sans rien dans la statistique clé est en bas, sans rang (« — »). Un clic sur
  une ligne ouvre la fiche joueur.
- **Mise à jour** : match par match, dès qu'un match se termine (pas seulement à 22h15) ; calcul dans la page, depuis
  les GameFeed déjà chargés (`seasonAgg`, comme « Season leaders »), rien de nouveau côté serveur.
- **Fiche joueur** : « Season rank » compte maintenant **parmi les joueurs du même poste** (avant : tous postes
  confondus, p. ex. des QB et des WR dans les yards à la course), pour donner le même rang que l'onglet ; les kickers ont
  aussi le leur (field goals).
- **Tests** : `outils/site/test_classement.js` (groupe site : barre latérale, onglets, rangs et stat clé décroissante,
  meilleur QB = leader de History calculé par le serveur, fiche joueur au même rang, recherche, mobile 390 px).

### 52. History part de la semaine 2 (14/10/2026)
Demande de Guillaume (14/10) : la semaine 1 n'avait que 4 franchises, qui ont donc joué une saison de plus que les 20
autres — titres, bilans de franchise, records et carrières en étaient faussés.
- **Serveur** : `league_history` (`serveur.py`) ne prend que les semaines d'index ≥ `HIST_DEPUIS` (variable
  `GC_HIST_DEPUIS`, **défaut 2** ; `1` pour tout reprendre). Tout ce qui est calculé à partir de plusieurs semaines suit :
  Seasons, Franchises (titres, finales, bilans de toujours), Records (un match, une saison, carrière) et la section
  Career de la fiche joueur (lignes, total, rang de toujours). `/api/league/history` renvoie `since_week`.
- Rien n'est supprimé : `data/weeks/week_2026-09-28` reste sur le disque, la semaine 1 n'est simplement plus comptée.
- Ranking, Season leaders et « Season rank » de la fiche joueur ne portaient déjà que sur la semaine en cours.
- **Site** : l'en-tête de History dit « counted from week 2 (week 1 had only 4 franchises) » ; les notes « All weeks »
  deviennent « From week 2 ».
- **Tests** : `outils/site/test_histoire.js` (une saison par semaine à partir de la 2, aucun record, titre ni ligne de
  carrière de la semaine 1, en-tête).

### 53. Horloge réelle et valeur des décisions (notebook 12.2 quaterdecies, 14/10/2026 — allumées)
Feuille de route : « moteur plus intelligent », idées 1 et 2. Modules `moteur/horloge.py` et `moteur/valeur.py` (tests
`test_horloge.py`, `test_valeur.py`), cellule **12.2 quaterdecies** du notebook. **Décision de Guillaume (14/10)** :
quarts-temps de 15 min, retransmission ≈ 18 min, 4e essai tel quel mais réaliste selon la situation du match.
**Allumés** ; `GC_HORLOGE=0` / `GC_VALEUR=0` : moteur d'avant à l'identique (contrôlé) ; `GC_QUART` : longueur du
quart-temps (900).
- **Horloge réelle** : l'horloge tourne entre les actions (huddle 36 s, hurry-up 16 s, tuer l'horloge 40 s, ± le tempo du
  coordinateur) ; elle s'arrête sur une passe incomplète, un changement de possession, une sortie du terrain dans les
  2 dernières minutes du Q2 et les 5 dernières du Q4, l'avertissement des 2 minutes, un temps mort ; temps morts (3 par
  mi-temps) de l'équipe menée et de l'attaque en fin de Q2 ; genou (victory formation, fin de Q2 dans son camp) ; spike ;
  « fire drill » (l'unité de field goal entre en courant). Le temps entre deux actions est compté dans la durée de
  l'action qui précède : le GameFeed garde une horloge continue (audit inchangé).
- **Valeur des décisions** : points attendus et probabilité de victoire mesurés sur 597 matchs du moteur ; 4e essai
  (jouer / field goal / punt) partout sur le terrain, au meilleur choix à un biais d'identité près (agressivité du
  coordinateur, prudence dans son camp). **Situation du match** : menée, l'équipe perd sa prudence au fil du dernier
  quart-temps (en prolongation, aucune) ; l'équipe qui a déjà gagné garde la règle d'avant (garbage time) ; dans les
  dernières secondes, l'équipe menée suit la fin de période (section 22, action par action : « il faut un touchdown ») ;
  un field goal choisi par la fin de période est gardé. Correctif : la fin de période jouait tous les 4e essais d'une
  équipe qui mène (elle ne voit pas le ballon rendu) — c'est maintenant la valeur qui décide.
- **GameFeed** (additif) : `play.clock` (`runoff`, `stop`, `timeout`, `oob`, `timeouts`), `play.fourth_down` (`choice`,
  `model`, `wp`, `conversion`, `bias`, `reason`), `call.play_id` `KNEEL` / `SPIKE`, `game.clock_model`. **Site** :
  « goes for it on 4th (…) », « timeout VEC », « two-minute warning » dans le play-by-play (`rpClockNote`, cellule 427
  comprise). Le site lit déjà la longueur du quart-temps dans le GameFeed (`quarter_seconds`).
- **Mesures** (552 à 1 104 matchs, 24 franchises ; retransmission = actions × 6,5 s + pauses) :

  | | Moteur actuel (quarts de 3 min) | Horloge réelle + valeur (quarts de 15 min) |
  |---|---|---|
  | Actions offensives · points · drives | 130,6 · 54,2 · 22,6 | 134,2 · 54,9 · 23,1 |
  | Retransmission moyenne (5 % – 95 %) | 18,1 min (15,6 – 20,7) | 18,4 min (15,9 – 21,4) |
  | Genoux · spikes · temps morts / match | 0 · 0 · 0 | 1,9 · 0,5 · 6,5 |
  | Q4, attaque qui tue l'horloge : passes | 44 % | 38 % |
  | 4e et 1 entre ses 30 et le milieu : joués | 42 % | 44 % (AEG 6 % … GMB 100 % sur 4e et 1-3) |
  | 4e et 4-6 entre les 35 et les 10 adverses : joués | 18 % | 47 % |
  | Dernière action d'un Q2 / Q4 à portée : field goal | 75 / 266 | 75 / 239 |
  | Calcul | 229 ms / match | 251 ms / match (+ 10 %) |

  Calibration (1 104 matchs, tolérances de `rapport_calibration.py`) contre le moteur actuel : tout dans les tolérances
  sauf yards / course − 0,22 (± 0,2) — les genoux comptent comme des courses de − 1 yard ; hors genoux − 0,02.
  Molette de la durée : huddle 28 s -> 154 actions, 20,9 min, 59 points ; 36 s -> 18,4 min ; 46 s -> 114 actions,
  15,8 min, 44 points. Variante écartée : l'horloge réelle dans des quarts de 3 min (× 0,2) -> 80 actions, 11,5 min,
  31 points (toutes les stats et les records d'un match baissent de 40 %).
- **Cotes en direct (13.4, garde-fou 4)** : avec les paramètres V21, la fin de match gérée faisait mentir le modèle
  (extrêmes ± 0,071, outsiders en direct + 31 %). Même modèle, paramètres `LIVE_*` ré-ajustés quand l'horloge est
  allumée (13.1 ; maximum de vraisemblance sur 1 433 matchs, graines 3 100 000 +) : 13.4 (graines 4 000 000 +, 50
  simulations par affiche) ✅ extrêmes ± 0,023, écart moyen 0,028, outsiders + 1,2 % (90 % : − 8,7 % à + 12,1 %).
- **Semaine du 19/10 produite** (`generer_semaine.py`, notebook complet, sur une copie de `data/`) en **29,5 min** (machine
  de 4 cœurs ; étape 6 : 32 min) ; `audit_moteur.py` : **0 anomalie bloquante** (alertes : seulement celles, déjà connues,
  de la semaine 1). 279 matchs, quarts de 15 min, retransmission 18,7 min en moyenne (14,8 – 23,8), 57,1 points ;
  par match : 1,8 genou, 0,6 spike, 6,2 temps morts, 4e essais 3,5 joués / 1,8 field goal / 5,0 punts.

### 54. Bloc F — intelligence du jeu de course (notebook 12.2 quindecies, 14/10/2026 — allumé)
Feuille de route : « moteur plus intelligent », idée 3. Module `moteur/course.py` (tests `test_course.py`), cellule
**12.2 quindecies** ; interrupteur `GC_BLOC_F=0` : moteur d'avant à l'identique (contrôlé).
- **Constat** (552 matchs, 28 711 courses, horloge réelle) : la course était résolue au niveau de l'équipe ; contre
  BOX_STACK 2,5 yards et 33 % de courses bloquées, contre tout le reste ≈ 6,7 yards (± 2 yards de l'intention
  défensive) ; inside 5,3 · gap 5,7 · outside 5,4 ; un WR sur jet sweep courait comme le RB1 ; ni les lignes au point
  d'attaque, ni le profil du porteur ne pesaient.
- **Ce que fait le bloc F** : boîte (5-9 défenseurs : formation, appel, paquet, front) ; côté choisi par l'attaque (le
  meilleur duel, 65 %) ; duels de ligne au point d'attaque par rapport à la moyenne de chaque ligne ; front contre la
  classe de course ; trou ouvert / étroit / fermé ; lecture du porteur (cutback, rebond, bloqué) ; contact (plaqueur
  crédité = défenseur au contact, yards après contact) ; RB2 contre RB1. **Profils, jamais niveaux** : le niveau est dans
  les notes d'unité du tirage du moteur (une première version comptait la puissance et le tackling en absolu : MNL
  montait à 76 % de victoires).
- **Mesures** (mêmes graines) : contre BOX_STACK 2,5 → 4,1 yards, contre Cover 3 6,7 → 5,9 ; boîte de 6 → 8 :
  6,6 → 4,6 ; 3e et 11+ : 7,3 → 5,9 ; courses bloquées 16 % → 15 %, 10+ 20 % → 19 % ; trou ouvert 6,9 · fermé 4,5
  (cutback 6,6 · bloqué 2,8). Calibration (1 104 matchs, contre le moteur sans bloc F) : tout dans les tolérances
  (yards / course + 0,04, points + 0,02). Équilibre (4 416 matchs) : 39,8 – 59,8 % (sans : 40,1 – 56,4 %).
  Calcul : + 5 % par match.
- **Cotes en direct** : 13.4 trouvait les outsiders trop payés (− 15 %, extrêmes ± 0,037 : moins de retournements) ;
  `LIVE_*` ré-ajustés pour « horloge + bloc F » (13.1) : ✅ extrêmes ± 0,023, écart moyen 0,011, outsiders − 4,6 %.
- **Semaine du 19/10 produite** (notebook complet, copie de `data/`) : 30,4 min ; audit : 0 anomalie bloquante ;
  retransmission 18,6 min ; 5,71 yards / course ; 18 % de courses bloquées, 7,6 % de cutbacks.
- **GameFeed** (additif) : `play.run` = {box, side, hole, read, contact, tackler, front, key_block}. **Site** :
  « 8 in the box », « cutback », « bounced outside », « stuffed at the line », « breaks a tackle at the line » dans le play-by-play (cellule 427 comprise) — la lecture affichée est réconciliée avec le gain final (une course « bloquée » qui gagne 4 yards ou plus a cassé un plaquage ; 2-3 yards : course « designed » ; un cutback ou rebond à moins de 2 yards : « designed »).

### 55. Punts avec retour, course dessinée, horloge continue, fin de match (14-15/10/2026)
Retours de Guillaume sur l'exhibition GMB–MNL du 14/10 : retours de punt absents, course pas dessinée, horloge illisible
(« on ne s'y retrouve pas »), field goals de 63-64 yards à la suite en fin de match.
- **Punt avec retour** (module `moteur/punt.py`, tests `test_punt.py`, notebook **12.2 sexdecies**, `GC_PUNT=0` : moteur
  d'avant) : longueur selon le punter (≈ 46,5 yards bruts, ≈ 42 nets) ; près du terrain adverse, punt de précision vers la
  ligne des 10 ; touchback, fair catch, ballon arrêté par la couverture, sortie, ou retour du retourneur (le plus rapide
  des WR2, WR3, RB2) contre les équipes spéciales ; touchdown sur retour (6 points, transformation du receveur, puis son
  coup d'envoi). 400 matchs : 2 010 punts — retours 40 %, fair catches 32 %, arrêtés 13 %, sorties 10 %, touchbacks 5 %,
  3 touchdowns. `valeur.PUNT_NET` (4e essai) mesuré sur ce punt. 11.1 garde `points_against` / `same_offense_next`.
  GameFeed : `play.punt_return = {kick, landing, result, return, td, catch, pinned, returner}` ; touchdown sur retour :
  résultat `punt`, 6 points au receveur, `try_follows`. Site : animation (le retourneur attrape et remonte, fair catch,
  rebond et gunner), bannières, Match centre (« Punt return yards », tableau « Punt returns »), commentaire, sons. Audit et
  vidéos : touchdown sur retour de punt.
- **Course dessinée** (bloc F) : le placement latéral (11.6) suit le côté du bloc F (cutback : de l'autre côté ; rebond :
  près de la touche) ; le site place au snap autant de défenseurs dans la boîte que le moteur, ouvre ou ferme le trou,
  dessine la lecture du porteur (cutback, rebond, bloqué, plaquage cassé) et met l'anneau rouge sur le plaqueur du bon
  niveau (ligne, linebackers, secondaire).
- **Horloge continue** (module `moteur/ecran.py`, tests `test_ecran.py`, notebook **12.2 octodecies**, `GC_ECRAN=0`) :
  chaque action a son temps d'écran — avant le snap, le chrono des 40 s utilisé, accéléré 26 fois (l'horloge du match
  tourne avec lui si elle tournait) ; l'action (animations × 0,8) ; l'après. ≈ 15 min par match, pauses comprises (avant
  ≈ 18,5). GameFeed : `play.show = {sec, pre, act, post, c0, pt, pc, to}`, `game.broadcast`. Serveur (`play_sec`) et site
  (`psec`, `tlOf`) révèlent chaque action à la fin de son temps d'écran ; sans `play.show` : 6,5 s comme avant. Site :
  horloge qui s'écoule en continu (arrêtée sur incomplète, sortie, changement de possession, temps mort), **chrono des
  40 s** à côté (25 après un temps mort, un changement de possession ou un quart-temps ; rouge sous 5 s : ce qu'il reste au
  snap dit si l'équipe a pressé ou tué le temps), **temps morts restants** sous chaque équipe, bannière TIMEOUT.
- **Fin de match** : `moteur/field_goal.py` (partagé par le moteur des franchises — 12.2 septendecies —, `fin_de_periode`
  et `valeur`) : jusqu'à 60 yards inchangé ; au-delà 40 % à 61 yards puis − 6 points par yard, 2 % après 67 (avant : 45 %
  jusqu'à 70 yards) ; `horloge.genou` : à égalité au Q4, dans son camp, moins de 20 s : genou.
- **FRG** (décision de Guillaume du 15/10) : lignes offensive et défensive 87 → 86 (59,6 % de victoires sur 736 matchs →
  58,4 %).
- **Tests 12.3 / 13.2** : chaque affiche a ses propres graines (`_balance_seed`) — les 4 mêmes graines pour les 552
  affiches valaient 4 tirages (une même graine donne des matchs semblables quelle que soit l'affiche : 64,8 points par
  match pour la graine 50 003, 52,5 pour la 50 000) ; sur main, 13.2 échouait (over 57,1 %).
- **Cotes en direct** (13.1) : `LIVE_HOME` (1 point d'avantage du terrain qui s'efface avec le temps : la valeur de la
  possession pesait d'emblée contre le domicile, qui ne reçoit pas le coup d'envoi) et `LIVE_*` ré-ajustés sur 1 433
  matchs : 13.4 passe (écart moyen 0,035 → 0,020 sur son échantillon).
- **Tests navigateur** : `test_punts.js`, `test_courses.js`, `test_horloge.js` (groupe site).

### 56. Match en temps réel : quarts-temps de 4 min, chrono de 10 s, temps morts de 15 s (15/10/2026)
Retour de Guillaume sur l'exhibition GMB–MNL (section 55) : « les actions vont trop vite. L'horloge doit s'écouler
normalement et en temps réel » — 4 quarts-temps de 4 min, délai d'avant-snap de 10 s au plus, 3 temps morts de 15 s par
équipe et par mi-temps, moins de 30 min par match ; l'horloge s'arrête sur une passe incomplète, une sortie du terrain,
un temps mort, un changement de phase et les cas particuliers, et tourne sinon ; les receveurs ne sortaient jamais du
terrain (« il retourne toujours vers l'intérieur »). Choix de Guillaume : moins d'actions (≈ 100 au lieu de ≈ 160) et
moins de points, pauses de 10 s entre les quarts-temps et de 40 s à la mi-temps (inchangées).
- **Format** : quarts-temps de **240 s** (`GC_QUART`, 12.2 quaterdecies ; 900 avant). Le **changement de format** se voit
  dans les chiffres de la ligue : ≈ 114 actions par match (coups d’envoi et transformations compris ; ≈ 160 avant),
  ≈ 40 points (≈ 55 avant), ≈ 11 sorties du terrain et ≈ 5 temps morts par match. Les cotes (13.1-13.4), l'équilibre
  (12.3) et les contrôles passent sans réglage : ils se calibrent sur les matchs du moteur. Exécution complète du
  notebook (15/10) : équilibre 39,1 – 58,2 % de victoires sur 2 208 matchs ; 13.4 : écart moyen 0,018 sur 929 matchs ;
  12.2 octodecies (96 matchs) : 25,2 min à l'écran en moyenne (22,6 – 28,0), 115 actions, chrono à 3,4 s au snap en
  moyenne, 4,5 temps morts par match ; semaine 1 exportée et validée (279 GameFeed).
- **Moteur** (`moteur/horloge.py`, format temps réel dès qu'un quart-temps fait 300 s ou moins) : entre deux actions,
  l'horloge tourne de **9 s** en rythme normal, **4 s** en hurry-up, **10 s** pour tuer l'horloge (et au genou) — jamais
  plus que le chrono de 10 s ; une **sortie du terrain arrête toujours l'horloge** (avant : seulement dans les 2
  dernières minutes du Q2 et les 5 dernières du Q4) ; receveurs et porteurs cherchent davantage la touche (24 % des
  passes complétées, 10 % des courses ; 16 % / 8 % avant). Avertissement des 2 minutes à 32 s du terme (à l'échelle),
  fire drill, genou, spike : inchangés.
- **Retransmission** (`moteur/ecran.py` **ecran-2**, 12.2 octodecies) : **une seconde d'écran = une seconde de match**.
  Avant le snap, l'horloge (si elle tournait) et le chrono des 10 s descendent ensemble ; horloge arrêtée : le chrono
  seul, au rythme de l'attaque (5 s utilisées en rythme normal, 3 pressée, 8 qui tue le temps) ; temps mort : **15 s de
  décompte**, puis le chrono ; pendant l'action, l'horloge s'écoule du temps de jeu du moteur, au rythme réel (si
  l'action dure plus que l'animation, elle continue juste après) ; pause après l'action seulement horloge arrêtée (3 s
  après un score ou une perte de balle). **Durée garantie ≤ 28 min**, pauses comprises (≈ 25 min en moyenne, de 22 à
  28) : au-delà, seuls les temps horloge arrêtée qui ne sont pas fixés par la règle (chrono utilisé, pauses, mise en
  place des coups de pied) sont raccourcis ; l'horloge et les temps morts restent en temps réel. Les coups d'envoi
  restent espacés de 30 min. GameFeed : `play.show` gagne `tw` (secondes de temps mort) et `rt` (temps réel).
- **Sortie du terrain** : l'action finit **sur la touche** (12.2 octodecies : `end_y` à 0,6 yard de la ligne, mêmes
  tirages du placement latéral ; le ballon suivant part de la hash mark de ce côté). Site : le porteur ou le receveur file
  vers la touche et la franchit, bannière « +7 PASS · OUT OF BOUNDS » ; dans le terrain, le receveur ne revient plus vers
  l'intérieur que d'un yard (plus sur une longue course après la réception).
- **Site** : horloge et chrono à 1 s par seconde, « TO :15 » à la place du chrono pendant un temps mort (jaune), chrono en
  rouge sous 3 s. Test navigateur `test_horloge.js` : horloge à 1 s par seconde quand elle tourne, chrono de 10 s,
  décompte de temps mort, sorties sur la touche, match rejoué en moins de 30 min.
- **Exhibition** `exh-v38-gmb-mnl` (remplace `exh-v37`) : MNL 22 @ GMB 19, 121 actions, 11 sorties du terrain, 2 temps
  morts, 2 genoux, 6 4es essais joués ; 25 min à l'écran (pauses comprises).

### 57. Rythme rapide : chrono d'avant-snap 7 / 8-10 / 0-1 s, sorties vers l'extérieur, ≈ 20 min (16/10/2026)
Retour de Guillaume sur l'exhibition en temps réel (section 56) : « les actions sont trop lentes ». Pas besoin de temps
réel : une dynamique rapide et nerveuse (le rythme des matchs de la semaine), ≈ 20 min par match et jamais plus de 25 ;
on garde le chrono d'avant-snap, les temps morts et l'horloge qui tourne sauf cas particuliers, sans qu'elle accélère
trop. Chrono au snap : ≈ 7 s restantes en situation classique, 8, 9 ou 10 en hurry-up (no huddle), 1 ou 0 pour tuer
l'horloge. Sorties du terrain : seulement quand le QB lance vers un receveur extérieur (ou près de la touche) — dans
l'exhibition, un receveur attrapait le ballon au milieu du terrain et piquait à 90° vers la touche.
- **Moteur** (`moteur/horloge.py`, quarts-temps de 240 s inchangés) : secondes de chrono utilisées entre deux actions,
  tirées dans le flux « chrono » : **2-4** en situation classique (≈ 7 restantes), **0-2** en hurry-up, **9-10** pour
  tuer l'horloge, 10 au genou ; l'horloge du match tourne d'autant. **Sortie du terrain** (`horloge.vers_la_touche`) :
  passe vers un receveur extérieur (WR1 / WR2) sur une route qui ne rentre pas, route vers l'extérieur (out, corner,
  flag, flat…), course vers l'extérieur (sweep, toss, outside zone, rebond du bloc F) — 40 % de ces passes complétées
  et 30 % de ces courses sortent ; jamais un slant, un drag, un receveur du slot au milieu, une course intérieure.
  ≈ 153 actions et ≈ 54 points par match (≈ 140 actions, quarts de 3 min, pour les matchs de la semaine du 12/10 ;
  ≈ 115 et ≈ 42 en temps réel), ≈ 7 sorties du terrain et ≈ 4 temps morts par match.
- **Retransmission** (`moteur/ecran.py` **ecran-3**) : avant le snap, le chrono (et l'horloge du match quand elle
  tourne) descend **1,1 fois plus vite** que le temps réel, au moins 1,2 s ; horloge arrêtée : le chrono seul, au rythme
  de l'équipe (1, 3 ou 9 s utilisées) ; temps mort : décompte de **15 s montré en 4 s** ; l'action (≈ 3,3 s une course,
  3,8 une passe, ± 10-15 % selon son temps de jeu) écoule le temps de jeu — en médiane l'horloge perd ≈ 1,2 s par
  seconde d'écran quand elle tourne ; 0,8 s après l'action, 2 s après un score ou une perte de balle. **≈ 20 min par
  match** (120 matchs : 20,0 en moyenne, de 16,9 à 24,5), **plafond 24 min 30** pauses comprises (au-delà, seuls les
  temps horloge arrêtée sont raccourcis). GameFeed : `play.show` = `{sec, pre, act, post, c0, pt, pc, to, tw, tl}`
  (`tl` : secondes de temps mort affichées).
- **Site** : décompte du temps mort lu dans `show.tl` ; `test_horloge.js` (ecran-3) : l'horloge n'accélère pas trop
  (médiane ≤ 2,2 s de match par seconde, aucun pas au-delà de 3,2), chrono de 10 s, « TO :15 », sorties sur la touche,
  match rejoué en moins de 25 min.
- **Exhibition** `exh-v39-gmb-mnl` (remplace `exh-v38`) : MNL 27 @ GMB 27, 159 actions, 8 sorties du terrain, 6 temps
  morts ; 20 min à l'écran (pauses comprises).

### 58. Checks avant le snap : le QB lit la défense, la défense répond aux motions (notebook 12.2 novodecies, 16/10/2026 — allumés)
Feuille de route : « moteur plus intelligent », étape 4. Module `moteur/presnap.py` (tests `test_presnap.py`), cellule
**12.2 novodecies** (avant la retransmission 12.2 octodecies) ; interrupteur `GC_PRESNAP=0` : moteur d'avant à
l'identique (contrôlé). **Décisions de Guillaume (16/10)** : allumé par défaut ; la fréquence des audibles est d'abord
l'identité de la franchise (haute pour certaines, basse pour celles qui jouent leur jeu), 4-8 par match comme socle ; le
check du QB et la motion doivent se voir sur le terrain.
- **Avant** : le jeu appelé dans le huddle était joué quoi que montre la défense ; les déguisements de l'extension
  (`presente`, `deguisement`, 12.2 decies) ne trompaient que la lecture du QB après le snap ; une motion n'appelait
  aucune réponse.
- **Réponse à la motion** (profil défensif, flux `presnap-def`) : **roll** (un safety tourne vers la motion : un défenseur
  de plus dans la boîte de la course, la coquille se dévoile), **lock** (homme : le défenseur suit, le QB sait que c'est
  de l'homme), **bump** (zone : on se passe le joueur, la motion ne dévoile plus rien et donne moitié moins de
  séparation en homme).
- **Lecture du QB** : la défense montre une boîte et une coquille ; un paquet déguisé ment (« 2-high rotating » : un
  défenseur de moins, le safety descend au snap ; « mug » : un ou deux de plus, ils reculent au snap). Le QB voit au
  travers selon son **awareness** et sa **lecture de couverture** (bloc B), moins le déguisement (réduit par la motion et
  le shift) ; roll / lock lui dévoilent tout. Vu au travers : moitié moins d'erreurs de lecture dues au déguisement
  après le snap.
- **Audible** (flux `presnap`, `presnap-jeu`) : course contre une boîte lue de 8 ou plus → passe rapide ; passe contre
  une boîte lue de 6 ou moins, à 6 yards ou moins → course intérieure ; même formation dans 97 % des cas. Jamais en
  tuant l'horloge (course → passe), en hurry-up (passe → course), sur 3e / 4e et 1 ou à la goal line, dans les 15
  dernières secondes, sur un RPO ou une option. **Fréquence** = liberté laissée au QB par l'identité (`LIBERTE` : de
  MNL / FRG « on joue notre jeu » à PLS, AXM, CTD, ZPH, APX) × penchant (course / passe) × awareness du QB.
  **Trompé** : il a lu la boîte montrée — mauvais audible (`wrong_check`) ou audible manqué (`missed_check`).
  **Aucun yard ajouté** : un bon audible paie par le moteur (bloc F : une course contre 8-9 rapporte 3,9-5,2 yards,
  contre 5-6 7,0-7,2 ; une passe ≈ 6,3 quelle que soit la boîte), un mauvais coûte de même.
- **Chrono** : un audible coûte **2 s** du chrono d'avant-snap (**+1** si la défense a répondu à une motion) ; l'horloge
  du match tourne d'autant quand elle tournait (le temps est compté dans l'action précédente : horloge continue) ; il
  reste toujours 1 s au snap ; une attaque qui tue l'horloge ne paie rien ; jamais à travers l'avertissement des 2
  minutes. Retransmission (`ecran.py`) : horloge arrêtée, les secondes s'ajoutent au chrono utilisé ; un avant-snap qui
  montre quelque chose (motion, audible, défense qui se décale) dure au moins 2,6 s à l'écran.
- **GameFeed** (additif) : `play.presnap = {look, box_shown, box_real, box_read, shell_shown, shell_real, read, audible,
  from, to, same_formation, fooled, motion, motion_response, sec, clock, qb}` (seulement quand il y a quelque chose à
  raconter) ; `game.presnap_model`. **Site** : sur le terrain, la défense montre sa boîte et sa coquille puis se décale
  jusqu'à la vraie au snap ; le joueur en motion traverse la formation (trace pointillée), un défenseur le suit (lock),
  la zone se décale (bump), un safety tourne (roll) ; « CHECK · RUN / PASS » au-dessus du QB quand il change le jeu.
  Play-by-play : « audible: … sees 8 in the box and checks to a pass », « — fooled: the defense showed 9 and played 7 »,
  « disguised: the defense showed 7 in the box and played 8 », « … rolls a safety with the jet motion ». Test
  navigateur `test_audibles.js` (groupe site) ; cellule 427 synchronisée.
- **Sortie du terrain d'une course** (point en suspens) : une course bloquée à la ligne ou à 1-2 yards « sortait » 25
  yards plus loin (le porteur partait du trou, au centre, et filait vers la touche). `horloge.vers_la_touche` : une course
  ne sort qu'avec 3 yards de gain (rebond : 2), jamais sur un cutback ; site : une course qui sort part vers la touche dès
  le trou, remonte le long de la ligne et la franchit.
- **Mesures** (552 matchs, mêmes graines, check coupé → allumé) : points 56,4 → 56,5, actions 126,3 → 126,1 (aucune force
  ajoutée) ; **6,0 audibles par match** (83 % vers la passe, 97 % dans la même formation) ; trompés 0,65 par match
  (mauvais audible 0,27, audible manqué 0,38) ; réponses aux motions 2,7 par match (roll 1,0, bump 1,1, lock 0,5) ;
  yards par course 5,89 → 6,08 (+ 0,19, tolérance ± 0,2) et **part des passes 60,5 → 63,6 %** (+ 3,1 points, au-delà de
  la tolérance indicative de ± 2) : c'est l'effet voulu — des courses appelées contre une boîte chargée deviennent des
  passes ; à rééquilibrer (plus d'audibles vers la course) si Guillaume le souhaite. Calcul : ≈ + 3 % par match pour le
  check lui-même (les passes en plus coûtent davantage).
- **Semaine du 19/10 produite** (notebook complet, copie de `data/`) en **32,8 min** (bloc F : 30,4 ; limite GitHub 75) ;
  `audit_moteur.py` : **0 anomalie bloquante, 0 alerte** (279 matchs, 57,1 points, 154 actions) ; **5,75 audibles par
  match** (de 0 à 20), de 0,8 % des snaps (MNL) et 1,0 % (FRG) à 7,7 % (PLS, CTD) et 9,2 % (APX) ; retransmission 20,4 min
  (17,1 – 24,5) ; 6,8 sorties du terrain par match.
- **Contrôles** (exécution complète avec contrôles, 75 min sur 4 cœurs, aucun échec) : équilibre 12.3 sur 2 208 matchs
  **39,7 % (CMT) – 59,5 % (BST)** (bloc F : 39,8 – 59,8) ; 13.2 ✅ (Brier 0,2466, biais − 0,8 %) ; **13.4 ✅ sans
  recalibrage** (extrêmes ± 0,022, écart moyen 0,015, outsiders − 11,9 %).
- **Exhibition** `exh-v40-gmb-mnl` (remplace `exh-v39`) : MNL 31 @ GMB 37, 164 actions, **9 audibles** (dont un passe →
  course : EMPTY_SHORT_OUT → EMPTY_QB_DRAW contre une boîte de 6), 10 motions et 3 réponses (roll, lock, bump), 11 sorties
  du terrain ; 21,8 min à l'écran (pauses comprises).

### 59. 4e essai plus prudent ; GameFeeds d'exhibition au moteur complet (17/10/2026)
**Demande de Guillaume (17/10)** : les franchises tentent trop souvent le 4e essai au lieu de punter — « les équipes
doivent être vraiment plus prudentes, on doit largement baisser ces pourcentages » ; réglage à appliquer avant de
régénérer la semaine du 19/10.
- **Constat** (semaine du 19/10, valeur-1) : **35 %** des 4es essais joués (3,3 par match) — dans son camp 24 %, du
  milieu aux 35 adverses 44 %, des 35 aux 20 45 %, zone rouge 58 % ; 4e et 1 80 %, 4e et 4-6 44 % ; équipes de BST 7 %
  à GMB 73 %. La conversion mesurée suit bien la table `CONVERSION` (le moteur convertit vraiment ≈ 55 % des 4e et
  4-6) : la prudence doit venir du coordinateur, pas du calcul.
- **Réglage** (`moteur/valeur.py`, `valeur-2`) : biais d'identité `BIAIS` (−2,5 ; +0,5) -> **(−5 ; +0,5)** points
  (prudent -> agressif) et `PRUDENCE_CAMP` 1,5 -> **3** points. L'agressif garde son audace (GMB joue toujours 2 4es
  essais sur 3), le coordinateur moyen punte le 4e et 1 dans son camp et prend les 3 points près de l'en-but ; menée en
  fin de match, la prudence s'efface toujours (test `test_prudence`). Essais (200 matchs, puis le test d'équilibre 12.3
  rejoué avec ses graines, 2 208 matchs) :

  | Réglage (BIAIS ; camp) | 4es joués | 12.3 : min – max |
  |---|---|---|
  | (−2,5 ; +0,5) ; 1,5 — avant | 35 % | — |
  | (−4 ; −0,5) ; 2,5 | 16 % | **35,9 % SPK** – 60,9 % CTD ❌ |
  | (−4 ; 0) ; 3 | 18 % | 36,4 % SPK – 60,3 % CTD |
  | (−6 ; +0,5) ; 2,5 | 15 % | **34,8 % SPK** – 59,0 % CTD ❌ |
  | **(−5 ; +0,5) ; 3 — retenu** | **17 %** | **37,2 % SPK – 59,8 % CTD** |

  Écarté : une audace des outsiders (l'équipe aux unités plus faibles retrouve jusqu'à 2-4 points) — elle n'aide pas
  SPK (34,8 – 40,2 %) et fait remonter les 4es essais (22-27 %) et BST (63-65 %). SPK (jeune, notes de départ plus
  basses) est la franchise que la prudence de toute la ligue coûte le plus : 45 % -> 37 % en 12.3 (sa progression du
  bloc E la fait remonter au fil des semaines).
- **Semaine du 19/10 régénérée** (`generer_semaine.py --lundi 2026-10-19`, notebook complet, sur une copie de `data/`)
  en 33,7 min ; `audit_moteur.py` : 0 anomalie bloquante (alertes déjà connues). 279 matchs : **16 % des 4es essais
  joués** (1,5 par match, avant 3,3), field goals 2,4 par match (1,7), punts 5,5 (4,4) ; 53,5 points par match (57,1) ;
  équipes de GRZ 2 % à GMB 68 %.
- **Contrôles** (exécution complète avec contrôles, 61 min sur 4 cœurs, aucun échec) : équilibre 12.3 sur 2 208 matchs
  **37,2 % (SPK) – 59,8 % (CTD)** (avant : 39,7 – 59,5) ; 13.2 ✅ (Brier 0,2464) ; **13.4 ✅ sans recalibrage** (extrêmes
  ± 0,010, écart moyen 0,016, outsiders − 12,0 %) ; 377 tests unitaires.
- **GameFeeds d'exhibition** (`outils/exhibition/gamefeeds.py`, action « GameFeeds d'exhibition ») : le chargement
  s'arrêtait à 12.2 undecies — les feeds n'avaient ni l'horloge réelle, ni le bloc F, ni les punts avec retour, ni la
  fin de match, ni les checks avant le snap, ni la retransmission (`play.show`). Il va maintenant jusqu'à la dernière
  cellule 12.2 avant 12.3 (aujourd'hui 12.2 octodecies, trouvée toute seule : une nouvelle cellule du moteur sera
  prise sans retoucher le script). Les feeds partent des notes et staffs de la dernière semaine de `data/weeks` : ce
  sont des matchs du moteur à jour, hors calendrier. Action GitHub : 552 affiches en ≈ 13 min, artefact
  « gamefeeds-exhibition ».

### 60. Fumbles disputés : l'attaque garde le ballon une fois sur deux (notebook 12.2 vicies, 19/10/2026 — allumé)
**Demande de Guillaume (19/10)** : « l'équipe adverse ne doit pas toujours récupérer le ballon » — 50/50 : la moitié
du temps la défense récupère et prend la possession ; sinon l'équipe qui a perdu le ballon le récupère et on passe au
down suivant là où il a été récupéré.
- **Avant** : un fumble resté en jeu (12.2 quater en efface 30 %, `ADAPT_TURNOVER_KEEP`) était toujours perdu.
- **Maintenant** (cellule **12.2 vicies**, juste avant 12.3) : chaque fumble est disputé — la défense le récupère 1 fois
  sur 2 (`FUMBLE_RECUP_DEFENSE`), perte de balle comme avant ; sinon l'attaque le garde, par le porteur lui-même 4 fois
  sur 10 (`FUMBLE_RECUP_SOI`). L'action redevient une course, un sack ou une passe complétée arrêtée sur place : down
  suivant (au 4e essai raté, ballon rendu sur downs ; récupéré dans son propre en-but : safety, règle NFL). Tirage dans
  un flux dédié (« fumble-recuperation ») : le hasard du moteur n'est pas consommé. Interrupteur `GC_FUMBLE=0` : moteur
  d'avant à l'identique (contrôlé). Non modélisé : le fumble provoqué n'est crédité au défenseur que si la défense
  récupère (comme avant).
- **GameFeed** (additif) : `play.fumble` = {`lost`: false, `by`, `recovered_by` : `self` | `team`, `team`}, texte de
  l'action « Malachi Reed fumble, recovered, +3 » (40 caractères au plus) ; `game.fumble_model`. Les fumbles perdus
  restent `fumble_lost`. **Site** (cellule 427 comprise) : le ballon échappe au porteur, puis il retombe dessus ou le
  coéquipier le plus proche le récupère ; puce « FUMBLE · RECOVERED » ; play-by-play « · recovered by VEC » / « · he
  recovers it himself » ; le commentateur le raconte. Test navigateur `outils/site/test_fumbles.js`.
- **Mesures** — semaine du 26/10 produite sur une copie de `data/` (`generer_semaine.py`, 279 matchs, 41,9 min en
  parallèle d'une exécution complète ; `audit_moteur.py` : 0 anomalie bloquante) comparée à la semaine du 19/10 :
  **fumbles perdus 1,78 -> 0,96 par match** (NFL ≈ 1,1), 0,90 gardés (dont 0,35 par le porteur) ; interceptions 1,68 ->
  1,59 ; pertes de balle 3,47 -> 2,54 ; 53,5 -> 54,2 points par match.
- **Contrôles** (exécution complète avec contrôles, 74,6 min sur 4 cœurs en parallèle de la semaine, aucun échec) :
  12.2 vicies ✅ (25 matchs : défense 53 %) ; équilibre 12.3 **39,4 % (SPK) – 60,9 % (CPH)** ; 13.2 ✅ (Brier 0,2442) ;
  **13.4 ✅ sans recalibrage** (extrêmes ± 0,026, écart moyen 0,029, outsiders − 20,4 %) ; 377 tests unitaires.

### 61. « Bigger field » : le match en plein écran (19/10/2026)
**Demande de Guillaume (19/10)**, rendus validés sur captures avant la modification : « Bigger field » ne doit pas
juste agrandir un peu le terrain mais mettre le match en plein écran — on ne voit que le déroulé du match, sans le
play-by-play ; même chose sur mobile, à l'horizontale. Les commandes du replay apparaissent au toucher ; le bandeau du
3e / 4e essai se range sous « On air ».
- **Avant** : un terrain plus grand, le play-by-play à droite, probabilité de victoire, cotes et stats en dessous.
- **Maintenant** : le terrain prend tout l'écran (fond sombre, plus de titre, de play-by-play, de panneaux ni de stats).
  Restent sur le terrain : le tableau de score (scores, temps morts, quart, horloge, chrono d'avant-snap, ballon, down &
  distance), l'indicateur LIVE / REPLAY, « On air » et le commentaire écrit (déplacé dans le match), l'encadré rouge et
  le bandeau du 3e / 4e essai (sous « On air »), la puce de l'action, TOUCHDOWN / INTERCEPTION, l'écran final.
  Le bouton de sortie (en haut à gauche) et, sur un replay, les commandes (en bas à droite, jamais sur le tableau de
  score) apparaissent au toucher ou à la souris et s'effacent après 2,5 s. Le vrai plein écran du navigateur est
  demandé (Échap ou le geste du système : retour à la vue normale) et, sur Android, l'écran est verrouillé en paysage.
  **Téléphone tenu droit** (iPhone : pas de plein écran ni de verrouillage dans Safari) : le match est tourné d'un
  quart de tour et remplit l'écran ; un toucher sur un joueur est ramené dans le repère du match (`fsTurned`,
  `pickPlayer`) et ouvre toujours sa fiche. Le choix reste mémorisé sur l'appareil (`gc-theater-v1`).
- Site seulement (le notebook n'a pas de « Bigger field » ; cellule 427 : la sélection d'un joueur suit le site).
  Test navigateur `outils/site/test_plein_ecran.js` (groupe site) : ordinateur 1440 × 900, téléphone tenu droit
  390 × 844 et en paysage 844 × 390.

### 62. Noms des joueurs sur le terrain (19/10/2026)
**Demande de Guillaume (19/10)**, validée sur captures : voir sur l'écran du match qui est qui, sans lire le play-by-play —
les receveurs et le porteur, et en défense l'auteur d'une interception ou d'un plaquage, sans gêner le reste. Trois
moments (validés), sans le QB.
- **Avant le snap** : une fois la formation en place, numéro et nom de famille sous les WR, le TE et le RB (jamais le
  QB ni la ligne) pendant 1,8 s au plus, en fondu, effacés avant le snap ; sous les pions (la bulle « CHECK » du QB est
  au-dessus) et jamais l'un sur l'autre.
- **Pendant l'action** : le nom suit le porteur du ballon dès la remise ou la réception (couleur de l'équipe).
- **À la fin** : le porteur avec son gain (« +26 Quarles », « TD ») et, en rose, le défenseur auteur de l'action :
  « TACKLE », « SACK », « INT », « PASS DEFENDED », « FORCED FUMBLE » (interception, passe défendue et sack dès l'action,
  plaquage à la fin) ; effacés avec l'action suivante.
- Grand écran seulement (vue normale et « Bigger field ») ; ni sur les tuiles de l'accueil, ni sur les coups de pied,
  ni sur les transformations à 2 points. Les noms viennent de `slotMap` (le pion = le joueur de la fiche) et du
  GameFeed (`play.players`). `nameTags` / `drawNameTags` ; cellule 427 synchronisée (sans grand écran : rien n'y est
  dessiné). Corrigé au passage : en « Bigger field », la puce du résultat est décalée à droite du bouton de sortie.
  Test navigateur `outils/site/test_noms.js` (groupe site).

### 63. L'appel de jeu qui apprend et reste imprévisible (notebook 12.2 vicies semel, 19-20/10/2026 — allumé)
Feuille de route : « moteur plus intelligent », étape 5. Module `moteur/scouting.py` (tests `test_scouting.py`), cellule
**12.2 vicies semel** (juste avant 12.3) ; interrupteur `GC_SCOUTING=0` : moteur d'avant à l'identique (contrôlé sur 4
matchs, référence calculée avant tout chargement de module) ; flux de hasard dédiés `scouting-def` / `scouting-att` (le
hasard du moteur n'est pas consommé). **Décisions de Guillaume (19/10)** : plan validé ; rendus validés sur captures
avant d'être codés.
- **Avant** : les coordinateurs s'adaptaient à ce qui marche (12.2 quater, bloc D) mais l'appel restait lisible — une
  attaque pouvait répéter ses tendances sans que la défense en profite, et rien ne poussait une attaque à les casser.
- **Ce que la défense mesure** : un carnet par attaque adverse, situation par situation — down & distance (1st, 2nd /
  3rd long, moyen, court, 4th), formation, personnel, zone du terrain (son camp, milieu, territoire adverse, zone rouge,
  goal-to-go) et down & distance × formation : courses / passes et famille du jeu (course intérieure, extérieure,
  screen / draw ; passe rapide, moyenne, profonde, play action). Les comptes s'oublient (demi-vie en snaps de cette
  attaque). Elle voit la formation et le personnel avant le snap, jamais l'appel.
- **Tendance nette** : la part de passes de chaque situation part de l'a priori de la ligue (`A_PRIORI`, par down &
  distance) ; les situations du snap sont mélangées, la plus précise pèse le plus. Nette = assez d'actions vues (`n_min`
  du profil), **≥ 66 %** d'un côté et **≥ 10 points** d'écart à l'a priori (passer sur un 3e et 9 n'est pas une
  tendance). Écart au plan (72 % / 15 points) : à ce seuil, une défense ne voyait que ≈ 2 tendances nettes par match.
- **La défense s'engage (« KEY »)** selon son profil × la confiance : priorité course ou passe, couverture contre la
  famille attendue. **Anticipation** (`ANTICIPATION`) — juste : un défenseur de plus dans le trou et −0,8 yard (la
  boîte du bloc F plafonne à 9), routes attendues couvertes de près (−0,7 pas de séparation) et poche plus courte
  (−0,3 s) ; trompée : boîte allégée et +1 yard, linebackers qui mordent (+0,9 pas, +1,3 sur un play action), poche plus
  longue (+0,25 s).
- **L'attaque se sait lue (self-scout)** quand sa tendance est nette dans la situation du snap et que la défense lui a
  montré qu'elle lit (une lecture juste dans les 6 derniers snaps, une réponse `d_run` / `d_press` de 12.2 quater, deux
  courses stoppées) ; elle **casse sa tendance (« BREAK »)** selon son bluff : play action après une série de courses,
  passe sur un down de course, course / draw sur un down de passe, même formation pour le jeu opposé (sinon : « contre
  sa tendance ») ; plafond par match ; jamais en hurry-up, en tuant l'horloge ni au 4e essai ; toujours dans son
  playbook (poids de la feuille d'appel, chemin accéléré `pb_play_weights` compris). Une cassure qui réussit sème le
  doute (la défense divise par deux ce qu'elle croyait savoir de la situation).
- **Profils, pas niveaux** : vitesse d'apprentissage (`n_min`, force de l'a priori) depuis `trigger` de 12.2 quater ;
  oubli depuis `fenetre` du bloc D ; vigilance de l'attaque depuis `learn` de 12.2 quater ; `SCOUT` (engagement, bluff,
  cassures au plus) : MNL, FRG, GRZ jouent leur jeu ; MRG, CTX, LTC, PRM, CTD, GMB jouent aux échecs ; ONX lit et
  attaque le ballon ; GLT, SPK parient. Réglage d'équilibre (20/10) : BST engagement 0,70 -> 0,60 (déjà la meilleure
  défense : lit sans parier), MNL bluff 0,05 -> 0,10.
- **Journal / GameFeed** (additif) : `play.scout = {version, def: {team, key, family, conf, why, right}, off: {team,
  tendency, played, broke, kind, same_formation, why}}` (seulement quand il y a quelque chose à raconter) ;
  `play.adjust` : `scout_key` (première lecture de chaque côté par défense) et `scout_break` (deux premières cassures
  par attaque), avec leur raison (« 21 of 24 runs on 1st down ») ; `game.scout_model`. Moteur : clé `anticipation` de
  l'appel (`reaction_defensive._effet_appel`, additive).
- **Site** (cellule 427 synchronisée) : « KEY · RUN / PASS » au-dessus du linebacker du milieu pendant l'avant-snap,
  « BREAK · PLAY ACTION / PASS / RUN / SAME LOOK » au-dessus du QB (le CHECK garde la priorité) ; puce du résultat
  « · READ » (défense juste, action stoppée), « · BURNED » (défense trompée, action réussie), « · BROKE TENDENCY » ;
  play-by-play « ONX keyed on the run (21 of 24 runs on 1st down) — read it » (« right guess, beaten anyway »,
  « burned », « wrong guess »), « MRG break their tendency (…) : play action » ; commentateur (sous-titres, aucune cue
  enregistrée). Test navigateur `outils/site/test_scouting.js` (groupe site, indépendant de l'heure).
- **Corrigé au passage** : la cellule rechargeait `moteur.reaction_defensive` et effaçait les couvertures ajoutées par
  l'extension du playbook — le moteur changeait interrupteur coupé ; trouvé par le test d'équilibre, corrigé avant les
  mesures ci-dessous. `gamefeeds.py` reconnaît une cellule au nom en deux mots.
- **Mesures** (192 matchs, mêmes graines, effet causal = anticipation allumée − coupée) : **6,0 lectures par match**
  (deux défenses), justes 61 % ; **2,2 tendances cassées par match**. Points attendus par action pour l'attaque :
  défense juste **−0,22** (passe −2,2 yards, réussite −9 points ; course −0,6 yard), défense trompée **+0,25** (course
  contre une défense engagée sur la passe +1,2 yard), tendance cassée **+0,10**. Sur un match, le pari est à peu près
  neutre : il récompense la bonne lecture et punit l'erreur.
- **Semaine du 26/10 produite** (`generer_semaine.py --lundi 2026-10-26`, notebook complet, sur une copie de `data/`) en
  **32 min**, en parallèle d'autres calculs (avant : 34-42 ; limite GitHub 75) ; `audit_moteur.py` : **0 anomalie
  bloquante, 0 alerte** (279 matchs, 54,0 points par match, 152 actions). **6,6 lectures par match** (justes 62 %, dont
  0,4 sur la course), **2,3 cassures** (contre la tendance 392, course sur un down de passe 121, même formation 113,
  play action 17). Identités — cassures par match : LTC 2,8, VEC 2,3, CTD 1,9, PRM 1,9, AXM 1,8 … GRZ 0,4, MNL 0,3,
  FRG 0,2 ; lectures en défense par match : GMB 5,7, GRZ 5,4, GLT 4,7 … MRD 1,9, AEG 1,6 (elles dépendent aussi de la
  prévisibilité de l'adversaire).
- **Équilibre 12.3** (graines officielles, 2 208 matchs) : **39,9 % (CTX, PLS) – 63,0 % (BST)** ✅ (plage 36-64 ; coupé :
  39,4 % SPK – 60,9 % CPH) ; sur 8 autres graines par affiche (4 416 matchs) : 39,8 % SPK – 56,7 % FRG (coupé : 39,4 % SPK
  – 60,3 % MNL). Les écarts par équipe changent de signe d'un échantillon à l'autre (bruit : ± 3,7 points sur 184
  matchs) ; BST, déjà au-dessus de 60 % coupé, reste la franchise à surveiller.
- **Calibration** (`rapport_calibration.py --jusqua "12.2 vicies semel"`, 1 104 matchs, contre la même cellule coupée) :
  toutes les mesures de la ligue dans les tolérances — points 53,5 -> 52,8, part des passes 63,3 -> 62,1 %, yards par
  course 6,04 -> 6,13, complétion 65,1 -> 64,8 %, sacks 9,5 -> 9,9 %, pertes de balle 2,37 -> 2,41 ; les victoires par
  équipe sortent de 40-60 % pour quelques franchises, coupé comme allumé (92 matchs par équipe : bruit ± 5 points).
- **Contrôles** (exécution complète avec contrôles, **77 min** sur 4 cœurs, seule, **aucun échec**) : 12.2 vicies semel ✅
  (coupé = identique sur 4 matchs, déterministe ; 49 matchs : 6,9 lectures, 2,3 cassures) ; 12.3 ✅ équilibre **39,9 %
  – 63,0 %**, identités nettes, ajustement hebdomadaire dans les plages ; 13.2 ✅ (Brier 0,2452, z² 0,94, biais −0,6 %) ;
  **13.4 ✅ sans recalibrage** (extrêmes ± 0,029, écart moyen 0,023, outsiders − 21,5 %) ; 14.2 ✅ ; **394 tests
  unitaires** ; tests navigateur `test_scouting.js` et `test_cellule427.js` ✅.

### 64. Nom du porteur sur une course, puce du résultat sous « On air » (20/10/2026)
Deux défauts vus sur les captures de l'étape 5 (section 63), corrigés avant l'étape 6 à la demande de Guillaume.
- **Nom du porteur d'une course** : `slotMap` mettait toujours le nom du porteur sur le pion du RB (slot 7), alors que le
  terrain fait porter le ballon par le receveur d'un jet / Z sweep (slots 8-10, TE 5) ou par le QB qui le garde (6) :
  sur un jet sweep, le nom du RB suivait le ballon (et celui du receveur restait sur le RB). `runSlot()` suit le dessin
  de `planScrimmage` (wildcat : le RB qui reçoit le snap direct).
- **« Bigger field »** : « On air » et le bandeau du 3e / 4e essai sont centrés en haut, la puce du résultat en haut à
  gauche ; sur un écran étroit (téléphone en paysage ou tourné) ou avec une puce longue (« +14 · 1ST DOWN · OUT OF
  BOUNDS · BURNED »), « On air » la recouvrait. `fsChipClear()` la descend juste sous eux quand ils la chevauchent, en
  coordonnées du match (téléphone tourné compris), à chaque légende, puce, bandeau et passage en plein écran ; vue
  normale inchangée.
- Tests : `test_noms.js` (pendant une course, le nom qui suit le ballon est celui du porteur ; le match choisi a une
  course portée par un receveur) et `test_plein_ecran.js` (puce jamais recouverte, dans les deux ordres d'apparition,
  ordinateur / téléphone tenu droit / paysage) — les deux échouent sur le site d'avant. Cellule 427 synchronisée (sans
  grand écran ni « Bigger field » : seul le nom du porteur la concerne).

### 65. La mémoire d'une semaine à l'autre : le film de scouting (notebook 12.2 vicies bis, 20-21/10/2026 — allumée)
Feuille de route : « moteur plus intelligent », étape 6. Module `moteur/scouting.py` (fin du module ; tests
`test_scouting.py`), cellule **12.2 vicies bis** (juste après 12.2 vicies semel) ; interrupteur `GC_MEMOIRE=0` : moteur de
l'idée 5 à l'identique (contrôlé sur 4 matchs, référence calculée avant tout branchement ; un film vide aussi) ; aucun
hasard nouveau (flux `scouting-def` / `scouting-att` de l'idée 5). **Décisions de Guillaume (20-21/10)** : plan validé ;
rendus validés sur captures avant d'être finalisés.
- **Avant** : le carnet de scouting de l'idée 5 (section 63) repartait de zéro à chaque match.
- **Le film** : pour chaque attaque, ce qu'une défense voit avant le snap (down & distance, formation, personnel, zone)
  et ce qui a été joué (course / passe, famille), sur tous ses matchs — les appels joués du journal, pas `play.scout`.
  Fin de semaine (14.1, `run_week`) : film de la semaine suivante = film × **0,5** + la semaine jouée (playoffs compris ;
  série bornée : ≈ 2 semaines au plus ; comptes de moins d'une demi-action oubliés), écrit **à part** par `export_week`
  dans `week_<lundi>/scouting_next_week.json` (compact, ≈ 0,85 Mo ; `week.json`, écrit indenté et relu par le serveur,
  n'en garde qu'un renvoi `{file, version, weeks, last}` ; non publié). La semaine suivante le reprend (15.1,
  `memoire_reprendre`) ; semaine précédente sans film : **amorce** depuis les GameFeeds des 4 dernières semaines de
  `data/weeks` (même film que depuis le journal : contrôlé). **Figé pendant la semaine** : les cotes sont calculées
  avant (le cache des cotes de 13.1 tient compte du film) et les paris ouverts dès la publication.
- **La défense** commence chaque match avec le film de l'attaque adverse — tous ses matchs, ceux qu'elle a joués
  elle-même contre elle pesant **1,5 fois** (au niveau de la formation) — étudié **formation par formation** (down &
  distance × formation, formation), plafonné en actions équivalentes (`FILM_MAX` × poids du coordinateur, 0,6 – 1,4 :
  fenêtre du bloc D ; AEG, CTD, MRD étudient le film, SPK y croit peu, MNL, FRG, GRZ restent sobres) : le film garde les
  proportions de l'attaque, pas sa masse. **A priori de la ligue < film < match** : le film s'efface pendant le match
  (demi-vie de 24 snaps de l'attaque) ; une tendance vue surtout sur le film est plafonnée à 0,80 de confiance.
- **Écarts au plan, après mesure** : (1) les situations générales (down & distance, zone, personnel) restent celles du
  match — sur le film elles ressemblent à la moyenne de la ligue et noyaient les séries du match (5,9 -> 4,9 lectures
  par match) ; (2) l'attaque se sait prévisible si le match **OU** son film le montre (mélangés, ses cassures tombaient
  de 2,0 à 1,6) ; (3) le poids de ses propres matchs ne porte que sur la formation (taille du film).
- **L'attaque** (self-scout) commence en sachant ce qu'elle a montré (son film à plein poids, down & distance et zone
  compris : elle se juge avant de choisir sa formation) ; une défense qui a la **réputation** de lire (≥ 3,5 lectures par
  match, ≥ 60 % justes, sur au moins 3 matchs du film) compte comme « elle lit » dès le premier snap. Plafonds de l'idée
  5 inchangés.
- **Anti-inflation** : oubli hebdomadaire (série bornée), plafonds par situation, confiance plafonnée, aucune force
  ajoutée (`ANTICIPATION` inchangée) ; audit : film dans ses bornes, `play.scout.def.film` cohérent (bloquant).
- **GameFeed** (additif) : `play.scout.version` « scouting-2 » ; `play.scout.def.film = {games, own, part}` (matchs sur
  le film, dont les siens, part du film dans la preuve) ; raison « film: 41 of 52 runs on 1st down from I-formation, 44
  games » ; `play.scout.off.on_tape` ; `game.scout_film = {home|away: {games, own, top: [{dd, formation, key, vu, sur,
  text}]}}` (ce que chaque défense apporte du film) ; `game.scout_memory = {film, weeks, source}` ; `game.scout_model`.
- **Site** (cellule 427 synchronisée ; rendus validés sur captures) : bulle « KEY · RUN / PASS » avec une seconde ligne
  « SCOUTED · 44 GAMES » quand la lecture vient surtout du film, « ON TAPE » sous « BREAK · … » ; play-by-play « TDL
  keyed on the pass (film: 154 of 166 passes on 2nd & long from Trips, 44 games incl. 2 of their own) — burned » ;
  onglet **Game plan** : « Scouting report » (matchs sur le film, deux tendances ; rien après le coup d'envoi : pas de
  spoiler) ; commentateur (sous-titres) : le rapport au coup d'envoi, « They've seen it on tape … ». Corrigé au passage :
  le play-by-play échappait deux fois la note de scouting (« 2nd &amp; long »). Test navigateur `outils/site/test_memoire.js`
  (groupe site, indépendant de l'heure).
- **Mesures** (2 208 matchs, mêmes graines, film reconstruit depuis les GameFeeds des 4 dernières semaines ; mémoire
  coupée -> allumée) : **lectures 5,9 -> 7,1 par match** (dont 3,0 sur le film, 79 % justes) ; **justes 64 % -> 76 %** ;
  lectures au 1er quart-temps ≈ 1,6 -> 3,1 ; cassures 2,0 -> 2,2 (dont 0,3 « on tape » ; 0,9 avec un film qui porte la
  réputation des défenses) ; points 53,6 -> 53,7 ; victoires 39,7 – 61,1 % -> 40,0 – 60,9 %. **8 semaines enchaînées**
  (le film de chaque semaine nourrit la suivante) : points ≈ 53,8, lectures ≈ 6,7 (76 % justes), cassures ≈ 2,3, taille
  du film bornée ; moyenne des 8 semaines 38,9 % (SPK) – 59,8 % (FRG). Un écart par équipe de ± 3 points n'est pas
  mesurable ici (bruit ≈ 5 points par équipe sur ces échantillons) : la plage de 12.3 fait foi. Calcul : + 10 % par match.
- **Semaine du 26/10 produite** (`generer_semaine.py --lundi 2026-10-26`, notebook complet, sur une copie de `data/`) en
  **28,8 min** (idée 5 : 32 ; limite GitHub 75) ; `audit_moteur.py` : **0 anomalie bloquante, 0 alerte** (279 matchs,
  51,9 points par match — 54,0 avec l'idée 5 sur la même semaine : écart de l'ordre du bruit sur 279 matchs) ; **7,8
  lectures par match** (78 % justes), dont 3,3 sur le film (80 % justes) ; 2,5 cassures (0,3 « on tape ») ; film de la
  semaine suivante 0,85 Mo.
- **Contrôles** (exécution complète avec contrôles, **56,5 min** sur 4 cœurs, seule, **aucun échec**) : 12.2 vicies bis ✅
  (coupé = idée 5 à l'identique sur 4 matchs, film vide aussi, film du journal = film des GameFeeds, déterministe ; film
  de contrôle : 49 matchs, 6,0 lectures, 2,8 cassures dont 0,9 « on tape ») ; 12.3 ✅ équilibre **41,0 % (NVA) – 61,1 %
  (FRG)** (idée 5 : 39,9 – 63,0), identités nettes, ajustement hebdomadaire dans les plages, 53,9 points par match ; 13.2
  ✅ (Brier 0,2478, z² 1,05, biais − 1,2 %) ; **13.4** : avec les paramètres d'avant, ❌ extrêmes ± 0,042, écart moyen
  0,033, outsiders − 28,7 % (les avances tiennent mieux) — paramètres `LIVE_*` ré-ajustés pour la mémoire (13.1, nouvel
  outil `outils/moteur/fit_live.py` : maximum de vraisemblance sur 1 500 matchs, graines 3 100 000 + ; `GC_MEMOIRE=0`
  garde ceux d'avant) -> ✅ extrêmes ± 0,022, écart moyen 0,019, outsiders − 8,2 % ; 14.2 ✅ ; **412 tests unitaires** ;
  tests navigateur complets ✅ (`test_memoire.js`, `test_scouting.js`, `test_cellule427.js` compris).
- **Calibration** (`rapport_calibration.py --jusqua "12.2 vicies bis"`, 1 104 matchs, contre `GC_MEMOIRE=0`) : toutes les
  mesures de la ligue dans les tolérances (points 52,77 -> 52,73, passes 62,1 -> 61,9 %, yards par course 6,13 -> 6,12,
  complétion 64,8 -> 64,8 %, pertes de balle 2,41 -> 2,36) ; victoires par équipe hors 40-60 % pour 2 franchises allumée
  (CPH 64 %, CMT 36 %) comme pour 3 coupée (MNL 66 %, CPH, AEG 63 %) : 92 matchs par équipe, bruit ± 5 points.

### 66. Résultats du jour en cours seulement (21/10/2026)
**Demande de Guillaume (21/10)** : n'afficher que les résultats de la journée en cours (le mercredi 21/10, ceux du jour et
plus ceux du lundi 19 ou du mardi 20), avec des onglets fermés ou en étant dirigé vers le bon jour.
- **Avant** : le mercredi à 07:30, le tableau Live montrait les matchs terminés de mardi soir, le bandeau leurs scores,
  « Results 120 » (toute la semaine), et le calendrier filtré sur « Results » commençait par le lundi 19 (deux journées
  de 60 matchs à faire défiler avant d'arriver au jour).
- **Maintenant** (jour = date à Bruxelles, `dayKey` / `isToday`) :
  - **calendrier** : un onglet par jour (`<details>`) — titre, « TODAY », résumé (« 60 games · 60 final », « 27 games ·
    3 live · 24 final », « No results yet · first kickoff 10:00 ») ; **aujourd'hui ouvert, les autres jours fermés**
    (avant la semaine ou un jour sans match : le prochain jour de matchs) ; un toucher ouvre un jour passé, le choix
    tient jusqu'à minuit (le lendemain, la veille se referme) ; filtres All games / Upcoming / Results inchangés ;
  - **tableau Live** : tuiles des matchs terminés, compteur « Results », bandeau du haut et Big plays : les matchs du jour
    seulement. Le matin, avant le premier coup d'envoi : les matchs du jour à venir, « Results 0 », et le bandeau dit
    « Today's results appear here · first kickoff 10:00 ».
  - Inchangés : classements, fiches d'équipe (« Results this week »), History, Ranking, paris.
- Site seulement (cellule 427 synchronisée : le notebook n'a ni tableau de saison ni calendrier). Test navigateur
  `outils/site/test_jour.js` (groupe site, indépendant de l'heure : le serveur est réglé sur le 3e jour de la dernière
  semaine, à 07:30 puis 2 h après le premier coup d'envoi) — il échoue sur le site d'avant.

### 67. La poche et la ligne offensive (notebook 12.2 vicies ter, 21/10/2026 — allumée)
Feuille de route : « moteur plus intelligent », étape 7.1. Module `moteur/poche.py` (tests `test_poche.py`), cellule
**12.2 vicies ter** (après 12.2 vicies bis) ; interrupteur `GC_POCHE=0` : moteur d'avant à l'identique (contrôlé sur 4
matchs, référence calculée avant tout branchement) ; flux de hasard dédié « poche ». **Décisions de Guillaume (21/10)** :
plan validé ; rendus validés sur vidéos au ralenti ; pas de mise en évidence du duel perdu ; pas de semaine à produire
(les tests suffisent).
- **Avant** : la poche était un chrono (un temps avant la pression par passe, 12.2 quinquies), puis lancer, pression,
  scramble ou sack (bloc B) ; personne ne gagnait de duel, la poche n'avait pas de forme et le QB ne bougeait pas ; sur
  le site, la ligne reculait en ligne droite et les rushers fonçaient tout droit.
- **Duels** : à chaque passe, chaque rusher face à son bloqueur — EDGE contre tackle (bord), DT contre guard
  (intérieur), le centre double le DT le plus dangereux ; les blitzeurs prennent le centre, puis le RB / TE qui restent
  protéger (protection de l'extension, plan de jeu du bloc D), sinon ils arrivent libres. Marge : pass_rush / strength
  contre pass_block / strength.
- **Pression** : le temps avant la pression ne change pas d'origine (il est calibré : unités, rushers, protection, jeu de
  rush) ; il dit QUAND un duel cède, les marges disent LEQUEL (un profil, pas un niveau ; les stunts et l'interior
  collapse de l'extension poussent à l'intérieur, l'edge rush au bord). Forme : **bords** (la poche se courbe en fer à
  cheval et se referme), **intérieur** (le DT enfonce le guard dans le QB), **effondrée** (un second duel cède dans la
  foulée), **propre** (le QB lance avant).
- **Réaction du QB** (pocket awareness, mobilité) : il **monte** dans la poche (pression des bords), **glisse** de l'autre
  côté (pression intérieure) ou **sort** du côté libre et **lance en courant** (précision moindre, routes courtes et
  moyennes) ou jette le ballon hors du terrain (légal hors de la poche) ; sinon scramble ou sack, crédité au **rusher qui
  a gagné son duel**. Calibration : la pression arrive 0,12 s plus tôt (`AVANCE`), le temps que le QB regagne en
  réagissant — sans elle, la poche ajoutait de la force à l'attaque (sacks 9,6 -> 8,2 %).
- **GameFeed** (additif) : `play.pocket = {version, ttp, shape, duels: [{rusher, blocker, side, type, margin, free,
  double, t}], beaten, reaction, side, on_run}` ; `game.pocket_model`.
- **Site** (cellule 427 synchronisée) : la ligne recule en fer à cheval (tackles profonds et écartés, guards, centre) ;
  les EDGE contournent les tackles en courbe, les DT poussent droit ; le duel perdu cède (au bord, le tackle pivote ; à
  l'intérieur, le guard est repoussé dans le QB ; effondrée : un second cède aussi) ; le QB monte, glisse ou sort et lance
  en courant (le ballon part après sa sortie ; réception très précoce : pas de mouvement) ; le sack est fait par le
  rusher du duel perdu. Play-by-play : « steps up in the pocket », « slides away from the rush », « flushed right, throws
  on the run », « Oyelaran beats Lachance off the edge », « the pocket collapses — X beats Y », « X comes in unblocked » ;
  stats d'équipe « Throws on the run » ; fiche joueur « Pass protection : 7/8 duels won », « Pass rush : 2 pressures
  won » ; commentateur (sous-titres). Les play actions en roulé (BOOT) gardent leur dessin. Test navigateur
  `outils/site/test_poche.js` (groupe site, indépendant de l'heure).
- **Mesures** (552 matchs, mêmes graines, poche coupée -> allumée) : sur ≈ 15 passes sous pression par match, poche pliée
  par les bords 45 %, enfoncée au centre 31 %, effondrée 24 % ; le QB monte 3,2 fois, glisse 1,7 fois, sort 4,2 fois par
  match ; ≈ 2 lancers en courant par match (complétion 51 %, 64 % dans la poche) ; sacks 9,55 -> 9,16 %, complétion
  65,2 -> 64,1 %, yards par passe 7,30 -> 7,21, points 53,8 -> 53,2.
- **Contrôles** (21/10, en local) : notebook complet ✅ (12.2 vicies ter sur 25 matchs : 2 lancers en courant par match,
  complétion 42 % en courant / 63,5 % dans la poche, sacks crédités au vainqueur du duel 100 % ; 12.3 : toutes les
  franchises entre 36 et 64 % ; 13.2 : Brier 0,2472 contre 0,2552 pour la formule de notes ; 13.4 : cotes en direct
  calibrées, pas de réajustement) ; rapport de calibration (1104 matchs, `GC_POCHE=0` -> `1`, `--jusqua "12.2 vicies
  ter"`) : toutes les statistiques dans les tolérances (complétion 64,8 -> 63,3 %, sacks 9,9 -> 9,8 %, yards par passe
  7,45 -> 7,37, points 52,7 -> 51,8, temps par match ×1,11) ; la plage 40-60 % par équipe du rapport sort pour quelques
  équipes des deux côtés (92 matchs par équipe, bruit ± 5 points, voir section 65) — l'équilibre est jugé par 12.3 ;
  427 tests unitaires, tests navigateur (dont `test_poche.js`) ✅.

### 68. Les pénalités pendant l'action (notebook 12.2 vicies quater, 21/10/2026 — allumées)
Feuille de route : « moteur plus intelligent », étape 7.2. Module `moteur/penalites.py` (tests `test_penalites.py`),
cellule **12.2 vicies quater** (après 12.2 vicies ter) ; interrupteur `GC_PENALITES=0` : moteur d'avant à l'identique
(contrôlé sur 4 matchs, référence calculée avant tout branchement) ; flux de hasard dédié « penalites ». **Décisions de
Guillaume (21/10)** : seulement les fautes pendant l'action (holding, roughing the passer, interférences, illegal
contact ; pas de false start, offside, delay of game, illegal formation) ; ≈ 8 drapeaux par match ; accepter / refuser
selon la probabilité de victoire ; rendus validés.
- **Avant** : aucune pénalité, ni dans le moteur ni sur le site.
- **Qui commet la faute** (un profil, pas un niveau) : holding offensif — le bloqueur qui perd son duel de protection
  (poche 7.1), à la course un bloqueur faible au bloc de course ; holding défensif et illegal contact — un défenseur en
  couverture, selon sa discipline (bloc C) ; interférence défensive — le défenseur responsable de la cible, sur un ballon
  disputé, plus souvent loin ; interférence offensive — la cible ; roughing — le rusher qui a gagné son duel, bien plus
  souvent sous pression. Une identité « discipline » (AEG, MRD, BST, GRZ) en commet moins. Un drapeau au plus par action.
- **Ce qu'elle coûte** (règles NFL, moitié de la distance près des en-buts) : 10 yards et essai rejoué (holding
  offensif, OPI) ; 5 yards et premier essai (holding défensif, illegal contact) ; ballon à l'endroit de la faute et
  premier essai (DPI ; aux 1 dans l'en-but) ; 15 yards et premier essai (roughing ; ajoutés à la fin d'une passe
  complétée). Acceptée, la faute **annule l'action** : ni yards ni stats (porteur, défenseur crédité, stats de saison
  14.1), le temps a passé. Pas de faute de la défense sur une interception, un fumble ou un safety, pas de roughing sur
  un touchdown (cas où la faute annulerait un changement de possession ou s'appliquerait au coup d'envoi). Non retenus
  (très rares) : le holding dans son en-but (safety) — moitié de la distance à la place —, l'essai sans temps après une
  faute de la défense quand la mi-temps se termine.
- **Accepter / refuser** : l'équipe qui subit la faute garde l'état qui lui donne la meilleure probabilité de victoire
  (`moteur/valeur.py` : même loi de la marge finale ; points attendus d'un essai selon down, distance et position).
- **GameFeed** (additif) : `play.penalty = {version, type, name, team, player {id, name, pos, number}, chooser, accepted,
  declined, wp {accept, decline}, yards, nullified, auto_first, replay_down, after {yl, down, togo}, play_before {result,
  gain, text}}` ; action annulée : `result` « penalty », `gain` = yards de la pénalité, l'action jouée dans `play_before` ;
  `game.penalty_model`.
- **Site** (cellule 427 synchronisée) : l'action annulée est dessinée comme elle a été jouée ; un drapeau jaune part au
  moment de la faute, sur le joueur qui l'a commise, et reste sur le terrain jusqu'à l'action suivante ; puce « FLAG »,
  puis l'appel (« FLAG · HOLDING · 10 YDS · REPEAT DOWN », « +15 ROUGHING THE PASSER », « FLAG DECLINED ») ;
  play-by-play « PENALTY on CTX: Holding, offense, #74 Lachance, 10 yards, repeat 3rd down — no play (Kian Morrow run,
  +6) », « Flag: Illegal contact, defense, #33 Sandoval — declined » ; stats d'équipe « Penalties (yards) », fiche
  joueur « Penalties » ; commentateur (sous-titres). Test navigateur `outils/site/test_penalites.js`.
- **Audit** (`audit_moteur.py`, `check_penalty`) : type dans la liste, équipe, joueur, accepté XOR refusé, choix conforme
  à la probabilité de victoire, action annulée ⇔ « penalty », pas de points sur une action annulée, down / distance
  après la pénalité, yards bornés ; repère « drapeaux_par_match » (alerte hors 4-12).
- **Mesures** (144 matchs) : 8,3 drapeaux par match (7,1 acceptés, 1,2 refusés, ≈ 71 yards acceptés) — holding offensif
  3,2, holding défensif 2,0, interférence défensive 1,4, illegal contact 0,6, roughing 0,55, interférence offensive 0,5.
- **Contrôles** (21/10, en local) : notebook complet ✅ (12.2 vicies quater sur 25 matchs : 8,1 drapeaux par match ;
  12.3 : toutes les franchises entre 36 et 64 % ; 13.2 : Brier moteur − formule −0,0078 ; 13.4 : cotes en direct
  calibrées, extrêmes ± 0,024, pas de réajustement) ; audit de la semaine exportée par 14.2 (279 matchs) : 0 anomalie,
  0 alerte, 7,96 drapeaux par match ; rapport de calibration (1104 matchs, `GC_PENALITES=0` -> `1`, `--jusqua "12.2
  vicies quater"`) : toutes les statistiques dans les tolérances (complétion 63,3 -> 63,1 %, yards par passe 7,37 ->
  7,27, points 51,8 -> 51,9, premiers essais 41,8 -> 43,5, drives 20,3 -> 19,8, temps ×1,05) ; la plage 40-60 % par
  équipe du rapport sort pour MNL, CPH, SPK (92 matchs par équipe, bruit ± 5 points ; 12.3 sur 2208 matchs : 51, 59,
  42 %) ; 443 tests unitaires, tests navigateur (dont `test_penalites.js`) ✅.

### 69. Le banc, les packages, la fatigue et les rotations (notebook 12.2 vicies quinquies, 21/10/2026 — allumés)
Feuille de route : « moteur plus intelligent », étape 7.3. Module `moteur/rotations.py` (tests `test_rotations.py`),
cellule **12.2 vicies quinquies** (après 12.2 vicies quater) ; interrupteur `GC_BANC=0` : moteur d'avant à l'identique
(contrôlé sur 4 matchs et sur un GameFeed, référence calculée avant tout branchement) ; flux de hasard dédié
« rotations ». **Décisions de Guillaume (21/10)** : plan validé, choix compris ; rendus validés sur captures.
- **Avant** : 25 joueurs par franchise, personne ne sortait jamais ; seule fatigue : le plafond de « touches » du porteur
  (≤ 3 yards) ; en nickel / dime pas de 3e CB, en 12 personnel pas de 2e TE (le site plaçait le LB3 en nickel back).
- **7.3.1 — le banc** (extension des rosters de 12.1 : `build_franchise` enveloppée) : 11 remplaçants par franchise (36
  joueurs, 264 dans la ligue) — QB2, RB3, WR4, TE2, OT (`<équipe>_RT2`), OG (`<équipe>_LG2`), EDGE3, DT3, LB4, CB3, S3 —
  dans `team.bench`, pas dans `team.roster` (le moteur ne les voit que quand ils entrent). Niveau 7,4 points sous le
  titulaire en moyenne (2,7 à 12,2 ; DT3 et EDGE3, qui jouent beaucoup, plus près) ; profils **vétéran** (29-33 ans,
  sans marge), **jeune à potentiel** (21-24 ans, potentiel 8-12, progresse avec ses snaps), **spécialiste** (proche du
  titulaire sur sa spécialité : slot corner, pass rush specialist, swing tackle…) — 96 / 96 / 72 ; SPK a 6 jeunes, CTD 6
  vétérans. Noms tirés des réservoirs des recrues (12.1) : aucun des 467 noms déjà portés (rosters, états des joueurs et
  retraités de toutes les semaines de `data/weeks`), aucun deux fois ; les doublons existants restent ; avec le banc, les
  recrues futures sont nommées sans doublon dans la ligue. Numéros uniques dans l'équipe et dans la plage du poste (les
  titulaires gardent les leurs). Bloc E : remplaçants dans l'état des joueurs (`banc`, profil de départ), groupes
  d'anti-inflation, de forme et d'expérience à part (les titulaires évoluent exactement comme sans banc : test), la
  recrue d'une place du banc est un jeune ; participation = 1,5 × part des snaps. Notes d'unité sur les titulaires.
- **7.3.2 — les packages** : chaque action a son alignement (11 places par unité, celles du site) ; le personnel de
  l'appel fait entrer les joueurs — 2e TE en 12 personnel (place du WR3), fullback (RB2) en 21 / 22, WR4 en 10 et en
  empty (passes), 6e OL en HEAVY ; le paquet défensif aussi — CB3 en nickel (place du LB3), CB3 et S3 en dime, LB4 en
  goal line. Le roster de l'action est l'unité alignée : cibles, couverture (le CB3 prend le slot en homme), duels de la
  poche, plaqueurs et pénalités portent le bon joueur ; rosters rendus à la fin du drive.
- **7.3.3 — fatigue et rotations** : énergie 0-100 par joueur ; un snap coûte selon le poste (DT 3,5, RB 3,1, EDGE 3,0,
  OL 1,6, QB 0,7 ; × 1,6 sur une action d'au moins 15 yards ou 7 s ; × 1,3 pour la défense face au hurry-up de PLS, qui
  ne peut pas faire tourner pendant le drive) ; 1,5 rendu par snap passé hors du terrain, 35 à la mi-temps. Effet :
  0,1 point de note par point d'énergie d'écart à 85 (− 5 au plus, + 1,5 frais), sauf notes mentales et de botté — un
  profil, pas un niveau. Rotations du coordinateur (part des snaps visée, retard sur la part + énergie, préférence pour
  le joueur déjà sur le terrain) : DT ≈ 67,5 %, EDGE ≈ 75 %, RB1 ≈ 62,5 %, modulés par l'identité (FRG et CTD gardent
  leurs lignes, GLT et SPK tournent plus, MNL / PLS / TDL font tourner les RB). **Garbage time** : probabilité de
  victoire > 98 % dans les 8 dernières minutes du 4e quart-temps **et** au moins 17 points d'écart (écart au plan,
  après mesure : à 98 % seul, QB2 entrait dans 3 matchs sur 4, dès qu'une équipe menait d'une possession à 2 minutes)
  — les remplaçants entrent, QB2 compris. La fatigue des touches reste et s'ajoute.
- **Calibration** (garde-fou 3, `rotations.CALIBRATION`) : sans correction, la ligue marquait ≈ 2,4 points de plus
  (DT3, EDGE3, CB3 jouent un tiers à la moitié des snaps ; les courses réparties réduisent la fatigue des touches) : + 0,3
  (passe) et + 1,8 (course) aux notes d'unité défensives **jouées** quand le banc est allumé (pas aux notes du roster).
  Un premier réglage (+ 1,2 / + 2,0) tenait la ligue mais sortait BST (défense d'élite) du test d'équilibre 12.3 (65,5 %) :
  la correction porte surtout sur la course, là où le banc coûte. **GLT** garde un spécialiste « interior pass rusher »
  comme DT3 (`SPECIALISTE_EQUIPE`) ; 12.3 demande GLT **dans les deux premiers** aux sacks (au lieu du premier — décision
  de Guillaume du 21/10 : GLT et VEC sont à 4,8-4,9 sacks par match, l'ordre se joue au bruit).
- **GameFeed** (additif) : `roster[]` = 25 titulaires puis 11 remplaçants, `depth` (1 / 2), `profile` (starter ·
  veteran · prospect · specialist), `slot`, `covers`, `specialty`, `snaps`, `snap_pct`, `energy` (fin de match) ;
  `play.subs = [{in, out, pos (place), reason: package | fatigue | garbage, side}]` seulement quand l'alignement change ;
  `play.players.passer` = le QB aligné ; `game.home/away.unit_snaps` ; `game.rotation_model`. Stats de saison (14.1) :
  `snaps`, `team_snaps`, `snap_pct` ; passes au QB aligné.
- **Audit** (`check_rotations`) : rosters de 36 (titulaires puis remplaçants), numéros uniques dans la plage du poste ;
  alignement de chaque action reconstitué depuis `play.subs` — 11 par côté, postes de l'unité, personne deux fois,
  joueurs du roster ; porteur et passeur sur le terrain (bloquant), défenseur crédité sur le terrain (alerte) ; snaps
  cohérents ; noms des remplaçants uniques dans la ligue (alerte).
- **Site** (cellule 427 synchronisée ; rendus validés sur captures) : les points du terrain suivent `play.subs` (le 2e
  TE, le CB3 « Nickel back », le QB2 portent leur nom et leur numéro action par action) ; fiche joueur « Depth :
  Starter / Backup · profil », « Snaps : 42 (68 %) », énergie au coup de sifflet final ; onglet Players : tableau des
  snaps ; tableau de profondeur (titulaires / remplaçants) dans My team et Teams, chaque nom ouvre sa fiche ;
  play-by-play « QB2 X comes in — the game is out of reach », « Goal-line package: X comes in » et commentateur
  (sous-titres) seulement pour ces changements marquants. Test navigateur `outils/site/test_banc.js` (groupe site,
  indépendant de l'heure).
- **Mesures** (25 matchs de contrôle de la cellule, semaine de 279 matchs) : ≈ 320 changements par match (packages
  185, rotations 140, garbage 6) ; parts des snaps : DT1 / DT2 67 %, DT3 66 %, EDGE1 / 2 71 %, EDGE3 57 %, RB1 63 %, CB3
  48 % (nickel / dime), TE2 14 %, WR4 8 %, LB4 13 %, OL et QB 97 % ; QB2 dans un match sur quatre environ, 2-4 % des
  snaps ; énergie minimale d'un match ≈ 40-65. Calcul : + 9 % par match.
- **Contrôles** (21/10, en local) : rapport de calibration (1 104 matchs, `GC_BANC=0` -> `1`, `--jusqua "12.2 vicies
  quinquies"`) : toutes les statistiques dans les tolérances (points 51,9 -> 53,2, yards par course 6,12 -> 6,16,
  complétion 63,1 -> 63,7 %, sacks 9,9 -> 9,3 %, pertes de balle 2,40 -> 2,34, premiers essais 43,5 -> 44,1, temps par
  match × 0,70) ; la plage 40-60 % par équipe sort pour FRG (64,7 %) et SPK (36,4 %) allumé (SPK 35,3 % coupé ; 92 matchs
  par équipe, bruit ≈ 5 % : c'est 12.3, 184 matchs par équipe, qui juge) ; 12.3 : toutes les franchises entre 36 et 64 %
  (BST 62,2 %, PRM 41,0 %), identités tenues, 52,5 points par match ; audit d'une
  semaine de 279 matchs produite avec le banc : 0 anomalie, 0 alerte (51,3 points, 8,1 drapeaux par match) ;
  notebook complet ✅ (13.2 : Brier 0,2485 contre 0,2557 pour la formule de notes, z² 0,98, biais + 0,9 % ; 13.4 : cotes
  en direct dans la tolérance sans recalage, extrêmes ± 0,014, écart moyen 0,021 ; 14.2 : semaine validée et exportée,
  279 GameFeed), puis audit de cette semaine : 0 anomalie, 0 alerte (53,0 points, 8,2 drapeaux par match). En local,
  12.3 a été exécuté à part (≈ 7 Go : 2 208 matchs complets gardés ensemble, mémoire que Python ne rend pas avant les
  processus de 13.2 — dans ce conteneur, le noyau meurt en 13.2), et le notebook complet avec, à sa place, les mêmes
  matchs (mêmes graines) réduits aux équipes et aux scores, ce dont 13.2 a besoin ; 464 tests unitaires, tests
  navigateur (dont `test_banc.js`, `test_cellule427.js`) ✅.

### 70. Les blessures (notebook 12.2 vicies sexies, 22-23/10/2026 — allumées)
Feuille de route : « moteur plus intelligent », étape 7.4, la dernière de l'étape 7. Module `moteur/blessures.py` (tests
`test_blessures.py`), indisponibles de `moteur/rotations.py`, cellule **12.2 vicies sexies** (après 12.2 vicies
quinquies) ; interrupteur `GC_BLESSURES=0` : moteur de 7.3 à l'identique (contrôlé sur 4 matchs et sur un GameFeed,
référence calculée avant tout branchement) ; flux de hasard dédié « blessures ». **Décisions de Guillaume (22/10)** :
ses recommandations — l'absence commence la semaine suivante (les cotes publiées le samedi restent justes toute la
semaine), ≈ une sortie tous les deux matchs et ≈ 2 absents par équipe, une partie du corps et une durée (rien de
choquant à l'image), un joueur libre quand l'effectif est à court ; « si je ne relance pas après 1 h, lance la suite ».
- **7.4.1 — la blessure pendant le match** : à chaque action de l'attaque (les équipes spéciales ne changent pas),
  chaque joueur sur le terrain a un risque selon son poste (RB, LB, DT, TE, EDGE plus que les WR, les CB et le QB),
  bien plus grand s'il prend le coup (porteur plaqué × 9, plaqueur × 5, QB sacké × 14 ; course lancée × 1,5), sa
  fatigue (énergie de 7.3 sous 70 : jusqu'à × 1,8) et son âge (+ 6 % par an après 29 ans) ; au plus un blessé par
  action. Gravité : légère 37 % (il revient après 2 à 10 snaps de son unité), match 37 %, semaines 26 % (1 : 18 %,
  2 : 5 %, 3 : 2 %, 4 : 1 %) ; partie du corps selon la gravité (cheville, épaule, ischios, genou, commotion — jamais
  légère —, côtes, main…). Le remplaçant de la place entre (`play.subs` « injury », « return » au retour) : la
  profondeur monte (le WR2 passe WR1, le WR4 entre), une place sans joueur à son poste est prise par une famille
  voisine (`URGENCE` : le S3 glisse en CB…), en dernier recours (essai à 30 fois le taux) un blessé joue blessé. Le
  dernier QB valide ne se blesse pas. L'horloge s'arrête (« blessure »), sauf dans les 2 dernières minutes d'une
  mi-temps (elle garde sa règle). Le tirage a lieu à la fin de l'action, avant l'horloge (`advance_game_clock`).
- **7.4.2 — l'infirmerie** : une blessure de « semaines » rend absent à partir de la semaine suivante. L'état des
  joueurs (bloc E, `players_next_week`) garde l'infirmerie (`infirmerie` : partie, semaines restantes, semaine de la
  blessure ; la plus longue l'emporte ; un retraité en sort) ; au début de la semaine (`progression_debut_semaine`,
  AVANT les cotes de `run_week`), les absents sortent : notes d'unité recalculées avec leurs remplaçants, rotations
  sans eux (1er snap : changement « absence »), clé du cache des cotes. Une famille de postes qui a plus d'absents que
  de remplaçants valides signe un joueur libre pour la semaine (`<équipe>_FA<n>`, profil `free_agent`, 10 points sous
  le titulaire, nom jamais porté ; pas dans l'état des joueurs). Un absent ne joue pas, donc ne progresse pas
  (participation nulle). Le rapport est publié dans week.json : `injuries` = absents (avec leur remplaçant),
  signatures, puis, en fin de semaine, les nouvelles absences (`export_week` l'écrit : une ligne ajoutée en 14.2).
- **Pendant la semaine** (décision de Guillaume du 23/10, avant la fusion) : un blessé de « semaines » ne rejoue pas
  les matchs suivants de la semaine en cours, playoffs compris — **sans changer les cotes** publiées le samedi : les
  simulations des cotes (graines ≥ `ENGINE_ODDS_SEED_BASE`, celles des playoffs aussi) ne voient que les absents
  d'avant la semaine (ni les blessés de la semaine, ni les joueurs libres signés pendant la semaine ; clé du cache
  inchangée). Une subtilité pour les parieurs : le site le montre une fois la blessure jouée. Sa durée part de la
  semaine suivante (la fin de la semaine en cours s'ajoute) ; au calcul du samedi suivant, les cotes en tiennent
  compte. Une équipe à court signe un joueur libre aussitôt (pas au roster des matchs d'avant sa signature, ni dans
  week.json). Rapport : `injuries.in_week` et `in_week_signings` (match, action) ; le serveur ne les publie qu'une fois
  l'action jouée ; GameFeed des matchs suivants : le blessé « out » (`absence.in_week`), changement « absence » au 1er
  snap. Site : « Hurt Tue · out this week + 1 wk » au rapport, « OUT » au tableau de profondeur, « Out: … » sur les
  tuiles des matchs à venir. Audit : un blessé de « semaines » est « out » dans tous les matchs suivants de son équipe
  (bloquant). Deux semaines enchaînées : 47 puis 35 blessés de « semaines », jamais alignés ensuite ; 12 et 13 joueurs
  libres signés pendant la semaine ; 47 absents avant les cotes de la semaine 2 (≈ 2 par équipe).
- **Audit, au passage** : un match de playoffs peut avoir plusieurs prolongations (règle 11.6) — le quart-temps 6 d'une
  double prolongation n'est plus « impossible » (l'audit aurait bloqué la publication du samedi).
- **GameFeed / week.json** (additifs) : `play.injury` {id, name, team, pos, part, severity: minor · game · weeks,
  weeks, returns}, `game.injuries`, `game.injury_model`, `roster[].injury` (blessure du match) ; `roster[].status`
  (active · out) et `roster[].absence` ; reasons de `play.subs` : `injury`, `return`, `absence`. **Serveur** : le site
  ne reçoit ni la blessure d'une action pas encore jouée (`game.injuries`, `roster[].injury` filtrés par les actions
  révélées), ni les nouvelles absences de la semaine (le rapport public : absents et signatures) — test `Blessures`
  de `test_serveur.py`.
- **Audit** : un absent n'est jamais aligné, un blessé (sauf blessure légère) ne revient pas, le blessé est sur le
  terrain à son action, blessures du match = actions avec une blessure ; rapport et rosters concordants (absents
  « out », joueurs libres au banc) ; d'une semaine à l'autre, les absents sont ceux de l'infirmerie publiée par la
  précédente (bloquant) ; plus de 4 absents par équipe : alerte. Rosters de 36 + joueurs libres acceptés.
- **Site** (cellule 427 synchronisée ; rendus montrés sur captures le 23/10) : après l'action, une croix médicale à
  côté du blessé et son étiquette « INJURED » ; play-by-play (« Injury: X (RB), ribs — will not return », puis « Y comes
  in for the injured X », « X returns ») et commentateur (commotion à part) ; fiche en match : bandeau « Injured ·
  ribs — will not return » ; Teams / My team : « Injury report · published before the odds » (joueur, blessure,
  « Out · 2 wks », remplaçant ; joueurs libres signés), tableau de profondeur (absent « OUT · knee », joueur libre
  « FA · Free agent »), fiche d'un absent ; tuiles : « Out: … » (titulaires absents). Test navigateur
  `outils/site/test_blessures.js` (groupe site, indépendant de l'heure).
- **Mesures** : 276 matchs (une semaine) : 0,51 blessure par match (légères 0,18, match 0,18, semaines 0,15 ; RB
  devant WR, OL, EDGE, S, LB ; 4 QB sur 141) ; 1,75 nouvel absent par équipe et par semaine (avant la retouche des
  longues : ≈ 1,5 attendu) ; deux semaines enchaînées (`run_week`) : 41 absents en semaine 2 (1,7 par équipe), 10
  joueurs libres, aucun absent aligné sur 42 000 actions, 54 absents annoncés pour la semaine 3 (2,25 par équipe).
- **Contrôles** (23/10, en local) : rapport de calibration (1 104 matchs, `GC_BLESSURES=0` -> `1`, `--jusqua "12.2
  vicies sexies"`) : toutes les statistiques dans les tolérances (points 53,2 -> 53,3, complétion 63,6 -> 63,7 %,
  sacks 9,3 -> 9,2 %, yards par course 6,16 -> 6,16, pertes de balle 2,35 -> 2,35) ; ONX et FRG hors de 40-60 %
  déjà blessures coupées (bruit, 12.3 juge) ; notebook complet ✅ (13.2 : Brier 0,2489 contre 0,2546 pour la formule
  de notes, z² 0,95, biais + 0,2 % ; 13.4 : cotes en direct dans la tolérance sans recalage, extrêmes ± 0,016, écart
  moyen 0,017 ; 14.2 : semaine validée et exportée, 279 GameFeed, 42 nouvelles absences au rapport) ; audit de cette
  semaine : 0 anomalie, 0 alerte ; 12.3 à part (même raison qu'en 7.3) : toutes les franchises entre 36 et 64 % (BST 61,7 %, ONX 40,5 %),
  identités tenues (sacks GLT, défense BST…), 52,6 points par match ; 479 tests unitaires (dont `test_blessures.py`, le
  test `Blessures` du serveur), tests navigateur (dont `test_blessures.js`, `test_banc.js`, `test_cellule427.js`) ✅.

### 71. Le chat — étape 1 : le serveur (26/10/2026)
Bloc 3 (espace de discussion). **Décisions de Guillaume (26/10)** : ses recommandations — salon General et un salon par
match (direct puis replay), ligues en V1.1, pas de messages privés ; lecture libre, écriture réservée aux comptes ;
messages gardés 30 jours, signalements et décisions 6 mois, masqué au 3e signalement ; pas de lien en V1 ; une PR pour
les étapes 1 et 2 (serveur, puis salon General dans la page), une pour l'étape 3 (salons de match et anti-spoiler).
**Étape 1 = serveur seul : rien ne change sur le site** (la page ne sait pas encore afficher le chat).
- **Interrupteur `GC_CHAT`** : `off` (défaut, et toute autre valeur) — routes du chat en 404, `/api/delta` identique
  à l'octet près à la version d'avant (contrôlé, horloge figée) ; `read` — lecture seule (incident) ; `on`.
  `GC_CHAT_DAYS` : durée de conservation des messages (défaut 30 jours).
- **Salons** : `general` ; `m:<semaine>:<id du match>` (ex. `m:2026-10-26:w5-r01`), ouvert à l'écriture 30 min avant
  le coup d'envoi (une affiche de playoffs encore cachée reste fermée), lisible ensuite jusqu'à la purge (replay).
- **Écrire** : comptes seulement (pas un invité) ; pas un compte de moins de 10 min ; pas un pseudo qui pourrait passer
  pour l'équipe (admin…, snapline, moderat…, ou les mots staff, support, official, system, team, modo — « supporter »,
  « Badminton » passent) ; pas un banni. Pseudo affiché = pseudo du compte au moment du message (unique), avec l'équipe
  favorite. Auteur public = identifiant opaque `a` (HMAC de l'id du joueur, clé tirée une fois et gardée dans la base) :
  **ni id interne, ni jeton, ni adresse IP, ni e-mail** dans une réponse ; l'adresse IP n'est jamais stockée.
- **Texte** : une ligne, 280 caractères ; caractères invisibles et de sens d'écriture retirés, un signe diacritique
  par lettre au plus. Filtre `static/chat_filtre.txt` (anglais, français, néerlandais ; relu tout seul quand il change ;
  jamais servi) : `[bloque]` refusé (`message_blocked`), `[masque]` en astérisques ; chiffres « leet » et sosies
  cyrilliques compris, « f u c k » lu comme un mot, sans faux positif sur « as », « assist », « Scunthorpe »,
  « niggling », « Niger », « Raccoon », « 3.5 yds » (testé). Liens refusés sauf snapline.live ; e-mails et numéros de
  téléphone refusés (`contact_not_allowed`). Le texte est rendu tel quel : la page devra l'afficher par `textContent`.
- **Débit** (en mémoire : un seul processus) : 1 message toutes les 3 s, 10 par minute, 300 par jour, pas deux fois le
  même en 2 min ; 30 par minute depuis une même adresse, tous comptes.
- **Temps réel** : interrogation courte. `/api/delta` porte `chat: {general: <dernier id>, rev}` (badge des non-lus,
  aucune requête de plus panneau fermé) ; le panneau ouvert lit `GET /api/chat?room=…&after=<id>&rev=<n>` toutes les
  3 s, servi par un tampon des 300 derniers messages de 32 salons au plus (pire cas mesuré ≈ 9 Mo ; 0,02 ms par appel).
  `gone` = messages retirés depuis `rev` (masqués, effacés) ; `reset` : trop de retraits manqués, recharger le salon.
- **Anti-spoiler, salon de match** : chaque message porte `at` = nombre d'actions que l'auteur avait vues, borné au
  direct (personne ne prétend avoir vu plus loin). Un score qui n'est pas celui de cette position (dans un sens ou dans
  l'autre), ou un mot de fin de match (won, final, overtime…), renvoie le message au point le plus loin connu.
  Lecture d'un replay : `upto=<position>` donne les messages déjà « vus » et, à part, `pending` (ceux d'après, que la
  page montrera quand le spectateur y arrivera ; `pend_more` : il y en a d'autres, relire plus loin) ; `far` =
  position du direct. **General** : chaque message porte les
  équipes citées (`teams` : abréviation en majuscules exactes, nom, ville ou surnom) et `sc: 1` s'il ressemble à un
  score ou à une fin de match — la page floutera (étape 3) ceux qui citent un match que le spectateur n'a pas fini.
- **Signaler** (comptes ; un par compte et par message ; 20 par heure) : spam, abuse, hate, spoiler, other. Au 3e
  signalement de comptes différents, le message est masqué en attendant l'administrateur. L'auteur **efface** son
  propre message (et ses signalements).
- **Administration** (`GC_ADMIN_KEY`, 10 essais faux par adresse en 15 min ; marche aussi chat coupé) :
  `POST /api/admin/chat` `{key, action, …}` — `reports` (messages signalés ou masqués à revoir, bannissements),
  `author {a}` (100 derniers messages d'un auteur), `hide {id, reason}`, `unhide {id}` (revu : ne sera plus masqué
  automatiquement), `ban {a, days, reason}` (`days` 0 = définitif ; masque aussi ses messages des dernières 24 h),
  `unban {a}`, `post {room, body}` (message « Snapline » avec badge), `purge`. Le motif est montré à l'auteur
  (`/api/chat/status` : `notices`, `ban` — exposé des motifs, DSA art. 17). Page `/admin/chat` : section 72 ; en ligne
  de commande :
  ```
  curl -X POST https://snapline.live/api/admin/chat -H 'Content-Type: application/json' \
       -d '{"key":"<GC_ADMIN_KEY>","action":"reports"}'
  curl -X POST https://snapline.live/api/admin/chat -H 'Content-Type: application/json' \
       -d '{"key":"<GC_ADMIN_KEY>","action":"ban","a":"8ba318ee9f","days":7,"reason":"Spam"}'
  ```
- **Conservation** : messages `GC_CHAT_DAYS` jours (30), 200 000 au plus (les plus anciens partent) ; signalements et
  décisions (avec le texte du message masqué) 6 mois ; bannissements temporaires finis retirés. Purge au plus une fois
  par heure, à la lecture (pas de fil de plus). ≈ 220 octets par message en base : 10 000 messages ≈ 2,2 Mo
  (volume de 500 Mo). Tout est dans `gamecenter.db`, donc dans `/api/backup`.
- **Sécurité** : écritures en JSON seulement (`Content-Type: application/json`, sinon 415 : un formulaire d'un autre
  site ne peut pas écrire à la place d'un joueur ; de toute façon le jeton n'est pas dans un cookie).
- **Routes** : `GET /api/chat?room=&after=&upto=&rev=` (lecture libre) · `POST /api/chat/status {token}` ·
  `POST /api/chat/post {token, room, body, at}` · `POST /api/chat/delete {token, id}` ·
  `POST /api/chat/report {token, id, reason}` · `POST /api/admin/chat`. Codes d'erreur (la page les traduira) :
  `chat_off`, `chat_read_only`, `account_required`, `account_too_new`, `pseudo_reserved`, `banned`, `room_not_found`,
  `room_closed`, `empty`, `too_long`, `message_blocked`, `links_not_allowed`, `contact_not_allowed`, `too_fast`,
  `too_many`, `duplicate`, `own_message`, `message_not_found`, `json_required`.
- **Tests** : `moteur/tests/test_chat.py` (18 tests, aucun ne lit l'horloge : instants tirés du calendrier de la
  semaine) — interrupteur, qui écrit, nettoyage, filtre (et ses faux positifs), liens, débit, signalements, effacement,
  administration, JSON obligatoire, purge, salon de match (position, ouverture, replay), équipes et spoilers, tampon et
  retraits. Essai de bout en bout avec uvicorn (HTTP réel) et mesure de mémoire faits en local.

### 72. Le chat — étape 2 : le salon General dans la page (26/10/2026)
Ce qu'on voit sur le site **une fois `GC_CHAT=on` posé sur Railway** (sans la variable : rien, la page, `/legal` et
`/api/delta` sont ceux d'avant ; `/admin/chat` répond 404).
- **Où** : bouton **Chat** dans la barre de gauche (entre Leagues et My bets) ; sur téléphone, où cette barre est
  cachée, une icône dans la barre du haut. Un point rose = nouveaux messages depuis la dernière lecture (le numéro du
  dernier message arrive avec `/api/delta`, aucune requête de plus). Tout est construit par le script seulement si le
  serveur annonce le chat (`#gf-server` porte `chat`) : chat coupé, le DOM est celui d'avant.
- **Le panneau** : à droite, par-dessus le bulletin, sans voile (le tableau reste utilisable) ; plein écran sur
  téléphone (la page dessous devient inerte). Ouvert : `/api/chat` toutes les 3 s, pas quand l'onglet est caché ; au
  plus 120 messages dans la page (iPad). Ouvrir un match (grand écran, « Bigger field ») ferme le panneau ; le chat
  dans un match et l'anti-spoiler viennent à l'étape 3. Pas de notification push pour le chat.
- **Lire et écrire** : un invité lit et voit « Read along, or create a free account to chat » (bouton vers Settings).
  Un compte écrit (« Message as <pseudo> », Entrée envoie), voit son message tout de suite (« you ») ; compteur à partir
  de 240 caractères, envoi bloqué au-delà de 280. Chaque refus du serveur a sa phrase (lien, coordonnées, haine,
  débit, compte trop récent, pseudo réservé, banni avec la date et le motif) ; le texte refusé reste dans le champ.
  Mots masqués : « Sent. Some words were hidden with *** ».
- **Sur un message** (bouton « … ») : **Report** (Spam, Abuse, Hate, Spoiler, Other ; comptes seulement), **Mute**
  (cet appareil seulement ; « Unmute all » en bas), **Delete** pour son propre message. Un message masqué par la
  modération : l'auteur le voit en haut du panneau avec le motif (« Dismiss »). Message de l'équipe : badge
  **Snapline**.
- **Accessibilité** : panneau `role="dialog"` nommé, Échap le ferme et rend le focus au bouton ; liste `role="log"`
  sans annonce à chaque message : « 3 new messages » au plus toutes les 10 s, seulement si le focus est dans le chat ;
  champ avec un libellé visible ; menus au clavier (`aria-expanded`) ; cibles de 44 px au doigt ; mouvement coupé avec
  « réduire les animations » ; thèmes clair et sombre.
- **Sécurité** : tout texte venu du serveur est posé avec `textContent` (jamais en HTML) — testé avec
  `<img onerror>` ; écritures en JSON ; jeton dans le corps, jamais dans l'adresse.
- **Modération : `/admin/chat`** (en français, non indexée, sans cache, pas dans une iframe). La clé est tapée dans la
  page et gardée dans l'onglet seulement (`sessionStorage`). « À revoir » : messages signalés ou masqués, avec les
  motifs ; **Masquer** (motif demandé, montré à l'auteur), **Laisser (revu)**, **Bannir 1 jour / 7 jours /
  définitif** (confirmation ; masque aussi ses messages des dernières 24 h), **Ses messages** ; liste des
  bannissements avec **Lever** ; **Message de l'équipe** publié dans General.
- **Page légale** (`/legal#chat`, seulement chat allumé, texte dans `static/legal_chat.html`) : règles du chat
  (respect, pas de spam ni de lien, données personnelles, usurpation, spoilers), signaler (bouton ou contact), ce que
  nous pouvons faire et comment la personne est prévenue (motif, demande de réexamen au contact — DSA art. 16-17),
  effacer ses messages, durée (`GC_CHAT_DAYS`) ; dans « What we keep » : messages, signalements, décisions, durées,
  aucune adresse IP avec un message. Pas de publicité dans le panneau.
- **Tests** : `outils/site/test_chat.js` (groupe site de `tests_navigateur.sh`, deux serveurs : chat allumé et coupé ;
  indépendant de l'heure : l'âge des comptes est reculé dans la base) — invité, deux comptes, `<img onerror>`, mot
  masqué, lien refusé, compteur, signaler, masquer, effacer, administration depuis la page, ouvrir un match, téléphone
  390 px, page légale, aucune erreur JS ; `moteur/tests/test_chat.py` (19 tests) : la page ne reçoit `chat` que chat
  allumé, page légale et `/admin/chat` selon l'interrupteur.

### 73. Le chat — étape 3 : un salon par match, sans spoiler (26/10/2026)
Toujours derrière `GC_CHAT` (coupé : ni bouton, ni réglage, rien de chargé). Le serveur était prêt depuis l'étape 1
(section 71 : position `at` bornée au direct, score ou fin de match renvoyés au point le plus loin connu).
- **Où** : dans le grand écran d'un match de la semaine (en direct, ou en replay depuis le tableau, le calendrier, une
  équipe…), bouton bulle **Match chat** dans l'en-tête, à côté de « Bigger field ». Pas de salon pour un match hors
  calendrier (exhibition, fichier GameFeed chargé). Le tiroir s'ouvre à droite du match ; plein écran sur téléphone en
  vue normale. En **« Bigger field »**, le bouton reste à côté du bouton de sortie (et s'efface avec lui) et le tiroir
  vit dans le panneau du match : sur un téléphone tenu droit, il suit le match tourné ;
  le tiroir en prend un peu moins de la moitié et le terrain reste visible. Fermer le match ferme son chat ; ouvrir le chat General ferme le match (étape 2).
- **Synchronisé à l'action** : la page compte les actions que le spectateur a vues (le score à l'écran est celui
  d'après ces actions). Au chargement, `/api/chat?upto=<position>` donne les messages écrits jusque-là et, à part, ceux
  d'après ; ceux-ci apparaissent quand l'écran y arrive (contrôle toutes les 0,5 s). Revenir en arrière dans un replay
  recharge le salon à la nouvelle position. En direct, tout le monde est au même point. Un message écrit porte la
  position de son auteur ; s'il parle d'un score qui n'est pas celui de ce moment (ou du résultat), le serveur le met
  à la fin et l'auteur lit « Sent. It talks about the score or the result, so people watching a replay see it once
  they reach the live point ». Ses propres messages s'affichent toujours tout de suite.
- **General, bouclier anti-spoiler** (Settings › **Chat spoiler shield**, allumé par défaut, à côté de « Hide scores ») :
  un message qui ressemble à un score ou à une fin de match (`sc`) et qui cite une équipe (`teams`) dont un match de la
  semaine a commencé sans avoir été regardé ici jusqu'au bout (mémoire « vu » du site) est replié : « Possible
  spoiler · CTX · tap to show ». Son texte n'est mis dans la page qu'au toucher. Ses propres messages et ceux de
  l'équipe ne sont jamais repliés.
- **Accessibilité** : tiroir `role="dialog"` nommé (« CTX @ CMT · chat »), Échap ferme d'abord le chat puis le match,
  le focus revient au bouton ; même liste, mêmes annonces groupées, mêmes menus que General ; le pli est un bouton
  qui dit l'équipe (« Possible spoiler about Cortex Foxes. Show the message »).
- **Le code de l'étape 2 est partagé** : General et un match utilisent les mêmes fonctions (liste, menu, signaler,
  masquer, effacer, pied avec le champ), chacun avec son état (`CH`, `MC`) ; masquer une personne vaut partout.
- **Tests** : `outils/site/test_chat_match.js` (groupe site ; horloge des serveurs posée par `GC_DEMO_AT` 3 h après le
  premier coup d'envoi de la dernière semaine, indépendant de l'heure) — pas de chat chat coupé ni hors calendrier ;
  replay à l'action 10, 45, 5 puis à la fin ; écrire depuis le replay (position, score renvoyé à la fin) ; Échap ;
  « Bigger field » sur ordinateur et sur un téléphone tenu droit ; bouclier (replié, montré au toucher, réglage, matchs
  vus) ; aucune erreur JS. `test_chat.js` (étape 2) passe toujours.

### 74. Refonte des playbooks — étape 1 : mesurer l'identité de jeu (27/10/2026)
Rien ne change dans le moteur ni dans le site : un outil de mesure, et des fiches à valider avant l'étape 2.
- **Outil** : `python3 outils/moteur/identite_playbooks.py` (dernière semaine ; `--semaines N`, 0 = toutes ;
  `--weeks` autre dossier ; `--md fichier` rapport Markdown ; `--json fichier`). ≈ 4 s par semaine. Lit les GameFeed
  des matchs et compte, par franchise, les appels de course ou de passe (genou et spike exclus ; un scramble compte
  comme la passe appelée) : familles (courtes, intermédiaires, profondes, écrans, play-action / bootleg, RPO, courses
  intérieures, en force, extérieures, option / QB), concepts, formations, personnel, plays, motion ; situations
  (1er & 10, 3e et long, courte distance, zone rouge, 4e tentés) ; défense de l'équipe qui défend (concepts, blitz,
  homme, paquets, fronts, stunts, ballons récupérés). Puis : signatures (concept ≥ 3 % et ≥ 1,5 fois la ligue), plays
  exclusifs, écart à la ligue et entre franchises (Jensen-Shannon sur les concepts).
- **Constat (semaine 2026-10-26)** : 248 plays différents dont 3 exclusifs, écart moyen 0,062, 14 paires sous 0,04
  (BST–MRD 0,019). Rapport : `programme/Refonte_playbooks_mesure_2026-10-26.md` ; fiches et cibles :
  `programme/Refonte_playbooks_fiches.md`.
- **Tests** : `moteur/tests/test_identite_playbooks.py` (deux matchs fabriqués : classement, situations, sens
  d'attaque, défense attribuée, exclusifs, signatures, écarts, rapport).

### 75. Refonte des playbooks — étape 2 : l'identité de jeu des franchises (27-28/10/2026)
Fiches validées par Guillaume le 27/10 (`programme/Refonte_playbooks_fiches.md`, avec les décisions). Cellule
**12.2 vicies septies** (après les blessures), module `moteur/identite_franchises.py`. Interrupteur `GC_IDENTITE`
(allumé ; `0` : moteur d'avant à l'identique, contrôlé par la cellule sur 3 matchs). Les semaines publiées ne changent
pas ; les équipes de LEAGUE non plus.
- **Correction** : les préférences de formation de l'extension (12.2 decies, 22 formations) n'étaient appliquées qu'à
  CTX, VEC, AEG et MNL ; elles le sont aux 24.
- **Playbook d'identité** (enveloppe de `franchise_playbook`) : multiplicateurs de concepts et de formations par
  franchise (`ATTAQUE`) ; le budget course / passe du coordinateur ne change pas. **Plays exclusifs** (`EXCLUSIFS`,
  110 : 4 à 6 par franchise) : combinaisons formation × concept existants créées pour une seule franchise, ou play de
  l'extension réservé à sa franchise ; les autres le perdent sans perte de poids pour le concept. **Feuille d'appel**
  de la franchise (`SITUATIONS` : zone rouge d'APX, court de GMB…), **menu** resserré de PLS (`MENU`), **motion**
  (`MOTION`, 8 franchises, flux « id-motion »), **ZPH en 10 personnel** sur ses formations spread (le WR4 du banc
  prend la place du TE), **défense** (`DEFENSE` : couvertures et blitz du coordinateur, paquets, rush, fronts).
- **Sortis de la réserve** de l'extension : `SALEM` (passe à trois niveaux, famille de SAIL ; GRZ, CTD) et
  `SPILL_PROTECTION` (pression à 5 contre la course, effet par classe de course `PAQUET_COURSE` ; GRZ, FRG). Le site
  dessine SALEM (tables `CONCEPT_ROUTE`, `PASS_ASSIGN`, `TARGET_DEFAULT`, cellule 427).
- **Systèmes réels** de référence (`SYSTEMES`) : Walsh (AXM), Leach (ZPH), Mike Shanahan (TDL), Kyle Shanahan / McVay
  (MRG), Air Coryell (NVA)…
- **Mesure** (semaine de test, 276 matchs, 3 graines) : écart moyen à la ligue 0,111-0,115 (avant 0,064), aucune paire
  sous 0,05 (avant 14 sous 0,04), 352 plays joués dont 121 par une seule franchise (avant 248 dont 4), 3 signatures ou
  plus pour toutes les franchises sauf CTX (« Adapt » : pas de dominante, par fiche) et parfois ONX. Points par match
  53,0 (avant 54,1) : à recaler avec le reste à l'étape 3 (calibration, cotes, audit, temps du samedi).
- **Étape 3 (28/10)** : `python3 outils/moteur/equilibre_identite.py` joue le test d'équilibre de 12.3 (2 208 matchs,
  mêmes graines) identité coupée puis allumée (`--coupe` réutilise un passage coupé, `--boucle` pour régler) :
  victoires de 0,421 à 0,576 (coupée : 0,405 à 0,617, BST hors limite), toutes les mesures de la ligue dans les
  tolérances de `rapport_calibration.TOLERANCES` (points 52,6 -> 53,6), 277 ms par match (coupée 274). Réglage : ZPH
  garde le 10 personnel hors du SHOTGUN de base, SPK moins de verticales et de jet sweeps, AXM un jeu court moins appuyé,
  BST moins de courses ; identités tenues (écart moyen 0,109, paire la plus proche 0,044).
- **Outils** : `python3 outils/moteur/semaine_identite.py` (semaine de test : moteur chargé une fois, ≈ 8 min, puis
  ≈ 30 s par semaine ; `--identite on/off`, `--graine`, `--garder` ; `--boucle dossier` pour régler le module sans
  recharger le notebook) ; `node outils/site/capture_identite.js <GameFeed> <sortie>` (captures : SALEM, ZPH en 10
  personnel, un exclusif).
- **Tests** : `moteur/tests/test_identite_franchises.py` (tables connues du moteur, exclusifs, playbook d'identité,
  feuille d'appel, motion déterministe, personnel, défense, SALEM et SPILL_PROTECTION) ; la cellule vérifie budgets,
  exclusifs jouables et réservés, déterminisme, GameFeed valides, interrupteur coupé.

### 76. Correctif : un drive n'est plus coupé à 20 actions (28/10/2026)
Trouvé par le calcul d'essai de la semaine du 02/11 (refonte des playbooks, étape 3) : un drive de GMB de 20 actions
finissait par 1er & but aux 8 (holding défensif accepté sur un 4e essai), puis le ballon passait à l'adversaire au même
endroit. `simulate_drive_franchise` (12.2) et ses enveloppes ont `max_plays = 20` par défaut ; la boucle qui s'arrête à
20 actions laisse le résultat par défaut, `TURNOVER_ON_DOWNS`. Rare (1 drive sur 1 155 matchs publiés), plus probable
avec les pénalités ; l'audit le classe bloquant (« après la pénalité ») et la semaine ne serait pas publiée.
- Cellule **12.2 vicies octies** (après l'identité) : le drive d'une franchise reçoit `max_plays = 60`
  (`DRIVE_MAX_ACTIONS`, jamais atteint). Les drives de moins de 20 actions ne changent pas (3 matchs de référence
  contrôlés), le hasard non plus. Interrupteur `GC_DRIVE_LONG` (`0` : coupure à 20 actions, à l'identique).
### 77. Mesure de l'audience : liens courts et tableau de bord (promotion, étape 9.1 — 28/10/2026)
**Décisions de Guillaume (28/10)** : plan de l'étape 9 validé (`programme/Promotion.md`, section 9) ; on commence par
mesurer. Le serveur compte lui-même ce que Cloudflare et Search Console ne voient pas : les clics sur les liens des
réseaux et les nouveaux joueurs. Reprend l'étape 8.4 (lien `/tt`), élargie à Instagram, YouTube et aux publications.
- **Rien ne change tant que `GC_MESURE=1` n'est pas posé** : rien n'est compté, `/tt`, `/ig`, `/yt`, `/r/…`,
  `/admin/stats` et `/api/admin/stats` répondent 404, `/legal` est inchangée. Le site lui-même ne change pas
  (`gamecenter_source.html` intact, cellule 427 inchangée).
- **Liens courts** : `snapline.live/tt`, `/ig`, `/yt` (bios TikTok, Instagram, YouTube) et `/r/<source>` (une
  publication : `/r/hn`, `/r/reddit-sideproject`, `/r/ph`… — minuscules, chiffres et tirets, 24 caractères au plus)
  renvoient à l'accueil (302, `noindex`) et comptent un clic (`lien:<source>`), sauf les robots et les aperçus de liens.
- **Visites** : chaque ouverture de l'accueil (`GET /`) compte `visite` et `visite:<source>` ; la source est le **nom**
  du site d'origine (en-tête `Referer`, `source_visite`) : `google`, `bing`, `duckduckgo`, `tiktok` (aussi l'application
  Android `com.zhiliaoapp.musically`), `instagram`, `facebook`, `youtube`, `reddit`, `hackernews`, `producthunt`, `x`,
  `bluesky`, `linkedin`, `operationsports`…, sinon `autre` ; `direct` sans en-tête (adresse tapée, favori, navigateur de
  TikTok qui ne dit rien) ; `site` depuis une page de Snapline. Les **robots** (moteurs, aperçus de liens, sondes,
  navigateurs sans écran comme celui du workflow « Vidéos », User-Agent vide) comptent `robot` à part ; les
  préchargements (`Sec-Purpose: prefetch`) et `HEAD` ne comptent pas. Ce sont des ouvertures de page, pas des
  visiteurs uniques (aucun identifiant).
- **RGPD** : rien que des totaux par jour (table `stats_day` : jour de Bruxelles, clé, nombre) ; ni cookie, ni adresse
  IP, ni identifiant, ni adresse complète du site d'origine : pas de consentement à demander. `/legal` le dit (phrase
  ajoutée sous *Audience statistics*, seulement avec `GC_MESURE=1`).
- **Tableau de bord** `/admin/stats` (en français, clé `GC_ADMIN_KEY` tapée dans la page, gardée dans l'onglet ; 10
  essais faux par adresse en 15 min ; `noindex`) : tuiles de la semaine en cours (visites, venues des réseaux, clics,
  nouveaux joueurs, comptes créés, joueurs actifs ; écart avec la semaine d'avant), **ligne du bilan du lundi** (la
  semaine finie, à coller dans `programme/Promotion.md`, bouton « Copier la ligne »), 12 semaines (visites, robots,
  réseaux, liens, joueurs, comptes, actifs, paris, ligues, adhésions, rappels, messages du chat), sources et liens
  courts sur 6 semaines. Semaines du lundi au dimanche, heure de Bruxelles. Les **joueurs** (clé créée au premier pari
  ou à la première cloche), **comptes**, **actifs** (au moins un pari ou un message du chat), paris, ligues, rappels et
  messages viennent de la base : ils sont comptés **depuis le début**, sans attendre la mesure. `GC_STATS_EXCLURE` :
  pseudos de comptes à ne pas compter (les siens), séparés par des virgules.
- **API** : `POST /api/admin/stats` `{key, semaines}` (1 à 52, 12 par défaut) → `{depuis, exclus, semaines: [{debut,
  visites, robots, sources, liens, joueurs, comptes, actifs, paris, ligues, adhesions, rappels, messages}], total}`.
- **Tests** : `moteur/tests/test_mesure.py` (interrupteur, sources, visites et robots, liens courts, clé et essais,
  semaines et changement d'heure, totaux tirés de la base et comptes exclus, page légale), `outils/site/test_mesure.js`
  (groupe site : deux serveurs, avec et sans `GC_MESURE` ; redirections, visite venue de TikTok, robot à part, tableau
  de bord, session, téléphone 390 px, mode sombre, page légale ; `SHOTS=<dossier>` pour les captures).

### 78. Onglet « Insights » et retrait d'Exhibition (28/10/2026)
**Insights** (barre latérale, avant « My bets ») : les statistiques de la semaine en cours pour parier plus
intelligemment, calculées par le serveur (`moteur/insights.py`, `/api/insights`) sur les **seuls matchs terminés** à
l'heure du serveur (jamais un résultat avant la fin du match). Gardées en mémoire et recalculées dès qu'un match se
termine (≈ 0,2 s pour 240 matchs) : le site redemande les chiffres à chaque match fini.
- **This week** : quatre chiffres de la ligue (points par match, victoires à domicile, des favoris, overs) ;
  **Betting angles** (six indices au plus, deux par genre, sur 8 matchs ou plus d'une équipe : contre le spread ≥ 70 %,
  over / under ≥ 70 %, chance ≥ 1,5 victoire) ; **Power table** (rating = marge moyenne corrigée du calendrier, SRS ;
  bilan, points marqués / encaissés, ATS, O-U, yards par action attaque · défense, Luck, 5 derniers matchs).
  Luck = victoires moins les victoires attendues par les cotes du moteur d'avant-match.
- **Head-to-head** : deux listes de franchises, un clic change l'équipe (autant de fois qu'on veut ; une équipe ne se
  choisit pas contre elle-même) ; 14 statistiques côte à côte, leur match de la semaine (résultat ou coup d'envoi,
  chance de victoire du moteur, spread, total) et quelques lectures.
- **Day recap** : un onglet par jour joué : matchs, points, surprises (plus grosses cotes d'abord), meilleure performance
  d'un match (passe, course, réception), match le plus prolifique et le plus serré, avec Replay.
- **Cadenas** : le Day recap est ouvert à tous (gratuit pour de bon). This week et Head-to-head sont réservés aux
  comptes listés dans `GC_INSIGHTS_USERS` (pseudos séparés par des virgules, sans tenir compte des majuscules ;
  un invité n'y a jamais accès). Les autres voient un aperçu flouté dessiné avec des **chiffres factices** : l'API ne
  leur envoie ni le tableau, ni les indices, ni les chiffres de la ligue. Le bouton « Unlock · €4.99 » est inactif
  (« Coming soon ») : paiement unique à brancher plus tard, quand l'audience sera là.
- Interrupteur `GC_INSIGHTS` (`off` : ni bouton, ni vue, ni API ; le site d'avant, sans Exhibition).
- Tests : `moteur/tests/test_insights.py` (calcul, matchs finis seulement, accès, interrupteur) et
  `outils/site/test_insights.js` (invité, compte hors liste, compte autorisé, téléphone 390 px, interrupteur).

**Exhibition retirée** : l'onglet, `/api/exhibitions`, `data/exhibitions`, `outils/exhibition/` et le workflow
« GameFeeds d'exhibition » (`.github/workflows/gamefeeds.yml`). Les deux matchs (`exh-v41`, `exh-v42`) ne sont plus
servis : ils restent des matchs de test des suites navigateur (`outils/site/matchs/`). Le bouton « Load GameFeed » du
replay reste.
### 80. Accroche des vidéos : l'action dès la 1re image (promotion, étape 9.2 — 28/10/2026)
**Constat (TikTok Studio, 28/10)** : la vidéo la plus vue (joueur de la semaine, 646 vues) est regardée **1,55 s** en
moyenne, **0,6 %** jusqu'au bout, la plupart partent à **0:01**. Elle s'ouvrait sur 3,4 s de carton de statistiques
immobile ; l'action du jour, sur ≈ 2 s de joueurs alignés avant le snap. **Décision de Guillaume (28/10)** : l'accroche
des vidéos avant tout le reste (`programme/Promotion.md`, section 9).
- **Interrupteur `GC_VIDEO_ACCROCHE`** (variable du tournage, `outils/video/faire_video.py`) : allumé par défaut ;
  `GC_VIDEO_ACCROCHE=0` rend les vidéos d'avant à l'identique (plans, durées, mots-dièse). Le site ne change pas.
- **L'action d'abord** (`ouvrir_sur_l_action`) : toutes les actions sont filmées **à partir du snap** (`snap: true`
  dans le plan ; `filmer.js` attend le snap sans filmer, comme pour le ralenti) ; la 1re action passe **avant** tout
  carton (joueur de la semaine, champion, match hors norme, franchise : le carton de statistiques vient après, 2,8 s au
  lieu de 3,4 à 3,6). Le score et le journal de l'IA sont posés avant la 1re image (ce que l'IA a lu et appelé avant le
  snap est déjà écrit ; la lecture du QB se tape après le snap).
- **L'accroche en grand** (`accroche`, sans dévoiler le résultat, jamais de mot de paris) sur deux lignes, coupées après
  la 1re phrase (sinon au mot le plus proche du milieu), à la place de la pastille « AI vs AI » de la 1re action : « 4th & 9. / The AI goes for it », « 0:06
  left. / One call to win it », « 0:06 left. / Can the AI defense hold? », « Watch this return », « Watch the AI defense
  read it », « The AI goes for two », « The AI kicks it from 57 », « The AI dials up a deep shot » / « The AI finds the
  gap », sinon « Watch the AI's call ». Joueur de la semaine : « Elio Falkner: / 2,235 receiving yards » ; champion :
  « … win the Grand Final » ; match hors norme : « 102 points in one game » ; franchise : « The story of the … » ;
  résumé court : « … vs …: / the game in 60 seconds » ; présentation : « 24 teams. / 24 AI coaches. ». L'enjeu
  (« ONX down 13–19 · 0:06 left ») reste dans le bandeau de score et la légende.
- **Plus court** : action du jour ≈ **12,8 s** au lieu de 16,3 (le 27/10 : après l'action 0,7 s au lieu de 1,8, après le
  ralenti 0,5 au lieu de 1,0, carton final 1,5 s au lieu de 2,2) — plus de vidéos vues en entier, la boucle repart.
- **Mots-dièse** : `#americanfootball #footballtiktok #ai #simulation` (au lieu de `#football`).
- **Tournage plus sûr** : `faire_video.py` ouvre une fois la page du serveur de tournage avant de lancer le navigateur
  (la 1re page d'un serveur neuf prend 15 à 25 s, près des 30 s que `filmer.js` lui laisse ; ensuite ≈ 2 s).
- **Objectifs** (bilan du lundi) : durée moyenne regardée **> 5 s**, **> 10 %** regardé en entier.
- **Tests** : `moteur/tests/test_videos.py` (accroches, l'action avant les cartons, durées, interrupteur qui rend les
  plans d'avant) ; tournage vérifié à la main (images à 0, 0,5, 1, 2, 3 et 5 s).

### 81. Première visite : ce qu'est Snapline en 5 secondes, un match tout de suite (promotion, étape 9.3 — 29/10/2026)
**Constat (29/10)** : un nouveau venu (depuis TikTok, Reddit…) arrivait sur « KICKOFF SOON » et des cotes, sans une
phrase pour dire ce qu'est le site ; la nuit et entre deux créneaux, aucun match en direct. Cloudflare : CLS mauvais
sur près de la moitié des visites — mesuré à **0,58** sur téléphone et **0,56** sur ordinateur : la grille des matchs
reste vide ≈ 5 s, puis ≈ 1 200 px de tuiles poussent « Power rankings », « What is Snapline? » et le pied de page.
- **Interrupteur `GC_ACCUEIL=1`** (`serveur.py`, `accueil_on`) : sans lui, la page d'avant à l'identique (le bandeau
  reste caché par son attribut `hidden`, aucun script ajouté). Dans le notebook (cellule 427, sans serveur) : rien.
- **Le bandeau** (`#welcome`, en haut de Live) : « AI vs AI · American football », « 24 AI coaches. Every game played
  live. », une phrase (une saison complète chaque semaine, une IA appelle chaque jeu, gratuit, sans inscription), un
  bouton et « How it works » (vers « What is Snapline? »). Le bouton (`welcomePick`) : **Watch live now** s'il y a un
  match en direct (il s'ouvre sur le grand écran, `watchGame`) ; sinon **Watch a full game** (le dernier match terminé,
  en replay) avec « No game live right now · next kickoff Tue 27 Oct 10:00 Brussels, in 3 h 58 » ; sinon **See the next
  game**. Fermé (croix) ou un match ouvert depuis le bandeau : il ne revient plus (`gc-welcome-v1`, dans le navigateur ;
  une préférence d'affichage, pas un traçage). Caché aussi pour qui a déjà une clé de joueur (`gc-player-v1`).
- **Dès la 1re image** : le serveur ajoute un court script au `<head>` qui décide avant l'affichage (`gc-seen` : déjà
  venu, pas de bandeau ; `gc-boot` : au démarrage, les blocs sous la grille — classements, publicité de l'accueil,
  « What is Snapline? », pied de page — attendent son 1er dessin, et les boutons de la barre du haut dont la taille
  change, invisibles, gardent leur place). `seasonBoot` retire `gc-boot` après le 1er dessin ; le script le retire de
  toute façon après 10 s (la page reste lisible si le site ne démarre pas). Sans JavaScript (robots qui lisent le HTML) :
  tout est visible, rien n'est retenu.
- **CLS** (mesuré par `layout-shift`, `outils/site/test_accueil.js`) : **0,012** sur téléphone (0,58 avant), **0,011**
  sur ordinateur (0,56 avant) ; bon en dessous de 0,1.
- **Tests** : `moteur/tests/test_accueil.py` (interrupteur : page identique sans, bandeau, script et `accueil` avec),
  `outils/site/test_accueil.js` (groupe site : trois serveurs, horloge fixée — sans `GC_ACCUEIL`, la nuit, pendant un
  créneau ; bandeau dès la 1re image, replay ou direct sur le grand écran, prochain coup d'envoi, fermeture retenue,
  focus, déjà venu, CLS < 0,1 ordinateur et téléphone, 390 px, mode sombre ; `SHOTS=<dossier>` pour les captures).

### 82. Insights, plus de données : historique des face-à-face, écart à la ligne, joueurs en forme (29/10/2026)
Ajouts choisis par Guillaume (onglet Insights, section 78), toujours sur les seuls matchs terminés :
- **Head-to-head** : **historique des confrontations** (`/api/insights/h2h`, comptes de `GC_INSIGHTS_USERS`) : toutes
  les rencontres terminées depuis la semaine `GC_HIST_DEPUIS` (comme History), bilan de la série, points et écart moyens,
  bilan contre le spread et over / under, puis chaque match (semaine, score, ligne, qui a couvert, over / under ; Replay
  pour la semaine en cours). **Écart à la ligne** pour leur match à venir : spread suggéré par les ratings (écart de
  ratings + avantage du terrain de la semaine, ±3 au plus) contre la ligne du moteur ; « Edge » à partir d'un point.
  **Duel des points forts** : passe (yards par tentative, sacks compris), course (yards par portée), pression (sacks
  par tentative), attaque contre défense, chacun comparé à la moyenne de la ligue. **Joueurs à suivre** : titulaires en
  forme (≥ +1) et joueurs clés en méforme (≤ −1), trois au plus par liste, avec note globale et forme de la semaine
  (profil d'avant-match, pas les stats) ; un clic ouvre la fiche.
- **This week** : **Market vs results** : les cinq équipes qui battent le plus la ligne (sous-cotées) et les cinq qui
  restent le plus en dessous (sur-cotées), en points par match.
- **Day recap** (gratuit) : **remontée du jour** (vainqueur tombé le plus bas en chance de victoire) et **Big plays** :
  plus longs touchdowns sur action (sans les retours de coup d'envoi ou de punt), plus longs field goals, interceptions.
- Constat en passant : les touchdowns sur action dépassent rarement 40 yards. Les tables de yards du moteur (cellules
  V0.2 `calculate_run_yards` et `calculate_pass_yards`, toujours utilisées) bornent une course à 25 yards et une passe
  complétée à 40 avant les yards après réception : une vingtaine d'actions de 40 yards ou plus par semaine de 240
  matchs (≈ 1 par match en NFL). Pas changé ici (moteur, cotes et calibrage).

### 83. Dessin naturel des actions sur le terrain : passes, course après la réception, interceptions (30/10/2026)
Audit demandé par Guillaume (« certaines actions ne paraissent pas naturelles »). 40 matchs réels de `data/weeks` (10 par
semaine, du 05/10 au 26/10, 5 167 actions) rejoués dans le site à 60 images par seconde d'écran, avec les temps
d'écran de `play.show` (section 74). Aucun GameFeed ne porte `play.tracks` : tout ce qu'on voit est dessiné par le site
(`planScrimmage`). Ce qui a été mesuré et ce qui en venait :
- **Ballon invisible sur les passes courtes** (site) : pour ne pas placer l'attrapé au-delà du gain, une correction
  ramenait l'attrapé plus tôt, sans tenir compte du lancer. Résultat : 207 réceptions sur 1 817 (11 %) attrapées *avant*
  le lancer, avec le ballon dans les mains du receveur dès le snap (57 des 81 réceptions à 0 yard ou moins). S'y
  ajoutaient des passes de 20 yards en 2 images, un vol à 22 yd/s et un ballon plat que cachaient les pions.
  12 % des passes volaient moins de 0,3 s.
- **Interception vers le centre / réception en diagonale** (moteur et site) : le site choisit le point d'attrapé sur
  sa route, alors que le moteur tire la fin de l'action (`spot.y`, cellule 448 `lateral_for_play`, hasard séparé)
  autour de *son* point d'attrapé (±4 yards sur une interception). Le site traçait une ligne droite entre les deux :
  47 % des retours d'interception se rapprochaient du centre de plus de 3 yards, et après la réception l'écart
  latéral médian était de 0,27 yard par yard gagné (jusqu'à 45°).
- **Receveur qui s'arrête seul** (site) : pas de plaqueur sur une passe, seulement une attirance des défenseurs vers
  le porteur (70–80 %) et un arrêt net. 40 % des réceptions de 20 yards et plus finissaient sans défenseur à 3 yards.
  Les courses (bloc F, section 12.2 quindecies) ont déjà leur plaqueur.
- **Sauts** (site) : couverture homme attribuée sans regarder le côté (un défenseur traversait 19 yards en 0,45 s),
  défenseurs qui bondissaient vers le point d'attrapé, joueur qui récupère un fumble téléporté en 0,03 s, joueurs
  ramenés d'un coup quand l'attirance vers le porteur s'arrête. Des pointes de 60 à plus de 500 yd/s.

Correction, **dans le rendu seulement** (`gamecenter_source.html`, `JEU_FLUIDE`). Ni le moteur, ni les résultats, ni les
scores, ni les cotes ne changent :
- le ballon part toujours avant l'attrapé et reste en l'air **0,42 s d'écran au moins** (le QB lance plus tôt), avec un
  léger arc. Sur un gain court, c'est la route du receveur ciblé qui est raccourcie (vers l'avant seulement ; derrière
  la ligne sur un écran). L'attrapé laisse le temps de la course qui suit (12 yd/s) ;
- après la réception et sur un retour d'interception, le porteur file **droit vers l'en-but**. Il ne rejoint
  `spot.y` que dans la mesure où l'action suivante en a besoin (`hashKeep` : n'importe où du bon côté du hash mark
  où le ballon sera placé ; `spot.y` exact entre les hash marks), et la dérive vient en dernier (au plus ~1 yard de
  côté pour 2 vers l'avant quand il y a la place). Sortie en touche : inchangée. Ses dernières foulées sont plus
  lentes ;
- sur une réception (et une course sans `play.run`), le défenseur qui y arrive le plus facilement est sur le porteur
  quand il s'arrête (anneau rouge), aussi vite que lui. Sans course après l'attrapé, il est plaqué tout de suite ;
- couverture homme : chaque receveur va au défenseur libre le plus proche, qui le rejoint sur ses premières foulées.
  Sur une course, les receveurs bloquent le défenseur de champ arrière le plus proche ;
- d'une image à l'autre, aucun joueur ne va plus vite que ses propres images clés, que le porteur ou que 11 yd/s
  (`smoothMoves`). Le fumble se perd assez tôt pour la course jusqu'au point de récupération.

Mesuré sur les mêmes 40 matchs (avant → après) : passes sans vol visible 207 → 0 · vols de moins de 0,3 s 317 → 0 (le
plus court : 0,34 s) · retours d'interception vers le centre de plus de 3 yards 37/79 → 10/79 · écart latéral après la
réception 0,27 → 0 yard par yard (médiane), 0,38 → 0,21 (90e centile) · réceptions de 20 yards et plus finies sans
défenseur à 3 yards 82/204 → 24/204 · vitesse maximale d'un joueur 56 → 19 yd/s (90e centile), 586 → 31 (99e) ·
courses arrêtées sans défenseur 8 → 2 sur 1 816. Pas changé : la vitesse des longs gains, qui vient des tables de yards
(chantier séparé, voir la section 82).

**Interrupteur** : `GC_JEU_FLUIDE=0` → le serveur l'écrit dans la page (`fluide_off`) et le site dessine comme avant,
**à l'identique** : contrôlé image par image sur 8 matchs (1 271 actions), positions de tous les joueurs et du ballon.
Le Game Center du notebook (cellule 427) dessine le nouveau. Test : `outils/site/test_actions.js` (dans
`tests_navigateur.sh`) rejoue trois matchs de la dernière semaine qui ont une interception : chaque passe se voit
partir, le receveur file droit, le retour d'interception ne part pas au centre, un défenseur est sur le receveur à
l'arrêt, aucun saut, interrupteur coupé = dessin d'avant (par le crochet de test `__gc.fluide`).

### 84. Schedule : filtre par franchise, paris sous un match (30/10/2026)
Demande de Guillaume : dans Schedule, ne voir que les matchs d'une franchise et parier sur un match à venir sans quitter
la liste.
- **Filtre** : sous « All games / Upcoming / Results », une puce « All teams » et une par franchise, entourée de sa
  couleur (pleine quand elle est choisie). Un clic ne garde que ses matchs, dans les trois onglets, jours dépliés ; un
  second clic ou « All teams » remet tout. Sur téléphone, la rangée défile.
- **Paris sous un match** : dans un match à venir (affiche connue, cotes publiées), le nom devient un bouton. Un clic
  ouvre dessous, dans la même carte, la chance de victoire du moteur (barre aux couleurs des deux équipes, nul
  compris) et les marchés d'avant-match : moneyline, spread, total, aux prix du moteur (ceux du bulletin). La ligne
  s'éclaire un instant, le panneau glisse, un liseré aux couleurs des équipes apparaît ; un seul ouvert à la fois, un
  second clic le referme ; sans animation si l'appareil la refuse. Un prix va au bulletin comme ailleurs ; les
  marchés ferment au coup d'envoi (paris en direct sur le grand écran).
- Interrupteur `GC_SCHEDULE_PLUS` (`off` : le calendrier d'avant). Tests : `moteur/tests/test_schedule.py`
  (interrupteur), `outils/site/test_schedule.js` (filtre, panneau, bulletin, téléphone, interrupteur).

### 85. Actions longues et retours d'interception (30/10/2026)
Constat (semaine du 26/10) : les tables de yards de la V0.2 (`calculate_run_yards`, `calculate_pass_yards`, toujours
le socle du moteur) bornent une course à 25 yards et une passe complétée à 40 ; par match, 0,64 course de 20 yards et
plus, aucune de 40, 0,07 passe complétée de 40 (≈ 1, 0,2 et 1 en NFL). Retour d'une interception tiré entre −5 et 0
yard (12.2 quinquies) : le défenseur s'arrêtait aussitôt, même seul, et aucun pick-six.
- **Module** `moteur/actions_longues.py` (tests `moteur/tests/test_actions_longues.py`), branché par la cellule
  **12.2 vicies novies** :
  - course : le porteur qui a passé le 2e rideau (gain ≥ 8) peut s'échapper, sa vitesse et son agilité contre celles des
    safeties, CB et LB ; yards en plus d'une loi exponentielle (moyenne 30) ;
  - passe : la passe profonde (≥ 16) peut filer ; une réception plus courte peut devenir une longue course (YAC) ;
  - **moyenne inchangée** (choix de Guillaume) : un gain moyen perd en espérance `P_RABOT` yards (course 0,6 entre 2 et
    10 yards, passe 2,3 entre 4 et 18) : yards par course et par passe comme avant ;
  - interception : le ballon est intercepté à la profondeur de la route de la cible, puis ramené selon la vitesse du
    défenseur qui couvrait contre la poursuite de l'attaque (souvent quelques yards, parfois très loin). Jusqu'à l'en-but :
    **pick-six** (6 points pour la défense, sa transformation, puis son coup d'envoi, comme un retour de punt ; pas en
    prolongation). Dans l'en-but sans retour : touchback.
  - Flux de hasard dédiés (« longues », « longues-int ») : le hasard du moteur n'est pas consommé.
- **GameFeed** (additif) : `play.int_return` = {air, return, td, touchback, returner} ; pick-six : point d'arrivée dans
  l'en-but de l'attaque, 6 points à la défense dès l'action, `try_follows`, texte « Pick-six! X, N yds ». Temps d'écran
  **ecran-4** (`moteur/ecran.py`) : une course ou une réception de plus de 18 yards et un retour d'interception gardent
  plus d'animation (16 yards par seconde d'écran en plus, 2,4 s au plus) ; un match reste ≈ 20 min.
- **Site** : bandeau « PICK-SIX · TOUCHDOWN » et effet « Pick six », sons du touchdown, commentaire ; long retour :
  « INTERCEPTED · N-YD RETURN ». Le dessin suit déjà le point d'arrivée (section 83). **Audit** (`audit_moteur.py`) :
  un pick-six compte 6 points pour la défense puis sa transformation.
- **Mesures** (banc `outils/moteur/semaine_longues.py`, semaines de 276 matchs, puis le calcul complet de la semaine du
  02/11 sur une copie des données, 38 min 43 s) — par match : courses de 40 yards et plus 0 → 0,20, passes de 40 yards
  et plus 0,07 → 1,07, de 20 yards et plus 5,1 → 6,4 ; yards par course 5,97 → 5,86 et par passe 11,14 → 11,21 ;
  interceptions : retour moyen 10,1 yards, 24 pick-six (≈ 8 à 9 % des interceptions sur les semaines d'essai) ;
  points 53,8 → 52,1 (gains plus dispersés pour la même moyenne : un peu plus de séries sans premier essai) ; overs
  47,5 % (55,8 % la semaine d'avant). Audit : 0 anomalie bloquante.
- Interrupteur `GC_ACTIONS_LONGUES` (`0` : moteur d'avant, à l'identique, contrôlé dans la cellule). Le calcul du samedi
  31/10 a été sauté pour que la semaine du 02/11 profite du chantier (calcul du dimanche 01/11) ; le samedi revient ici.
- Tests : `moteur/tests/test_actions_longues.py`, `moteur/tests/test_ecran.py`, `outils/site/test_actions_longues.js`
  (matchs d'essai `outils/site/matchs/longues-*.json`).

- **Suite (31/10, première semaine réelle avec le chantier, 02/11)** : un pick-six sur la dernière action d'une mi-temps
  passait sa transformation après la mi-temps (3e quart-temps) et le site sautait la pause : comme un touchdown ordinaire,
  la transformation est maintenant jouée dans la même période, horloge à 0, et c'est elle qui termine la mi-temps
  (`moteur/actions_longues.py` `fin_de_periode`, appelé par la cellule ; le seul cas de la semaine du 02/11, w6-r275,
  corrigé dans ses données). Son du pick-six dans `static/audio` (klaxon du touchdown, comme la page) ; résumé vidéo :
  la dernière action reste même quand scores et pertes de balle débordent ; « Pick-six » n'est pas un mot de paris.

### 86. Combinés sur un même match et pari rapide depuis l'écran d'un match (30/10/2026)
Demande de Guillaume : « des combos sur un seul match (Win GRZ + spread + over), deux ou trois », et confirmer un pari
sans fermer le match qu'on regarde (vue normale ou Bigger field).
- **Same Game Combo** (`moteur/meme_match.py`, tests `moteur/tests/test_meme_match.py`) : 2 ou 3 sélections d'un même
  match, une par marché (moneyline, spread, total), **avant le coup d'envoi**. Les cotes ne sont pas multipliées
  (« Win GRZ » et « GRZ −0,5 » sont presque le même pari) : la probabilité que tout gagne ensemble vient des probabilités
  du moteur publiées pour chaque sélection (les cotes simples ne changent pas) :
  - moneyline et spread sont des seuils sur l'écart M (victoire domicile = M ≥ 1, domicile −2,5 = M ≥ 3…) : deux seuils
    donnent un intervalle (« gagne de 1 à 2 points »), P = G(lo) − G(hi + 1) avec G(k) = P(M ≥ k) connu à 0, 1 et à la
    ligne du spread, sans autre hypothèse ;
  - le total est lié à l'écart par une copule gaussienne, ρ = −0,05 vu du favori (mesuré sur 1 155 matchs joués : presque
    indépendants ; les 50 simulations d'une affiche sont trop peu pour un ρ par match, ± 0,14) ;
  - **marge** d'un combiné ordinaire : espérance = produit des (cote × probabilité juste) des sélections, rien en plus ;
  - **égalité** (≈ 4 % des matchs) : la moneyline est remboursée et le combiné paie les autres sélections à leur cote
    ensemble, calculée au moment du pari (`push_price`, comptée dans la cote du combiné) ;
  - **plancher** : un intervalle borné des deux côtés vaut au moins 2,5 % par point d'écart (bruit des 50 simulations ;
    la cote ne fait que baisser) ; cote plafonnée à 30 ;
  - **refusés** : impossible (perdre et couvrir −2,5), ou qui n'ajoute rien à sa meilleure sélection ou à une paire
    (victoire + spread du même favori ; cote ≤ 1,02 × la meilleure).
  Vérifié sur des matchs simulés (200 000) : l'espérance tombe sur la marge visée à 0,3 % près. Rendement sur les 1 155
  matchs joués (tous les combinés possibles) : victoire + total 0,94, spread + total 0,92, victoire + spread 0,83,
  trois sélections 0,76 (cotes médianes 3,6 à 20 : beaucoup de bruit), aucun avantage pour le joueur.
- **Serveur** : un combiné dont toutes les sélections sont du même match est un Same Game Combo (`key` « sgp ») ; la
  page envoie la cote qu'elle affiche, le serveur la recalcule (refus `sgp_price` avec la bonne si elle diffère) ;
  refus `sgp_live` (coup d'envoi passé), `redundant`, `impossible`, `same_market`. **Cash-out** : avant le coup d'envoi
  (mise − 5 %), plus ensuite (cotes en direct sans écart ni total liés). Règlement, historique, classement : comme les
  autres paris.
- **Site** : la page calcule la même cote (`sgpPrice`, contrôlée contre le serveur sur 11 160 combinés :
  `outils/site/test_meme_match.js`) ; le bulletin passe en « Same Game Combo » quand ses sélections sont d'un seul match ;
  le panneau d'un match du Schedule (section 84) annonce la cote dès deux prix choisis, « Bet it as one » ; sinon le
  message dit pourquoi (n'ajoute rien, impossible, coup d'envoi passé).
- **Pari rapide** : sur le grand écran d'un match, les sélections du bulletin apparaissent dans une barre en bas (vue
  normale) ou en haut à droite par-dessus le terrain (Bigger field) : mise, gain possible, Singles / Combo et le même
  bouton que le bulletin (prix qui bouge : « Accept new odds »). Plus besoin de fermer le match.
- Interrupteurs : `GC_SAME_GAME=off` (combinés d'un même match refusés comme avant, page d'avant), `GC_PARI_RAPIDE=off`
  (pas de barre sur le grand écran). Tests : `moteur/tests/test_meme_match.py`, `moteur/tests/test_serveur.py`
  (MemeMatch), `outils/site/test_meme_match.js`, `outils/site/test_pari_rapide.js`.

### 87. Fin d'un match en direct sur le tableau (31/10/2026)
Constat de Guillaume : sur le live board, un match passait en replay avant d'être fini à l'écran (souvent pendant que le
QB pose le genou), sans l'écran final et ses meilleurs joueurs (que le Bigger field, lui, montrait). Cause : le tableau
joue une action derrière le serveur (une action n'est envoyée qu'une fois finie) ; dès que le serveur déclarait le
match fini, le tableau le relançait en replay, et chaque résultat reçu reconstruisait tout le tableau en recalant les
matchs en direct sur l'horloge (dernières actions sautées, dernière action rejouée).
- Un match reste sur le tableau comme match en direct `BOARD_HOLD` (2 min 30) après sa fin : il joue ses dernières
  actions (un peu plus vite s'il est en retard), puis son écran final ; ensuite il passe en replay comme avant. Étiquette
  « Final » pendant ce temps.
- Une reconstruction du tableau garde les matchs en direct tels quels (même partie, même action) ; un match en direct
  ouvert après sa fin va droit à son écran final.
- Écran final dans une tuile : complet (joueur du match, meilleurs joueurs par équipe) dans la tuile Prime Time ; le
  score dans les petites tuiles ; pas de bouton « Show the field » dans une tuile.
- Test : `outils/site/test_fin_live.js`.

### 88. Rivalités, bilans des confrontations et mémoire (02/11/2026)
Pour que les fans s'approprient une franchise par son histoire plutôt que par un visuel (les emblèmes essayés ont été
écartés : trop chargés pour le design du site).
- **12 rivalités officielles** (`moteur/rivalites.py`), une par franchise, dans sa division, chacune avec son trophée,
  détenu par le vainqueur de la dernière confrontation décidée (un nul ne le fait pas changer de main) :
  MNL–ZPH The Ground & Air Trophy · AXM–ONX The Talon · MRG–CTD The Mirage Cup · VEC–APX The Fang · GRZ–LTC The Den ·
  CPH–MRD The Riddle · CTX–PRM The Masks · FRG–BST The Anvil · PLS–CMT Lightspeed · AEG–GLT The Firewall ·
  NVA–SPK Starfall · GMB–TDL The Wager.
- **Bilan de n'importe quelle affiche** (`serie`) : victoires de chaque côté et nuls, série en cours (2 et plus), plus
  large victoire, 5 derniers résultats, dernière confrontation et match « classique » (3 points d'écart au plus ou
  prolongation ; prolongation et playoffs d'abord). Semaines comptées depuis `HIST_DEPUIS` (comme History).
- **Serveur** : `/api/rivalry?game=<id>` (le bilan AVANT le coup d'envoi de ce match, jamais lui-même) ou
  `?a=&b=` (à l'instant) ; matchs terminés seulement. `/api/insights/h2h` ajoute `series`. Pages `/teams/<nom>` :
  section « Rivalry » (saisons terminées seulement : rien de la semaine en cours).
- **Site** : marqueur « Rivalry » (Schedule, tuiles du tableau) ; panneau d'un match du Schedule : trophée, détenteur,
  bilan, pastilles des derniers résultats, dernière confrontation et classique (demandé à l'ouverture du panneau) ;
  grand écran : « Before kickoff » ; fiche d'une franchise (Teams, My team) : son rival, toute la série ; Insights,
  Head-to-head : trophée et classique ; le commentateur nomme le trophée au coup d'envoi et dit à la fin qui le garde
  ou le prend. « Hide scores » : le score d'un match de la semaine pas regardé reste caché.
- Interrupteur `GC_RIVALITES=off` (le site d'avant, `/api/rivalry` 404). Tests : `moteur/tests/test_rivalites.py`,
  `test_serveur.py` (Rivalites), `test_franchises.py`, `outils/site/test_rivalites.js`. À venir : Ring of Honor et
  numéros retirés.

### 89. Empreinte de jeu (03/11/2026)
Ce qu'une franchise **joue vraiment** (`moteur/empreinte.py`), sur ses 20 derniers matchs terminés (6 au moins) depuis
la semaine `GC_EMPREINTE_DEPUIS` (6 : début des identités de jeu), en 8 axes : part de passes (le reste : les courses),
courses en force (POWER, COUNTER, TRAP, WHAM, POWER_TOSS, BUCK_SWEEP parmi les courses), motion, play-action, RPO, 4es
essais tentés, blitz et couverture homme (défense). Genou et spike exclus ; mêmes familles de concepts que la mesure de
l'identité (`outils/moteur/identite_playbooks.py`). Chaque axe va de la franchise la plus basse de la ligue (centre) à
la plus haute (bord).
- **Accès** (décision de Guillaume) : la **forme** du radar est ouverte à tous, arrondie au dixième (on ne peut pas en
  retrouver les pourcentages) ; les **chiffres** (barres, « Pass / run » 83 / 17), la moyenne de la ligue, les deux
  franchises superposées et « ce qui a changé depuis la semaine dernière » (5 points au moins, comparé aux empreintes du
  début de la semaine) sont réservés aux comptes Insights (`GC_INSIGHTS_USERS`).
- **Serveur** : `/api/fingerprint?team=` (forme ; tout pour un compte Insights) ou `?a=&b=` (comptes Insights, 403
  sinon) ; matchs terminés seulement, comptes d'un match calculés une fois, en cache par nombre de matchs finis. Pages
  `/teams/<nom>` : section « Play fingerprint » (la forme seulement).
- **Site** : fiche d'une franchise (Teams, My team) : la forme et un cadenas, ou le petit radar et les 8 barres avec la
  moyenne de la ligue ; grand écran : les deux empreintes superposées (aperçu flouté verrouillé sinon) ; Insights,
  Head-to-head : carte « Play fingerprint ».
- Interrupteur `GC_EMPREINTE=off` (le site d'avant, `/api/fingerprint` 404). Tests : `moteur/tests/test_empreinte.py`,
  `test_franchises.py`, `outils/site/test_empreinte.js`.

### 90. iPhone et iPad : terrain net, page plus légère, redémarrages signalés (04/11/2026)
Constaté par Guillaume : terrain net puis de plus en plus flou, page rechargée toute seule en plein match (depuis le
02/11), ouverture lente en fin de semaine. Les journaux « DIAG » montraient la résolution du terrain tombée de 2× à 1×
en 10 à 30 s sur iPad et iPhone, et deux redémarrages de la page en plein match sur l'iPad (sans déploiement à ces
heures). Mesuré sans écran : aucune fuite (tas JavaScript ≈ 65 Mo stable sur 6 min, canevas vidés), la page fait 54 Mo
le mercredi et 84,5 Mo le dimanche : Safari ferme un onglet trop lourd puis le recharge.
- **Netteté** : la règle de fluidité jugeait l'écart entre deux images (25 ms) : un iPhone en économie d'énergie ou un
  iPad tiède affichent à 30 images/s sans peiner et perdaient leur résolution. Elle juge maintenant le **temps de
  calcul** d'une image (jeu et dessin des terrains) : on baisse d'un cran (halos, puis 2× → 1,5× → 1×) au-dessus de
  12 ms en moyenne sur 2,5 s, on **remonte** d'un cran après 20 s sous 5 ms ; un cran qui fait rebaisser dans les 30 s
  n'est plus retenté. Journaux : « perf » (baisse), « perf-up » (remontée). Interrupteur `GC_NETTETE=off` (la règle
  d'avant).
- **Page plus légère** : les matchs terminés allégés (section « page allégée », 09/10) n'emportent plus la poche du QB,
  le pré-snap ni le scouting, qui ne servent qu'au dessin et aux textes du replay (le replay recharge le match complet,
  `/api/feed/{id}`) ; classements, stats de la semaine et temps de jeu inchangés. Dimanche 84,5 → 61 Mo (8,6 → 6,7 Mo
  compressés), mercredi 54 → 41 Mo. Interrupteur `GC_PAGE_LEGERE=off`.
- **Redémarrages signalés** : pendant un match, la page note lequel (sessionStorage, toutes les 4 s) ; si elle redémarre
  dans les 3 minutes, elle envoie « restart » au serveur (match, action, Bigger Field, type de navigation, temps depuis
  l'ouverture de la page). Si les redémarrages continuent, étape suivante : charger les matchs terminés à la demande.
- Tests : `test_serveur.py` (page légère, interrupteur), `outils/site/test_mobile.js` (net à 30 images/s, baisse sous
  un processeur bridé ×20 puis remontée, « restart », replay d'un match allégé, interrupteurs).

### 91. Week-end en émission, étape 1 : nouvelles heures des playoffs (04/11/2026)
Décision de Guillaume : le samedi et le dimanche deviennent un programme (« Week in review » en boucle, « Sunday
Classic », « Road to the Final », étapes 2 et 3). Pour lui laisser la journée, les playoffs passent en soirée, heure de
Bruxelles : **demi-finales samedi 18:00 (#1 – #4) et 21:00 (#2 – #3), Grand Final dimanche 18:00** (avant : 16:00,
20:00 et dimanche 22:00). Un match de playoffs dure ≈ 20 min : rien ne se chevauche. Inchangés : saison régulière
du lundi au vendredi, verrou du classement vendredi 23:30, calcul de la semaine suivante dans la nuit de vendredi à
samedi. Une seule constante, `SEASON_PLAYOFF_SLOTS` (notebook 14.1, cellule 493) : s'applique aux semaines générées
après la modification (première : semaine du 09/11/2026). Le serveur et la page lisent les heures dans le calendrier ;
le tournage des vidéos (22 h 30 UTC) a désormais largement de marge sur la finale.

### 92. Week-end en émission, étape 2 : « Week in review » (04/11/2026)
L'émission du week-end : à partir du verrou du vendredi (23:30), chaque fois qu'aucun match n'est en direct (samedi
avant les demi-finales, entre elles, dimanche, après la Grand Final), la grande tuile du tableau joue en boucle une
playlist d'actions de la semaine.
- **Playlist** (`moteur/recap_semaine.py`, matchs TERMINÉS seulement) : Grand Final (4 actions, après la finale),
  Semi-finals (3 par demi-finale), Plays of the week (8, deux au plus par match), Game of the week (3 actions du match
  le plus spectaculaire), Comebacks (vainqueur tombé à 15 % de chances ou moins : l'action qui l'a le plus relancé en
  seconde mi-temps), Takeaways (4 interceptions / fumbles), Shootouts (le plus beau touchdown des 3 plus gros totaux),
  Injury report (3 absences de plusieurs semaines, QB puis RB / WR / TE d'abord), Franchise of the week (même ordre fixe
  que la vidéo). Extra points exclus. Notes des actions et des matchs : celles des vidéos (`outils/video/choisir.py`,
  copiées, l'image du serveur n'embarque pas `outils/` ; un test vérifie qu'elles restent identiques). Trois éditions :
  saison régulière (samedi), avec les demi-finales (dimanche), avec la Grand Final (après elle).
- **Serveur** : `/api/review` (rien avant le verrou, `{"on": false}`), en cache par nombre de matchs finis.
- **Site** : tuile « Week in review » : carton titre de chaque rubrique (édition, numéro de la semaine), l'action jouée
  sur le terrain avec sa légende, les rubriques, la liste des actions de la rubrique (un clic y saute), « Full game »
  (le replay du match). Le titre de l'accueil devient « Week in review ». Les matchs sont chargés à la demande (3 gardés
  au plus en mémoire). « Hide scores » activé : pas d'émission (chaque action donnerait un résultat).
- Interrupteur `GC_WEEK_REVIEW=off` (le tableau d'avant, `/api/review` 404). Tests : `moteur/tests/test_recap_semaine.py`,
  `outils/site/test_review.js`. Étape 3 : « Sunday Classic » (15:00, 15:45) et « Road to the Final » (16:30), section 93.

### 93. Week-end en émission, étape 3 : « Sunday Classic » et « Road to the Final » (04/11/2026)
Le programme du dimanche, compté depuis le coup d'envoi de la Grand Final (F, dimanche 18:00) : jusqu'à F − 3 h
« Week in review » ; **F − 3 h (15:00) et F − 2 h 15 (15:45) : « Sunday Classic »** ; **F − 1 h 30 (16:30) à F :
« Road to the Final »** ; F : la Grand Final en direct ; après elle, « Week in review », édition finale.
- **Sunday Classic** (`recap_semaine.classiques`) : 1er, le match le plus spectaculaire de la saison régulière (« Game of
  the week ») ; 2e, la plus grosse remontée parmi les autres (le vainqueur tombé à 15 % ou moins), à défaut le
  deuxième plus spectaculaire. Rediffusion **calée sur l'horloge**, comme un direct (même calcul que le tableau : arriver
  à 15:10, c'est arriver au même moment du match que tout le monde). Tuile « Sunday Classic · Rebroadcast », programme
  de l'après-midi sous le terrain ; **« Watch »** ouvre le grand écran à l'action en cours, avec le chat du match
  d'origine (calé sur l'action vue, section 73). Pas de paris (le résultat est connu).
- **Road to the Final** : panneaux de 14 s (un clic sur un panneau y saute), compte à rebours jusqu'au coup d'envoi :
  l'affiche (bilans, cotes de la finale, on parie depuis la tuile), le parcours (les 3 plus belles actions de chaque
  demi-finale, jouées sur le terrain), le face-à-face (bilan, rivalité et trophée, section 88), les empreintes de jeu
  (superposées pour les comptes Insights, aperçu flouté sinon, section 89), les joueurs à suivre (meilleurs passeur,
  coureur, receveur et défenseur de chaque finaliste, stats de la semaine, ouvertes à tous).
- **Serveur** : `/api/review` ajoute `programme` (`classics` : match, raison, début et fin de la rediffusion ; `road` :
  heures, finale, finalistes et actions des demi-finales une fois les finalistes connus).
- « Hide scores » : les Classics et Road to the Final passent (Road sans les actions des demi-finales), pas « Week in
  review ». Un match en direct passe toujours avant l'émission. Interrupteur : `GC_WEEK_REVIEW=off` coupe les trois.
- Tests : `moteur/tests/test_recap_semaine.py` (choix des Classics, parcours, heures du programme),
  `outils/site/test_dimanche.js` (Classic calé sur l'horloge, « Watch », Classic 2, Road to the Final et ses panneaux,
  téléphone).

### 94. Trajectoires du moteur, palier 1 : les passes (05/11/2026)
Chantier « le terrain montre ce que le moteur a décidé ». Décision de Guillaume : **descriptif d'abord** (le moteur
exporte ce qu'il a décidé, le site dessine à partir de là ; aucun résultat changé, donc ni recalibrage ni cotes refaites).
Une simulation spatiale qui déciderait aussi des gains reste une étape possible, plus tard.
- **Moteur** : `moteur/trajectoires.py` résume l'état après le snap de chaque passe (bloc A, défenseur responsable du
  bloc C) : `play.geo = {v: "geo-1", k: "pass", cov, fam, dbl, tt (lancer, s), ttp (pression, s), tgt, rec}`, `rec` =
  `[[rôle, séparation en yards, statut L/S/C/D, défenseur responsable, bust], …]` pour CHAQUE receveur. Séparation : écart
  du moteur converti en yards et borné par le statut (libre 3 à 7 yd, serré 1,6 à 2,9, couvert 0,4 à 1,5, doublé 0,8).
  Aucun tirage. Tests : `moteur/tests/test_trajectoires.py`.
- **Notebook 12.2 tricies** : `decision.geo` au journal, `play.geo` au GameFeed (additif) ; contrôles : mêmes matchs et
  mêmes scores allumé ou coupé, chaque passe décidée résumée et conforme. Interrupteur `GC_TRAJECTOIRES=0` (GameFeed
  d'avant). Semaine de test (279 matchs) : 22 766 passes résumées, toutes conformes, défenseur connu pour 100 % des
  receveurs ; `play.geo` ≈ 4,7 Mo sur 124 Mo de GameFeed (+ 3,9 %) ; audit : 0 anomalie bloquante.
- **Site** (et cellule 427) : au lancer, chaque receveur est à la distance de son défenseur que le moteur a décidée — le
  défenseur du moteur quand il est libre de couvrir (repéré par son identifiant dans les onze alignés), sinon celui
  dessiné sur lui, sinon le plus proche — ; il s'y rend à `FL_VMAX` au plus. Un receveur libre que le QB n'a pas vu
  apparaît libre. Ensuite, le dessin d'avant (défenseurs qui lisent le lancer, réception disputée, plaquage). Sans
  `play.geo` (semaines d'avant le 09/11), le dessin d'avant à l'identique.
- **Palier 2, les courses** (même jour) : `geo_course` résume l'état du bloc F (`moteur.course.courir`) :
  `play.geo = {v: "geo-1", k: "run", cls, side L/R, hole o/t/c, read p/cb/bo/k/x, ch (non bloqués), ct L/B/S (premier
  contact : ligne / linebacker / second rideau), tkl (plaqueur), duels: [[bloqueur, défenseur, marge], …]}` (notebook :
  `geo_run` au journal, écrit avec `run`). Site : le trou entre les bloqueurs du point d'attaque ; chaque duel joué comme
  le moteur (marge positive : le défenseur est repoussé hors du trou ; négative : il passe et entre dans le trou) — la
  ligne dessinée ne tourne pas avec l'attaque, un duel est donc placé par le rang de son bloqueur depuis le centre (C, G,
  T, TE) du côté de la course ; plaqueur du moteur s'il est du bon niveau (le nom suit le joueur de toute façon) ; premier
  contact au niveau décidé (≈ 0,6 / 3,5 / 8 yards), puis le porteur entraîne le plaqueur jusqu'au point (yards après
  contact). Semaine de test : 11 785 courses résumées, toutes conformes ; `play.geo` (passes et courses) ≈ 6,7 Mo sur
  126 Mo de GameFeed (+ 5,5 %) ; mêmes résultats que sans (audit identique).
- **Palier 3, la poche** (même jour) : rien à exporter de plus — `play.pocket` (étape 7.1) a déjà chaque duel de
  protection (rusher, bloqueur, marge, instant `t` où il cède, `free`, `double`). Le site s'en servait pour le duel perdu
  et la réaction du QB ; il dessine maintenant aussi le **rusher non bloqué** (il arrive sur le QB au même rapport au
  lancer que dans le moteur : `t / decision.throw_time`, car les secondes du moteur ne sont pas celles de l'écran — avant le
  lancer, il le touche au moment où le ballon part ; plus tard, il est encore en route) et la **double équipe** (le joueur
  de ligne sans adversaire vient aider). Le duel perdu garde son moment d'avant (la forme de la poche dit déjà qu'il cède
  avant le lancer). S'applique aussi aux semaines déjà en ligne. Mesures du dessin inchangées (vol le plus court 0,42 s,
  vitesse au 99e centile 33,4 yd/s).

### 95. Causal léger, bloc 1 : la course après le contact (06/11/2026)
Programme « causal léger, bloc par bloc » (décision de Guillaume, 05/11) : le résultat d'une action vient de ce qui se
passe sur le terrain, sans réécrire le moteur. Prototype de mesure d'abord : ≈ + 7 % du temps d'un match pour toutes les
phases, ≈ + 3 min sur le calcul du samedi (limite 75 min). Bloc 1 : la course après le premier contact.
- **Avant** : yards = table V0.2 + bloc F (dont « puissance contre tackling ») + actions longues (échappée au-delà du 2e
  rideau, compensée par un rabot) — le porteur ne décidait de rien sinon en moyenne.
- **Module** `moteur/course_spatiale.py` (`apres_contact`, tests `moteur/tests/test_course_spatiale.py`) : jusqu'au premier
  contact rien ne change (table + bloc F tirent les yards et le niveau du contact) ; le porteur part du point de contact
  (profondeur du niveau : ligne, linebacker, second rideau ; jamais plus loin que les yards tirés), avec son élan ; les
  onze défenseurs sont placés selon leur poste et ce niveau, le plaqueur du bloc F au contact. Pas de 0,1 s : le porteur
  court vers l'en-but en s'écartant des défenseurs devant lui (agilité), chacun le poursuit avec un angle d'interception
  (vitesse) ; au contact, plaquage tenté (tackling contre agilité ou puissance, plus sûr avec des coéquipiers à moins de
  2,5 yards) : manqué, le défenseur est gêné et le porteur perd un peu d'élan ; réussi, il tombe vers l'avant. Touche et
  en-but l'arrêtent ; le plaqueur crédité est celui qui l'arrête. Flux de hasard dédié (« course-spatiale ») : le hasard
  du moteur n'est pas consommé. ≈ 0,1 ms par course.
- **Notebook 12.2 untricies** (après 12.2 tricies) : pour une course du bloc F, ni actions longues ni rabot (l'échappée
  vient de la simulation) et terme de contact du bloc F coupé (la simulation joue ce duel) ; journal additif
  `run.spatial = {contact, apres, manques, sortie, td, plaqueur}`. Le dessin du site suit le plaqueur de la simulation
  (`play.geo.tkl`). Contrôles : coupé, le moteur d'avant à l'identique ; allumé, déterministe et cohérent.
  Interrupteur `GC_COURSE_SPATIALE=0` (moteur d'avant) ; `GC_CS_PARAMS` (JSON) pour la calibration.
- **Calibration** (`outils/moteur/semaine_course_spatiale.py` : semaines de 276 matchs, puis réglage hors moteur sur les
  11 869 courses d'une semaine enregistrée) : distribution des yards de course de la ligue, et un porteur du quart le mieux
  noté gagne ≈ 1,2 yard de plus par course que celui du quart le moins bien noté (sans réglage, la vitesse et la puissance
  donnaient 2,8 yards d'écart : trop pour l'équilibre). Vérification sur d'autres graines, moteur d'avant → bloc 1 : yards par course 6,14 → 6,16,
  courses ≤ 0 11,5 → 11,2 %, 10+ 20,9 → 19,2 %, 20+ 2,5 → 3,3 %, 40+ 0,51 → 0,41 % ; points par match 52,0 → 52,7 ;
  victoires à domicile 0,536 → 0,524 ; temps par match + 2 %. Une course arrêtée au niveau de la ligne rapporte moins
  qu'avant (≈ 0,6 yard contre 3,3 : la ligne défensive est autour), une course qui atteint le second rideau plus.
- **Correction au passage** (12.2 vicies quinquies) : un joueur blessé sur l'action qui précède un genou à terre (fin de
  mi-temps ou de match) restait aligné sur le genou ; il est remplacé (audit : « aligné après sa blessure »).
- **Semaine de test** (calcul complet de la semaine du 09/11 sur une copie des données, notebook entier, cotes comprises) :
  35 min 6 s (≈ 39 min pour les dernières semaines réelles) ; audit : 0 anomalie bloquante. Comparée aux semaines du 26/10
  et du 02/11 : points par match 52,9 (53,8 et 52,1), overs 55,4 % (55,8 et 47,5), victoires à domicile 0,487 (0,469 et
  0,529) ; yards par course 6,06 (6,25 et 5,90), courses de 20 yards et plus 2,8 % (1,5 et 2,3), de 40 et plus 0,17 par
  match (0 et 0,08).

### 96. Causal léger, bloc 2 : la course après la réception (06/11/2026)
Suite du programme (section 95). Bloc 2 : ce que fait le receveur une fois le ballon attrapé.
- **Avant** : yards d'une passe complétée = table V0.2 + blocs A-C (profondeur de la cible, séparation, receveur contre
  défenseur) + profil du QB + actions longues (passe profonde qui file, YAC, compensées par un rabot).
- **Module** `moteur/course_spatiale.py` (`apres_reception`, tests `moteur/tests/test_reception_spatiale.py`), même
  simulation que le bloc 1 (boucle commune `_simuler`, bloc 1 inchangé à l'identique) : le receveur attrape au bout de sa
  route (profondeur de la route, jamais plus loin que les yards tirés), en courant, à sa place en travers selon son rôle et
  le sens de sa cassure ; le défenseur qui le couvrait est à la séparation du bloc A (celle de `play.geo`), venu de
  l'intérieur le plus souvent ; les autres tenaient leur zone et ont lu le lancer (une part du chemin vers le ballon),
  un safety reste au-dessus d'une route profonde ; la ligne a chargé le QB. Puis poursuite, plaquages (le premier, celui
  du défenseur qui couvrait, est le plus sûr), touche, en-but. Flux de hasard dédié (« reception-spatiale »).
- **Notebook 12.2 duotricies** (après 12.2 untricies) : pour une passe décidée et complétée, ni actions longues ni rabot ;
  la simulation se joue après le profil du QB (ses yards comptent avant la réception) ; le plaqueur crédité est celui qui
  arrête le receveur (avant : tiré au hasard parmi les défenseurs). Journal additif `decision.yac = {air, apres, manques,
  sortie, td, plaqueur}`. Contrôles : coupé, le moteur d'avant à l'identique ; allumé, déterministe et cohérent.
  Interrupteur `GC_RECEPTION_SPATIALE=0` ; `GC_RS_PARAMS` (JSON) pour la calibration.
- **Calibration** (banc `outils/moteur/semaine_course_spatiale.py --bloc 2`, puis réglage hors moteur sur les 12 819
  réceptions d'une semaine enregistrée). Vérification sur d'autres graines, moteur d'avant → bloc 2 : yards par passe
  complétée 11,40 → 11,32, de 20 yards et plus 14,9 → 15,5 %, de 40 et plus 2,6 → 2,3 % ; points par match 52,7 → 53,7 ;
  victoires à domicile 0,524 → 0,505. Le quart des receveurs les plus rapides gagne ≈ 2 yards de plus par réception que
  le quart des plus lents (0,8 avant la simulation) : surtout les WR contre les TE, qui attrapent près de la ligne au
  milieu du trafic.
- **Semaine de test** (calcul complet de la semaine du 09/11 sur une copie des données, blocs 1 et 2, cotes comprises) :
  37 min 52 s (35 min 6 s avec le bloc 1 seul ; limite 75 min) ; audit : 0 anomalie bloquante (une alerte : un match à
  123 points). Comparée aux semaines du 26/10 et du 02/11 : points par match 52,0 (53,8 et 52,1), overs 48,2 % (55,8 et
  47,5), victoires à domicile 0,484 (0,469 et 0,529) ; yards par passe complétée 11,03 (11,30 et 10,85), de 20 yards et
  plus 14,2 % (11,6 et 13,3), de 40 et plus 0,74 par match (0,07 et 0,76).

### 97. Causal léger, bloc 3 : la couverture (06/11/2026)
Suite du programme (sections 95-96). Bloc 3 : la séparation d'un receveur au moment où le QB le lit.
- **Avant** : séparation (bloc A, `moteur/reaction_defensive.py`) = écart de notes (talent de route contre talent de
  couverture) / 20 + avantage de la route contre la couverture + bruit ; le statut (libre, serré, couvert, doublé) décide
  de la lecture du QB, de la complétion et de l'interception. Un GO et un SLANT pesaient la vitesse de la même façon.
- **Module** `moteur/couverture_spatiale.py` (tests `moteur/tests/test_couverture_spatiale.py`) : le terme d'écart de notes
  vient d'un duel joué sur le terrain, au pas de 0,05 s. Le receveur court sa route (tige, cassure : angle et sens de
  chaque route), à sa vitesse ; il perd moins de vitesse à la cassure s'il court bien. En homme, son défenseur part à son
  coussin (presse en Cover 0 / 1 : le release se gagne), cède du terrain en reculant, se retourne quand le receveur arrive
  sur lui (temps perdu), garde son mouvement le temps de réagir à la cassure (couverture contre qualité de route), puis
  fonce ; au-dessus d'une route verticale, il la couvre. En zone, les défenseurs de la tranche tiennent un repère fixe
  (flats et hooks, curls, tiers profonds), ferment sur le receveur qui entre dans leur rayon sans quitter leur zone ; le
  safety prend la route verticale par-dessus. Séparation mesurée dans la fenêtre (cassure + 0,6 s, ou l'ouverture de la
  route + le drop), ramenée en « pas » par une droite par famille, classe de route et groupe de rôle (RB, TE, WR) :
  chaque groupe garde la moyenne et la dispersion de l'écart de notes d'avant, le duel décide des écarts entre joueurs.
  Flux de hasard dédié (« couverture-spatiale »).
- **Branchement** : `moteur.reaction_defensive.DUEL` (None : écart de notes, moteur d'avant à l'identique) ;
  `decider_passe` passe la clé du flux. Le reste du bloc A ne change pas (avantages de couverture, bruit, checkdown, hot,
  double), ni les blocs B-D. **Notebook 12.2 tritricies** (après 12.2 duotricies), contrôles : coupé, le moteur d'avant à
  l'identique ; allumé, déterministe. Interrupteur `GC_COUVERTURE_SPATIALE=0` ; `GC_CV_PARAMS` (JSON) pour la calibration.
- **Calibration** (banc `outils/moteur/semaine_course_spatiale.py --bloc 3`, 83 430 duels d'une semaine enregistrés) ;
  vérification sur d'autres graines, moteur d'avant → bloc 3 : complétion 65,3 → 64,9 %, interceptions 2,02 → 2,03 %,
  sacks 8,42 → 8,41 % des passes décidées ; cible libre au lancer 46,4 → 46,6 %, serrée 44,3 → 44,2 %, couverte 8,4 →
  8,3 % ; yards par passe complétée 11,32 → 11,25 ; points par match 53,7 → 52,0 ; victoires à domicile 0,505 → 0,533
  (0,495 → 0,438 sur la semaine de calibration : du bruit sur 276 matchs). Le duel suit l'écart de notes d'avant
  (corrélation 0,3 à 0,7 en homme) mais pèse selon la route : la vitesse sur les routes profondes, la qualité de route
  à la cassure, la presse sur les routes courtes.
- **Correction au passage** (`moteur/rotations.py`) : un alignement figé (genou à terre, défense face au hurry-up) gardait
  un blessé d'un groupe en rotation (RB, DT, EDGE) ; il est remplacé (la correction de la section 95 ne couvrait que les
  postes hors rotation ; audit : « aligné après sa blessure »).
- **Semaine de test** (calcul complet de la semaine du 09/11 sur une copie des données, blocs 1 à 3, cotes comprises) :
  28 min 31 s ; audit : 0 anomalie bloquante. Comparée aux semaines du 26/10 et du 02/11 : points par match 51,2 (53,8
  et 52,1), overs 46,0 % (55,8 et 47,5), victoires à domicile 0,558 (0,469 et 0,529) ; complétion 65,1 % (64,1 et 64,9),
  interceptions 2,44 % des passes lancées (2,90 et 2,62), sacks 6,75 par match (7,10 et 6,84), yards par tentative 7,20
  (7,24 et 7,04).

### 98. Causal léger, bloc 4 : la poche (07/11/2026)
Suite du programme (sections 95-97). Bloc 4 : le temps avant la pression.
- **Avant** : le temps avant la pression était tiré (bloc A, `moteur/reaction_defensive.py` : base, niveau des unités,
  rushers, appel, bruit — l'essentiel de sa dispersion), puis la poche (`moteur/poche.py`, étape 7.1) désignait le duel
  perdu à cet instant. Un tackle dominant changeait qui arrivait, pas quand.
- **Module** `moteur/poche_spatiale.py` (tests `moteur/tests/test_poche_spatiale.py`) : chaque duel de la passe
  (`moteur.poche.affecter` : EDGE contre tackle, DT contre guard, centre qui double, blitzeurs pris par le centre, le RB
  ou le TE, sinon libres) est joué au pas de 0,05 s : contact, défaite du bloc d'autant plus rapide que la marge du
  rusher (pass_rush, force contre pass_block, force) est grande, enfoncement du bloqueur à l'intérieur, course jusqu'au
  QB reculé à 7 yards ; le bord fait le tour (chemin plus long) ; une double équipe freine ; un blitzeur libre lit le
  snap et fonce à sa vitesse à travers le trafic, parfois ramassé tard par une ligne qui glisse ; le jeu de rush avantage
  le type de duel qu'il vise. Le premier rusher dans le rayon du QB fait la pression : c'est le duel perdu, les autres
  cèdent à leur instant (forme de la poche, « collapse »). Son temps est ramené à l'échelle du moteur par une droite par
  nombre de rushers : même moyenne et même dispersion que le temps tiré d'avant. Flux de hasard dédié (« poche-spatiale »).
- **Branchement** : `moteur.poche.SIMULATION` (None : moteur d'avant à l'identique) ; `decider_passe` remplace le temps
  avant la pression et donne les instants à la poche. Le reste ne change pas : décision et lecture du QB (bloc B),
  réaction dans la poche, couverture (bloc 3), champs `play.pocket` du GameFeed (le dessin du site suit tel quel).
  **Notebook 12.2 quattuortricies** (après 12.2 tritricies), contrôles : coupé, le moteur d'avant à l'identique ;
  allumé, déterministe. Interrupteur `GC_POCHE_SPATIALE=0` ; `GC_PS_PARAMS` (JSON) pour la calibration.
- **Calibration** (banc `outils/moteur/semaine_course_spatiale.py --bloc 4`, 21 791 poches d'une semaine enregistrées) ;
  vérification sur d'autres graines, moteur d'avant → bloc 4 : complétion 64,9 → 64,4 %, interceptions 2,03 → 2,17 %,
  sacks 8,41 → 8,34 % des passes décidées, yards par tentative 7,30 → 7,18 ; points par match 52,0 → 53,3 ; victoires
  à domicile 0,533 → 0,493. Sur la semaine de calibration : complétion 64,9 → 64,2 %, sacks 8,46 → 8,33 %, points 52,3 →
  52,3. Un décalage de la droite (+ 0,08 s) rendait la complétion (65,1 %) mais poussait les points à 55,0 : non retenu.
- **Semaine de test** (calcul complet de la semaine du 09/11 sur une copie des données, blocs 1 à 4, cotes comprises) :
  30 min 22 s ; audit : 0 anomalie bloquante. Comparée aux semaines du 26/10 et du 02/11 : points par match 50,8 (53,8
  et 52,1), overs 49,6 % (55,8 et 47,5), victoires à domicile 0,507 (0,469 et 0,529) ; complétion 64,4 % (64,1 et 64,9),
  interceptions 2,75 % des passes lancées (2,90 et 2,62), sacks 6,51 par match (7,10 et 6,84), yards par tentative 7,07
  (7,24 et 7,04).

### 99. Trajectoires du moteur, étape 4 : la course simulée dessinée (07/11/2026)
Le causal léger (sections 95-98) décide des résultats sur le terrain, mais le site redessinait l'action à partir du seul
résultat : la différence ne se voyait pas. Étape 4, les courses (bloc 1) :
- **Moteur** : `moteur/course_spatiale.py` garde, quand on le lui demande (`trace=True`, sans changer aucun tirage ni
  résultat), la trace complète de la simulation après le contact ; `trace_compacte` la résume pour le GameFeed : le
  porteur et les défenseurs passés à moins de 5 yards de lui (ou qui ont tenté un plaquage) tous les 0,2 s, x depuis la
  ligne de mêlée, y en travers, et chaque plaquage tenté `[instant, défenseur, 1 réussi / 0 manqué]` (sur un touchdown,
  personne ne l'arrête). **Notebook 12.2 untricies** : `play.geo.sim` (additif, ≈ 410 octets par course, ≈ + 5 % de
  GameFeed). Semaine de test : 1 736 des 1 759 courses du bloc F ont leur trace ; mêmes matchs qu'avant (audit identique).
- **Site** (et cellule 427) : `geoOf` lit `play.geo.sim` (défenseurs par identifiant, comme aux étapes 1-3) ; `simRun`
  prend le relais du dessin quand le porteur atteint la profondeur du contact (au plus tard quand la simulation a encore
  le temps d'écran de se jouer à son rythme) : il suit le chemin simulé, décalé de sa position dessinée au contact vers le
  point du feed à la fin ; chaque défenseur de la simulation rejoint son chemin simulé assez tôt pour y être au contact
  sans dépasser `FL_VMAX` (sinon après le contact, le temps de combler l'écart), puis le suit ; un plaquage manqué est un
  éclat bref, couleur de l'attaque, sur le défenseur (ou sur le porteur, de son côté, quand le dessin n'a pas pu l'amener
  si près à temps) ; celui qui l'arrête a l'anneau rouge. Sans `play.geo.sim` (semaines d'avant), le dessin d'avant.
- **Tests** : `outils/site/test_courses_simulees.js` (match de test `outils/site/matchs/sim-courses.json`) : 39 des 41
  courses du match dessinées depuis la simulation, le porteur sur le chemin simulé et sur le point du feed, un éclat par
  plaquage manqué à côté du porteur, l'anneau rouge sur le plaqueur, rien sans la trace ; `test_courses.js` : le plaqueur
  d'une course simulée est celui qui l'a arrêté, à n'importe quel niveau ; `test_actions.js` : aucun saut (37,2 yd/s au
  99e centile). Moteur : `moteur/tests/test_course_spatiale.py` (la trace ne change rien, format compact).
- **Corrigé ensuite (section 100)** : quand plusieurs défenseurs étaient devant lui, l'évitement du porteur le faisait
  parfois reculer ; le dessin le montrait tel quel.

### 100. Causal léger : le porteur ne recule plus (07/11/2026)
Constat (étape 4, section 99, le dessin le rendait visible) : devant plusieurs défenseurs, l'évitement du porteur de la
simulation (`moteur/course_spatiale.py`, boucle commune aux blocs 1 et 2) pouvait l'emmener en arrière : 2,5 % des
courses perdaient plus d'un yard après le contact, jusqu'à − 23.
- **Correction** : `avance_min` (0,2) — sa direction garde toujours une part vers l'en-but : il esquive, glisse de côté,
  ne recule jamais (test `moteur/tests/test_course_spatiale.py`, `Avance`). Réception (bloc 2) : presque aucun receveur
  ne reculait, aucun recalibrage (yards par passe complétée 11,33 → 11,38 sur la semaine enregistrée).
- **Bloc 1 recalé** (réglage hors moteur, recherche locale autour des réglages du 06/11, sur les 11 869 courses
  enregistrées) : yards par course 6,12 (cible 6,11), courses ≤ 0 11,0 % (11,8), 20+ 2,8 % (2,45), 40+ 0,45 % (0,44) ;
  écart entre le quart le mieux noté et le moins bien noté des porteurs : 1,3 yard.
- **Semaine de test** (même semaine du 09/11, mêmes graines, avant → après) : courses de − 3 yards ou pire 2,6 → 1,3 %, la
  pire − 26 → − 9 ; yards par course 5,88 → 5,93 ; courses ≤ 0 12,2 → 12,2 % ; 20+ 2,7 → 2,5 % ; points par match 50,8 →
  52,3 ; victoires à domicile 0,507 → 0,502 ; 35 min 40 s ; audit : 0 anomalie bloquante (une alerte connue : une course
  sans porteur désigné, cas rare d'avant le chantier).

### 101. Trajectoires du moteur, étape 5 : la course après la réception simulée dessinée (07/11/2026)
Suite de l'étape 4 (section 99), pour le bloc 2 (course après la réception, section 96).
- **Moteur** : la simulation de la réception (`apres_reception`, même boucle que la course) garde sa trace
  (`trace=True`, aucun tirage ni résultat changé) ; **notebook 12.2 duotricies** : `play.geo.sim` dans le résumé de la
  passe (additif, même format qu'une course : receveur et défenseurs proches tous les 0,2 s depuis la réception,
  plaquages tentés ; ≈ 280 octets par réception). Semaine de test : toutes les réceptions simulées ont leur trace ; mêmes
  matchs qu'avant (audit identique).
- **Site** (et cellule 427, resynchronisée : son dessin des courses simulées retardait d'un état) : `geoSim` lit la trace
  d'une course comme d'une passe ; `simFrom` joue la simulation d'un instant à un autre (commun à la course, après le
  contact, et à la réception) ; pour une passe complétée (hors sortie en touche, dessinée à part), la course après la
  réception est la simulation : le receveur suit son chemin simulé, décalé de son point de réception dessiné vers le point
  du feed, les défenseurs le rejoignent sans saut, les plaquages manqués ont leur éclat, le plaqueur son anneau rouge.
  Sans trace, le dessin d'avant.
- **Tests** : `outils/site/test_receptions_simulees.js` (34 réceptions sur 34 dessinées depuis la simulation sur le match
  de test `outils/site/matchs/sim-courses.json`, remplacé par un match qui porte les deux traces) ; courses simulées
  47 / 48 ; aucun saut (31,2 yd/s au 99e centile).

### 102. Portefeuille qui suit le joueur et recharge (07/11/2026)
Avant : 1 000 $ chaque lundi, le reste de la semaine perdu. Maintenant (serveur seulement), le solde passe d'une semaine à
l'autre.
- **Report** : à partir de la semaine `GC_WALLET_START` (défaut `2026-11-09`), le portefeuille au début d'une semaine =
  1 000 $ + gains nets des semaines précédentes depuis cette date (un pari encore ouvert compte pour sa mise) + recharges
  (`wallet_base`, `serveur.py`). Les semaines plus anciennes gardent leur règle et ne comptent pas : aucun solde négatif
  hérité de l'ancien système.
- **Recharge** : `POST /api/wallet/refill {token}` ajoute 1 000 $ (`REFILL`) quand le solde est sous la mise minimale et
  qu'aucun pari n'est ouvert (sinon 409 `not_empty`, `open_bets`, ou `refill_off` avant `GC_WALLET_START`). Table
  `refills` (joueur, semaine, instant, montant, `via`). Dans la page : bouton « Refill $1,000 » sur la carte du
  portefeuille, puis confirmation. Quand Google AdSense aura validé le site, la confirmation sera remplacée par une
  vidéo récompensée (`via = video`).
- **Classements** : la semaine (générale et ligues) se classe sur son propre résultat, colonne « Week P/L » (`net`) ;
  ni le report ni une recharge n'y comptent. La saison ne change pas (somme des gains nets).
- **Connexion** : dans les semaines du portefeuille reporté, les paris d'un invité ne passent plus sur un compte existant
  (deux portefeuilles ne se mélangent pas) ; créer un compte sur la clé de l'invité garde tout, comme avant.
- `/api/me` renvoie aussi `base`, `carry` et `refill {amount, ok}` ; `/api/history` renvoie `base` par semaine.
- Mode sans serveur (page seule, stockage du navigateur) : inchangé, 1 000 $ par semaine.
- Test : `moteur/tests/test_serveur.py`, `Portefeuille`.

### 103. Trajectoires du moteur, étape 6 (partie moteur) : la trace des duels de couverture (07/11/2026)
Pour le bloc 3 (la couverture, section 97). Découpée en deux : le moteur d'abord, pour que la semaine régénérée porte
déjà la trace ; le dessin sur le site viendra ensuite (il lit les fichiers de match, sans régénérer la semaine).
- **Moteur** : `couverture_spatiale.separation(..., trace=True)` garde le chemin du receveur et celui de son défenseur
  (en zone : le plus proche à la fin), du snap à la fenêtre, sans aucun tirage de plus ; `trace_compacte` en fait un
  point toutes les 0,3 s, en dixièmes de yard entiers.
- **Notebook 12.2 tritricies** : `play.geo.cov = {"dt": 0.3, "r": [[rôle, cassure, presse, défenseur, chemin du
  receveur, chemin du défenseur], …]}` dans le résumé de chaque passe décidée (additif ; x depuis la ligne de mêlée,
  y en travers, repères du moteur). Contrôle : chaque passe du match de contrôle a sa trace, sur les rôles de `rec`.
- **Semaine de test** : 22 345 passes sur 22 345 avec leur trace ; mêmes matchs qu'avant (276 sur 276), audit identique
  (0 anomalie bloquante) ; ≈ 720 octets par passe, + 56 Ko par match (semaine : 150 Mo au lieu de 135).

### 104. Trajectoires du moteur, étape 6 (dessin) : les duels de couverture sur le terrain (08/11/2026)
Suite de la section 103 : le site lit `play.geo.cov` (`geoCovP`) et dessine les duels (`geoCovDraw`).
- **Receveurs** (sauf la cible) : du snap à la fenêtre du duel, le chemin du moteur depuis leur position dessinée
  (miroir quand la formation les met de l'autre côté), puis la suite de leur route dessinée. **La cible** garde sa route
  dessinée (l'attrapé, son instant et la suite s'y dessinent).
- **Défenseurs** : celui du moteur (ou, à défaut, celui que le dessin met sur le receveur) se place là où le moteur le
  met par rapport au receveur — presse, coussin, recul, retard à la cassure —, rejoint depuis son alignement au plus vite
  que `FL_VMAX` permet (`geoCovDef`), jusqu'au lancer ; ensuite, la lecture du ballon (dessin d'avant).
- **Correctif** (courses et réceptions simulées, étapes 4 et 5) : un défenseur de la simulation ne court plus au-delà de
  `FL_VMAX` (une réception tardive lui laissait trop peu de temps : sauts jusqu'à 368 yd/s sur la semaine de test) ; le
  plaqueur quitte son chemin à temps pour finir sur le porteur.
- **Tests** : `outils/site/test_couverture_simulee.js` (66 passes sur 67 avec leurs duels dessinés, 228 duels ; receveurs
  sur le chemin du moteur et défenseurs à leur place, écart 0,000 yd ; 11,0 yd/s au plus avant le lancer) ; match de test
  `sim-courses.json` remplacé par le même match avec les trois traces. Reste ouvert : sur une semaine avec les traces,
  `test_actions` dépasse encore ses seuils (sauts tardifs après une réception près de la touche, présents avant ce
  changement : 45 yd/s au 99e centile au lieu de 123 avant le correctif ; la ligne droite après la réception, 0,30).

### 105. Front office FO-1 : les leviers des supporters dans le moteur (09/11/2026)
Plan : `programme/Front_office_plan.md`. Décisions de Guillaume (09/11) : **plusieurs questions dès le départ, qui
alternent** — la même pour les 24 franchises une semaine donnée, rotation fixe par index de semaine ; trois réponses
(un côté, « Coordinator's call » = aucun changement, l'autre côté) ; bornes des leviers 4-5, ligne du 4e essai,
ordre de la rotation et intitulés validés. Moteur seulement (ni serveur, ni site, ni workflow).
- **Module** `moteur/supporters.py` (Python pur, sans hasard ; tests `moteur/tests/test_supporters.py`) : catalogue
  `LEVIERS`, `ROTATION` (`quatrieme` → `course_passe` → `blitz` → `couverture` → `profondeur`, le 4e essai la semaine du
  16/11, index 8), réglage placé au bas ou en haut des bornes du coordinateur, lecture et validation du fichier
  `GC_FANS`, `appliquer` / `restaurer`, question de la semaine suivante.

  | Levier | Question (site) | Options | Réglage | Bornes |
  |---|---|---|---|---|
  | `quatrieme` | How bold should we be on fourth down? | Play it safe · Coordinator's call · Go for it | `go_max_to_go` + `go_min_yard_line` ± 8 yd | bands du coordinateur offensif ; ligne bornée à 30-62 |
  | `course_passe` | Should we lean on the run or the pass? | More runs · … · More passes | `pass_shift` | bands du coordinateur offensif |
  | `blitz` | How often should the defense send extra rushers? | Blitz less · … · Blitz more | `blitz_rate` | bands du coordinateur défensif |
  | `couverture` | Zone or man-to-man coverage? | More zone · … · More man-to-man | poids MAN des couvertures | `BORNES_COUVERTURE` (identité : part d'homme −12/+15 points pour les défenses « homme », −10/+12 sinon, AEG/NVA/MRD plafonnées à 10 %) |
  | `profondeur` | Short passes or deep shots? | Shorter passes · … · Deeper passes | concepts longs × k, courts ÷ k (budget de passe gardé) | `BORNES_PROFONDEUR` (verticales 0,8-1,4 ; courtes 0,65-1,25 ; autres 0,7-1,35) |

- **Notebook** : cellule **12.2 quinquatricies** (après la poche) — enveloppes `_fr_defensive_concept` et
  `franchise_playbook` pour les leviers sans attribut (`FANS_SEMAINE`, vide = aucun effet, aucun tirage),
  `supporters_appliquer` / `supporters_restaurer` / `supporters_question` / `supporters_plan`, contrôles (chaque
  levier et chaque option dans les bornes de chaque coordinateur, « coordinateur » = moteur d'avant, restauration
  exacte). **15.1** lit `GC_FANS` et applique les choix juste après `apply_staff_snapshots`, avant `run_week` (donc
  avant les cotes) ; **14.1** (`run_week(…, fans=)`) les restaure avant `weekly_adjustment` (staffs_next_week ne dérive
  pas) et écrit la question suivante ; **14.2** exporte `week.json → fans` et `fan_vote`, `game.fans_plan` dans chaque
  GameFeed ; **13.1** : `supporters_cle()` dans les deux clés du cache des cotes. Interrupteur `GC_SUPPORTERS=0` :
  moteur d'aujourd'hui, ni `fans` ni `fan_vote`.
- **Format du fichier GC_FANS** (produit par le serveur en FO-3, `data/fans/fans_<lundi>.json`) :
  `{"version": 1, "week": "<lundi>", "lever": "<levier de la rotation>", "closed_at": "…", "teams": {"CTX":
  {"choice": "agressif", "votes": 37, "counts": {"prudent": 5, "coordinateur": 10, "agressif": 22}}, …}}`. Fichier
  absent ou illisible, autre semaine, autre levier, franchise absente, option inconnue, moins de 5 votes, égalité en tête
  des `counts` : le coordinateur décide (`source: "coordinators"`), sans erreur.
- **week.json** : `fans = {version, lever, label, side, setting, file, file_read, applied: {équipe: {choice, source
  ("fans" | "coordinators"), votes, setting, coordinator, value, bands[, go_min_yard_line]}}}` ; `fan_vote = {index,
  week, lever, label, question, side, setting, options: [{id, label}], teams: {équipe: {current, bands, values}}}`.
  **GameFeed** : `game.fans_plan = {lever, label, side, home: {choice, source, votes}, away: {…}}`.
- **Audit** (`audit_moteur.py`, `check_fans`, `check_fans_plan`) : `fans.applied` dans les bornes (et la ligne du 4e essai
  dans 30-62), levier = rotation de la semaine, `fan_vote` = rotation de la suivante, choix des supporters valables
  (≥ 5 votes), « coordinateur » = valeur du coordinateur, rien de reporté (`adjustments.before` = valeur du
  coordinateur), `game.fans_plan` = `fans.applied`.
- **Mesures** (`python3 outils/moteur/banc_supporters.py`, test d'équilibre de 12.3 : 2 208 matchs par passage, mêmes
  graines ; toutes les franchises sur la même option) :

  | Levier | Ce qu'on voit | Bas · coordinateur · haut | Par équipe sur une semaine (23 matchs) | Points / match (bas · haut ; réf. 53,3) |
  |---|---|---|---|---|
  | 4e essai (go_max_to_go + ligne ± 8 yd) | 4es tentés par équipe et par match | 0,57 · 0,87 · 1,59 | écart au-dessus de 2 fois le bruit pour 20 franchises sur 24 (pas AEG, BST, CMT, MRD : déjà très prudentes) | 52,4 · 54,9 |
  | 4e essai, go_max_to_go seul (mesuré, non retenu) | idem | 0,68 · 0,87 · 1,17 | 7 sur 24 | 52,7 · 54,2 |
  | Course / passe | part des courses | 42,5 % · 38,7 % · 34,1 % | 24 sur 24 | 52,0 · 54,4 |
  | Blitz | taux de blitz | 8,6 % · 13,4 % · 18,7 % | 24 sur 24 | 53,8 · 52,9 |
  | Couverture | homme sur les passes (couverture lue) ; appels MAN | 30,2 % · 34,6 % · 39,9 % ; 7,3 % · 11,6 % · 17,0 % | 24 sur 24 | 53,6 · 52,8 |
  | Profondeur | passes longues appelées ; yards dans l'air (complétées) | 29,0 % · 39,8 % · 49,8 % ; 6,10 · 6,65 · 7,14 | 24 sur 24 | 51,4 · 55,2 |

  - **Toutes sur « coordinateur »** : les 2 208 matchs identiques au moteur sans la cellule (signature action par action).
  - **Équilibre** : le moteur d'aujourd'hui est déjà hors de 40-60 % au test d'équilibre de 12.3 — 34,8 % (PLS) à
    70,4 % (MNL), 9 franchises hors de la plage (BST, GLT, GMB, GRZ, LTC, MNL, PLS, VEC, ZPH ; constat antérieur à
    FO-1, à traiter à part). Choix tirés au hasard (une option par franchise, un passage par levier) : 5 à 9 franchises
    hors de la plage, jamais plus qu'aujourd'hui (4e essai : 31,0 % à 66,9 %, PLS plus bas que sans supporters).
    Effet moyen d'une option sur les victoires (franchises qui l'ont tirée, écart au moteur d'aujourd'hui) : 4e essai
    prudent −3,1 points, agressif +1,7 ; plus de course +1,2, plus de passe −3,1 ; blitz moins −0,7, plus +0,3 ;
    zone −0,3, homme +2,3 ; passes courtes −0,8, longues +1,8 — aucun levier ne fait gagner nettement plus à lui seul (bruit d'une franchise ≈ 3,7 points).
  - **Déterminisme** : mêmes graines, mêmes matchs — choix au hasard (profondeur) rejoués deux fois et contre le passage
    complet : signatures identiques ; base = « coordinateur » partout, match par match.
  - **13.2 et 13.4 sans recalibrage** (rejouées avec CONTROLES, cotes calculées avec les choix) — 4e essai au hasard :
    z² 1,14, biais −0,0 %, Brier moteur 0,2429 (formule 0,2495), spread 50,3 %, over 50,6 %, rendement −3,6 % ; en direct :
    écart moyen 0,024, extrêmes ±0,017, outsiders −13,9 %. **Mixte** (chaque franchise un levier et une option au hasard) :
    z² 1,05, biais −0,2 %, Brier 0,2412 (0,2496), spread 50,4 %, over 52,1 %, rendement −4,0 % ; en direct : écart moyen
    0,016, extrêmes ±0,023, outsiders +8,5 % (intervalle à 90 % : −2,0 % à +21,1 %, sous le seuil mais à surveiller).
- **Semaine de test** (semaine du 16/11 calculée depuis la vraie semaine du 09/11, cotes à 20 simulations, copie des
  données) : coupé (`GC_SUPPORTERS=0`) et allumé sans fichier — `week.json` et les 279 GameFeed identiques hors `fans`,
  `fan_vote` et `game.fans_plan` ; avec un fichier (CTX agressif 12 votes, VEC prudent 8, GMB agressif 40 ; AEG 4 votes,
  MNL option inconnue, BST égalité → coordinateur) : 3 franchises au choix des supporters, `adjustments.before` identiques
  au passage coupé (rien de reporté), `fan_vote` = course / passe pour la semaine 9 ; 640 s contre 647 (pas de coût) ;
  audit : 0 anomalie bloquante (coupé et avec fichier).
- **Correctifs pour le contrôle des PR (10/11)**, hors leviers. Les échecs venaient de la semaine du 09/11 et de
  l'heure du test, pas de FO-1.
  - **Pauses** : dans `w7-r204`, un pick-six tombe sur la dernière action du Q1 et la transformation est exportée dans
    le Q2. `break_kind(p, nxt)` (serveur) et `brkKind(P, N)` (site, cellule 427 régénérée) mettent alors la pause après
    le touchdown. Test unitaire et parité site / serveur avec ce match.
  - **Sauts** : `smoothMoves` plafonne tout joueur à `JUMP_VMAX` = 3 × `FL_VMAX` (33 yd/s) d'une image à l'autre,
    porteur compris. Avant, une coupure d'images clés à la réception près de la touche, en fin de libération ou quand
    un défenseur simulé rejoint son chemin faisait sauter un joueur jusqu'à 126 yd/s pendant une image.
    `test_actions` passe de 45,1 yd/s au 99e centile à 33,0.
  - **« Le receveur file droit »** : seuil relevé à 0,35 (décision de Guillaume). Sur les réceptions courtes, le
    receveur rejoint en travers le point d'arrivée du feed : 0,30 sur les semaines du 02/11 et du 09/11, à la limite.
  - **Test musique** : quand le match à l'antenne se termine entre l'allumage du son et la mesure (2,5 s),
    « pregame » est juste aussi.
- **Outil** : `python3 outils/moteur/banc_supporters.py [--passages base,coord,quatrieme:agressif,hasard:blitz…]
  [--graines 4] [--sortie f.json]` (≈ 8 min de chargement, ≈ 3 min par passage de 2 208 matchs sur 4 cœurs).

### 106. Plus de sauts à la source : jet sweep, fumble ramassé, réception tardive près de la touche (10/11/2026)
Complète la section 105 (plafond de `smoothMoves` à `JUMP_VMAX`, qui empêche tout saut d'une image à l'autre) en
corrigeant, dans le dessin, les images clés qui le provoquaient :
- **réception tardive près de la touche** : la sortie se dessine après l'attrapé (ses instants étaient fixes, 0,88 puis
  0,95 ; une réception à 0,88 ou après faisait bondir le receveur) ;
- **jet sweep** : un receveur aligné loin de la remise prend le temps d'y arriver (au plus `FL_VMAX`), le QB garde le
  ballon un peu plus longtemps ;
- **fumble perdu** : celui qui ramasse le ballon y va au plus à `FL_VMAX` (le ballon reste au sol jusque-là).

### 107. Front office FO-2 : le vote des supporters côté serveur (10/11/2026)
Plan : `programme/Front_office_plan.md`. Serveur seulement : le site viendra en FO-4, le passage au moteur en FO-3.
- **La question** vient de la semaine en cours : le moteur écrit `week.json → fan_vote` (FO-1), c'est-à-dire la
  question de la semaine suivante, la même pour toutes les franchises, avec trois options. La première question
  apparaîtra dans la semaine du 16/11 (calculée samedi) : course ou passe, pour la semaine du 23/11. Une semaine
  calculée avant FO-1 n'a pas de question (`no_question`).
- **Règles** :
  - seuls les comptes votent, et seulement pour leur franchise favorite (« My team ») ;
  - une voix par compte : une ligne par joueur, semaine et levier, modifiable jusqu'au verrou du vendredi
    (`standings_locked_at`) ;
  - pourcentages cachés jusqu'au verrou ;
  - moins de 5 votes, égalité en tête, ou « coordinateur » en tête : le coordinateur décide. C'est la règle de
    `moteur/supporters.py`, et un test vérifie que les deux donnent le même choix ;
  - changer de franchise retire le vote de la semaine. Le vote ne compte que pour la franchise tenue depuis le lundi
    (colonne `players.fav_team_at`), donc le compte revote le lundi suivant (`team_changed`). Un compte qui avait
    déjà une franchise avant FO-2 peut voter ;
  - limite : 30 votes en 15 min par joueur, 300 par adresse IP (`429 too_many_attempts`).
- **Base** : table `fan_votes(player, week, team, lever, choice, at)`, où `week` est le lundi où le choix
  s'applique. Colonne `players.fav_team_at`. Migration douce, comme les autres colonnes.
- **API** :
  - `GET /api/fans?token=` renvoie :
    - la question, avec la partie de ma franchise (réglage actuel du coordinateur, bornes, valeur de chaque option) ;
    - `my_vote`, `closes_at`, `open` / `closed` ;
    - `reason` : `account_required`, `no_team`, `unknown_team`, `team_changed` ;
    - `result` après le verrou ;
    - `in_force`, le choix appliqué cette semaine (`week.json → fans.applied`).
  - `POST /api/fans/vote {token, choice}`.
  - `GET /api/fans/results?team=` : le résultat de la dernière question fermée, pour une franchise ou pour toutes
    (page Teams). Avant le verrou, c'est la question de la semaine d'avant, donc le choix en vigueur.
  - `GET /api/admin/fans?key=&week=` : le fichier `GC_FANS` (format : `moteur/supporters.py`, avec `counts`),
    seulement après le verrou et avec `GC_ADMIN_KEY`. Il ne contient que les franchises qui ont voté.
- **Interrupteur** : `GC_FRONT_OFFICE=off`, les routes répondent 404 et rien n'est enregistré. Le plan prévoyait le
  nom `GC_FANS`, mais c'est déjà la variable du notebook (le chemin du fichier des choix, FO-1) : un nom différent
  évite qu'une même variable veuille dire deux choses dans le calcul du samedi.
- **Tests** : `moteur/tests/test_supporters_serveur.py`, 11 tests :
  - question et vote, réservés aux comptes ;
  - choix inconnu, verrou, pourcentages cachés ;
  - 5 votes au minimum, égalité, même règle que le moteur ;
  - changement de franchise, limite de votes ;
  - export lu tel quel par le moteur, résultats publics, résultats de la semaine d'avant ;
  - pas de question, interrupteur.

### 108. Pick-six en fin de 1er ou de 3e quart-temps : la transformation reste dans le quart-temps (10/11/2026)
`moteur.actions_longues.fin_de_periode` traitait déjà le pick-six sur la dernière action d'une mi-temps ou du match ;
sur la dernière action du 1er ou du 3e quart-temps, sa transformation passait au quart-temps suivant (semaine du 09/11,
w7-r204). Elle y reste maintenant, horloge à 0, et la pause de fin de quart-temps vient après elle, comme après un
touchdown ordinaire. Le site et le serveur affichaient déjà la pause au bon endroit pour les semaines calculées avant
(section 105, `break_kind(p, nxt)`) ; les semaines suivantes ont des données justes. Test : `test_actions_longues`.

### 109. Coup d'envoi ramené en touchdown : le ballon part du bon côté (11/11/2026)
Le site déduisait le sens du coup d'envoi du point d'arrivée (« le ballon part de los_x vers spot.x ») : juste tant que
le retour s'arrête au-delà de la ligne du botté, faux quand il revient plus loin (touchdown sur retour, ou très long
retour). Le ballon partait alors vers l'en-but où le retourneur devait marquer, il l'y « attrapait » et faisait quelques
pas : un touchback affiché comme un touchdown (semaine du 09/11, w7-r87 GMB-ZPH, 2e quart-temps à 1:09 ; w7-r117).
Le sens vient maintenant de la longueur du botté et du retour (l'arrivée est à `kick - return` yards de la ligne), et
les retourneurs attendent là où le ballon retombe (ils partaient du point d'arrivée du retour et traversaient le
terrain avant l'attrapé). Test : `test_retours.js` (le ballon retombe à « kick » yards, du côté de l'équipe qui reçoit).

### 110. Front office FO-3 : le calcul du samedi récupère les votes des supporters (11/11/2026)
Plan : `programme/Front_office_plan.md`. Relie le serveur (FO-2) au moteur (FO-1) : les choix des supporters arrivent
dans le calcul du samedi, et les cotes sont calculées avec eux.
- **Workflow** (`.github/workflows/semaine.yml`, job « produire ») :
  - nouvelle étape « Récupérer les votes des supporters », avant le calcul. Elle lance
    `outils/ci/votes_supporters.py --data data` avec les secrets `GC_SITE_URL` et `GC_ADMIN_KEY` ;
  - l'étape a `continue-on-error`, et le script finit toujours sans erreur : un problème laisse une annotation
    d'alerte, et le calcul continue avec les coordinateurs ;
  - `data/fans/` est versé au dépôt avec la semaine (archive et rejouabilité). Si le push échoue, le job « suivi »
    le repousse avec la semaine.
  - Le système d'alerte (`outils/ci/alerte_semaine.py`) range cette étape dans sa propre catégorie, « votes ».
- **`outils/ci/votes_supporters.py`** :
  - la semaine visée est celle que `generer_semaine.py --suivante` produira (même fonction, `week_to_produce`) : s'il
    n'y a rien à produire, il n'y a rien à récupérer ;
  - il appelle `GET <site>/api/admin/fans?week=<lundi>`, avec la clé dans l'en-tête `X-Admin-Key` (jamais dans
    l'adresse ni dans le journal), trois essais (5 s puis 10 s d'attente, 30 s par requête) ;
  - il vérifie le fichier (objet JSON, bonne semaine, levier, franchises) puis écrit `data/fans/fans_<lundi>.json`.
  - Selon la réponse :

    | Cas | Annotation | Fichier |
    |---|---|---|
    | votes reçus | (aucune) | écrit |
    | pas de question pour cette semaine (semaine calculée avant FO-1) | `notice` | aucun |
    | secrets absents | `warning` | aucun |
    | vote pas encore fermé | `warning` | aucun |
    | clé ou adresse refusée | `warning` | aucun |
    | serveur injoignable | `warning` | aucun |
    | réponse invalide | `warning` | aucun |

- **`generer_semaine.py`** : `notebook_env` passe `GC_FANS=<fichier>` au notebook quand
  `data/fans/fans_<lundi>.json` existe, et une valeur vide sinon (les coordinateurs décident). Le journal du calcul
  dit lequel des deux cas s'applique.
- **Serveur** : `/api/admin/fans` accepte la clé dans l'en-tête `X-Admin-Key`, en plus de `?key=`.
- **Audit** (`check_fans_fichier`) : ce que le moteur a appliqué (`fans.applied`) doit correspondre au fichier,
  franchise par franchise, avec la même règle que le moteur.
  - Fichier présent mais pas lu par le moteur : anomalie bloquante.
  - Fichier lu mais absent du dépôt : alerte.
  - Les bornes restent contrôlées par `check_fans` (FO-1).
- **Contrôle des PR** (`.github/workflows/controle.yml`, décision de Guillaume du 11/11) : l'installation de
  Playwright et de Chromium (et de ffmpeg) se fait en trois essais, avec une pause de 30 puis 60 s et une relecture de
  l'index apt entre deux essais. Le 11/11, les miroirs Ubuntu étaient injoignables depuis les machines GitHub, et les
  deux jobs navigateur échouaient avant tout test.
- **Secrets GitHub à ajouter par Guillaume** (dépôt → Settings → Secrets and variables → Actions) :
  - `GC_ADMIN_KEY` : la même valeur que la variable `GC_ADMIN_KEY` de Railway ;
  - `GC_SITE_URL` : `https://snapline.live`.

  Sans ces secrets, le calcul fonctionne comme avant, avec une alerte dans le résumé du workflow.
- **Calendrier** :
  - le samedi 14/11, le calcul de la semaine du 16/11 trouve « pas de question » (la semaine du 09/11 a été calculée
    avant FO-1) ;
  - la première question est posée dans la semaine du 16/11 (course ou passe, pour la semaine du 23/11). Elle sera
    récupérée le samedi 21/11, une fois le site branché (FO-4).
- **Essai de bout en bout** (serveur local, question ajoutée à une copie de la semaine du 09/11, horloge réglée sur
  le vendredi 23:29) :
  - 8 votes passent par l'API ;
  - avant 23:30, la récupération répond « pas encore fermé », sans fichier ;
  - après le verrou, elle écrit le fichier, lu tel quel par le moteur : CTX « agressif » (6 votes, source fans),
    VEC au coordinateur (2 votes) ;
  - une mauvaise clé donne une alerte, sans fichier.
- **Tests** :
  - `moteur/tests/test_votes_supporters.py`, 9 tests, avec un faux serveur HTTP local et aucun accès au réseau :
    récupération, clé dans l'en-tête seulement, pannes et refus, secrets absents, semaine à produire, `GC_FANS`
    passé au notebook, contrôle d'audit ;
  - `test_supporters_serveur.py` : la clé dans l'en-tête ;
  - `test_alerte_semaine.py` : l'étape est classée.

### 111. Front office FO-4 : le vote des supporters sur le site (11/11/2026)
Plan : `programme/Front_office_plan.md`. Avec FO-1 à FO-3, **le vote fonctionne de bout en bout**. Le rendu suit les
écrans validés sur l'iPad (captures envoyées par Guillaume le 11/11) : l'écran de vote et la révélation du lundi. La
draft de ces captures viendra en FO-6. Les intitulés restent ceux validés le 09/11 (Play it safe · Coordinator's call ·
Go for it, etc.). Captures de contrôle : `FO_CAPTURES=<dossier> node outils/site/test_front_office.js`.
- **My team** : un sélecteur **Overview / Front office**. Overview : la page d'avant, avec un rappel « Vote now » tant
  que le compte n'a pas voté et que le vote est ouvert.
- **Front office, écran de vote** (par défaut du mardi au vendredi 23:30) :
  - carte principale : « Fan vote · for week N », pastille rouge « Closes Fri 23:30 · 2 d 4 h », grand titre avec le
    nom du coordinateur (offensif pour 4e essai, course / passe et profondeur ; défensif pour blitz et couverture),
    ex. « 4th down next week: how bold should Rhys Calloway be? », et la phrase « Applies to every … game of week N,
    within the team's identity… » ;
  - trois cartes d'option : intitulé, puce « AI default » sur Coordinator's call, une phrase, et la **projection**
    (« ≈ 0.6 go-for-its per game », « ≈ 0.9 per game, as this week », « ≈ 41 % run plays ») ; la carte choisie passe
    en bleu foncé, « ✓ Your vote » sur l'option votée ;
  - « <Franchise> on 4th down this week · N games » et quatre tuiles (4e essai : Faced, Went for it, Converted x / y,
    League avg / game ; course / passe : Run plays, Pass plays, Run share, League avg ; blitz, couverture et
    profondeur : l'équivalent) ;
  - « Cast my vote », puis « Change my vote » quand on choisit une autre option ; « One vote per account · free / You
    can change it until Friday 23:30 · shares revealed at close » ; les parts du vote restent cachées ;
  - colonne de droite : « How it works » (1-2-3, plus la règle des 5 votes et du changement de franchise) et « In
    effect this week » (ex. « More passing · 67 % », votes, part des courses la semaine d'avant → cette semaine,
    lien « See the vote »).
- **Front office, révélation** (par défaut le lundi, et après le verrou du vendredi) :
  - « Week N · results of the fan votes », « The <franchise> fans have decided » ;
  - carte du résultat : « Run or pass · 6 votes », « ✓ Your vote », la réponse retenue en grand, barres triées
    (la retenue en bleu foncé), « In effect for every … game this week » (ou « Applies next week… » après le verrou),
    raison quand le coordinateur décide (moins de 5 votes, égalité, « coordinateur » en tête) ;
  - carte du prochain match : « Today · 11:00 », pavés aux couleurs des deux franchises, les deux cotes (bulletin),
    puce « Fans' plan » et « More passes · the odds include it » (ou « Coordinator's call ») ; puis « New fan vote · for
    week N+1 », la question courte (« How bold on 4th down next week? ») et un bouton « Vote » vers l'écran de vote
    (« Change » si déjà voté) ; après le verrou : la prochaine question ouvre lundi.
- **Cas particuliers** : invité (l'invitation à créer un compte parle du vote) ; compte sans franchise ou qui en change
  (une phrase explique que le changement retire le vote de la semaine) ; franchise changée cette semaine (options
  désactivées, raison affichée, `team_changed`) ; pas encore de match terminé (les chiffres viendront).
- **Page Teams** : la ligne « Fans' plan this week » de chaque franchise, en lecture seule (`fans` dans l'état public de
  la semaine, `Week.public_state`).
- **Match centre** : en tête des statistiques d'équipe, la ligne du levier de la semaine, mesurée dans le match
  jusqu'à l'action à l'écran ; puce « Fans' plan » sur l'équipe dont les supporters ont décidé (`game.fans_plan`).
- **Téléphone 390 px** : options et barres l'une sous l'autre, tuiles 2 × 2, bouton de vote pleine largeur, marge de
  84 px en bas pour le bouton « Bet slip » ; sous 1 100 px la colonne de droite passe sous la carte principale.
- **Moteur** (`moteur/supporters.py`) : `mesurer_match` compte aussi les 4es essais convertis (`conv` : premier essai
  ou touchdown, sans perte du ballon) ; `chiffres` renvoie les comptes bruts (`counts`) et, pour le 4e essai, la
  valeur **par match** (unité des mesures de la section 105) ; `projections(levier, valeur, équipe)` applique l'effet
  moyen mesuré de chaque option (`EFFET`, section 105 : 4e essai × 0,655 / × 1,828 ; courses + 3,8 / − 4,6 points ;
  blitz − 4,8 / + 5,3 ; appels MAN − 4,3 / + 5,4 ; passes longues − 10,8 / + 10,0), bornée à 0-100 % ; une option
  que les bornes de la franchise ne déplacent pas garde la valeur d'aujourd'hui.
- **Serveur** : drapeau `front_office` dans la page ; `fans` dans l'état public de la semaine ; `/api/fans` renvoie
  `stats` (`value`, `games`, `counts`, `league`, `projections`, sur les matchs terminés de la semaine, en cache par
  nombre de matchs finis) et `in_force` enrichi (`label`, `share` = part de l'option retenue, `before` / `now` = le
  chiffre du levier la semaine d'avant et cette semaine) ; `/api/fans/results?token=` renvoie aussi `my_vote`.
- **Interrupteur** : `GC_FRONT_OFFICE=off` donne My team et Teams comme avant, sans onglets ni ligne.
- **Cellule 427** : seul l'appel du Match centre y est reporté, protégé, car le replay du notebook n'a pas de vote.
- **Tests** : `moteur/tests/test_supporters.py` (comptes avec conversions, valeur par match, projections, bornes) et
  `test_supporters_serveur.py` (`stats`, `in_force`) ; `outils/site/test_front_office.js`, dans les tests navigateur
  (groupe site) :
  - jeudi soir : invité, rappel sur Overview, onglets, écran de vote (titre avec le coordinateur, « AI default »,
    projections, tuiles, compte à rebours, aucune part du vote), « In effect this week » (67 %, 6 votes, avant →
    maintenant), carte choisie en bleu foncé, « Cast my vote » puis « Change my vote » enregistrés sur le serveur,
    révélation (barres triées, prochain match avec cotes et « Fans' plan », nouvelle question) et retour au vote,
    page Teams (CTX et VEC), ligne du Match centre, franchise changée, téléphone ;
  - lundi matin : la révélation d'abord ; après le verrou : résultat de la semaine suivante (coordinateur, « Your
    vote », barre retenue), plus de bouton de vote ;
  - interrupteur coupé ; aucune erreur JS.

### 112. Navigation : barre d'onglets sur téléphone, rail entière sur iPad (11/11/2026)
**Demande de Guillaume (11/11)** : sur téléphone il n'y avait aucune navigation (la rail est masquée sous 760 px), et
sur iPad en paysage l'onglet Settings était mal placé.
- **Téléphone (≤ 760 px)** : une barre d'onglets fixe en bas, **Live · Schedule · Standings · My bets · More**
  (`NAV_TABS`). « More » ouvre un panneau du bas (dialogue, Échap ou le fond le ferment, le focus revient sur More) avec
  tous les autres onglets de la rail, y compris ceux qu'elle reçoit plus tard (Insights et son cadenas). La rail reste la
  seule source : la barre et le panneau reprennent ses icônes et ses noms et **cliquent sur ses boutons**, donc chaque
  onglet garde son comportement (My bets hors saison, badge des actions de la Live recopié sur l'onglet Live). Le chat
  n'y est pas : il a déjà son bouton dans la barre du haut sur téléphone. Le bouton Bet slip, les messages et la pastille
  du serveur passent au-dessus de la barre (règles en fin de feuille, après celles d'origine).
- **iPad / ordinateur** : la rail prenait `100vh - 70px` (et 500 px au moins) ; sur Safari iPad, `100vh` compte la
  hauteur cachée sous la barre d'outils, et les 11 boutons remplissaient déjà la hauteur : Settings passait dessous.
  Elle prend maintenant `100dvh - 70px` (hauteur vraiment visible ; `100vh` reste en secours), les boutons ne sont plus
  écrasés, une version compacte s'applique sous 860 px de haut (et sans le logo sous 700 px), et en dernier recours la
  rail défile discrètement : rien n'est coupé, même avec des onglets en plus (News). Même `dvh` pour la colonne du pari.
- **Tests** : `moteur/tests/test_navigation.py` (barre et panneau présents, onglets principaux = boutons de la rail,
  hauteur `dvh` sans coupure, flottants au-dessus de la barre, synchronisation avec `setView`). Vérifié aussi dans un
  navigateur : iPhone 14, iPad Pro 11 / iPad / iPad mini en paysage, 1440 × 700 et × 900, et 1024 × 600 avec deux
  onglets de plus (Settings atteint en faisant défiler la rail).

### 113. Front office FO-5 : la draft des supporters dans le moteur (11/11/2026)
Plan : `programme/Front_office_plan.md`. Moteur seulement : le serveur (votes, fenêtre du vendredi) et le site (onglet
Draft) viennent en FO-6. Décisions de Guillaume (11/11) :
- **Qui** : seulement les **titulaires** qui partent à la retraite. Un remplaçant du banc reçoit la recrue d'aujourd'hui.
  D'après les âges de la semaine du 09/11, il y aura un titulaire vers la semaine du 23/11 (CTD_RB1), puis 8 à 13
  titulaires par semaine à partir de janvier : la draft reste un événement, mais devient hebdomadaire.
- **Prospects** : trois par départ. Chacun est tiré dans son propre flux (`prospect|<semaine>|<id>|<k>`), avec la base
  du poste gardée (la référence de l'anti-inflation et du garde-fou d'équipe).

  | Profil | Site | Âge | Sous la base (physique · technique · mental) | Potentiel | Rythme | Expérience |
  |---|---|---|---|---|---|---|
  | `pret` | Ready now | 23,5-25 | 0,5-2 · 1,5-3 · 2-4 | 3-5 | 20 % slow, 60 % normal, 20 % fast | 1 an |
  | `potentiel` | High ceiling | 21-22 | 4-7 · 6-9 · 8-11 | 13-16 | 20 % normal, 50 % fast, 30 % star | aucune |
  | `intelligence` | Football IQ | 22,5-24 | 4-6 · 2-4 · 0 à 2 **au-dessus** | 7-9 | comme `pret` | 1,5 an, apprentissage 3,5 (bonus d'intelligence) |

  Mesure (titulaire qui joue tout, sans anti-inflation, OVR moins la base, semaines 0 → 6 → 12) : Ready now − 1,9 →
  + 1,3 → + 2,4 ; High ceiling − 6,7 → + 0,8 → + 5,4 (il **rattrape Ready now en 7 semaines**) ; Football IQ − 4,0 →
  + 0,3 → + 2,6 ; la recrue d'aujourd'hui − 5,0 → + 0,3 → + 3,4.
- **Le coordinateur**, sans choix valable des supporters (moins de 5 votes, égalité en tête, profil inconnu) : selon
  l'identité. SPK (effectif jeune) prend le gros potentiel, CTD (vétérans) le prêt, un QB le prêt. Les autres : un
  tirage fixe par départ (`draft-coordinateur|<semaine>|<id>` : 50 % prêt, 30 % potentiel, 20 % IQ).
- **Déroulé** :
  - **Semaine N** (calcul du samedi, 14.1 `progression_fin_semaine`) : le titulaire qui part à la fin de N est annoncé
    (`week.json → draft`) : sa « dernière saison », pendant laquelle on vote. Dans `players_next_week`, sa place est
    déjà tenue par le **prospect du coordinateur**, garde-fou d'équipe appliqué avec lui. Sans vote, rien ne change
    donc à la semaine suivante. Les départs ont lieu au même moment qu'aujourd'hui : la conséquence envisagée dans le
    plan (« une retraite arrive une semaine plus tard ») n'a pas lieu d'être, car le calcul de N simule déjà toute la
    semaine N.
  - **Semaine N+1** (15.1 `draft_appliquer`, après la reprise des notes et **avant les cotes**) : exactement les
    annoncés sont remplacés. Si les supporters ont choisi un autre prospect (fichier `GC_FANS`, bloc `draft`), il prend
    la place, puis anti-inflation et garde-fou (`developpement.stabiliser`). `recrue.drafted_by_fans = true` quand les
    supporters ont décidé, même s'ils ont pris le prospect du coordinateur. Le résultat va dans `week.json → drafted`.
- **Formats** :
  - `week.json → draft = {version, for_week, announcements: [{id, team, pos, retired, age, ovr, week, coordinator,
    prospects: [{profile, label, name, age, ovr, dev, potential, ratings, player}]}]}` (`player` : l'état complet du
    prospect, pour la semaine suivante) ;
  - `week.json → drafted = [{id, team, pos, retired, profile, name, source ("fans" | "coordinators"), votes, coordinator}]` ;
  - fichier `GC_FANS` (produit par le serveur en FO-6) : `"draft": {"CTD_RB1": {"choice": "potentiel", "votes": 14,
    "counts": {"pret": 4, "potentiel": 8, "intelligence": 2}}}`, pour la semaine du fichier (`week`) ;
  - joueur : `recrue = {semaine, remplace, profile, drafted_by_fans}`.
- **Code** :
  - `moteur/draft.py` : `PROFIL`, `prospect`, `resume`, `choix_coordinateur`, `annonceur`, `choix_supporters`,
    `lire_choix`, `appliquer`, `controle` ;
  - `moteur/developpement.py` : `retraites(…, draft=, annonces=)` et `semaine_suivante(…, draft=)`. La fin de
    `semaine_suivante` (anti-inflation, intelligence, garde-fou) devient `stabiliser`, sans changement de résultat ;
  - notebook : cellule **12.2 sextricies** (`progression_suivante`, `progression_fin_semaine`, `draft_appliquer`,
    contrôles sur une copie de l'état), 15.1 (appel de `draft_appliquer`), 14.2 (export de `draft` et `drafted`).
- **Interrupteur** : `GC_DRAFT=0` remet les retraites et recrues d'aujourd'hui, sans `draft` ni `drafted`.
- **Audit** (`audit_moteur.py`, `check_draft`) :
  - les annonces : trois profils dans l'ordre, la base gardée, des noms distincts, des titulaires seulement, la place
    tenue par le prospect du coordinateur ;
  - `drafted` : la source, au moins 5 votes pour un choix des supporters, le prospect au roster de la franchise.
- **Tests** : `moteur/tests/test_draft.py` (15 tests) :
  - les profils, le déterminisme et les flux ;
  - le choix du coordinateur (répartition 50 / 30 / 20) et celui des supporters (minimum, égalité, profil en tête) ;
  - l'annonce (titulaires seulement, banc avec la recrue d'aujourd'hui), sans draft à l'identique ;
  - l'application (autre profil : garde-fou tenu ; même profil : rien d'autre ne bouge ; sans fichier ; place
    inattendue) ;
  - 40 semaines enchaînées : autant de départs que sans draft, à quelques départs par déclin près ;
  - le rattrapage du gros potentiel en 6 à 8 semaines ; l'audit.
- **Essai avec le notebook** (copie des données, semaine du 09/11 avec trois titulaires et un remplaçant vieillis pour
  partir à la fin de la semaine du 16/11, cotes à 20 simulations, `GC_LEGER=1` comme le calcul du samedi) :
  - semaine du 16/11 : CTX_WR1, SPK_CB1 et VEC_QB1 annoncés avec leurs trois prospects ; GLT_LB4 (banc) reçoit la
    recrue d'aujourd'hui ; dans `players_next_week`, chaque place est tenue par le prospect du coordinateur (SPK : le
    gros potentiel, QB : le prêt) ;
  - semaine du 23/11, avec un fichier de choix : CTX (11 votes) prend « High ceiling » à la place du prospect du
    coordinateur, au roster et `drafted_by_fans` ; SPK (3 votes) et VEC (égalité 4-4) gardent celui du coordinateur ;
    CTD_RB1 est annoncé tout seul, comme prévu par les âges ;
  - draft coupée (`GC_DRAFT=0`) : mêmes départs, recrues d'aujourd'hui, ni `draft` ni `drafted` ;
  - ≈ 620 s par semaine dans les trois cas (pas de coût) ; audit : 0 anomalie bloquante sur les trois semaines.

### 114. Front office FO-6 : la draft des supporters sur le serveur et le site (12/11/2026)
Plan : `programme/Front_office_plan.md`. Avec FO-5, **la draft fonctionne de bout en bout**. Le rendu suit les écrans
validés sur l'iPad : le décompte, la draft ouverte et, dans la révélation du lundi, la carte du résultat et celle du
rookie. Décisions de Guillaume (12/11) :
- **Fenêtre** : le vendredi de la semaine, de 12:00 à 23:30 (heure de Bruxelles). Jusqu'à 12:00, on voit le décompte, le
  retraité et les profils des prospects, sans noms ni notes. Les noms et les notes s'affichent à l'ouverture.
- **Football IQ** : une ligne pour tous les postes, sur l'échelle 40-99. Pour un QB, c'est la note de décision. Pour les
  autres, c'est l'OVR plus 3 points par point de bonus d'expérience : le bonus qu'aurait le prospect dans la ligue
  (`moteur/draft.py` : `football_iq`, `bonus_iq_estime`). Le profil Football IQ ressort au-dessus des deux autres.
- **Plusieurs départs** dans une franchise la même semaine : les drafts s'affichent l'une sous l'autre, chacune avec son
  vote.

Ce qui change :
- **Serveur** (section « Front office FO-6 » de `serveur.py`) :
  - `GET /api/draft?token=` renvoie :
    - les annonces de ma franchise, filtrées selon la phase (`announced`, `open`, `closed`) ;
    - mes choix (`my_picks`) et ma cloche (`reminder`) ;
    - après le verrou, les parts (`result`, même règle que le moteur, `choix_supporters`) ;
    - la draft de la semaine d'avant (`previous` : annonces, parts, `drafted`, mes choix), pour la révélation du lundi.
  - `POST /api/draft/vote {token, id, choice}` enregistre un vote par départ dans `fan_votes`, avec le levier
    `draft:<id>` et pour semaine le lundi où le prospect arrive. Le vote se change jusqu'au verrou. Votent les comptes
    dont c'est la franchise favorite, tenue depuis le lundi.
  - `POST /api/draft/remind {token, on}` sert à « Remind me when it opens » : une cloche dans `push_bells` (jeu
    `draft`), puis un Web Push dans l'heure qui suit l'ouverture, une fois par appareil. Ouvrir la notification mène à
    `/?myteam=draft`.
  - L'export `/api/admin/fans` ajoute le bloc `draft` (`{id: {team, choice, votes, counts}}`), lu tel quel par le
    moteur (`moteur/draft.py`, `lire_choix`).
  - Les votes de draft ne comptent plus dans le vote de la semaine : `fans_counts` exclut les leviers `draft:`.
- **Site** :
  - My team a un onglet **Draft**, seulement quand un titulaire de la franchise part. Sa pastille montre le décompte
    (« 1 d 16 h »), puis « Open », puis « Closed ».
  - **Annoncée** : le bandeau violet (« Draft day · Friday 13 Nov · 12:00 → 23:30 », « Who replaces … ? », décompte
    jours / heures / minutes, « Remind me when it opens »), la fiche du retraité (« Final season », OVR, saisons avec
    la franchise, notes) et trois cartes verrouillées.
  - **Ouverte** : « Pick …'s successor » et « Closes tonight 23:30 · 2 h 20 min ». Chaque prospect a son profil, son
    nom, son âge, Now / Ceiling / Growth, ses notes avec Football IQ et sa phrase de profil. Le bouton « Draft
    <nom> » devient « Draft <nom> instead » pour changer de choix ; « ✓ Your pick » marque le prospect voté.
  - **Fermée** : les parts triées et « ✓ Your pick ». La raison s'affiche quand les coordinateurs choisissent (moins de
    5 votes, égalité).
  - **Lundi** (révélation du Front office) : la carte de la draft (« Draft · N votes », barres, « Joins the roster
    today in …'s spot ») et la fiche du rookie (« Drafted by the fans · W… » ou « Coordinators' pick », et une courbe
    de développement : maintenant, environ 6 semaines plus tard d'après les gains mesurés de chaque profil, plafond).
  - L'écran du vote montre la carte « Draft day » dans la colonne de droite (décompte, ou « Pick now »).
  - Le roster affiche le badge « Fans' pick », et la fiche joueur « Drafted by the fans · W… »
    (`progression.rookie.drafted_by_fans`, ajouté par `developpement.resume_joueur`).
  - Téléphone : une colonne ; sous 290 px de large, chaque libellé passe au-dessus de sa barre.
- **Moteur** : les annonces gagnent `ratings`, `iq` et `seasons` pour le retraité, et `iq` pour chaque prospect. La
  fiche joueur gagne `rookie.profile` et `rookie.drafted_by_fans`. Le service worker relaie `myteam` comme `watch`.
- **Interrupteur** : `GC_FRONT_OFFICE=off` coupe les routes (404) et retire l'onglet.
- **Tests** :
  - `moteur/tests/test_draft_serveur.py` (8 tests) : la fenêtre ; rien de secret avant l'ouverture ; le vote (franchise,
    compte, franchise changée, profil inconnu) ; les parts et l'export lu par le moteur ; moins de 5 votes ; le rappel
    Web Push à l'ouverture, une seule fois ; la révélation du lundi ; l'interrupteur.
  - `moteur/tests/test_draft.py` : Football IQ.
  - `outils/site/test_draft.js` (27 contrôles), ajouté aux tests navigateur (groupe site) : jeudi, vendredi 13:00 (vote
    enregistré puis changé), téléphone, samedi, lundi (révélation, rookie, badge), interrupteur, aucune erreur JS.
  - `test_front_office.js` passe toujours.

### 115. Onglet News : l'édition du jour, écrite d'après les matchs terminés (12/11/2026)
**Demande de Guillaume (11/11)** : un onglet « News » façon newsletter sportive (blessures, rivalités, arbitrage
discuté, forme et spreads), avec des **questions** pour faire participer les supporters, et un volume tenu.
- **L'édition** (`actualites.py`, `edition()`) : une par jour de match (Bruxelles), d'après les matchs **terminés** de
  la semaine en cours et de la précédente (jamais un match à venir ou en cours, ni une blessure d'un match pas fini).
  Rubriques et quotas par jour :
  - `upset` : la plus grosse surprise (vainqueur coté +150 ou plus), avec son joueur du match (1 au plus) ;
  - `ref` : la pénalité du 4e quart-temps ou de la prolongation qui a le plus fait bouger la probabilité de victoire
    dans un match fini à 7 points ou moins (écart de 8 au plus au moment du drapeau), avec la question
    « Right call / Bad call » (1 au plus) ;
  - `rivalry` : match à trophée quand le trophée change de mains ou se gagne pour la première fois ; garder le
    trophée donne une brève (2 au plus) ;
  - `injury` : blessure du jour de 3 semaines ou plus, ou d'un QB de 2 semaines ou plus (2 au plus) ;
  - `playoff` : chaque demi-finale et la Grand Final (toujours) ;
  - `ats`, `hot`, `cold` : spreads battus (6 matchs au moins) et séries de 4 au moins, un article chacune, réécrit
    après chaque journée à partir du 2e jour ;
  - `brief` : les autres blessures de 2 semaines ou plus, prolongations, blanchissages, victoires de 30 points ou
    plus, trophées gardés (4 au plus).
  Soit 5 à 12 éléments par jour. Textes en anglais, tournures fixées par l'identifiant du match (la même édition pour
  tout le monde). L'analyse d'un match vient de `comptes_rendus.analyser` (joueur du match, plus bas, remontée),
  les séries de `moteur/rivalites.py`.
- **Serveur** :
  - `GET /api/news?token=` renvoie l'édition (80 articles au plus), mes réponses, et les résultats des seules
    questions auxquelles j'ai répondu ;
  - `POST /api/news/vote {token, article, choice}` : une réponse par joueur et par question, modifiable (table
    `news_votes`), invités compris ; 60 réponses en 15 min par joueur, 300 par adresse IP (`429 too_many_attempts`).
  - L'analyse d'un match terminé est gardée (elle ne change plus). L'édition est recalculée quand un match se
    termine ; la semaine d'avant, lue du disque (≈ 15 s), est calculée à côté. Au premier affichage de la page, un
    fil la tient à jour chaque minute : aucun visiteur n'attend le calcul. Sous le crochet des tests automatiques
    (`GC_TEST_HOOK=1`), ni ce fil ni le badge (que la page demande 4 s après son chargement) ne calculent l'édition :
    chacun des ≈ 50 serveurs des tests navigateur payait ce premier calcul pendant son test, et la suite dépassait ses
    60 minutes. L'onglet se calcule toujours quand on l'ouvre ; `GC_NEWS_WARM=1` ou `0` force le choix.
  - Interrupteur `GC_NEWS=off` : les routes répondent 404 et le site n'affiche pas l'onglet.
- **Site** : onglet « News » sous Live, avec un badge des articles des deux derniers jours pas encore vus (sur cet
  appareil). Sur téléphone, News prend la place de Standings dans la barre du bas (Standings passe dans More,
  section 112).
  - Le fil : filtres (Injuries, Rivalries, Officiating, Spreads & form, My team), article principal du jour, cartes
    avec un visuel tiré des données (courbe de probabilité de victoire et drapeau, fiche blessure, trophée et série,
    barres des spreads, série de victoires), brèves par jour.
  - La page d'un article : le texte, la question (les pourcentages s'affichent après la réponse), le prochain match
    de chaque équipe avec ses cotes (ajout au ticket comme dans Schedule), le lien vers le compte rendu.
- **Image** (12/11) : `actualites.py` manquait à la ligne `COPY` du `Dockerfile` ; le site ne démarrait plus sur Railway
  (`ModuleNotFoundError: No module named 'actualites'`) alors que les tests, lancés depuis le dépôt, passaient.
  `moteur/tests/test_dockerfile.py` reconstruit le dossier `/app` de l'image et y importe le serveur.
- **Tests** : `moteur/tests/test_actualites.py` (quotas, matchs terminés seulement, textes propres, même édition à
  chaque calcul ; au serveur, rien d'un match pas fini à l'heure donnée, réponses, limite, interrupteur, onglet).

### 116. Un adversaire sur le porteur quand il s'arrête (passes longues, interceptions) (12/11/2026)
Sur une passe longue ou un retour d'interception, le porteur s'arrêtait souvent sans personne près de lui : le plaqueur
de la simulation, tenu à `FL_VMAX`, n'arrivait pas à temps, et aucun joueur de l'attaque n'était dessiné sur l'auteur
de l'interception (27 cas sur 90 à plus de 2,5 yards, jusqu'à 16, sur la semaine du 09/11). `tackleOnStop` (fin de
`planFromFeed`, hors touchdown et sortie en touche) : si aucun adversaire n'est à 1,6 yard du porteur quand il
s'arrête, celui qui peut y arriver le plus facilement (depuis la réception, l'interception ou la remise) quitte son
chemin à temps, à `TK_VMAX` = 2 × `FL_VMAX` au plus, et reste sur lui ; l'attraction de la poursuite ne l'en écarte
plus. Résultat : 1 cas sur 90 (2,7 yards). `test_actions` : passes de 15 yards et plus et interceptions, 95 % à
2,5 yards au plus.

### 117. Contrôle des PR : les tests du site en deux jobs parallèles (12/11/2026)
Le job « Navigateur (site) » approchait ses 60 minutes (≈ 59 min sur main, coupé plusieurs fois les 12/11) : la suite
s'est allongée (Front office, draft, News, navigation). `tests_navigateur.sh --groupe` accepte maintenant `site` (1re
moitié : dessin des actions jusqu'aux rivalités) et `site-2` (2e moitié : empreinte, mobile, émission, dimanche, chat,
pages, audio) ; `tous` (défaut, en local) lance tout. Le workflow a trois groupes navigateur (`site`, `site-2`,
`parite`), chacun dans sa limite de 60 minutes, ≈ 22 min de tests par moitié (plus l'installation). Le job
« Navigateur (site) » garde son nom ; si le contrôle est rendu obligatoire, cocher aussi « Navigateur (site-2) ».
### 118. Terrain : joueurs en relief et ballon en cloche, au choix du spectateur (12/11/2026)
**Demande de Guillaume (12/11)** : deux améliorations du visuel des matchs, **sans changer le site par défaut** — le
style actuel reste celui de tout le monde, et chacun peut activer les nouveaux visuels dans **Settings › Display**.
- **« 3D players »** (`SET.pawn`, `FX_PAWN`) : les joueurs sont debout sur la pelouse (un corps, une tête, une ombre) et
  portent **leur numéro**, celui de la composition du moteur (`slotMap`), dès que le corps est assez grand pour le lire
  (grand écran, match à la une). Les deux repères des O et des X sont gardés : attaque = corps arrondi, défense = corps
  qui s'affine vers les pieds ; équipe à domicile = pleine, visiteurs = creux. La tête penche du côté où le joueur
  regarde. Les plus lointains sont dessinés d'abord. Près de la ligne de touche du fond, le corps raccourcit plutôt
  que d'être coupé par le bord du canevas. Les étiquettes (noms pendant l'action, bulle CHECK / KEY, nom au survol)
  montent au-dessus de la tête ; les anneaux (porteur, plaqueur, joueur choisi) restent au sol, aux pieds. Un clic vise
  le corps du joueur (`pickPlayer`), plus ses pieds.
- **« Ball flight »** (`SET.arc`, `FX_ARC`) : une passe ou un coup de pied monte en **cloche visible**. Le dessin
  d'origine ne levait une passe que d'un demi-yard à l'écran (sommet du moteur ≤ 1,2) ; ici la hauteur DESSINÉE grandit
  avec la longueur de la passe (`0,9 + 0,13 × distance`, entre 1,4 et 6,5 yards ; un coup de pied garde 80 % de la
  hauteur du moteur). Au sol : l'ombre du ballon, qui rétrécit quand il monte, et un **anneau au point de chute** ; en
  l'air : le chemin déjà parcouru, en pointillé, et le ballon orienté le long de sa trajectoire. Avec « réduire les
  animations », l'anneau ne bat pas.
- **Ce qui ne change pas** : les deux réglages sont **coupés par défaut** (seul un `true` enregistré dans
  `gc-settings-v1` les active) et ne sont lus que par le dessin (`FieldView.pawns`, `FieldView.ballArc`, `pickPlayer`).
  Le vol du moteur (départ, arrivée, instants), les positions, la caméra, le son et les paris ne sont pas touchés ; sans
  les réglages, le code d'origine s'exécute tel quel (les O, les X, les chevrons, le ballon levé de `h × 0,55`). Un
  changement de réglage redessine le terrain aussitôt (signature de l'image). Le Game Center du notebook (cellule 427)
  n'est pas modifié : il garde le dessin d'origine, et n'a pas de page Settings pour activer ces visuels
  (`outils/regen427.py` liste les blocs du dessin « à reporter à la main » si on les y veut un jour).
- **Tests** : `moteur/tests/test_terrain_relief.py` (coupés par défaut, interrupteurs dans la carte Display, dessin
  d'origine gardé, réglages lus par le dessin seulement) et `outils/site/test_relief.js` (navigateur, match réel
  rejoué : interrupteurs éteints et terrain d'origine sans clic ; après deux clics, 22 joueurs debout avec leurs
  numéros, cloche ≈ 6 fois plus haute, pointillé, anneau, action identique ; réglages gardés au rechargement ; un clic
  rend le terrain d'origine, identique). Vérifié aussi à l'œil : thème sombre et clair, grand écran, tuiles du tableau,
  téléphone (390 px).

### 119. Effets visuels au choix du spectateur : ralenti, tracés, terrain du club, animations de l'interface (13/11/2026)
**Demande de Guillaume (13/11)** : onze effets, à la suite des joueurs en relief et du ballon en cloche (section 118).
Même règle : **le site ne change pas par défaut**, chacun active ce qu'il veut dans **Settings**. Tous les réglages
sont coupés tant qu'un `true` n'est pas enregistré dans `gc-settings-v1`.

**Settings › Match visuals** (nouvelle carte, qui reprend aussi « 3D players » et « Ball flight ») :
- **« Slow motion on big plays »** (`SET.slow`, `FX_SLOW`) : touchdown, interception, passe ou course de 20 yards et
  plus (les actions qui secouent déjà le terrain). Le moment clé — la réception ou l'interception (fin du vol du
  ballon), sinon la ligne d'en-but, sinon le premier plaquage cassé — est montré à 40 % de la vitesse, sur 12 % de
  l'action ; le reste va un peu plus vite (≈ × 1,26). **L'action dure donc exactement le temps prévu** : l'horloge du
  direct, le son et les paris gardent leur rythme (`slowSpan`, `slowWarp`, dans `stepReplay`). Une pastille « Slow-mo »
  s'affiche sur le terrain. Pas de ralenti sur les coups de pied, les actions de moins de 2,5 s, les aperçus, ni avec
  « réduire les animations ».
- **« Routes before the snap »** (`SET.routes`, `FX_ROUTES`) : pendant que les équipes se placent, les tracés prévus
  de l'attaque en pointillé, flèche au bout (cinq receveurs sur une passe, le porteur sur une course). C'est le plan
  que le snap construira (même graine), calculé sur une copie du match (`prePlan`) : rien du match n'est touché.
  **Cachés quand le pari « Next play » est ouvert** : ils révéleraient course ou passe avant le snap.
- **« Club colours on the field »** (`SET.club`, `FX_CLUB`) : chaque en-but à la couleur de son équipe, le nom peint
  (plus en simple contour), et le sigle de l'équipe à domicile dans un rond au centre du terrain, sous les lignes.

**Settings › Display** — **« Interface motion »** (`SET.motion`, `UI_MO`, classe `body.mo-on`), un seul réglage pour :
- **onglets** : le contenu d'un onglet ouvert arrive en fondu-glissé, bloc après bloc (`moView`) ;
- **listes en cascade** : les 16 premières lignes (Schedule, tableaux, News, ligues) suivent à 32 ms d'écart, y compris
  quand la liste arrive du serveur après l'ouverture (`moWatch`) ;
- **ouverture d'un match** : le grand écran grandit depuis la tuile cliquée (`moOpen`) ; sinon il monte simplement ;
- **chiffres qui roulent** : solde, gain potentiel du bulletin, probabilité de victoire (`moRoll`) ;
- **moment du pari** : la cote cliquée vole vers le bulletin (le bouton Bet slip sur téléphone), le bouton réagit et
  le téléphone vibre quand le pari est placé, un pari gagné lance une courte gerbe depuis le solde, qui passe au vert
  (`moFly`, `moPlaced`, `moWin`) ;
- **courbe de probabilité** du grand écran : elle se dessine de gauche à droite à l'ouverture, puis son dernier point
  bat à chaque action (`moChart`) ;
- **attentes** : les « Loading… » deviennent des silhouettes (le texte reste lu par les lecteurs d'écran), et la grille
  des matchs a sa silhouette pendant le premier chargement — l'amorce de la page pose `data-mo` sur `<html>` avant
  tout dessin ;
- **retour au toucher** : cotes, boutons et onglets s'enfoncent légèrement à l'appui (`scale`, sans toucher aux
  `transform` existants).
Rien de tout cela avec « réduire les animations » (`moOn`, `@media (prefers-reduced-motion:no-preference)`).

- **Ce qui ne change pas** : sans les réglages, le dessin et l'interface d'origine. Le ralenti ne modifie ni la durée
  d'une action ni le ballon ; à la fin d'une action ralentie, un joueur peut se trouver à quelques centimètres de sa
  place d'origine (0,08 yard au plus sur le match testé) parce que le lissage des déplacements (section 83) dépend du
  rythme des images. `serveur.py` et le notebook (cellule 427) ne sont pas modifiés.
- **Tests** : `moteur/tests/test_effets_visuels.py` (coupés par défaut, interrupteurs à leur place, animations de
  l'interface toutes sous `body.mo-on` / `html[data-mo]`, tracés cachés quand « Next play » est ouvert, terrain
  d'origine gardé) ; `test_terrain_relief.py` suit le déplacement des deux réglages dans « Match visuals » ;
  `outils/site/test_effets.js` (navigateur, match réel rejoué deux fois : 26 vérifications, dont 11 actions ralenties
  sur 170 qui durent toutes le temps prévu à un pas de 0,02 s près, tracés dessinés puis cachés, cote qui vole, gain
  potentiel qui roule, réglages gardés au rechargement). **Pas vérifié dans un navigateur** : la gerbe d'un pari gagné
  et les silhouettes d'attente (il faut un pari réglé, une connexion lente).

### 120. Retrait des visuels de match des sections 118 et 119 (13/11/2026)
**Décision de Guillaume (13/11)** : les rendus ne lui plaisent pas. Cinq réglages sont retirés, avec tout leur code :
**3D players**, **Ball flight** (section 118), **Slow motion on big plays**, **Routes before the snap** et **Club colours
on the field** (section 119). La carte « Match visuals » de Settings disparaît.
- **Le terrain redevient exactement celui d'avant la section 118** : le dessin (`FieldView`), le pas de temps du replay
  (`stepReplay`, `rpSnap`), le clic sur un joueur et les étiquettes sont repris tels quels de la version précédente ;
  `FX_PAWN`, `FX_ARC`, `FX_SLOW`, `FX_ROUTES`, `FX_CLUB`, `pawns`, `ballArc`, `slowSpan`, `slowWarp`, `prePlan` et la
  pastille « Slow-mo » n'existent plus. Les sections 118 et 119 restent dans ce fichier comme historique.
- **Ce qui reste de la section 119** : « Interface motion » (Settings › Display, coupé par défaut) et ses huit
  effets d'interface, inchangés. Un `pawn`, `arc`, `slow`, `routes` ou `club` déjà enregistré dans `gc-settings-v1`
  par un navigateur est simplement ignoré.
- **Reste aussi** : les 90 s accordées au premier chargement de la page dans les tests navigateur à l'heure réelle
  (la page pèse ≈ 85 Mo en fin de semaine).
- **Tests** : `moteur/tests/test_terrain_relief.py` et `outils/site/test_relief.js` sont supprimés avec ce qu'ils
  testaient ; `moteur/tests/test_effets_visuels.py` et `outils/site/test_effets.js` ne portent plus que sur
  « Interface motion » et vérifient qu'il ne reste rien des cinq réglages (ni dans le code, ni dans Settings).

### 121. « Interface motion » repris et complété : huit effets d'interface (13/11/2026)
**Demande de Guillaume (13/11)** : reprendre la première version des animations d'interface (section 119), la compléter
et la soigner, sans repartir de zéro. **Le réglage reste coupé par défaut** (Settings › Display › « Interface motion »,
`SET.motion`, `body.mo-on`) : rien ne change pour un visiteur qui ne l'a pas allumé. Rien non plus avec « réduire les
animations » (`prefers-reduced-motion`), même réglage allumé. Les animations ne touchent que l'affichage : aucune
valeur, aucun instant du jeu, du son ou des paris n'est décalé. Le terrain et le moteur ne sont pas touchés ; les cinq
visuels retirés en section 120 ne reviennent pas.
- **Onglets** : fondu-glissé de 180 ms (au lieu de 260 ms), 8 px de course, les blocs suivants à 20 ms d'écart (60 ms
  au plus).
- **Ouverture d'un match** (`moOpen`) : la vignette du terrain devient le grand terrain. Le panneau part exactement de la
  position et de la taille du terrain de la tuile cliquée, découpé sur son terrain (`clip-path`), puis grandit
  (380 ms) en dévoilant le reste autour. Sans tuile visible (lien, recherche), le panneau monte simplement (240 ms).
- **Chiffres qui roulent** (`moRoll`) : solde, gain potentiel, probabilité de victoire, comme avant. Le rouleau lit
  désormais sa propre horloge et reste borné entre 0 et 1 : il ne peut plus afficher de valeur hors de l'intervalle
  (vu en démonstration : un horodatage d'image en retard donnait « $-7,646,310,391,940 » le temps d'une image).
  **Nouveau, le score qui bascule** (`setScore`, `.sc.mo-flip`) : quand un score prend 6 à 8 points d'un coup
  (touchdown), le chiffre se rabat comme un volet de tableau d'affichage (500 ms) au lieu du petit saut habituel. La
  nouvelle valeur est écrite tout de suite ; un field goal ou un extra point garde l'effet d'origine.
- **Le moment du pari** : la cote vole vers le bulletin (inchangé). **À la pose, « ✓ Bet placed » remplace le bouton**
  pendant 1,3 s (`moPlaced`, classe `.cta.mo-ok` sur `#place` et sur le bouton du pari rapide). Le pied du bulletin et le
  pari rapide restent affichés le temps de la validation (`moHeld`), puis le bulletin passe aux paris ouverts comme
  avant ; le pari est déjà posé et enregistré. Vibration courte (15 ms) sur téléphone. Le combiné posé hors serveur
  déclenche maintenant le même retour. **Un pari gagné** : éclat lumineux et gerbe **aux couleurs de l'équipe jouée**
  (`moTeams` : le vainqueur choisi, l'équipe d'un future ; un total ou une prop prend les deux équipes du match ; un
  combiné, jusqu'à trois équipes), depuis le solde visible, qui passe au vert pendant qu'il monte. Sur téléphone, quand
  le solde n'est pas à l'écran, la gerbe part du bouton Bet slip (le solde du tiroir fermé n'est plus pris).
- **Courbe de probabilité** : inchangée (dessin de gauche à droite à l'ouverture, dernier point qui bat à chaque action).
- **Squelettes de chargement** : l'amorce de la page pose `html.mo-boot` (réglage allumé, pas de mouvement réduit)
  avant tout dessin ; pendant que la page se télécharge (jusqu'à 85 Mo), la grille montre des **silhouettes de cartes
  de match** (titre, terrain, cotes ; 4 sur ordinateur, 2 sur tablette, 1 sur téléphone), le tableau des rankings, la
  liste des agents et le solde des silhouettes grises. Les silhouettes sont dans le HTML (`.mo-skt`, `aria-hidden`,
  cachées sans le réglage) et disparaissent au premier dessin de la grille, au plus tard 1,5 s après
  `DOMContentLoaded`. Elles ne dépendent plus de `GC_ACCUEIL` (l'ancienne silhouette tenait à `gc-boot`, retiré au bout
  de 10 s). Les « Loading… » des onglets restent des silhouettes, comme avant.
- **Cascade des listes** : seulement les **articles de News et les lignes du Schedule** (16 premières), à **30 ms**
  d'écart, **une seule fois par visite** (onglet du navigateur : `sessionStorage` `gc-mo-seen`). Rouvrir l'onglet rejoue
  le fondu-glissé de l'onglet, plus la cascade. Les tableaux et les ligues n'ont plus de cascade.
- **Retour au toucher** : inchangé (cotes, boutons, onglets s'enfoncent à 96 % à l'appui).
- **Ce qui ne change pas** : sans le réglage, la page d'origine. `serveur.py`, le moteur, le dessin du terrain et le
  notebook (cellule 427) ne sont pas modifiés.
- **Tests** : `moteur/tests/test_effets_visuels.py` (13 tests : onglets en 180 ms, cascade une fois par visite à 30 ms,
  bascule sur 6 à 8 points avec la valeur écrite d'abord, « Bet placed » et vibration, couleurs d'équipe, ouverture
  depuis la vignette, silhouettes, aucune fonction d'animation n'écrit dans un match, un pari ou l'horloge) ;
  `outils/site/test_effets.js` (27 vérifications dans le navigateur, dont la cascade qui ne rejoue pas, « Bet placed »
  puis retour du bulletin, la vibration, la bascule d'un touchdown mais pas d'un field goal, le point de la courbe qui
  bat à l'action suivante, les silhouettes pendant un chargement bridé à 1 Mo/s, rien avec « réduire les animations »).
- **Vu dans un navigateur** (captures au ralenti et vidéos, ordinateur 1440 px et téléphone 390 px, thèmes sombre et
  clair) : chaque effet ; la célébration d'un **vrai pari réglé** (horloge de démo calée deux minutes avant la fin d'un
  match : Aegis Sentinels sur ordinateur, Monolith Rhinos sur téléphone) ; les silhouettes avec une connexion bridée à
  200 Ko/s. **Pas vu** : la vibration sur un vrai téléphone (seul l'appel à `navigator.vibrate` est vérifié), Safari et
  Firefox, la cascade des News sur une semaine où les articles arrivent après l'ouverture de l'onglet.

### 122. « Interface motion » actif pour tous les visiteurs (16/11/2026)
**Décision de Guillaume (16/11)** : les effets d'interface de la section 121 sont actifs par défaut ; le réglage
Settings › Display › « Interface motion » sert désormais à les couper.
- **Le changement** (`gamecenter_source.html`) : `SET.motion` vaut vrai sauf `"motion":false` enregistré dans
  `gc-settings-v1` (`d.motion!==false`, au lieu de `d.motion===true`) ; l'amorce de la page pose `data-mo` et les
  silhouettes du premier chargement (`mo-boot`) sauf ce même `false` ou « réduire les animations ». Un visiteur qui avait
  coupé le réglage le garde coupé ; un visiteur qui ne l'avait jamais touché voit les effets.
- **Ce qui ne change pas** : les effets eux-mêmes (section 121), rien avec « réduire les animations » (`moOn`,
  `@media (prefers-reduced-motion:no-preference)`), rien qui touche une valeur ou un instant du jeu.
- **Tests** : `moteur/tests/test_effets_visuels.py` (actif sauf `false` enregistré, amorce) ; `outils/site/test_effets.js`
  (allumé sans rien enregistré, un clic le coupe et il reste coupé au rechargement sans `data-mo` ni silhouettes, rallumé
  il reprend tous les effets ; silhouettes et « réduire les animations » testés pour un visiteur neuf, sans réglage).
### 123. Semaine 8 : quatre tests navigateur réparés, le QB2 qui court (16/11/2026)
**Constat** : après l'arrivée de la semaine du 16/11 (`week_2026-11-16`), quatre tests du groupe « site » échouaient
sur `main` (vu sur la PR de la section 122, qui n'y était pour rien). **Demande de Guillaume (16/11)** : les examiner.
- **Le QB2 qui court** (`gamecenter_source.html`, `rpSlot`, et la cellule 427 du notebook, reportée à la main) :
  **vrai défaut du site**. Le porteur d'une course est placé d'après son poste ; `QB1` était reconnu, pas `QB2`. Dans la
  finale (Mirage, QB remplaçant Ivo Bellamy), son touchdown de 3 yards et son scramble étaient dessinés comme une course
  du running back, avec le nom du back sur le ballon. Tout poste `QBn` est maintenant le quarterback, exactement comme
  `QB1` (`test_noms.js`).
- **Le bandeau des scores** (`test_bandeau.js`) : défaut du test. Il rangeait les résultats par affiche « AWAY@HOME » ;
  en semaine 8, trois affiches se rejouent en playoffs (CPH@MRG lundi puis en demi-finale), et le second résultat
  écrasait le premier. Il compare désormais au match déjà commencé à l'heure du test. Le site affichait le bon score.
- **Les changements de joueurs** (`test_banc.js`) : défaut du test. « Draven comes in unblocked » (un rusher libre sur
  un sack) était pris pour une entrée en jeu. Le test ne compte plus « comes in unblocked / untouched ».
- **Le vote des supporters** (`test_front_office.js`) : le premier appel à `/api/fans` après le démarrage du serveur
  mesure tous les matchs terminés de la semaine et de la précédente (≈ 20 ms par match, puis cache par match) : 10 à
  15 s mesurées, au-delà des 15 s d'attente du test. Les attentes qui dépendent de ce vote passent à 60 s. **Ce n'est
  pas réglé côté serveur** : le premier visiteur après un redémarrage attend autant (piste : préchauffer ce cache au
  démarrage).
- **Tests** : les quatre tests, plus `test_courses`, `test_actions`, `test_audibles`, `test_poche` et `test_cellule427`
  (dessin des actions, que `rpSlot` sert aussi).
- **`test_effets.js`** (section 121) : le pari posé part au serveur ; « Bet placed » arrive avec sa réponse. Le test
  l'attendait 300 ms exactement et pouvait échouer quand le serveur tardait : il l'attend désormais jusqu'à 5 s.

### 124. Page d'accueil allégée : 15 → 4,8 Mo compressés le dimanche (phase 1 de la relance, 18/11/2026)
**Constat** : `snapline.live` pesait 57,7 Mo le mercredi après-midi (8,8 Mo compressés, ≈ 7 s d'ouverture même sur
une bonne connexion) et 96 Mo le dimanche (15,1 Mo compressés). Toute la semaine jouée est écrite dans la page
(`#gf-week`). Les deux sections qui avaient allégé la page (09/10 et section 90) dataient d'avant les trajectoires
du moteur (sections 94 à 104), qui l'avaient alourdie de nouveau. Pour un visiteur venu d'un réseau social, en 4G et
dans le navigateur de l'appli, la page restait blanche. **Demande de Guillaume (18/11)** : alléger la page, première
étape de la phase 1.
- **Trajectoires hors des matchs allégés** (`serveur.py`, `_LIGHT_DROP_PLUS`) : `play.geo` ne sert qu'à dessiner le
  terrain, et le replay d'un match allégé recharge déjà le match complet (`/api/feed/{id}`, `feedFull`). C'était
  45 % du poids d'un match allégé. Les 12 matchs terminés les plus récents (ceux de l'accueil) restent complets.
- **Rosters par différence** (`serveur.py`, `_roster_patch` ; `gamecenter_source.html`, lecture de `#gf-week`) : le
  roster d'une équipe n'était dédoublonné que s'il était identique à sa première apparition, soit 24 fois sur 534. D'un
  match à l'autre, seuls `snaps`, `energy`, `snap_pct` et parfois une blessure changent. Un joueur déjà dans le roster
  de référence (`rosters`) est maintenant écrit `{"@": id, champ: valeur…, "-": [champs absents]}`, et la page le
  recompose avant toute autre lecture : le reste du site voit le roster entier, comme avant. Un nouveau joueur reste
  écrit en entier.
- **Mesures** (semaine du 16/11, même heure, `_page_bundle` + gzip) :

  | Moment | Avant | Après |
  |---|---|---|
  | Mercredi 14:00 | 57,7 Mo · 8,8 Mo compressés | 28,1 Mo · **2,9 Mo** compressés |
  | Dimanche, semaine finie | 96,0 Mo · 15,1 Mo compressés | 49,3 Mo · **4,8 Mo** compressés |

  Le serveur prépare aussi la page plus vite (≈ 0,5 s de calcul et 0,8 s de compression, contre 2,3 s de compression
  seule avant). Le navigateur lit 2 fois moins de texte JSON.
- **Interrupteur** : `GC_PAGE_LEGERE=off` remet la page d'avant la section 90 (rosters entiers, trajectoires comprises).
- **Tests** : `test_serveur.py` (`test_page_legere` : plus de `geo` dans les matchs allégés ; `test_page_rosters_par_difference` :
  chaque roster recomposé est celui du moteur, et entier avec l'interrupteur). Le code de lecture de la page a été
  exécuté sur la semaine réelle : 558 rosters recomposés, tous identiques. Tests navigateur : `test_banc`,
  `test_blessures`, `test_classement`, `test_front_office`, `test_mobile`, `test_accueil`, `test_insights`, `test_memoire`.

### 125. Insights › Tracking : les statistiques de suivi du moteur (« Next Gen Stats », NGS-1 à NGS-4 — 18/11/2026)
Plan : `programme/Next_Gen_Stats_plan.md` (décisions de Guillaume du 18/11 : stat du jour et une stat par fiche joueur
gratuites, le reste Pro ; nom « Tracking » — « Next Gen Stats » est une marque de la NFL ; tout le catalogue ; modèles
« attendus » dès le départ ; la semaine en cours seulement). **Aucun changement du moteur, du notebook ni du calcul du
samedi** : tout est compté dans les GameFeeds déjà produits (`play.decision`, `play.geo`, `play.pocket`, `play.run`,
`play.subs`), sur les **seuls matchs terminés**.
- **Module** `moteur/ngs.py` : `compter(feed, modeles)` (comptes d'un match, par joueur et par équipe), `agreger`,
  `tableaux` (huit groupes : Passing, Receiving, Rushing, Pass rush, Coverage, Tackling, Blocking, Teams ; joueurs
  qualifiés par match joué de leur équipe — 14 tentatives, 3 cibles, 6 courses, 12 rushes, 2 cibles en couverture,
  1,5 plaquage tenté, 15 blocs de passe —, moyenne de la ligue, une ligne d'aide anglaise par statistique) et
  `stat_du_jour` (rotation sur sept statistiques, une par jour joué). Définitions en tête du module. **Rôle -> joueur** :
  `WR1`… -> `<EQ>_WR1`, `TE` -> `<EQ>_TE1`, `RB` -> `<EQ>_RB1`, puis chaque remplacement de `play.subs` jusqu'au suivant
  (vérifié : 42 588 cibles sur 42 588, semaine du 16/11). Séparation = celle du moteur à la cible (`geo.rec`, bornée par
  le statut) ; la trace `geo.cov` ne lui correspond pas (elle sert au dessin). Air yards = profondeur de la route de la
  cible (`call.route.depth`, qui suit bien la cible).
- **Modèles attendus** (`moteur/ngs_modeles.json`, 10 Ko, versé au dépôt) : xComp (statut de la cible × profondeur ×
  pression × temps de lancer), xYAC (statut × profondeur × réception), xRush (boîte × classe de course × down et
  distance : ce qui est connu avant le snap), lissés vers la case parente (25 actions). Appris sur la **semaine du
  09/11** (la première avec `play.geo`), appliqués aux semaines suivantes ; l'écart moyen de la ligue est retiré à
  l'affichage (CPOE, RYOE et YAC over expected de la ligue = 0). Mesuré sur la semaine du 16/11 : écart CPOE +0,45 pt,
  RYOE −0,06 yd. Refaire : `python outils/moteur/ngs_modeles.py --semaines data/weeks/<semaine passée>` ; rapport (écart
  de la ligue, stabilité d'une moitié des matchs à l'autre, trois premiers) : `--controle data/weeks/<semaine>`.
- **Stabilité** (corrélation matchs pairs / impairs, semaine du 16/11) : temps de lancer 0,92, aDOT 0,93, open rate
  0,85, taux de blitz 0,97, run block win rate 0,90, missed tackle rate 0,79, pass rush win rate 0,69, RYOE 0,63 ;
  faibles : CPOE 0,30 (≈ 0,46 sur la semaine entière), couverture 0,14. D'où les tris par défaut (couverture : yards
  par cible, 0,62) et le retrait de la séparation concédée par équipe (0,02 : du bruit).
- **Serveur** : `/api/tracking?token=` — compte Insights Pro (`GC_INSIGHTS_USERS`) : `groups` (≈ 110 Ko, gzip) et
  `today` ; les autres (invité compris) : `today` seulement, l'API n'envoie aucun groupe. Comptes d'un match gardés
  (calculés une fois), tableaux en cache par nombre de matchs finis. ≈ 5 s pour une semaine entière au premier appel
  après un démarrage, ensuite < 0,5 s par nouveau match terminé. Interrupteur `GC_TRACKING=off` (ou `GC_INSIGHTS=off`) :
  ni API (404) ni onglet ; drapeau `tracking` dans `#gf-server`.
- **Site** (`gamecenter_source.html`, serveur seulement : rien dans la cellule 427) : onglet **Tracking** dans Insights
  (entre Head-to-head et Day recap). En tête, la **Tracking stat of the day** (gratuite, aussi en tête du Day recap) ;
  pour un compte Pro, les huit groupes, chacun un tableau triable (clic sur une colonne, deuxième clic : l'autre sens,
  `aria-sort`), les 25 premiers puis « Show all », la moyenne de la ligue en pied, un nom ouvre la fiche du joueur, une
  définition par statistique ; sur téléphone, le tableau défile dans sa carte et la colonne des noms reste visible. Sans
  accès : aperçu flouté inerte dessiné avec des chiffres et des joueurs factices (« Sample Player »), « Unlock · €4.99 »
  inactif (le même déblocage qu'Insights).
- **Tests** : `moteur/tests/test_ngs.py` (comptage d'un petit match fabriqué vérifié à la main, remplacements,
  exclusions, modèles et lissage, ligue recentrée, seuils, postes, stat du jour, un vrai match et une semaine sans
  `geo` ; serveur : matchs finis seulement, accès, interrupteur, temps) et `outils/site/test_tracking.js` (groupe site-2 ;
  invité, compte hors liste, compte Pro, tri, « Show all », fiche joueur, Day recap, téléphone 390 px sombre,
  interrupteur ; `SHOTS=<dossier>` pour les captures).
- **Reste** (plan, NGS-5 et NGS-6) : la stat de suivi gratuite sur la fiche d'un joueur, les profils d'équipe côte à
  côte (Head-to-head), le récap de suivi d'un match ; plus tard, cartes des passes et des courses, historique d'une
  semaine à l'autre. À surveiller : réapprendre les modèles si le moteur change (l'écart de la ligue le dira).

### 126. Tracking dans les fiches : joueur, franchise, Head-to-head, Match centre (NGS-5 — 18/11/2026)
Suite de la section 125, validée par Guillaume le 18/11. Toujours sans toucher au moteur ; matchs terminés seulement.
- **Module** (`moteur/ngs.py`) : `joueur(agg, tab, id)` — la **statistique phare** de son poste (`PHARE` : QB CPOE, WR et
  TE séparation, RB RYOE / course, EDGE et DT pass rush win rate, LB missed tackle %, CB et S yards par cible, ligne
  offensive pass block win rate ; repli sur le temps de lancer ou les yards par course quand le modèle manque), avec son
  rang parmi les qualifiés et la moyenne de la ligue, puis chaque groupe où il a des actions (un joueur pas encore
  qualifié a ses valeurs, sans rang) ; `equipe(tab, eq)` — le profil Teams d'une franchise et ses rangs sur 24 ;
  `match(comptes, modeles, ligue)` — le suivi d'un seul match, **recentré comme la semaine** (un CPOE n'est pas remis à
  zéro sur un match), part des cibles du match, et ses joueurs marquants (le QB, le receveur le plus ciblé, le porteur
  le plus utilisé, le rusher qui a mis le plus de pression ; sans seuil sur un seul match). `tableaux` prend `ligue` et
  `facteur` (multiplie les seuils).
- **Serveur** : `/api/tracking/player?id=` (la stat phare pour tous ; `groups` pour un compte Pro), `/api/tracking/team?
  team=[&b=]` et `/api/tracking/game?id=` (comptes Pro, 403 sinon ; un match pas terminé : 404). Même cache que la
  section 125 (l'agrégat de la semaine y est gardé).
- **Site** : **fiche joueur** — section « Tracking · this week » avant la carrière : la stat phare, son rang (« #21 of
  24 ») ou « not ranked yet » (actions faites / nécessaires), la moyenne de la ligue et sa définition ; pour un compte
  Pro, chaque groupe et chaque statistique avec son rang ; sinon un cadenas. **Page d'une franchise** (Teams, My team) —
  « Tracking · this week » : neuf tuiles classées sur 24 (Pro ; cadenas sinon). **Insights › Head-to-head** — carte
  « Tracking » : les deux profils côte à côte, le meilleur rang en couleur. **Match centre** — onglet « Tracking » d'un
  match de la semaine : rien tant que le replay n'est pas allé au bout (« At the final whistle », pas de spoiler), puis
  le tableau des deux équipes et les joueurs marquants (un nom ouvre sa fiche). Les appels sont protégés
  (`typeof trkOn`) : la cellule 427, sans serveur, n'a jamais l'onglet.
- **Tests** : `moteur/tests/test_ngs.py` (classe `Fiches` : phare, repli, pas encore qualifié, sens des rangs, équipe,
  match sans seuil ; serveur : accès, 400 / 403 / 404, interrupteur) et `outils/site/test_tracking_fiches.js` (groupe
  site-2 : fiche invité et Pro, page de la franchise, Head-to-head, Match centre avant et après la fin du replay,
  téléphone 390 px ; `SHOTS=<dossier>`). Le crochet de test (`GC_TEST_HOOK=1`) expose `__gc.trk`.
- **Reste** (NGS-6, plus tard) : cartes des passes et des courses d'un joueur, historique d'une semaine à l'autre,
  carton « Tracking stat of the week » pour les vidéos, récompenses de la semaine.

### 127. Le terrain d'abord : ni solde ni ticket avant le premier pari (phase 1 de la relance, 19/11/2026)
**Constat** : la première chose qu'un visiteur voyait était un site de paris. Sur ordinateur, le tiers droit de l'écran
était occupé par le solde de 1 000 $ et le ticket (« Place bet »). Sur téléphone, il voyait la pastille « Balance » et
le bouton flottant « Bet slip », et le terrain du match vedette commençait à 788 px, sous le premier écran (603 px
utiles sur un iPhone 13 sous la barre d'onglets). Or les règles de la promotion (`programme/Promotion.md`,
`Lancement.md`) interdisent de parler de paris : le visiteur venu de Reddit ou de TikTok arrivait sur ce qu'on ne lui
avait pas montré. **Demande de Guillaume (19/11)** : deuxième étape de la phase 1.
- **Le mode spectateur** (`html.spect`) : un visiteur qui n'a jamais parié (pas de `gc-bettor`, ticket vide, pas de
  compte) ne voit ni le solde ni le ticket. Le script `<script id="spect-boot">` du `<head>` le décide avant le premier
  dessin, sans attendre la semaine : aucun saut de page. Sur ordinateur, la colonne de droite laisse sa place à la
  grille des matchs (1 292 px de large au lieu de 912 en 1440 × 900) ; sur téléphone et tablette, plus de pastille
  « Balance » ni de bouton « Bet slip ».
- **Le pari reste à un geste** : les cotes restent sous chaque match, et l'onglet My bets est inchangé. Toucher une
  cote (`spectSync`, appelé à chaque mise à jour du ticket) retire le mode et pose `gc-bettor` : le ticket reste là pour
  de bon dans ce navigateur. Qui a déjà un pari cette semaine ou un compte le retrouve aussi.
- **Téléphone (≤ 600 px), le terrain dans le premier écran** : pour le nouveau venu, le bandeau d'accueil garde son
  titre, « Watch live now » (pleine largeur, 46 px) et « How it works », sans paragraphe ni ligne d'état. L'horloge, le
  titre « Live now » et ses filtres Live / Upcoming / Results (le calendrier complet reste dans Schedule), la ligne de la
  semaine et « Big plays » sont cachés. Le terrain du match vedette tient désormais entre 347 et 538 px (iPhone 13),
  avec environ 65 px de marge : sur le contrôle des PR, la page rendait 46 px plus haut qu'en local. Fermer le bandeau
  donne le focus à la grille des matchs quand le titre est caché.
- **Décalages de mise en page** : sans la pastille « Balance », la recherche tenait d'abord sur la ligne des boutons,
  puis l'horloge la renvoyait plus bas (CLS 0,054). Sans l'horloge sur téléphone, plus rien ne bouge : CLS ≤ 0,01.
- **Interrupteur** : `GC_ACCUEIL_TERRAIN=off` retire le script `spect-boot` et pose `spect_off` dans `#gf-server` : la
  page d'avant à l'identique.
- **Tests** : `test_accueil.py` (`test_terrain_d_abord` : script présent par défaut, retiré avec l'interrupteur) ;
  `outils/site/test_terrain.js`, nouveau, dans le groupe site-2 : interrupteur, nouveau venu sur ordinateur (pas de
  colonne, grille plus large, CLS) et sur téléphone (terrain dans le premier écran, pas de défilement horizontal), une
  cote touchée remet le ticket même après rechargement, `gc-bettor` ou un compte donnent le ticket dès la 1re image,
  aucune erreur JS.

### 128. La décision du coach IA sur le terrain ; le grand écran sur téléphone (phase 1 de la relance, 19/11/2026)
**Constat** : ce qui distingue Snapline, c'est que des coachs IA prennent les décisions d'un vrai staff. Le moteur
écrivait déjà, pour chaque 4e essai, la chance de victoire de chaque option (`play.fourth_down.wp`) et la chance de
convertir, et pour chaque tentative à 2 points, la raison du coordinateur (`play.conversion.reason`). Le site n'en
montrait presque rien : une mention dans le déroulé (« goes for it on 4th »). Sur téléphone, le grand écran d'un match
avait 210 px d'en-tête (état, noms des deux équipes sur deux lignes, saison, légende, boutons) ; le terrain, dans une
carte avec des marges, faisait 336 × 210 px à 237 px du haut. **Demande de Guillaume (19/11)** : les bulles de décision
de l'IA, et un grand écran plus grand et plus sobre sur téléphone.
- **La carte du coach** (`coachOf`, `coachSet`, `coachResult` ; `.coach` dans le terrain du grand écran et de la tuile du
  match vedette) : avant un 4e essai, « AI coach · ABR », la situation (« 4th & 2 · VEC 39 »), la décision (« Goes for
  it », « Punts », « Kicks the field goal ») et chaque option avec sa chance de victoire en barres, la retenue en avant.
  Quand le coach ne suit pas les chiffres (écart d'au moins 0,5 point) : « Plays it safe: the numbers said go for it »
  ou « A gamble… ». Avant une tentative à 2 points : « Goes for two » et la raison, traduite du français du moteur
  (« to tie the game », « to go up by 3 », « to cut the gap to 7 »…). La carte reste pendant l'action ; à la fin, le
  résultat (« ✓ Converted », « ✗ Stopped », « ✓ Field goal good », « ✗ No good »), lisible 2,5 s de plus.
  Environ 10 cartes par match ; rien sur les actions ordinaires. Aucune donnée nouvelle : tout était dans le GameFeed.
- **Grand écran sur téléphone (≤ 600 px, hors « Bigger field »)** : plein écran, sans carte ni marges ; l'en-tête tient
  sur une ligne de 49 px (état, « AEG @ CTD », partage, chat, plein écran, fermer) et reste en haut au défilement ; la
  saison, la légende des couleurs et « Load GameFeed » sont cachés ; la pastille d'état du terrain aussi (elle est dans
  l'en-tête). Le terrain est bord à bord juste sous l'en-tête : 390 × 293 px au lieu de 336 × 210.
- **Interrupteur** : `GC_DECISIONS=off` (`coach_off` dans `#gf-server`) : aucune carte. Le grand écran sur téléphone n'a
  pas d'interrupteur (CSS seulement).
- **Tests** : `test_accueil.py` (`test_decisions_interrupteur`) ; `outils/site/test_decisions.js`, nouveau, dans le
  groupe site-2 (ports 8242-8243) : les décisions sont cherchées dans les GameFeed de la dernière semaine (un « go », un
  field goal alors que « go » était meilleur, une tentative à 2 points) ; contenu de la carte et chances de victoire du
  moteur, « Plays it safe », raison en anglais, résultat d'après le GameFeed, aucune carte sur une action ordinaire ni
  avec l'interrupteur ; téléphone : plein écran, en-tête ≤ 56 px, titre court, terrain bord à bord, carte dans le
  terrain, pas de défilement horizontal.

### 129. Tracking, NGS-6 : cartes des passes et des courses, semaine par semaine, récompenses, vidéo (19/11/2026)
Dernière étape du plan (`programme/Next_Gen_Stats_plan.md`), à la demande de Guillaume. Toujours sans toucher au moteur.
- **Repère du terrain** (vérifié sur 2 852 courses de la semaine du 16/11) : une course notée L (`geo.side`) part vers les
  y plus petits que la balle, quelle que soit l'équipe qui attaque. Donc y croissant = vers la droite de l'attaque.
- **Cartes** (`moteur/ngs.py`) : chaque tentative a une **zone** — couloir gauche / milieu (6 yards au plus de la balle) /
  droite, d'après le bout de la route de la cible au lancer (`geo.cov`), et profondeur derrière la ligne / 0-9 / 10-19 /
  20+, d'après la profondeur de la route (comme l'aDOT ; la trace s'arrête au lancer et ne dépasse jamais 17 yards).
  Chaque course a un **couloir** : côté L / R et extérieur (`outside`, `perimeter`, `option`) ou intérieur. Comptés pour
  le passeur, le receveur ciblé et le porteur (`pc:<couloir><profondeur>:a|c|y|t|i`, `rc:<couloir>:n|y|x`) ; `cartes(c)`,
  `ligue_cartes(agg)` (repères : complétion des QB par case, yards par couloir). Complétion de la ligue, semaine du
  16/11 : de 85 % (courtes, derrière la ligne) à 53 % (profondes, au milieu).
- **Semaine par semaine** : `historique(semaines, id, nom, cle)` — la stat phare d'un joueur, chaque semaine depuis
  `GC_NGS_DEPUIS` (7 : la semaine du 09/11, la première avec `play.geo`), seulement quand le même joueur tenait ce poste
  du roster (un rookie peut reprendre l'identifiant d'un retraité). Les semaines finies sont calculées une fois et
  gardées (`tracking_semaines_passees`).
- **Récompenses de la semaine** : `recompenses(tab)` — le meilleur qualifié de chacune des sept statistiques de la stat
  du jour. `/api/tracking` les envoie (**gratuites**, `awards`) quand tous les matchs de la semaine sont terminés.
- **Serveur** : `/api/tracking/player` ajoute pour un compte Pro `charts`, `league_charts` et `history`.
  **Préchauffage** (`tracking_prechauffer`, comme News) : au premier affichage de la page, un fil calcule la semaine,
  les semaines passées (≈ 5 s chacune, une fois) et les repères des cartes, puis les tient à jour chaque minute ; coupé
  sous `GC_TEST_HOOK=1` sauf `GC_NGS_WARM=1`.
- **Site** : fiche joueur (Pro) — « Week by week » (dès deux semaines), « Where he throws » / « Where he is targeted »
  (grille 4 profondeurs × 3 couloirs : complétion et passes complétées / tentées, une teinte plus foncée quand la
  complétion monte, plafonnée pour que le texte reste lisible ; info-bulle avec yards, TD, INT et la complétion de la
  ligue), « Run lanes » (dès 10 courses : part des courses, courses et yards par course par couloir). Insights ›
  Tracking : carte « Tracking awards » en tête quand la semaine est finie, pour tous.
- **Vidéo** (`outils/video`) : `python outils/video/faire_video.py tracking [--semaine data/weeks/<semaine>]` — la
  récompense « Tracking » de la semaine (`choisir.tracking_de_la_semaine`) : rotation fixe par index de semaine sur
  six statistiques qui se voient sur le terrain (pas le pass block win rate), la suivante si celle-ci n'a aucune action
  à montrer ; ses plus belles actions dans cette statistique (sa passe, sa réception, sa course, son rush gagné), puis
  un carton de quatre chiffres de suivi (texte formaté : « +2.69 yd ») ; légendes avec `#trackingstats` (jamais la
  marque « Next Gen Stats »). Essai le 19/11 : 24 s, Valen Falkner, « Best rusher over expected ». Pas de calendrier
  automatique : à lancer à la main (ou à ajouter au workflow des vidéos si Guillaume le veut).
- **Tests** : `moteur/tests/test_ngs.py` (classe `Ngs6` : zones, couloirs, cartes, récompenses, historique, formatage ;
  serveur : récompenses seulement la semaine finie, cartes et historique pour un compte Pro seulement),
  `moteur/tests/test_videos.py` (`test_tracking`) et `outils/site/test_tracking_ngs6.js` (groupe site-2 ; horloge après
  la Grand Final ; `SHOTS=<dossier>`).

### 130. Badges, BD-1 : les règles, les jours de visite, le rapport (20/11/2026)
Plan : `programme/Badges_plan.md` (décisions de Guillaume du 20/11 : comptes seulement ; tous les badges du plan, y
compris « lecture du jeu » ; Founding fan jusqu'au 31/12/2026 ; un badge Insights Pro ; le badge mis en avant à côté du
pseudo dans les classements et les ligues, pas le chat). **Rien ne s'affiche encore** : BD-1 pose les règles et commence
à noter les visites ; l'API et l'attribution arrivent en BD-2, le site en BD-3.
- **Module** `moteur/badges.py` (pur) : le catalogue (20 badges en cinq catégories : loyalty, supporter, reader,
  community, pro ; paliers bronze / silver / gold / legend) et `evaluer(D)` → pour chaque badge, le palier gagné, la
  valeur et le seuil suivant ; `gagnes(D)`, `nouveaux(deja, maintenant)` (un badge nouveau ou un palier plus haut,
  jamais une baisse). Semaine active = une visite, un pari ou un vote cette semaine-là (la fidélité est donc
  rétroactive). Un invité n'a aucun palier (progression seulement). Aucun badge pour la mise, le volume, les pertes,
  les recharges ou le solde. Seuils : Upset caller à +200 (cote décimale 3,0) ; Perfect day 3 paris réglés et tous
  gagnés le même jour (un cash-out n'est pas gagné) ; Combo 3 sélections ; ligue comptée à 3 membres ; Top 10
  seulement une semaine où 30 comptes au moins sont classés.
- **Serveur** : tables `player_days(player, day)` et `player_badges(player, badge, tier, at, week)` ; `/api/me` note le
  jour de visite (Bruxelles, au plus une écriture par jour et par joueur ; invités compris, pour que leurs jours
  comptent s'ils créent un compte) ; `badges_donnees(p, t)` rassemble les données d'un compte (paris réglés par
  `Week.settle`, type et nombre de sélections ; votes des supporters jugés une fois fermés — `majority` = son choix a
  été retenu par les supporters ; draft — `picked` = le profil drafté par les supporters ; réponses aux articles ;
  ligues créées ; semaines finies en tête d'une ligue ou dans le top 10, classées à leur fin). Interrupteur
  `GC_BADGES=off` (aucune visite notée).
- **Outil** `outils/badges_rapport.py --base <gamecenter.db> [--at …]` : sur une copie de la base (l'original n'est
  jamais ouvert en écriture), le nombre de comptes à chaque palier de chaque badge et la médiane de la progression, à
  lancer sur la base de production avant BD-3 pour régler les seuils.
- **Tests** : `moteur/tests/test_badges.py` (chaque règle, paliers, séries avec trous, invité, rien pour la mise ;
  serveur : une visite par jour, types des paris, invité, interrupteur).

### 131. Mesure : des personnes, et des personnes qui reviennent ; ses propres appareils exclus (20/11/2026)
**Constat** (tableau de bord du 20/11) : 171 « visites » cette semaine, dont 116 venues d'une autre page de Snapline,
c'est-à-dire des pages vues et non des personnes ; un seul joueur actif, sans doute Guillaume. Le post sur r/SideProject a
eu 310 vues, 16 clics, aucun vote ni commentaire. Surtout, le chiffre qui doit décider de la suite du projet, combien
d'inconnus reviennent d'une semaine à l'autre, n'était pas mesuré : les visites de Guillaume se mêlaient aux autres, et
un spectateur qui ne parie pas n'était compté nulle part. **Demande de Guillaume (20/11)** : cette mesure avant de
relancer la promotion.
- **Le navigateur compte, le serveur additionne** (`mesureVu`, `mesureMatch` dans la page ; `POST /api/m` et
  `MESURE_CASES` dans `serveur.py`) : le navigateur garde trois dates de semaine dans `localStorage` (`gc-m-v1` :
  semaine de la première visite, dernière semaine comptée, dernier match ouvert). Au plus une fois par semaine, il envoie
  des cases : `p:vu` (une personne), `p:nouveau` (première visite), `p:revenu` (déjà venue une semaine d'avant),
  `p:retenu` (venue aussi la semaine d'avant), `p:match` (a ouvert un match). Le serveur ajoute ces cases aux totaux par
  jour (`stats_day`). Aucun identifiant, aucune adresse IP, aucun cookie pour les visiteurs ; robots ignorés ; au plus
  30 envois par heure et par adresse (gardé en mémoire, jamais écrit). Sans stockage dans le navigateur, rien n'est
  envoyé (sinon chaque page compterait une nouvelle personne).
- **Ses propres appareils exclus** : `/admin/stats` › « Cet appareil » › « Ne plus compter cet appareil » pose le
  cookie `gc_moi=1` sur l'appareil de l'administrateur, et sur lui seul. Ni l'accueil, ni les liens courts, ni les cases
  ne sont alors comptés. À faire dans chaque navigateur de chaque appareil. Le compte de jeu se retire des joueurs avec
  `GC_STATS_EXCLURE` (section 77).
- **Tableau de bord** : trois tuiles en tête (personnes, revenues, ont ouvert un match) ; tableau « Ceux qui
  reviennent » (personnes, nouvelles, revenues, dont la semaine d'avant, ont ouvert un match) depuis la semaine du
  16/11. Les visites (ouvertures de l'accueil) restent, renommées « pages d'accueil ».
- **Page légale** : un paragraphe dit ce que le navigateur garde et ce que le serveur reçoit. Le choix de ne pas demander
  de consentement repose sur l'exemption pour la mesure d'audience strictement anonyme ; c'est à l'éditeur de le valider.
- **Interrupteur** : celui de la mesure, `GC_MESURE=1` (sans lui : ni `/api/m`, ni comptage dans la page).
- **Tests** : `test_mesure.py` (`test_personnes` : cases connues seulement, une fois par envoi, robots et appareil exclu
  ignorés, 30 envois par heure, 404 sans la mesure, totaux par semaine ; `test_appareil_exclu` ; page légale) ;
  `test_mesure.js` : première visite, rechargement, retour la semaine d'après, match ouvert une seule fois, totaux du
  tableau de bord, exclusion depuis `/admin/stats` (rien d'envoyé, accueil non compté), dates seules dans le navigateur.

### 132. Créer un compte et choisir sa franchise : « Sign up » et la fenêtre « Join Snapline » (BD-2 bis — 20/11/2026)
**Constat de Guillaume (20/11)** : créer un compte demandait d'aller tout en bas de Settings, et le choix de la franchise
favorite n'était pas mis en avant. Les badges ne valent que pour les comptes (`programme/Badges_plan.md`).
- **« Sign up »** dans la barre du haut pour un invité (serveur seulement). Son affichage est décidé avant le premier
  dessin par le script de tête (`html.guest`, comme `html.spect` de la section 127), d'après le repère `__JOIN__` que
  seul le serveur remplace : aucun décalage de la page (CLS mesuré 0,036 sur ordinateur, 0,012 sur téléphone), et rien
  dans la cellule 427. Quand le bouton est là, la recherche rétrécit pour que la barre tienne sur une ligne.
- **La fenêtre « Join Snapline »** (`joinOpen`), ouverte par « Sign up » et par toutes les invitations à créer un compte
  (My team, classement de la saison, ligues, chat, Settings ; avant : un renvoi vers Settings) :
  1. **le compte** : pseudo et mot de passe (mêmes règles et messages qu'avant), « Sign in » pour un compte existant ;
     la clé d'invité devient le compte (`/api/account/register` avec le token : ses paris restent) ;
  2. **la franchise** : les 24, « Follow <franchise> » (`/api/account/team`) ou « Skip for now » (sautée à la
     connexion d'un compte qui en a déjà une) ;
  3. **« You're in »** : « Go to My team » ou « Keep watching ».
  Carte opaque, centrée sur ordinateur, feuille en bas de l'écran sur téléphone (la rangée « Follow / Skip » reste
  visible) ; le focus reste dans la fenêtre, Échap ou la croix la ferme et le rend où il était.
- **Une invitation, une seule fois** : après le premier pari gagné d'un invité, une carte discrète « Nice pick! Create a
  free account to keep your winnings on every device » (12 s, `gc-join-nudge-v1`) ; jamais la fenêtre d'elle-même.
- **Settings** : pour un invité, deux boutons (« Create account », « Sign in ») qui ouvrent la fenêtre ; plus de
  formulaire. La gestion d'un compte (pseudo, mot de passe, déconnexion) ne change pas. Le code après une connexion
  réussie est partagé (`authDone`).
- **Tests** : `outils/site/test_compte.js` (groupe site-2 ; invité qui a parié, bouton, focus, Échap, erreurs, compte
  posé sur la clé, 24 franchises, franchise enregistrée, My team, Settings, Sign in, Skip, invitations, téléphone ;
  `SHOTS=<dossier>`) ; `test_ligues.js` passe par la fenêtre.

### 133. Badges, BD-2 : l'attribution, l'API, le badge mis en avant (20/11/2026)

`programme/Badges_plan.md`. Les règles restent dans `moteur/badges.py` (BD-1) ; le serveur écrit les badges gagnés et
les sert. Rien ne s'affiche encore sur le site (BD-3).

- **Attribution** (`badges_attribuer`) : au chargement de `/api/badges`, et pour tous les comptes une fois par semaine
  ouverte (`badges_prechauffer`, au premier chargement de la page, en arrière-plan : badges de classement de la semaine
  finie, fidélité). Comptes seulement ; un invité voit sa progression, rien n'est écrit. Un badge ne se perd jamais :
  le palier montré est le plus haut entre celui de `player_badges` et celui dû aujourd'hui (changer de franchise ne
  retire pas True fan). Premier calcul d'un compte (`players.badges_at` vide) : les badges déjà mérités sont écrits d'un
  coup, `retro: true` (le site ne les annonce pas un par un).
- **`GET /api/badges?token=`** : `badges` (le catalogue : palier, nom du palier, valeur, seuil suivant, `at` et `week`
  du gain), `new` (gagnés à l'instant : `[{key, tier}]`), `retro`, `featured`, `earned`, `categories`.
- **`POST /api/badges/featured {token, badge}`** : le badge mis en avant (un badge gagné, sinon 400 `badge_not_earned` ;
  vide = aucun ; comptes seulement). Il est renvoyé comme `badge: {k, t}` dans les lignes du classement (semaine et
  saison), des ligues privées et `/api/me`, et comme `bd: {k, t}` dans les messages du chat (tampon du chat vidé quand un
  badge mis en avant change).
- **Classements des semaines finies** gardés en mémoire (`_bd_top10`, `_bd_vainqueur`), la clé portant le nombre de paris
  et de comptes : calculés une fois, refaits si une donnée change. Sur la copie de la base de production du 20/11
  (2 comptes) : 7 badges écrits en 0,02 s, rien au second passage.
- **Colonnes** `players.badge` et `players.badges_at` (migration douce). `GC_BADGES=off` : routes en 404, aucun badge dans
  les classements, les ligues, le chat ni `/api/me`.
- **Tests** : `moteur/tests/test_badges.py` (classe `Attribution` : rétroactif puis rien de nouveau, palier jamais en
  baisse, mis en avant refusé pour un badge non gagné ou un invité, présent dans le classement, la ligue, le chat et
  `/api/me`, `badges_tous`, interrupteur).

### 134. Badges, BD-3 : la vue Badges, le badge à côté du pseudo (20/11/2026, captures validées)

`programme/Badges_plan.md`. Le site lit `/api/badges` (BD-2, section 133). Sans `SERVER.badges` (`GC_BADGES=off`, ou la
cellule 427 hors serveur), rien de tout cela n'apparaît.

- **Rail « Badges »** (avant Settings ; dans « More » sur téléphone), vue `#viewBadges` : les 20 badges par catégorie
  (Loyalty, Supporter, Reading the game, Community, Insights Pro). Gagné : pastille de la couleur du palier (bronze,
  argent, or, Legend ; badge sans palier : accent), nom du palier, date. À gagner : pastille en pointillés et barre de
  progression vers le palier suivant (« 1 / 4 weeks »). Un pictogramme par catégorie, pas d'image par badge.
- **Badge mis en avant** (comptes) : compteur « N of 20 earned » et choix (« None » ou un badge gagné, radios),
  `POST /api/badges/featured`, toast « … · shown next to your name ».
- **Puce** (`bdChip`) à côté du pseudo dans les classements (semaine, saison), les ligues privées et les messages du chat
  (`bd` du serveur) ; titre et nom accessible « Badge: Season ticket · Gold ». Un badge inconnu ne montre rien.
- **Toasts** : un compte qui ouvre la page (`bdAuto`, 2,5 s après `/api/me`) ou la vue reçoit « Badge unlocked · … »
  pour un badge gagné ; au premier calcul de son compte, un seul « You already have N badges ». Après la création d'un
  compte, le calcul est refait.
- **Invité** : sa progression, aucun badge gagné, pas de choix ; « Create an account to keep them » ouvre « Join Snapline ».
- **Tests** : `outils/site/test_badges.js` (groupe site-2) : toast rétroactif, vue, choix et API, puce dans les
  classements, la ligue et le chat, « None », mode sombre, invité, téléphone 390 px, `GC_BADGES=off`. `test_accueil`
  (CLS 0,036 ordinateur, 0 téléphone), `test_compte`, `test_ligues` inchangés.

### 135. Badges, BD-4 : la notification « You unlocked … », « New this week » (20/11/2026)

`programme/Badges_plan.md`. Suite des sections 133 (serveur) et 134 (site).

- **Notification** (`badges_push`) : quand `badges_tous` (tous les comptes, à l'ouverture d'une semaine) écrit des badges
  à un compte, ses appareils abonnés aux notifications reçoivent « You unlocked Season ticket · Silver » ou, s'il y en a
  plusieurs, « New this week: 3 badges » (« Top 10, Combo and Newsroom · Bronze. Tap to see your badges. »). Jamais pour
  les badges d'un premier calcul (rétroactifs), ni pour ceux gagnés page ouverte (le toast suffit). Une par appareil et
  par semaine au plus (`push_sent`, game = « badges ») ; elle attend 12 h au plus un appareil éteint. Le lien
  `/?badges=1` ouvre la vue Badges (service worker : message `{badges: 1}` à un onglet déjà ouvert).
- **Réglage par appareil** « Badges I unlock » (Settings › Notifications, comptes) : colonne `push_subs.badges`
  (NULL = oui : un appareil abonné avant BD-4 les reçoit) ; `POST /api/push/subscribe {…, badges}` (absent : inchangé).
- **Site** : « New this week » dans la vue Badges (badges dont la semaine de gain est la semaine en cours,
  `/api/badges` renvoie `week`). Un badge écrit hors de la page est annoncé à la visite suivante : l'appareil garde par
  compte la date du dernier badge vu (`gc-badges-seen-v1`) ; « Badge unlocked · … » pour les plus récents.
- **Tests** : `moteur/tests/test_badges.py` (classe `Notification` : textes, rien au premier calcul, une par semaine,
  réglage, interrupteur) ; `outils/site/test_badges.js` (New this week, annonce à la visite suivante, `/?badges=1`,
  réglage) ; `test_rappels.js` et `test_draft_serveur` inchangés.

### 136. AdSense « site hors service ou inaccessible » : page d'accueil gardée, préchauffage au démarrage (20/11/2026)
**Constat** (journaux et mesures Railway du 13 au 20/11) : le site répondait (aucune panne, 1 erreur 5xx sur 22 836
requêtes en 7 jours), mais **trop lentement** pour les robots. Accueil : 5 à 16 s, parfois plus de 3 min ; pages des
franchises : 8 à 38 s. Google-Display-Ads-Bot attendait 6 s pour l'accueil ; les robots de Meta abandonnaient à 5 s
(499), ceux d'Amazon à 10 s, un autre à 30 s sur `/teams/…`. Causes : la page d'accueil emporte toute la semaine (jusqu'à
50 Mo, 4 à 5 Mo compressés le dimanche) et était refaite puis compressée au niveau 9 **à chaque visite** (2 s + 3 s),
le tout bien plus lent quand plusieurs robots arrivaient ensemble ; après chaque déploiement (plusieurs par jour), le
premier visiteur attendait la lecture des semaines (≈ 25 s) et une page de franchise ou de semaine l'histoire de la
ligue (≈ 20 s de plus).
- **Page d'accueil gardée** (`_page_cachee`) : faite une fois toutes les `GC_PAGE_CACHE` secondes (15 par défaut ; 0 :
  à chaque visite, comme avant), déjà compressée (gzip niveau 6, servie telle quelle aux navigateurs qui l'acceptent),
  une seule construction à la fois, l'ancienne page servie pendant qu'elle se refait (2 min au plus). Refaite tout de
  suite si la semaine, le fichier du site, une variable `GC_*` ou la régie change. Une page de quelques secondes reste
  juste : le navigateur demande `/api/delta` dès l'ouverture avec les actions qu'il a, reçoit les suivantes, les
  résultats et l'heure du serveur. Le comptage des visites et le préchauffage de News / Tracking restent faits à chaque
  visite.
- **Préchauffage au démarrage** (`_prechauffer`, lancé par le `lifespan` de l'application, donc seulement quand le
  serveur démarre vraiment) : semaines, page d'accueil, histoire de la ligue (les deux variantes), puis News et
  Tracking. Journaux : « préchauffage : semaines lues en … s » puis « terminé en … s » (≈ 55 s en local le dimanche).
  `GC_PRECHAUFFAGE=off` : comme avant.
- **Compression** : niveau 6 au lieu de 9 pour toutes les réponses (50 Mo : 1,1 s au lieu de 3,1 s, 20 % plus lourd).
- **Mesure locale** (serveur réel, dimanche 22/11 21:00, 12 requêtes simultanées par vague) : accueil 0,9 à 3,9 s juste
  après le préchauffage (News et Tracking calculent encore), puis 0,2 s, puis 0,03 à 0,06 s ; pages des franchises 26 s,
  puis 1,7 s, puis 0,05 s.
- **Page qui ne bouge plus au démarrage sur téléphone** (test « première visite » rouge en CI : CLS 0,225 ; reproduit
  en local avec le processeur ralenti, à l'identique sur `main` : 0,228) : trois éléments changeaient de taille au
  démarrage de la page. Le bouton de semaine (« This week », section 79, remplacé par « Week 8 · 16–22 Nov » : la barre
  du haut passait sur trois lignes) et le bouton du bandeau de première visite (« Watch live now » remplacé la nuit
  par « Watch a full game » : « How it works » passait à la ligne) sont maintenant écrits par le serveur avec leur
  texte final (`_semaine_libelle`, `_bandeau_bouton`, mêmes règles que la page) ; la barre d'onglets du téléphone,
  vide jusqu'au démarrage, réserve sa hauteur. CLS du téléphone : 0 avec le processeur ralenti 2, 4 et 6 fois (0,158
  à 0,228 avant).
- Coupé sous `GC_TEST_HOOK=1` (tests du site : chaque page refaite, pas de préchauffage). **Tests** :
  `moteur/tests/test_page_cache.py`.
- **À faire par Guillaume** : redemander l'examen AdSense une fois la PR déployée, et **éviter de fusionner des PR
  pendant l'examen** (chaque déploiement coupe le site ≈ 1 min et le remet à froid).

### 137. Saison de 28 jours, S-1 et S-2 : le calendrier, la semaine du vendredi (30/11/2026)

`programme/Saison_28_jours_plan.md` (décisions de Guillaume du 30/11). À partir du **vendredi 04/12/2026**, une saison dure
28 jours et se calcule **une semaine à la fois** ; une semaine va du vendredi au jeudi. La semaine 10 (du lundi 30/11)
s'arrête le jeudi 03/12 : la semaine du 04/12 l'ouvre le vendredi 00:00 (`_assign_opens`), ses matchs du vendredi, ses
demi-finales et sa finale ne sont plus montrés (les paris déjà posés se règlent sur le résultat, comme toujours).

- **Calendrier** (`moteur/saison28.py`, S-1) : 17 journées d'une ronde de 12 (10 / 3 / 4 par équipe, domicile 8-9) ;
  11:00 → 20:00, vedettes 21:00 et 02:00 la nuit suivante ; pause 18-20, quarts 21-22, demi-finales 23, finale 24,
  hors-saison 25-28 ; têtes de série : 4 champions de division puis 4 meilleurs bilans.
- **Notebook, section 14.3** (`run_week28`, `validate_week28`, `export_week28`) : la semaine reprend la précédente comme
  avant (staffs ajustés, notes des joueurs, film de scouting, draft, blessures) et, en plus, les résultats de la saison
  (`season_results`) ; classement cumulé de la saison, cotes de toutes les paires (futures et tableau à 8), futures sur la
  saison, verrou le mardi 23:30 (vote des supporters fermé avant le calcul). `week.json` garde le schéma
  `season-week/1` (le site le vérifie) et reçoit `season` {number, start, week, days, phases, seeds, playoffs, champion} et `season_results`.
  `server_week` (15.1) choisit `run_week28` pour un vendredi à partir de `SAISON28_DEBUT` (`GC_SAISON28=off` : jamais ;
  `GC_SAISON28_DEBUT` : une autre date).
- **Générateur** (`generer_semaine.py`) : la semaine qui suit celle du 30/11 commence le 04/12, puis chaque vendredi ;
  `--lundi` accepte un vendredi à partir de cette date. **`semaine.yml`** : calcul le mercredi 1 h 05 UTC, secours le
  jeudi (les créneaux du samedi et du dimanche ne font plus rien).
- **Serveur** : une semaine sans demi-finale ni finale se charge (`Week.final` vaut None, `Week.fini(t)` : la finale, ou le
  dernier match) ; futures fermés (« na ») et réglés « push » dans une telle semaine ; la semaine d'après s'ouvre après
  son dernier match ; Week in review coupée ; `public_state` transmet `season`.
- **Site** : ni tableau des playoffs ni futures dans une semaine sans playoffs ; heures et textes du calendrier (« a game
  every hour, 11:00–20:00, then the featured games at 21:00 and 02:00 »).
- **Tests** : `moteur/tests/test_saison28.py`, `test_saison28_serveur.py`. Les tests écrits pour la semaine du lundi au
  dimanche travaillent sur les semaines qui ont une Grand Final (`moteur/tests/semaines.py`, `outils/site/semaines.js`).
- **À venir** (avant le 11/12) : « Season 1 · Week 2 », le classement de la saison sur le site, les textes du lundi (Front
  office, draft) passés au vendredi ; avant le 18/12 : pause et quarts ; avant le 25/12 : demi-finales, finale, hors-saison.

### 138. Saison de 28 jours, S-3 : « Season 1 · Week 2 », la fin de semaine après le match de 02:00 (30/11/2026)

`programme/Saison_28_jours_plan.md`. Avant le calcul de la semaine 2 (mercredi 09/12).

- **Site** : `wkName()` (« Season 1 · Week 2 » dans une semaine de saison, « Week N » avant) à la place de « Week N » dans le
  sélecteur, le direct, le calendrier, le classement, Ranking, Insights, My bets, les classements et l'historique ; la
  semaine affichée va du vendredi au jeudi (`W_SHOW_END`) ; classement « After matchday N of 17 » (`matchday`) et « Division
  winners and the next 4 best records reach the quarter-finals » ; textes du Front office, de la draft et de l'ouverture
  des paris : « Friday » (`WK_DAY`) au lieu de « Monday », le jour du verrou (`LOCK_DAY`, mardi 23:30) au lieu de « Friday
  23:30 ». Fin de semaine côté page (`WEEK_RESET`) : pas avant la fin de son dernier match.
- **Serveur** : le match de 02:00 du jeudi soir (jour 7) se joue le vendredi ; une semaine de saison dure jusqu'à la fin de
  son dernier match (`Week.reset`), et la suivante ouvre `OPEN_AFTER_FINAL_MIN` (30 min) après lui (`_assign_opens`) : avant,
  la semaine 2 aurait ouvert le vendredi 00:00 et ce dernier match aurait disparu.
- **Tests** : `test_saison28_serveur.py` (classe `DeuxSemainesDeSaison` : fin, ouverture, semaine en cours pendant le match
  de 02:00) ; `test_front_office`, `test_draft`, `test_classement` inchangés.

### 139. Saison de 28 jours, S-4 : le site — calendrier par journée, qualifiés, tableau à 8, vedette, pause (01/12/2026)

`programme/Saison_28_jours_plan.md`. Rien ne change pour les semaines du lundi (avant le 04/12) : tout passe par `S28`.

- **Jour de saison** (`s28DayOf`) : la date de Bruxelles 6 h plus tôt, comptée depuis `season.start` (le match de 02:00 reste
  sur la journée de la veille) ; `s28Phase` (1-17 saison, 18-20 pause, 21-22 quarts, 23 demi-finales, 24 finale, 25-28
  hors-saison, ou `season.phases`) ; `S28_PO` et `s28When` (dates et heures des playoffs, comme `moteur/saison28.PLAYOFFS`).
- **Schedule** : rangé par jour de saison (« Matchday 3 · Sunday 6 December », « Quarter-finals », « Rest day »,
  « Off-season ») ; chaque match dit « ★ Featured », « Division », « Conference » ou « Inter-conf. » (au lieu de « Slot N ») ;
  « 02:00 +1 » ; les jours sans match de la semaine ont leur ligne (pause : quand reprennent les quarts ; hors-saison :
  draft, retraites, bilan, début de la saison suivante).
- **Standings** : « Playoff picture » sous les divisions — les 8 qualifiés « if the season ended today » (`s28Seeds` :
  4 champions de division puis les 4 meilleurs autres, comme `tetes_de_serie` ; `season.seeds` dès qu'elles existent), les
  2 suivants (« Next in line »), et le tableau à 8 (`s28Bracket` : QF 1-8, 4-5, 2-7, 3-6, demi-finales, Grande Finale,
  dates ; un match de playoffs du calendrier y prend sa place avec score et replay). Pastille de tête de série dans les
  tableaux de division. Plus de carte Futures dans une semaine de saison (les futures y sont fermés).
- **Live** : bandeau sous le titre (`s28Strip`, toutes les 15 s) — la prochaine vedette (21:00 ou 02:00) ou le prochain
  match de playoffs avec son compte à rebours (« On now » et « Watch live » pendant le match) ; pendant la pause, « Rest
  day N of 3 » et les deux premiers quarts ; au hors-saison, le champion et le début de la saison suivante.
- **Serveur** : `public_game` transmet `journee` et `featured` (la page ne les recevait pas).
- **Tests** : `test_saison28_serveur.py` (journée et vedette transmises) ; captures locales semaine 1 (06/12 19:40) et
  semaine 3 d'essai (pause du 21/12) validées avant la PR.

### 140. Saison de 28 jours, S-5a : une saison vivante — retraites chaque semaine, draft du dimanche, bilan du front office (01/12/2026)

`programme/Saison_28_jours_plan.md`, § 7 ter (décisions de Guillaume du 01/12 : « après chaque fin de semaine, des
retraites, des drafts, des votes qui changent légèrement la dynamique de la saison »). Une saison de 28 jours = une année
de carrière (`developpement.SEMAINES_PAR_AN = 4`).

- **Retraites** (`moteur/developpement.py`) : `QUOTA_RETRAITES = (min, max)` titulaires partent chaque semaine dans la
  ligue (nombre tiré dans le flux « retraites|<semaine>|ligue »). Moins de partants naturels (âge du poste, déclin) : les
  titulaires les plus usés (`usure` : âge + 2 ans par 10 points d'OVR perdus) dès `AGE_QUOTA` = 30 ans complètent, un
  seul par franchise, marqués `early` (mouvement et annonce de draft) ; plus : les plus usés partent, les autres la
  semaine d'après. `None` par défaut : semaines du lundi inchangées. Le notebook (`run_week28`) le met à
  `S28_QUOTA_RETRAITES = (2, 4)` le temps de la fin de semaine. Garde-fou d'équilibre inchangé.
- **Draft** (`serveur.draft_fenetre`) : dans une semaine de saison, ouverte `DRAFT_JOURS_AVANT_S28` = 2 jours avant le
  verrou à 12:00 (dimanche 12:00 → mardi 23:30) ; les annonces restent visibles dès le vendredi. Le vote des supporters
  est déjà ouvert toute la semaine (vendredi → mardi 23:30). Rappel « Remind me » : le jour d'ouverture réel.
- **Bilan du front office** : `actualites.front_office` — un article « Front office » dans News à l'ouverture de chaque
  semaine de saison (retraites de la fin de semaine d'avant, banc compris ; recrues de la draft, choix des supporters ou
  des coordinateurs ; choix des supporters en vigueur), visuel « sortant → recrue », filtre « Front office ». Fiche de
  la franchise : « New this week » (`public_state.drafted`, semaines de saison).
- **Tests** : `test_retraites.TestQuota` (complète avec les plus usés, un par franchise ; personne d'assez vieux ; trop
  de partants attendent ; sans quota rien ne change) ; `test_saison28_serveur` (draft du dimanche, article Front office).

### 141. Saison de 28 jours, S-5c : les paris de saison (01/12/2026)

`programme/Saison_28_jours_plan.md`, § 7 ter (Guillaume, 01/12 : « attaque les paris de saison dès maintenant »).

- **Marchés** : champion de la saison (`sfut:champion:<équipe>`), vainqueur de sa division (`sfut:division:…`), tête de
  série n° 1 (`sfut:seed1:…`). Simples seulement (refusés en combiné, comme les futures). `GC_SEASON_FUTURES=off` : coupés.
- **Cotes** (`moteur/futures_saison.py`) : 3 000 fins de saison simulées — résultats de la saison (`season_results` des
  semaines d'avant, matchs finis de la semaine), probabilités du moteur pour les matchs de la semaine (celle du dernier
  jeu révélé pour un match en cours), forces de Bradley-Terry ajustées sur elles pour les semaines suivantes
  (`saison28.matchs_saison_reguliere`) ; classement, têtes de série et playoffs à 8 comme `saison28`. Cote = 1 / (p × 1,08),
  entre 1,01 et 250, rien sous 0,4 %. Recalculées quand un match se termine ou que la probabilité d'un match en cours bouge
  d'un centième (même graine tant qu'aucun match ne finit) : les mêmes pour tous, ≈ 0,15 s le calcul.
- **Fermeture** : division et n° 1 au premier coup d'envoi de la journée 17 ; champion au premier quart de finale
  (`SFUT_CLOTURE`). **Règlement** (`sfut_resultats`) : à la fin de la journée 17 (classement cumulé de la saison, têtes de
  série) et de la Grande Finale (son vainqueur) — quelle que soit la semaine du pari : le portefeuille reporté compte la
  mise jusque-là, puis le gain. Cash-out possible dans la semaine du pari.
- **Serveur** : `Week.quote` / `Week.settle_leg` (« sfut »), `GET /api/season_futures` (cotes, fermetures, divisions,
  résultats ; 404 hors saison), `#gf-server.season_futures`.
- **Site** : carte « Season futures » dans Standings (par division : champion, division, n° 1 ; cote et probabilité),
  cotes relues toutes les 15 s ; bulletin, « Open bets » (« Settles after matchday 17 / the Grand Final »), règlement
  côté page d'après `results`.
- **Limite** : « My bets » ne montre que les paris de la semaine ; un pari de saison d'une semaine passée reste compté
  dans le solde (base reportée) jusqu'à son règlement.
- **Tests** : `moteur/tests/test_futures_saison.py` (forces, simulation, cotes ; serveur : cotes, fermeture, règlement
  de la division, du n° 1 et du champion sur une semaine d'essai).

### 142. Saison de 28 jours, semaine 3 et S-5b : playoffs à 8, effectifs gelés, hors-saison (01/12/2026)

`programme/Saison_28_jours_plan.md`, § 7 ter. Le notebook (14.3, `run_week28`) jouait déjà les playoffs (semaine 3 :
journées 15-17, quarts 1 et 4 le jour 21 ; semaine 4 : quarts 2 et 3, demi-finales, Grande Finale), d'après les têtes de
série du classement cumulé.

- **Serveur — les affiches** : `Week.s28_known` — un quart a ses équipes à la fin de la journée 17 (si elle est dans la
  semaine) ; une demi-finale ou la finale quand les matchs dont elle reçoit les vainqueurs sont joués (ou l'ont été la
  semaine d'avant). `public_game` transmet `playoff` (QF1… FINAL). **Rien d'à venir** dans `season` (`public_season`) :
  têtes de série après la saison régulière, vainqueurs des matchs déjà joués, champion après la finale. Plus de futures
  « fut: » dans une semaine de saison (les paris de saison les remplacent).
- **Effectifs gelés** (`developpement`, quota `(0, 0)`) : personne ne part à la fin de la semaine 3, banc compris (pas de
  draft pendant les playoffs).
- **Vote des playoffs** : la question de la semaine 3 (`fan_vote.playoffs`) ne garde que les 8 qualifiés ; le serveur
  l'ouvre à la fin de la journée 17 (`fans_question.opens`, raison `playoffs_soon`, puis `not_qualified` pour les autres) ;
  elle s'applique aux matchs de la semaine 4 (quarts 2 et 3, demi-finales, finale).
- **Hors-saison** (fin de la semaine 4) : vague de **8 à 12 retraites** (`S28_QUOTA_HORS_SAISON`) ; **draft d'été**
  (`developpement.DRAFT_ETE`, décision du 01/12 : « recrue au banc ») — chaque franchise, la moins bonne d'abord, remplace
  son plus faible remplaçant du banc par un des trois prospects ; bonus de potentiel de 3 points au premier choix, 0 au
  dernier (`S28_DRAFT_BONUS`). Annonces et draft **cachées jusqu'à la fin de la finale** (`_draft_cachee`), draft ouverte à
  ce moment-là jusqu'au mardi 23:30. Le vote de la semaine 4 ouvre la saison suivante (`fan_vote.new_season`).
- **Saison suivante** : ouverte le vendredi (`_assign_opens` : pas avant son vendredi) ; du dimanche soir au jeudi, le site
  reste sur la semaine 4 (bandeau du hors-saison).
- **News** : « Season review » (`actualites.bilan_saison`) à la fin de la finale — champion, finale, meilleur bilan,
  leaders de la saison (stats des semaines additionnées), retraités de la vague ; « Front office » de la semaine 1 suivante :
  les choix de la draft d'été (« Pick #3 · … »).
- **Site** : textes du vote des playoffs et de la saison suivante, draft d'été (« Pick #k · bench spot », « Season draft ·
  pick #k: who joins … ? ») ; « Closes tonight » seulement le jour même (la draft du dimanche ferme le mardi).
- **Tests** : `test_saison28_serveur.Playoffs` (quarts après la journée 17, rien d'à venir, vote des playoffs, semaine de
  la finale, draft cachée, saison 2 le vendredi) ; `test_retraites.TestDraftEte` ; semaines 3 et 4 d'essai calculées en
  local.

### 143. Saison de 28 jours, S-5c : Week in review, badges de saison, vidéo de fin de saison, test navigateur (01/12/2026)

`programme/Saison_28_jours_plan.md`, § 7 ter (les paris de saison : section 141).

- **Week in review** (`/api/review`) : dans une semaine de saison, l'émission passe dès le premier match fini de la
  semaine, chaque fois qu'aucun match n'est en direct (la nuit, la pause, le hors-saison) — plus d'attente du verrou ni
  de la finale ; rubrique « Quarter-finals » (`recap_semaine`, quarts +4 d'intérêt). Après la Grande Finale :
  **« The playoffs in review »** — les matchs de playoffs de la saison (les quarts de la semaine 3 compris), sans la
  rubrique franchise (`edition: season`). Le programme du dimanche (Sunday Classic, Road to the Final) reste celui de la
  semaine de la finale.
- **Badges** (`moteur/badges.py`, 22 badges) : **Full season** (actif — une visite ou un pari — pendant les 4 semaines
  d'une saison de 28 jours finie ; paliers 1, 3, 6 saisons ; `seasons` dans les données du compte) et **Called the
  champion** (pari de saison sur le champion gagné ; `kind` « sfut_champion »).
- **Vidéo** (`outils/video`) : `champion` devient la vidéo de fin de saison dans une saison de 28 jours — « Season N
  champions », le parcours du champion depuis son quart de finale (semaine 3 comprise), « Season N+1 starts Friday » ;
  `--maintenant` (heure imposée, pour un essai sur des semaines à venir).
- **Test navigateur** `outils/site/test_saison28.js` (groupe site-2) : calendrier par journée, vedette, bandeau de Live,
  Playoff picture (8 têtes de série, tableau à 8), Season futures (un prix va au bulletin), téléphone 390 px.
- **Tests** : `test_badges.Saison` ; captures de l'émission (pause de la semaine 3, hors-saison) sur les semaines d'essai.

### 144. Saison de 28 jours, S-6 : la bascule — annonce, article « New season », calculs du week-end retirés (02/12/2026)

`programme/Saison_28_jours_plan.md`, § 5 (S-6).

- **Calcul** (`.github/workflows/semaine.yml`) : plus que le mercredi 01:05 UTC (calcul) et le jeudi (secours) ; les
  créneaux du samedi et du dimanche, inutiles depuis la semaine du vendredi, sont retirés. L'issue d'alerte s'appelle
  « Semaine suivante : échec du calcul de la semaine » (`outils/ci/alerte_semaine.py`).
- **Bandeau « One season, 28 days »** (Live, au-dessus de « Live now ») : de la publication de la semaine 1 de la saison
  1 (le mercredi) jusqu'à la fin de la Grand Final de la saison 1, le 27/12 (`serveur._s28_intro`, `srv.s28_intro`). Texte et frise des 28 jours
  (journées 1-17, repos, playoffs, hors-saison, avec les dates) écrits par le serveur dans le HTML : aucun décalage au
  démarrage. Avant le vendredi, il dit aussi que la semaine 10 s'arrête le jeudi soir (ni matchs du vendredi, ni
  demi-finales, ni finale). Pendant la semaine 1 : « Read how it works » ouvre l'article de News. Fermé : il ne revient
  plus (`gc-s28-intro-v1`, script de tête → `html.gc-s28-seen`) ; à la première visite, le bandeau d'accueil le remplace.
- **Article « New season »** (`actualites.nouvelle_saison`, News, à l'ouverture de la semaine 1 de chaque saison ;
  `kind` « newseason », filtre Front office) : saison 1 « Snapline goes monthly: Season 1 starts Friday 4 December » —
  le format (17 journées, 12 matchs par jour, vedettes de 21:00 et 02:00, 10 / 3 / 4 adversaires), les dates (repos,
  quarts, demi-finales, Grande Finale), la vie des effectifs (retraites, draft du dimanche, vote), les paris de saison,
  les vedettes de la journée 1 ; saisons suivantes : « Season N starts … » (« Season preview »). Visuel `calendar` : la
  frise des 28 jours (`s28CalHTML`).
- **Textes** : description du site (meta, Open Graph, JSON-LD), bandeau d'accueil, « What is Snapline? », page
  `/teams`, image de partage (`static/og.png`, `outils/site/faire_og.js`), vidéo de présentation : « a full season every
  28 days ».
- **Tests** : `test_saison28_serveur.NouvelleSaison`, `.Bandeau` ; `outils/site/test_saison28.js` (bandeau, frise,
  article, fermeture qui tient).
### 145. Saison de 28 jours, S-6b : History par saison (02/12/2026)

- **Une saison = 28 jours** (`moteur/histoire.py`, version `histoire-2`) : les semaines dont le week.json porte
  `season.number` sont regroupées en une seule saison (étiquette « S1 », `weeks` = leurs index) ; les semaines d'avant le
  04/12/2026 restent chacune une saison (« W9 »). Chaque saison, record d'une saison, ligne de carrière et titre porte
  `label` ; un record d'un match porte « S1 W2 ». Champion = vainqueur de la Grand Final (jour 24), saison terminée quand
  elle est jouée ; en cours : « X of 211 games played ». Playoffs d'une franchise = une participation par saison (quarts
  en saison de 28 jours, demi-finales avant).
- **La semaine 10 arrêtée** (`serveur._coupure`) : ses matchs programmés après l'ouverture de la semaine 1 (vendredi
  04/12) ne comptent pas, ni dans History ni sur `/weeks/10` et `/games` ; sa saison n'a pas de champion (« Stopped
  early · no playoffs: the league moved to 28-day seasons »).
- **Site** : History › Seasons (« S1 », « 28-day season »), Franchises (titres « S1 »), Records et carrières (`hLab`) ;
  sous-titre mis à jour. **Pages** : fiche franchise (« Season 1 » / « Week 9 », texte de l'historique), `/weeks/<n>`
  (« Week 1 of Season 1 », semaine 10 arrêtée), `/games` (« Season 1, week 1 »).
- Tests : `test_histoire.TestSaison28`, `test_saison28_serveur.Coupure`.


### 146. Saison de 28 jours, S-7a : l'état des joueurs d'une journée à l'autre (03/12/2026)

- **La brique** (`moteur/journees.py`, `journees-1`) : après chaque journée d'une semaine de saison de 28 jours, l'usage
  de chaque joueur est noté (équipe, snaps, part des snaps de son unité, énergie de fin de match, jours joués d'affilée,
  charge des 3 dernières journées) ; avant chaque journée, `energie_depart` et `forme_du_jour` répondent — neutres en
  S-7a (100 et 0). Interrupteurs éteints par défaut : `GC_S7_FATIGUE` (S-7b), `GC_S7_FORME` (S-7c).
- **Branchement** : `run_week28` (notebook 14.3) appelle `_s7_avant_journee` / `_s7_apres_journee` autour de chaque
  journée (saison régulière et playoffs) ; `moteur/rotations.py` lit `ENERGIE_DEPART` (None : 100 pour tous, le moteur
  de 7.3 à l'identique). L'état passe à la semaine suivante de la même saison (`week.json` › `day_state_next_week`) ;
  `day_state` résume (joueurs suivis, plus longue série, durée de chaque journée en secondes).
- **Contrôles** : la cellule 14.3 vérifie qu'un match est identique avec la brique éteinte ; la semaine du 11/12/2026
  calculée avec et sans S-7a donne les mêmes matchs. Tests : `moteur/tests/test_journees.py`. Cotes : figées
  (décision du 03/12).

### 147. Saison de 28 jours, S-7b : la fatigue d'une journée à l'autre (03/12/2026)

- **La règle** (`moteur/journees.py`, `journees-2`, interrupteur `GC_S7_FATIGUE`, éteint par défaut) : un joueur
  commence la journée avec une énergie de départ sous 100 :
  `100 − min(22, 0,05 × max(0, effort − 200) + min(6, max(0, jours d'affilée − 4)))`, où l'effort est la somme des
  snaps des 3 derniers jours × le coût du snap de son poste (`rotations.COUT` : QB 0,7 … DT 3,5). Les jours sans match
  vident la fenêtre (pause des jours 18-20 : tout le monde repart frais pour les quarts). Le reste suit par le moteur
  de 7.3, inchangé : notes selon l'énergie, rotation des DT / EDGE / RB, risque de blessure sous 70.
- **Cotes** : figées (décision du 03/12) ; `_s7_sans_fatigue` calcule les cotes des playoffs sans la fatigue.
  `week.json` › `day_state.start_energy` : par journée, `[jour, joueurs sous 100, moyenne, minimum]`.
- **Calibrage** (semaine du 11/12/2026, 84 matchs, avec et sans la fatigue ; la semaine 1 n'avait pas d'état, la
  fatigue démarre au 8e jour) :

  | | sans | avec |
  |---|---|---|
  | blessures par match | 0,36 | 0,37 |
  | victoires à domicile | 40,5 % | 42,9 % |
  | points par match | 52,0 | 53,6 |
  | p_home moyen des cotes | 0,486 | 0,486 |

  Énergie de départ au 7e jour de la semaine : DT 85,5 (8 au plancher 78), EDGE 88,0, OL 92-96, RB 93,7, QB 98,5.
  En fin de saison régulière (10 jours d'affilée et plus), l'usure de série ajoute jusqu'à 6 points : contrôlé sur
  une saison entière (S-7f, section 150).
- **Contrôles** : la cellule 14.3 vérifie, interrupteur allumé le temps du contrôle, qu'un DT chargé démarre sous 100,
  qu'un QB reste à 100 et que les cotes ne voient pas la fatigue. Tests : `moteur/tests/test_journees.py` (classe
  `Fatigue`).

### 148. Saison de 28 jours, S-7c : la forme au jour le jour (04/12/2026)

- **La règle** (`moteur/journees.py`, `journees-3`, interrupteur `GC_S7_FORME`, éteint par défaut) : la forme de la
  semaine (bloc E, ± 3 points) reste ; après chaque journée, une **forme du jour** s'y ajoute pour les journées
  suivantes : `0,6 × participation × performance` (en écarts-types dans son groupe, `developpement.performances` sur
  les 3 dernières journées, sans le bilan de l'équipe), bornée à ± 1 ; recentrée à zéro par groupe de la ligue (ce
  que gagne un joueur en forme, un autre le perd) ; moyenne d'une équipe à ± 0,1 (garde-fou de l'équilibre) ;
  × 0,6 par jour sans match (la pause avant les quarts l'efface presque). L'anti-inflation reste hebdomadaire.
- **Branchement** (notebook 14.3) : `_s7_poser_forme` met les notes du jour dans les rosters (notes d'unité
  recalculées, absents de la semaine toujours remplacés) avant chaque journée, et remet exactement celles de la semaine
  après ; `_s7_sans_fatigue` calcule les cotes des playoffs sans la forme du jour (cotes figées). L'état passe à la
  semaine suivante (`day_state_next_week` › `form`, `form_day`) ; `day_state.form_players` compte les joueurs concernés.
- **Calibrage** (semaine du 11/12/2026, 84 matchs, avec et sans la forme du jour) :

  | | sans | avec |
  |---|---|---|
  | blessures par match | 0,36 | 0,37 |
  | victoires à domicile | 40,5 % | 47,6 % |
  | points par match | 52,0 | 52,2 |
  | p_home moyen des cotes | 0,486 | 0,486 |

  Au 14e jour : 852 joueurs avec une forme du jour (moyenne 0,001), 248 à ± 0,5 ou plus ; les moyennes d'équipe
  touchent la borne de ± 0,1. Les victoires à domicile bougent dans le bruit d'une semaine (les cotes, elles, donnent
  48,6 %) : la forme du jour n'a aucun lien avec le terrain. Durée d'une journée inchangée (≈ 4 s).
- **Contrôles** : la cellule 14.3 vérifie que la forme du jour change les notes jouées, que les cotes ne la voient pas
  et que les notes de la semaine reviennent exactement. Tests : `moteur/tests/test_journees.py` (classe `Forme`).

### 149. Saison de 28 jours, S-7e : la fraîcheur et la forme du jour sur le site (05/12/2026)

- **Données** (notebook 14.3) : avec S-7b ou S-7c allumé, chaque journée laisse dans `week.json` › `day_state.days`
  l'état du coup d'envoi : `{day, energy: {id: énergie de départ < 100}, form: {id: forme du jour}}` (≈ 0,5 Mo par
  semaine). Rien tant que les deux interrupteurs sont éteints.
- **Serveur** : `Week.jours_reveles(t)` ; `public_state` › `day_state` ne transmet une journée qu'à son premier coup
  d'envoi (jamais avant) ; l'article « Freshness watch » (`actualites.fraicheur`) d'une journée : titulaires les plus
  usés (sous 85), équipes les plus fatiguées, joueurs en forme et hors de forme (± 0,3).
- **Site** : page d'équipe, tableau « Freshness & form » des titulaires (barre d'énergie verte ≥ 90, orange, rouge
  < 80 ; flèche de forme ▲ / ▼) ; fiche joueur, section « Today · Matchday N » ; News, l'article dans le filtre
  « Spreads & form » ; rapport de blessures, les blessés de la semaine classés par journée (« Hurt Matchday 12 (Tue) »).
- **Contrôles** : `moteur/tests/test_s7e.py` (journée révélée au coup d'envoi, rien sans S-7, l'article, les branchements
  du site) ; captures locales sur la semaine du 11/12 calculée avec la fatigue et la forme (journée 14), validées.

### 150. Saison de 28 jours, S-7f : une saison entière hors ligne (07/12/2026)

- **Le contrôle** : la fin de la saison 1 (semaines du 11/12, 18/12 et 25/12) et la semaine 1 de la saison 2 (01/01)
  calculées hors ligne deux fois, sans S-7 et avec la fatigue (S-7b) et la forme du jour (S-7c), à partir de la semaine
  du 04/12 (identique : sans état, la fatigue démarre au 8e jour). Trois défauts trouvés et corrigés, dont deux qui
  touchaient le site en ligne avec ou sans S-7.
- **Corrigé 1 — la limite par cellule** (`generer_semaine.py`, 3600 → 7200 s) : la cellule 15.1 de la semaine du 25/12
  (demi-finales, finale, hors-saison) prend 1 912 s ici ; sur les machines de GitHub (≈ 1,85 fois plus lentes : le calcul
  de la semaine du 04/12 y a pris 60 min), ≈ 60 min, au ras de l'ancienne limite. Un échec du calcul n'est pas relancé :
  la semaine du 25/12 (calcul du 23/12) n'aurait pas été produite. Les journées de playoffs coûtent cher (cotes au
  moment du match : 110 à 250 s par journée, contre ≈ 4 s pour une journée de saison régulière), avec ou sans S-7.
  La limite du job (150 min) reste le garde-fou.
- **Corrigé 2 — les noms des recrues** (`developpement.noms_pris`, notebook `_bn_noms_portes()`) : au hors-saison, une
  recrue du banc avait repris le nom d'un titulaire parti à la retraite ; au début de la semaine du 01/01/2027, le
  contrôle des rosters (12.2 vicies quinquies) s'arrêtait sur « remplaçants au nom d'un titulaire » (saison 2 jamais
  calculée, avec ou sans S-7). Une recrue ne prend plus jamais un nom déjà porté dans la ligue (joueurs remplacés et
  historique complet des semaines exportées).
- **Corrigé 3 — la fatigue après la pause** (`journees-4`) : la fenêtre de fatigue (3 jours) comptait les journées
  jouées, pas le calendrier ; un quart de finaliste du jour 22 repartait fatigué par ses matchs des jours 16-17
  (426 joueurs sous 100, plancher 78). Les jours sans match comptent maintenant à 0 : au jour 22, 2 joueurs sous 100
  (97) ; finale, minimum 90.
- **Équilibre** (jours 8 à 17 de la saison 1, 120 matchs, sans S-7 → avec) :

  | | sans | avec |
  |---|---|---|
  | blessures par match | 0,44 | 0,47 |
  | points par match | 51,8 | 53,4 |
  | victoires à domicile | 45 % | 46 % |
  | favori des cotes qui gagne | 70 % | 64 % |
  | écart-type des % de victoires (jour 17) | 0,179 | 0,165 |
  | plus longues séries (victoires / défaites) | 7 / 12 | 7 / 8 |

  Qualifiés : 7 sur 8 en commun (SPK sans, TDL avec). Les blessures montent en fin de saison régulière dans les deux
  calculs (0,48 et 0,50 aux jours 13-17) : pas un effet de la fatigue. Le favori gagne un peu moins souvent (cotes
  figées, sans la fatigue) : dans le bruit sur 120 matchs. Playoffs : 7 matchs, rien à en conclure.
- **Usure** : au jour 17, énergie de départ des titulaires 89,8 en moyenne, 89 sous 85, plancher 78 ; DT 83,3,
  EDGE 84,8, QB 95,2. Après la pause, tout le monde repart à 100 (forme du jour 0,07 en moyenne). Saison 2 : état vide
  au jour 1, au 7e jour 92,6 (DT 86,3), comme la saison 1. Blessures de la semaine 1 de la saison 2 : 0,43 par match.
- **Durée** (cellule 15.1 ici, avec S-7) : 18/12 1 660 s, 25/12 1 912 s, 01/01 1 494 s ; S-7 ajoute moins d'une
  seconde par journée. Avis : rien ne s'oppose à l'activation au début de la saison 2 (calcul du 30/12).
- **CI de la PR** : deux tests navigateur rouges, sans lien avec S-7. `test_noms.js` dépendait du jour (aucune semaine
  avec finale en cours à l'heure réelle : horloge fixée dans la semaine copiée). `test_commentaire_v02.js` a révélé
  une vraie course dans `CommentaryManager` : pendant les 80 ms avant une ligne de priorité 3, une ligne de priorité
  1 du match en cours pouvait passer et parler par-dessus ; l'antenne reste réservée pendant ce trou (le test
  provoque maintenant la course à coup sûr).
- **Tests** : `test_journees.Fatigue.test_playoffs_apres_la_pause`, `test_retraites.TestNomsPris`,
  `test_saison28_serveur.Generateur.test_limite_par_cellule`.

### 151. Saison de 28 jours, S-7 allumé pour la saison 2 (07/12/2026)

- **Décision** (Guillaume, 07/12) : la fatigue d'une journée à l'autre (S-7b) et la forme au jour le jour (S-7c)
  s'allument au début de la saison 2.
- **Comment** : un interrupteur `GC_S7_*` accepte maintenant une date `AAAA-MM-JJ` en plus de `on` / `off` : allumé
  pour les semaines qui commencent ce jour-là ou après (`GC_WEEK_START`, passé au notebook par `generer_semaine.py` ;
  sans lui, éteint). `semaine.yml`, étape « Calculer la semaine » : `GC_S7_FATIGUE` et `GC_S7_FORME` à `2027-01-01`.
  Les semaines du 11/12, 18/12 et 25/12 (saison 1) se calculent comme avant ; la semaine du 01/01/2027 (calcul du
  mercredi 30/12, secours le jeudi 31/12) est la première avec S-7 ; le site affiche alors la fraîcheur et la forme
  du jour (S-7e) au fil des journées.
- **Revenir en arrière** : remettre `off` dans `semaine.yml` (ou supprimer les deux lignes) avant le calcul.
- **Tests** : `test_journees.Fatigue.test_allume_a_partir_d_une_date`, `test_workflow_saison_2`.

### Annexe — `.github/workflows/semaine.yml`

```yaml
# Calcule la semaine suivante de NFL Sim GameCenter, gratuitement, sur les machines de GitHub.
# Samedi 3 h (heure de Bruxelles, ≈ 1 h UTC) ; dimanche même heure en secours si samedi a échoué.
# Le script ne fait rien si la semaine suivante existe déjà ou n'est pas encore à produire.
# La nouvelle semaine est ajoutée au dépôt → Railway remet le site à jour tout seul.
name: Semaine suivante

on:
  schedule:
    - cron: "5 1 * * 6"
    - cron: "5 1 * * 0"
  workflow_dispatch: {}

permissions:
  contents: write

concurrency:
  group: semaine
  cancel-in-progress: false

jobs:
  produire:
    runs-on: ubuntu-latest
    timeout-minutes: 150   # 08/11/2026 : causal léger (blocs 1 à 4) et traces des trajectoires, le calcul dépasse 70 min sur les machines de GitHub
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Installer le moteur
        run: |
          pip install -r requirements-semaine.txt
          python -m ipykernel install --user
      - name: Calculer la semaine (≈ 15-20 min si elle est à produire)
        run: python generer_semaine.py --suivante --data data --notebook NFL_Sim_GameCenter.ipynb
      - name: Ajouter la semaine au dépôt
        run: |
          git config user.name "gamecenter-bot"
          git config user.email "gamecenter-bot@users.noreply.github.com"
          git add data/weeks
          if git diff --cached --quiet; then
            echo "Aucune nouvelle semaine."
          else
            git commit -m "Nouvelle semaine $(ls data/weeks | tail -1)"
            git push origin HEAD
          fi
```

---

### 79. AdSense refusé (« contenu à faible valeur ») : accueil sans valeurs de maquette et pages des franchises (29/10/2026)
**Constat** : Google AdSense a refusé `snapline.live` (« annonces sur des pages sans contenu d'éditeur », « contenu à
faible valeur informative »). Le site est une seule page dessinée en JavaScript : le plan du site ne comptait que `/` et
`/legal`, le HTML de l'accueil environ 260 mots (dont 120 de texte : « What is Snapline? ») et des valeurs de maquette
visibles avant le chargement du script. **Demande de Guillaume (29/10)** : d'abord retirer ces valeurs, puis les pages
des franchises.
- **Accueil** (`gamecenter_source.html`) : plus de valeurs inventées dans le HTML d'origine — solde `$4,280.50` →
  `$0.00`, `+$482` → `+$0`, `87 Bets` → `0`, `54%` → `—`, compteurs Live / Upcoming / Results vides, surtitre « Sunday
  night slate · 11.8K watching » → « Every game played by the engine », « Season IV · Week 12 » → « This week », « 5
  boards » retiré ; avatar factice « O1 / Operator One » supprimé de l'en-tête ; « Sim engine V3 · 4 franchises »
  (resté de la semaine 1) → nombre réel de franchises ; « Reconnecting to the GameCenter server… » → « Reconnecting
  to Snapline… ». Le script remplace toujours ces valeurs dès le chargement (rien ne change à l'écran ensuite). Liens
  vers `/teams` dans « What is Snapline? » et le pied de page.
- **Pages des franchises** (`pages_franchises.py`, rendues par le serveur, lisibles sans JavaScript, style de `/legal`,
  clair / sombre) : **`/teams`** (les 24 franchises par conférence et division, « How the league works ») et
  **`/teams/<nom>`** (`/teams/cortex-foxes` ; `/teams/ctx` y renvoie, 301). Chaque page : texte écrit pour la
  franchise (devise, trois paragraphes, points forts et faibles — `TEXTES`, en anglais, ≥ 120 mots), identité,
  coordinateurs, notes des unités, titulaires (effectif du début de semaine), histoire de la franchise (semaines
  **terminées** seulement : saisons, bilan, playoffs, finales, titres) et ses Grand Finals, rivaux de division, lien
  vers le direct. ≈ 600 mots par page. Ajoutées au plan du site (27 adresses). Pas de publicité sur ces pages pour
  l'instant.
- **À faire par Guillaume** : attendre que Google ait exploré les nouvelles pages (Search Console → Sitemaps →
  renvoyer `/sitemap.xml`, puis *Inspection de l'URL* sur `/teams`) avant de redemander l'examen AdSense. Suite
  prévue : comptes rendus écrits des matchs, récapitulatifs de semaine, guides.
- **Tests** : `moteur/tests/test_franchises.py` (un texte par franchise, pages, échappement, routes, plan du site).
  Cellule 427 : rien à reporter (partie du site seulement).

### 80. Comptes rendus écrits des matchs (AdSense, suite — 29/10/2026)
**Demande de Guillaume (29/10)** : après les pages des franchises (section 79), un compte rendu écrit pour chaque match.
- **Pages** (`comptes_rendus.py`, rendues par le serveur, lisibles sans JavaScript, style de `/legal`) :
  **`/games/<id>`** (compte rendu d'un match), **`/weeks/<n>`** (résultats d'une semaine par tour, playoffs, résumé de
  la saison quand elle est terminée : champion, meilleur bilan, leaders) et **`/games`** (derniers matchs, toutes les
  semaines). **Matchs terminés seulement** : un match à venir ou en cours répond 404 et n'est pas dans le plan du site.
- **Le compte rendu** (≈ 640 à 1 000 mots, 860 en moyenne sur les 1 155 matchs du dépôt) : tableau de marque par quart ;
  récit en six paragraphes — scénario (match nul, dernière seconde, remontée, large victoire, bataille défensive,
  festival offensif, match serré ; surprise ou favori d'après les cotes d'avant-match), déroulé (premiers points,
  mi-temps, dernier quart), action décisive (la plus grande hausse de probabilité de victoire en faveur du gagnant,
  hors fin du temps), joueur du match et autres performances, plan de jeu des deux staffs (et ce qu'a fait le joueur
  ciblé), conséquences (bilans de la semaine, qualification, titre ; quatrièmes tentés ; blessures sérieuses) — puis
  résumé des points, statistiques d'équipe (yards, troisièmes et quatrièmes, pertes de balle, sacks, possession) et
  feuilles individuelles. Les actions sont racontées d'après leurs champs (passeur, porteur, gain), pas le texte du
  direct (parfois coupé). Les tournures varient d'un match à l'autre, fixées par l'identifiant du match.
- **Liens** : « Latest games » (6 derniers comptes rendus) sur chaque page de franchise ; « Results & recaps » dans le
  pied de page du site, des pages franchises et « What is Snapline? ». Plan du site : `/games`, `/weeks/<n>`, et
  chaque match terminé (≈ 1 100 adresses avec les semaines du dépôt). Comptes rendus gardés en mémoire (64).
- **Tests** : `moteur/tests/test_comptes_rendus.py` (tous les matchs d'une semaine : points du résumé = score final,
  texte propre ; finale ; rien avant la fin d'un match ; page de semaine et index ; lien depuis la franchise).

## Lancer en local

```bash
pip install -r requirements.txt -r requirements-semaine.txt
python3 assembler.py
uvicorn serveur:app --port 8000                       # http://localhost:8000
GC_DEMO_AT=auto uvicorn serveur:app --port 8000       # démo : l'horloge part du lundi 12:45 de la dernière semaine
```

Produire une semaine à la main : `python3 generer_semaine.py --lundi 2026-10-12` (reprend la semaine précédente
si elle est dans `data/weeks`), ou `--premiere` pour repartir des staffs de départ.

## Docker (autre hébergeur : VPS Hetzner, Fly.io…)

```bash
cd a_envoyer
docker build -t gamecenter .
docker run -d --restart unless-stopped -p 8000:8000 -v gamecenter-data:/data -e GC_ADMIN_KEY=… gamecenter
```

Tout hébergeur qui lance un conteneur Docker **avec un disque persistant monté sur `/data`** convient
(≈ 110 Mo de mémoire : l'image ne contient que le serveur, les semaines viennent du dépôt GitHub).
Sans GitHub Actions, il faut produire les semaines sur la machine (`pip install -r requirements-semaine.txt`,
`GC_AUTOGEN=1`, ≥ 4 Go de mémoire). Le HTTPS est fourni par l'hébergeur ou un proxy (Caddy, nginx).

## Ce qu'il fait

| | |
|---|---|
| **Direct** | Chaque match démarre à son heure (Bruxelles). Une action toutes les 6,5 s, envoyée **après** avoir été jouée. Le navigateur interroge `/api/delta` toutes les 3 s. |
| **Rien ne fuit** | Pas de résultat avant la fin d'un match, pas d'affiche des playoffs avant son heure, pas de classement final, de champion ni de stats avant qu'ils soient connus, pas de graines des matchs. |
| **Paris** | Pris par le serveur (`/api/bets`) : cote vérifiée (dernière action jouée ou avant-match), marché ouvert, solde. Réglés par le serveur avec les mêmes règles que le site. 1 000 $ par semaine, remis à zéro le lundi 00 h. |
| **Joueurs** | Pas de compte : au premier pari, le serveur donne une **clé de joueur** gardée dans le navigateur. Nom modifiable dans Settings. |
| **Classement** | Commun à tous les joueurs de la semaine (My bets → Leaderboard). |
| **Semaine suivante** | Calculée par GitHub Actions le samedi (`generer_semaine.py --suivante`). Sur un serveur avec ≥ 4 Go de mémoire, `GC_AUTOGEN=1` le fait dans le serveur à la place. |

## API

| Méthode | Chemin | Rôle |
|---|---|---|
| GET | `/` | la page, avec la semaine publique à l'instant présent |
| GET | `/api/delta?have=id:n,…` | état public + actions nouvelles |
| POST | `/api/players` | nouvelle clé de joueur `{token, name}` |
| POST | `/api/players/me` | changer de nom `{token, name}` |
| GET | `/api/me?token=` | paris de la semaine et solde (portefeuille reporté : `base`, `carry`, `refill`) |
| POST | `/api/wallet/refill` | `{token}` → recharge de 1 000 $ quand le solde est vide et aucun pari ouvert (section 102) |
| POST | `/api/bets` | `{token, picks:[{key, price_dec, line, stake, title, sub}]}` → acceptés / refusés (et pourquoi) |
| GET | `/api/leaderboard` | classement de la semaine |
| GET | `/api/backup?key=[&only=db]` | sauvegarde .zip (base + semaines, ou la base seule), si `GC_ADMIN_KEY` est définie |
| GET | `/api/chat?room=&after=&upto=&rev=` | chat : messages d'un salon (si `GC_CHAT` = `read` ou `on`, section 71) |
| POST | `/api/chat/status`, `/post`, `/delete`, `/report` | chat : état du joueur, écrire, effacer, signaler (section 71) |
| POST | `/api/admin/chat` | chat : modération avec `GC_ADMIN_KEY` (section 71) |
| GET | `/admin/chat` | chat : page de modération (si `GC_CHAT` = `read` ou `on`, section 72) |
| GET | `/teams`, `/teams/<nom>` | pages des franchises, lisibles sans JavaScript (section 79) |
| GET | `/games`, `/weeks/<n>`, `/games/<id>` | résultats et comptes rendus écrits des matchs terminés (section 80) |
| GET | `/api/fans?token=` | vote des supporters de ma franchise : question, mon vote, fermeture, résultat après le verrou, choix en vigueur (section 107) |
| POST | `/api/fans/vote` | `{token, choice}` → vote ou change son vote jusqu'au verrou du vendredi (comptes, franchise favorite) |
| GET | `/api/fans/results?team=&token=` | résultat de la dernière question fermée, une franchise ou toutes (après le verrou) ; `my_vote` avec `token` (section 111) |
| GET | `/api/admin/fans?week=` | export `GC_FANS` pour le calcul du samedi, avec le bloc `draft` (`GC_ADMIN_KEY` dans l'en-tête `X-Admin-Key` ou `?key=`, après le verrou ; sections 110 et 114) |
| GET | `/api/draft?token=` | draft de ma franchise : annonce, prospects à l'ouverture (vendredi 12:00), parts après le verrou, mes choix, la draft de la semaine d'avant (section 114) |
| POST | `/api/draft/vote` | `{token, id, choice}` → choisit (ou change) le prospect d'un départ, vendredi 12:00 → 23:30 |
| POST | `/api/draft/remind` | `{token, on}` → « Remind me when it opens » (Web Push à l'ouverture) |
| GET | `/api/health`, `/api/time`, `/api/docs` | état, heure du serveur, documentation |

## Variables

`GC_DATA` (données, défaut `./data`) · `GC_SITE` (source du site) · `GC_NOTEBOOK` (notebook) · `GC_AUTOGEN=1` ·
`GC_ADMIN_KEY` (sauvegardes) · `GC_DEMO_AT` (ISO ou `auto` : décale l'horloge, pour une démonstration) · `PORT` ·
`GC_MOTEUR_DIR` (dossier qui contient `moteur/`, mis par `generer_semaine.py`) · `GC_DECISIONS=0` (notebook : décisions
de passe du bloc A coupées, moteur V21 ; allumées par défaut) · `GC_BLOC_B=0` (intelligence du QB coupée : bloc A) ·
`GC_BLOC_C=0` (intelligence des receveurs et des défenseurs coupée : moteur V23) · `GC_BLOC_D=0` (plan de jeu et adaptation
en match du bloc D coupés : moteur V24) · `GC_BLOC_E=0` (progression des joueurs coupée : rosters de base chaque semaine,
moteur V25) · `GC_DOMAINE` (domaine du site, ex. `snapline.live` : l'adresse `*.up.railway.app` y est redirigée,
README section 39) · `GC_GOOGLE_VERIFY` (balise de vérification Google Search Console, facultative,
README section 46) · `GC_ADSENSE_CLIENT`, `GC_ADSENSE_SLOTS` (publicités) · `GC_CF_ANALYTICS` (jeton Cloudflare Web Analytics,
statistiques d'audience, README section 50) · `GC_HIST_DEPUIS` (première semaine comptée dans History, défaut 2,
README section 52) · `GC_EDITEUR`,
`GC_EDITEUR_ADRESSE`, `GC_CONTACT` (mentions légales de `/legal`), README section 47 · `GC_CHAT` (`off` par défaut, `read`, `on` : le chat,
section 71) · `GC_CHAT_DAYS` (conservation des messages du chat, défaut 30 jours) · `GC_MESURE=1` (liens
courts `/tt` `/ig` `/yt` `/r/…`, visites comptées, tableau de bord `/admin/stats`, section 77) · `GC_STATS_EXCLURE`
(pseudos exclus du tableau de bord) · `GC_INSIGHTS` (`off` : pas d'onglet Insights), `GC_TRACKING` (`off` : pas d'onglet Tracking, section 125), `GC_INSIGHTS_USERS` (pseudos qui
ont tout l'onglet), section 78 · `GC_VIDEO_ACCROCHE=0` (vidéos d'avant l'étape 9.2, section 80) · `GC_ACCUEIL=1` (bandeau des nouveaux venus et
CLS de l'accueil, section 81) · `GC_JEU_FLUIDE=0` (dessin des actions d'avant le 30/10/2026,
section 83) · `GC_SCHEDULE_PLUS=off` (Schedule sans filtre par franchise ni paris sous un match, section 84) ·
`GC_ACTIONS_LONGUES=0` (actions longues et retours d'interception d'avant le 30/10/2026, section 85) ·
`GC_SAME_GAME=off` (pas de combinés sur un même match) et `GC_PARI_RAPIDE=off` (pas de barre de pari sur le grand écran), section 86 · `GC_RIVALITES=off` (pas de rivalités ni de bilans, section 88) · `GC_EMPREINTE=off` (pas d'empreinte de jeu, section 89) · `GC_NETTETE=off` (règle de fluidité d'avant) et `GC_PAGE_LEGERE=off` (page d'avant), section 90 · `GC_PAGE_CACHE` (secondes pendant lesquelles la page d'accueil est gardée, 15 ; 0 : refaite à chaque visite) et `GC_PRECHAUFFAGE=off` (pas de préchauffage au démarrage), section 136 · `GC_WEEK_REVIEW=off` (pas d'émission du week-end, section 92) · `GC_COURSE_SPATIALE=0` (course après le contact d'avant le 06/11/2026, section 95) · `GC_RECEPTION_SPATIALE=0` (course après la réception d'avant, section 96) · `GC_COUVERTURE_SPATIALE=0` (séparation d'avant, section 97) · `GC_POCHE_SPATIALE=0` (temps avant la pression tiré, section 98) · `GC_WALLET_START` (première semaine du portefeuille reporté, défaut `2026-11-09`, section 102) · `GC_SUPPORTERS=0` (notebook : pas de leviers des supporters, ni `fans` ni `fan_vote`) et `GC_FANS` (fichier des choix des supporters de la semaine, facultatif), section 105 · `GC_FRONT_OFFICE=off` (serveur : routes du vote des supporters coupées, section 107) · `GC_DRAFT=0` (notebook : pas de draft des supporters, retraites et recrues d'aujourd'hui, section 113) · `GC_SITE_URL` et `GC_ADMIN_KEY` en secrets GitHub (calcul du samedi : récupération des votes des supporters, section 110).

## Test

`python3 -m unittest discover -s moteur/tests -t .` (≈ 1 min) — modules ENGINE INTELLIGENCE, pauses, alerte du calcul
de la semaine et **serveur** (`moteur/tests/test_serveur.py`, fastapi requis : sinon sautés). Le serveur tourne sur une copie
des données, horloge déplacée à des moments choisis de la semaine la plus récente : aucune fuite (actions à l'heure,
pauses comprises ; ni score ni action future dans `/api/delta`, `/api/feed`, la page), résultat = score du moteur,
playoffs et champion révélés au bon moment, paris (simple, combiné, refus, règlement, cash-out, historique, semaine
fermée), comptes (inscription, connexion, limite d'essais, paris d'invité repris, mot de passe, admin, équipe favorite),
classements semaine / saison, `GC_DEMO_AT`, semaines enchaînées (staffs de départ = staffs ajustés de la semaine d'avant).
Ils remplacent les tests hors dépôt `tserver.py`, `tavance.py`, `taccounts.py`, `tparis2.py`, `tsearch.py`, `tadjust.py`,
perdus (11/10/2026) ; la recherche du site est testée dans le navigateur (`outils/site/test_recherche.js`).

Tests navigateur (site, audio, recherche, pauses) : `bash outils/site/tests_navigateur.sh` (section 38).

## Limites (prototype)

Un seul processus ; SQLite ; pas de vrais comptes (effacer les données du site perd l'accès) ; pas de limite de
requêtes ; un pari en direct est pris au prix de la dernière action **jouée** (le bulletin propose alors la nouvelle cote).
