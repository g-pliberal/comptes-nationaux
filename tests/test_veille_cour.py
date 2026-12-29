"""Détection des nouvelles pages annuelles de la Cour, sans accès réseau."""

import collections
import urllib.error
import unittest
from unittest.mock import patch

import surveiller as veille


class TestVeilleCour(unittest.TestCase):
    def verifier(self, reponse, source="ccomptes.rbde-2024"):
        constats = collections.defaultdict(list)
        with patch.object(veille.time, "sleep"), patch.object(veille, "telecharger", side_effect=[reponse]) as lire:
            veille.nouvelles_publications_cour([{"source_id": source}], constats, 2026)
        lire.assert_called_once()
        self.assertFalse(veille.commandes(constats))
        return constats

    def test_exercice_clos_et_publication_avec_pdf(self):
        for source, titre in [("ccomptes.rbde-2024", "Le budget de l’État en 2025"),
                              ("ccomptes.certification-2024", "Certification des comptes de l'État, exercice 2025")]:
            page = f'<h1 class="titre"><span>{titre}</span></h1><a href="/sites/default/files/rapport.pdf">PDF</a>'
            constats = self.verifier((page.encode(), "text/html"), source)
            self.assertEqual(constats["publications"][0][1], 2025)
            self.assertIn("2025", veille.rapport(constats, 1))

    def test_ne_pas_signaler_un_exercice_en_cours(self):
        with patch.object(veille, "telecharger") as lire:
            veille.nouvelles_publications_cour([{"source_id": "ccomptes.rbde-2026"}], {}, 2026)
            lire.assert_not_called()

    def test_absence_et_erreurs_de_lecture(self):
        manque = urllib.error.HTTPError("url", 404, "", {}, None)
        self.assertFalse(veille.rapport(self.verifier(manque), 1))
        for erreur in (TimeoutError(), (b"<h1>Budget de l'Etat en 2025</h1>", "text/html"),
                       (b"<h1>Budget de l'Etat en 2024</h1><a href='/sites/default/files/a.pdf'>", "text/html")):
            constats = self.verifier(erreur)
            self.assertEqual(len(constats["muettes"]), 1)
            self.assertFalse(constats["publications"])
