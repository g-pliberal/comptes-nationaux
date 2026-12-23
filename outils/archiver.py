#!/usr/bin/env python3
"""Télécharge des fichiers d'une source, en archive une copie dans base/archives/ et les inscrit
dans la table des fichiers avec leur empreinte.

    python3 outils/archiver.py <source_id> "<url>" ["<url>"…] [--compresser] [--decouper] [--release]
    python3 outils/archiver.py <source_id> "<url>" --depose <chemin>

Avec --depose, la copie n'est pas téléchargée : c'est un fichier qu'une personne a téléchargé à la main à l'adresse
donnée, sur un site qui refuse les robots (budget.gouv.fr), puis déposé dans le dépôt par un commit. Sa date de
téléchargement est celle de ce commit, que garde l'historique du dépôt.

Un fichier identique à une copie déjà archivée pour la même source n'est pas dupliqué : si la source annonce une
nouvelle date de mise à jour, la table des vérifications inscrit que la copie est encore à jour à cette date. Avec
--compresser, pour un gros fichier, la copie est enregistrée compressée (bzip2) : son empreinte et
sa taille restent celles du contenu reçu, que le contrôle retrouve en la décompressant. Avec --decouper, un
fichier trop gros pour le dépôt (GitHub refuse les fichiers de plus de 100 Mo) est enregistré en morceaux
(« .partie01 », « .partie02 »…), que la lecture recolle : son empreinte et sa taille restent celles du
contenu reçu. Avec --release, la copie, trop grosse même en morceaux (les balances comptables des communes), n'entre pas
dans le dépôt : elle est rangée dans la « Release » « archives » du dépôt GitHub, sous le chemin
« releases/archives/<source>_<date>-<empreinte>.<extension> » ; en attendant, elle est gardée dans base/releases/, que
le dépôt ignore. Le contrôle de la base, sur GitHub, la télécharge de nouveau à son adresse d'origine, vérifie qu'elle a
l'empreinte et la taille inscrites et la joint à la Release (outils/ranger.py). Une connexion
coupée avant la fin du téléchargement est réessayée ; une erreur renvoyée par le serveur ne l'est pas.
Pour un export de data.ofgl.fr, de data.economie.gouv.fr ou de data.drees, la date de modification du jeu de données
est lue avant son premier fichier et après chacun : si elle change, l'archivage s'arrête, et les fichiers déjà
inscrits gardent la date sous laquelle ils ont été téléchargés. La DREES ne change pas la date de modification de ses
jeux quand leurs données changent : pour data.drees, la date retenue est celle du dernier traitement des données.
Plusieurs archivages peuvent tourner en même temps : chacun inscrit ses copies dans la table des fichiers à son tour.
"""

import argparse
import bz2
import datetime
import fcntl
import gzip
import hashlib
import http.client
import json
import re
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from commun import (AGENT, ARCHIVES, BASE, RELEASES, TAILLE_MORCEAU, aujourdhui, champs, date_html, date_ods, date_pdf,
                    date_xls, date_xlsx, date_zip, decoder_html, ecrire, lire, lire_pdf, lire_sdmx, maintenant, texte_html,
                    texte_pdf)

ESSAIS = 80  # certains portails ne répondent qu'à une tentative de connexion sur plusieurs
# Serveurs qui ne proposent que des suites de chiffrement que Python écarte par défaut : la connexion les accepte pour
# eux seuls, et vérifie leur certificat comme celui des autres.
CHIFFREMENT_ANCIEN = {"www.securite-sociale.fr"}


def contexte(url):
    """Le contexte TLS de la connexion à une adresse : celui de Python, élargi pour les serveurs déclarés."""
    ctx = ssl.create_default_context()
    if urllib.parse.urlsplit(url).hostname in CHIFFREMENT_ANCIEN:
        ctx.set_ciphers("DEFAULT:@SECLEVEL=1")
    return ctx


def telecharger(url, essais=ESSAIS, delai=300):
    """(contenu, type de contenu). `delai` borne, en secondes, l'attente d'une connexion ou de la suite d'une réponse. Le
    transfert peut être compressé (gzip) : le contenu est celui qu'il porte."""
    for essai in range(1, essais + 1):
        try:
            requete = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(requete, timeout=delai, context=contexte(url)) as reponse:
                recu = reponse.read()
                attendu = reponse.headers.get("Content-Length")
                if attendu is not None and int(attendu) != len(recu):
                    raise http.client.IncompleteRead(recu, int(attendu) - len(recu))
                contenu = gzip.decompress(recu) if reponse.headers.get("Content-Encoding") == "gzip" else recu
                return contenu, reponse.headers.get_content_type()
        except urllib.error.HTTPError:
            raise
        except (urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError, EOFError,
                gzip.BadGzipFile) as e:
            if essai == essais:
                raise
            print(f"essai {essai} : connexion coupée ({type(e).__name__}) ; nouvel essai", file=sys.stderr)
            time.sleep(5)


def date_portail(url):
    """Pour un export de data.ofgl.fr ou de data.economie.gouv.fr, la date de modification du jeu de données
    qu'annonce le portail ; pour un export de data.drees, la date du dernier traitement de ses données."""
    jeu = re.match(r"(https://(data\.ofgl\.fr|data\.economie\.gouv\.fr|data\.drees\.solidarites-sante\.gouv\.fr)"
                   r"/api/explore/v2\.1/catalog/datasets/[^/]+)/exports/", url)
    if jeu is None:
        return ""
    return date_annoncee(jeu.group(2), json.loads(telecharger(jeu.group(1))[0]))


def date_annoncee(serveur, fiche):
    """La date de mise à jour d'un jeu de données d'après sa fiche sur le portail : sa date de modification, ou, pour
    data.drees, qui ne la change pas quand les données changent, la date du dernier traitement de ses données."""
    metas = fiche["metas"]["default"]
    return metas["data_processed"] if serveur.startswith("data.drees") else metas["modified"]


def date_piece_jointe(url):
    """Pour une pièce jointe d'un jeu de données d'un portail, la date de modification du jeu ; pour un fichier déposé
    sur data.gouv.fr, la date de son dépôt, que porte son adresse ; rien pour une autre adresse."""
    depot_ = re.match(r"https://static\.data\.gouv\.fr/resources/[^/]+/([0-9]{4})([0-9]{2})([0-9]{2})-([0-9]{2})([0-9]{2})"
                      r"([0-9]{2})/", url)
    if depot_:
        return "{}-{}-{}T{}:{}:{}".format(*depot_.groups())
    jeu = re.match(r"https://(data\.ofgl\.fr|data\.economie\.gouv\.fr|data\.drees\.solidarites-sante\.gouv\.fr)"
                   r"/api/(?:explore/v2\.1|v2)/catalog/datasets/([^/]+)/attachments/", url)
    if jeu is None:
        return ""
    fiche = json.loads(telecharger(f"https://{jeu.group(1)}/api/explore/v2.1/catalog/datasets/{jeu.group(2)}")[0])
    return fiche["metas"]["default"]["modified"]


# Type de contenu d'un fichier déposé à la main, d'après son extension.
TYPES_DEPOSES = {"pdf": "application/pdf", "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                 "ods": "application/vnd.oasis.opendocument.spreadsheet", "csv": "text/csv", "zip": "application/zip"}


def depot(chemin):
    """(contenu, type de contenu, heure du commit qui l'a déposé, en UTC) d'un fichier déposé à la main dans le dépôt."""
    extension = chemin.rsplit(".", 1)[-1].lower()
    if extension not in TYPES_DEPOSES:
        sys.exit(f"{chemin} : extension inconnue (attendu : {', '.join(TYPES_DEPOSES)})")
    if subprocess.run(["git", "status", "--porcelain", "--", chemin], capture_output=True, text=True,
                      check=True).stdout.strip():
        sys.exit(f"{chemin} : fichier modifié ou absent de l'historique ; il doit être tel que l'a déposé son commit")
    heures = subprocess.run(["git", "log", "--format=%aI", "--", chemin], capture_output=True, text=True,
                            check=True).stdout.split()
    ajouts = subprocess.run(["git", "log", "--diff-filter=A", "--format=%aI", "--", chemin], capture_output=True,
                            text=True, check=True).stdout.split()
    if len(heures) != 1 or ajouts != heures:
        sys.exit(f"{chemin} : {len(heures)} commits le touchent dans l'historique ; il en faut un, celui qui l'ajoute")
    heure = datetime.datetime.fromisoformat(heures[0]).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(chemin, "rb") as f:
        return f.read(), TYPES_DEPOSES[extension], heure


def archiver(source_id, url, contenu, type_contenu, mis_a_jour, compresser, decouper, annoncee="",
             telecharge_le=None, release=False):
    """Inscrit une copie dans la table des fichiers ; renvoie son identifiant. La table reste verrouillée de sa
    lecture à son écriture, pour qu'un autre archivage n'y efface pas cette inscription. `annoncee` est la date de
    mise à jour qu'annonce la source, sous laquelle une copie déjà archivée est inscrite comme vérifiée : à défaut,
    `mis_a_jour`."""
    with (BASE / "tables" / "fichiers.csv").open("a") as verrou:
        fcntl.flock(verrou, fcntl.LOCK_EX)
        return inscrire(source_id, url, contenu, type_contenu, mis_a_jour, compresser, decouper, annoncee or mis_a_jour,
                        telecharge_le, release)


def verifier(copie, mis_a_jour):
    """Inscrit dans la table des vérifications qu'une copie déjà archivée est encore le contenu que publie sa source, à
    la date de mise à jour que celle-ci annonce maintenant ; renvoie ce qu'il faut en dire. Rien à inscrire si la source
    n'annonce pas de date, ou pas d'autre que celles déjà connues de la copie."""
    verifications = lire("tables/verifications.csv")
    connues = {copie["mis_a_jour_source"]} | {v["mis_a_jour_source"] for v in verifications
                                              if v["fichier_id"] == copie["id"]}
    if not mis_a_jour or mis_a_jour in connues:
        return ""
    verifications.append({"fichier_id": copie["id"], "verifie_le": maintenant(), "mis_a_jour_source": mis_a_jour})
    ecrire("tables/verifications.csv", champs("verifications"), verifications,
           cle=lambda v: (v["fichier_id"], v["verifie_le"]))
    return f", vérifié à jour au {mis_a_jour}"


def date_texte_pdf(chemin):
    """La date que porte le texte d'un PDF (date_html) ; rien pour un PDF que le lecteur ne sait pas lire en entier (un
    long rapport, dont certaines pages ont des polices qu'il ne connaît pas)."""
    try:
        return date_html(" ".join(texte_pdf(m) for page in lire_pdf(chemin) for _, m in page))
    except ValueError:
        return ""


def inscrire(source_id, url, contenu, type_contenu, mis_a_jour, compresser, decouper, annoncee="", telecharge_le=None,
             release=False):
    sha256 = hashlib.sha256(contenu).hexdigest()
    fichiers = lire("tables/fichiers.csv")
    deja = next((f for f in fichiers if f["sha256"] == sha256 and f["source_id"] == source_id), None)
    if deja:
        return f"déjà archivé : {deja['id']}" + verifier(deja, annoncee)
    extension = ("json" if "json" in type_contenu else "xlsx" if "spreadsheetml" in type_contenu
                 else "ods" if "opendocument.spreadsheet" in type_contenu
                 else "xls" if type_contenu == "application/vnd.ms-excel"
                 else "csv" if "csv" in type_contenu else "html" if "html" in type_contenu
                 else "xml" if "xml" in type_contenu else "zip" if "zip" in type_contenu
                 else "pdf" if "pdf" in type_contenu else "rar" if "rar" in type_contenu else "bin")
    # Un serveur qui envoie un type générique (« application/octet-stream ») : l'extension est celle de l'adresse,
    # quand c'est l'une des précédentes.
    connue = re.search(r"[._](json|xlsx|xls|ods|csv|html|xml|zip|pdf|rar)$", url.split("?")[0])
    if extension == "bin" and type_contenu == "application/octet-stream" and connue:
        extension = connue.group(1)
    if compresser and extension != "csv":
        sys.exit("seul un fichier csv s'archive compressé")
    if sum((compresser, decouper, release)) > 1:
        sys.exit("une copie s'archive compressée, découpée ou rangée dans une Release, pas plusieurs à la fois")
    date = aujourdhui()
    chemin = f"archives/{source_id}/{date}-{sha256[:8]}.{extension}" + (".bz2" if compresser else "")
    if release:
        chemin = f"{RELEASES}/{ARCHIVES}/{source_id}_{date}-{sha256[:8]}.{extension}"
    (BASE / chemin).parent.mkdir(parents=True, exist_ok=True)
    if decouper and len(contenu) > TAILLE_MORCEAU:
        for k in range(0, len(contenu), TAILLE_MORCEAU):
            (BASE / f"{chemin}.partie{k // TAILLE_MORCEAU + 1:02d}").write_bytes(contenu[k:k + TAILLE_MORCEAU])
    else:
        (BASE / chemin).write_bytes(bz2.compress(contenu, 9) if compresser else contenu)
    # Date de mise à jour annoncée par la source : champ « updated » du JSON-stat d'Eurostat, date de
    # modification inscrite dans le classeur pour un fichier xlsx, date d'enregistrement, de transmission ou
    # d'adoption d'un texte publié par le Sénat ou par l'Assemblée nationale, dernière mise à jour des séries SDMX
    # de l'Insee, date de modification du jeu de données pour un export de data.ofgl.fr ou de data.economie.gouv.fr
    # (date du dernier traitement de ses données pour data.drees), date la plus récente des fichiers que porte une
    # archive zip, date de modification inscrite dans un classeur ods ; pour un PDF, la date que porte le texte d'un
    # document du Sénat ou de l'Assemblée nationale, comme pour leurs pages, à défaut sa date de modification ; pour une
    # pièce jointe d'un jeu de données d'un portail qui ne porte pas de date (un fichier csv), ou pour un classeur xls,
    # la date de modification du jeu ; pour un fichier csv déposé sur data.gouv.fr, la date de son dépôt ; pour un autre
    # classeur xls, la date de son dernier enregistrement qu'inscrivent ses propriétés.
    mis_a_jour = mis_a_jour or {"json": lambda: json.loads(contenu).get("updated", ""),
                                "xlsx": lambda: date_xlsx(BASE / chemin),
                                "html": lambda: date_html(texte_html(decoder_html(contenu))),
                                "xml": lambda: max(a.get("LAST_UPDATE", "") for a, _ in lire_sdmx(BASE / chemin).values()),
                                "zip": lambda: date_zip(contenu),
                                "pdf": lambda: date_texte_pdf(BASE / chemin) or date_pdf(contenu),
                                "ods": lambda: date_ods(BASE / chemin),
                                "xls": lambda: annoncee or date_xls(BASE / chemin)
                                }.get(extension, lambda: "")()
    mis_a_jour = mis_a_jour or annoncee
    identifiant = f"{source_id}@{date}-{sha256[:8]}"
    fichiers.append({"id": identifiant, "source_id": source_id, "url": url, "telecharge_le": telecharge_le or maintenant(),
                     "mis_a_jour_source": mis_a_jour, "sha256": sha256, "octets": len(contenu), "chemin": chemin})
    ecrire("tables/fichiers.csv", champs("fichiers"), fichiers)
    return identifiant


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source_id", help="identifiant de la source, déclaré dans tables/sources.csv")
    parser.add_argument("urls", nargs="+", metavar="url", help="requête exacte à archiver")
    parser.add_argument("--compresser", action="store_true", help="archiver les copies compressées (bzip2)")
    parser.add_argument("--decouper", action="store_true", help="archiver en morceaux une copie trop grosse pour le dépôt")
    parser.add_argument("--release", action="store_true", help="ranger la copie dans la Release « archives » du dépôt "
                                                                "GitHub, et non dans le dépôt lui-même")
    parser.add_argument("--depose", metavar="chemin", help="fichier téléchargé à la main à l'adresse donnée et déposé "
                                                          "dans le dépôt par un commit, à archiver tel quel")
    args = parser.parse_args()

    if args.source_id not in {s["id"] for s in lire("tables/sources.csv")}:
        sys.exit(f"source inconnue : {args.source_id} (la déclarer d'abord dans tables/sources.csv)")
    if args.depose:
        if len(args.urls) != 1:
            sys.exit("--depose : une seule adresse, celle d'où vient le fichier déposé")
        contenu, type_contenu, heure = depot(args.depose)
        print(archiver(args.source_id, args.urls[0], contenu, type_contenu, "", args.compresser, args.decouper,
                       telecharge_le=heure))
        return

    dates = {}  # jeu de données d'un portail → date de modification lue avant le premier de ses exports
    for url in args.urls:
        jeu = url.split("/exports/")[0] if "/exports/" in url else None  # la fiche d'un jeu n'est pas un export
        if jeu is not None and jeu not in dates:
            dates[jeu] = date_portail(url)
        contenu, type_contenu = telecharger(url)
        if jeu is not None and date_portail(url) != dates[jeu]:
            sys.exit(f"le jeu de données a été modifié pendant le téléchargement de {url} : recommencer")
        print(archiver(args.source_id, url, contenu, type_contenu, dates.get(jeu, ""), args.compresser, args.decouper,
                       date_piece_jointe(url), release=args.release), flush=True)


if __name__ == "__main__":
    main()
