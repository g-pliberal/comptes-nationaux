"""Contrôle avant envoi et sur GitHub, dans des dépôts temporaires sans profil ni accès distant."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


CONTROLE = Path(__file__).resolve().parents[1] / "outils" / "controler_confidentialite.py"
PSEUDO = "pseudo-demo"
NOREPLY = "1234+" + PSEUDO + "@" + "users.noreply.github.com"
COURRIEL = "contact-fictif" + "@" + "example.invalid"
NOM = "Prénom Fictif"
SESSION = "session_" + "01ExempleFictifSansDonneeReelle"
LIEN = "https://" + "claude.ai" + "/code/" + SESSION
DISCUSSION = "claude.ai" + "/chat/" + "00000000-0000-4000-8000-000000000001"
NUL = "0" * 40


class TestConfidentialite(unittest.TestCase):
    def setUp(self):
        temporaire = tempfile.TemporaryDirectory()
        self.addCleanup(temporaire.cleanup)
        dossier = Path(temporaire.name)
        self.depot = dossier / "depot"
        self.depot.mkdir()
        self.evenement = dossier / "evenement.json"
        self.env = {
            "PATH": os.environ["PATH"], "HOME": str(dossier), "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_ALLOW_PROTOCOL": "", "GIT_TERMINAL_PROMPT": "0",
            "GIT_AUTHOR_NAME": PSEUDO, "GIT_AUTHOR_EMAIL": NOREPLY,
            "GIT_COMMITTER_NAME": PSEUDO, "GIT_COMMITTER_EMAIL": NOREPLY,
        }
        self.git("init", "--quiet", "--initial-branch=main", "--template=")

    def git(self, *args, **identite):
        return subprocess.check_output(["git", *args], cwd=self.depot, env=self.env | identite, text=True).strip()

    def commit(self, message="Modification publique", **identite):
        self.git("commit", "--quiet", "--allow-empty", "-m", message, **identite)
        return self.git("rev-parse", "HEAD")

    def controler(self, option, accepte, entree="", **variables):
        resultat = subprocess.run([sys.executable, "-B", str(CONTROLE), option], cwd=self.depot,
                                  env=self.env | variables, input=entree, capture_output=True, text=True)
        sortie = resultat.stdout + resultat.stderr
        if any(secret.casefold() in sortie.casefold() for secret in ("contact-fictif", NOM, "Camille", SESSION, DISCUSSION)):
            self.fail("Le diagnostic a divulgué une donnée confidentielle.")
        self.assertNotIn("Traceback", sortie)
        self.assertEqual(resultat.returncode == 0, accepte, sortie)

    def envoi(self, avant, apres, accepte):
        entree = f"refs/heads/main {apres} refs/heads/travaux {avant}\n"
        self.controler("--pre-push", accepte, entree)

    def github(self, evenement, avant, apres, accepte):
        if evenement == "push":
            donnees = {"ref": "refs/heads/main", "before": avant, "after": apres, "deleted": False}
        else:
            donnees = {"pull_request": {"base": {"sha": avant, "ref": "main"}, "head": {"sha": apres}}}
        self.evenement.write_text(json.dumps(donnees), encoding="utf-8")
        self.controler("--github", accepte, GITHUB_EVENT_NAME=evenement, GITHUB_EVENT_PATH=str(self.evenement))

    def test_identites_de_tous_les_commits_de_la_serie(self):
        avant = self.commit()
        for champ in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL", "GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
            with self.subTest(champ=champ):
                prive = self.commit(**{champ: NOM if champ.endswith("_NAME") else COURRIEL})
                apres = self.commit()
                self.envoi(avant, apres, False)
                self.envoi(prive, apres, True)
                avant = apres

    def test_nom_de_compte_different_du_pseudonyme(self):
        avant = self.commit()
        self.envoi(avant, self.commit(GIT_AUTHOR_NAME="autre-pseudo"), False)

    def test_prenom_seul_du_profil_local_dans_une_ligne_ajoutee(self):
        profil = self.depot.parent / "profil.gitconfig"
        profil.write_text("[user]\n    name = Camille Essai\n", encoding="utf-8")
        self.env["GIT_CONFIG_GLOBAL"] = str(profil)
        avant = self.commit()
        self.envoi(NUL, avant, True)
        (self.depot / "note.md").write_text("Rédigé par Camille.\n", encoding="utf-8")
        self.git("add", "note.md")
        self.envoi(avant, self.commit(), False)

    def test_signature_de_fusion_github(self):
        avant = self.commit()
        courriel = "noreply" + "@" + "github.com"
        fusion = self.commit(GIT_COMMITTER_NAME="GitHub", GIT_COMMITTER_EMAIL=courriel)
        self.envoi(avant, fusion, True)
        self.envoi(fusion, self.commit(GIT_COMMITTER_EMAIL=courriel), False)

    def test_message(self):
        avant = self.commit()
        for donnee in (COURRIEL, LIEN, DISCUSSION):
            apres = self.commit("Résumé\n\nRéférence " + donnee)
            self.envoi(avant, apres, False)
            avant = apres

    def test_texte_ajoute_puis_retire_avant_envoi(self):
        avant = self.commit()
        for donnee in (COURRIEL, LIEN, DISCUSSION):
            fichier = self.depot / "note publique.md"
            fichier.write_text("Référence " + donnee + "\n", encoding="utf-8")
            self.git("add", fichier.name)
            prive = self.commit()
            with fichier.open("a", encoding="utf-8") as suite:
                suite.write("Ligne publique\n")
            self.git("add", fichier.name)
            contexte = self.commit()
            self.envoi(prive, contexte, True)
            fichier.write_text("Référence supprimée\n", encoding="utf-8")
            self.git("add", fichier.name)
            apres = self.commit()
            self.envoi(avant, apres, False)
            self.envoi(prive, apres, True)
            avant = apres

    def test_nouvelle_branche_avec_et_sans_historique_distant(self):
        ancien = self.commit(GIT_COMMITTER_EMAIL=COURRIEL)
        apres = self.commit()
        self.envoi(NUL, apres, False)
        self.git("update-ref", "refs/remotes/origin/main", ancien)
        self.envoi(NUL, apres, True)
        self.envoi(NUL, self.commit(GIT_AUTHOR_EMAIL=COURRIEL), False)

    def test_suppression_de_branche(self):
        ancien = self.commit(GIT_AUTHOR_EMAIL=COURRIEL)
        suppression = f"(delete) {NUL} refs/heads/travaux {ancien}\n"
        self.controler("--pre-push", True, suppression)
        # Une suppression ne doit pas dispenser du contrôle des autres branches du même envoi.
        prive = self.commit(GIT_AUTHOR_EMAIL=COURRIEL)
        self.controler("--pre-push", False, suppression + f"refs/heads/main {prive} refs/heads/main {ancien}\n")

    def test_plage_des_evenements_github(self):
        avant = self.commit()
        prive = self.commit(GIT_AUTHOR_EMAIL=COURRIEL)
        apres = self.commit()
        for evenement in ("push", "pull_request"):
            with self.subTest(evenement=evenement):
                self.github(evenement, avant, apres, False)
                self.github(evenement, prive, apres, True)

    def test_signature_de_la_demande_sur_github(self):
        debut = self.commit()
        demande = {"base": {"sha": debut}, "head": {"sha": self.commit()}, "user": {"login": PSEUDO}}
        for signature in (PSEUDO, NOM):
            demande["body"] = f"Requested by **{signature}**"
            self.evenement.write_text(json.dumps({"pull_request": demande}), encoding="utf-8")
            self.controler("--github", signature == PSEUDO, GITHUB_EVENT_NAME="pull_request",
                           GITHUB_EVENT_PATH=str(self.evenement))

    def test_etiquette_et_nom_de_branche(self):
        debut = self.commit()
        self.git("tag", "-a", "essai", "-m", "Un essai", GIT_COMMITTER_EMAIL=COURRIEL)
        self.envoi(debut, self.git("rev-parse", "essai"), False)
        self.controler("--pre-push", False, f"HEAD {debut} refs/heads/{SESSION} {debut}\n")

    def test_signature_supplementaire_et_reference_de_source(self):
        avant = self.commit()
        self.envoi(avant, self.commit(f"Relecture\n\nCo-authored-by: {NOM} <{NOREPLY}>"), False)
        avant = self.git("rev-parse", "HEAD")
        self.envoi(avant, self.commit("Source officielle " + "test@" + "2025-01-01-a0b1c2d3.csv"), True)

    def test_envoi_reel_vers_un_depot_local(self):
        # Le seul transport permis par ce test est la copie locale entre ses deux dépôts temporaires.
        self.env["GIT_ALLOW_PROTOCOL"] = "file"
        cible = self.depot.parent / "destination.git"
        self.git("init", "--bare", "--quiet", "--initial-branch=main", "--template=", str(cible))
        (self.depot / "outils").mkdir()
        shutil.copyfile(CONTROLE, self.depot / "outils" / CONTROLE.name)
        self.controler("--installer", True)
        initial = self.commit()
        self.git("push", "--quiet", str(cible), "main")
        self.commit(GIT_COMMITTER_EMAIL=COURRIEL)
        envoi = subprocess.run(["git", "push", "--quiet", str(cible), "main"], cwd=self.depot,
                               env=self.env, capture_output=True, text=True)
        self.assertNotEqual(envoi.returncode, 0)
        self.assertIn("Confidentialité", envoi.stderr)
        self.assertNotIn(COURRIEL, envoi.stderr)
        self.assertEqual(self.git("--git-dir=" + str(cible), "rev-parse", "main"), initial)
