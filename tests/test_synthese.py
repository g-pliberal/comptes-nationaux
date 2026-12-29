"""Séparer les réalisations des prévisions, même après réédition d'une prévision."""

import unittest
from unittest.mock import patch

import synthetiser


def chiffre(**champs):
    return dict({"source_id": "insee.t3215", "fichier_id": "compte", "nature": "publie", "zone": "FR",
                 "perimetre_id": "S13", "concept_id": "SEC2010.TR", "fonction_id": "", "traitements": "",
                 "unite_id": "MD_EUR", "valeur": "42", "decimales": "0", "statut": "provisoire",
                 "periode": "2025", "version": "2026-03-01", "drapeau_source": ""}, **champs)


def base_fictive(lignes):
    with patch.object(synthetiser, "ressources_chiffres", return_value=[{"path": "exemple.csv"}]), \
            patch.object(synthetiser, "lire", return_value=lignes):
        return synthetiser.Base()


class TestSynthese(unittest.TestCase):
    def test_documents_distincts(self):
        sources = ("insee/t3215", "insee/t3101", "ofgl/annexe-2c", "ofgl/annexe-2d", "senat/pjl25-726",
                   "senat/tas24-048", "an/ta17-0227")
        tables = [{"path": f"tables/chiffres/{s}.csv"} for s in sources]
        with patch.object(synthetiser, "ressources_chiffres", return_value=tables):
            base = synthetiser.Base()
        titres = {s["id"]: s["titre"] for s in synthetiser.lire("tables/sources.csv")}
        texte = synthetiser.synthese(base, titres)
        self.assertIn("| 2025 | 318,7 | 441,2 | −122,5 |", texte)
        self.assertIn("Recettes hors emprunts", texte)
        self.assertIn("archives/PREVISIONS.md", texte)
        self.assertIn("annexes/INDICATEURS.md", texte)
        for absent in ("−136,6", "−133,5", "Solde prévu", "## Dette", "## La fonction publique",
                       "## Ce que contient la base"):
            self.assertNotIn(absent, texte)
        self.assertFalse(base.cites)
        self.assertIn("−133,5", synthetiser.archive_previsions(base, titres))
        self.assertFalse(base.cites)
        annexe = synthetiser.indicateurs(base, titres)
        self.assertIn("## Dette publique", annexe)
        self.assertIn("## Dette des collectivités", annexe)
        self.assertIn("## Ce que contient la base", annexe)

    def test_derniere_version_constatee(self):
        lignes = [chiffre(), chiffre(statut="semi_definitif", version="2027-01-01", valeur="43")]
        for statut in ("prevision", "estimation", "non_precise"):
            lignes.append(chiffre(statut=statut, version="2028-01-01", valeur="99"))
        lignes += [chiffre(periode="2026"), chiffre(periode="2027", statut="definitif"),
                   chiffre(nature="cite", version="2029-01-01"), chiffre(periode="2025-12")]
        base = base_fictive(lignes)
        self.assertEqual(base.annees("S13", "SEC2010.TR"), ["2025"])
        self.assertEqual(base.valeur("S13", "SEC2010.TR", "2025"), 43)
        self.assertIsNone(base.valeur("S13", "SEC2010.TR", "2025-12"))
        self.assertEqual(base.nombre, len(lignes))

    def test_previsions_reeditees_apres_cloture_et_mal_etiquetees(self):
        lfi = chiffre(source_id="senat.exemple", perimetre_id="ETAT_LF", unite_id="MIO_EUR",
                      concept_id="LOLF.SOLDE_BUDGET_GENERAL_LFI", statut="definitif")
        lfr = dict(lfi, concept_id="LOLF.SOLDE_BUDGET_GENERAL_LFR")
        base = base_fictive([lfi, lfr])
        self.assertEqual(base.derniers, {})
        self.assertEqual(base.budgets_initiaux["2025"]["LOLF.SOLDE_BUDGET_GENERAL"], lfi)
        self.assertEqual(synthetiser.partie_budget_etat(base, {}), [])

    def test_drapeau_de_prevision_eurostat(self):
        ligne = chiffre(source_id="eurostat.gov_10a_main", statut="non_precise")
        self.assertTrue(synthetiser.exercice_clos(ligne))
        for statut in ("non_precise", "provisoire"):
            self.assertFalse(synthetiser.exercice_clos(dict(ligne, statut=statut, drapeau_source="fp")))

    def test_incoherence_budgetaire_bloquante(self):
        r, d, s = [chiffre(source_id="senat.exemple", perimetre_id="ETAT_LF", concept_id=c,
                           unite_id="EUR", decimales="2", valeur=v)
                   for c, v in zip(synthetiser.BUDGET_GENERAL, ("20.00", "30.00", "-10.00"))]
        for lignes in ([r, d], [r, s], [r, d, dict(s, fichier_id="autre")], [r, d, dict(s, valeur="-10.01")]):
            with self.subTest(lignes=lignes), self.assertRaisesRegex(ValueError, "Budget général 2025"):
                synthetiser.partie_budget_etat(base_fictive(lignes), {})
