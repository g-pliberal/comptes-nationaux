"""Vérification des écarts de la synthèse avant l'arrondi d'affichage."""

import unittest
from decimal import Decimal
from unittest.mock import patch

import synthetiser


def chiffre(valeur, decimales=4):
    return {"valeur": valeur, "decimales": str(decimales)}


def base_archivee(versions):
    """Les éditions suivantes pourront réviser les montants et résorber les écarts."""
    chemins = [{"path": f"tables/chiffres/{source.replace('.', '/')}.csv"} for source in versions]
    lire = synthetiser.lire

    def editions(chemin):
        return [l for l in lire(chemin) if l["version"] == versions[l["source_id"]]]

    with patch.object(synthetiser, "ressources_chiffres", return_value=chemins), \
            patch.object(synthetiser, "lire", side_effect=editions):
        return synthetiser.Base()


class TestSoldes(unittest.TestCase):
    def test_recoupement_budget_general_decembre_et_solde_annuel(self):
        base = base_archivee({"senat.pjl16-643": "2017-07-18", "insee.t3107": "2026-05-27",
                              "insee.bdm-comptes-etat": "2026-10-06"})
        chiffres = [base.chiffre("ETAT_LF", c, "2016", ("EUR",)) for c in synthetiser.BUDGET_GENERAL]
        controles = synthetiser.controles_budget(base, "2016", *chiffres)
        self.assertEqual(round(controles["recettes"], 3), Decimal("52.143"))
        self.assertEqual(controles["dépenses"], 0)
        self.assertEqual(controles["solde"], 0)
        self.assertTrue(all(v is None for v in synthetiser.controles_budget(base, "2008", *chiffres).values()))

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
        base = base_archivee({"insee.t3106": "2026-08-10", "insee.t3201": "2026-08-10",
                              "insee.t3215": "2026-08-10", "eurostat.gov_10a_main": "2026-10-21"})
        titres = {s["id"]: s["titre"] for s in synthetiser.lire("tables/sources.csv")}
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

    def test_decomposition_des_impots_et_cotisations_affichee(self):
        base = base_archivee({"insee.t3201": "2026-08-10"})
        total = "INSEE_APU.REC_IMPOTS_COTISATIONS"
        postes = [c for c, _, retrait in synthetiser.RECETTES if retrait]
        self.assertIn("SEC2010.D995REC", postes)
        annees = base.annees("S13", total)
        self.assertEqual(len(annees), 67)
        for annee in annees:
            with self.subTest(annee=annee):
                valeurs = [Decimal(base.chiffre("S13", c, annee)["valeur"]) for c in [total, *postes]]
                self.assertEqual(valeurs[0], sum(valeurs[1:]))
        texte = "\n".join(synthetiser.partie_ventilation(
            base, "2025", "Recettes", "", synthetiser.RECETTES, "SEC2010.TR", "S13", "insee.t3201",
            {"insee.t3201": "Tableau 3.201"}))
        self.assertIn("impôts en capital (notamment les droits de succession et de donation)", texte)
        self.assertIn("non recouvrables | −6,7 | −0,4 |", texte)
        for montant in ("1 380,731", "−6,675", "1 374,056"):
            self.assertIn(montant + " Md€", texte)
        correction = base.chiffre("S13", "SEC2010.D995REC", "2025")
        correction["valeur"] = "0"
        self.assertIn("À vérifier", " ".join(synthetiser.note_impots(base, "2025")))
        del base.derniers[("S13", "SEC2010.D995REC", "", "MD_EUR", "2025")]
        self.assertIn("données manquent", " ".join(synthetiser.note_impots(base, "2025")))

    def test_ecart_des_depenses_par_fonction_et_versions(self):
        base = base_archivee({"insee.t3301": "2025-11-28", "insee.t3215": "2026-08-10"})
        titres = {s["id"]: s["titre"] for s in synthetiser.lire("tables/sources.csv")}
        texte = "\n".join(synthetiser.partie_fonctions(base, titres))
        self.assertIn("Pour 2024, le total provisoire du tableau 3.301 est inférieur de 914,2 M€ "
                      "au total semi-définitif du tableau 3.215", texte)
        self.assertIn("version du 2025-11-28", texte)
        self.assertIn("version du 2026-08-10", texte)

    def test_ecart_par_fonction_absent_resorbe_ou_inverse(self):
        base = synthetiser.Base.__new__(synthetiser.Base)
        base.cites = []
        lignes = [dict(chiffre("5.0010"), source_id="insee.t3301", version="2031-02-01", statut="definitif")]
        base.derniers = {("S13", "SEC2010.TE", "", "MD_EUR", "2030"): lignes}
        self.assertFalse(synthetiser.ecart_fonctions(base, "2030"))
        lignes.append(dict(chiffre("5.0011"), source_id="insee.t3215", version="2031-01-01", statut="non_precise"))
        self.assertFalse(synthetiser.ecart_fonctions(base, "2030"))
        lignes[-1]["valeur"] = "5.0000"
        note = "\n".join(synthetiser.ecart_fonctions(base, "2030"))
        self.assertIn("Pour 2030, le total définitif du tableau 3.301 est supérieur de 1,0 M€ "
                      "au total du tableau 3.215", note)


if __name__ == "__main__":
    unittest.main()
