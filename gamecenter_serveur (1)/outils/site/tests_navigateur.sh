#!/usr/bin/env bash
# Tests navigateur du site (Playwright, serveurs réels avec le crochet de test) — en local comme sur GitHub
# (workflow « Contrôle des PR », README section 38). Depuis « gamecenter_serveur (1) » :
#
#   bash outils/site/tests_navigateur.sh [--semaines N] [--groupe site|site-2|parite]
#
# Il faut Python avec fastapi / uvicorn (requirements.txt), Node avec Playwright (Chromium) et ffmpeg (sons de test).
# --semaines N : commentaire et parité audio ne rejouent que les N dernières semaines (défaut : toutes ; la parité
#                prend ≈ 6 min par semaine). --groupe : « site » (1re moitié des tests du site : dessin des actions,
#                jusqu'aux rivalités), « site-2 » (2e moitié : empreinte, mobile, émission, dimanche, chat, audio…),
#                « parite », ou « tous » (défaut). 12/11/2026 : le site en deux jobs parallèles sur GitHub (un seul
#                dépassait ses 60 minutes, ≈ 59 min sur main) ; chacun ≈ 22 min de tests.
# Le dépôt n'est pas modifié : chaque serveur tourne sur une copie de data/ (paris, comptes) dans un dossier temporaire.
#   8103 : sans sons enregistrés (parité avec l'ancien code) · 8104 : sons de test (--placeholder) · 8108 : sons du dépôt
# Tous les tests tournent, même après un échec ; le script échoue si l'un d'eux échoue.
set -uo pipefail
cd "$(dirname "$0")/../.." || exit 1
SEMAINES=0; GROUPE=tous
while [ $# -gt 0 ]; do
  case "$1" in
    --semaines) SEMAINES="${2:-0}"; shift 2;;
    --groupe) GROUPE="${2:-tous}"; shift 2;;
    *) echo "option inconnue : $1"; exit 2;;
  esac
done
SITE=0; PAR=0; S1=0; S2=0
case "$GROUPE" in tous) SITE=1; PAR=1; S1=1; S2=1;; site) SITE=1; S1=1;; site-2) SITE=1; S2=1;; parite) PAR=1;; *) echo "groupe inconnu : $GROUPE"; exit 2;; esac
TMP=$(mktemp -d)
PIDS=()
arreter() { for p in "${PIDS[@]}"; do kill "$p" 2>/dev/null; done; wait 2>/dev/null; rm -rf "$TMP"; }
trap arreter EXIT

if [ $SITE = 1 ]; then
  echo "== sons de test (bips, sans ElevenLabs)"
  python3 outils/audio/generer_audio.py --placeholder --audio-dir "$TMP/sons" > "$TMP/sons.log" 2>&1 \
    && python3 outils/audio/generer_audio.py --placeholder --cat stade --audio-dir "$TMP/sons" >> "$TMP/sons.log" 2>&1 \
    || { cat "$TMP/sons.log"; echo "échec : sons de test"; exit 1; }
fi
mkdir -p "$TMP/sans-sons"

serveur() {   # port, dossier audio (vide = celui du dépôt)
  cp -r data "$TMP/data$1"
  if [ -n "$2" ]; then
    GC_DATA="$TMP/data$1" GC_TEST_HOOK=1 GC_AUDIO_DIR="$2" python3 -m uvicorn serveur:app --port "$1" > "$TMP/serveur$1.log" 2>&1 &
  else
    GC_DATA="$TMP/data$1" GC_TEST_HOOK=1 python3 -m uvicorn serveur:app --port "$1" > "$TMP/serveur$1.log" 2>&1 &
  fi
  PIDS+=($!)
}
PORTS=()
if [ $PAR = 1 ]; then serveur 8103 "$TMP/sans-sons"; PORTS+=(8103); fi
if [ $SITE = 1 ]; then serveur 8104 "$TMP/sons"; serveur 8108 ""; PORTS+=(8104 8108); fi
for port in "${PORTS[@]}"; do
  for _ in $(seq 120); do curl -sf "http://localhost:$port/api/health" | grep -q '"ok":true' && break; sleep 1; done
  curl -sf "http://localhost:$port/api/health" | grep -q '"ok":true' || { cat "$TMP/serveur$port.log"; echo "échec : serveur $port"; exit 1; }
done

ECHECS=()
RESUME="| Test | Résultat | Durée |\n|---|---|---|\n"
lancer() {   # nom, commande…
  local nom=$1; shift
  echo; echo "== $nom"
  local t0=$SECONDS
  if "$@"; then local r="✅"; else local r="❌"; ECHECS+=("$nom"); fi
  echo "-- $nom : $r ($((SECONDS - t0)) s)"
  RESUME+="| $nom | $r | $((SECONDS - t0)) s |\n"
}
SEM=(); [ "$SEMAINES" != 0 ] && SEM=(--semaines "$SEMAINES")
if [ $S1 = 1 ]; then
  lancer "Audio : AudioEventMapper" node outils/audio/test_mapper_v01.js data/weeks
  lancer "Site : pauses de retransmission" node outils/site/test_pauses.js
  lancer "Site : fin de match dans le grand écran" node outils/site/test_fin_de_match.js
  lancer "Site : recherche" node outils/site/test_recherche.js data/weeks 8108
  lancer "Site : scores des matchs terminés" node outils/site/test_bandeau.js
  lancer "Site : résultats du jour en cours seulement (onglets des jours)" node outils/site/test_jour.js
  lancer "Site : transformations après un touchdown" node outils/site/test_transformation.js
  lancer "Site : coups d'envoi et retours" node outils/site/test_retours.js
  lancer "Site : punts et retours" node outils/site/test_punts.js
  lancer "Site : jeu de course dessiné (bloc F)" node outils/site/test_courses.js
  lancer "Site : course après le contact simulée par le moteur (play.geo.sim)" node outils/site/test_courses_simulees.js
  lancer "Site : course après la réception simulée par le moteur (play.geo.sim)" node outils/site/test_receptions_simulees.js
  lancer "Site : duels de couverture joués par le moteur (play.geo.cov)" node outils/site/test_couverture_simulee.js
  lancer "Site : dessin naturel des actions (passes, réception, interception, plaqueur, sauts)" node outils/site/test_actions.js
  lancer "Site : horloge continue, chrono des 40 s, temps morts" node outils/site/test_horloge.js
  lancer "Site : checks avant le snap (audible, motion, défense qui se décale)" node outils/site/test_audibles.js
  lancer "Site : la poche et la ligne offensive (fer à cheval, step up, sortie, sack)" node outils/site/test_poche.js
  lancer "Site : pénalités pendant l'action (drapeau, appel de l'arbitre, stats)" node outils/site/test_penalites.js
  lancer "Site : le banc, les packages et les rotations (bons joueurs, snaps, profondeur)" node outils/site/test_banc.js
  lancer "Site : les blessures (terrain, play-by-play, fiche, rapport, profondeur)" node outils/site/test_blessures.js
  lancer "Site : fumbles gardés par l.attaque" node outils/site/test_fumbles.js
  lancer "Site : appel de jeu qui apprend (KEY, BREAK, READ / BURNED)" node outils/site/test_scouting.js
  lancer "Site : mémoire d.une semaine à l.autre (SCOUTED, ON TAPE, Scouting report)" node outils/site/test_memoire.js
  lancer "Site : Bigger field en plein écran (ordinateur, téléphone)" node outils/site/test_plein_ecran.js
  lancer "Site : noms des joueurs sur le terrain" node outils/site/test_noms.js
  lancer "Site : Interface motion (actif par défaut, coupé dans Settings) ; visuels de match retirés" node outils/site/test_effets.js
  lancer "Site : histoire, records, carrières" node outils/site/test_histoire.js
  lancer "Site : classement des joueurs (Ranking)" node outils/site/test_classement.js
  lancer "Site : rappels avant le coup d.envoi" node outils/site/test_rappels.js
  lancer "Site : ligues privées" node outils/site/test_ligues.js
  lancer "Site : Front office, le vote des supporters (My team, Teams, Match centre)" node outils/site/test_front_office.js
  lancer "Site : Front office, la draft des supporters (My team › Draft, révélation, roster)" node outils/site/test_draft.js
  lancer "Site : Insights (semaine, face-à-face, récap du jour, cadenas) et retrait d.Exhibition" node outils/site/test_insights.js
  lancer "Site : calendrier filtré par franchise, paris sous un match" node outils/site/test_schedule.js
  lancer "Site : actions longues, retours d.interception et pick-six" node outils/site/test_actions_longues.js
  lancer "Site : Same Game Combo, même cote dans la page et sur le serveur" node outils/site/test_meme_match.js
  lancer "Site : Same Game Combo (Schedule, bulletin) et pari rapide sur le grand écran" node outils/site/test_pari_rapide.js
  lancer "Site : fin d.un match en direct sur le tableau (dernières actions, écran final)" node outils/site/test_fin_live.js
  lancer "Site : rivalités, bilans des confrontations et mémoire" node outils/site/test_rivalites.js
fi
if [ $S2 = 1 ]; then
  lancer "Site : saison de 28 jours (calendrier par journée, vedette, Playoff picture, paris de saison)" node outils/site/test_saison28.js
  # 19/11/2026 : les deux tests Tracking ici (le groupe « site » dépassait ses 60 min sur la PR #173)
  lancer "Site : Insights › Tracking (statistiques de suivi, stat du jour, cadenas)" node outils/site/test_tracking.js
  lancer "Site : Tracking dans les fiches (joueur, franchise, Head-to-head, Match centre)" node outils/site/test_tracking_fiches.js
  lancer "Site : Tracking, NGS-6 (cartes des passes et des courses, semaine par semaine, récompenses)" node outils/site/test_tracking_ngs6.js
  lancer "Site : créer un compte et choisir sa franchise (Sign up, Join Snapline)" node outils/site/test_compte.js
  lancer "Site : badges (vue Badges, badge mis en avant dans les classements, les ligues et le chat)" node outils/site/test_badges.js
  lancer "Site : empreinte de jeu (forme publique, chiffres Insights)" node outils/site/test_empreinte.js
  lancer "Site : netteté du terrain, page allégée, redémarrage signalé (iPhone / iPad)" node outils/site/test_mobile.js
  lancer "Site : « Week in review », l.émission du week-end" node outils/site/test_review.js
  lancer "Site : le dimanche (Sunday Classic, Road to the Final)" node outils/site/test_dimanche.js
  lancer "Site : chat, salon General (signaler, masquer, effacer, administration)" node outils/site/test_chat.js
  lancer "Site : chat d.un match (synchronisé à l.action, Bigger field) et bouclier anti-spoiler" node outils/site/test_chat_match.js
  lancer "Site : visibilité (référencement, partage)" node outils/site/test_visibilite.js
  lancer "Site : publicités, mentions, page légale" node outils/site/test_publicites.js
  lancer "Site : mesure de l'audience (liens courts, tableau de bord)" node outils/site/test_mesure.js
  lancer "Site : première visite (bandeau, Watch live now, CLS)" node outils/site/test_accueil.js
  lancer "Site : le terrain d.abord (ni solde ni ticket avant le premier pari, terrain dans le 1er écran)" node outils/site/test_terrain.js
  lancer "Site : la décision du coach IA sur le terrain, grand écran sur téléphone" node outils/site/test_decisions.js
  lancer "Notebook : Game Center (cellule 427)" node outils/site/test_cellule427.js
  lancer "Audio : musique" node outils/audio/test_musique_v04.js 8108
  lancer "Audio : commentaire enregistré" node outils/audio/test_commentaire_v02.js data/weeks 8104 "${SEM[@]}"
  lancer "Audio : foule et effets" node outils/audio/test_stade_v03.js data/weeks 8104
fi
if [ $PAR = 1 ]; then
  lancer "Audio : parité avec l'ancien code" node outils/audio/test_parite_v01.js data/weeks 8103 "${SEM[@]}"
fi

echo; printf "%b" "$RESUME"
if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then printf "### Tests navigateur (%s)\n\n%b" "$GROUPE" "$RESUME" >> "$GITHUB_STEP_SUMMARY"; fi
if [ ${#ECHECS[@]} -gt 0 ]; then echo "ÉCHEC : ${ECHECS[*]}"; exit 1; fi
echo "TOUS LES TESTS NAVIGATEUR PASSENT"
