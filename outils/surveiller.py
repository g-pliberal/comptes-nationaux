#!/usr/bin/env python3
"""Cherche, chez chaque source, une version plus récente que sa copie archivée.

    python3 outils/surveiller.py [--rapport <fichier.md>] [--commandes] [--source <début d'identifiant>]…

Pour chaque adresse de la table des fichiers, compare ce que la source publie aujourd'hui à sa copie archivée la plus
récente. Pour un jeu de données d'un portail (data.ofgl.fr, data.economie.gouv.fr, data.drees), la date de
modification qu'annonce le portail est comparée à celle sous laquelle chaque copie a été archivée ou vérifiée, sans rien
télécharger ; une pièce jointe d'un jeu est à revoir si le jeu a été modifié depuis son téléchargement. Pour toute autre
adresse, le fichier est téléchargé de nouveau et son empreinte comparée à celle de la copie ; une réponse que le serveur
compose à chaque requête (séries SDMX, JSON-stat) est comparée sans l'heure qu'il y inscrit, une page HTML par son
texte, sans ses balises. Sont aussi signalés une
adresse qui n'existe plus, et, pour une série de jeux millésimés (« …-fichier-global-2025 »), un jeu d'un millésime
plus récent que ceux que la base a archivés.

Pour les rapports budgétaires et les certifications de la Cour des comptes, la veille vérifie aussi les adresses
annuelles selon les modèles récents du site. Une adresse qui change de forme, un nouveau tableau de l'Insee
ou un nouveau texte de loi peuvent échapper à la veille.

L'outil ne modifie rien. Avec --rapport, il écrit ce qui a changé dans le fichier, qu'il supprime s'il n'y a rien à
signaler. Avec --commandes, il écrit les commandes qui archivent les nouvelles versions : `archiver.py` inscrit une copie
nouvelle, ou, si le contenu reçu est celui d'une copie déjà archivée, inscrit dans la table des vérifications que cette
copie est encore à jour à la date qu'annonce la source.

Une source qui ne répond pas n'arrête pas la veille : elle est nommée, et comptée. Lancé par GitHub, l'outil lui dit
aussi combien de sources sont à revoir et combien n'ont pas répondu (`a_revoir` et `sans_reponse`, dans le fichier que
désigne GITHUB_OUTPUT).
"""

import argparse
import collections
import concurrent.futures
import datetime
import hashlib
import io
import json
import os
import pathlib
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import xml.etree.ElementTree as ET

from archiver import date_annoncee, telecharger
from commun import (BASE, RELEASES, decoder_html, feuilles_xlsx, lire, lire_sdmx, lire_xlsx, morceaux, ouvrir_copie,
                    texte_html)

# Une source indisponible sera revue la semaine suivante. Éviter qu'elle monopolise les six heures du traitement.
ESSAIS = 2
DELAI = 30  # secondes d'attente par opération réseau
PAUSE = 0.5  # secondes entre deux requêtes à un même serveur

# Libellés locaux pour le rapport, indépendants du texte reçu du serveur.
SERIES_ETAT = {"001717255": ("SGE", "Solde général d'exécution"),
               "001717256": ("DEP", "Dépenses, prélèvements sur recettes compris"),
               "001717257": ("REC", "Recettes avant prélèvements sur recettes"),
               "001717258": ("SCS", "Solde des comptes spéciaux")}
QUALITES_ETAT = {"DEF": "définitif", "PROV": "provisoire"}
PUBLICATIONS_COUR = {
    "rbde": ("le-budget-de-letat-en-{}-resultats-et-gestion", "Budget de l'État"),
    "certification": ("certification-des-comptes-de-letat-exercice-{}", "Certification des comptes de l'État"),
}

PORTAIL = re.compile(r"https://(data\.ofgl\.fr|data\.economie\.gouv\.fr|data\.drees\.solidarites-sante\.gouv\.fr)"
                     r"/api/(?:explore/v2\.1|v2)/catalog/datasets/([^/?]+)/(exports|attachments)/")
# Un jeu millésimé : « comptes-individuels-des-regions-fichier-global-2021-2024 », « …-2025 », et « …-20090 », que le
# portail nomme ainsi pour 2009.
MILLESIME = re.compile(r"(.+?)-((?:19|20)[0-9]{2})(?:-((?:19|20)[0-9]{2}))?0?")


def instant(texte):
    """La date que porte un texte, avec son fuseau (UTC à défaut) ; None s'il n'en porte pas."""
    try:
        date = datetime.datetime.fromisoformat(texte.replace("Z", "+00:00"))
    except ValueError:
        return None
    return date if date.tzinfo else date.replace(tzinfo=datetime.timezone.utc)


def dernieres_copies(fichiers):
    """Pour chaque adresse, sa copie archivée la plus récente."""
    copies = {}
    for f in fichiers:
        if f["url"] not in copies or f["telecharge_le"] > copies[f["url"]]["telecharge_le"]:
            copies[f["url"]] = f
    return copies


def date_connue(copie, verifications, jointe=False):
    """La date de la source sous laquelle une copie a été archivée, ou la plus récente sous laquelle elle a été
    vérifiée. Une pièce jointe ne porte pas la date de son jeu : la sienne est celle de son téléchargement."""
    dates = [copie["telecharge_le" if jointe else "mis_a_jour_source"]]
    dates += [v["mis_a_jour_source"] for v in verifications.get(copie["id"], [])]
    return max(filter(None, map(instant, dates)), default=None)


def options_archivage(copie):
    """Les options sous lesquelles la copie a été archivée : compressée, découpée, ou rangée dans une Release."""
    if copie["chemin"].endswith(".bz2"):
        return " --compresser"
    if copie["chemin"].startswith(RELEASES + "/"):
        return " --release"
    return " --decouper" if morceaux(BASE / copie["chemin"]) else ""


def fiche_du_jeu(serveur, jeu):
    return json.loads(telecharger(f"https://{serveur}/api/explore/v2.1/catalog/datasets/{jeu}", ESSAIS, DELAI)[0])


def jeux_de_la_serie(serveur, serie):
    """Les identifiants des jeux du portail dont le nom commence par celui de la série."""
    requete = urllib.parse.urlencode({"where": f'startswith(dataset_id, "{serie}-")', "select": "dataset_id",
                                      "limit": 100})
    reponse = json.loads(telecharger(f"https://{serveur}/api/explore/v2.1/catalog/datasets?{requete}", ESSAIS, DELAI)[0])
    return sorted(r["dataset_id"] for r in reponse["results"])


def panne(erreur):
    """(disparue, texte) : une adresse que le serveur dit ne plus connaître, ou une source qui n'a pas répondu."""
    if isinstance(erreur, urllib.error.HTTPError):
        return erreur.code in (404, 410), f"erreur HTTP {erreur.code}"
    return False, f"sans réponse ({type(erreur).__name__})"


def surveiller_portail(serveur, copies, verifications):
    """Les constats sur les jeux d'un portail : jeux modifiés, pièces jointes à revoir, nouveaux millésimes."""
    constats = collections.defaultdict(list)
    par_jeu = collections.defaultdict(list)
    for copie in copies:
        par_jeu[PORTAIL.match(copie["url"]).group(2)].append(copie)
    for jeu, du_jeu in sorted(par_jeu.items()):
        time.sleep(PAUSE)
        try:
            # Pour un export, la date qu'inscrit l'archivage ; pour une pièce jointe, la date de modification du jeu.
            exports = [c for c in du_jeu if PORTAIL.match(c["url"]).group(3) == "exports"]
            jointes = [c for c in du_jeu if c not in exports]
            fiche = fiche_du_jeu(serveur, jeu)
            annoncee = instant(date_annoncee(serveur, fiche)) if exports else None
            modifie = instant(fiche["metas"]["default"]["modified"]) if jointes else None
        except Exception as e:  # une source muette n'arrête pas la veille des autres
            disparue, texte = panne(e)
            constats["disparues" if disparue else "muettes"].append((du_jeu[0]["source_id"],
                                                                     f"https://{serveur}/explore/dataset/{jeu}/", texte))
            continue
        depassees, dates = [], []
        for copie in du_jeu:
            jointe = copie in jointes
            date = modifie if jointe else annoncee
            connue = date_connue(copie, verifications, jointe)
            if not date or not connue:
                constats["muettes"].append((copie["source_id"], copie["url"], "date de comparaison indisponible"))
            elif connue < date:
                depassees.append(copie)
                dates.append(date)
        if depassees:
            constats["jeux"].append({"source_id": depassees[0]["source_id"], "serveur": serveur, "jeu": jeu,
                                     "copies": depassees, "sur": len(du_jeu),
                                     "date": max(dates).isoformat()})
    series = collections.defaultdict(set)
    for jeu in par_jeu:
        if trouve := MILLESIME.fullmatch(jeu):
            series[trouve.group(1)].add(jeu)
    for serie, connus in sorted(series.items()):
        time.sleep(PAUSE)
        try:
            publies = jeux_de_la_serie(serveur, serie)
        except Exception as e:
            constats["muettes"].append((par_jeu[min(connus)][0]["source_id"],
                                        f"https://{serveur}/explore/?q={serie}", panne(e)[1]))
            continue
        millesime = lambda j: max(filter(None, MILLESIME.fullmatch(j).groups()[1:]))
        dernier = max(millesime(j) for j in connus)
        for jeu in publies:
            if jeu not in connus and MILLESIME.fullmatch(jeu) and millesime(jeu) > dernier:
                constats["millesimes"].append((par_jeu[min(connus)][0]["source_id"], serveur, jeu))
    return constats


def contenu_utile(chemin, contenu):
    """Ce qui compte dans une réponse qu'un serveur compose à chaque requête : les séries SDMX de l'Insee sans leur
    en-tête, qui porte l'heure de la requête ; un jeu JSON-stat d'Eurostat sans sa date de mise à jour, qui change
    chaque fois que le jeu entier est recalculé, même si les chiffres demandés ne changent pas ; le texte d'une page
    HTML, sans ses balises, qu'un site change en changeant d'habillage."""
    if chemin.endswith(".html"):
        try:
            return texte_html(decoder_html(contenu)).encode()
        except (UnicodeDecodeError, LookupError):
            return contenu
    if chemin.endswith(".xml"):
        return re.sub(rb"<message:Header>.*?</message:Header>", b"", contenu, flags=re.S)
    if chemin.endswith(".json"):
        try:
            jeu = json.loads(contenu)
        except ValueError:
            return contenu
        if isinstance(jeu, dict):
            return json.dumps({c: jeu[c] for c in ("id", "size", "dimension", "value", "status") if c in jeu},
                              sort_keys=True).encode()
    return contenu


def variation_insee(chemin, archive, recu):
    """Compter les valeurs par adresse, sans conclure qu'une cellule déplacée est une révision du chiffre."""
    def valeurs(contenu):
        fichier = io.BytesIO(contenu)
        if chemin.endswith(".xml"):
            return {(serie, periode): float(obs["OBS_VALUE"])
                    for serie, (_, observations) in lire_sdmx(fichier).items()
                    for periode, obs in observations.items() if obs.get("OBS_VALUE")}
        return {(feuille, case): v for feuille in feuilles_xlsx(fichier)
                for case, v in lire_xlsx(fichier, feuille)[1].items() if isinstance(v, float)}

    avant, apres = valeurs(archive), valeurs(recu)
    if not avant or not apres:
        raise ValueError("aucune valeur numérique")
    return (len(apres.keys() - avant.keys()), len(avant.keys() - apres.keys()),
            sum(avant[c] != apres[c] for c in avant.keys() & apres.keys()))


def cumuls_etat(contenu):
    """Les quatre séries mensuelles COMPTES-ETAT. Vérifier aussi la structure avant de conclure à un retrait."""
    racine = ET.fromstring(contenu)
    if racine.tag.split("}")[-1] != "StructureSpecificData" or len(racine.findall("{*}DataSet")) != 1:
        raise ValueError("format SDMX inattendu")
    series = {}
    for serie in racine.find("{*}DataSet"):
        code = serie.get("IDBANK")
        if serie.tag.split("}")[-1] != "Series" or code not in SERIES_ETAT or code in series or not len(serie):
            raise ValueError("série inattendue, répétée ou vide")
        attendus = {"INDICATEUR": SERIES_ETAT[code][0], "FREQ": "M", "NATURE": "CUMUL_DEBUT_ANNEE",
                    "UNIT_MEASURE": "EUROS", "UNIT_MULT": "6", "DECIMALS": "0", "REF_AREA": "FE", "CORRECTION": "BRUT"}
        if any(serie.get(cle) != valeur for cle, valeur in attendus.items()) or not instant(serie.get("LAST_UPDATE", "")):
            raise ValueError("caractéristiques de la série incompatibles")
        series[code] = {}
        for obs in serie:
            mois, valeur = obs.get("TIME_PERIOD", ""), obs.get("OBS_VALUE", "")
            qualite, statut = obs.get("OBS_QUAL"), obs.get("OBS_STATUS", "")
            if (obs.tag.split("}")[-1] != "Obs" or not re.fullmatch(r"[1-9][0-9]{3}-(?:0[1-9]|1[0-2])", mois)
                    or mois in series[code] or qualite not in QUALITES_ETAT or not re.fullmatch("[A-Z]", statut)):
                raise ValueError("observation mensuelle invalide ou répétée")
            # La série est publiée au million entier. Refuser les valeurs absentes, non finies ou fractionnaires.
            if not re.fullmatch(r"[+-]?[0-9]+(?:\.0+)?", valeur):
                raise ValueError("montant invalide")
            series[code][mois] = (int(valeur.split(".")[0]), QUALITES_ETAT[qualite], statut)
    if series.keys() != SERIES_ETAT.keys():
        raise ValueError("série manquante")
    return series


def variation_etat(archive, recu):
    """Compter par série les mois ajoutés ou retirés, puis les révisions sur les seuls mois communs."""
    avant, apres = cumuls_etat(archive), cumuls_etat(recu)
    bilan, decembres = {}, []
    for code in SERIES_ETAT:
        a, b = avant[code], apres[code]
        ajouts, retraits = b.keys() - a.keys(), a.keys() - b.keys()
        communs = a.keys() & b.keys()
        revisions = {m for m in communs if a[m][0] != b[m][0]}
        statuts = {m for m in communs if a[m][1:] != b[m][1:]}
        bilan[code] = (ajouts, retraits, revisions, statuts)
        for mois in ajouts | retraits | revisions | statuts:
            if mois.endswith("-12"):
                decembres.append((mois[:4], code, a.get(mois), b.get(mois)))
    totaux = tuple(sum(len(postes[i]) for postes in bilan.values()) for i in range(3))
    return totaux, (bilan, sorted(decembres))


def nouvelles_publications_cour(copies, constats, annee):
    """Chercher les éditions suivantes jusqu'au dernier exercice clos, sans confondre une erreur HTTP et un rapport."""
    for collection, (modele, libelle) in PUBLICATIONS_COUR.items():
        prefixe = f"ccomptes.{collection}-"
        exercices = [int(c["source_id"][-4:]) for c in copies
                     if re.fullmatch(re.escape(prefixe) + r"[0-9]{4}", c["source_id"])]
        if not exercices:
            continue
        for exercice in range(max(exercices) + 1, annee):
            url = "https://www.ccomptes.fr/fr/publications/" + modele.format(exercice)
            source = prefixe + str(exercice)
            time.sleep(PAUSE)
            try:
                contenu, _ = telecharger(url, ESSAIS, DELAI)
                page = decoder_html(contenu)
                titres = re.findall(r"<h1\b[^>]*>(.*?)</h1\s*>", page, flags=re.I | re.S)
                titre = unicodedata.normalize("NFKD", texte_html(" ".join(titres)).lower())
                mots = re.findall("[a-z0-9]+", "".join(c for c in titre if not unicodedata.combining(c)))
                attendus = {"budget", "etat"} if collection == "rbde" else {"certification", "comptes", "etat"}
                pdf = r"""href\s*=\s*["'](?:https://www\.ccomptes\.fr)?/sites/default/files/[^"']+\.pdf(?:[?#][^"']*)?["']"""
                if not attendus.issubset(mots) or str(exercice) not in mots or not re.search(pdf, page, re.I):
                    constats["muettes"].append((source, url, "page sans titre ou rapport PDF vérifiable"))
                    continue
                constats["publications"].append((libelle, exercice, url))
            except Exception as e:
                absente, motif = panne(e)
                if not absente:  # Une adresse future sans page ne correspond pas à une archive disparue.
                    constats["muettes"].append((source, url, motif))


def surveiller_fichiers(copies):
    """Les constats sur les fichiers d'un serveur : contenu changé, adresse disparue."""
    constats = collections.defaultdict(list)
    for copie in copies:
        time.sleep(PAUSE)
        try:
            contenu, _ = telecharger(copie["url"], ESSAIS, DELAI)
        except Exception as e:
            disparue, texte = panne(e)
            constats["disparues" if disparue else "muettes"].append((copie["source_id"], copie["url"], texte))
            continue
        empreinte = hashlib.sha256(contenu).hexdigest()
        if empreinte == copie["sha256"]:
            continue
        with ouvrir_copie(BASE / copie["chemin"]) as f:
            archive = f.read()
        if contenu_utile(copie["chemin"], contenu) != contenu_utile(copie["chemin"], archive):
            if copie["chemin"].endswith(".pdf") and not contenu.lstrip().startswith(b"%PDF-"):
                constats["muettes"].append((copie["source_id"], copie["url"], "réponse différente d'un PDF"))
                continue
            changement = {"copie": copie, "sha256": empreinte, "octets": len(contenu)}
            budget_etat = copie["source_id"] == "insee.bdm-comptes-etat"
            if budget_etat or (copie["source_id"].startswith("insee.") and copie["chemin"].endswith((".xml", ".xlsx"))):
                try:
                    if budget_etat:
                        changement["variation"], changement["budget_etat"] = variation_etat(archive, contenu)
                    else:
                        changement["variation"] = variation_insee(copie["chemin"], archive, contenu)
                except Exception as e:
                    # Une page d'erreur renvoyée avec le statut 200 ne doit pas être proposée à l'archivage.
                    constats["muettes"].append((copie["source_id"], copie["url"],
                                                f"contenu non vérifiable ({type(e).__name__})"))
                    continue
            constats["fichiers"].append(changement)
    nouvelles_publications_cour(copies, constats, datetime.date.today().year)
    return constats


def surveiller(copies, verifications):
    """Les constats sur toutes les copies, un serveur après l'autre dans chaque fil, les serveurs en même temps."""
    par_serveur = collections.defaultdict(list)
    for copie in copies:
        portail = PORTAIL.match(copie["url"])
        par_serveur[(portail.group(1), True) if portail else (urllib.parse.urlsplit(copie["url"]).netloc, False)] \
            .append(copie)
    constats = collections.defaultdict(list)
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(par_serveur) or 1) as fils:
        taches = [fils.submit(surveiller_portail, serveur, du_serveur, verifications) if portail
                  else fils.submit(surveiller_fichiers, du_serveur)
                  for (serveur, portail), du_serveur in sorted(par_serveur.items())]
        for tache in taches:
            for nature, trouves in tache.result().items():
                constats[nature] += trouves
    return constats


def court(url, largeur=110):
    return url if len(url) <= largeur else url[:largeur - 1] + "…"


def rapport_etat(bilan, decembres):
    """Les mois concernés et les montants comparables aux comptes annuels, sans reprendre les textes du fichier."""
    def mois(periodes):
        if len(periodes) > 3:
            return f"{len(periodes)} (entre {min(periodes)} et {max(periodes)})"
        return ", ".join(sorted(periodes)) or "—"

    def observation(obs):
        if obs is None:
            return "—"
        montant, qualite, statut = obs
        nombre = format(montant, ",").replace(",", " ").replace("-", "−")
        return f"{nombre} ({qualite}, {statut})"

    lignes = ["### Budget de l'État — cumuls mensuels de l'Insee", "",
              "Les révisions de montant et les changements de statut portent sur les mois communs aux deux versions.", "",
              "| Série | Mois ajoutés | Mois retirés | Montants révisés | Statuts modifiés |", "|---|---|---|---|---|"]
    for code, postes in bilan.items():
        lignes.append(f"| `{code}` {SERIES_ETAT[code][1]} | " + " | ".join(map(mois, postes)) + " |")
    lignes.append("")
    if decembres:
        lignes += ["**Cumuls de janvier à décembre modifiés**, en millions d'euros. Le statut indique la qualité "
                   "de l'observation et son code SDMX. Un tiret indique un mois absent.", "",
                   "| Année | Série | Copie archivée | Fichier reçu |", "|---|---|---:|---:|"]
        lignes += [f"| {annee} | {SERIES_ETAT[code][1]} | {observation(a)} | {observation(b)} |"
                   for annee, code, a, b in decembres]
        lignes.append("")
    else:
        lignes += ["Les cumuls de décembre et leurs statuts sont inchangés.", ""]
    return lignes


def rapport(constats, nombre):
    """Le rapport de ce qui a changé, en Markdown ; rien s'il n'y a rien à signaler."""
    if not any(constats[n] for n in ("jeux", "fichiers", "millesimes", "publications", "disparues", "muettes")):
        return ""
    lignes = ["# Sources à revoir", "",
              f"La veille porte sur {nombre} adresses archivées. Les copies existantes restent intactes. "
              "On ajoute une nouvelle version en l'archivant puis en l'important.", ""]
    if constats["muettes"]:
        lignes += [f"**Vérification incomplète.** {len(constats['muettes'])} contrôle(s) sans résultat. "
                   "Les sources concernées restent à vérifier.", ""]
    if constats["publications"]:
        lignes += ["## Nouvelles publications de la Cour des comptes", "",
                   "La page de l'exercice et un lien PDF ont été repérés. Il reste à vérifier le rapport, "
                   "son périmètre et ses colonnes d'exécution avant de l'intégrer.", ""]
        lignes += [f"- [{titre} pour {a}]({url})" for titre, a, url in sorted(constats["publications"])]
        lignes.append("")
    if constats["jeux"]:
        lignes += ["## Jeux de données modifiés sur leur portail", "",
                   "Le portail annonce une date de modification plus récente que celle des copies archivées. Un jeu peut "
                   "avoir changé sans que chacun de ses exports ait changé : en archivant de nouveau, un export identique "
                   "à sa copie est seulement inscrit comme vérifié.", "",
                   "| Source | Jeu | Copies à revoir | Modifié le |", "|---|---|---|---|"]
        lignes += [f"| `{j['source_id']}` | [{j['jeu']}](https://{j['serveur']}/explore/dataset/{j['jeu']}/) | "
                   f"{len(j['copies'])} sur {j['sur']} | {j['date'][:10]} |"
                   for j in sorted(constats["jeux"], key=lambda j: (j["source_id"], j["jeu"]))]
        lignes.append("")
    if constats["fichiers"]:
        lignes += ["## Fichiers dont le contenu a changé", "",
                   "Le fichier reçu diffère de sa copie. Cela peut aussi venir d'un changement de présentation.", "",
                   "| Source | Adresse | Copie archivée | Octets archivés | Octets reçus |", "|---|---|---|---|---|"]
        lignes += [f"| `{f['copie']['source_id']}` | {court(f['copie']['url'])} | `{f['copie']['id']}` | "
                   f"{f['copie']['octets']} | {f['octets']} |"
                   for f in sorted(constats["fichiers"], key=lambda f: f["copie"]["id"])]
        lignes.append("")
        chiffres = sorted((f["copie"]["id"], *f["variation"]) for f in constats["fichiers"] if "variation" in f)
        if chiffres:
            lignes += ["### Valeurs numériques des fichiers de l'Insee", "",
                       "La veille compare les nombres par feuille et cellule des classeurs ou par série et période "
                       "des fichiers SDMX. Un changement de disposition peut déplacer des valeurs. "
                       "Ces décomptes portent sur le fichier entier, y compris les valeurs hors du périmètre de la base.",
                       "", "| Copie archivée | Ajouts | Retraits | Valeurs différentes au même endroit |",
                       "|---|---:|---:|---:|"]
            lignes += [f"| `{c}` | {a} | {r} | {m} |" for c, a, r, m in chiffres]
            lignes.append("")
        for fichier in constats["fichiers"]:
            if "budget_etat" in fichier:
                lignes += rapport_etat(*fichier["budget_etat"])
    if constats["millesimes"]:
        lignes += ["## Nouveaux millésimes", "",
                   "Un jeu d'un millésime plus récent que ceux que la base a archivés dans la même série.", "",
                   "| Source | Jeu |", "|---|---|"]
        lignes += [f"| `{s}` | [{j}](https://{serveur}/explore/dataset/{j}/) |"
                   for s, serveur, j in sorted(constats["millesimes"])]
        lignes.append("")
    if constats["disparues"]:
        lignes += ["## Adresses qui n'existent plus", "",
                   "La source ne publie plus rien à cette adresse : la copie archivée reste la preuve du chiffre, et la "
                   "nouvelle adresse est à chercher.", "", "| Source | Adresse | Réponse |", "|---|---|---|"]
        lignes += [f"| `{s}` | {court(u)} | {t} |" for s, u, t in sorted(constats["disparues"])]
        lignes.append("")
    if constats["muettes"]:
        lignes += ["## Sources non vérifiées", "", "| Source | Adresse | Motif |", "|---|---|---|"]
        lignes += [f"| `{s}` | {court(u)} | {t} |" for s, u, t in sorted(constats["muettes"])]
        lignes.append("")
    if not (constats["jeux"] or constats["fichiers"]):
        return "\n".join(lignes)
    lignes += ["## Pour mettre la base à jour", "", "```sh",
               "python3 outils/surveiller.py --commandes > a_archiver.sh   # les commandes d'archivage",
               "sh a_archiver.sh                                           # archive ce qui a changé, vérifie le reste",
               "```", "",
               "Chaque nouvelle copie s'importe ensuite avec l'importateur de sa source (voir `base/README.md`), puis "
               "`python3 outils/valider.py` et `python3 outils/controler_coherence.py`."]
    return "\n".join(lignes) + "\n"


def commandes(constats):
    """Les commandes qui archivent ce qui a changé : une par source et par façon d'archiver, dans l'ordre des sources."""
    a_archiver = collections.defaultdict(list)
    for copie in [c for j in constats["jeux"] for c in j["copies"]] + [f["copie"] for f in constats["fichiers"]]:
        a_archiver[(copie["source_id"], options_archivage(copie))].append(copie["url"])
    return [f"python3 outils/archiver.py {source}{options} " + " ".join(f"'{u}'" for u in sorted(urls))
            for (source, options), urls in sorted(a_archiver.items())]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rapport", type=pathlib.Path, help="fichier où écrire ce qui a changé, supprimé s'il n'y a rien")
    parser.add_argument("--commandes", action="store_true", help="écrire les commandes d'archivage de ce qui a changé")
    parser.add_argument("--source", action="append", default=[], metavar="début",
                        help="ne surveiller que les sources dont l'identifiant commence ainsi (« ofgl. », « insee.t32 »)")
    args = parser.parse_args()

    copies = [c for c in dernieres_copies(lire("tables/fichiers.csv")).values()
              if not args.source or c["source_id"].startswith(tuple(args.source))]
    verifications = collections.defaultdict(list)
    for v in lire("tables/verifications.csv"):
        verifications[v["fichier_id"]].append(v)
    constats = surveiller(copies, verifications)

    texte = rapport(constats, len(copies))
    if args.rapport:
        if texte:
            args.rapport.write_text(texte, encoding="utf-8")
        else:
            args.rapport.unlink(missing_ok=True)
    if args.commandes:
        print("\n".join(commandes(constats)))
    journal = sys.stderr if args.commandes else sys.stdout
    for source, url, raison in sorted(constats["muettes"]):
        print(f"sans réponse : {source} {url} ({raison})", file=journal)
    print(f"{len(copies)} adresses suivies : {len(constats['jeux'])} jeux de données modifiés, "
          f"{len(constats['fichiers'])} fichiers changés, {len(constats['millesimes'])} nouveaux millésimes, "
          f"{len(constats['publications'])} nouvelles publications, "
          f"{len(constats['disparues'])} adresses disparues, {len(constats['muettes'])} contrôles sans résultat.",
          file=journal)
    if texte and not args.rapport and not args.commandes:
        print("\n" + texte, end="")
    if os.environ.get("GITHUB_OUTPUT"):
        a_revoir = sum(len(constats[n]) for n in ("jeux", "fichiers", "millesimes", "publications", "disparues"))
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"a_revoir={a_revoir}\nsans_reponse={len(constats['muettes'])}\n")


if __name__ == "__main__":
    main()
