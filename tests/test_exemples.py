"""Exécute les requêtes de base/README.md sur des extraits représentatifs des vues SQLite."""

import re
import sqlite3
import unittest

from commun import BASE


def exemple(*fragments):
    texte = (BASE / "README.md").read_text(encoding="utf-8")
    requetes = re.findall(r"```sql\n(.*?)\n```", texte, re.DOTALL)
    requete, = [sql for sql in requetes if all(f in sql for f in fragments)]
    return requete


class TestExemples(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)

    def test_taxe_habitation_francs_et_euros(self):
        self.db.executescript("""
            CREATE TABLE v_impositions_rei (exercice, taxe, destinataire, monnaie, produit);
            INSERT INTO v_impositions_rei VALUES
                ('2001', 'TH', 'commune', 'FRF', 40000000000),
                ('2001', 'TH', 'commune', 'FRF', 5376157484),
                ('2001', 'TH', 'département', 'FRF', 6559570000),
                ('2002', 'TH', 'commune', 'EUR', 7450000000),
                ('2024', 'THRS', 'commune', 'EUR', 300000000),
                ('2024', 'THLV', 'commune', 'EUR', 40000000),
                ('2024', 'TFPB', 'commune', 'EUR', 2000000000);
        """)
        lignes = self.db.execute(exemple("FROM v_impositions_rei", "'THLV'")).fetchall()
        self.assertCountEqual(lignes, [
            ("2001", "TH", "commune", 6.92), ("2001", "TH", "département", 1.0),
            ("2002", "TH", "commune", 7.45), ("2024", "THRS", "commune", 0.30),
            ("2024", "THLV", "commune", 0.04),
        ])

    def test_depenses_un_budget_par_siren(self):
        self.db.execute("""CREATE TABLE v_comptes_collectivites
                           (exercice, concept_id, siren, source_id, categorie, montant_bp)""")
        depenses = "COMPTES_LOCAUX.DEP_TOTALES"
        # Les doublons sont placés avant les jeux à retenir. Le même montant peut désigner deux budgets distincts.
        lignes = [
            ("2024", depenses, "001", "departements", "PARIS", 1e9),
            ("2024", depenses, "001", "communes", "PARIS", 1e9),
            ("2024", depenses, "002", "departements", "ML", 2e9),
            ("2024", depenses, "002", "gfp", "ML", 2e9),
            ("2024", depenses, "003", "epl", "SYND", 3e9),
            ("2024", depenses, "003", "syndicats", "SYND", 3e9),
            ("2024", depenses, "004", "departements", "DEPT", 2e9),
            # Cas d'Île-de-France Mobilités. Aucun doublon pour l'exercice et l'agrégat demandés.
            ("2024", depenses, "005", "epl", "SYND", 14771012358.76),
            ("2023", depenses, "005", "syndicats", "SYND", 1e9),
            ("2024", "COMPTES_LOCAUX.DETTE", "005", "syndicats", "SYND", 1e9),
        ]
        self.db.executemany("INSERT INTO v_comptes_collectivites VALUES (?, ?, ?, ?, ?, ?)",
                            [(a, c, s, f"ofgl.base-{jeu}-consolidee", cat, m) for a, c, s, jeu, cat, m in lignes])
        requete = exemple("FROM v_comptes_collectivites", "'COMPTES_LOCAUX.DEP_TOTALES'")
        self.assertCountEqual(self.db.execute(requete).fetchall(), [
            ("ofgl.base-communes-consolidee", 1, 1.0), ("ofgl.base-gfp-consolidee", 1, 2.0),
            ("ofgl.base-syndicats-consolidee", 1, 3.0), ("ofgl.base-departements-consolidee", 1, 2.0),
            ("ofgl.base-epl-consolidee", 1, 14.771),
        ])


if __name__ == "__main__":
    unittest.main()
