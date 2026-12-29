"""Comportement de la veille hors réseau et couverture de la relecture des chiffres."""

import io
import unittest
import urllib.error
from unittest.mock import patch

import surveiller as veille
import valider
from commun import BASE, lire


def sdmx(donnees):
    observations = "".join(f'<Obs TIME_PERIOD="{p}" OBS_VALUE="{v}"/>' for p, v in donnees.items())
    return f'<DataSet><Series IDBANK="01">{observations}</Series></DataSet>'.encode()


class TestVeille(unittest.TestCase):
    def setUp(self):
        self.copie = {"source_id": "insee.serie", "url": "https://exemple.invalid/test.xml", "id": "test",
                      "chemin": "test.xml", "octets": "100", "sha256": "0" * 64}
        self.avant = sdmx({"2020": 10, "2021": 11, "2022": 12})
        pause = patch.object(veille.time, "sleep")
        pause.start()
        self.addCleanup(pause.stop)

    def verifier(self, recu):
        with patch.object(veille, "telecharger", return_value=(recu, "application/xml")), \
                patch.object(veille, "ouvrir_copie", return_value=io.BytesIO(self.avant)):
            return veille.surveiller_fichiers([self.copie])

    def test_evolution_des_valeurs_par_serie_et_periode(self):
        constats = self.verifier(sdmx({"2021": 11.0, "2022": 12.5, "2023": 13, "2024": 14}))
        self.assertEqual(constats["fichiers"][0]["variation"], (2, 1, 1))
        self.assertIn("| `test` | 2 | 1 | 1 |", veille.rapport(constats, 1))
        self.assertFalse(veille.rapport(self.verifier(self.avant), 1))

    def test_classeur_archive_inchange(self):
        copie = next(f for f in lire("tables/fichiers.csv") if f["source_id"] == "insee.t7301")
        xlsx = (BASE / copie["chemin"]).read_bytes()
        self.assertEqual(veille.variation_insee(copie["chemin"], xlsx, xlsx), (0, 0, 0))

    def test_page_derreur_a_la_place_de_la_serie(self):
        constats = self.verifier(b"<html>Indisponible</html>")
        self.assertIn("contenu non vérifiable", veille.rapport(constats, 1))
        self.assertFalse(veille.commandes(constats))

    def test_sdmx_cle_absente_ou_dupliquee(self):
        serie = sdmx({"2020": 1})
        for invalide in (serie.replace(b'IDBANK="01"', b''), serie.replace(b'TIME_PERIOD="2020"', b''),
                         serie.replace(b'</Series>', b'<Obs TIME_PERIOD="2020" OBS_VALUE="2"/></Series>'),
                         serie.replace(b'</DataSet>', b'<Series IDBANK="01"/></DataSet>')):
            with self.subTest(xml=invalide):
                constats = self.verifier(invalide)
                self.assertIn("contenu non vérifiable", veille.rapport(constats, 1))
                self.assertFalse(veille.commandes(constats))

    def test_source_muette_seule_ne_donne_pas_un_rapport_vide(self):
        with patch.object(veille, "telecharger", side_effect=TimeoutError) as telecharger:
            constats = veille.surveiller_fichiers([self.copie])
        telecharger.assert_called_once_with(self.copie["url"], veille.ESSAIS, veille.DELAI)
        rapport = veille.rapport(constats, 1)
        self.assertIn("Vérification incomplète", rapport)
        self.assertIn(self.copie["url"], rapport)
        self.assertNotIn("archiver.py", rapport)
        self.assertFalse(veille.commandes(constats))

    def test_disparition_et_indisponibilite_sont_distinctes(self):
        absente = urllib.error.HTTPError(self.copie["url"], 404, "absente", {}, None)
        with patch.object(veille, "telecharger", side_effect=[absente, TimeoutError]):
            constats = veille.surveiller_fichiers([self.copie, dict(self.copie, url="https://exemple.invalid/b")])
        self.assertEqual(len(constats["muettes"]), 1)
        self.assertEqual(len(constats["disparues"]), 1)
        self.assertIn("erreur HTTP 404", veille.rapport(constats, 2))

    def test_dates_du_portail(self):
        url = "https://data.ofgl.fr/api/explore/v2.1/catalog/datasets/exemple/exports/csv"
        copie = dict(self.copie, url=url, mis_a_jour_source="2026-01-05")
        for date, nature in [("2026-01-06", "jeux"), ("inconnue", "muettes"), ("2026-01-04", None)]:
            with self.subTest(date=date), patch.object(veille, "fiche_du_jeu",
                                                       return_value={"metas": {"default": {"modified": date}}}):
                constats = veille.surveiller_portail("data.ofgl.fr", [copie], {})
                self.assertEqual([k for k, v in constats.items() if v], [nature] if nature else [])

    def test_seule_la_piece_jointe_de_la_drees_a_change(self):
        portail = "data.drees.solidarites-sante.gouv.fr"
        jeu = f"https://{portail}/api/explore/v2.1/catalog/datasets/exemple/"
        export = dict(self.copie, url=jeu + "exports/csv", mis_a_jour_source="2026-01-05")
        jointe = dict(self.copie, url=jeu + "attachments/a.xlsx", telecharge_le="2026-01-07")
        fiche = {"metas": {"default": {"modified": "2026-02-01", "data_processed": "2026-01-05"}}}
        with patch.object(veille, "fiche_du_jeu", return_value=fiche):
            constats = veille.surveiller_portail(portail, [export, jointe], {})
        self.assertEqual(constats["jeux"][0]["copies"], [jointe])
        self.assertIn("1 sur 2 | 2026-02-01", veille.rapport(constats, 2))


class TestRelecture(unittest.TestCase):
    def test_format_sans_lecteur_bloque_la_validation(self):
        fichier = {"id": "A", "chemin": "nouveau.format"}
        ligne = {"fichier_id": "A", "nature": "publie", "emplacement": "ligne=1"}
        with patch.object(valider, "lire", return_value=[ligne, ligne, dict(ligne, nature="calcule")]), \
                patch.object(valider, "copie_presente", return_value=True):
            erreurs, relus = valider.relire_valeurs("table.csv", {"A": fichier})
        self.assertEqual(relus, 0)
        self.assertEqual(len(erreurs), 1)
        self.assertIn("table.csv, A : 2 chiffre(s) publié(s) sans lecteur", erreurs[0])


if __name__ == "__main__":
    unittest.main()
