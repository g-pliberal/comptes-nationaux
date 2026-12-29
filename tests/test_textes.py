"""Statut des textes où la synthèse lit les comptes exécutés de l'État et de la sécurité sociale."""

import unittest
from unittest.mock import patch

import synthetiser


class TestTextes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Exercices clos de 2020 à 2025 et budgets initiaux 2025 et 2026.
        textes = ("pjl20-784", "pjl22-683", "pjl22-684", "pjl24-032", "pjl24-718", "pjl25-726", "tas24-048",
                  "pjl21-118", "tas22-018", "pjl22-705", "pjl24-035", "pjl24-729", "pjl25-727")
        tables = [{"path": f"tables/chiffres/senat/{texte}.csv"} for texte in textes]
        tables.append({"path": "tables/chiffres/an/ta17-0227.csv"})
        with patch.object(synthetiser, "ressources_chiffres", return_value=tables):
            base = synthetiser.Base()
        titres = {s["id"]: s["titre"] for s in synthetiser.lire("tables/sources.csv")}
        cls.etat = "\n".join(synthetiser.partie_budget_etat(base, titres))
        cls.secu = "\n".join(synthetiser.partie_secu(base, titres))
        cls.archives = synthetiser.archive_previsions(base, titres)

    def test_budget_general(self):
        self.assertIn("| 2024 | 289,5 | 443,4 | −153,9 |", self.etat)
        self.assertIn("| 2025 | 318,7 | 441,2 | −122,5 |", self.etat)
        self.assertNotIn("−136,6", self.etat)
        self.assertNotIn("| 2026 |", self.etat)
        self.assertNotIn("prévu", self.etat)
        self.assertIn("loi promulguée pour l'exercice 2020", self.etat)
        self.assertIn("ont rejeté les projets d'approbation des comptes de 2021, 2022, 2023 et 2024.", self.etat)
        self.assertNotIn("la loi qui approuve", self.etat)

    def test_previsions_avec_et_sans_execution(self):
        self.assertIn("| 2025 | 308,4 | 445,0 | −136,6 | −122,5 | +14,1 |", self.archives)
        self.assertIn("| 2026 | 325,4 | 458,9 | −133,5 | — | — |", self.archives)

    def test_regimes_de_base(self):
        self.assertIn("| **Ensemble des régimes de base** | 643,7 | 665,7 | −22,0 |", self.secu)
        self.assertIn("| 2025 | 643,7 | 665,7 | −22,0 |", self.secu)
        self.assertIn("loi promulguée pour chaque exercice de 2020 à 2021", self.secu)
        self.assertIn("ont rejeté les projets d'approbation des comptes de 2022, 2023 et 2024.", self.secu)
        self.assertNotIn("tels que les approuve la loi", self.secu)

    def test_votes_distincts_en_2025(self):
        for texte in (self.etat, self.secu):
            self.assertIn("Pour 2025, l'Assemblée nationale a rejeté le projet et le Sénat l'a adopté.", texte)
            self.assertIn("n'attestent pas d'une approbation définitive", texte)

    def test_vote_isole_ou_projet_finalement_promulgue(self):
        concept = "LOLF.SOLDE_BUDGET_GENERAL"
        cites = [{"source_id": "senat.exemple", "periode": "2030", "concept_id": concept}]
        rejet = "Rejeté par l'Assemblée nationale le 2 juin 2031"
        vote = rejet + ", puis adopté par le Sénat le 4 juin 2031."
        for note in ("", rejet + ".", rejet + ", texte non adopté par le Sénat.",
                     vote + " Loi n° 2031-1.", vote + " Adopté définitivement en nouvelle lecture."):
            with self.subTest(note=note), patch.object(synthetiser, "lire", return_value=[
                    {"id": "senat.exemple", "notes": note}]):
                self.assertEqual(synthetiser.votes_sur_les_comptes(cites, concept), [])
