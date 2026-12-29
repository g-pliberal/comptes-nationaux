"""Vérification des communes bénéficiaires d'une subvention, sans réattribution des montants."""

import io
import sqlite3
import unittest
from contextlib import closing
from decimal import Decimal
from unittest.mock import patch

import construire
import importer_ofgl_collectivites as ofgl
import importer_subventions as subventions
from commun import lire


def projet(insee, siren, type_="commune"):
    return {"beneficiaire_type": type_, "beneficiaire_code_insee": insee, "beneficiaire_siren": siren}


class TestBeneficiaire(unittest.TestCase):
    def setUp(self):
        self.fiches = {"200055408": {"insee": "12021", "lbudg": "LE-BAS-SEGALA"},
                       "211201900": {"insee": "12190", "lbudg": "PREVINQUIERES"},
                       "217500016": {"insee": "75056", "lbudg": "VILLE DE PARIS"}}

    def verifier(self, ligne):
        return subventions.verifier_beneficiaire(ligne, self.fiches, subventions.index_communes(self.fiches))

    def test_conflit_sans_correction_de_la_source(self):
        ligne = dict(projet("12021", "211201900"), beneficiaire_nom="LE BAS SEGALA", montant=Decimal("64000"))
        original = ligne.copy()
        self.assertEqual(self.verifier(ligne), ("conflit", "200055408", "12190"))
        self.assertEqual(ligne, original)

    def test_code_de_l_exercice_et_non_code_actuel(self):
        self.fiches["210123456"] = {"insee": "01042", "com_code": "01043"}
        self.assertEqual(self.verifier(projet("01042", "210123456")), ("concordant", "210123456", "01042"))
        self.assertEqual(self.verifier(projet("01043", "210123456")), ("inconnu", "", "01042"))

    def test_identifiants_corses_et_espaces(self):
        self.fiches["212000400"] = {"insee": "2A004"}
        self.assertEqual(self.verifier(projet(" 2A004 ", "212000400 ")), ("concordant", "212000400", "2A004"))

    def test_non_commune(self):
        self.assertEqual(self.verifier(projet("12021", "211201900", "epci")), ("hors_champ", "", ""))

    def test_codes_absents_ou_invalides_meme_si_le_nom_est_connu(self):
        for insee, siren in [("75000", ""), ("", "217500016"), ("PARIS", "217500016"), ("75056", "2175")]:
            with self.subTest(insee=insee, siren=siren):
                ligne = dict(projet(insee, siren), beneficiaire_nom="VILLE DE PARIS")
                self.assertEqual(self.verifier(ligne), ("incomplet", "", ""))

    def test_code_inconnu_ne_suffit_pas_a_conclure(self):
        self.assertEqual(self.verifier(projet("75000", "217500016")), ("inconnu", "", "75056"))
        self.assertEqual(self.verifier(projet("75056", "200000000")), ("inconnu", "217500016", ""))
        self.assertEqual(self.verifier(projet("48095", "214800955")), ("inconnu", "", ""))

    def test_code_partage_non_rapproche_dans_les_deux_sens(self):
        self.fiches["200000000"] = {"insee": "12021"}
        self.assertEqual(self.verifier(projet("12021", "")), ("ambigu", "", ""))
        self.assertEqual(self.verifier(projet("12021", "211201900")), ("ambigu", "", "12190"))
        self.assertEqual(self.verifier(projet("12190", "200055408")), ("ambigu", "211201900", "12021"))

    def test_liste_ofgl_absente(self):
        for fiches in (None, {}):
            with self.subTest(fiches=fiches):
                self.fiches = fiches
                self.assertEqual(self.verifier(projet("12021", "211201900")), ("sans_referentiel", "", ""))

    def test_vue_sqlite_preserve_la_source_et_ecarte_les_cles_incertaines(self):
        self.fiches["200000000"] = {"insee": "75056"}
        # Le numéro est celui de l'enregistrement CSV, même après un intitulé sur deux lignes.
        texte = ";".join(subventions.ENTETE) + """
2025;DETR;119;commune;211201900;012;Le Bas Ségala;12021;"Ancienne
forge";80000;64000;0,8
2025;DETR;119;commune;217500016;075;Paris;75056;École;1000;400;0,4
2025;DETR;119;commune;200055408;012;Le Bas Ségala;12021;École;1000;300;0,3
2025;DETR;119;epci;200000001;012;Groupement;;École;1000;200;0,2
2025;DETR;119;commune;;012;Prévinquières;12190;École;1000;100;0,1
"""
        fichier = {"id": "test", "source_id": subventions.SOURCE, "chemin": "test.csv"}
        with patch.object(subventions, "ouvrir_copie", return_value=io.BytesIO(texte.encode())), \
                patch.object(ofgl, "collectivites", return_value=(self.fiches, len(self.fiches))):
            [(table, lignes)] = construire.lot_subventions(fichier, 1, {"id": "communes"})
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE fichiers_subventions (exercice, version, fichier_id);
                INSERT INTO fichiers_subventions VALUES ('2025', '2026-07-24', 'test');
                CREATE TABLE dispositifs_subventions (dispositif, libelle, programme);
                INSERT INTO dispositifs_subventions VALUES ('DETR', 'Équipement', '119');
            """)
            colonnes = ", ".join(f"{nom} {type_}" for nom, type_ in construire.SUBVENTIONS)
            db.execute(f"CREATE TABLE {table} ({colonnes})")
            db.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(construire.SUBVENTIONS))})", lignes)
            db.executescript(construire.VUES)
            projets = db.execute("""SELECT ligne_source, controle_commune, beneficiaire, commune, siren, nom, subvention
                                    FROM v_subventions_investissement ORDER BY ligne_source""").fetchall()
        self.assertEqual(projets, [
            (2, "conflit", None, "12021", "211201900", "Le Bas Ségala", 64000),
            (3, "ambigu", None, "75056", "217500016", "Paris", 400),
            (4, "concordant", "12021", "12021", "200055408", "Le Bas Ségala", 300),
            (5, "hors_champ", "200000001", None, "200000001", "Groupement", 200),
            (6, "incomplet", "12190", "12190", None, "Prévinquières", 100),
        ])


class TestArchivesSubventions(unittest.TestCase):
    def test_conflits_2025(self):
        # Désigner les deux copies exactes pour que les éditions suivantes n'invalident pas le contrôle.
        fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
        exercice, lignes = subventions.projets(fichiers["dgcl.subventions-investissement@2026-11-16-79b4ca5c"])
        fiches, _ = ofgl.collectivites(fichiers["ofgl.base-communes-consolidee@2026-10-23-1395d417"])
        self.assertEqual(exercice, "2025")
        par_insee = subventions.index_communes(fiches)
        conflits = [l for l in lignes if subventions.verifier_beneficiaire(l, fiches, par_insee)[0] == "conflit"]
        self.assertEqual(len(conflits), 112)
        self.assertEqual(sum(l["montant"] for l in conflits), Decimal("6278357"))
        self.assertEqual(sum(l["montant"] for l in lignes), Decimal("1726006323"))


if __name__ == "__main__":
    unittest.main()
