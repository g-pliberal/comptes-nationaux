#!/usr/bin/env python3
"""Vérifie les nouvelles versions avant un envoi Git ou une publication de la base.

    python3 outils/controler_confidentialite.py --installer
    python3 outils/controler_confidentialite.py

La vérification porte sur les objets Git, y compris les versions intermédiaires. Les diagnostics
ne doivent jamais reproduire les identités, messages, chemins ou lignes détectés.
"""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata


# Dernier état de main déjà public lors de la mise en place du contrôle.
PUBLIC = "0cda1873a0840683f48edcc23221adae129533ee"
CROCHET = b'#!/bin/sh\nexec python3 -I -B outils/controler_confidentialite.py --pre-push\n'
# Les identifiants des copies ont la forme source@AAAA-MM-JJ-empreinte, parfois suivie d'une extension.
ADRESSE = re.compile(r"[\w.+%-]{1,64}@(?!\d{4}-\d{2}-\d{2}-[0-9a-f]{8}\.)(?:[\w-]+\.)+[a-z]{2,}\b", re.I)
MASQUEE = re.compile(r"(?:\d+\+)?([a-z0-9][a-z0-9-]*(?:\[bot\])?)@users\.noreply\.github\.com", re.I)
SERVICES = {("GitHub", "noreply@github.com"), ("Claude", "noreply@anthropic.com")}
SESSION = re.compile(r"claude\.ai/(?:code|chat|share)/|chatgpt\.com/(?:c|share)/|\bsession_[\w-]{15,}", re.I)
SECRET = re.compile(r"-----BEGIN (?:OPENSSH |RSA |EC |DSA |ENCRYPTED )?PRIVATE KEY-----"
                    r"|github_pat_[\w-]{40,}|gh[pours]_[a-zA-Z0-9]{30,}|sk-(?:proj-|ant-)[\w-]{24,}"
                    r"|[\?&](?:access_token|auth_token|api_key|password|token)=[\w%+/.-]{8,}", re.I)
FICHIER_PRIVE = re.compile(r"(?:^|/)(?:\.env(?:\..*)?|\.netrc|id_(?:rsa|ed25519)|[^/]+\.(?:key|p12|pfx))$", re.I)


def git(*arguments, facultatif=False):
    resultat = subprocess.run(["git", *arguments], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    if resultat.returncode and not facultatif:
        raise ValueError
    return resultat.stdout.decode("utf-8", "replace").rstrip("\n")


def installer():
    """Installer dans cette copie, sans remplacer de contrôle préexistant."""
    if git("config", "--get", "core.hooksPath", facultatif=True):
        sys.exit("Un répertoire de scripts Git personnalisé est déjà configuré.")
    chemin = Path(git("rev-parse", "--git-path", "hooks/pre-push"))
    chemin.parent.mkdir(parents=True, exist_ok=True)
    if chemin.is_symlink() or (chemin.exists() and chemin.read_bytes() != CROCHET):
        sys.exit("Un autre contrôle avant envoi est déjà installé. Il a été conservé.")
    if not chemin.exists():
        with chemin.open("xb") as fichier:
            fichier.write(CROCHET)
    chemin.chmod(0o700)
    print("Contrôle avant envoi activé pour cette copie du dépôt.")


def identite_valide(nom, adresse):
    if (nom, adresse) in SERVICES:
        return True
    compte = MASQUEE.fullmatch(adresse)
    return bool(compte and nom.casefold() == compte[1].casefold())


def noms_prives():
    """Rester local. Aucun nom de personne à enregistrer dans les fichiers du projet ou à transmettre à GitHub."""
    nom = git("config", "--global", "--get", "user.name", facultatif=True)
    mots = unicodedata.normalize("NFKC", nom).split()
    if len(mots) >= 2:
        return [re.compile(r"(?<![^\W_])" + re.escape(mot) + r"(?![^\W_])", re.I) for mot in mots if len(mot) >= 3]
    return []


def verifier_texte(texte, noms):
    texte = unicodedata.normalize("NFKC", texte)
    if any(nom.search(texte) for nom in noms):
        sys.exit("Confidentialité. Nom personnel détecté.")
    if SESSION.search(texte):
        sys.exit("Confidentialité. Référence à une conversation détectée.")
    if SECRET.search(texte):
        sys.exit("Confidentialité. Clé ou jeton potentiel détecté.")
    if "@" in texte:
        for adresse in ADRESSE.findall(texte):
            if not MASQUEE.fullmatch(adresse) and not any(adresse == a for _, a in SERVICES):
                sys.exit("Confidentialité. Adresse électronique non masquée détectée.")


def verifier_commit(revision, noms):
    donnees = git("show", "-s", "--no-show-signature", "--format=%an%x00%ae%x00%cn%x00%ce%x00%P%x00%B", revision)
    auteur, adresse, responsable, courriel, parents, message = donnees.split("\0", 5)
    if not identite_valide(auteur, adresse) or not identite_valide(responsable, courriel):
        sys.exit("Confidentialité. Vérifier le pseudonyme et l'adresse GitHub masquée des deux signatures Git.")
    for nom, mail in re.findall(r"^(?:Co-authored-by|Signed-off-by):\s*([^<>\n]+?)\s*<([^<>\n]+)>", message, re.I | re.M):
        if not identite_valide(nom, mail):
            sys.exit("Confidentialité. Vérifier les signatures supplémentaires du message Git.")
    verifier_texte(message, noms)
    # Pour une fusion, examiner aussi la résolution des conflits. Tous les parents sont parcourus par rev-list.
    plage = [*parents.split()[:1], revision]
    diff = ["diff-tree", "--root", "-r", "--no-commit-id", "--no-renames", "--diff-filter=AMT",
            "--no-ext-diff", "--no-textconv", "--no-color"]
    for chemin in git(*diff, "--name-only", "-z", *plage).split("\0"):
        if FICHIER_PRIVE.search(chemin):
            sys.exit("Confidentialité. Fichier potentiellement privé détecté.")
        verifier_texte(chemin, noms)
    # Ne pas remonter les anciennes lignes supprimées ou inchangées. Ignorer les fichiers binaires reconnus par Git.
    commande = ["git", *diff, "-p", "--unified=0", *plage]
    with subprocess.Popen(commande, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as processus:
        bloc = False
        for ligne in processus.stdout:
            if ligne.startswith(b"diff --git "):
                bloc = False
            elif ligne.startswith(b"@@ "):
                bloc = True
            elif bloc and ligne.startswith(b"+"):
                verifier_texte(ligne[1:].decode("utf-8", "replace"), noms)
        if processus.wait():
            raise ValueError


def verifier_objet(oid):
    """Refuser les références symboliques et les options Git dans une entrée externe."""
    if not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", oid):
        raise ValueError
    return int(oid, 16) != 0


def cible(oid, noms):
    while git("cat-file", "-t", oid) == "tag":
        entete, message = git("cat-file", "tag", oid).split("\n\n", 1)
        auteur = re.search(r"^tagger (.+) <([^<>]+)> ", entete, re.M)
        if not auteur or not identite_valide(*auteur.groups()):
            sys.exit("Confidentialité. Signature non masquée sur une étiquette Git.")
        verifier_texte(message, noms)
        oid = entete.splitlines()[0].removeprefix("object ")
        verifier_objet(oid)
    return git("rev-parse", "--verify", oid + "^{commit}")


def envois_github():
    evenement = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    if os.environ["GITHUB_EVENT_NAME"] == "pull_request":
        demande = evenement["pull_request"]
        description = (demande.get("title") or "") + "\n" + (demande.get("body") or "")
        verifier_texte(description, [])
        # Certaines descriptions automatiques reprennent le prénom de la personne qui a fait la demande.
        for signature in re.findall(r"Requested by\s+\*\*([^*\n]+)\*\*", description, re.I):
            if signature.lstrip("@").casefold() != demande.get("user", {}).get("login", "").casefold():
                sys.exit("Confidentialité. Remplacer la signature de la demande par le pseudonyme GitHub.")
        yield demande["head"].get("ref", ""), demande["base"]["sha"], demande["head"]["sha"]
    elif os.environ["GITHUB_EVENT_NAME"] == "push":
        yield evenement["ref"], evenement["before"], evenement["after"]
    else:
        raise ValueError


def envois_locaux():
    for ligne in sys.stdin:
        _, apres, destination, avant = ligne.split()
        yield destination, avant, apres


def revisions(envois, noms, github):
    vus = set()
    for ref, avant, apres in envois:
        if not verifier_objet(apres):  # suppression de branche ou d'étiquette
            continue
        verifier_texte(ref, noms)
        fin = cible(apres, noms)
        debut = ""
        if verifier_objet(avant):
            debut = git("rev-parse", "--verify", avant + "^{commit}", facultatif=True)
        elif not github or ref != "refs/heads/main":
            # Ne jamais soustraire la nouvelle branche que checkout vient de récupérer sur GitHub.
            debut = git("rev-parse", "--verify", "refs/remotes/origin/main^{commit}", facultatif=True)
        if not debut:
            debut = git("rev-parse", "--verify", PUBLIC + "^{commit}", facultatif=True)
        plage = [fin, "^" + debut] if debut else [fin]
        for revision in git("rev-list", *plage).splitlines():
            if revision not in vus:
                vus.add(revision)
                yield revision


def main():
    options = argparse.ArgumentParser(description=__doc__)
    mode = options.add_mutually_exclusive_group()
    mode.add_argument("--installer", action="store_true")
    mode.add_argument("--pre-push", action="store_true")
    mode.add_argument("--github", action="store_true")
    args = options.parse_args()
    if args.installer:
        return installer()
    noms = [] if args.github else noms_prives()
    if args.github:
        envois = envois_github()
    elif args.pre_push:
        envois = envois_locaux()
    else:
        envois = [("", "0" * 40, git("rev-parse", "--verify", "HEAD"))]
    total = 0
    for revision in revisions(envois, noms, args.github):
        verifier_commit(revision, noms)
        total += 1
    print(f"Confidentialité vérifiée sur {total} nouvelle(s) version(s).")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError, TypeError):
        sys.exit("Contrôle de confidentialité incomplet. Vérifier les références et l'historique Git.")
