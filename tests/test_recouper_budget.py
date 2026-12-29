"""Les contrôles budgétaires se refont sur les données publiées avant arrondi."""

import unittest
from decimal import Decimal
from unittest.mock import patch

import recouper_budget as budget
from synthetiser import Base, lire


class TestBudget(unittest.TestCase):
    def setUp(self):
        tables = [{"path": f"tables/chiffres/{s}.csv"} for s in (
            "senat/pjl10-672", "senat/pjl16-643", "senat/pjl17-595", "senat/pjl18-686",
            "senat/pjl25-726", "insee/bdm-comptes-etat")]
        def editions(chemin):
            return [l for l in lire(chemin) if not l["source_id"].startswith("insee.")
                    or l["version"] == "2026-10-06"]
        with patch("synthetiser.ressources_chiffres", return_value=tables), patch("synthetiser.lire", side_effect=editions):
            self.base = Base()

    def test_quatre_ecarts_de_decembre_et_une_concordance(self):
        comptes = {a: budget.compte(self.base, a) for a in ("2010", "2016", "2017", "2018", "2025")}
        texte = "\n".join(budget.comparaison_decembre(self.base, comptes))
        for ligne in ("274 887,391 | 274 888 | +0,609 | −0,053", "303 966,857 | 304 019 | +52,143 | −0,147",
                      "313 587,416 | 313 589 | +1,584 | −0,271", "313 786,075 | 313 815 | +28,925 | +0,147"):
            self.assertIn(ligne, texte)
        self.assertNotIn("[2025]", texte)

    def test_refus_au_centime_et_meme_source(self):
        poste = self.base.chiffre("ETAT_LF", budget.POSTES[0], "2016", ("EUR",))
        with patch.dict(poste, valeur=str(Decimal(poste["valeur"]) + Decimal("0.01"))):
            with self.assertRaisesRegex(ValueError, "centime"):
                budget.compte(self.base, "2016")
        with patch.dict(poste, fichier_id="autre"):
            with self.assertRaisesRegex(ValueError, "éditions"):
                budget.compte(self.base, "2016")

    def test_perimetre_dgfip(self):
        def ligne(compte, nature, montant, programme="RBG"):
            return {"compte": compte, "nature_budgetaire": nature, "programme": programme}, Decimal(montant)
        lignes = [ligne("6531100000", "310601", "25.15"), ligne("6543100000", "320101", "10.98"),
                  ligne("4651100000", "310601", "-1.08"), ligne("6543100000", "", 4),
                  ligne("6531100000", "310601", 5, "0216"), ligne("1200000000", "310601", 6)]
        self.assertEqual(budget.postes_dgfip(lignes), (Decimal("25.15"), Decimal("10.98"), Decimal("-1.08")))
        with self.assertRaisesRegex(ValueError, "incomplets"):
            budget.postes_dgfip(lignes[1:])

    def test_variation_sur_deux_exercices_consecutifs_seulement(self):
        soldes = {"2020": (90, 8, 2), "2021": (93, 10, -1), "2023": (93, 10, -1)}
        comptes = {a: (None, None, (100,)) for a in soldes}
        texte = "\n".join(budget.comparaison_dgfip(comptes, soldes))
        self.assertIn("100,00 | 3,00 | −3,00 | 0,00 |", texte)
        self.assertIn("100,00 | 3,00 | — | — |", texte)
        self.assertIn("100,00 | −2,00 | — | — |", texte)
