"""Comportement de la veille hors réseau et couverture de la relecture des chiffres."""

import io
import unittest
import urllib.error
import xml.etree.ElementTree as ET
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


class TestBudgetEtat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.copie = next(f for f in lire("tables/fichiers.csv") if f["source_id"] == "insee.bdm-comptes-etat")
        cls.archive = (BASE / cls.copie["chemin"]).read_bytes()

    def setUp(self):
        self.xml = ET.fromstring(self.archive)
        self.jeu = self.xml.find("{*}DataSet")
        self.series = {s.get("IDBANK"): s for s in self.jeu}

    def verifier(self):
        with patch.object(veille.time, "sleep"), \
                patch.object(veille, "telecharger", return_value=(ET.tostring(self.xml), "application/xml")):
            return veille.surveiller_fichiers([self.copie])

    def test_cumuls_de_decembre_archives(self):
        series = veille.cumuls_etat(self.archive)
        self.assertEqual(len(series), 4)
        self.assertEqual([len(s) for s in series.values()], [212] * 4)
        self.assertEqual([series[c]["2016-12"][0] for c in sorted(series)], [-68979, 379818, 304019, 6819])
        self.assertEqual(veille.variation_etat(self.archive, self.archive)[0], (0, 0, 0))

    def test_revisions_statuts_ajouts_et_retraits_distincts(self):
        recettes = self.series["001717257"]
        recettes.set("TITLE_FR", "Texte externe | ligne indésirable")
        recettes.find("{*}Obs[@TIME_PERIOD='2016-12']").set("OBS_VALUE", "303967")
        recettes.find("{*}Obs[@TIME_PERIOD='2017-12']").set("OBS_QUAL", "PROV")
        recettes.find("{*}Obs[@TIME_PERIOD='2018-12']").set("OBS_STATUS", "E")
        depenses = self.series["001717256"]
        depenses.remove(depenses.find("{*}Obs[@TIME_PERIOD='2010-12']"))
        solde = self.series["001717255"]
        ET.SubElement(solde, "Obs", TIME_PERIOD="2030-12", OBS_VALUE="-1000", OBS_QUAL="PROV", OBS_STATUS="A")
        constats = self.verifier()
        self.assertEqual(constats["fichiers"][0]["variation"], (1, 1, 1))
        texte = veille.rapport(constats, 1)
        self.assertIn("Recettes avant prélèvements sur recettes | — | — | 2016-12 | 2017-12, 2018-12 |", texte)
        self.assertIn("| 2016 | Recettes avant prélèvements sur recettes | 304 019 (définitif, A) | "
                      "303 967 (définitif, A) |", texte)
        self.assertIn("313 589 (définitif, A) | 313 589 (provisoire, A)", texte)
        self.assertIn("313 815 (définitif, A) | 313 815 (définitif, E)", texte)
        self.assertIn("425 691 (définitif, A) | — |", texte)
        self.assertIn("| 2030 | Solde général d'exécution | — | −1 000 (provisoire, A) |", texte)
        self.assertNotIn("Texte externe", texte)
        self.assertEqual(len(veille.commandes(constats)), 1)

    def test_un_nouveau_mois_ne_revise_pas_les_exercices_anterieurs(self):
        for serie in self.series.values():
            ET.SubElement(serie, "Obs", TIME_PERIOD="2030-01", OBS_VALUE="0", OBS_QUAL="PROV", OBS_STATUS="A")
        constats = self.verifier()
        self.assertEqual(constats["fichiers"][0]["variation"], (4, 0, 0))
        texte = veille.rapport(constats, 1)
        self.assertEqual(texte.count("| 2030-01 | — | — | — |"), 4)
        self.assertIn("Les cumuls de décembre et leurs statuts sont inchangés", texte)

    def test_format_ou_observation_invalide_bloque_la_proposition(self):
        serie = self.series["001717257"]
        obs = serie.find("{*}Obs")
        for element, cle, valeur in [
                (serie, "IDBANK", "001717255"), (serie, "IDBANK", "999999999"), (serie, "INDICATEUR", "DEP"),
                (serie, "FREQ", "A"), (serie, "NATURE", "ENCOURS"), (serie, "UNIT_MEASURE", "POURCENT"),
                (serie, "UNIT_MULT", "9"), (serie, "DECIMALS", "1"), (serie, "REF_AREA", "inconnu"),
                (serie, "LAST_UPDATE", "date inconnue"), (obs, "TIME_PERIOD", "2026-13"), (obs, "TIME_PERIOD", ""),
                (obs, "OBS_VALUE", "NaN"), (obs, "OBS_VALUE", "Infinity"), (obs, "OBS_VALUE", ""),
                (obs, "OBS_STATUS", "A | texte distant"), (obs, "OBS_QUAL", "inconnue")]:
            with self.subTest(cle=cle, valeur=valeur):
                ancienne = element.get(cle)
                element.set(cle, valeur)
                constats = self.verifier()
                element.set(cle, ancienne)
                texte = veille.rapport(constats, 1)
                self.assertIn("contenu non vérifiable", texte)
                self.assertNotIn("texte distant", texte)
                self.assertFalse(veille.commandes(constats))
        self.jeu.remove(serie)
        self.assertFalse(veille.commandes(self.verifier()))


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
