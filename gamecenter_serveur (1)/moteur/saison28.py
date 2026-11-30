"""Une saison en 28 jours (programme/Saison_28_jours_plan.md, S-1) : le calendrier, sans base ni fichier.

Décisions de Guillaume (30/11/2026), d'après sa feuille « Snapline — programmation d'une saison en 1 mois » :
  - une saison = 28 jours, du vendredi au jeudi de la 4e semaine ; la suivante démarre le vendredi d'après ;
  - jours 1 à 17 : saison régulière, une journée = une ronde où les 24 équipes jouent (12 matchs) ;
    17 matchs par équipe : 10 dans sa division (2 fois chaque rival), 3 contre l'autre division de sa conférence,
    4 contre l'autre conférence (2 contre chacune de ses divisions) ; domicile / extérieur 8-9 pour tout le monde ;
  - heures de Bruxelles : 10 matchs de 11:00 à 20:00, puis 2 vedettes en direct, 21:00 et 02:00 la nuit suivante
    (20:00 à New York) ; le match de 02:00 appartient à la journée de la veille ;
  - jours 18 à 20 : pause ; 21-22 : quarts de finale ; 23 : demi-finales ; 24 : Grande Finale (21:00) ;
    25 à 28 : hors-saison (draft, retraites, bilan) ;
  - 8 qualifiés : les 4 champions de division (têtes de série 1 à 4, par bilan) et les 4 meilleurs bilans des autres
    (5 à 8) ; QF1 1-8 et QF4 4-5 (jour 21), QF2 2-7 et QF3 3-6 (jour 22), demi-finales QF1-QF4 et QF2-QF3, la meilleure
    tête de série reçoit ;
  - calcul une semaine à la fois (B) : la saison se découpe en 4 semaines de 7 jours, du vendredi au jeudi.

Tout est déterministe : même structure de ligue, même numéro de saison, même calendrier. Le numéro de saison fait tourner
les affiches entre conférences et entre divisions d'une saison à l'autre.
"""
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

VERSION = "saison28-1"
PREMIER_DEBUT = "2026-12-04"                                   # vendredi : jour 1 de la saison 1 (Guillaume, 30/11/2026)
TZ = ZoneInfo("Europe/Brussels")
JOURS = 28
JOURNEES = 17
SEMAINES = 4
HEURES = tuple(f"{h:02d}:00" for h in range(11, 21))          # 10 matchs simulés, un par heure
VEDETTES = ("21:00", "02:00")                                    # 02:00 : la nuit qui suit le jour de la journée
PAUSE = (18, 19, 20)
HORS_SAISON = (25, 26, 27, 28)
# Ordre des journées : les 7 journées hors division un jour sur deux du jour 2 au jour 14 ; la fin de saison régulière
# (jours 15 à 17) se joue en division, là où se jouent les titres.
JOURS_HORS_DIVISION = (2, 4, 6, 8, 10, 12, 14)
# Playoffs : (clé, jour, heure, tête de série à domicile, à l'extérieur | (match, match) dont les vainqueurs se rencontrent)
PLAYOFFS = (
    ("QF1", 21, "21:00", (1, 8)), ("QF4", 21, "02:00", (4, 5)),
    ("QF2", 22, "21:00", (2, 7)), ("QF3", 22, "02:00", (3, 6)),
    ("SF1", 23, "21:00", ("QF1", "QF4")), ("SF2", 23, "02:00", ("QF2", "QF3")),
    ("FINAL", 24, "21:00", ("SF1", "SF2")),
)
PHASE_PLAYOFF = {"QF": "quarterfinal", "SF": "semifinal", "FINAL": "ai_bowl"}


# ------------------------------------------------------------------ la structure de la ligue
def divisions(structure):
    """[(conférence, division, [équipes])] dans l'ordre de la structure {conférence: {division: [équipes]}}."""
    out = [(c, d, list(ts)) for c, ds in structure.items() for d, ts in ds.items()]
    if len(out) != 4 or any(len(ts) != 6 for _, _, ts in out) or len({c for c, _, _ in out}) != 2:
        raise ValueError("saison28 : 2 conférences de 2 divisions de 6 équipes attendues")
    return out


# ------------------------------------------------------------------ les rondes
def _tourner(seq, k):
    k %= len(seq)
    return seq[k:] + seq[:k]


def _round_robin(ts):
    """Les 5 rondes d'un tournoi à 6 (méthode du cercle) : [[(a, b), …] × 5], chaque paire une fois."""
    n = len(ts)
    fixe, roue = ts[0], ts[1:]
    out = []
    for r in range(n - 1):
        cercle = [fixe] + roue[r:] + roue[:r]
        out.append([(cercle[i], cercle[n - 1 - i]) for i in range(n // 2)])
    return out


def _circulant(a, b, decalage):
    """Une ronde entre deux divisions de 6 : a[i] contre b[(i + décalage) % 6]."""
    return [(a[i], b[(i + decalage) % 6]) for i in range(6)]


def _orienter(rondes_hors_div):
    """Domicile / extérieur des matchs hors division, pour que chaque équipe en reçoive 3 ou 4 (7 matchs) : orientation de
    départ alternée, puis on retourne un chemin d'une équipe qui reçoit trop vers une qui ne reçoit pas assez, jusqu'à
    l'équilibre (toujours possible : le graphe est 7-régulier)."""
    aretes = [list(m) for r in rondes_hors_div for m in r]
    for i, e in enumerate(aretes):
        if i % 2:
            e.reverse()
    for _ in range(1000):
        dom = {}
        for h, a in aretes:
            dom[h] = dom.get(h, 0) + 1
            dom.setdefault(a, 0)
        trop = sorted(t for t, n in dom.items() if n > 4)
        peu = sorted(t for t, n in dom.items() if n < 3)
        if not trop and not peu:
            break
        # un chemin dirigé domicile -> extérieur : on le retourne, le départ reçoit une fois de moins, l'arrivée une de plus
        if trop:
            departs, ok = trop[:1], (lambda t: dom[t] < 4)
        else:
            departs, ok = sorted(t for t, n in dom.items() if n == 4), (lambda t: dom[t] < 3)
        prec, file, fin = {x: None for x in departs}, list(departs), None
        while file and fin is None:
            x = file.pop(0)
            for i, (h, a) in enumerate(aretes):
                if h == x and a not in prec:
                    prec[a] = (x, i)
                    if ok(a):
                        fin = a
                        break
                    file.append(a)
        if fin is None:                              # ne devrait pas arriver ; on garde l'orientation telle quelle
            break
        x = fin
        while prec[x] is not None:
            y, i = prec[x]
            aretes[i].reverse()
            x = y
    k, out = 0, []
    for r in rondes_hors_div:
        out.append([tuple(aretes[k + j]) for j in range(len(r))])
        k += len(r)
    return out


def calendrier(structure, saison=1):
    """Les 17 journées de saison régulière : [{"journee": 1…17, "type": "division" | "conference" | "interconference",
    "matchs": [(domicile, extérieur) × 12]}]. Chaque journée, les 24 équipes jouent une fois."""
    (c1, _, a), (_, _, b), (c2, _, c), (_, _, d) = _ordre_conf(divisions(structure))
    s = int(saison) - 1
    divs = [_tourner(t, s) for t in (a, b, c, d)]
    # division : aller (5 rondes) puis retour, domicile inversé ; les 4 divisions jouent la même ronde le même jour
    aller = []
    for r in range(5):
        m = []
        for i, ts in enumerate(divs):
            for j, (x, y) in enumerate(_round_robin(ts)[r]):
                m.append((x, y) if (r + j + i) % 2 == 0 else (y, x))
        aller.append(m)
    retour = [[(y, x) for x, y in m] for m in aller]
    rondes_div = aller + retour
    # hors division : 3 rondes A-B / C-D, 4 rondes entre conférences (2 fois A-C / B-D, 2 fois A-D / B-C)
    A, B, C, D = divs
    o = s % 6
    hors = [_circulant(A, B, o + k) + _circulant(C, D, o + k) for k in range(3)]
    inter = [_circulant(A, C, o + k) + _circulant(B, D, o + k) for k in range(2)] + \
            [_circulant(A, D, o + 3 + k) + _circulant(B, C, o + 3 + k) for k in range(2)]
    if s % 2:                                        # d'une saison à l'autre, l'autre division croisée d'abord
        inter = inter[2:] + inter[:2]
    hors_div = _orienter(hors + inter)
    types_hors = ["conference"] * 3 + ["interconference"] * 4
    # entrelacer : conférence et interconférence alternées sur les jours pairs 2…14
    ordre_hors = [3, 0, 4, 1, 5, 2, 6]
    out, ih, idv = [], 0, 0
    for j in range(1, JOURNEES + 1):
        if j in JOURS_HORS_DIVISION:
            k = ordre_hors[ih]
            ih += 1
            out.append({"journee": j, "type": types_hors[k], "matchs": hors_div[k]})
        else:
            out.append({"journee": j, "type": "division", "matchs": rondes_div[idv]})
            idv += 1
    return out


def _ordre_conf(divs):
    """Les 4 divisions rangées conférence par conférence : [(c1, d, ts), (c1, d', ts), (c2, …), (c2, …)]."""
    confs = []
    for c, d, ts in divs:
        if c not in confs:
            confs.append(c)
    return [x for c in confs for x in divs if x[0] == c]


# ------------------------------------------------------------------ vedettes et heures
def vedettes(rondes):
    """Les 2 matchs vedettes de chaque journée : {journee: [indice, indice]} dans ses matchs. Chaque équipe en a 2 ou 3 sur
    la saison régulière ; on prend d'abord les équipes les moins montrées, puis un match de division, sans montrer une
    équipe deux jours de suite quand c'est possible."""
    vu, hier, out = {}, set(), {}
    for r in rondes:
        def score(i):
            h, a = r["matchs"][i]
            return (vu.get(h, 0) + vu.get(a, 0), (h in hier) + (a in hier), r["type"] != "division", i)
        choix = []
        for i in sorted(range(len(r["matchs"])), key=score):
            if len(choix) == 2:
                break
            choix.append(i)
        out[r["journee"]] = choix
        hier = set()
        for i in choix:
            for t in r["matchs"][i]:
                vu[t] = vu.get(t, 0) + 1
                hier.add(t)
    return out


def coup_envoi(debut, jour, heure):
    """Date et heure (Bruxelles) d'un match du jour `jour` (1 = le vendredi de début) ; 02:00 = la nuit suivante."""
    d = date.fromisoformat(str(debut)) + timedelta(days=jour - 1)
    h, m = map(int, heure.split(":"))
    if h < 6:                                        # 02:00 : après minuit, rattaché à la journée de la veille
        d += timedelta(days=1)
    return datetime.combine(d, time(h, m), tzinfo=TZ)


def matchs_saison_reguliere(structure, debut, saison=1):
    """Les 204 matchs : [{"journee", "jour", "kickoff" (ISO, Bruxelles), "home", "away", "type", "featured"}], dans
    l'ordre des coups d'envoi. Les 10 premiers de chaque journée de 11:00 à 20:00, les 2 vedettes à 21:00 et 02:00."""
    debut = date.fromisoformat(str(debut))
    if debut.weekday() != 4:
        raise ValueError("saison28 : une saison commence un vendredi")
    rondes = calendrier(structure, saison)
    ved = vedettes(rondes)
    out = []
    for r in rondes:
        j = r["journee"]
        idx_v = ved[j]
        autres = [i for i in range(len(r["matchs"])) if i not in idx_v]
        for k, i in enumerate(autres + idx_v):
            heure = HEURES[k] if k < len(HEURES) else VEDETTES[k - len(HEURES)]
            h, a = r["matchs"][i]
            out.append({"journee": j, "jour": j, "kickoff": coup_envoi(debut, j, heure).isoformat(), "home": h,
                        "away": a, "type": r["type"], "featured": i in idx_v})
    return out


# ------------------------------------------------------------------ semaines, phases
def phase_du_jour(jour):
    """regular · pause · quarterfinal · semifinal · ai_bowl · offseason."""
    if 1 <= jour <= JOURNEES:
        return "regular"
    if jour in PAUSE:
        return "pause"
    if jour in (21, 22):
        return "quarterfinal"
    if jour == 23:
        return "semifinal"
    if jour == 24:
        return "ai_bowl"
    if jour in HORS_SAISON:
        return "offseason"
    raise ValueError(jour)


def semaine_de_saison(jour):
    """La semaine (1 à 4) d'un jour (1 à 28)."""
    if not 1 <= jour <= JOURS:
        raise ValueError(jour)
    return (jour - 1) // 7 + 1


def jours_de_la_semaine(semaine):
    return list(range((semaine - 1) * 7 + 1, semaine * 7 + 1))


def debut_de_saison(d, premier_debut):
    """(numéro de saison, vendredi de début) de la saison qui contient la date d (saisons de 28 jours depuis
    premier_debut)."""
    d, p = date.fromisoformat(str(d)), date.fromisoformat(str(premier_debut))
    n = (d - p).days // JOURS
    return n + 1, p + timedelta(days=n * JOURS)


# ------------------------------------------------------------------ têtes de série et tableau
def tetes_de_serie(classement, structure):
    """Les 8 qualifiés dans l'ordre des têtes de série (1 à 8) à partir du classement général (`classement` : équipes, la
    meilleure d'abord) : les 4 champions de division (1 à 4, par leur rang), puis les 4 meilleurs des autres (5 à 8)."""
    rang = {t: i for i, t in enumerate(classement)}
    champions = sorted((min(ts, key=rang.__getitem__) for _, _, ts in divisions(structure)), key=rang.__getitem__)
    autres = [t for t in classement if t not in champions][:4]
    return champions + autres


def affiches_playoffs(seeds, vainqueurs=None):
    """Les matchs de playoffs connus : [{"key", "jour", "heure", "phase", "home", "away"}]. `seeds` : 8 équipes (tête de
    série 1 d'abord) ; `vainqueurs` : {clé: équipe} des matchs déjà joués. La meilleure tête de série reçoit."""
    vainqueurs = vainqueurs or {}
    rang = {t: i for i, t in enumerate(seeds)}
    out = []
    for cle, jour, heure, qui in PLAYOFFS:
        if isinstance(qui[0], int):
            x, y = seeds[qui[0] - 1], seeds[qui[1] - 1]
        else:
            x, y = vainqueurs.get(qui[0]), vainqueurs.get(qui[1])
            if x is None or y is None:
                continue
        h, a = (x, y) if rang[x] < rang[y] else (y, x)
        out.append({"key": cle, "jour": jour, "heure": heure, "phase": PHASE_PLAYOFF[cle.rstrip("1234")],
                    "home": h, "away": a})
    return out
