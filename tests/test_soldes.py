"""Vérification des écarts de la synthèse avant l'arrondi d'affichage."""

import unittest
from decimal import Decimal
from unittest.mock import patch

import synthetiser


def chiffre(valeur, decimales=4):
    return {"valeur": valeur, "decimales": str(decimales)}


class TestSoldes(unittest.TestCase):
    def test_arrondis_de_chaque_terme_et_du_solde(self):
        depenses, solde = chiffre("12.0000"), chiffre("-2.000", 3)
        # 0,05 + 0,05 + 0,5 = 0,60 million de marge, limite comprise.
        for recettes, attendu in [("10.0006", 0), ("9.9994", 0), ("10.0007", "0.7"), ("9.9993", "-0.7")]:
            with self.subTest(recettes=recettes):
                self.assertEqual(synthetiser.ecart_hors_arrondi(chiffre(recettes), depenses, solde), Decimal(attendu))

    def test_valeur_manquante_distincte_de_zero(self):
        self.assertIsNone(synthetiser.ecart_hors_arrondi(chiffre("1"), None))
        self.assertIsNone(synthetiser.ecart_hors_arrondi(None, chiffre("1")))

    def test_nouvel_exercice_sans_autre_tableau_de_flux(self):
        base = synthetiser.Base.__new__(synthetiser.Base)
        base.cites = []
        base.derniers = {
            ("S13", c, "", "MD_EUR", "2030"): [dict(chiffre(v), source_id=s, version="2031-01-01")]
            for c, s, v in [("SEC2010.TE", "insee.t3215", "10.0000"), ("SEC2010.TR", "insee.t3215", "9.0000"),
                            ("SEC2010.B9", "insee.t3106", "-1.0010")]}
        note = "\n".join(synthetiser.ecarts_insee(base, "2030"))
        self.assertIn("**2030**", note)
        self.assertIn("−1 000,0", note)
        self.assertIn("−1 001,0", note)
        self.assertNotIn("3.201", note)
        self.assertNotIn("Eurostat", note)

    def test_comparaison_des_tables_archivees(self):
        tables = ["insee/t3106", "insee/t3201", "insee/t3215", "eurostat/gov_10a_main"]
        chemins = [{"path": f"tables/chiffres/{table}.csv"} for table in tables]
        # Les éditions ultérieures de l'Insee pourront résorber l'écart de 2024.
        lire = synthetiser.lire

        def editions(chemin):
            version = "2026-10-21" if "eurostat" in chemin else "2026-08-10"
            return [l for l in lire(chemin) if l["version"] == version]

        with patch.object(synthetiser, "ressources_chiffres", return_value=chemins), \
                patch.object(synthetiser, "lire", side_effect=editions):
            base = synthetiser.Base()
        titres = {s["id"]: s["titre"] for s in lire("tables/sources.csv")}
        texte = "\n".join(synthetiser.partie_histoire(base, titres))
        self.assertIn("**2021**", texte)
        self.assertIn("43,0 M€", texte)
        self.assertIn("se compensent", texte)
        self.assertIn("**2024**", texte)
        self.assertIn("119,0 M€", texte)
        self.assertIn("| Insee 3.201 | 1 503 471,1 | 1 672 589,2 | −169 118,1 |", texte)
        self.assertIn("| Insee 3.215 | 1 503 471,1 | 1 672 708,2 | −169 237,1 |", texte)
        self.assertIn("| Eurostat | 1 503 590,1 | 1 672 708,2 | −169 118,1 |", texte)
        self.assertIn("| 2024 | 1 672,7 | 57,0 | 1 503,5 | 51,2 | −169,1 |", texte)
        self.assertNotIn("**2025**", texte)


if __name__ == "__main__":
    unittest.main()
