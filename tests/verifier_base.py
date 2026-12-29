"""Contrôles à exécuter sur la base construite avant publication."""

import sqlite3
import unittest

from commun import BASE, RACINE, lire


class TestBaseConstruite(unittest.TestCase):
    def setUp(self):
        chemin = BASE / "construite" / "comptes.sqlite"
        self.db = sqlite3.connect(chemin.as_uri() + "?mode=ro", uri=True)
        self.addCleanup(self.db.close)

    def test_tous_les_projets_et_les_montants_sont_conserves(self):
        # La vue retient la dernière version de chaque exercice, même pour les projets sans clé.
        inscrits = self.db.execute("""
            SELECT fichier_id, projets, subventions FROM fichiers_subventions f
            WHERE version = (SELECT MAX(version) FROM fichiers_subventions WHERE exercice = f.exercice)
            ORDER BY fichier_id""").fetchall()
        totaux = self.db.execute("""
            SELECT fichier_id, COUNT(*), ROUND(TOTAL(subvention), 2)
            FROM v_subventions_investissement GROUP BY fichier_id ORDER BY fichier_id""").fetchall()
        self.assertEqual(totaux, inscrits)

    def test_projets_incertains_non_attribues(self):
        self.assertIsNone(self.db.execute("""
            SELECT lot, ligne_source FROM subventions_investissement
            WHERE controle_commune IN ('conflit', 'ambigu') AND beneficiaire IS NOT NULL LIMIT 1""").fetchone())

    def test_meme_liste_de_conflits_que_le_rapport(self):
        chemin = RACINE / "controles" / "subventions_conflits.csv"
        self.assertTrue(chemin.is_file())
        rapport = lire(chemin)
        attendus = [(l["fichier_id"], int(l["ligne_source"]), l["code_insee"], l["siren"],
                     float(l["subvention_euros"]) if l["subvention_euros"] else None) for l in rapport]
        conflits = self.db.execute("""
            SELECT fichier_id, ligne_source, commune, siren, subvention
            FROM v_subventions_investissement WHERE controle_commune = 'conflit'
            ORDER BY exercice, ligne_source""").fetchall()
        self.assertEqual(conflits, attendus)


if __name__ == "__main__":
    unittest.main()
