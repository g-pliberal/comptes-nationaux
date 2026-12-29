"""Vérifie le schéma SQLite et la restauration locale des publications, sans réseau."""

import io
import json
import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import publier
import telecharger
from commun import empreinte_schema


class TestPublication(unittest.TestCase):
    def setUp(self):
        dossier = TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.racine = Path(dossier.name)
        self.base = self.racine / publier.NOM
        self.modifier("""
            CREATE TABLE chiffres (montant INTEGER);
            INSERT INTO chiffres VALUES (10);
            CREATE VIEW total AS SELECT sum(montant) FROM chiffres;
            CREATE INDEX par_montant ON chiffres (montant);
        """)

    def modifier(self, sql):
        with closing(sqlite3.connect(self.base)) as db:
            db.executescript(sql)

    def test_ordre_donnees_et_statistiques_sans_effet(self):
        avant = empreinte_schema(self.base)
        self.modifier("""
            DROP VIEW total;
            CREATE VIEW total AS SELECT sum(montant) FROM chiffres;
            INSERT INTO chiffres VALUES (20);
            ANALYZE;
        """)
        self.assertEqual(empreinte_schema(self.base), avant)

    def test_changement_de_definition_a_nom_constant(self):
        for sql in ("DROP VIEW total; CREATE VIEW total AS SELECT max(montant) FROM chiffres;",
                    "DROP INDEX par_montant; CREATE INDEX par_montant ON chiffres (montant DESC);"):
            with self.subTest(sql=sql):
                avant = empreinte_schema(self.base)
                self.modifier(sql)
                self.assertNotEqual(empreinte_schema(self.base), avant)

    def test_preparation_et_restauration_locale(self):
        publication, sortie = self.racine / "publication", self.racine / "sortie"
        csv = self.racine / "empreintes.csv"
        csv.write_text("table,lignes,sha256\nchiffres,1," + "a" * 64 + "\n", encoding="utf-8")
        with (patch.multiple(publier, RACINE=self.racine, CONSTRUITE=self.racine, SORTIE=publication, PARTIE=128),
              patch.object(publier, "commit", return_value="b" * 40),
              patch("concurrent.futures.ProcessPoolExecutor", ThreadPoolExecutor), redirect_stdout(io.StringIO())):
            publier.main()
        chemin = publication / "publication.json"
        fiche = json.loads(chemin.read_text(encoding="utf-8"))
        self.assertEqual(fiche["base"]["schema_sha256"], empreinte_schema(self.base))

        base = sortie / publier.NOM
        commande = ["telecharger.py", "--depuis", str(publication), "--sortie", str(sortie)]
        with patch("sys.argv", commande), redirect_stdout(io.StringIO()):
            telecharger.main()
            self.assertEqual(base.read_bytes(), self.base.read_bytes())
            self.assertEqual((sortie / "empreintes.csv").read_bytes(), csv.read_bytes())

            fiche["base"]["schema_sha256"] = "0" * 64
            chemin.write_text(json.dumps(fiche), encoding="utf-8")
            base.write_bytes(b"ancienne base")
            with self.assertRaisesRegex(SystemExit, "schéma SQL"):
                telecharger.main()
            self.assertEqual(base.read_bytes(), b"ancienne base")
            self.assertFalse((sortie / (publier.NOM + ".partiel")).exists())

            del fiche["base"]["schema_sha256"]  # Publication antérieure au contrôle du schéma.
            chemin.write_text(json.dumps(fiche), encoding="utf-8")
            telecharger.main()
            self.assertEqual(base.read_bytes(), self.base.read_bytes())


if __name__ == "__main__":
    unittest.main()
