"""Relire les exécutions du budget général dans les rapports budgétaires de la Cour des comptes.

On compare les flux nets, fonds de concours compris, et le solde hors comptes spéciaux et budgets annexes.
Les rapports archivés ne couvrent pas tous les exercices sous cette présentation. En particulier, le rapport
sur 2012 retraite l'année 2010 et celui sur 2015 retranche les fonds de concours. La certification des comptes
porte sur la comptabilité générale et ne remplace pas ces tableaux d'exécution budgétaire.
"""

import re
from decimal import Decimal
from typing import NamedTuple

from commun import BASE, empreinte, lire, lire_pdf, texte_pdf


class Tableau(NamedTuple):
    fichier_id: str
    page: int  # Numéro de la page dans le PDF, à partir de 1.
    entete: str  # Titre, unité et en-tête des colonnes, dans l'ordre de lecture du PDF.
    colonnes: tuple[str | None, ...]  # None pour les prévisions, variations et exercices non retenus.
    lignes: tuple[str, str, str]  # Le signe # désigne les montants, parfois au milieu du libellé.
    milliards: bool = False


ANCIENNES = ("Recettes nettes #", "Dépenses nettes #", "Solde hors comptes spéciaux #")
RECETTES = "Recettes nettes (f = a + b + c + d + e) #"
SOLDE = "Solde du budget général (j = f - i) #"

TABLEAUX = (
    Tableau("ccomptes.rbde-2009@2026-11-02-fd260bb1", 14,
            "Tableau n°1: Le solde du budget de l’Etat En Md€ 2006 2007 2008 2009 Exécution LFI+LFR Exécution",
            ("2006", "2007", "2008", None, "2009"), ANCIENNES, milliards=True),
    # L'en-tête « 2012-2011 » de la troisième colonne est sur deux lignes autour des autres années.
    Tableau("ccomptes.rbde-2013@2026-11-02-7b51b725", 22,
            "Comparaison des variations du solde du budget de l’État des exercices 2012 et 2013 (en Md€) "
            "2012- En exécution 2011 2012 2013 2013-12 2011",
            ("2011", "2012", None, "2013", None), ANCIENNES, milliards=True),
    Tableau("ccomptes.rbde-2014@2026-11-02-d25ae2bb", 20,
            "Tableau n° 3 : évolution du solde du budget de l’État entre 2012 et 2014 (en Md€) "
            "En exécution en Md€ 2012 2013 2013-12 2014 2014-13",
            (None, None, None, "2014", None), ANCIENNES, milliards=True),
    Tableau("ccomptes.rbde-2021@2026-11-02-ee21bab8", 24,
            "Tableau n° 1 : formation du solde budgétaire 2021 (en M€) Exécution PLF LFR LFR 1 LFR 2 Exécution "
            "En M€ 2020 2021 2021 2021 2021 2021",
            ("2020", None, None, None, None, "2021"),
            ("Recettes nettes (f= a + b + c + d + e) (après PSR # et y compris fonds de concours et attributions de produits)",
             "Dépenses nettes du budget général (i= g + h) # (y compris fonds de concours et attributions de produits)",
             "Solde du budget général # (j = f-i)")),
    Tableau("ccomptes.rbde-2022@2026-11-02-ec94973d", 28,
            "Tableau n° 1 : formation du solde budgétaire 2022 (en M€) Exécution Exécution "
            "En M€ LFI 2022 LFR1 2022 LFR2 2022 2021 2022",
            (None, None, None, None, "2022"),
            (RECETTES, "Dépenses nettes du budget général (i= g + h) # (y compris fonds de concours et att. de produits)",
             SOLDE)),
    # Le rapport 2023 reclasse les remboursements d'impôts locaux de 2022. Écarter cette colonne retraitée.
    Tableau("ccomptes.rbde-2023@2026-11-02-011f4434", 28,
            "Tableau n° 1 : formation du solde budgétaire 2023 (en M€) Exécution Exécution LFI 2023 LFG 2023 2022* 2023",
            (None, None, None, "2023"),
            (RECETTES, "Dépenses nettes du budget général (i= g + h) # (y compris fonds de concours et attrib. de produits)",
             SOLDE)),
    # Le rapport 2025 redonne 2024 en M€ sans la contradiction entre le titre et l'unité du tableau de 2024.
    Tableau("ccomptes.rbde-2025@2026-11-02-fdc6127d", 30,
            "Tableau n° 3 : solde budgétaire de l’État en 2025 (M€) Exécution Exécution "
            "Exécution LFI LFG Exécution 2025 / En M€ 2025 /LFI 2024 2025 2025** 2025 exécution 2025 2024",
            ("2024", None, None, "2025", None, None),
            ("Recettes nettes # (f = a + b + c + d + e)", "Dépenses nettes du budget général # (i = g + h)", SOLDE)),
)


def lire_tableau(tableau, texte):
    """Vérifier l'en-tête et chaque ligne complète, y compris le nombre et le format des colonnes ignorées."""
    origine = f"{tableau.fichier_id}, page {tableau.page}"
    if tableau.milliards:
        nombre, facteur, marge = r"[+-]?[0-9]{1,3},[0-9]{2}", 1000, Decimal(5)
    else:
        nombre, facteur, marge = r"-? ?[0-9]{1,3} [0-9]{3}", 1, Decimal("0.5")
    montants = " ".join(f"({nombre})" for _ in tableau.colonnes)

    def unique(modele):
        # Le texte d'une cellule de titre ou de libellé peut courir sur plusieurs lignes.
        motif = r"[ \n]".join(montants if mot == "#" else re.escape(mot) for mot in modele.split())
        trouves = list(re.finditer(f"^{motif}$", texte, re.MULTILINE))
        if len(trouves) != 1:
            raise ValueError(f"{origine} : {len(trouves)} correspondances pour « {modele} »")
        return trouves[0]

    fin = unique(tableau.entete).end()
    lignes = []
    for libelle in tableau.lignes:
        ligne = unique(libelle)
        if ligne.start() < fin:
            raise ValueError(f"{origine} : ordre inattendu pour « {libelle} »")
        fin = ligne.end()
        lignes.append([Decimal(m.replace(" ", "").replace(",", ".")) * facteur for m in ligne.groups()])
    for annee, recettes, depenses, solde in zip(tableau.colonnes, *lignes, strict=True):
        if annee is not None:
            if abs(recettes - depenses - solde) > 3 * marge:
                raise ValueError(f"{origine} : solde incohérent pour {annee}")
            yield annee, (tableau.fichier_id, tableau.page, recettes, depenses, solde, marge)


def executions():
    """Année → (copie, page PDF, recettes, dépenses, solde, demi-unité d'arrondi), montants en millions d'euros."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    resultats = {}
    for tableau in TABLEAUX:
        fichier = fichiers.get(tableau.fichier_id)
        if not fichier or fichier["source_id"] != tableau.fichier_id.split("@")[0]:
            raise ValueError(f"Copie de la Cour des comptes introuvable : {tableau.fichier_id}")
        chemin = BASE / fichier["chemin"]
        if empreinte(chemin) != fichier["sha256"] or not tableau.fichier_id.endswith(fichier["sha256"][:8]):
            raise ValueError(f"Copie de la Cour des comptes modifiée : {tableau.fichier_id}")
        pages = lire_pdf(chemin, seules={tableau.page}, cellules=True)
        texte = "\n".join(texte_pdf(ligne) for _, ligne in pages[tableau.page - 1])
        for annee, resultat in lire_tableau(tableau, texte):
            if annee in resultats:
                raise ValueError(f"Deux exécutions de la Cour des comptes pour {annee}")
            resultats[annee] = resultat
    return resultats
