"""Vérification des colonnes d'exécution dans les PDF archivés de la Cour des comptes."""

import unittest
from decimal import Decimal
from unittest.mock import patch

import recouper_cour as cour


class TestRapportsCour(unittest.TestCase):
    def test_executions_archivees(self):
        # Année du rapport, page PDF, recettes, dépenses et solde du seul budget général en millions d'euros.
        attendus = {
            "2006": (2009, 14, 230400, 272880, -42480),
            "2007": (2009, 14, 232440, 270630, -38190),
            "2008": (2009, 14, 221250, 278240, -56990),
            "2009": (2009, 14, 161020, 290920, -129900),
            "2011": (2013, 22, 201160, 291250, -90100),
            "2012": (2013, 22, 211380, 299540, -88160),
            "2013": (2013, 22, 223220, 298650, -75430),
            "2014": (2014, 20, 217170, 302880, -85710),
            "2020": (2021, 24, 217000, 389678, -172678),
            "2021": (2021, 24, 255215, 426732, -171518),
            "2022": (2022, 28, 287476, 445671, -158195),
            "2023": (2023, 28, 286406, 454565, -168159),
            "2024": (2025, 30, 289467, 443413, -153946),
            "2025": (2025, 30, 318707, 441194, -122488),
        }
        lus = cour.executions()
        self.assertEqual(lus.keys(), attendus.keys())
        for annee, (rapport, page, recettes, depenses, solde) in attendus.items():
            with self.subTest(annee=annee):
                fichier, numero, *montants = lus[annee]
                self.assertEqual(fichier.split("@")[0], f"ccomptes.rbde-{rapport}")
                self.assertEqual(numero, page)
                self.assertTrue(all(isinstance(m, Decimal) for m in montants))
                marge = Decimal(5) if rapport <= 2014 else Decimal("0.5")
                self.assertEqual(montants, [recettes, depenses, solde, marge])

    def test_autre_edition_non_substituee(self):
        revision = {"id": "ccomptes.rbde-2009@nouvelle-edition", "source_id": "ccomptes.rbde-2009"}
        with patch.object(cour, "lire", return_value=[revision]), self.assertRaisesRegex(ValueError, "introuvable"):
            cour.executions()

    def test_pdf_modifie(self):
        with patch.object(cour, "empreinte", return_value="0" * 64), self.assertRaisesRegex(ValueError, "modifiée"):
            cour.executions()


class TestLectureTableau(unittest.TestCase):
    tableau = cour.Tableau("test", 1, "Budget général en Md€ Exécution 2010 LFI 2011 Exécution 2011",
                           ("2010", None, "2011"), cour.ANCIENNES, milliards=True)
    texte = """Budget général en Md€
Exécution 2010 LFI 2011 Exécution 2011
Recettes nettes 200,01 220,00 210,20
Dépenses nettes 210,00 225,00 230,00
Solde hors comptes spéciaux -10,00 -5,00 -19,80"""

    def test_ecarte_le_budget_initial_et_garde_les_arrondis_publies(self):
        resultats = dict(cour.lire_tableau(self.tableau, self.texte))
        self.assertEqual(resultats["2010"][2:], (200010, 210000, -10000, 5))
        self.assertEqual(resultats["2011"][2:], (210200, 230000, -19800, 5))

    def test_refuse_titre_unite_annee_colonne_libelle_ou_solde_inattendu(self):
        for ancien, nouveau in [("Budget général", "Budget annexe"), ("Md€", "M€"), ("2010", "2009"),
                                ("LFI 2011 Exécution 2011", "Exécution 2011 LFI 2011"),
                                ("Recettes nettes", "Recettes brutes"), (" 220,00", ""),
                                (" 225,00", " 225,00 221,00"), ("-10,00", "-11,00")]:
            with self.subTest(changement=nouveau), self.assertRaises(ValueError):
                list(cour.lire_tableau(self.tableau, self.texte.replace(ancien, nouveau)))

    def test_refuse_une_ligne_ambigue(self):
        with self.assertRaisesRegex(ValueError, "2 correspondances"):
            list(cour.lire_tableau(self.tableau, self.texte + "\n" + self.texte.splitlines()[-1]))


if __name__ == "__main__":
    unittest.main()
