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

    def test_alertes_des_subventions_identiques_au_rapport(self):
        for controle, critere, colonne, champ, conversion in (
                ("noms", "insee_selon_nom IS NOT NULL", "insee_selon_nom", "insee_selon_nom", str),
                ("repetitions", "repetition_de IS NOT NULL", "repetition_de", "repetition_de", int),
                ("depassements", "subvention > cout_ht", "cout_ht", "cout_ht_euros", float)):
            with self.subTest(controle=controle):
                chemin = RACINE / "controles" / f"subventions_{controle}.csv"
                self.assertTrue(chemin.is_file())
                attendus = [(l["fichier_id"], int(l["ligne_source"]), conversion(l[champ]),
                             float(l["subvention_euros"]) if l["subvention_euros"] else None) for l in lire(chemin)]
                alertes = self.db.execute(f"""
                    SELECT fichier_id, ligne_source, {colonne}, subvention
                    FROM v_subventions_investissement WHERE {critere}
                    ORDER BY exercice, ligne_source""").fetchall()
                self.assertEqual(alertes, attendus)

    def test_alertes_sans_reattribution_et_repetitions_du_meme_fichier(self):
        self.assertIsNone(self.db.execute("""
            SELECT lot, ligne_source FROM subventions_investissement
            WHERE insee_selon_nom IS NOT NULL AND
                  (controle_commune <> 'concordant' OR beneficiaire IS NOT trim(commune)
                   OR insee_selon_nom = beneficiaire) LIMIT 1""").fetchone())
        self.assertIsNone(self.db.execute("""
            SELECT s.lot, s.ligne_source FROM subventions_investissement s
            LEFT JOIN subventions_investissement p ON p.lot = s.lot AND p.ligne_source = s.repetition_de
            WHERE s.repetition_de IS NOT NULL AND
                  (p.lot IS NULL OR p.ligne_source >= s.ligne_source OR p.repetition_de IS NOT NULL
                   OR s.subvention IS NOT p.subvention OR s.intitule IS NOT p.intitule) LIMIT 1""").fetchone())


if __name__ == "__main__":
    unittest.main()
