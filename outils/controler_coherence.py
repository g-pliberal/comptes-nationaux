#!/usr/bin/env python3
"""Contrôle la cohérence des chiffres enregistrés et écrit controles/coherence.md et les alertes sur les subventions.

    python3 outils/controler_coherence.py

Le contrôle de la base (valider.py) garantit que chaque chiffre est celui de sa source. Celui-ci
vérifie ce que disent les sources elles-mêmes :
1. les sommes comptables (un total égale la somme de ses composantes) ;
2. les ventilations par fonction (l'ensemble égale la somme des fonctions, chaque fonction celle de ses
   groupes ; pour le budget de l'État, chaque mission celle de ses programmes) ;
3. l'additivité des sous-secteurs, pour les soldes, les prélèvements obligatoires, la dette et les dépenses
   consolidées de l'ensemble, et pour tous les montants des comptes complets, et celle des niveaux de collectivités
   locales, pour tous leurs montants et leurs nombres de budgets, et celle des catégories d'organismes et de
   collectivités dans leurs décomptes ;
4. les passerelles entre tableaux qui présentent autrement les mêmes grandeurs, dont les grandeurs que la
   consolidation des comptes des collectivités locales laisse inchangées, la dette trimestrielle contre la dette de fin
   d'année, et les comptes complets contre les dépenses et recettes ;
5. les ratios, qu'on doit retrouver à partir de leur dénominateur ;
6. les écarts entre sources pour une même grandeur ;
7. les comptes de chaque collectivité : montant consolidé, identités comptables de chacune, comptes d'une même
   collectivité dans deux jeux de données, somme des collectivités contre les totaux publiés, et chaque
   département et chaque région contre sa fiche de la DGCL ;
8. les flux entre administrations : ce que l'une déclare verser à une autre contre ce que celle-ci déclare
   recevoir, pour la dotation globale de fonctionnement que l'État notifie à chaque collectivité et pour les
   contributions des départements aux SDIS ;
9. les dépenses de chaque département par fonction : chaque fonction contre la somme de ses sous-fonctions,
   les identités comptables dans chaque fonction, et les fonctions réunies contre les comptes consolidés ;
10. la fiscalité directe locale de chaque commune : le produit de chaque taxe contre sa base multipliée par son
   taux, le taux net contre le taux voté, et la taxe d'enlèvement des ordures ménagères recensée contre celle des
   comptes ;
11. le recensement des éléments d'imposition de la DGFiP : le produit de chaque imposition contre sa base
   multipliée par son taux, la base simplifiée de l'OFGL contre le recensement dont elle est tirée, commune par
   commune, le produit de chaque taxe et de chaque niveau qui perçoit, et la taxe d'enlèvement des ordures
   ménagères recensée de chaque niveau contre celle de ses comptes ; ce que l'État verse à chaque collectivité
   d'après le même recensement : l'équilibre du fonds de garantie des ressources, les fractions de TVA d'une année à
   l'autre, et chaque collectivité contre les comptes de gestion que publie la DGCL et ses comptes individuels ; la TVA
   de chaque région, d'après l'OFGL et ses comptes individuels, et la part qui remplace sa dotation globale de
   fonctionnement ; les subventions d'investissement de l'État (DETR, DSIL, DPV, DSID), projet par projet, d'après la
   DGCL, les répétitions et la concordance des noms et codes des communes avec la liste de l'OFGL de l'exercice ;
12. les organismes publics : les listes et décomptes officiels des unités publiques, de l'Insee et de la DGCL, contre
   les unités dont la base a les comptes une à une ;
13. les comptes individuels de la DGFiP : les identités que leurs maquettes énoncent, collectivité par collectivité, et
   chaque collectivité contre ses comptes de l'OFGL, pour les agrégats de même objet ;
14. les balances des comptes de l'État : l'équilibre de chacune, celui des engagements hors bilan, et le bilan et le
   compte de résultat qu'on en tire contre ceux des projets de loi d'approbation des comptes, ligne par ligne ;
15. la dette négociable de l'État : son encours de chaque mois contre les variations publiées avec lui, le tableau de
   financement des projets de loi d'approbation des comptes et les titres négociables de la balance et du bilan ;
16. les comptes de la protection sociale de la DREES : les prestations de chaque groupe de secteurs dans son classeur
   contre celles de ses secteurs dans l'export, et l'écart de l'ensemble des régimes contre le double compte d'un
   secteur ;
17. le budget voté contre le budget exécuté : les crédits qu'ouvre chaque loi de finances initiale, au total et mission
   par mission, contre les dépenses et les engagements que présente le projet de loi d'approbation des comptes de l'année ;
18. les recettes votées et le solde voté : les recettes qu'évalue chaque loi de finances initiale et les soldes que
   fixe son article d'équilibre, contre ceux que présente le projet de loi d'approbation des comptes de l'année, au total et
   compte par compte ;
19. le financement voté : le besoin de financement et les émissions de dette que prévoit chaque loi de finances
   initiale, et le plafond qu'elle fixe à la variation de la dette négociable à plus d'un an, contre le tableau de
   financement que présente le projet de loi d'approbation des comptes de l'année ;
20. les plafonds d'emplois votés : celui des emplois de l'État que fixe l'article d'équilibre de chaque loi de finances
   initiale, contre sa répartition par ministère et par budget annexe, et ceux des opérateurs, des établissements à
   autonomie financière et des autorités publiques indépendantes ;
21. les lois de finances rectificatives : les crédits qu'ouvre et qu'annule chacune, ajoutés à ceux de la loi de finances
   initiale, contre les dépenses et les engagements que présente le projet de loi d'approbation des comptes de l'année, et leurs
   missions et programmes contre ceux de la loi initiale et du projet d'approbation des comptes ;
22. les dépenses fiscales : le coût que chiffre chaque tome II des « Évaluations des voies et moyens », au total et par
   impôt, d'un tome au suivant, et face aux recettes fiscales nettes que présente le projet de loi d'approbation des comptes ;
23. les niches sociales : dans les annexes des projets de loi de financement et d'approbation des comptes de la
   sécurité sociale, chaque titre contre la somme des mesures rangées sous lui, une édition contre l'autre, et le coût
   réalisé face aux recettes des régimes obligatoires de base ;
24. les engagements hors bilan de l'État : dans le tableau du compte général que reproduit la Cour des comptes, chaque
   ligne contre celles qui en dépendent, et le tableau contre les indicateurs des balances des comptes de l'État.

Un écart n'est signalé que s'il dépasse ce que peuvent expliquer les arrondis de publication : la
demi-unité de la dernière décimale de chaque valeur en jeu, ou l'unité entière pour une source qui tronque
ses montants ; un nombre (de budgets) n'est pas arrondi. Une incohérence trouvée ici n'est pas une
erreur de la base : c'est un constat sur la source, publié tel quel. Le rapport ne contient aucune date
d'exécution, pour qu'un rapport à jour ne change pas.
"""

import collections
import concurrent.futures
import copy
import decimal
import itertools
import math
import multiprocessing
import os
import re

import formules_ofgl
import importer_balances_collectivites as balances_collectivites
import importer_balances_etat as balances
import importer_comptes_individuels as individuels
import importer_drees_cps as cps
import importer_lois_rectificatives as rectificatives
import importer_ofgl_collectivites as ofgl
import importer_organismes as organismes
import importer_rei as rei
import importer_subventions as subventions
import versements_rei
from commun import RACINE, ecrire, en_parallele, lire, ressources_chiffres

RAPPORT = RACINE / "controles" / "coherence.md"

# Identités comptables : total = somme signée des composantes. Viennent d'abord celles des tableaux 3.201
# à 3.214 de l'Insee, puis celle de ses tableaux de dépenses par fonction (3.301 à 3.306), enfin celles de
# ses tableaux de prélèvements obligatoires (3.216 et 3.217).
IDENTITES = [
    ("INSEE_APU.DEP_FONCTIONNEMENT", ["SEC2010.P2", "SEC2010.D1PAY", "SEC2010.D29PAY", "SEC2010.D4_HORS_D41PAY", "SEC2010.D5PAY"]),
    ("INSEE_APU.DEP_PRESTATIONS_TRANSFERTS", ["SEC2010.D62PAY", "SEC2010.D632PAY", "SEC2010.D3PAY", "SEC2010.D73PAY",
                                              "SEC2010.D7_HORS_D73PAY", "SEC2010.D9_HORS_D995PAY"]),
    ("INSEE_APU.DEP_ACTIFS_NON_FINANCIERS", ["SEC2010.P51G", "SEC2010.P52_P53_NP"]),
    ("SEC2010.TE", ["INSEE_APU.DEP_FONCTIONNEMENT", "SEC2010.D41PAY", "INSEE_APU.DEP_PRESTATIONS_TRANSFERTS",
                    "INSEE_APU.DEP_ACTIFS_NON_FINANCIERS"]),
    ("INSEE_APU.DEP_HORS_ELEMENTS_IMPUTES", ["SEC2010.TE", "-SEC2010.D122PAY", "-INSEE_APU.DEP_PRODUCTION_COMPTE_PROPRE",
                                             "-INSEE_APU.DEP_CREDITS_IMPOT"]),
    ("INSEE_APU.REC_PRODUCTION", ["SEC2010.P11", "SEC2010.P12", "INSEE_APU.REC_PAIEMENTS_PARTIELS", "SEC2010.D39REC"]),
    ("INSEE_APU.REC_REVENUS_PROPRIETE", ["SEC2010.D41REC", "SEC2010.D4_HORS_D41REC"]),
    ("INSEE_APU.REC_IMPOTS_COTISATIONS", ["SEC2010.D2REC", "SEC2010.D5REC", "SEC2010.D91REC", "SEC2010.D733REC",
                                          "SEC2010.D61REC", "SEC2010.D995REC"]),
    ("INSEE_APU.REC_AUTRES_TRANSFERTS", ["SEC2010.D73_HORS_D733REC", "SEC2010.D7_HORS_D73REC", "SEC2010.D9_HORS_D91_D995REC"]),
    ("SEC2010.TR", ["INSEE_APU.REC_PRODUCTION", "INSEE_APU.REC_REVENUS_PROPRIETE", "INSEE_APU.REC_IMPOTS_COTISATIONS",
                    "INSEE_APU.REC_AUTRES_TRANSFERTS"]),
    ("INSEE_APU.REC_HORS_ELEMENTS_IMPUTES", ["SEC2010.TR", "-SEC2010.D612REC", "-SEC2010.P12", "-INSEE_APU.REC_CREDITS_IMPOT"]),
    ("SEC2010.B9", ["SEC2010.TR", "-SEC2010.TE"]),
    ("SEC2010.TE", ["SEC2010.D1PAY", "SEC2010.P2", "SEC2010.D29_D5_D8PAY", "SEC2010.D3PAY", "SEC2010.D4PAY", "SEC2010.D62PAY",
                    "SEC2010.D632PAY", "SEC2010.D7PAY", "SEC2010.D9_HORS_D995PAY", "INSEE_APU.DEP_ACTIFS_NON_FINANCIERS"]),
    ("INSEE_PO.IMPOTS_ET_COTISATIONS", ["SEC2010.D211REC", "SEC2010.D212REC", "SEC2010.D214REC", "SEC2010.D291REC",
                                        "SEC2010.D292REC", "SEC2010.D51REC", "SEC2010.D59REC", "SEC2010.D91REC",
                                        "SEC2010.D61REC"]),
    ("SEC2010.D61REC", ["INSEE_PO.COTISATIONS_EFFECTIVES", "SEC2010.D612REC"]),
    ("INSEE_PO.AJUSTEMENT_COTISATIONS_IMPUTEES", ["-SEC2010.D612REC"]),
    ("INSEE_PO.AJUSTEMENT_CREDITS_IMPOT", ["INSEE_PO.AJUSTEMENT_CREDITS_IMPOT_IMPUTES", "INSEE_PO.AJUSTEMENT_CREDITS_IMPOT_RESTITUES"]),
    ("INSEE_PO.AJUSTEMENT_CREDITS_IMPOT_IMPUTES", ["INSEE_PO.CI_IRPP_IMPUTES", "INSEE_PO.CI_IS_IMPUTES"]),
    ("INSEE_PO.AJUSTEMENT_CREDITS_IMPOT_RESTITUES", ["INSEE_PO.CI_IRPP_RESTITUES", "INSEE_PO.CI_IS_RESTITUES"]),
    ("INSEE_PO.PO", ["INSEE_PO.IMPOTS_ET_COTISATIONS", "SEC2010.D995REC", "INSEE_PO.AJUSTEMENT_COTISATIONS_IMPUTEES",
                     "INSEE_PO.AJUSTEMENT_CREDITS_IMPOT"]),
    ("INSEE_PO.PO", ["INSEE_PO.PO_IMPOTS", "INSEE_PO.PO_COTISATIONS"]),
    ("INSEE_PO.TAXE_FONCIERE", ["INSEE_PO.TAXE_FONCIERE_MENAGES", "INSEE_PO.TAXE_FONCIERE_HORS_MENAGES"]),
    ("INSEE_PO.DMTG", ["INSEE_PO.DMTG_DONATIONS", "INSEE_PO.DMTG_SUCCESSIONS"]),
    ("LOLF.RESULTAT_EXECUTION", ["LOLF.SOLDE_BUDGET_GENERAL", "LOLF.SOLDE_COMPTES_SPECIAUX"]),
    ("SEC2010.B9", ["COMPTES_SECU.RESULTAT_COMPTABLE", "INSEE_PASSAGES.SECU_CORRECTIONS"]),
]
# Comptes de chaque opérateur de l'État (importer_operateurs.py) : une case vide y vaut zéro, d'où des composantes
# toutes facultatives. Le solde des autorisations budgétaires se retrouve aussi dans l'équilibre financier.
IDENTITES += [(f"OPERATEURS.{total}_{document}", [f"?OPERATEURS.{c}_{document}" if c[0] != "-" else
                                                  f"?-OPERATEURS.{c[1:]}_{document}" for c in composantes])
              for documents, total, composantes in [
                  (("BP", "CF"), "CR_DEPENSES", ["CR_PERSONNEL", "CR_FONCTIONNEMENT", "CR_INTERVENTIONS"]),
                  (("BP", "CF"), "CR_RECETTES", ["CR_SUBVENTIONS_ETAT", "CR_RESSOURCES_FISCALES", "CR_AUTRES_SUBVENTIONS",
                                                 "CR_RESSOURCES_PROPRES"]),
                  (("BP", "CF"), "EPST_PERSONNEL", ["EPST_PERSONNEL_UNITES", "EPST_PERSONNEL_COMMUNES",
                                                    "EPST_PERSONNEL_SUPPORT"]),
                  (("BP", "CF"), "EPST_FONCTIONNEMENT", ["EPST_FONCTIONNEMENT_UNITES", "EPST_FONCTIONNEMENT_COMMUNES",
                                                         "EPST_FONCTIONNEMENT_SUPPORT"]),
                  (("BP", "CF"), "EPST_INVESTISSEMENT", ["EPST_INVESTISSEMENT_COMMUNES", "EPST_INVESTISSEMENT_SUPPORT"]),
                  (("BP", "CF"), "EPST_RECETTES", ["EPST_SCSP", "EPST_CONTRATS", "EPST_PRODUITS_VALORISES", "EPST_AUTRES"]),
                  (("BI",), "EPST_PERSONNEL", ["EPST_PERSONNEL_UNITES", "EPST_PERSONNEL_COMMUNES",
                                              "EPST_PERSONNEL_SUPPORT", "EPST_PERSONNEL_HORS_AGREGATS"]),
                  (("BI",), "EPST_FONCTIONNEMENT_AE", ["EPST_FONCTIONNEMENT_UNITES_AE", "EPST_FONCTIONNEMENT_COMMUNES_AE",
                                                      "EPST_FONCTIONNEMENT_SUPPORT_AE",
                                                      "EPST_FONCTIONNEMENT_HORS_AGREGATS_AE"]),
                  (("BI",), "EPST_FONCTIONNEMENT_CP", ["EPST_FONCTIONNEMENT_UNITES_CP", "EPST_FONCTIONNEMENT_COMMUNES_CP",
                                                      "EPST_FONCTIONNEMENT_SUPPORT_CP",
                                                      "EPST_FONCTIONNEMENT_HORS_AGREGATS_CP"]),
                  (("BI",), "EPST_INVESTISSEMENT_AE", ["EPST_INVESTISSEMENT_COMMUNES_AE", "EPST_INVESTISSEMENT_SUPPORT_AE",
                                                      "EPST_INVESTISSEMENT_HORS_AGREGATS_AE"]),
                  (("BI",), "EPST_INVESTISSEMENT_CP", ["EPST_INVESTISSEMENT_COMMUNES_CP", "EPST_INVESTISSEMENT_SUPPORT_CP",
                                                      "EPST_INVESTISSEMENT_HORS_AGREGATS_CP"]),
                  (("BI",), "EPST_DEPENSES_AE", ["EPST_PERSONNEL", "EPST_FONCTIONNEMENT_AE", "EPST_INVESTISSEMENT_AE"]),
                  (("BI",), "EPST_DEPENSES_CP", ["EPST_PERSONNEL", "EPST_FONCTIONNEMENT_CP", "EPST_INVESTISSEMENT_CP"]),
                  (("BI",), "EPST_RECETTES", ["EPST_SCSP", "EPST_CONTRATS", "EPST_PRODUITS_VALORISES", "EPST_AUTRES"]),
                  (("BI",), "AB_RECHERCHE_AE", ["AB_RECHERCHE_PERSONNEL", "AB_RECHERCHE_FONCTIONNEMENT_AE",
                                               "AB_RECHERCHE_INVESTISSEMENT_AE"]),
                  (("BI",), "AB_RECHERCHE_CP", ["AB_RECHERCHE_PERSONNEL", "AB_RECHERCHE_FONCTIONNEMENT_CP",
                                               "AB_RECHERCHE_INVESTISSEMENT_CP"]),
                  (("BI",), "AB_DEPENSES_AE", ["AB_PERSONNEL", "AB_FONCTIONNEMENT_AE", "AB_INTERVENTION_AE",
                                              "AB_INVESTISSEMENT_AE", "AB_RECHERCHE_AE"]),
                  (("BI",), "AB_DEPENSES_CP", ["AB_PERSONNEL", "AB_FONCTIONNEMENT_CP", "AB_INTERVENTION_CP",
                                              "AB_INVESTISSEMENT_CP", "AB_RECHERCHE_CP"]),
                  (("BI",), "AB_RECETTES_GLOBALISEES", ["AB_SCSP", "AB_AUTRES_FINANCEMENTS_ETAT", "AB_FISCALITE_AFFECTEE",
                                                       "AB_AUTRES_FINANCEMENTS_PUBLICS", "AB_RECETTES_PROPRES"]),
                  (("BI",), "AB_RECETTES_FLECHEES", ["AB_FINANCEMENTS_ETAT_FLECHES",
                                                    "AB_AUTRES_FINANCEMENTS_PUBLICS_FLECHES",
                                                    "AB_RECETTES_PROPRES_FLECHEES"]),
                  (("BI",), "AB_RECETTES", ["AB_RECETTES_GLOBALISEES", "AB_RECETTES_FLECHEES"]),
                  (("BI",), "AB_SOLDE_BUDGETAIRE", ["AB_RECETTES", "-AB_DEPENSES_CP"]),
                  (("BI",), "AB_SOLDE_BUDGETAIRE", ["EF_EXCEDENT_BUDGETAIRE", "-EF_DEFICIT_BUDGETAIRE"]),
                  (("BI",), "EF_SOUS_TOTAL_BESOINS", ["EF_DEFICIT_BUDGETAIRE", "EF_REMBOURSEMENTS", "EF_TIERS_DECAISSEMENTS",
                                                     "EF_AUTRES_DECAISSEMENTS"]),
                  # L'abondement et le prélèvement sont nets ; leurs parts fléchée et non fléchée, chacune de son côté.
                  (("BI",), "EF_ABONDEMENT_TRESORERIE", ["EF_PRELEVEMENT_TRESORERIE", "EF_ABONDEMENT_FLECHE",
                                                        "EF_ABONDEMENT_NON_FLECHE", "-EF_PRELEVEMENT_FLECHE",
                                                        "-EF_PRELEVEMENT_NON_FLECHE"]),
                  (("BI",), "EF_TOTAL_BESOINS", ["EF_SOUS_TOTAL_BESOINS", "EF_ABONDEMENT_TRESORERIE"]),
                  (("BI",), "EF_SOUS_TOTAL_FINANCEMENTS", ["EF_EXCEDENT_BUDGETAIRE", "EF_EMPRUNTS",
                                                          "EF_TIERS_ENCAISSEMENTS", "EF_AUTRES_ENCAISSEMENTS"]),
                  (("BI",), "EF_TOTAL_FINANCEMENTS", ["EF_SOUS_TOTAL_FINANCEMENTS", "EF_PRELEVEMENT_TRESORERIE"]),
                  (("BI",), "EF_TOTAL_BESOINS", ["EF_TOTAL_FINANCEMENTS"]),
              ] for document in documents]
# Les EPST, dont le tableau des autorisations budgétaires ne donne qu'un solde nul : leurs recettes moins leurs dépenses
# contre l'excédent ou le déficit de leur équilibre financier.
IDENTITES.append(("OPERATEURS.EF_EXCEDENT_BUDGETAIRE_BI", ["OPERATEURS.EPST_RECETTES_BI", "-OPERATEURS.EPST_DEPENSES_CP_BI",
                                                           "?OPERATEURS.EF_DEFICIT_BUDGETAIRE_BI"]))


def _rubrique(total, code_norme):
    """Identité d'un tableau de passage : une rubrique égale la somme des corrections que la table des concepts y range."""
    return total, sorted(c["id"] for c in lire("tables/concepts.csv") if c["code_norme"] == code_norme and c["id"] != total)


# Budget de l'État : article 1er du projet de loi d'approbation des comptes, et situation mensuelle budgétaire.
IDENTITES += [
    ("LOLF.BG_RECETTES_FISCALES_NETTES", ["LOLF.BG_RECETTES_FISCALES_BRUTES", "-LOLF.BG_REMBOURSEMENTS_DEGREVEMENTS"]),
    ("LOLF.BG_RECETTES_NETTES_HORS_FDC", ["LOLF.BG_RECETTES_FISCALES_NETTES", "LOLF.BG_RECETTES_NON_FISCALES"]),
    ("LOLF.BG_RECETTES_NETTES_HORS_PSR", ["LOLF.BG_RECETTES_NETTES_HORS_FDC", "-LOLF.BG_PRELEVEMENTS_SUR_RECETTES"]),
    ("LOLF.BG_RECETTES_NETTES", ["LOLF.BG_RECETTES_NETTES_HORS_PSR", "LOLF.BG_FONDS_DE_CONCOURS_RECETTES"]),
    ("LOLF.BG_DEPENSES_NETTES_HORS_FDC", ["LOLF.BG_DEPENSES_BRUTES_HORS_FDC", "-LOLF.BG_REMBOURSEMENTS_DEGREVEMENTS"]),
    ("LOLF.BG_DEPENSES_NETTES", ["LOLF.BG_DEPENSES_NETTES_HORS_FDC", "LOLF.BG_FONDS_DE_CONCOURS_DEPENSES"]),
    ("LOLF.BG_DEPENSES_BRUTES", ["LOLF.BG_DEPENSES_BRUTES_HORS_FDC", "LOLF.BG_FONDS_DE_CONCOURS_DEPENSES"]),
    ("LOLF.SOLDE_BUDGET_GENERAL", ["LOLF.BG_RECETTES_NETTES", "-LOLF.BG_DEPENSES_NETTES"]),
    ("LOLF.BA_SOLDE_HORS_FDC", ["LOLF.BA_RECETTES_HORS_FDC", "-LOLF.BA_DEPENSES_HORS_FDC"]),
    ("LOLF.BA_FDC_SOLDE", ["LOLF.BA_FDC_RECETTES", "-LOLF.BA_FDC_DEPENSES"]),
    ("LOLF.SOLDE_BUDGETS_ANNEXES", ["LOLF.BA_RECETTES", "-LOLF.BA_DEPENSES"]),
    ("LOLF.CAS_SOLDE", ["LOLF.CAS_RECETTES", "-LOLF.CAS_DEPENSES"]),
    ("LOLF.CCF_SOLDE", ["LOLF.CCF_RECETTES", "-LOLF.CCF_DEPENSES"]),
    ("LOLF.COMPTES_COMMERCE_SOLDE", ["-LOLF.COMPTES_COMMERCE_SOLDE_EN_DEPENSES"]),
    ("LOLF.OPERATIONS_MONETAIRES_SOLDE", ["-LOLF.OPERATIONS_MONETAIRES_SOLDE_EN_DEPENSES"]),
    ("LOLF.COMPTES_COMMERCE_SOLDE", ["LOLF.COMPTES_COMMERCE_SOLDE_EN_RECETTES"]),  # présentation des comptes de 2006
    ("LOLF.OPERATIONS_MONETAIRES_SOLDE", ["LOLF.OPERATIONS_MONETAIRES_SOLDE_EN_RECETTES"]),
    ("LOLF.CS_DEPENSES", ["LOLF.CAS_DEPENSES", "LOLF.CCF_DEPENSES", "LOLF.COMPTES_COMMERCE_SOLDE_EN_DEPENSES",
                          "LOLF.OPERATIONS_MONETAIRES_SOLDE_EN_DEPENSES"]),
    ("LOLF.CS_RECETTES", ["LOLF.CAS_RECETTES", "LOLF.CCF_RECETTES"]),
    ("LOLF.CS_RECETTES", ["LOLF.CAS_RECETTES", "LOLF.CCF_RECETTES", "LOLF.COMPTES_COMMERCE_SOLDE_EN_RECETTES",
                          "LOLF.OPERATIONS_MONETAIRES_SOLDE_EN_RECETTES"]),
    ("LOLF.SOLDE_COMPTES_SPECIAUX", ["LOLF.CS_RECETTES", "-LOLF.CS_DEPENSES"]),
    ("LOLF.RESULTAT_BUDGETAIRE", ["LOLF.SOLDE_BUDGET_GENERAL", "LOLF.SOLDE_BUDGETS_ANNEXES", "LOLF.SOLDE_COMPTES_SPECIAUX"]),
    ("LOLF.SOLDE_BUDGET_GENERAL_HORS_REGULARISATION_PENSIONS",
     ["LOLF.BG_RECETTES_NETTES", "-LOLF.BG_DEPENSES_NETTES_HORS_REGULARISATION_PENSIONS"]),
    ("LOLF.RESULTAT_EXECUTION_HORS_REGULARISATION_PENSIONS",
     ["LOLF.SOLDE_BUDGET_GENERAL_HORS_REGULARISATION_PENSIONS", "LOLF.SOLDE_COMPTES_SPECIAUX"]),
    ("LOLF.RESULTAT_EXECUTION", ["LOLF.BG_RECETTES_AVANT_PSR", "-LOLF.BG_DEPENSES_Y_COMPRIS_PSR",
                                 "LOLF.SOLDE_COMPTES_SPECIAUX"]),
]
# Budgets annexes et comptes spéciaux, compte par compte (articles 5 et 6) : les regroupements de catégories, et le
# solde des comptes de commerce de l'article 1er. Dans ces tableaux, une case vide vaut « rien » (les comptes
# d'affectation spéciale n'ont pas de solde débiteur) : chaque regroupement s'écrit aussi avec chaque partie de ses
# catégories, et la règle des identités prolongées ne garde que la plus complète que la source publie.
def _regroupement(total, composantes):
    return [(total, list(parties)) for n in range(1, len(composantes) + 1)
            for parties in itertools.combinations(composantes, n)]


_A_CREDITS = ["AE_CONSOMMEES", "AE_OUVERTURES", "AE_ANNULATIONS", "DEPENSES", "RECETTES", "CP_OUVERTURES", "CP_ANNULATIONS",
              "SOLDES_DEBITEURS", "SOLDES_CREDITEURS"]
_A_DECOUVERT = ["DEPENSES", "RECETTES", "MAJORATIONS_DECOUVERT", "SOLDES_DEBITEURS", "SOLDES_CREDITEURS"]
for _m in _A_CREDITS:
    IDENTITES += _regroupement(f"LOLF.CS_A_CREDITS_{_m}", [f"LOLF.CAS_{_m}", f"LOLF.CCF_{_m}"])
for _m in _A_DECOUVERT:
    IDENTITES += _regroupement(f"LOLF.CS_A_DECOUVERT_{_m}", [f"LOLF.COMPTES_COMMERCE_{_m}", f"LOLF.OPERATIONS_MONETAIRES_{_m}"])
for _m in ("SOLDES_DEBITEURS", "SOLDES_CREDITEURS"):
    IDENTITES += _regroupement(f"LOLF.CS_ENSEMBLE_{_m}", [f"LOLF.CS_A_CREDITS_{_m}", f"LOLF.CS_A_DECOUVERT_{_m}"])
    IDENTITES += _regroupement(f"LOLF.CS_ENSEMBLE_{_m}", [f"LOLF.CAS_{_m}", f"LOLF.CCF_{_m}", f"LOLF.COMPTES_COMMERCE_{_m}",
                                                          f"LOLF.OPERATIONS_MONETAIRES_{_m}"])
IDENTITES += [("LOLF.COMPTES_COMMERCE_SOLDE", ["LOLF.COMPTES_COMMERCE_RECETTES", "-LOLF.COMPTES_COMMERCE_DEPENSES"])]
# Années où un compte spécial est clos et arrêté à part : les totaux de l'article 6 (hors comptes clos) et ceux des
# comptes clos se rapprochent de l'article 1er.
_CLOS = "_COMPTES_CLOS"
_HORS = "_HORS_COMPTES_CLOS"
IDENTITES += [(f"LOLF.{c}_{m}{_HORS}", [f"LOLF.{c}_{m}", f"-LOLF.{c}_{m}{_CLOS}"])
              for c in ("CAS", "CCF") for m in ("DEPENSES", "RECETTES")]  # l'article 1er ne donne que ces totaux
IDENTITES += [(f"LOLF.CS_A_CREDITS_{m}{_HORS}", [f"LOLF.CAS_{m}", f"LOLF.CCF_{m}", f"-LOLF.CS_A_CREDITS_{m}{_CLOS}"])
              for m in ("DEPENSES", "RECETTES")]
IDENTITES += [("LOLF.COMPTES_COMMERCE_SOLDE", [f"LOLF.COMPTES_COMMERCE_RECETTES{_HORS}", f"-LOLF.COMPTES_COMMERCE_DEPENSES{_HORS}",
                                              f"LOLF.COMPTES_COMMERCE_RECETTES{_CLOS}", f"-LOLF.COMPTES_COMMERCE_DEPENSES{_CLOS}"])]

# Articles liminaire, 2 et 3 des projets de loi d'approbation des comptes : financement, compte de résultat et bilan
# de l'État, soldes structurel et effectif. Leurs lignes changent d'une année à l'autre et une case vide y vaut
# « rien » : une composante marquée « ? » peut manquer. Une identité ne s'applique pas quand la source publie une
# composante marquée « ! », qui réunit alors certaines des autres.
def _facultatives(prefixe, total, composantes, exclues=()):
    return (prefixe + total, ["?" + ("-" if c.startswith("-") else "") + prefixe + c.lstrip("-") for c in composantes]
            + ["!" + prefixe + c for c in exclues])


_TF = [("BESOIN_FINANCEMENT", ["AMORTISSEMENT_DETTE_LT", "AMORTISSEMENT_DETTE_MT", "AMORTISSEMENT_DETTES_REPRISES",
                               "ENGAGEMENTS_ETAT", "IMPACT_TRESORERIE_SOLDE_GESTION", "VARIATION_DEPOTS_GARANTIE",
                               "VARIATION_AUTRES_BESOINS_TRESORERIE"], ["AMORTISSEMENT_DETTE_MLT"]),
       ("BESOIN_FINANCEMENT", ["AMORTISSEMENT_DETTE_MLT", "AMORTISSEMENT_SNCF_RESEAU", "AMORTISSEMENT_AUTRES_DETTES",
                               "DEFICIT_A_FINANCER", "AUTRES_BESOINS_TRESORERIE"], []),
       ("AMORTISSEMENT_DETTE_MLT", ["AMORTISSEMENT_DETTE_LT", "AMORTISSEMENT_DETTE_MT", "AMORTISSEMENT_DETTE_NOMINAL",
                                    "SUPPLEMENTS_INDEXATION"], []),
       ("DEFICIT_A_FINANCER", ["DEFICIT_A_FINANCER_DEFICIT_BUDGETAIRE", "DEFICIT_A_FINANCER_DOTATION_PIA"], []),
       ("RESSOURCES_FINANCEMENT", ["EMISSIONS_DETTE_MLT", "ANNULATION_TITRES_CDP", "RESSOURCES_CDP",
                                   "VARIATION_TITRES_COURT_TERME", "VARIATION_DEPOTS_CORRESPONDANTS",
                                   "VARIATION_AVANCES_TRESORERIE", "VARIATION_COMPTE_TRESOR",
                                   "VARIATION_DISPONIBILITES_TRESOR", "AUTRES_RESSOURCES_TRESORERIE"], [])]
IDENTITES += [_facultatives("LOLF.", t, c, e) for t, c, e in _TF]
IDENTITES += [("LOLF.RESSOURCES_FINANCEMENT", ["LOLF.BESOIN_FINANCEMENT"])]
_RESULTAT = [
    ("CHARGES_FONCTIONNEMENT_DIRECT", ["CHARGES_PERSONNEL", "ACHATS_PRESTATIONS_EXTERNES", "DOTATIONS_FONCTIONNEMENT",
                                       "AUTRES_CHARGES_FONCTIONNEMENT"]),
    ("CHARGES_FONCTIONNEMENT_INDIRECT", ["SUBVENTIONS_CHARGES_SERVICE_PUBLIC", "DOTATIONS_FONCTIONNEMENT_INDIRECT",
                                         "AUTRES_CHARGES_FONCTIONNEMENT_INDIRECT"]),
    ("CHARGES_FONCTIONNEMENT", ["CHARGES_FONCTIONNEMENT_DIRECT", "CHARGES_FONCTIONNEMENT_INDIRECT"]),
    ("PRODUITS_FONCTIONNEMENT", ["VENTES_PRESTATIONS", "PRODUCTION_STOCKEE_IMMOBILISEE", "REPRISES_FONCTIONNEMENT",
                                 "AUTRES_PRODUITS_FONCTIONNEMENT"]),
    ("CHARGES_FONCTIONNEMENT_NETTES", ["CHARGES_FONCTIONNEMENT", "-PRODUITS_FONCTIONNEMENT"]),
    ("CHARGES_INTERVENTION", ["TRANSFERTS_MENAGES", "TRANSFERTS_ENTREPRISES", "TRANSFERTS_COLLECTIVITES_TERRITORIALES",
                              "TRANSFERTS_AUTRES_COLLECTIVITES", "CHARGES_GARANTIES", "DOTATIONS_INTERVENTION"]),
    ("PRODUITS_INTERVENTION", ["CONTRIBUTIONS_TIERS", "REPRISES_INTERVENTION"]),
    ("CHARGES_INTERVENTION_NETTES", ["CHARGES_INTERVENTION", "-PRODUITS_INTERVENTION"]),
    ("CHARGES_FINANCIERES", ["INTERETS", "PERTES_CHANGE", "DOTATIONS_FINANCIERES", "AUTRES_CHARGES_FINANCIERES"]),
    ("PRODUITS_FINANCIERS", ["PRODUITS_CREANCES_ACTIF_IMMOBILISE", "PRODUITS_IMMOBILISATIONS_FINANCIERES", "GAINS_CHANGE",
                             "REPRISES_FINANCIERES", "AUTRES_INTERETS_PRODUITS"]),
    ("CHARGES_FINANCIERES_NETTES", ["CHARGES_FINANCIERES", "-PRODUITS_FINANCIERS"]),
    ("CHARGES_NETTES", ["CHARGES_FONCTIONNEMENT_NETTES", "CHARGES_INTERVENTION_NETTES", "CHARGES_FINANCIERES_NETTES"]),
    ("PRODUITS_FISCAUX_NETS", ["IMPOT_REVENU", "IMPOT_SOCIETES", "TAXE_SALAIRES", "TICPE", "TVA", "ENREGISTREMENT_TIMBRE",
                               "AUTRES_PRODUITS_FISCAUX"]),
    ("AUTRES_PRODUITS_REGALIENS_NETS", ["AMENDES"]),
    ("RESSOURCES_PROPRES_UE", ["RESSOURCE_PROPRE_UE_RNB", "RESSOURCE_PROPRE_UE_TVA"]),
    # Les ressources propres de l'Union européenne sont présentées en montant négatif.
    ("PRODUITS_REGALIENS_NETS", ["PRODUITS_FISCAUX_NETS", "AUTRES_PRODUITS_REGALIENS_NETS", "RESSOURCES_PROPRES_UE"]),
    ("SOLDE_OPERATIONS_EXERCICE", ["PRODUITS_REGALIENS_NETS", "-CHARGES_NETTES"]),
]
IDENTITES += [_facultatives("COMPTES_ETAT.", t, c) for t, c in _RESULTAT]
_ACTIF = [("ACTIF_IMMOBILISE", ["IMMOBILISATIONS_INCORPORELLES", "IMMOBILISATIONS_CORPORELLES", "IMMOBILISATIONS_FINANCIERES"]),
          ("CREANCES", ["CREANCES_REDEVABLES", "CREANCES_CLIENTS", "AUTRES_CREANCES"]),
          ("ACTIF_CIRCULANT", ["STOCKS", "CREANCES", "CHARGES_CONSTATEES_AVANCE"]),
          ("TRESORERIE_ACTIF", ["DISPONIBILITES", "FONDS_BANCAIRES_CAISSE", "VALEURS_ESCOMPTEES",
                                "AUTRES_COMPOSANTES_TRESORERIE", "EQUIVALENTS_TRESORERIE", "VALEURS_MOBILIERES_PLACEMENT"]),
          ("ACTIF", ["ACTIF_IMMOBILISE", "ACTIF_CIRCULANT", "TRESORERIE_ACTIF", "COMPTES_REGULARISATION_ACTIF"])]
_LIGNES_ACTIF = sorted({t for t, _ in _ACTIF} | {c for _, cs in _ACTIF for c in cs})
IDENTITES += [_facultatives("COMPTES_ETAT.", t + s, [c + s for c in cs]) for t, cs in _ACTIF
              for s in ("", "_BRUT", "_AMORTISSEMENTS")]
IDENTITES += [(f"COMPTES_ETAT.{x}", [f"COMPTES_ETAT.{x}_BRUT", f"?-COMPTES_ETAT.{x}_AMORTISSEMENTS"]) for x in _LIGNES_ACTIF]
_PASSIF = [("DETTES_FINANCIERES", ["TITRES_NEGOCIABLES", "TITRES_NON_NEGOCIABLES", "AUTRES_EMPRUNTS",
                                   "DETTES_FINANCIERES_AUTRES_EMPRUNTS"]),
           ("DETTES_NON_FINANCIERES", ["DETTES_FONCTIONNEMENT", "DETTES_INTERVENTION", "PRODUITS_CONSTATES_AVANCE",
                                       "AUTRES_DETTES_NON_FINANCIERES"]),
           ("PROVISIONS_RISQUES_CHARGES", ["PROVISIONS_RISQUES", "PROVISIONS_CHARGES"]),
           ("TRESORERIE_PASSIF", ["CORRESPONDANTS_TRESOR", "AUTRES_TRESORERIE_PASSIF"]),
           ("PASSIF", ["DETTES_FINANCIERES", "DETTES_NON_FINANCIERES", "PROVISIONS_RISQUES_CHARGES", "AUTRES_PASSIFS",
                       "TRESORERIE_PASSIF", "COMPTES_REGULARISATION_PASSIF"]),
           ("SITUATION_NETTE", ["REPORT_EXERCICES_ANTERIEURS", "SOLDE_EXERCICES_ANTERIEURS_ATTENTE",
                                "ECARTS_REEVALUATION_INTEGRATION", "SOLDE_EXERCICE_BILAN"])]
IDENTITES += [_facultatives("COMPTES_ETAT.", t, cs) for t, cs in _PASSIF]
IDENTITES += [("COMPTES_ETAT.SITUATION_NETTE", ["COMPTES_ETAT.ACTIF", "-COMPTES_ETAT.PASSIF"])]
# Dette négociable de l'État (Agence France Trésor) : l'encours est la somme de ses parts en euros et en devises, et celle
# de ses parts à taux fixe et indexée sur l'inflation ; chaque part en euros ou en devises, la somme de ses parts à court
# terme et à moyen et long terme.
_DETTE_NEGOCIABLE = [("ENCOURS", ["ENCOURS_EUROS", "ENCOURS_DEVISES"]), ("ENCOURS", ["TAUX_FIXE", "INDEXEE_INFLATION"]),
                     ("ENCOURS_EUROS", ["COURT_TERME_EUROS", "MOYEN_LONG_TERME_EUROS"]),
                     ("ENCOURS_DEVISES", ["COURT_TERME_DEVISES", "MOYEN_LONG_TERME_DEVISES"])]
IDENTITES += [(f"DETTE_NEGOCIABLE.{t}", [f"DETTE_NEGOCIABLE.{c}" for c in cs]) for t, cs in _DETTE_NEGOCIABLE]
# Comptes de la protection sociale (DREES) : les emplois hors transferts entre régimes sont la somme de leurs lignes, sans
# l'ajustement comptable, que le classeur présente parmi eux sans le compter dans leur total ; les ressources, la somme
# des leurs ; les prestations, celle des prestations en espèces et en nature. Les lignes changent selon les années et
# les groupes de régimes (« ? » : peut manquer).
_CPS_EMPLOIS = ["PRESTATIONS_ESPECES", "PRESTATIONS_NATURE", "FRAIS_NON_FINANCIERS", "FRAIS_FINANCIERS",
                "FRAIS_FINANCIERS_AUTRES_EMPLOIS", "AUTRES_EMPLOIS", "EMPLOIS_CAPITAL"]
_CPS_RESSOURCES = ["COTISATIONS_EMPLOYEURS", "COTISATIONS_SALARIES", "AUTRES_COTISATIONS", "COTISATIONS_IMPUTEES",
                   "IMPOTS_TAXES_AFFECTES", "CONTRIBUTIONS_PUBLIQUES", "PRODUITS_FINANCIERS",
                   "PRODUITS_FINANCIERS_AUTRES_RECETTES", "AUTRES_RECETTES", "RECETTES_CAPITAL"]
IDENTITES += [("CPS.EMPLOIS", ["?CPS." + c for c in _CPS_EMPLOIS]),
              ("CPS.RESSOURCES", ["?CPS." + c for c in _CPS_RESSOURCES]),
              ("CPS.PRESTATIONS", ["?CPS.PRESTATIONS_ESPECES", "?CPS.PRESTATIONS_NATURE"])]
# Article liminaire, en points de PIB : le solde effectif (au sens de Maastricht) est la somme des soldes structurel et
# conjoncturel et des mesures ponctuelles et temporaires.
IDENTITES += [("SEC2010.B9", ["PFP.SOLDE_STRUCTUREL", "PFP.SOLDE_CONJONCTUREL", "PFP.MESURES_PONCTUELLES_TEMPORAIRES"])]
# Tableaux d'équilibre des lois de financement et des projets d'approbation des comptes de la sécurité sociale.
# Le solde est la différence des recettes et des dépenses, pour chaque branche comme pour l'ensemble.
IDENTITES += [("COMPTES_SECU.RESULTAT_COMPTABLE", ["COMPTES_SECU.RECETTES", "-COMPTES_SECU.DEPENSES"])]
# Situation patrimoniale de la sécurité sociale en annexe des mêmes textes. Chaque agrégat est la somme des
# postes que le tableau présente cette année-là ; le résultat de l'exercice, au bilan, est celui des tableaux
# d'équilibre et du tableau d'évolution du passif net ; le passif net, les fonds propres ; l'endettement financier
# net, l'actif financier moins le passif financier.
_BILAN_SECU = [("TOTAL_ACTIF", ["IMMOBILISATIONS", "ACTIF_FINANCIER", "ACTIF_CIRCULANT"], False),
               ("IMMOBILISATIONS", ["IMMOBILISATIONS_NON_FINANCIERES", "PRETS_DEPOTS_GARANTIE", "AVANCES_SPHERE_SOCIALE"], True),
               ("ACTIF_FINANCIER", ["VALEURS_MOBILIERES", "ENCOURS_BANCAIRE", "CREANCES_INSTRUMENTS_FINANCIERS"], True),
               ("ACTIF_CIRCULANT", ["CREANCES_PRESTATIONS", "CREANCES_ET_PRODUITS_A_RECEVOIR_COTISATIONS",
                                    "CREANCES_COTISATIONS", "PRODUITS_A_RECEVOIR_COTISATIONS",
                                    "CREANCES_ET_PRODUITS_A_RECEVOIR_ENTITES_PUBLIQUES", "CREANCES_ENTITES_PUBLIQUES",
                                    "PRODUITS_A_RECEVOIR_ETAT", "AUTRES_ACTIFS"], True),
               ("TOTAL_PASSIF", ["FONDS_PROPRES", "PROVISIONS_RISQUES_CHARGES", "PASSIF_FINANCIER", "PASSIF_CIRCULANT"], False),
               ("FONDS_PROPRES", ["DOTATIONS", "RESERVES", "REPORT_A_NOUVEAU", "RESULTAT_EXERCICE_BILAN",
                                  "RESULTAT_EN_INSTANCE_AFFECTATION", "ECART_ESTIMATION_FRR", "AUTRES_FONDS_PROPRES"], True),
               ("PASSIF_FINANCIER", ["DETTES_REPRESENTEES_PAR_UN_TITRE", "DETTES_ETABLISSEMENTS_CREDIT", "DEPOTS_RECUS",
                                     "DETTES_INSTRUMENTS_FINANCIERS", "AUTRES_DETTES_FINANCIERES"], True),
               ("PASSIF_CIRCULANT", ["DETTES_BENEFICIAIRES", "DETTES_COTISANTS", "DETTES_ENTITES_PUBLIQUES",
                                     "AUTRES_PASSIFS"], True),
               ("TOTAL_PASSIF", ["TOTAL_ACTIF"], False), ("PASSIF_NET", ["FONDS_PROPRES"], False),
               ("ENDETTEMENT_FINANCIER_NET", ["ACTIF_FINANCIER", "-PASSIF_FINANCIER"], False),
               ("RESULTAT_COMPTABLE", ["RESULTAT_EXERCICE_BILAN"], False)]
IDENTITES += [_facultatives("COMPTES_SECU.", t, c) if f else (f"COMPTES_SECU.{t}", [("-" if x.startswith("-") else "")
                                                                                  + "COMPTES_SECU." + x.lstrip("-")
                                                                                  for x in c])
              for t, c, f in _BILAN_SECU]

# Comptes des collectivités locales (agrégats de la DGCL, annexe 2A des rapports de l'OFGL) : chaque agrégat est la somme
# de ses composantes, chaque solde la différence de ses termes.
_LOCAUX = [("DEP_FONCTIONNEMENT", ["ACHATS_CHARGES_EXTERNES", "FRAIS_PERSONNEL", "CHARGES_FINANCIERES",
                                   "DEPENSES_INTERVENTION", "AUTRES_DEP_FONCTIONNEMENT"]),
           ("REC_FONCTIONNEMENT", ["IMPOTS_TAXES", "CONCOURS_ETAT", "SUBVENTIONS_PARTICIPATIONS_RECUES",
                                   "VENTES_BIENS_SERVICES", "AUTRES_REC_FONCTIONNEMENT"]),
           ("IMPOTS_TAXES", ["IMPOTS_LOCAUX", "AUTRES_IMPOTS_TAXES"]),
           ("CONCOURS_ETAT", ["DGF", "AUTRES_DOTATIONS", "PEREQUATIONS_COMPENSATIONS"]),
           ("EPARGNE_BRUTE", ["REC_FONCTIONNEMENT", "-DEP_FONCTIONNEMENT"]),
           ("EPARGNE_NETTE", ["EPARGNE_BRUTE", "-REMBOURSEMENTS_DETTE"]),
           ("DEP_INVESTISSEMENT", ["DEPENSES_EQUIPEMENT", "SUBVENTIONS_EQUIPEMENT_VERSEES", "AUTRES_DEP_INVESTISSEMENT"]),
           ("REC_INVESTISSEMENT", ["FCTVA", "DOTATIONS_SUBVENTIONS_INVESTISSEMENT", "AUTRES_REC_INVESTISSEMENT"]),
           ("DEP_TOTALES_HORS_REMBOURSEMENTS", ["DEP_FONCTIONNEMENT", "DEP_INVESTISSEMENT"]),
           ("REC_TOTALES_HORS_EMPRUNTS", ["REC_FONCTIONNEMENT", "REC_INVESTISSEMENT"]),
           ("CAPACITE_BESOIN_FINANCEMENT", ["REC_TOTALES_HORS_EMPRUNTS", "-DEP_TOTALES_HORS_REMBOURSEMENTS"]),
           ("FLUX_NET_DETTE", ["EMPRUNTS", "-REMBOURSEMENTS_DETTE"]),
           ("DEP_TOTALES", ["DEP_TOTALES_HORS_REMBOURSEMENTS", "REMBOURSEMENTS_DETTE"]),
           ("REC_TOTALES", ["REC_TOTALES_HORS_EMPRUNTS", "EMPRUNTS"]),
           ("VARIATION_FONDS_ROULEMENT", ["REC_TOTALES", "-DEP_TOTALES"])]
# Les publications de la DGCL par collectivité détaillent les impôts sans leur total, et présentent les soldes de gestion :
# l'épargne de gestion, puis l'épargne brute après charges financières ; l'annuité réunit remboursements et intérêts.
_LOCAUX += [("REC_FONCTIONNEMENT", ["IMPOTS_LOCAUX", "AUTRES_IMPOTS_TAXES", "CONCOURS_ETAT",
                                    "SUBVENTIONS_PARTICIPATIONS_RECUES", "VENTES_BIENS_SERVICES",
                                    "AUTRES_REC_FONCTIONNEMENT"]),
            ("DEPENSES_GESTION", ["DEP_FONCTIONNEMENT", "-CHARGES_FINANCIERES"]),
            ("EPARGNE_GESTION", ["REC_FONCTIONNEMENT", "-DEPENSES_GESTION"]),
            ("EPARGNE_BRUTE", ["EPARGNE_GESTION", "-CHARGES_FINANCIERES"]),
            ("ANNUITE_DETTE", ["REMBOURSEMENTS_DETTE", "INTERETS_DETTE"])]
# Les comptes de chaque collectivité publiés par l'OFGL ajoutent les dépenses et les recettes d'investissement
# remboursements et emprunts compris, et une annuité qui compte les charges financières plutôt que les seuls intérêts.
_LOCAUX += [("DEP_INVESTISSEMENT_REMBOURSEMENTS_COMPRIS", ["DEP_INVESTISSEMENT", "REMBOURSEMENTS_DETTE"]),
            ("REC_INVESTISSEMENT_EMPRUNTS_COMPRIS", ["REC_INVESTISSEMENT", "EMPRUNTS"]),
            ("DEP_TOTALES", ["DEP_FONCTIONNEMENT", "DEP_INVESTISSEMENT_REMBOURSEMENTS_COMPRIS"]),
            ("REC_TOTALES", ["REC_FONCTIONNEMENT", "REC_INVESTISSEMENT_EMPRUNTS_COMPRIS"]),
            ("ANNUITE_DETTE_CHARGES_FINANCIERES", ["REMBOURSEMENTS_DETTE", "CHARGES_FINANCIERES"])]
# Ceux des départements et des régions donnent aussi les droits de mutation après péréquation, qui ajoutent aux droits
# perçus les attributions des fonds de péréquation et en retirent les prélèvements, et l'épargne brute avant travaux en
# régie, qui ajoute ces travaux à l'épargne brute ; une collectivité sans attribution, prélèvement ou travaux en régie
# n'en a pas de ligne (« ? » : peut manquer).
_LOCAUX += [("DMTO_APRES_PEREQUATION", ["DMTO", "?ATTRIBUTIONS_PEREQUATION_DMTO", "?-PRELEVEMENTS_PEREQUATION_DMTO"]),
            ("EPARGNE_BRUTE_AVANT_TRAVAUX_REGIE", ["EPARGNE_BRUTE", "?TRAVAUX_REGIE"])]
# Ceux des SDIS détaillent leurs dépenses d'équipement, leurs frais de personnel, les participations et les subventions
# d'investissement qu'ils reçoivent : l'OFGL calcule par différence la partie « autre » de chaque total, et une partie
# nulle n'a pas de ligne. Les participations des communes figurent aussi dans les comptes des centres d'action sociale,
# sans les autres parties : cette identité-là ne s'applique qu'avec la partie « autre ».
_LOCAUX += [("DEPENSES_EQUIPEMENT", ["?EQUIPEMENT_CONSTRUCTION", "?EQUIPEMENT_VEHICULES", "?EQUIPEMENT_MATERIEL",
                                     "?EQUIPEMENT_INFORMATIQUE", "?EQUIPEMENT_AVANCES", "?AUTRES_DEPENSES_EQUIPEMENT"]),
            ("FRAIS_PERSONNEL", ["?REMUNERATIONS_TITULAIRES", "?REMUNERATIONS_VACATAIRES",
                                 "?REMUNERATIONS_AUTRES_PERSONNELS", "?AUTRES_FRAIS_PERSONNEL"]),
            ("SUBVENTIONS_PARTICIPATIONS_RECUES", ["?PARTICIPATIONS_DEPARTEMENTS", "?PARTICIPATIONS_COMMUNES",
                                                   "?PARTICIPATIONS_GFP", "?PARTICIPATIONS_REGIONS",
                                                   "AUTRES_PARTICIPATIONS_FONCTIONNEMENT"]),
            ("DOTATIONS_SUBVENTIONS_INVESTISSEMENT", ["?SUBVENTIONS_INVESTISSEMENT_BLOC_COMMUNAL",
                                                      "?SUBVENTIONS_INVESTISSEMENT_DEPARTEMENTS",
                                                      "?SUBVENTIONS_INVESTISSEMENT_REGIONS",
                                                      "?SUBVENTIONS_INVESTISSEMENT_ETAT",
                                                      "?SUBVENTIONS_INVESTISSEMENT_EUROPE",
                                                      "?SUBVENTIONS_INVESTISSEMENT_AUTRES"])]


def _prefixee(prefixe, composante):
    """Le concept d'une composante, sa marque (« ? », « ! ») et son signe gardés."""
    marque = composante[0] if composante[0] in "?!" else ""
    terme = composante[len(marque):]
    return marque + ("-" if terme.startswith("-") else "") + prefixe + terme.lstrip("-")


def _local(composante):
    return _prefixee("COMPTES_LOCAUX.", composante)


IDENTITES += [(f"COMPTES_LOCAUX.{t}", [_local(c) for c in cs]) for t, cs in _LOCAUX]

IDENTITES += [_rubrique("INSEE_PASSAGES.ETAT_OPERATIONS_FINANCIERES", "rubrique (1) du tableau 3.107"),
              _rubrique("INSEE_PASSAGES.ETAT_DROITS_CONSTATES", "rubrique (2) du tableau 3.107"),
              _rubrique("INSEE_PASSAGES.ETAT_NON_BUDGETAIRES", "rubrique (3) du tableau 3.107"),
              _rubrique("INSEE_PASSAGES.SECU_CORRECTIONS", "rubrique (1) du tableau 3.108")]

# Dette au sens de Maastricht : la somme de ses instruments, que le tableau 3.102 donne sans le total des crédits et sans
# les dépôts des administrations de sécurité sociale (« ? » : peuvent manquer) ; le passage du total des passifs à la
# dette (tableau 3.104) et du déficit à la variation de la dette (3.105), chaque rubrique contre la somme de ses lignes.
IDENTITES += [("PDE.GD", ["?PDE.GD_F2", "PDE.GD_F3", "PDE.GD_F4"]), ("PDE.GD", ["?PDE.GD_F2", "PDE.GD_F3", "PDE.GD_F41",
                                                                              "PDE.GD_F42"]),
              ("PDE.GD_F3", ["PDE.GD_F31", "PDE.GD_F32"]), ("PDE.GD_F4", ["PDE.GD_F41", "PDE.GD_F42"])]
_DETTE = [("GD", ["TOTAL_PASSIFS", "-DIFFERENCE_CHAMP", "-PASSAGE_DETTE_CONSOLIDEE", "-PASSAGE_VALEUR_NOMINALE"]),
          ("DIFFERENCE_CHAMP", ["COMPTES_A_PAYER_DERIVES", "DEPOTS_GARANTIE"]),
          ("PASSAGE_DETTE_CONSOLIDEE", ["CONSOLIDATION_DEPOTS", "CONSOLIDATION_TITRES", "CONSOLIDATION_CREDITS"]),
          ("PASSAGE_VALEUR_NOMINALE", ["ICNE_DEPOTS", "ECART_VALORISATION_OBLIGATIONS", "ICNE_CREDITS"]),
          ("VARIATION_DETTE", ["DEFICIT", "ACQUISITIONS_NETTES_ACTIFS", "VARIATION_PASSIF_HORS_DETTE",
                               "CHANGEMENTS_VOLUME", "SOLDE_AUTRES_COMPTES", "ECART_STATISTIQUE"]),
          ("ACQUISITIONS_NETTES_ACTIFS", ["ACQUISITIONS_F2", "ACQUISITIONS_F3", "ACQUISITIONS_F4", "ACQUISITIONS_F5",
                                          "ACQUISITIONS_F71", "ACQUISITIONS_F6"]),
          ("VARIATION_PASSIF_HORS_DETTE", ["VARIATION_ICNE", "VARIATION_AUTRES_PASSIFS"]),
          ("CHANGEMENTS_VOLUME", ["RECLASSEMENTS", "VALORISATION_DEVISES", "RACHATS_TITRES"])]
IDENTITES += [(("PDE." if t == "GD" else "INSEE_DETTE.") + t, [_prefixee("INSEE_DETTE.", c) for c in cs])
              for t, cs in _DETTE]

# Comptes complets des administrations publiques (tableaux 7.301 à 7.306) : le solde de chaque compte est la différence
# de ses ressources et de ses emplois, chaque opération la somme de ses détails. Les subventions et les transferts en
# capital versés y sont inscrits en ressources avec un signe négatif, les subventions reçues en emplois avec un signe
# négatif : ils s'ajoutent. Pour les administrations, la dépense de consommation individuelle est égale aux transferts
# sociaux en nature, et la consommation finale effective à la dépense de consommation collective. De 1949 à 1977,
# l'Insee ne ventile pas les transferts courants entre administrations publiques (« ? » : peuvent manquer) ; les
# sous-secteurs en donnent alors le solde, et les autres transferts courants comptés avec lui (D.7S), qui prennent la
# place des autres transferts courants dans le revenu disponible (« ! » : l'identité qui ne les compte pas ne
# s'applique pas les années où ils sont publiés, ni l'autre celles où les transferts entre administrations le sont).
_COMPTES = [("P1", ["P11", "P12", "P13"]), ("B1G", ["P1", "-P2"]), ("B1N", ["B1G", "-P51C"]),
            ("D1PAY", ["D11PAY", "D12PAY"]), ("D12PAY", ["D121PAY", "D122PAY"]), ("D29PAY", ["D291PAY", "D292PAY"]),
            ("B2G", ["B1G", "-D1PAY", "-D29PAY", "-D39REC_EN_EMPLOIS"]), ("B2N", ["B2G", "-P51C"]),
            ("D2REC", ["D21REC", "D29REC"]), ("D21REC", ["D211REC", "D212REC", "D214REC"]),
            ("D29REC", ["D291REC", "D292REC"]),
            ("D3PAY_EN_RESSOURCES", ["D31PAY_EN_RESSOURCES", "D39PAY_EN_RESSOURCES"]),
            ("D39PAY_EN_RESSOURCES", ["D391PAY_EN_RESSOURCES", "D392PAY_EN_RESSOURCES", "D399PAY_EN_RESSOURCES"]),
            ("D4REC", ["D41REC", "D42REC", "D43REC", "D44REC", "D45REC"]),
            ("D4PAY", ["D41PAY", "D42PAY", "D43PAY", "D44PAY", "D45PAY"]),
            ("D42REC", ["D421REC", "D422REC"]), ("D42PAY", ["D421PAY", "D422PAY"]),
            ("B5G", ["B2G", "D2REC", "D3PAY_EN_RESSOURCES", "D4REC", "-D4PAY"]), ("B5N", ["B5G", "-P51C"]),
            ("D5REC", ["D51REC", "D59REC"]), ("D5PAY", ["D51PAY", "D59PAY"]),
            ("D61REC", ["D611REC", "D612REC", "D613REC"]), ("D613REC", ["D613CEREC", "D613NSIREC"]),
            ("D62PAY", ["D621PAY", "D622PAY", "D623PAY"]),
            ("D7REC", ["D71REC", "D72REC", "?D73REC", "D74REC", "D75REC", "D76REC"]),
            ("D7PAY", ["D71PAY", "D72PAY", "?D73PAY", "D74PAY", "D75PAY", "D76PAY"]),
            ("D7SREC", ["D71REC", "D72REC", "D73S", "D74REC", "D75REC", "D76REC"]),
            ("D7SPAY", ["D71PAY", "D72PAY", "D74PAY", "D75PAY", "D76PAY"]),
            ("D73REC", ["D731REC", "D732REC", "?D733REC"]), ("D73PAY", ["D731PAY", "D732PAY", "?D733PAY"]),
            ("D75REC", ["D751REC", "D759REC"]), ("D75PAY", ["D751PAY", "D759PAY"]),
            ("B6G", ["B5G", "D5REC", "D61REC", "D7REC", "-D5PAY", "-D62PAY", "-D7PAY", "!D7SREC"]),
            ("B6G", ["B5G", "D5REC", "D61REC", "D7SREC", "-D5PAY", "-D62PAY", "-D7SPAY", "!D73REC"]),
            ("B6N", ["B6G", "-P51C"]),
            ("P3", ["P31", "P32"]), ("B8G", ["B6G", "-P3"]), ("B8N", ["B8G", "-P51C"]),
            ("D63PAY", ["D631PAY", "D632PAY"]), ("P31", ["D63PAY"]), ("B7G", ["B6G", "-D63PAY"]), ("B7N", ["B7G", "-P51C"]),
            ("P4", ["P32"]), ("B8G", ["B7G", "-P4"]),
            ("D9REC", ["D91REC", "D92REC", "D99REC"]),
            ("D9PAY_EN_RESSOURCES", ["D91PAY_EN_RESSOURCES", "D92PAY_EN_RESSOURCES", "D99PAY_EN_RESSOURCES"]),
            ("P5", ["P51G", "P52"]), ("B9", ["B8G", "D9REC", "D9PAY_EN_RESSOURCES", "-P5", "-NP"])]
IDENTITES += [(f"SEC2010.{t}", [_prefixee("SEC2010.", c) for c in cs]) for t, cs in _COMPTES]

# Ensembles et leurs parties. S'additionnent : les soldes et les prélèvements obligatoires (concepts
# ADDITIFS), la dette au sens de Maastricht d'un sous-secteur, qui est sa contribution à la dette consolidée de
# l'ensemble, comme sa dette nette ; les parts des sous-secteurs dans la dépense consolidée de l'ensemble des
# administrations publiques (consolidation « consolide_apu ») ; tous les montants des comptes complets (tableaux 7.301
# à 7.306), qui ne sont pas consolidés.
DECOMPOSITIONS = [("S13", ["S1311", "S1313", "S1314"]), ("S1311", ["S13111", "S13112"]), ("S1313", ["S13131", "S13132"]),
                  ("S1314", ["S13141", "S13142"]), ("S13131", ["S131311", "S131312", "S131313", "S131314"]),
                  ("S13_S212", ["S13", "S212"]), ("S13_S212", ["S1311", "S1313", "S1314", "S212"]),
                  ("S1314", ["REGIME_GENERAL", "S1314_HORS_RG"]),
                  ("S1314_HORS_RG", ["CADES", "FRR", "AUTRES_REGIMES_SECU", "S13142"]),
                  ("REGIME_GENERAL", ["REGIME_GENERAL_HORS_FSV", "FSV"]), ("ROBSS_FSV", ["ROBSS", "FSV"]),
                  # La dette trimestrielle donne l'État et les organismes divers d'administration centrale, sans leur
                  # ensemble (« ! » : ne s'applique pas si la source publie ce périmètre).
                  ("S13", ["S13111", "S13112", "S1313", "S1314", "!S1311"])]
ADDITIFS = {"SEC2010.B9", "INSEE_PO.PO", "COMPTES_SECU.RESULTAT_COMPTABLE", "INSEE_DETTE.DETTE_NETTE",
            "INSEE_DETTE.AUTRES_ACTIFS_LIQUIDES"} | {f"PDE.GD{i}" for i in ("", "_F2", "_F3", "_F31", "_F32", "_F4", "_F41",
                                                                          "_F42")}
# Tableaux de l'Insee qui publient chacun un sous-secteur et qu'on réunit pour les additionner ; les comptes complets ne
# sont pas consolidés : tous leurs montants s'additionnent.
FAMILLES_INSEE = {r"insee\.t32(0[1-9]|1[0-4])": "insee.t3201 à t3214", r"insee\.t730[1-6]": "insee.t7301 à t7306"}
COMPTES_COMPLETS = r"insee\.t730[1-6]"
# Situation patrimoniale de la sécurité sociale : un poste de l'ensemble contre la somme des lignes de ses entités, que
# le tableau ne détaille que pour certains postes et n'y donne que pour les entités concernées (« ? » : peut manquer).
DECOMPOSITIONS_PAR_CONCEPT = {f"COMPTES_SECU.{c}": [("SECU_LFSS", ["?REGIME_GENERAL_HORS_FSV", "?ACOSS", "?ROBSS",
                                                                   "?AUTRES_REGIMES_BASE", "?FSV", "?CADES", "?FRR"])]
                              for t, cs, _ in _BILAN_SECU[:8] for c in [t] + cs}
# Comptes des collectivités locales, que la source ne consolide pas entre niveaux, budgets principaux (annexe 2A) comme
# budgets annexes (2B) : chaque montant d'un niveau contre la somme de ceux des niveaux qui le composent, celui des
# groupements à fiscalité propre contre la somme de leurs types ; le nombre de budgets de l'ensemble des collectivités
# contre la somme de ceux des cinq niveaux, que la feuille « Poids des budgets annexes » donne sans les niveaux
# intermédiaires (« ! » : ne s'applique pas si la source publie ce périmètre). Les budgets principaux et annexes
# consolidés (2C, 2D) ne s'additionnent pas d'un niveau à l'autre : les flux croisés entre niveaux en sont retirés.
_NIVEAUX = [("SECTEUR_COMMUNAL", ["COMMUNES", "GFP"]),
            ("COLLECTIVITES_TERRITORIALES_GFP", ["SECTEUR_COMMUNAL", "DEPARTEMENTS", "REGIONS_CTU"]),
            ("COLLECTIVITES_TERRITORIALES_GFP", ["COMMUNES", "GFP", "DEPARTEMENTS", "REGIONS_CTU"]),
            ("COLLECTIVITES_LOCALES", ["COLLECTIVITES_TERRITORIALES_GFP", "SYNDICATS"]),
            ("COLLECTIVITES_LOCALES", ["COMMUNES", "GFP", "DEPARTEMENTS", "REGIONS_CTU", "SYNDICATS",
                                       "!COLLECTIVITES_TERRITORIALES_GFP"])]
_NIVEAUX_LOCAUX = [(f"{t}_{b}", [f"{p}_{b}" for p in ps]) for b in ("BP", "BA") for t, ps in _NIVEAUX]
_NIVEAUX_LOCAUX += [("GFP_BP", ["GFP_METROPOLES_BP", "GFP_CU_BP", "GFP_CA_BP", "GFP_CC_BP"])]
# Les totaux des publications de la DGCL par collectivité : chacun contre la somme des collectivités que la table des
# périmètres range sous lui (« ? » : une collectivité n'existe pas toutes les années, comme la Collectivité européenne
# d'Alsace, créée en 2021), puis contre celle des totaux qu'il réunit.
_SOUS = collections.defaultdict(list)
for _p in lire("tables/perimetres.csv"):
    _SOUS[_p["parent_id"]].append(_p["id"])
_ENTITES_LOCALES = [(t, ["?" + p for p in sorted(_SOUS[t])])
                    for t in ("DEPARTEMENTS_METROPOLE_BP", "DEPARTEMENTS_OUTRE_MER_BP", "REGIONS_METROPOLE_HORS_IDF_BP",
                              "REGIONS_OUTRE_MER_BP")]
_ENTITES_LOCALES += [("DEPARTEMENTS_BP", ["DEPARTEMENTS_METROPOLE_BP", "DEPARTEMENTS_OUTRE_MER_BP"]),
                     ("DEPARTEMENTS_CTU_BP", ["DEPARTEMENTS_BP", "METROPOLE_LYON_BP", "VILLE_DE_PARIS_BP",
                                              "COLLECTIVITE_DE_CORSE_BP", "CTU_MARTINIQUE_BP", "CTU_GUYANE_BP"]),
                     ("REGIONS_METROPOLE_BP", ["REGIONS_METROPOLE_HORS_IDF_BP", "REG_11_BP"]),
                     ("REGIONS_BP", ["REGIONS_METROPOLE_BP", "REGIONS_OUTRE_MER_BP"]),
                     ("REGIONS_CTU_BP", ["REGIONS_BP", "COLLECTIVITE_DE_CORSE_BP", "CTU_MARTINIQUE_BP", "CTU_GUYANE_BP"])]
DECOMPOSITIONS_PAR_CONCEPT.update({c["id"]: _NIVEAUX_LOCAUX + _ENTITES_LOCALES for c in lire("tables/concepts.csv")
                                   if c["norme_id"] == "COMPTES_LOCAUX"})
# Nombres d'organismes et de collectivités : chaque catégorie contre la somme de celles que la table des périmètres range
# sous elle, et le nombre d'organismes divers d'administration locale contre la somme de leurs catégories.
_UNITES = {p["id"] for p in lire("tables/perimetres.csv") if p["norme_id"] == "UNITES_PUBLIQUES"}
_CATEGORIES = [(t, sorted(p for p in _SOUS[t] if p in _UNITES)) for t in sorted(_UNITES | {"S13132"})
               if any(p in _UNITES for p in _SOUS[t])]
DECOMPOSITIONS_PAR_CONCEPT.update({c["id"]: _CATEGORIES for c in lire("tables/concepts.csv")
                                   if c["norme_id"] == "UNITES_PUBLIQUES"})
# Comptes de la protection sociale (DREES) : les prestations de l'ensemble des régimes contre la somme de celles des
# secteurs, celles de chaque secteur contre la somme de celles de ses régimes (« ? » : un secteur ou un régime n'existe
# pas toutes les années) ; les emplois et les ressources de l'ensemble contre la somme de ceux des groupes de secteurs,
# dont une ligne peut manquer.
_CPS_SECTEURS = sorted(p for _, p in cps.SECTEURS.values())
DECOMPOSITIONS_PAR_CONCEPT[cps.PRESTATIONS] = ([("CPS_ENSEMBLE", ["?" + s for s in _CPS_SECTEURS])]
                                               + [(s, ["?" + r for r in sorted(_SOUS[s])]) for s in _CPS_SECTEURS])
DECOMPOSITIONS_PAR_CONCEPT.update({c["id"]: [("CPS_ENSEMBLE", ["?CPS_SF_SNF", "?CPS_S15", "?CPS_ASSO", "?CPS_APUC_APUL"])]
                                   for c in lire("tables/concepts.csv")
                                   if c["norme_id"] == "CPS" and c["id"] != cps.PRESTATIONS})

# Passerelles entre tableaux qui présentent autrement les mêmes grandeurs : (libellé, termes de gauche, termes
# de droite), chaque terme étant (source, périmètre, concept, signe) et, au besoin, (modèle de période, traitement),
# en montant, pour l'ensemble des fonctions ; le modèle de période nomme l'année vérifiée {annee}, la précédente
# {precedente}. Une source terminée par « * » désigne toute source qui commence ainsi :
# les termes d'un même préfixe viennent d'une même source, l'une après l'autre s'il y en a plusieurs.
_LOI = "senat.pjl*"  # projets de loi d'approbation des comptes (de règlement, puis relatifs aux résultats de la
#                       gestion) publiés par le Sénat
_DECEMBRE = ("{annee}-12", "cumul_depuis_janvier")  # situation mensuelle budgétaire, cumul à fin décembre
_SMB = "insee.bdm-comptes-etat"
_SECU = "senat.*"  # lois de financement et projets de loi d'approbation des comptes de la sécurité sociale
_IMPOTS_PRODUCTION_3217 = [("insee.t3217", "S13_S212", f"SEC2010.{c}REC", 1) for c in ("D211", "D212", "D214", "D291", "D292")]
PASSERELLES = [
    ("Cotisations sociales : tableau 3.217 contre tableau 3.201",
     [("insee.t3217", "S13_S212", "SEC2010.D61REC", 1)], [("insee.t3201", "S13", "SEC2010.D61REC", 1)]),
    ("Cotisations sociales imputées : tableau 3.217 contre tableau 3.201",
     [("insee.t3217", "S13_S212", "SEC2010.D612REC", 1)], [("insee.t3201", "S13", "SEC2010.D612REC", 1)]),
    ("Impôts et cotisations dus non recouvrables : tableau 3.217 contre tableau 3.201",
     [("insee.t3217", "S13_S212", "SEC2010.D995REC", 1)], [("insee.t3201", "S13", "SEC2010.D995REC", 1)]),
    ("Impôts en capital : tableau 3.217 contre tableau 3.201",
     [("insee.t3217", "S13_S212", "SEC2010.D91REC", 1)], [("insee.t3201", "S13", "SEC2010.D91REC", 1)]),
    ("Impôts courants sur le revenu et le patrimoine : D.51 + D.59 du tableau 3.217 contre D.5 du tableau 3.201",
     [("insee.t3217", "S13_S212", "SEC2010.D51REC", 1), ("insee.t3217", "S13_S212", "SEC2010.D59REC", 1)],
     [("insee.t3201", "S13", "SEC2010.D5REC", 1)]),
    ("Impôts sur la production et les importations reçus par les administrations publiques : D.211 + D.212 + D.214 + "
     "D.291 + D.292 du tableau 3.217, moins les impôts de l'Union européenne du tableau 3.216, contre D.2 du tableau 3.201",
     _IMPOTS_PRODUCTION_3217 + [("insee.t3216", "S212", "INSEE_PO.PO", -1)], [("insee.t3201", "S13", "SEC2010.D2REC", 1)]),
    ("Même passerelle, avec les impôts de l'Union européenne du tableau 3.217",
     _IMPOTS_PRODUCTION_3217 + [("insee.t3217", "S212", "INSEE_PO.PO", -1)], [("insee.t3201", "S13", "SEC2010.D2REC", 1)]),
    ("Crédits d'impôt retranchés des prélèvements obligatoires (3.217) contre crédits d'impôt enregistrés en recettes "
     "(3.201), de signe opposé",
     [("insee.t3217", "S13_S212", "INSEE_PO.AJUSTEMENT_CREDITS_IMPOT", 1)],
     [("insee.t3201", "S13", "INSEE_APU.REC_CREDITS_IMPOT", -1)]),
    ("Prélèvements obligatoires des administrations publiques : impôts nationaux du tableau 3.217 contre somme des "
     "sous-secteurs du tableau 3.216",
     [("insee.t3217", "S13", "INSEE_PO.PO", 1)], [("insee.t3216", p, "INSEE_PO.PO", 1) for p in ("S1311", "S1313", "S1314")]),
    ("Solde général d'exécution à fin décembre (situation mensuelle) contre soldes du budget général et des comptes "
     "spéciaux du projet de loi d'approbation des comptes",
     [(_SMB, "ETAT_LF", "LOLF.RESULTAT_EXECUTION", 1, *_DECEMBRE)],
     [(_LOI, "ETAT_LF", "LOLF.SOLDE_BUDGET_GENERAL", 1), (_LOI, "ETAT_LF", "LOLF.SOLDE_COMPTES_SPECIAUX", 1)]),
    ("Solde des comptes spéciaux à fin décembre (situation mensuelle) contre projet de loi d'approbation des comptes",
     [(_SMB, "ETAT_LF", "LOLF.SOLDE_COMPTES_SPECIAUX", 1, *_DECEMBRE)], [(_LOI, "ETAT_LF", "LOLF.SOLDE_COMPTES_SPECIAUX", 1)]),
    ("Dépenses du budget général à fin décembre (situation mensuelle) contre dépenses nettes plus prélèvements sur "
     "recettes du projet de loi d'approbation des comptes",
     [(_SMB, "ETAT_LF", "LOLF.BG_DEPENSES_Y_COMPRIS_PSR", 1, *_DECEMBRE)],
     [(_LOI, "ETAT_LF", "LOLF.BG_DEPENSES_NETTES", 1), (_LOI, "ETAT_LF", "LOLF.BG_PRELEVEMENTS_SUR_RECETTES", 1)]),
    ("Recettes du budget général à fin décembre (situation mensuelle) contre recettes nettes plus prélèvements sur "
     "recettes du projet de loi d'approbation des comptes",
     [(_SMB, "ETAT_LF", "LOLF.BG_RECETTES_AVANT_PSR", 1, *_DECEMBRE)],
     [(_LOI, "ETAT_LF", "LOLF.BG_RECETTES_NETTES", 1), (_LOI, "ETAT_LF", "LOLF.BG_PRELEVEMENTS_SUR_RECETTES", 1)]),
    ("Solde général d'exécution à fin décembre (situation mensuelle) contre résultat d'exécution des lois de finances "
     "du tableau 3.107",
     [(_SMB, "ETAT_LF", "LOLF.RESULTAT_EXECUTION", 1, *_DECEMBRE)], [("insee.t3107", "ETAT_LF", "LOLF.RESULTAT_EXECUTION", 1)]),
    ("Solde du budget général à fin décembre (situation mensuelle : recettes moins dépenses) contre tableau 3.107",
     [(_SMB, "ETAT_LF", "LOLF.BG_RECETTES_AVANT_PSR", 1, *_DECEMBRE),
      (_SMB, "ETAT_LF", "LOLF.BG_DEPENSES_Y_COMPRIS_PSR", -1, *_DECEMBRE)],
     [("insee.t3107", "ETAT_LF", "LOLF.SOLDE_BUDGET_GENERAL", 1)]),
    ("Solde des comptes spéciaux à fin décembre (situation mensuelle) contre tableau 3.107",
     [(_SMB, "ETAT_LF", "LOLF.SOLDE_COMPTES_SPECIAUX", 1, *_DECEMBRE)],
     [("insee.t3107", "ETAT_LF", "LOLF.SOLDE_COMPTES_SPECIAUX", 1)]),
    ("Déficit à financer du tableau de financement contre résultat budgétaire de l'État, de signe opposé, dans le projet "
     "de loi d'approbation des comptes",
     [(_LOI, "ETAT_LF", "LOLF.DEFICIT_A_FINANCER", 1)], [(_LOI, "ETAT_LF", "LOLF.RESULTAT_BUDGETAIRE", -1)]),
    ("Résultat comptable du régime général, Fonds de solidarité vieillesse compris (tableau 3.108), contre soldes du "
     "régime général et du FSV dans les tableaux d'équilibre présentés au Parlement",
     [("insee.t3108", "REGIME_GENERAL", "COMPTES_SECU.RESULTAT_COMPTABLE", 1)],
     [(_SECU, "REGIME_GENERAL_HORS_FSV", "COMPTES_SECU.RESULTAT_COMPTABLE", 1),
      (_SECU, "FSV", "COMPTES_SECU.RESULTAT_COMPTABLE", 1)]),
    ("Dette amortie par la CADES selon les comptes de la sécurité sociale présentés au Parlement, contre son "
     "résultat de l'exercice dans la situation patrimoniale en annexe",
     [(_SECU, "CADES", "LFSS.CADES_DETTE_AMORTIE", 1)], [(_SECU, "CADES", "COMPTES_SECU.RESULTAT_EXERCICE_BILAN", 1)]),
    ("Déficit de l'État au sens de Maastricht contre résultat d'exécution des lois de finances plus corrections (1), (2) "
     "et (3), dans le tableau 3.107",
     [("insee.t3107", "S13111", "SEC2010.B9", 1)],
     [("insee.t3107", "ETAT_LF", "LOLF.RESULTAT_EXECUTION", 1)]
     + [("insee.t3107", "S13111", f"INSEE_PASSAGES.ETAT_{c}", 1) for c in ("OPERATIONS_FINANCIERES", "DROITS_CONSTATES",
                                                                           "NON_BUDGETAIRES")]),
    ("Déficit des administrations publiques du tableau 3.105 contre leur capacité de financement au sens de Maastricht "
     "(tableau 3.106), de signe opposé",
     [("insee.t3105", "S13", "INSEE_DETTE.DEFICIT", 1)], [("insee.t3106", "S13", "SEC2010.B9", -1)]),
    ("Variation de la dette au sens de Maastricht (tableau 3.105) contre l'écart entre la dette de fin d'année et celle "
     "de l'année précédente (tableau 3.101)",
     [("insee.t3105", "S13", "INSEE_DETTE.VARIATION_DETTE", 1)],
     [("insee.t3101", "S13", "PDE.GD", 1), ("insee.t3101", "S13", "PDE.GD", -1, "{precedente}", "")]),
]
# Dette trimestrielle : l'encours à la fin du quatrième trimestre est celui de la fin de l'année, que donnent les
# tableaux 3.101 (par sous-secteur), 3.102 (par instrument) et 3.103 (dette nette et actifs liquides).
_T4 = ("{annee}-T4", "")
_TRIM = "insee.bdm-dette-trim-apu"
PASSERELLES += [(f"Dette au sens de Maastricht {nom}, au quatrième trimestre (série trimestrielle), contre la dette de "
                 "fin d'année du tableau 3.101", [(_TRIM, p, "PDE.GD", 1, *_T4)], [("insee.t3101", p, "PDE.GD", 1)])
                for p, nom in (("S13", "des administrations publiques"), ("S13111", "de l'État"),
                               ("S13112", "des organismes divers d'administration centrale"),
                               ("S1313", "des administrations publiques locales"),
                               ("S1314", "des administrations de sécurité sociale"))]
PASSERELLES += [(f"Dette au sens de Maastricht des administrations publiques, {nom}, au quatrième trimestre (série "
                 "trimestrielle), contre le tableau 3.102", [(_TRIM, "S13", c, 1, *_T4)], [("insee.t3102", "S13", c, 1)])
                for c, nom in (("PDE.GD_F2", "dépôts"), ("PDE.GD_F3", "titres de créance"),
                               ("PDE.GD_F31", "titres de créance à court terme"),
                               ("PDE.GD_F32", "titres de créance à long terme"), ("PDE.GD_F41", "crédits à court terme"),
                               ("PDE.GD_F42", "crédits à long terme"))]
PASSERELLES += [(f"{nom}, au quatrième trimestre (série trimestrielle), contre le tableau 3.103",
                 [(_TRIM, "S13", c, 1, *_T4)], [("insee.t3103", "S13", c, 1)])
                for c, nom in (("INSEE_DETTE.DETTE_NETTE", "Dette nette des administrations publiques"),
                               ("INSEE_DETTE.AUTRES_ACTIFS_LIQUIDES", "Actions cotées et parts de fonds d'investissement "
                                                                       "détenues par les administrations publiques"))]

# Comptes complets (tableaux 7.301 à 7.306) contre dépenses et recettes (3.201 à 3.214), sous-secteur par sous-secteur :
# (concept des comptes complets, concept des dépenses et recettes, signe). Les seconds consolident les revenus de la
# propriété et les transferts entre administrations, que les premiers ne consolident pas : ces opérations ne se
# comparent pas. Les autres doivent être égales ; les subventions, que les comptes complets inscrivent avec un signe
# négatif, de signe opposé.
COMPTES_ET_TABLEAUX = {"S13": ("insee.t7301", "insee.t3201"), "S1311": ("insee.t7302", "insee.t3202"),
                       "S13111": ("insee.t7303", "insee.t3203"), "S13112": ("insee.t7304", "insee.t3204"),
                       "S1313": ("insee.t7305", "insee.t3205"), "S1314": ("insee.t7306", "insee.t3212")}
OPERATIONS_COMMUNES = [("SEC2010.P11", "SEC2010.P11", 1), ("SEC2010.P12", "SEC2010.P12", 1), ("SEC2010.P2", "SEC2010.P2", 1),
                       ("SEC2010.D1PAY", "SEC2010.D1PAY", 1), ("SEC2010.D122PAY", "SEC2010.D122PAY", 1),
                       ("SEC2010.D29PAY", "SEC2010.D29PAY", 1), ("SEC2010.D39REC_EN_EMPLOIS", "SEC2010.D39REC", -1),
                       ("SEC2010.D2REC", "SEC2010.D2REC", 1), ("SEC2010.D3PAY_EN_RESSOURCES", "SEC2010.D3PAY", -1),
                       ("SEC2010.D5REC", "SEC2010.D5REC", 1), ("SEC2010.D5PAY", "SEC2010.D5PAY", 1),
                       ("SEC2010.D61REC", "SEC2010.D61REC", 1), ("SEC2010.D612REC", "SEC2010.D612REC", 1),
                       ("SEC2010.D62PAY", "SEC2010.D62PAY", 1), ("SEC2010.D632PAY", "SEC2010.D632PAY", 1),
                       ("SEC2010.D91REC", "SEC2010.D91REC", 1), ("SEC2010.P51G", "SEC2010.P51G", 1)]

# Comptes consolidés des collectivités locales : la consolidation retire chaque flux croisé, entre les budgets d'un niveau
# (annexe 2C) ou entre niveaux (2D), des recettes comme des dépenses de la même section ; elle laisse donc inchangées la
# variation du fonds de roulement et l'épargne brute, comme la dette et la trésorerie. Pas la capacité de financement ni
# les emprunts : un prêt d'un budget à un autre est une dépense d'investissement du prêteur et un emprunt de l'autre.
_INVARIANTS_LOCAUX = {"VARIATION_FONDS_ROULEMENT": "variation du fonds de roulement", "EPARGNE_BRUTE": "épargne brute",
                      "DETTE": "dette au 31 décembre", "TRESORERIE_NETTE": "trésorerie nette au 31 décembre"}
_NIVEAUX_CONSOLIDES = {"COMMUNES": "communes", "GFP": "groupements à fiscalité propre", "DEPARTEMENTS": "départements",
                       "REGIONS_CTU": "régions et CTU", "SYNDICATS": "syndicats"}
for _code, _nom in _INVARIANTS_LOCAUX.items():
    _c = f"COMPTES_LOCAUX.{_code}"
    PASSERELLES += [(f"Collectivités locales, {_nom} : {_n}, budgets principaux et annexes consolidés (annexe 2C de "
                     f"l'OFGL) contre budgets principaux (2A) plus budgets annexes (2B)",
                     [("ofgl.annexe-2c", f"{_p}_BP_BA", _c, 1)],
                     [("ofgl.annexe-2a", f"{_p}_BP", _c, 1), ("ofgl.annexe-2b", f"{_p}_BA", _c, 1)])
                    for _p, _n in _NIVEAUX_CONSOLIDES.items()]
    PASSERELLES += [(f"Collectivités locales, {_nom} : bloc communal consolidé (annexe 2D) contre communes plus "
                     "groupements à fiscalité propre consolidés (2C)",
                     [("ofgl.annexe-2d", "SECTEUR_COMMUNAL_BP_BA", _c, 1)],
                     [("ofgl.annexe-2c", f"{_p}_BP_BA", _c, 1) for _p in ("COMMUNES", "GFP")]),
                    (f"Collectivités locales, {_nom} : ensemble des collectivités consolidé (annexe 2D) contre ses cinq "
                     "niveaux consolidés (2C)",
                     [("ofgl.annexe-2d", "COLLECTIVITES_LOCALES_BP_BA", _c, 1)],
                     [("ofgl.annexe-2c", f"{_p}_BP_BA", _c, 1) for _p in _NIVEAUX_CONSOLIDES])]

# Ratios qui s'additionnent chez une même source pour une même année : leur dénominateur est le même.
RATIOS_ADDITIFS = {"PC_PIB", "PC_PIB_POTENTIEL"}
# Sources dont les montants ne sont exacts qu'à une unité près de leur dernière décimale, et non à une demi-unité :
# l'OFGL arrondit ou tronque selon les cas ses montants à l'euro, comme le montre leur comparaison aux montants au
# centime des publications de la DGCL ; dans ses tableaux des budgets annexes, un total s'écarte de 4 € de la somme de
# ses cinq composantes, quand l'arrondi à l'euro le plus proche en permet au plus 3.
A_UNE_UNITE_PRES = {"ofgl.annexe-2a", "ofgl.annexe-2b", "ofgl.annexe-2c", "ofgl.annexe-2d"}
# Unités de dénombrement : un nombre n'est pas arrondi, il ne laisse aucune marge.
DENOMBREMENTS = {u["id"] for u in lire("tables/unites.csv") if u["type"] == "nombre"}
# Sauf pour ces grandeurs, mesures qu'une source peut donner arrondies, qui ont la marge de toute valeur publiée : des
# emplois consommés, leur écart au plafond, des effectifs (les classeurs de la DGAFP gardent à l'unité les emplois
# consommés de 2021, au centième ceux des années suivantes) ; un plafond d'emplois voté, un nombre de budgets restent
# exacts.
MESURES = {"LOLF.EMPLOIS_CONSOMMES", "LOLF.BG_EMPLOIS_CONSOMMES", "LOLF.BA_EMPLOIS_CONSOMMES",
           "LOLF.EMPLOIS_ECART_PLAFOND", "LOLF.BG_EMPLOIS_ECART_PLAFOND", "LOLF.BA_EMPLOIS_ECART_PLAFOND",
           "LOLF.EMPLOIS_ECART_PLAFOND_LFI", "LOLF.BG_EMPLOIS_ECART_PLAFOND_LFI", "LOLF.BA_EMPLOIS_ECART_PLAFOND_LFI",
           "FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES", "FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES_YC_CONTRATS_AIDES"}
# Unités comparables entre elles une fois converties ; les autres ne se comparent qu'à elles-mêmes. Seules ces familles
# se ventilent par fonction : les montants, et les emplois des plafonds votés.
FAMILLES = {"EUR": ("euros", 1), "K_EUR": ("euros", 1e3), "MIO_EUR": ("euros", 1e6), "MD_EUR": ("euros", 1e9),
            "MIO_ECU_EUR": ("écus puis euros", 1e6), "ETPT": ("équivalents temps plein travaillé", 1),
            "ETP": ("équivalents temps plein", 1)}
EMPLOIS_FAMILLES = {"équivalents temps plein travaillé": "ETPT", "équivalents temps plein": "ETP"}
NOMS_RATIOS = {"PC_PIB": "% du PIB", "PC_DEPENSE": "% de la dépense totale"}  # ratios que l'on recalcule
REGLES = {"indique": "le PIB indiqué par la source, dans le même tableau",
          "depense": "la dépense totale du même périmètre, chez la même source",
          "libre": "non indiqué par la source : chaque série de PIB enregistrée pour l'année est essayée"}
# Deux chiffres consolidés différemment ne mesurent pas la même chose ; « sans objet » se compare à tout.
CONSOLIDATIONS_EXCLUSIVES = {"consolide", "consolide_apu", "non_consolide"}
# Statuts d'un chiffre que sa source peut encore réviser.
REVISABLES = {"provisoire", "semi_definitif", "estimation", "prevision"}


def charger():
    """Pour chaque chiffre, sa version la plus récente chez sa source."""
    derniers = {}
    for r in ressources_chiffres():
        for l in lire(r["path"]):
            cle = (l["source_id"], l["zone"], l["perimetre_id"], l["concept_id"], l["fonction_id"], l["traitements"],
                   l["unite_id"], l["periode"])
            if cle not in derniers or l["version"] > derniers[cle]["version"]:
                derniers[cle] = l
    return derniers


def valeur(ligne):
    """(valeur dans l'unité de base de sa famille, demi-unité de sa dernière décimale, ou unité entière pour une source
    qui tronque, ou rien pour un nombre exact, famille d'unités)."""
    nom, echelle = FAMILLES.get(ligne["unite_id"], (ligne["unite_id"], 1))
    exact = ligne["unite_id"] in DENOMBREMENTS and ligne["concept_id"] not in MESURES
    marge = (0 if exact else 1 if ligne["source_id"] in A_UNE_UNITE_PRES else 0.5) * 10 ** -int(ligne["decimales"]) \
        * echelle
    return float(ligne["valeur"]) * echelle, marge, nom


def depasse(ecart, marge):
    """Vrai si l'écart dépasse la marge des arrondis, au-delà des imprécisions du calcul en virgule flottante."""
    return abs(ecart) > marge * (1 + 1e-9) + 1e-9


def retenu(ligne, deja):
    """Vrai si `ligne` remplace `deja` : une source peut donner une même grandeur dans deux unités d'une même famille,
    dans deux tableaux (l'annexe 2A de l'OFGL donne l'ensemble des groupements à fiscalité propre en milliards d'euros,
    et dans le tableau de leurs types, pour la dernière année de chaque rapport, en millions) ; on retient sa version la
    plus récente, puis la plus précise."""
    return deja is None or (ligne["version"], -valeur(ligne)[1]) > (deja["version"], -valeur(deja)[1])


def montant(derniers, cle):
    """Le chiffre de même fiche que `cle`, exprimé en euros : le numérateur d'un ratio."""
    for unite in ("MD_EUR", "MIO_EUR", "EUR"):
        ligne = derniers.get(cle[:6] + (unite, cle[7]))
        if ligne:
            return valeur(ligne)
    return None


# --- Les contrôles -------------------------------------------------------------------------------------

def comparer(total, parties):
    """Contrôle d'une somme : total et parties sont des lignes de la base ; une partie est (signe, ligne)."""
    t, pt, _ = valeur(total)
    somme = sum(s * valeur(l)[0] for s, l in parties)
    return {"valeur": t, "somme": somme, "juste": not depasse(t - somme, pt + sum(valeur(l)[1] for _, l in parties))}


def sommes(derniers):
    """Identités comptables, pour chaque source, périmètre, fonction et année, en montant ou dans un ratio qui
    s'additionne (RATIOS_ADDITIFS). Une identité ne s'applique qu'à une source qui publie, pour ce périmètre et dans
    cette famille d'unités, le total et chacune des composantes obligatoires ; quand certaines manquent pour une
    fonction ou une année, la somme est dite partielle. Une identité dont une autre, du même total, prolonge les
    composantes s'efface devant elle quand la source publie aussi les composantes obligatoires de celle-ci."""
    groupes, publies = collections.defaultdict(dict), collections.defaultdict(set)
    for k, l in derniers.items():
        if valeur(l)[2] == "euros" or k[6] in RATIOS_ADDITIFS:
            groupes[k[:3] + k[4:]][k[3]] = l
            publies[(k[0], k[2], valeur(l)[2])].add(k[3])

    def termes(composantes):  # (obligatoires, facultatives, exclues), sans leurs marques
        return ([c for c in composantes if c[0] not in "?!"], [c[1:] for c in composantes if c[0] == "?"],
                {c[1:] for c in composantes if c[0] == "!"})

    resultats = []
    for (source, zone, perimetre, fonction, traitements, unite, periode), concepts in sorted(groupes.items()):
        publies_ = publies[(source, perimetre, FAMILLES.get(unite, (unite,))[0])]
        for total, composantes in IDENTITES:
            obligatoires, facultatives, exclues = termes(composantes)
            noms = {c.lstrip("-") for c in obligatoires + facultatives}
            parties = [(-1 if c.startswith("-") else 1, concepts[c.lstrip("-")]) for c in obligatoires + facultatives
                       if c.lstrip("-") in concepts]
            if total not in concepts or not parties or not {c.lstrip("-") for c in obligatoires} <= publies_ or \
                    exclues & set(concepts):
                continue
            if any(t == total and noms < {c.lstrip("-") for o, f, _ in [termes(autres)] for c in o + f} and
                   {c.lstrip("-") for c in termes(autres)[0]} <= publies_ for t, autres in IDENTITES):
                continue
            resultats.append({"source": source, "perimetre": perimetre, "fonction": fonction, "periode": periode,
                              "traitements": traitements, "total": total, "unite": valeur(concepts[total])[2],
                              "complet": all(c.lstrip("-") in concepts for c in obligatoires),
                              **comparer(concepts[total], parties)})
    return resultats


def ventilations(derniers):
    """Un ensemble contre la somme de ses parties, selon la hiérarchie de la table des fonctions : l'ensemble des
    fonctions contre les divisions de la COFOG, les missions du budget général de l'État ou ses comptes (budgets
    annexes, comptes spéciaux), ou les branches de la sécurité sociale, chaque division contre ses groupes, chaque
    mission ou compte contre ses programmes. Les parties d'un ensemble sont celles que la source publie, pour cette
    grandeur, au moins une année ; s'il en manque une année, la ventilation est partielle. Un ensemble consolidé ne se
    compare pas à des parties qui ne le sont pas (les recettes de l'ensemble des branches, hors transferts entre
    branches) : seul s'additionne alors le solde."""
    enfants = collections.defaultdict(list)
    for f in lire("tables/fonctions.csv"):
        if "+" not in f["id"]:
            enfants[f["parent_id"]].append(f["id"])
    groupes, publiees = collections.defaultdict(dict), collections.defaultdict(set)
    for k, l in derniers.items():
        if l["unite_id"] in FAMILLES:
            groupes[k[:4] + k[5:]][k[4]] = l
            publiees[k[:4] + k[5:7]].add(k[4])
    resultats = []
    for cle, par_fonction in sorted(groupes.items()):
        source, zone, perimetre, concept, traitements, unite, periode = cle
        if PLAFONDS_TABLEAUX.fullmatch(concept) and concept.endswith("_LFR_REVISE"):
            continue  # une loi rectificative ne donne que les lignes qu'elle change : section 21 refait ses sommes
        for parent, fils in sorted(enfants.items()):
            fils = [f for f in fils if f in publiees[cle[:6]]]
            presents = [f for f in fils if f in par_fonction]
            if parent not in par_fonction or not presents:
                continue  # pas de ventilation publiée
            if len({par_fonction[f]["consolidation"] for f in [parent] + presents} & CONSOLIDATIONS_EXCLUSIVES) > 1:
                continue  # l'ensemble et ses parties ne mesurent pas la même chose
            resultats.append({"source": source, "perimetre": perimetre, "concept": concept, "fonction": parent,
                              "periode": periode, "complet": len(presents) == len(fils),
                              "unite": valeur(par_fonction[parent])[2],
                              **comparer(par_fonction[parent], [(1, par_fonction[f]) for f in presents])})
    return resultats


def additivite(derniers):
    """Le solde d'un ensemble, sa dette, ou sa part de la dépense consolidée de l'ensemble des administrations
    publiques, égale la somme de ceux de ses parties, comme chaque montant de ses comptes complets ; de même, un poste
    de la situation patrimoniale de la sécurité sociale égale la somme de ses lignes par entité, et un montant d'un
    niveau de collectivités locales la somme de ceux des niveaux qui le composent, en montant comme en nombre de
    budgets."""
    apu = {k[0] for k, l in derniers.items() if l["consolidation"] == "consolide_apu"}
    par_annee = collections.defaultdict(dict)
    for k, l in derniers.items():
        if valeur(l)[2] != "euros" and k[6] not in DENOMBREMENTS:
            continue
        if k[3] in ADDITIFS or re.fullmatch(COMPTES_COMPLETS, k[0]):
            famille = next((f for motif, f in FAMILLES_INSEE.items() if re.fullmatch(motif, k[0])), k[0])
        elif k[3] in DECOMPOSITIONS_PAR_CONCEPT:
            famille = k[0]
        elif k[0] in apu and (l["consolidation"] == "consolide_apu" or k[2] == "S13"):
            famille = k[0]
        else:
            continue
        par_annee[(famille, k[3], k[4], k[6], k[7])][k[2]] = valeur(l)[:2] + (k[0],)
    controles, ecarts = 0, []
    for (famille, concept, fonction, unite, periode), valeurs in sorted(par_annee.items()):
        for ensemble, parties in DECOMPOSITIONS_PAR_CONCEPT.get(concept, DECOMPOSITIONS):
            if any(p[1:] in valeurs for p in parties if p[0] == "!"):
                continue
            parties = [p for p in parties if p[0] not in "?!"] + [p[1:] for p in parties if p[0] == "?" and p[1:] in valeurs]
            if ensemble in valeurs and parties and all(p in valeurs for p in parties):
                controles += 1
                ecart = valeurs[ensemble][0] - sum(valeurs[p][0] for p in parties)
                if depasse(ecart, valeurs[ensemble][1] + sum(valeurs[p][1] for p in parties)):
                    tableaux = sorted({valeurs[p][2] for p in [ensemble] + parties})
                    ecarts.append((famille, concept, fonction, periode, ensemble, parties, tableaux, ecart,
                                   unite if unite in DENOMBREMENTS else "euros"))
    return controles, ecarts


def passerelles(derniers):
    """Chaque passerelle, pour chaque année où figurent tous ses termes : écart entre les deux côtés, marge des
    arrondis, et si l'un des chiffres est encore révisable."""
    index = collections.defaultdict(dict)  # (périmètre, concept, traitement, période) → {source: ligne}, en montant
    for k, l in derniers.items():
        if k[1] == "FR" and k[4] == "" and valeur(l)[2] == "euros" and retenu(l, index[(k[2], k[3], k[5], k[7])].get(k[0])):
            index[(k[2], k[3], k[5], k[7])][k[0]] = l
    annees = sorted({k[7][:4] for k in derniers})

    def lignes(terme, annee):
        source, perimetre, concept = terme[:3]
        modele, traitement = terme[4:6] if len(terme) > 4 else ("{annee}", "")
        periode = modele.format(annee=annee, precedente=str(int(annee) - 1))
        trouvees = index.get((perimetre, concept, traitement, periode), {})
        return {s: l for s, l in trouvees.items() if (s.startswith(source[:-1]) if source.endswith("*") else s == source)}

    resultats = []
    for libelle, gauche, droite in PASSERELLES:
        termes = gauche + droite
        for annee in annees:
            candidats = [lignes(t, annee) for t in termes]
            if not all(candidats):
                continue
            # Les termes d'un même préfixe viennent d'une même source : une évaluation par source commune.
            prefixes = sorted({t[0] for t in termes if t[0].endswith("*")})
            communes = [sorted(set.intersection(*(set(c) for t, c in zip(termes, candidats) if t[0] == p))) for p in prefixes]
            for choix in itertools.product(*communes):
                retenue = dict(zip(prefixes, choix))
                choisies = [c[retenue.get(t[0], t[0])] for t, c in zip(termes, candidats)]
                ecarts = [t[3] * valeur(l)[0] * (1 if i < len(gauche) else -1) for i, (t, l) in enumerate(zip(termes, choisies))]
                marge = sum(valeur(l)[1] for l in choisies)
                resultats.append({"libelle": libelle, "annee": annee, "ecart": sum(ecarts),
                                  "revisable": any(l["statut"] in REVISABLES for l in choisies),
                                  "juste": not depasse(sum(ecarts), marge)})
    return resultats


def comptes_complets(derniers):
    """Pour chaque opération commune, chaque sous-secteur et chaque année : le montant des comptes complets contre celui
    des tableaux des dépenses et recettes, au signe près."""
    index = {(k[0], k[2], k[3], k[7]): l for k, l in derniers.items()
             if k[1] == "FR" and not k[4] and not k[5] and k[6] == "MD_EUR"}
    resultats = collections.defaultdict(list)
    for (source, perimetre, concept, periode), l in sorted(index.items()):
        if COMPTES_ET_TABLEAUX.get(perimetre, ("",))[0] != source:
            continue
        for complets, tableau, signe in OPERATIONS_COMMUNES:
            autre = index.get((COMPTES_ET_TABLEAUX[perimetre][1], perimetre, tableau, periode))
            if concept != complets or autre is None:
                continue
            ecart = valeur(l)[0] - signe * valeur(autre)[0]
            resultats[(complets, tableau, signe)].append({
                "perimetre": perimetre, "annee": periode, "ecart": ecart,
                "juste": not depasse(ecart, valeur(l)[1] + valeur(autre)[1]),
                "revisable": l["statut"] in REVISABLES or autre["statut"] in REVISABLES})
    return resultats


def periode_du_pib(periode):
    """La période du PIB qui sert de dénominateur : l'année, pour un ratio de la fin du quatrième trimestre ; aucune
    pour un autre trimestre, que l'Insee rapporte au cumul du PIB trimestriel, corrigé des variations saisonnières et
    des jours ouvrables, des quatre derniers trimestres, que la base n'a pas."""
    if re.fullmatch(r"[0-9]{4}-T[1-3]", periode):
        return None
    return periode[:4] if re.fullmatch(r"[0-9]{4}-T4", periode) else periode


def ratios(derniers):
    """Recalcule chaque ratio : le même chiffre en montant, divisé par chacun de ses dénominateurs possibles."""
    par_id = {l["id"]: l for l in derniers.values()}
    pib = collections.defaultdict(dict)  # (zone, année) → {source: (valeur, précision)}
    for k, l in derniers.items():
        if k[3] == "SEC2010.B1GQ" and valeur(l)[2] == "euros":
            pib[(k[1], k[7])][k[0]] = valeur(l)[:2]
    resultats = []
    for k, l in sorted(derniers.items()):
        periode = periode_du_pib(k[7])
        numerateur = montant(derniers, k) if k[6] in NOMS_RATIOS and periode else None
        if numerateur is None:
            continue
        indique = par_id.get(l["denominateur_id"])
        if indique:
            regle, attendu, candidats = "indique", indique["source_id"], dict(pib[(k[1], periode)])
            candidats[attendu] = valeur(indique)[:2]
        elif k[6] == "PC_DEPENSE":
            total = montant(derniers, k[:4] + ("",) + k[5:])
            regle, attendu, candidats = "depense", k[0], {k[0]: total[:2]} if total else {}
        else:
            regle, attendu, candidats = "libre", None, dict(pib[(k[1], periode)])
        (n, pn), r, pr = numerateur[:2], float(l["valeur"]), 0.5 * 10 ** -int(l["decimales"])
        par = sorted(s for s, (d, pd) in candidats.items()
                     if d and not depasse(100 * n / d - r, pr + 100 * (pn / d + abs(n) * pd / d ** 2)))
        # Les dénominateurs qui donneraient le ratio publié, arrondis compris.
        implicite = (100 * max(abs(n) - pn, 0) / (abs(r) + pr), 100 * (abs(n) + pn) / (abs(r) - pr)) if abs(r) > pr else None
        resultats.append({"cle": k, "regle": regle, "attendu": attendu, "par": par,
                          "retrouve": attendu in par if attendu else bool(par), "implicite": implicite,
                          "pib": pib[(k[1], periode)] if k[6] == "PC_PIB" else {}})
    return resultats


def concordances(derniers):
    """Compare, pour une même grandeur dans la même famille d'unités, les valeurs de sources différentes."""
    groupes = collections.defaultdict(lambda: collections.defaultdict(dict))
    retenues = {}
    for k, l in derniers.items():
        if re.search(r"_LFR(?:_|$)", l["concept_id"]):
            continue  # ce qu'ouvre, annule ou révise une loi de finances rectificative s'ajoute à ce que font les autres
        v, precision, unite = valeur(l)
        if unite != "écus puis euros" and retenu(l, retenues.get(k[:6] + (unite, k[7]))):
            retenues[k[:6] + (unite, k[7])] = l
            groupes[k[1:6] + (unite,)][k[7]][k[0]] = (v, precision, l["consolidation"], l["statut"])
    paires = collections.defaultdict(lambda: {"comparaisons": 0, "ecarts": []})
    for grandeur, annees in groupes.items():
        for annee, sources in annees.items():
            noms = sorted(sources)
            for i, a in enumerate(noms):
                for b in noms[i + 1:]:
                    (va, pa, ca, sa), (vb, pb, cb, sb) = sources[a], sources[b]
                    if ca != cb and {ca, cb} <= CONSOLIDATIONS_EXCLUSIVES:
                        continue  # pas la même grandeur
                    p = paires[(a, b, grandeur)]
                    p["comparaisons"] += 1
                    if depasse(va - vb, pa + pb):
                        p["ecarts"].append((annee, va - vb, sa in REVISABLES or sb in REVISABLES))
    return paires


# Comptes de chaque collectivité (data.ofgl.fr) : le niveau des annexes de l'OFGL auquel se compare la somme des
# collectivités de chaque jeu de données, et les catégories de collectivités qu'il compte (toutes si rien) : les annexes
# comptent la métropole de Lyon (« ML ») avec les groupements à fiscalité propre et la Ville de Paris (« PARIS ») avec
# les communes, que le jeu des départements donne aussi ; les quatre montants de chaque ligne, avec l'annexe et le
# suffixe de périmètre du total auquel se compare leur somme.
NIVEAUX_COLLECTIVITES = {"ofgl.base-gfp-consolidee": ("GFP", None), "ofgl.base-communes-consolidee": ("COMMUNES", None),
                         "ofgl.base-departements-consolidee": ("DEPARTEMENTS", {"DEPT"}),
                         "ofgl.base-regions-consolidee": ("REGIONS_CTU", None),
                         "ofgl.base-syndicats-consolidee": ("SYNDICATS", None)}
# Les annexes ne donnent pas de total des établissements publics locaux, des SDIS ni des centres d'action sociale.
NIVEAUX_COLLECTIVITES.update({s: (None, None) for s in ("ofgl.base-epl-consolidee", "ofgl.base-sdis", "ofgl.base-ccas-cias")})
BUDGETS = [("budget principal", "ofgl.annexe-2a", "_BP"), ("budgets annexes", "ofgl.annexe-2b", "_BA"),
           ("flux croisés", None, None), ("consolidé", "ofgl.annexe-2c", "_BP_BA")]
BUDGET_SEUL = "budget par budget"  # le seul montant d'une ligne d'un jeu publié budget par budget
# Grandeurs des annexes que les comptes de chaque collectivité ne donnent qu'en parties : la trésorerie nette est la
# différence des dépôts au Trésor et des crédits de trésorerie.
EN_PARTIES = {"COMPTES_LOCAUX.TRESORERIE_NETTE": [(1, "COMPTES_LOCAUX.DEPOTS_TRESOR"),
                                                  (-1, "COMPTES_LOCAUX.CREDITS_TRESORERIE")]}
# Chaque département et chaque région contre sa fiche dans les publications de la DGCL, qui donnent leurs budgets
# principaux : la publication et le périmètre de chaque collectivité, d'après son code de département ou de région, sauf
# celles qui ont leur propre fiche et celles que le portail ne code pas ainsi (« 67A » pour le Bas-Rhin, le Haut-Rhin et
# la Collectivité européenne d'Alsace).
FICHES_DGCL = {"ofgl.base-departements-consolidee": ("dgcl.finances-departements", "DEP_{dep_code}_BP"),
               "ofgl.base-regions-consolidee": ("dgcl.finances-regions", "REG_{reg_code}_BP")}
PERIMETRES_DGCL = {"226700011": "DEP_67_BP", "226800019": "DEP_68_BP", "200094332": "CEA_BP",
                   "200046977": "METROPOLE_LYON_BP", "217500016": "VILLE_DE_PARIS_BP",
                   "200076958": "COLLECTIVITE_DE_CORSE_BP", "200055507": "CTU_MARTINIQUE_BP",
                   "200052678": "CTU_GUYANE_BP"}
# La dotation globale de fonctionnement que l'État notifie à chaque collectivité, d'après les fichiers de répartition de
# la DGCL, contre celle que la collectivité inscrit à ses comptes (agrégat « Dotation globale de fonctionnement », tous
# budgets). La commune se retrouve par son code Insee de l'exercice, le groupement par son numéro Siren, le département
# par son code, le Bas-Rhin et le Haut-Rhin avec la Collectivité européenne d'Alsace, que les comptes codent tous
# « 67A ». La métropole de Lyon et la Ville de Paris, que deux jeux des comptes donnent, se comparent une fois, avec les
# deux parts de leur dotation : celles d'un groupement et d'un département, celles d'une commune et d'un département. La
# collectivité de Corse et les collectivités territoriales uniques de Martinique et de Guyane ont leurs comptes dans le
# jeu des régions, les syndicats touristiques du jeu des dotations des groupements, dans celui des syndicats.
COMMUNES, GFP, SYNDICATS = ofgl.COMMUNES, "ofgl.base-gfp-consolidee", "ofgl.base-syndicats-consolidee"
DEPARTEMENTS, REGIONS = "ofgl.base-departements-consolidee", "ofgl.base-regions-consolidee"
DGF = "COMPTES_LOCAUX.DGF"
COMPTES_DES_DOTATIONS = {"ofgl.dotations-communes": COMMUNES, "ofgl.dotations-gfp": GFP,
                         "ofgl.dotations-departements": DEPARTEMENTS}
UNITES_DGF = {"MET69": (GFP, "200046977"), "75": (COMMUNES, "217500016"), "20": (REGIONS, "200076958"),
              "972": (REGIONS, "200055507"), "973": (REGIONS, "200052678")}
TERRITOIRES_DGF = {"67": "67A", "68": "67A"}
NIVEAUX_DGF = {COMMUNES: "communes", GFP: "groupements à fiscalité propre", SYNDICATS: "syndicats",
               DEPARTEMENTS: "départements", REGIONS: "collectivités uniques"}
# Ce que chaque collectivité de niveau départemental déclare verser au SDIS de son territoire, contre ce que celui-ci
# déclare recevoir à son budget principal. Le jeu des départements désigne par « 67A » le Bas-Rhin, le Haut-Rhin puis
# la Collectivité européenne d'Alsace, et par « 691 » la métropole de Lyon ; Paris, les Hauts-de-Seine, la
# Seine-Saint-Denis et le Val-de-Marne n'ont pas de SDIS, la brigade de sapeurs-pompiers de Paris y tenant ce rôle. Dans
# le jeu des régions, la collectivité de Corse et les collectivités territoriales uniques de Martinique et de Guyane ont
# les compétences d'un département.
SDIS = "ofgl.base-sdis"
PAYEURS_SDIS = {"ofgl.base-departements-consolidee", "ofgl.base-regions-consolidee"}
CONTRIBUTIONS_SDIS = "COMPTES_LOCAUX.CONTRIBUTIONS_SDIS"
TERRITOIRES_SDIS = {"67A": ("67", "68"), "691": ("69",)}
SANS_SDIS = {"75", "92", "93", "94"}
SDIS_DES_REGIONS = {"200076958": ("2A", "2B"), "200055507": ("972",), "200052678": ("973",)}
# Rubriques du SDIS où se lit la contribution : les participations des départements, sauf pour la métropole de Lyon et
# les collectivités territoriales uniques, que leur SDIS inscrit parmi les autres participations, puis parmi celles
# des groupements à fiscalité propre ; les collectivités territoriales uniques se comparent aussi aux participations
# des départements, que le SDIS de Martinique emploie en 2016.
_DEP, _GFP, _AUTRES = (f"COMPTES_LOCAUX.{c}" for c in ("PARTICIPATIONS_DEPARTEMENTS", "PARTICIPATIONS_GFP",
                                                       "AUTRES_PARTICIPATIONS_FONCTIONNEMENT"))
RUBRIQUES_SDIS = {"200046977": (_GFP, _AUTRES), "200055507": (_DEP, _GFP, _AUTRES), "200052678": (_DEP, _GFP, _AUTRES)}
# Dépenses de chaque département par fonction (présentation fonctionnelle) : chaque montant y figure à chacun des niveaux
# de sa fonction, d'un à quatre chiffres, et un montant nul n'a pas de ligne. Pour chaque budget et chaque agrégat, une
# fonction se compare à la somme de ses sous-fonctions ; dans chaque fonction s'appliquent les identités comptables
# dont le jeu publie tous les termes ; la somme des fonctions de premier niveau du budget principal de chaque
# collectivité, puis celle de ses budgets annexes réunis, se compare à ses comptes consolidés.
FONCTIONNELLE = "ofgl.base-departements-fonctionnelle"
BUDGET_PRINCIPAL = "1"  # « cbudg » du budget principal, « 3 » pour un budget annexe
# Fiscalité directe locale (fichier REI de la DGFiP, d'après l'OFGL) : le produit de chaque ligne qui donne sa base et
# son taux net contre leur produit ; le taux net contre le taux voté ; la taxe d'enlèvement des ordures ménagères
# recensée sur l'ensemble des communes contre celle qu'inscrivent les comptes consolidés des communes, des groupements
# à fiscalité propre et des syndicats, le REI ne disant pas lequel la perçoit.
FISCALE = "ofgl.base-fiscale-simplifiee"
TEOM = "COMPTES_LOCAUX.TEOM"
COMPTES_TEOM = (COMMUNES, GFP, SYNDICATS)
SEUIL_PRODUIT = 0.01  # écart relatif du produit à la base multipliée par le taux au-delà duquel une ligne est citée


def listes_collectivites():
    """{(source, exercice): {siren: fiche}} : la liste la plus récente des collectivités de chaque exercice."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    retenues = sorted(ofgl.listes_retenues().items())
    listes = en_parallele(fiches_collectivites, [(fichiers[i["fichier_id"]],) for _, i in retenues],
                          poids=[int(fichiers[i["fichier_id"]]["octets"]) for _, i in retenues])
    return {cle: liste for (cle, _), liste in zip(retenues, listes)}


def fiches_collectivites(fichier):
    """{siren: fiche} d'une copie de la liste des collectivités d'un exercice."""
    return ofgl.collectivites(fichier)[0]


def montants_retenus():
    """{(source, exercice): inscription} : la copie des montants la plus récente de chaque exercice de chaque jeu."""
    retenus = {}
    for i in lire("tables/fichiers_collectivites.csv"):
        cle = (i["source_id"], i["exercice"])
        if i["contenu"] == "montants" and (cle not in retenus or i["version"] > retenus[cle]["version"]):
            retenus[cle] = i
    return retenus


def identites_comptables(controles, identites, source, exercice, cle, montants, lus):
    """Les identités comptables d'une collectivité, ou d'un budget (`cle`), sur ses montants {concept: valeurs} : `lus`
    donne, pour chacun des montants d'une ligne, son libellé et la place de sa valeur et de sa marge d'arrondi. Une
    identité dont aucune partie n'a de ligne ne s'applique pas."""
    for total, composantes in identites:
        obligatoires = [c for c in composantes if c[0] not in "?!"]
        if total not in montants or any(c.lstrip("-") not in montants for c in obligatoires) or \
                any(c[1:] in montants for c in composantes if c[0] == "!"):
            continue
        parties = [(-1 if c.startswith("-") else 1, c.lstrip("-")) for c in
                   obligatoires + [c[1:] for c in composantes if c[0] == "?"] if c.lstrip("-") in montants]
        if not parties:
            continue
        for budget, k, m in lus:
            ecart = montants[total][k] - sum(s * montants[c][k] for s, c in parties)
            entree = controles[(source, total, tuple(c for _, c in parties), budget)]
            entree[0] += 1
            if depasse(ecart, montants[total][m] + sum(montants[c][m] for _, c in parties)):
                entree[1] += 1
                if entree[2] is None or abs(ecart) > abs(entree[2][0]):
                    entree[2] = (ecart, cle, exercice)


def collectivites(derniers, listes):
    """Pour chaque jeu des comptes de chaque collectivité et chaque exercice, dans sa version la plus récente : les lignes
    dont le montant consolidé n'est pas le budget principal plus les budgets annexes moins les flux croisés ; les
    identités comptables de chaque collectivité, pour chacun des quatre montants ; les comptes d'une collectivité que
    deux jeux donnent ; la somme des collectivités contre les totaux des annexes 2A (budgets principaux), 2B (budgets
    annexes) et 2C (consolidés) des rapports de l'OFGL ; le budget principal de chaque département et de chaque région
    contre sa fiche de la DGCL. Pour un jeu publié budget par budget : les identités comptables de chaque budget. Enfin,
    les contributions des collectivités de niveau départemental aux SDIS contre les participations que ceux-ci
    reçoivent."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    agregats = {a["agregat"]: a for a in lire("tables/agregats_ofgl.csv")}
    # Le jeu fonctionnel des départements et celui de la fiscalité directe locale ont leurs propres contrôles
    # (fonctions_departements, fiscalite_locale).
    a_part = ofgl.PAR_FONCTION | ofgl.FISCALITE
    retenus = {cle: i for cle, i in montants_retenus().items() if cle[0] not in a_part}
    presences = collections.defaultdict(list)  # (exercice, siren) → jeux dont la liste porte la collectivité
    for (source, exercice), fiches in listes.items():
        if source in ofgl.DOTATIONS or source in a_part:
            continue
        for siren in sorted({f["siren"] for f in fiches.values()}) if source in ofgl.PAR_BUDGET else fiches:
            presences[(exercice, siren)].append(source)
    doubles = {cle: jeux for cle, jeux in presences.items() if len(jeux) > 1}
    identites = [(t, c) for t, c in IDENTITES if t.startswith("COMPTES_LOCAUX.")]
    exercices, sommes_controlees, fiches_controlees, comptes_doubles = [], [], [], {}
    controles = collections.defaultdict(lambda: [0, 0, None])  # (source, total, budget) → [vérifiées, en écart, pire]
    contributions = {}  # (exercice, source, siren) → (contribution aux SDIS, tous budgets, marge d'arrondi)
    teom = collections.defaultdict(lambda: [0.0, 0.0])  # (exercice, source) → [TEOM, tous budgets, marge d'arrondi]
    # (exercice, département du SDIS, concept) → [participation reçue au budget principal, marge] ; (exercice,
    # département) → nom du SDIS
    participations, noms_sdis = collections.defaultdict(lambda: [0.0, 0.0]), {}
    # (exercice, jeu des dotations, collectivité) → {variable: (montant notifié, marge)} ; (exercice, jeu des comptes,
    # siren) → (dotation globale de fonctionnement inscrite, tous budgets, marge)
    notifiees, inscrites = collections.defaultdict(dict), {}
    for (source, exercice), inscrit in sorted(retenus.items()):
        if source in ofgl.DOTATIONS:
            for code, variable, montant_, marge_ in ofgl.montants_dotations(fichiers[inscrit["fichier_id"]], marges=True):
                notifiees[(exercice, source, code)][variable] = (montant_, marge_)
            continue
        niveau, categories = NIVEAUX_COLLECTIVITES[source]
        fiches = listes.get((source, exercice))  # sans liste, ni catégories ni codes : pas de somme triée ni de fiche
        if source in ofgl.PAR_BUDGET:
            # Un jeu publié budget par budget : un montant par ligne, ni consolidation, ni total publié.
            par_budget, sirens = collections.defaultdict(dict), set()
            for siren, budget, agregat, montant_, marge_ in ofgl.montants_budgets(fichiers[inscrit["fichier_id"]],
                                                                                  agregats, marges=True):
                par_budget[budget][agregats[agregat]["concept_id"]] = (montant_, marge_)
                sirens.add(siren)
            exercices.append((source, exercice, inscrit["version"], inscrit["statut"], len(sirens),
                              int(inscrit["lignes"]), None))
            for budget, montants in par_budget.items():
                identites_comptables(controles, identites, source, exercice, budget, montants, [(BUDGET_SEUL, 0, 1)])
                fiche = (fiches or {}).get(budget)
                if source == SDIS and fiche is not None and fiche["cbudg"] == "1":
                    noms_sdis[(exercice, fiche["code_dep"])] = fiche["lbudg"]
                    for concept in (_DEP, _GFP, _AUTRES):
                        if concept in montants:
                            cellule = participations[(exercice, fiche["code_dep"], concept)]
                            cellule[0] += montants[concept][0]
                            cellule[1] += montants[concept][1]
            continue
        par_siren, lignes_en_ecart = collections.defaultdict(dict), 0
        sommes = collections.defaultdict(lambda: [0.0] * 8)  # quatre montants, puis leurs marges d'arrondi
        for siren, agregat, *montants in ofgl.montants(fichiers[inscrit["fichier_id"]], agregats, marges=True):
            concept = agregats[agregat]["concept_id"]
            par_siren[siren][concept] = montants
            lignes_en_ecart += depasse(montants[0] + montants[1] - montants[2] - montants[3], sum(montants[4:]))
            if categories is None or fiches is not None and fiches.get(siren, {}).get("categ") in categories:
                for k in range(8):
                    sommes[concept][k] += montants[k]
        exercices.append((source, exercice, inscrit["version"], inscrit["statut"], len(par_siren), int(inscrit["lignes"]),
                          lignes_en_ecart))
        comptes_doubles.update({(source, exercice, s): par_siren[s] for s in par_siren if (exercice, s) in doubles})
        if source in PAYEURS_SDIS:
            contributions.update({(exercice, source, s): (m[CONTRIBUTIONS_SDIS][3], m[CONTRIBUTIONS_SDIS][7])
                                  for s, m in par_siren.items() if CONTRIBUTIONS_SDIS in m})
        inscrites.update({(exercice, source, s): (m[DGF][3], m[DGF][7]) for s, m in par_siren.items() if DGF in m})
        if source in COMPTES_TEOM:
            for m in par_siren.values():
                if TEOM in m:
                    teom[(exercice, source)][0] += m[TEOM][3]
                    teom[(exercice, source)][1] += m[TEOM][7]
        if source in FICHES_DGCL and fiches is not None:
            # Un agrégat que le jeu publie pour d'autres collectivités de l'exercice, mais pas pour celle-ci, y vaut zéro.
            publication, modele = FICHES_DGCL[source]
            publies = sorted(set().union(*par_siren.values()))
            for siren, montants in par_siren.items():
                if siren not in fiches:
                    continue
                perimetre = PERIMETRES_DGCL.get(siren) or modele.format(**fiches[siren])
                for concept in publies:
                    m = montants.get(concept, [0.0] * 8)
                    publie = derniers.get((publication, "FR", perimetre, concept, "", "", "MIO_EUR", exercice))
                    if publie is not None:
                        v, marge, _ = valeur(publie)
                        fiches_controlees.append((source, concept, exercice, siren, m[0] - v,
                                                  not depasse(m[0] - v, marge + m[4]),
                                                  inscrit["statut"] == "provisoire" or publie["statut"] in REVISABLES))
        for siren, montants in par_siren.items():
            identites_comptables(controles, identites, source, exercice, siren, montants,
                                 [(budget, k, 4 + k) for k, (budget, _, _) in enumerate(BUDGETS)])
        if niveau is None:
            continue
        for concept, parties in EN_PARTIES.items():
            if concept not in sommes and all(c in sommes for _, c in parties):
                sommes[concept] = ([sum(s * sommes[c][k] for s, c in parties) for k in range(4)]
                                   + [sum(sommes[c][k] for _, c in parties) for k in range(4, 8)])
        for concept, somme in sorted(sommes.items()):
            for k, (budget, annexe, suffixe) in enumerate(BUDGETS):
                publie = derniers.get((annexe, "FR", f"{niveau}{suffixe}", concept, "", "", "MD_EUR", exercice))
                if publie is None:
                    continue
                v, marge, _ = valeur(publie)
                ecart = somme[k] - v
                sommes_controlees.append((source, budget, concept, exercice, ecart,
                                          not depasse(ecart, marge + somme[4 + k]),
                                          inscrit["statut"] == "provisoire" or publie["statut"] in REVISABLES))
    # Une collectivité que deux jeux donnent, comme la métropole de Lyon et la Ville de Paris : pour chaque agrégat
    # qu'ils ont en commun, les quatre montants de l'un contre ceux de l'autre.
    # (exercice, siren, deux jeux, montants comparés, écarts [(concept, montant, écart)], agrégats du seul premier jeu,
    # agrégats du seul second)
    memes = []
    for (exercice, siren), jeux in sorted(doubles.items()):
        for ja, jb in itertools.combinations(sorted(jeux), 2):
            a, b = comptes_doubles.get((ja, exercice, siren)), comptes_doubles.get((jb, exercice, siren))
            if a is None or b is None:  # un jeu publié budget par budget : présente, sans montants comparables
                memes.append((exercice, siren, (ja, jb), 0, [], set(), set()))
                continue
            communs = sorted(set(a) & set(b))
            ecarts = [(c, BUDGETS[k][0], a[c][k] - b[c][k]) for c in communs for k in range(4)
                      if depasse(a[c][k] - b[c][k], a[c][4 + k] + b[c][4 + k])]
            memes.append((exercice, siren, (ja, jb), 4 * len(communs), ecarts, set(a) - set(b), set(b) - set(a)))
    return (exercices, controles, sommes_controlees, memes, fiches_controlees,
            (dotations_dgf(listes, notifiees, inscrites), flux_sdis(listes, contributions, participations, noms_sdis)),
            teom)


def unite_dgf(listes, insee, exercice, source, code):
    """Les comptes auxquels se compare la dotation notifiée à une collectivité : (jeu des comptes, numéro Siren), ou pour
    un département (jeu des départements, code de département) ; rien si elle n'a pas de comptes dans ces jeux. Un code
    du jeu des départements désigne un département des comptes s'il en est un, sinon la collectivité qui en tient lieu
    (la Ville de Paris depuis 2019)."""
    if source == "ofgl.dotations-communes":
        siren = insee.get((exercice, code))
        return (COMMUNES, siren) if siren else None
    if source == "ofgl.dotations-gfp":
        return next(((jeu, code) for jeu in (GFP, SYNDICATS) if code in listes.get((jeu, exercice), {})), None)
    departement = TERRITOIRES_DGF.get(code, code)
    if any(f["dep_code"] == departement and f["categ"] == "DEPT" for f in listes.get((DEPARTEMENTS, exercice), {}).values()):
        return (DEPARTEMENTS, departement)
    if code in UNITES_DGF:
        jeu, siren = UNITES_DGF[code]
        return (jeu, siren) if siren in listes.get((jeu, exercice), {}) else None
    return None


def sirens_dgf(listes, exercice, unite):
    """Les collectivités dont les comptes forment une unité : une seule, ou les départements d'un même code."""
    jeu, cle = unite
    if jeu != DEPARTEMENTS:
        return [cle]
    return sorted(s for s, f in listes.get((jeu, exercice), {}).items() if f["dep_code"] == cle and f["categ"] == "DEPT")


def dotations_dgf(listes, notifiees, inscrites):
    """La dotation globale de fonctionnement que l'État notifie contre celle que chaque collectivité inscrit à ses
    comptes : les identités de la dotation notifiée {(source, total, parties, montant): [vérifiées, en écart, pire]}, les
    comparaisons [(exercice, unité, dotations [(source, code)], notifié, inscrit, égaux à l'arrondi près)], les
    dotations notifiées à une collectivité sans comptes [(exercice, source, code, notifié)], les dotations inscrites
    sans notification [(exercice, jeu des comptes, siren, inscrit)], pour les exercices dont on a les deux, et les
    dotations notifiées en parties seulement, sans total [(exercice, source, code)], qui ne se comparent pas."""
    identites = collections.defaultdict(lambda: [0, 0, None])
    insee = {(exercice, f["insee"]): s for (jeu, exercice), fiches in listes.items() if jeu == COMMUNES
             for s, f in fiches.items()}
    unites = collections.defaultdict(lambda: [[], 0.0, 0.0])  # (exercice, unité) → [dotations, notifié, marge]
    sans_comptes, sans_total, exercices = [], [], collections.defaultdict(set)  # jeu des comptes → exercices comparés
    lues = set()  # comptes auxquels se compare une dotation, ou qu'une dotation sans total laisse sans comparaison
    for (exercice, source, code), montants in sorted(notifiees.items()):
        total, *parties = ofgl.DOTATIONS[source][2]
        identites_comptables(identites, [(total, ["?" + p for p in parties])], source, exercice, code, montants,
                             [(BUDGET_SEUL, 0, 1)])
        if total not in montants:
            sans_total.append((exercice, source, code))
        if (COMPTES_DES_DOTATIONS[source], exercice) not in listes:
            continue
        exercices[COMPTES_DES_DOTATIONS[source]].add(exercice)
        unite = unite_dgf(listes, insee, exercice, source, code)
        if total not in montants:
            if unite is not None:
                lues.update((exercice, unite[0], s) for s in sirens_dgf(listes, exercice, unite))
            continue
        if unite is None:
            sans_comptes.append((exercice, source, code, montants[total][0]))
            continue
        groupe = unites[(exercice, unite)]
        groupe[0].append((source, code))
        groupe[1] += montants[total][0]
        groupe[2] += montants[total][1]
    comparaisons = []
    for (exercice, unite), (dotations, notifie, marge) in sorted(unites.items()):
        sirens = sirens_dgf(listes, exercice, unite)
        cellules = [inscrites.get((exercice, unite[0], s), (0.0, 0.0)) for s in sirens]
        lues.update((exercice, unite[0], s) for s in sirens)
        inscrit, marge_inscrit = sum(c[0] for c in cellules), sum(c[1] for c in cellules)
        comparaisons.append((exercice, unite, dotations, notifie, inscrit,
                             not depasse(notifie - inscrit, marge + marge_inscrit)))
    # Une dotation inscrite que rien ne notifie, dans un jeu et un exercice comparés : le jeu des départements ne compte
    # que ses départements, la métropole de Lyon et la Ville de Paris se comparant avec les groupements et les communes.
    exercices[REGIONS], exercices[SYNDICATS] = exercices[DEPARTEMENTS], exercices[GFP]
    sans_notification = [(exercice, jeu, siren, m) for (exercice, jeu, siren), (m, _) in sorted(inscrites.items())
                         if exercice in exercices.get(jeu, ()) and (exercice, jeu, siren) not in lues and m
                         and (jeu != DEPARTEMENTS or listes.get((jeu, exercice), {}).get(siren, {}).get("categ") == "DEPT")]
    return identites, comparaisons, sans_comptes, sans_notification, sans_total


def flux_sdis(listes, contributions, participations, noms_sdis):
    """Les contributions aux SDIS contre les participations reçues : les comparaisons [(exercice, payeurs [(source,
    siren)], départements des SDIS, rubriques, noms des SDIS, versé, reçu, égaux à l'arrondi près)], les contributions
    sans SDIS [(exercice, source, siren, versé, territoire reconnu)], et les participations des départements
    qu'aucune contribution ne déclare [(exercice, département du SDIS, nom du SDIS, reçu)]."""
    groupes = collections.defaultdict(lambda: [[], 0.0, 0.0])  # (exercice, SDIS, rubriques) → [payeurs, versé, marge]
    sans_sdis = []
    for (exercice, source, siren), (verse, marge) in sorted(contributions.items()):
        if source == "ofgl.base-regions-consolidee":
            codes = SDIS_DES_REGIONS.get(siren)
        else:
            dep = listes.get((source, exercice), {}).get(siren, {}).get("dep_code")
            codes = () if dep in SANS_SDIS else TERRITOIRES_SDIS.get(dep, (dep,)) if dep else None
        if not codes:
            sans_sdis.append((exercice, source, siren, verse, codes is not None))
            continue
        groupe = groupes[(exercice, codes, RUBRIQUES_SDIS.get(siren, (_DEP,)))]
        groupe[0].append((source, siren))
        groupe[1] += verse
        groupe[2] += marge
    comparaisons, lues = [], set()
    for (exercice, codes, rubriques), (payeurs, verse, marge) in sorted(groupes.items()):
        cellules = [participations.get((exercice, code, r), [0.0, 0.0]) for code in codes for r in rubriques]
        lues.update((exercice, code, r) for code in codes for r in rubriques)
        recu, marge_recu = sum(c[0] for c in cellules), sum(c[1] for c in cellules)
        nom_sdis = " et ".join(noms_sdis.get((exercice, code), code) for code in codes)
        comparaisons.append((exercice, payeurs, codes, rubriques, nom_sdis, verse, recu,
                             not depasse(verse - recu, marge + marge_recu)))
    orphelines = [(exercice, code, noms_sdis.get((exercice, code), code), m) for (exercice, code, r), (m, _) in
                  sorted(participations.items()) if r == _DEP and (exercice, code, r) not in lues and m]
    return comparaisons, sans_sdis, orphelines


def termes_identite(composantes):
    """[(signe, concept)] des composantes d'une identité, sans leurs marques."""
    termes = [c.lstrip("?!") for c in composantes]
    return [(-1 if t.startswith("-") else 1, t.lstrip("-")) for t in termes]


def fonctions_departements(listes):
    """Pour chaque exercice du jeu fonctionnel des départements, dans sa version la plus récente : les budgets de chaque
    nomenclature ; chaque fonction contre la somme de ses sous-fonctions, pour chaque budget et chaque agrégat ; les
    identités comptables dans chaque fonction de chaque budget, une partie sans ligne valant zéro ; la somme des
    fonctions de premier niveau de chaque collectivité contre ses comptes consolidés, budget principal puis budgets
    annexes. Pour l'ensemble des exercices : les libellés de chaque fonction et les regroupements du portail."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    agregats = {a["agregat"]: a for a in lire("tables/agregats_ofgl.csv")}
    retenus = montants_retenus()
    identites_locales = [(t, termes_identite(cs)) for t, cs in IDENTITES if t.startswith("COMPTES_LOCAUX.")]
    exercices = []  # (exercice, version, statut, {(nomenclature, type de budget): budgets}, lignes)
    sous_fonctions = [0, 0]  # fonctions comparées à leurs sous-fonctions, égales
    # (exercice, siren, budget, nomenclature, concept, fonction, libellé, montant, somme des sous-fonctions)
    ecarts_sous_fonctions = []
    identites = collections.defaultdict(lambda: [0, 0, None])  # (total, parties) → [vérifiées, en écart, pire]
    consolides = []  # (exercice, siren, budgets, concept, somme des fonctions, consolidé, égaux)
    absents = []  # (exercice, siren, jeu qui ne le donne pas)
    # (nomenclature, fonction) → {libellé: exercices}
    libelles = collections.defaultdict(lambda: collections.defaultdict(set))
    regroupements = collections.defaultdict(set)  # (nomenclature, fonction) → regroupements
    for (source, exercice), inscrit in sorted(retenus.items()):
        if source != FONCTIONNELLE:
            continue
        fiches = listes.get((FONCTIONNELLE, exercice), {})
        par_agregat = collections.defaultdict(dict)  # (budget, concept) → {fonction: (montant, marge)}
        par_fonction = collections.defaultdict(dict)  # (budget, fonction) → {concept: (montant, marge)}
        sirens, nomenclatures, publies, noms = {}, {}, set(), {}  # noms : (nomenclature, fonction) → premier libellé
        for siren, budget, nomen, fonction, libelle, regroupement, agregat, montant_, marge_ in \
                ofgl.montants_fonctions(fichiers[inscrit["fichier_id"]], agregats, marges=True):
            concept = agregats[agregat]["concept_id"]
            par_agregat[(budget, concept)][fonction] = (montant_, marge_)
            par_fonction[(budget, fonction)][concept] = (montant_, marge_)
            sirens[budget], nomenclatures[budget] = siren, nomen
            publies.add(concept)
            libelles[(nomen, fonction)][libelle].add(exercice)
            noms.setdefault((nomen, fonction), libelle)
            regroupements[(nomen, fonction)].add(regroupement)
        # Le type de chaque budget, d'après sa fiche (« ? » sans fiche) ; les collectivités du jeu.
        types = {b: "?" if b not in fiches else "BP" if fiches[b]["cbudg"] == BUDGET_PRINCIPAL else "BA" for b in sirens}
        collectivites_ = set(sirens.values())
        exercices.append((exercice, inscrit["version"], inscrit["statut"],
                          collections.Counter((nomenclatures[b], types[b]) for b in sirens), int(inscrit["lignes"])))
        # Chaque fonction dont une sous-fonction a une ligne contre la somme de ses sous-fonctions.
        for (budget, concept), par_code in par_agregat.items():
            enfants = collections.defaultdict(list)  # fonction → ses sous-fonctions qui ont une ligne
            for f in par_code:
                if len(f) > 1:
                    enfants[f[:-1]].append(f)
            for parent, liste in sorted(enfants.items()):
                m, marge_ = par_code.get(parent, (0.0, 0.0))
                somme = sum(par_code[f][0] for f in liste)
                sous_fonctions[0] += 1
                if depasse(m - somme, marge_ + sum(par_code[f][1] for f in liste)):
                    ecarts_sous_fonctions.append((exercice, sirens[budget], budget, nomenclatures[budget], concept,
                                                  parent, noms.get((nomenclatures[budget], parent), ""), m, somme))
                else:
                    sous_fonctions[1] += 1
        # Les identités dont le jeu publie, cet exercice, le total et toutes les parties.
        applicables = [(t, p) for t, p in identites_locales if t in publies and all(c in publies for _, c in p)]
        for (budget, fonction), montants in par_fonction.items():
            for total, parties in applicables:
                if total not in montants and not any(c in montants for _, c in parties):
                    continue
                termes = {c: montants.get(c, (0.0, 0.0)) for c in [total] + [c for _, c in parties]}
                ecart = termes[total][0] - sum(s * termes[c][0] for s, c in parties)
                entree = identites[(total, tuple(c for _, c in parties))]
                entree[0] += 1
                if depasse(ecart, sum(v[1] for v in termes.values())):
                    entree[1] += 1
                    if entree[2] is None or abs(ecart) > abs(entree[2][0]):
                        entree[2] = (ecart, exercice, budget, fonction)
        # La somme des fonctions de premier niveau, budget principal puis budgets annexes réunis, contre les comptes
        # consolidés de la collectivité.
        sommes = collections.defaultdict(lambda: [0.0, 0.0])  # (siren, budgets, concept) → [somme, marge]
        for (budget, concept), par_code in par_agregat.items():
            if types[budget] == "?":
                continue
            cellule = sommes[(sirens[budget], types[budget], concept)]
            for f, (m, marge_) in par_code.items():
                if len(f) == 1:
                    cellule[0] += m
                    cellule[1] += marge_
        temoin = retenus.get((DEPARTEMENTS, exercice))
        if temoin is None or not fiches:  # sans liste, le type de chaque budget n'est pas connu
            continue
        comptes = {}  # (siren, budgets, concept) → (montant, marge)
        for siren, agregat, bp, ba, _, _, marge_bp, marge_ba, _, _ in ofgl.montants(fichiers[temoin["fichier_id"]],
                                                                                    agregats, marges=True):
            concept = agregats[agregat]["concept_id"]
            if concept in publies:
                comptes[(siren, "BP", concept)] = (bp, marge_bp)
                comptes[(siren, "BA", concept)] = (ba, marge_ba)
        a_comptes = {cle[0] for cle in comptes}
        absents += [(exercice, s, DEPARTEMENTS) for s in sorted(collectivites_ - a_comptes)]
        absents += [(exercice, s, FONCTIONNELLE) for s in sorted(a_comptes - collectivites_)]
        for cle in sorted(set(sommes) | set(comptes)):
            if cle[0] not in a_comptes or cle[0] not in collectivites_:
                continue
            somme, marge_somme = sommes.get(cle, (0.0, 0.0))
            publie, marge_publie = comptes.get(cle, (0.0, 0.0))
            if somme or publie:
                consolides.append((exercice, *cle, somme, publie, not depasse(somme - publie, marge_somme + marge_publie)))
    return (exercices, sous_fonctions, ecarts_sous_fonctions, identites, consolides, absents, libelles,
            regroupements)


def fiscalite_locale():
    """Pour chaque exercice du jeu de la fiscalité directe locale, dans sa version la plus récente : les communes, les
    lignes et celles que masque le secret statistique ; pour chaque taxe et chaque bénéficiaire, le produit contre la
    base multipliée par le taux net, et le taux net contre le taux voté ; la taxe d'enlèvement des ordures ménagères
    recensée sur l'ensemble des communes."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    exercices = []  # (exercice, version, statut, communes, lignes, lignes sous secret statistique)
    # (taxe, bénéficiaire) → [lignes comparées, égales à l'arrondi près, écart de moins de SEUIL_PRODUIT, au-delà, pire
    # écart au-delà (écart, base multipliée par le taux, exercice, commune)]
    produits = collections.defaultdict(lambda: [0, 0, 0, 0, None])
    taux = collections.Counter()  # (taxe, bénéficiaire) → lignes dont le taux net n'est pas le taux voté
    teom = collections.defaultdict(lambda: [0.0, 0.0])  # exercice → [TEOM recensée, marge d'arrondi]
    for (source, exercice), inscrit in sorted(montants_retenus().items()):
        if source != FISCALE:
            continue
        lues = ofgl.montants_fiscalite(fichiers[inscrit["fichier_id"]], marges=True)
        exercices.append((exercice, inscrit["version"], inscrit["statut"], len({l[0] for l in lues}), len(lues),
                          sum(1 for l in lues if l[7])))
        for commune, taxe, destinataire, base, net, vote, produit, _, marge_base, marge_taux, marge_produit in lues:
            if taxe == "TEOM" and produit is not None:
                teom[exercice][0] += produit
                teom[exercice][1] += marge_produit
            if net is not None and vote is not None and depasse(net - vote, 1e-6):
                taux[(taxe, destinataire)] += 1
            if base is None or net is None or produit is None:
                continue
            calcule = base * net / 100
            ecart = produit - calcule
            entree = produits[(taxe, destinataire)]
            entree[0] += 1
            if not depasse(ecart, marge_produit + base * marge_taux / 100 + net * marge_base / 100):
                entree[1] += 1
            elif abs(ecart) < SEUIL_PRODUIT * abs(calcule):
                entree[2] += 1
            else:
                entree[3] += 1
                if entree[4] is None or abs(ecart) > abs(entree[4][0]):
                    entree[4] = (ecart, calcule, exercice, commune)
    return exercices, produits, taux, teom


# Les impositions de la base simplifiée de l'OFGL (taxe, bénéficiaires) et les destinataires du REI dont elle les tire :
# la part intercommunale de la CFE se compare toutes zones réunies, l'OFGL ne la répartissant pas entre les régimes
# fiscaux comme le REI ; l'effet du coefficient correcteur, que l'OFGL range dans la TFPB des communes, n'est pas un
# impôt.
COMPARAISONS_REI = [
    ("TFPB", ("Commune",), ("commune",)), ("TFPB", ("Syndicat",), ("syndicats",)), ("TFPB", ("GFP",), ("groupement",)),
    ("TFPB", ("Département",), ("département",)), ("TFPB", ("Région (TASA)",), ("région Île-de-France (TASA)",)),
    ("TFPB", ("GFP (GEMAPI)",), ("groupement (GEMAPI)",)),
    ("TFPNB", ("Commune",), ("commune",)), ("TFPNB", ("Syndicat",), ("syndicats",)), ("TFPNB", ("GFP",), ("groupement",)),
    ("TFPNB", ("GFP (GEMAPI)",), ("groupement (GEMAPI)",)),
    ("CFE", ("Commune",), ("commune",)), ("CFE", ("Syndicat",), ("syndicats",)),
    ("CFE", ("GFP / hors zone", "GFP / en ZAE", "GFP / en zone éolienne"),
     ("groupement, fiscalité additionnelle ou de zone, hors zone", "groupement, fiscalité unique ou zone d'activités",
      "groupement, zone éolienne")),
    ("CFE", ("Région (TASA)",), ("région Île-de-France (TASA)",)), ("CFE", ("GFP (GEMAPI)",), ("groupement (GEMAPI)",)),
    ("TEOM", ("Divers / zone taux plein",), ("zone à taux plein",)),
    ("TEOM", ("Divers / zone taux réduit A",), ("zone à taux réduit A",)),
    ("TEOM", ("Divers / zone taux réduit B",), ("zone à taux réduit B",)),
    ("TEOM", ("Divers / zone taux réduit C",), ("zone à taux réduit C",)),
    ("TEOM", ("Divers / zone taux réduit D",), ("zone à taux réduit D",))]
# Le niveau qui perçoit chaque part, d'après son destinataire ; pour la part fixe de la TEOM, que le REI donne par zone de
# taux, d'après le niveau que la fiche de la commune dit la percevoir.
NIVEAUX_REI = [(r"zone à ", None), (r"(part incitative, )?commune", "communes"),
               (r"(part incitative, )?syndicats", "syndicats"),
               (r"(part incitative, )?groupement|métropole du Grand Paris", "groupements"), (r"département", "départements"),
               (r"région", "régions"), (r"État", "État"), (r"", "organismes")]
NIVEAUX_TEOM = {"1": "communes", "2": "syndicats", "3": "groupements"}
ORDRE_NIVEAUX = ["communes", "syndicats", "groupements", "départements", "régions", "organismes", "État", "non dit"]
NIVEAUX_COMPTES_TEOM = [("communes", COMMUNES), ("groupements", GFP), ("syndicats", SYNDICATS)]


# Le taux fixe de conversion du franc en euro : le rapport donne en euros les produits du REI des années où le fichier
# est en francs (jusqu'aux impositions de 2001).
FRANCS_PAR_EURO = 6.55957


def niveau_rei(destinataire, teom_niveau):
    for motif, niveau in NIVEAUX_REI:
        if re.match(motif, destinataire):
            return NIVEAUX_TEOM.get(teom_niveau, "non dit") if niveau is None else niveau


def copies_rei():
    """{exercice: inscription} : la copie du REI la plus récente de chaque année."""
    retenues = {}
    for i in lire("tables/fichiers_rei.csv"):
        if i["exercice"] not in retenues or i["version"] > retenues[i["exercice"]]["version"]:
            retenues[i["exercice"]] = i
    return retenues


def recensement_exercice(exercice, inscrit, inscrit_ofgl):
    """Le recensement d'une année du REI, dans sa copie `inscrit` : ce que rend `recensement`, pour cette seule année ;
    `inscrit_ofgl` est la copie de la base simplifiée de l'OFGL pour la même année, s'il y en a une."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    referentiel = lire("tables/variables_rei.csv")
    produits = collections.defaultdict(lambda: [0, 0, 0, 0, None])
    comparaisons = collections.defaultdict(lambda: [set(), 0, 0, 0, 0, 0.0, 0.0, None])
    par_taxe, communes_taxe = collections.defaultdict(float), collections.defaultdict(set)
    par_niveau, teom = collections.defaultdict(float), collections.defaultdict(float)
    _, variables, _, lignes = rei.lignes_communes(fichiers[inscrit["fichier_id"]])
    retenus = rei.postes(exercice, variables, referentiel, inscrit["fichier_id"])
    # Les produits se comparent dans la monnaie du fichier, et se rapportent en euros.
    en_euros = 1 / FRANCS_PAR_EURO if inscrit["monnaie"] == "FRF" else 1
    recenses, noms, nombre = {}, {}, 0  # (commune, taxe, destinataire) → produit ; commune → nom
    for commune, valeurs in lignes:
        noms[commune] = valeurs.get("LIBCOM", "").strip()
        teom_niveau = valeurs.get("F71", "").strip()
        for taxe, destinataire, base, net, _, produit, m_base, m_net, _, m_produit in rei.impositions(
                valeurs, retenus, marges=True):
            nombre += 1
            if produit is None:
                continue
            recenses[(commune, taxe, destinataire)] = produit
            niveau = niveau_rei(destinataire, teom_niveau)
            par_taxe[(taxe, exercice)] += produit * en_euros
            communes_taxe[(taxe, exercice)].add(commune)
            par_niveau[(niveau, exercice)] += produit * en_euros
            if taxe == "TEOM":
                teom[(niveau, exercice)] += produit * en_euros
            if base is None or net is None:
                continue
            calcule = base * net / 100
            ecart = produit - calcule
            entree = produits[(taxe, destinataire)]
            entree[0] += 1
            if not depasse(ecart, m_produit + base * m_net / 100 + net * m_base / 100):
                entree[1] += 1
            elif abs(ecart) < SEUIL_PRODUIT * abs(calcule):
                entree[2] += 1
            else:
                entree[3] += 1
                if entree[4] is None or abs(ecart * en_euros) > abs(entree[4][0]):
                    entree[4] = (ecart * en_euros, calcule * en_euros, exercice, commune, noms[commune])
    if inscrit_ofgl:
        publies = {(c, taxe, b): produit for c, taxe, b, _, _, _, produit, _
                   in ofgl.montants_fiscalite(fichiers[inscrit_ofgl["fichier_id"]])}
        # Les communes dans l'ordre de leur code : la somme de leurs produits ne dépend pas de l'ordre d'un ensemble.
        communes = sorted({c for c, _, _ in publies} | {c for c, _, _ in recenses})
        for taxe, beneficiaires, destinataires in COMPARAISONS_REI:
            entree = comparaisons[(taxe, beneficiaires)]
            for commune in communes:
                o = [publies.get((commune, taxe, b), 0.0) for b in beneficiaires]
                r = sum(recenses.get((commune, taxe, d), 0.0) for d in destinataires)
                if not r and not any(o):
                    continue
                entree[0].add(exercice)
                if None in o:
                    entree[4] += 1
                    continue
                ecart = r - sum(o)
                entree[1] += 1
                entree[5] += sum(o)
                entree[6] += r
                if depasse(ecart, 0.5 * (len(beneficiaires) + len(destinataires))):
                    entree[3] += 1
                    if entree[7] is None or abs(ecart) > abs(entree[7][0]):
                        entree[7] = (ecart, exercice, commune, noms.get(commune, ""))
                else:
                    entree[2] += 1
    return ((inscrit, nombre), dict(produits), dict(comparaisons), dict(par_taxe),
            {k: len(v) for k, v in communes_taxe.items()}, dict(par_niveau), dict(teom))


def exercices_du_recensement():
    """Les appels de `recensement_exercice`, un par année du REI, dans l'ordre des années."""
    simplifiee = montants_retenus()
    return [(exercice, inscrit, simplifiee.get((FISCALE, exercice))) for exercice, inscrit in sorted(copies_rei().items())]


def recensement(par_exercice=None):
    """Pour chaque année du REI, dans sa copie la plus récente : son inscription et le nombre d'impositions retenues ;
    pour chaque taxe et chaque destinataire, le produit contre la base multipliée par le taux net ; chaque imposition de
    la base simplifiée de l'OFGL contre celles du REI dont elle est tirée, commune par commune ; le produit de chaque
    taxe, celui de chaque niveau de collectivité ou d'organisme, et la TEOM de chaque niveau, chaque année. Chaque année
    se recense à part (`recensement_exercice`) ; `par_exercice` donne ces recensements quand ils sont déjà faits, dans
    l'ordre des années."""
    if par_exercice is None:
        par_exercice = [recensement_exercice(*appel) for appel in exercices_du_recensement()]
    annees = []  # (inscription, impositions retenues)
    # (taxe, destinataire) → [lignes comparées, égales à l'arrondi près, écart de moins de SEUIL_PRODUIT, au-delà, pire
    # écart au-delà (écart, base multipliée par le taux, exercice, commune, nom)]
    produits = collections.defaultdict(lambda: [0, 0, 0, 0, None])
    # (taxe, bénéficiaires de l'OFGL) → [exercices, communes comparées, égales, en écart, sous secret statistique dans
    # la base simplifiée, produit de la base simplifiée, produit du REI, pire écart (écart, exercice, commune, nom)]
    comparaisons = collections.defaultdict(lambda: [set(), 0, 0, 0, 0, 0.0, 0.0, None])
    par_taxe = collections.defaultdict(float)  # (taxe, exercice) → produit
    communes_taxe = {}  # (taxe, exercice) → nombre de communes où le REI donne un produit de la taxe
    par_niveau = collections.defaultdict(float)  # (niveau, exercice) → produit
    teom = collections.defaultdict(float)  # (niveau, exercice) → TEOM, part fixe et part incitative
    pire = lambda a, b: b if a is None or (b is not None and abs(b[0]) > abs(a[0])) else a
    for annee, produits_, comparaisons_, par_taxe_, communes_taxe_, par_niveau_, teom_ in par_exercice:
        annees.append(annee)
        for cle, partie in produits_.items():
            entree = produits[cle]
            entree[:4] = [a + b for a, b in zip(entree[:4], partie[:4])]
            entree[4] = pire(entree[4], partie[4])
        for cle, partie in comparaisons_.items():
            entree = comparaisons[cle]
            entree[0] |= partie[0]
            entree[1:7] = [a + b for a, b in zip(entree[1:7], partie[1:7])]
            entree[7] = pire(entree[7], partie[7])
        par_taxe.update(par_taxe_)
        communes_taxe.update(communes_taxe_)
        par_niveau.update(par_niveau_)
        teom.update(teom_)
    return annees, produits, comparaisons, par_taxe, communes_taxe, par_niveau, teom


# Ce que l'État verse à chaque collectivité, d'après le REI (outils/versements_rei.py). Les familles de versements du
# tableau d'ensemble, dans leur ordre.
FAMILLES_VERSEMENTS = [("Allocations compensatrices", r"ALLOCATIONS_"), ("DCRTP", r"DCRTP$"),
                       ("Fractions de TVA", r"TVA"), ("Coefficient correcteur : versements", r"COCO_VERSEMENT$"),
                       ("Coefficient correcteur : prélèvements", r"COCO_PRELEVEMENT$"),
                       ("FNGIR : reversements", r"FNGIR_REVERSEMENT$"), ("FNGIR : prélèvements", r"FNGIR_PRELEVEMENT$")]
# Les collectivités des comptes de gestion de la DGCL (« Les finances des départements », « Les finances des régions »),
# sous leur périmètre, et ce qui leur correspond au REI : [(niveaux, collectivité)]. La DGCL réunit ce que le REI
# distingue : la Ville de Paris, commune et département ; la métropole de Lyon, groupement et département ; les deux
# départements alsaciens dans la Collectivité européenne d'Alsace ; les deux départements de Corse et la région dans la
# collectivité de Corse, le département et la région dans les collectivités territoriales uniques de Martinique et de
# Guyane. Le département du Rhône (« 69D ») est, au REI, le département 69.
SIREN_METROPOLE_LYON = "200046977"
GROUPEMENTS_REI = ("groupement", "ept_ou_groupement", "metropole_lyon")
PERIMETRES_VERSEMENTS = {
    "CEA_BP": [(("departement",), "67"), (("departement",), "68")],
    "COLLECTIVITE_DE_CORSE_BP": [(("departement",), "2A"), (("departement",), "2B"), (("region",), "94")],
    "CTU_MARTINIQUE_BP": [(("departement",), "972"), (("region",), "02")],
    "CTU_GUYANE_BP": [(("departement",), "973"), (("region",), "03")],
    "METROPOLE_LYON_BP": [(GROUPEMENTS_REI, SIREN_METROPOLE_LYON)],
    "VILLE_DE_PARIS_BP": [(("departement",), "75"), (("commune",), "75056")]}
# Ce que la DGCL donne collectivité par collectivité, et les versements du REI qui s'y comparent : les prélèvements et
# reversements du FNGIR (tableau T07), à l'euro ; les péréquations et compensations fiscales des concours de l'État
# (tableau T04.2), que forment, pour l'essentiel, la DCRTP et les allocations compensatrices.
COMPARAISONS_DGCL = [("Reversements du FNGIR", "COMPTES_LOCAUX.REVERSEMENTS_FNGIR", r"FNGIR_REVERSEMENT$"),
                     ("Prélèvements au profit du FNGIR", "COMPTES_LOCAUX.PRELEVEMENTS_FNGIR", r"FNGIR_PRELEVEMENT$"),
                     ("Péréquations et compensations fiscales", "COMPTES_LOCAUX.PEREQUATIONS_COMPENSATIONS",
                      r"DCRTP$|ALLOCATIONS_")]
SOURCES_DGCL = {"dgcl.finances-departements": "départements", "dgcl.finances-regions": "régions"}
# Les fractions de TVA que la collectivité inscrit à ses comptes, d'après les comptes individuels de la DGFiP, en
# milliers d'euros : (niveau des comptes individuels, variable, niveaux du REI dont les fractions s'y comparent).
TVA_INDIVIDUELLES = [(individuels.DEPARTEMENTS, "tvad", ("departement",)), (individuels.REGIONS, "tvar", ("region",)),
                     (individuels.GFP, "tvag", ("groupement",))]
SEUIL_TVA = 0.01  # écart relatif en deçà duquel la fraction inscrite est dite proche de la fraction notifiée


def versements_exercice(exercice, inscrit):
    """Les versements d'une année du REI, dans sa copie `inscrit` : (exercice, {(versement, niveau, grandeur): [nombre
    de collectivités, montant]}, {(versement, niveau, grandeur, collectivité): montant} pour les fractions de TVA et pour
    les collectivités autres que les communes et les groupements, avec Paris et la métropole de Lyon)."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    fichier = fichiers[inscrit["fichier_id"]]
    exercice_, variables, _, lignes = rei.lignes_communes(fichier)
    totaux, detail = collections.defaultdict(lambda: [0, 0.0]), {}
    for versement, niveau, grandeur, qui, montant, _ in versements_rei.collecter(
            exercice_, variables, lignes, lire("tables/variables_versements_rei.csv"), fichier["id"]):
        totaux[(versement, niveau, grandeur)][0] += 1
        totaux[(versement, niveau, grandeur)][1] += montant
        if (versement.startswith("TVA") or niveau not in ("commune",) + GROUPEMENTS_REI or qui == "75056"
                or qui == SIREN_METROPOLE_LYON):
            detail[(versement, niveau, grandeur, qui)] = montant
    return exercice, dict(totaux), detail


def versements_par_annee():
    """[(exercice, totaux, détail)] de `versements_exercice`, une par année du REI, dans l'ordre des années."""
    return [versements_exercice(exercice, inscrit) for exercice, inscrit in sorted(copies_rei().items())]


# --- Le rapport ----------------------------------------------------------------------------------------

def fr(x, decimales, signe=False):
    texte = format(x, f"{'+' if signe else ''},.{decimales}f")
    return texte.replace(",", " ").replace(".", ",").replace("-", "−")


def decimales_utiles(x, au_plus=2):
    """Les décimales qu'a un nombre, au plus `au_plus` : 1 974 567,6 en a une."""
    return next((d for d in range(au_plus) if round(x, d) == round(x, 9)), au_plus)


def unite_des_ecarts(resultat):
    """L'unité où écrire l'écart d'une somme ou d'une ventilation : des emplois s'il y a lieu, sinon des euros."""
    return resultat.get("unite") if resultat.get("unite") in EMPLOIS_FAMILLES else "euros"


def ecart_lisible(ecart, unite):
    if unite in DENOMBREMENTS:
        return fr(ecart, 0, True)
    if unite in EMPLOIS_FAMILLES:
        return f"{fr(ecart, decimales_utiles(ecart), True)} {EMPLOIS_FAMILLES[unite]}"
    if unite == "euros":
        # Un écart de moins de 50 000 euros s'écrirait « 0,0 M€ » : il s'écrit en euros, en centimes sous l'euro.
        if abs(ecart) < 1:
            return f"{fr(ecart, 2, True)} €"
        return f"{fr(ecart / 1e6, 1, True)} M€" if abs(ecart) >= 5e4 else f"{fr(ecart, 0, True)} €"
    nom = {"PC_PIB": "de PIB", "PC_PIB_POTENTIEL": "de PIB potentiel", "PC_DEPENSE": "de dépense"}.get(unite, unite)
    return f"{fr(ecart, 1, True)} point{'s' if abs(ecart) >= 2 else ''} {nom}"


def plage(annees):
    annees = sorted(set(annees))
    if len(annees) <= 4:
        return annees[0] if len(annees) == 1 else ", ".join(annees[:-1]) + " et " + annees[-1]
    return f"{len(annees)} années entre {annees[0]} et {annees[-1]}"


def plus_grand(liste, cle=lambda e: e):
    return max(liste, key=lambda e: abs(cle(e)))


def partie_sources(derniers):
    titres = {s["id"]: s["titre"] for s in lire("tables/sources.csv")}
    versions = collections.defaultdict(str)
    for l in derniers.values():
        versions[l["source_id"]] = max(versions[l["source_id"]], l["version"])
    nombre = collections.Counter(k[0] for k in derniers)
    lignes = ["## Les sources contrôlées", "",
              "Pour chaque chiffre, la version la plus récente enregistrée chez sa source.", "",
              "| Source | Titre | Version la plus récente | Chiffres |", "|---|---|---|---|"]
    lignes += [f"| {s} | {titres.get(s, '')} | {versions[s]} | {nombre[s]} |" for s in sorted(nombre)]
    return lignes + [""]


def partielles(resultats, quoi):
    """Paragraphe sur les sommes dont des parties ne sont pas diffusées."""
    partiels = [r for r in resultats if not r["complet"]]
    if not partiels:
        return []
    ok = sum(r["juste"] for r in partiels)
    texte = (f"{len(partiels)} {quoi} ont des parties que la source ne diffuse pas (cellule vide ou marquée non "
             f"disponible). ")
    if ok == len(partiels):
        return [texte + "Pour toutes, les parties diffusées suffisent à retrouver le total à l'arrondi près : les "
                "parties absentes y sont nulles ou négligeables.", ""]
    lignes = [texte + f"Pour {ok} d'entre elles, les parties diffusées suffisent à retrouver le total à l'arrondi près : "
              f"les parties absentes y sont nulles ou négligeables. Pour les {len(partiels) - ok} autres, elles ne "
              "suffisent pas : des parties absentes ne sont pas nulles.", "",
              "| Source | Périmètre | Total | Fonction | Années | Plus grand reste (total − parties diffusées) |",
              "|---|---|---|---|---|---|"]
    regroupes = collections.defaultdict(list)
    for r in partiels:
        if not r["juste"]:
            regroupes[(r["source"], r["perimetre"], r.get("total") or r["concept"], r["fonction"])].append(r)
    for (source, perimetre, total, fonction), liste in sorted(regroupes.items()):
        r = plus_grand(liste, lambda x: x["valeur"] - x["somme"])
        lignes.append(f"| {source} | {perimetre} | {total} | {fonction or 'ensemble'} | "
                      f"{plage([x['periode'] for x in liste])} | "
                      f"{ecart_lisible(r['valeur'] - r['somme'], unite_des_ecarts(r))} en {r['periode']} |")
    return lignes + [""]


def partie_sommes(derniers):
    resultats = sommes(derniers)
    complets = [r for r in resultats if r["complet"]]
    ecarts = [r for r in complets if not r["juste"]]
    lignes = ["## 1. Sommes comptables", "",
              "Un total contre la somme de ses composantes, pour chaque source, périmètre, fonction et année : en "
              "montant, ou en % du PIB quand la source y donne aussi ses composantes. Les lignes des tableaux des "
              "projets de loi d'approbation des comptes varient d'une année à l'autre. Le contrôle compte pour zéro "
              "une case vide ou une composante absente du tableau de l'année.", "",
              "Pour l'État et la sécurité sociale, le rapport compare les montants exécutés présentés au Parlement, "
              "y compris dans les projets de loi rejetés. Les [fiches des sources](../base/tables/sources.csv) "
              "précisent l'état de la procédure à la date de l'archivage.", "",
              f"{len(complets)} sommes vérifiées avec toutes leurs composantes : {len(complets) - len(ecarts)} justes, "
              f"{len(ecarts)} en écart.", ""]

    def montant_lisible(x, unite):
        noms = {**NOMS_RATIOS, "PC_PIB_POTENTIEL": "% du PIB potentiel"}
        return f"{fr(x / 1e9, 4)} Md€" if unite == "euros" else f"{fr(x, 1)} {noms.get(unite, unite)}"

    # Un total qu'un traitement définit (un cumul, une variation) le dit, pour qu'on ne le prenne pas pour un encours.
    libelles = {t["id"]: t["libelle"][0].lower() + t["libelle"][1:] for t in lire("tables/traitements.csv")}

    def total_lisible(r):
        traitements = [libelles[t] for t in r["traitements"].split(";") if t]
        return r["total"] + (f" ({', '.join(traitements)})" if traitements else "")

    if ecarts:
        lignes += ["| Source | Périmètre | Fonction | Année | Total | Total publié | Somme des composantes | Écart |",
                   "|---|---|---|---|---|---|---|---|"]
        lignes += [f"| {r['source']} | {r['perimetre']} | {r['fonction'] or 'ensemble'} | {r['periode']} | {total_lisible(r)} | "
                   f"{montant_lisible(r['valeur'], r['unite'])} | {montant_lisible(r['somme'], r['unite'])} | "
                   f"{ecart_lisible(r['valeur'] - r['somme'], r['unite'])} |" for r in ecarts]
        lignes.append("")
    return lignes + partielles(resultats, "sommes")


def partie_ventilations(derniers):
    resultats = ventilations(derniers)
    complets = [r for r in resultats if r["complet"]]
    ecarts = [r for r in complets if not r["juste"]]
    lignes = ["## 2. Ventilations par fonction", "",
              "Pour une même grandeur, l'ensemble des fonctions contre la somme des divisions de la COFOG, des missions "
              "du budget général de l'État ou de ses comptes (budgets annexes, comptes spéciaux), ou des branches de la "
              "sécurité sociale, chaque division contre la somme de ses groupes, chaque mission ou compte contre celle de "
              "ses programmes. Pour les branches, seul le solde s'additionne : les recettes et les dépenses de l'ensemble "
              "des branches excluent les transferts entre elles, que comptent celles de chaque branche.", "",
              f"{len(complets)} ventilations vérifiées avec toutes leurs parties : {len(complets) - len(ecarts)} justes, "
              f"{len(ecarts)} en écart.", ""]
    regroupes = collections.defaultdict(list)
    for r in ecarts:
        regroupes[(r["source"], r["perimetre"], r["concept"], r["fonction"])].append(
            (r["periode"], r["valeur"] - r["somme"], unite_des_ecarts(r)))
    if regroupes:
        lignes += ["| Source | Périmètre | Grandeur | Fonction | Années en écart | Plus grand écart (total − somme) |",
                   "|---|---|---|---|---|---|"]
        for (source, perimetre, concept, parent), liste in sorted(regroupes.items()):
            annee, ecart, unite = plus_grand(liste, lambda e: e[1])
            lignes.append(f"| {source} | {perimetre} | {concept} | {parent or 'ensemble'} | "
                          f"{plage([a for a, _, _ in liste])} | {ecart_lisible(ecart, unite)} en {annee} |")
        lignes.append("")
    return lignes + partielles(resultats, "ventilations")


def partie_additivite(derniers):
    n, ecarts = additivite(derniers)
    lignes = ["## 3. Additivité des sous-secteurs", "",
              "Le solde d'un ensemble, ses prélèvements obligatoires, ou sa dépense consolidée au niveau de l'ensemble "
              "des administrations publiques (tableau 3.307 de l'Insee), contre la somme de ceux de ses parties ; de "
              "même sa dette au sens de Maastricht, ses instruments et sa dette nette, celles d'un sous-secteur étant "
              "sa contribution à la dette consolidée de l'ensemble (tableaux 3.101 à 3.104 et dette trimestrielle), "
              "et chaque montant de ses comptes complets, qui ne sont pas consolidés (tableaux 7.301 à 7.306) ; pour "
              "la sécurité sociale, le résultat du régime général et celui des régimes de base, Fonds de solidarité "
              "vieillesse compris, contre la somme des leurs et de celui du FSV, et chaque poste de la situation "
              "patrimoniale en annexe des textes soumis au Parlement contre la somme de ses lignes par entité ; pour les "
              "collectivités locales, dont la source ne consolide pas les montants entre niveaux, chaque montant d'un "
              "niveau contre la somme de ceux des niveaux qui le composent, et celui des groupements à fiscalité propre "
              "contre la somme de leurs types (annexes 2A et 2B des rapports de l'OFGL, budgets principaux et budgets "
              "annexes), le nombre de budgets de l'ensemble des collectivités contre la somme de ceux de ses niveaux, "
              "chaque total des publications de la DGCL contre la somme de ses départements ou de ses régions ; pour "
              "les décomptes d'organismes et de collectivités, chaque catégorie contre la somme de ses sous-catégories "
              "(organismes divers d'administration locale de l'Insee, collectivités et groupements de la DGCL).", "",
              f"{n} additions vérifiées : {n - len(ecarts)} justes, {len(ecarts)} en écart.", ""]
    regroupes = collections.defaultdict(list)
    for famille, concept, fonction, annee, ensemble, parties, tableaux, ecart, unite in ecarts:
        regroupes[(famille, concept, ensemble, tuple(parties), unite)].append((annee, ecart, tableaux, fonction))
    if regroupes:
        lignes += ["| Tableaux | Grandeur | Ensemble | Parties | Fonctions | Années en écart | Plus grand écart |",
                   "|---|---|---|---|---|---|---|"]
        for (famille, concept, ensemble, parties, unite), liste in sorted(regroupes.items()):
            annee, ecart, _, fonction = plus_grand(liste, lambda e: e[1])
            tableaux = ", ".join(sorted({t for _, _, ts, _ in liste for t in ts}))
            fonctions = sorted({f or "ensemble" for _, _, _, f in liste})
            lignes.append(f"| {tableaux} | {concept} | {ensemble} | {parties_lisibles(parties)} | "
                          f"{', '.join(fonctions) if len(fonctions) <= 3 else f'{len(fonctions)} fonctions'} | "
                          f"{plage([a for a, _, _, _ in liste])} | {ecart_lisible(ecart, unite)} en {annee}"
                          f"{'' if fonction == '' else f' ({fonction})'} |")
        lignes.append("")
    return lignes


def parties_lisibles(parties):
    """Les parties d'une addition ; au-delà de six, leur nombre, la première et la dernière."""
    return " + ".join(parties) if len(parties) <= 6 else f"ses {len(parties)} parties ({parties[0]} … {parties[-1]})"


def partie_passerelles(derniers):
    resultats = passerelles(derniers)
    lignes = ["## 4. Passerelles entre tableaux", "",
              "Des tableaux différents présentent autrement les mêmes grandeurs. Chaque passerelle vérifie qu'ils "
              "concordent, à l'arrondi près, pour chaque année où figurent tous ses termes. Pour les collectivités "
              "locales, la consolidation des budgets principaux et annexes retire chaque flux croisé des recettes comme "
              "des dépenses de la même section : la variation du fonds de roulement, l'épargne brute, la dette et la "
              "trésorerie d'un ensemble consolidé égalent la somme de celles de ses parties. La dette à la fin du "
              "quatrième trimestre est celle de la fin de l'année.", "",
              "| Passerelle | Années vérifiées | Années en écart | dont hors chiffres révisables | "
              "Plus grand écart (gauche − droite) |", "|---|---|---|---|---|"]
    par_passerelle = collections.defaultdict(list)
    for r in resultats:
        par_passerelle[r["libelle"]].append(r)
    for libelle, _, _ in PASSERELLES:
        liste = par_passerelle.get(libelle)
        if not liste:
            continue
        ecarts = [r for r in liste if not r["juste"]]
        fermes = [r["annee"] for r in ecarts if not r["revisable"]]
        plus = plus_grand(ecarts, lambda x: x["ecart"]) if ecarts else None
        texte = f"{ecart_lisible(plus['ecart'], 'euros')} en {plus['annee']}" if plus else "aucun"
        lignes.append(f"| {libelle} | {plage([r['annee'] for r in liste])} | "
                      f"{plage([r['annee'] for r in ecarts]) if ecarts else 'aucune'} | "
                      f"{plage(fermes) if fermes else 'aucune'} | {texte} |")
    lignes.append("")
    complets = comptes_complets(derniers)
    if complets:
        lignes += ["Les comptes complets des tableaux 7.301 à 7.306 et les dépenses et recettes des tableaux 3.201 à 3.214 "
                   "présentent les mêmes opérations, sous-secteur par sous-secteur. Les premiers ne sont pas consolidés ; "
                   "les seconds consolident les revenus de la propriété et les transferts entre administrations, qui ne "
                   "se comparent donc pas. Les autres opérations doivent être égales ; les subventions, que les comptes "
                   "complets inscrivent avec un signe négatif, de signe opposé. L'épargne brute et la capacité de "
                   "financement, que la consolidation ne change pas, se comparent à la section 6.", "",
                   "| Comptes complets | Dépenses et recettes | Comparaisons | En écart | dont hors chiffres révisables | "
                   "Plus grand écart (comptes complets − dépenses et recettes) |", "|---|---|---|---|---|---|"]
        for operation in OPERATIONS_COMMUNES:
            liste = complets.get(operation)
            if not liste:
                continue
            ecarts = [r for r in liste if not r["juste"]]
            fermes = [r for r in ecarts if not r["revisable"]]
            plus = plus_grand(ecarts, lambda x: x["ecart"]) if ecarts else None
            texte = (f"{ecart_lisible(plus['ecart'], 'euros')} ({plus['perimetre']}, {plus['annee']})" if plus
                     else "aucun")
            lignes.append(f"| {operation[0]} | {'−' if operation[2] < 0 else ''}{operation[1]} | {len(liste)} | "
                          f"{len(ecarts)} | {len(fermes)} | {texte} |")
        lignes.append("")
    return lignes


def partie_ratios(derniers):
    resultats = ratios(derniers)
    lignes = ["## 5. Ratios", "",
              "Chaque ratio est recalculé : le même chiffre en montant, divisé par son dénominateur. Il est retrouvé "
              "si l'écart ne dépasse pas ce que permettent les arrondis du ratio, du montant et du dénominateur.", ""]
    trimestriels = sum(1 for k in derniers if k[6] in NOMS_RATIOS and periode_du_pib(k[7]) is None)
    if trimestriels:
        lignes += [f"La dette trimestrielle en % du PIB rapporte l'encours, à la fin du quatrième trimestre, au PIB de "
                   f"l'année, et les autres trimestres au cumul du PIB trimestriel, corrigé des variations saisonnières "
                   f"et des jours ouvrables, des quatre derniers trimestres, que la base n'enregistre pas : ces "
                   f"{trimestriels} ratios-là ne sont pas recalculés.", ""]
    lignes += ["| Dénominateur | Ratios | Retrouvés | Non retrouvés |", "|---|---|---|---|"]
    for regle, texte in REGLES.items():
        liste = [x for x in resultats if x["regle"] == regle]
        if liste:
            ok = sum(x["retrouve"] for x in liste)
            lignes.append(f"| {texte} | {len(liste)} | {ok} | {len(liste) - ok} |")
    lignes.append("")
    groupes = collections.defaultdict(list)
    for x in resultats:
        if not x["retrouve"]:
            k = x["cle"]
            groupes[(k[0], k[3], k[2], k[6], x["regle"], x["attendu"])].append(x)
    if groupes:
        lignes += ["Ratios non retrouvés :", ""]
    for (source, concept, perimetre, unite, regle, attendu), liste in sorted(groupes.items()):
        fonctions = {x["cle"][4] for x in liste}
        detail = ""
        if fonctions - {""}:
            detail = f" ({'ensemble des fonctions et ' if '' in fonctions else ''}{len(fonctions - {''})} fonctions COFOG)"
        un = len(liste) == 1
        ratio = f"{len(liste)} ratio{'' if un else 's'}{detail}"
        constat = {"indique": f"{'n’est' if un else 'ne sont'} pas retrouvé{'' if un else 's'} avec le PIB indiqué, celui de {attendu}",
                   "depense": f"{'n’est' if un else 'ne sont'} pas retrouvé{'' if un else 's'} avec la dépense totale de la même source",
                   "libre": f"{'n’est' if un else 'ne sont'} retrouvé{'' if un else 's'} avec aucune des séries de PIB enregistrées"}[regle]
        lignes.append(f"- **{source}, {concept}, {perimetre}, en {NOMS_RATIOS[unite]}** : {ratio} {constat}, "
                      f"pour {plage([x['cle'][7] for x in liste])}.")
        for s, compte in collections.Counter(s for x in liste for s in x["par"]).most_common():
            lignes.append(f"  Avec le PIB de {s}, {compte} {'est retrouvé' if compte == 1 else 'sont retrouvés'}.")
        aucun = collections.defaultdict(list)
        for x in liste:
            if not x["par"] and x["implicite"]:
                aucun[x["cle"][7]].append(x)
        for annee, xs in sorted(aucun.items()):
            bas, haut = max(x["implicite"][0] for x in xs), min(x["implicite"][1] for x in xs)
            pronom = "le" if len(xs) == 1 else "les"
            if bas > haut:
                texte = f"aucun dénominateur unique ne {pronom} reproduit"
            else:
                denominateur = "un PIB" if unite == "PC_PIB" else "une dépense totale"
                # Bornes arrondies vers l'extérieur, au million d'euros : l'intervalle affiché contient le vrai.
                texte = (f"il faudrait {denominateur} compris entre {fr(math.floor(bas / 1e6) / 1e3, 3)} et "
                         f"{fr(math.ceil(haut / 1e6) / 1e3, 3)} Md€")
            enregistres = " ; ".join(f"{s} {fr(v / 1e9, 3)} Md€" for s, (v, _) in sorted(xs[0]["pib"].items()))
            lignes.append(f"  En {annee}, aucune série enregistrée ne {pronom} retrouve ; {texte}"
                          + (f" (PIB enregistrés : {enregistres})." if enregistres else "."))
    return lignes + [""]


def partie_concordances(derniers):
    paires = concordances(derniers)
    lignes = ["## 6. Écarts entre sources pour une même grandeur", "",
              "Même concept, même périmètre, même fonction, même consolidation, même année, montants convertis dans la "
              "même unité. Les montants d'Eurostat convertis en écus avant 1999 ne sont pas comparés : ce sont les mêmes "
              "données que ses montants en euros, converties autrement.", "",
              "Un chiffre que sa source présente comme provisoire, semi-définitif, estimé ou prévu peut encore être "
              "révisé : un écart qui en touche un peut venir d'une révision entre deux versions. Les écarts « hors "
              "chiffres révisables » sont ceux où aucune des deux sources ne présente son chiffre ainsi.", "",
              "| Source A | Source B | Comparaisons | Écarts | dont hors chiffres révisables | "
              "Plus grand écart hors chiffres révisables (A − B) | Plus grand écart (A − B) |",
              "|---|---|---|---|---|---|---|"]
    resume = collections.defaultdict(lambda: {"comparaisons": 0, "ecarts": collections.defaultdict(list)})
    for (a, b, grandeur), p in paires.items():
        resume[(a, b)]["comparaisons"] += p["comparaisons"]
        resume[(a, b)]["ecarts"][grandeur[5]] += p["ecarts"]

    def textes(ecarts_par_unite, filtre):
        resultat = []
        for unite, liste in sorted(ecarts_par_unite.items()):
            liste = [e for e in liste if filtre(e)]
            if liste:
                annee, ecart, _ = plus_grand(liste, lambda e: e[1])
                resultat.append(f"{ecart_lisible(ecart, unite)} en {annee}")
        return " ; ".join(resultat) or "aucun"

    for (a, b), r in sorted(resume.items()):
        tous = [e for liste in r["ecarts"].values() for e in liste]
        fermes = [e for e in tous if not e[2]]
        lignes.append(f"| {a} | {b} | {r['comparaisons']} | {len(tous)} | {len(fermes)} | "
                      f"{textes(r['ecarts'], lambda e: not e[2])} | {textes(r['ecarts'], lambda e: True)} |")
    lignes += ["", "Détail des grandeurs en écart :", "",
               "| Source A | Source B | Grandeur | Fonctions en écart | Années en écart | dont hors chiffres révisables | "
               "Plus grand écart (A − B) |", "|---|---|---|---|---|---|---|"]
    details = collections.defaultdict(list)
    for (a, b, grandeur), p in paires.items():
        zone, perimetre, concept, fonction, traitements, unite = grandeur
        details[(a, b, zone, perimetre, concept, traitements, unite)] += [(fonction,) + e for e in p["ecarts"]]
    for (a, b, zone, perimetre, concept, traitements, unite), liste in sorted(details.items()):
        if not liste:
            continue
        fonction, annee, ecart, _ = plus_grand(liste, lambda e: e[2])
        fonctions = {e[0] for e in liste}
        fermes = [e[1] for e in liste if not e[3]]
        libelle = " ".join(x for x in (zone, perimetre, concept, traitements) if x)
        libelle += f", en {NOMS_RATIOS[unite]}" if unite in NOMS_RATIOS else ""
        ou = f" ({fonction or 'ensemble'})" if len(fonctions) > 1 else ""
        lignes.append(f"| {a} | {b} | {libelle} | {liste_de_fonctions(fonctions)} | {plage([e[1] for e in liste])} | "
                      f"{plage(fermes) if fermes else 'aucune'} | {ecart_lisible(ecart, unite)} en {annee}{ou} |")
    return lignes + [""]


def nom(listes, source, exercice, siren):
    """Le libellé d'une collectivité dans la liste la plus récente de l'exercice, ou son nom dans celle d'un jeu des
    dotations ou de la fiscalité directe locale."""
    fiche = listes.get((source, exercice), {}).get(siren, {})
    return next((fiche[c] for c in ("lbudg", "commune", "nom_epci", "nom_departement", "nom") if fiche.get(c)), "")


def partie_collectivites(derniers, listes):
    exercices, controles, sommes, memes, fiches, flux, teom = deja_calcule("collectivites", derniers, listes)
    if not exercices:
        return []
    lignes = ["## 7. Comptes de chaque collectivité", "",
              "Les comptes que l'OFGL publie collectivité par collectivité sur data.ofgl.fr, dans la version la plus "
              "récente de chaque exercice. Chaque ligne donne, pour une collectivité et un agrégat, le montant de son "
              "budget principal, celui de ses budgets annexes, les flux croisés entre eux et le montant consolidé : "
              "celui-ci doit être la somme des deux premiers moins le troisième, à l'arrondi près : la demi-unité de "
              "la dernière décimale publiée de chaque montant, au centime au plus fin (les montants de 2022 n'ont que "
              "dix chiffres significatifs). Pour chaque "
              "collectivité, les identités comptables de la section 1 s'appliquent à chacun des quatre montants. La "
              "somme des collectivités se compare aux totaux des annexes des rapports de l'OFGL : 2A pour les budgets "
              "principaux, 2B pour les budgets annexes, 2C pour les comptes consolidés ; celle des départements sans la "
              "métropole de Lyon ni la Ville de Paris, que les annexes comptent avec les groupements à fiscalité propre "
              "et avec les communes. Le budget principal de chaque département et de chaque région se compare aussi à sa "
              "fiche dans les publications de la DGCL. Les SDIS et les centres d'action sociale ne sont publiés que "
              "budget par budget, sans consolidation : chaque ligne donne le montant d'un budget, auquel s'appliquent "
              "les identités comptables. Les annexes ne donnent de total ni pour eux, ni pour les établissements publics "
              "locaux.", "",
              "| Jeu de données | Exercices | Collectivités au dernier exercice | Lignes | "
              "Lignes dont le consolidé n'est pas BP + BA − flux |", "|---|---|---|---|---|"]
    par_source = collections.defaultdict(list)
    for e in exercices:
        par_source[e[0]].append(e)
    for source, liste in sorted(par_source.items()):
        dernier = max(liste, key=lambda e: e[1])
        consolides = "sans objet" if source in ofgl.PAR_BUDGET else fr(sum(e[6] for e in liste), 0)
        lignes.append(f"| {source} | {plage([e[1] for e in liste])} | {fr(dernier[4], 0)} | "
                      f"{fr(sum(e[5] for e in liste), 0)} | {consolides} |")
    n, faux = sum(v[0] for v in controles.values()), sum(v[1] for v in controles.values())
    lignes += ["", f"Identités comptables de chaque collectivité, ou de chaque budget pour les jeux publiés budget par "
               f"budget : {fr(n, 0)} vérifiées, {fr(n - faux, 0)} justes, {fr(faux, 0)} en écart.", ""]
    en_ecart = [(k, v) for k, v in sorted(controles.items()) if v[1]]
    if en_ecart:
        lignes += ["| Jeu de données | Total | Parties | Montant | En écart | Plus grand écart |",
                   "|---|---|---|---|---|---|"]
        for (source, total, parties, budget), (verifiees, nombre, (ecart, siren, exercice)) in en_ecart:
            lignes.append(f"| {source} | {total} | {parties_lisibles(list(parties))} | {budget} | "
                          f"{fr(nombre, 0)} sur {fr(verifiees, 0)} | {ecart_lisible(ecart, 'euros')} : "
                          f"{nom(listes, source, exercice, siren)} ({siren}), {exercice} |")
        lignes.append("")
    lignes += partie_memes_collectivites(listes, memes)
    justes = sum(1 for s in sommes if s[5])
    lignes += [f"Somme des collectivités contre les totaux des annexes : {fr(len(sommes), 0)} comparaisons, "
               f"{fr(justes, 0)} justes, {fr(len(sommes) - justes, 0)} en écart. Le dernier exercice d'un jeu est "
               "provisoire, et les annexes d'un rapport ne sont pas toujours établies sur la même version des comptes "
               "que le portail : un écart qui touche un chiffre révisable peut venir de là.", ""]
    par_budget = collections.defaultdict(list)
    for s in sommes:
        par_budget[(s[0], s[1])].append(s)
    lignes += ["| Jeu de données | Montant | Comparaisons | En écart | dont hors chiffres révisables | "
               "Plus grand écart hors chiffres révisables (somme − annexe) | Plus grand écart (somme − annexe) |",
               "|---|---|---|---|---|---|---|"]

    def texte(liste):
        if not liste:
            return "aucun"
        source, budget, concept, exercice, ecart, _, _ = plus_grand(liste, lambda e: e[4])
        return f"{ecart_lisible(ecart, 'euros')} en {exercice} ({concept})"

    for (source, budget), liste in sorted(par_budget.items(), key=lambda e: (e[0][0], [b[0] for b in BUDGETS].index(e[0][1]))):
        fausses = [s for s in liste if not s[5]]
        fermes = [s for s in fausses if not s[6]]
        lignes.append(f"| {source} | {budget} | {fr(len(liste), 0)} | {fr(len(fausses), 0)} | {fr(len(fermes), 0)} | "
                      f"{texte(fermes)} | {texte(fausses)} |")
    lignes.append("")
    fermes = [s for s in sommes if not s[5] and not s[6]]
    if fermes:
        lignes += ["Écarts hors chiffres révisables :", "",
                   "| Jeu de données | Montant | Grandeur | Années en écart | Plus grand écart (somme − annexe) |",
                   "|---|---|---|---|---|"]
        regroupes = collections.defaultdict(list)
        for s in fermes:
            regroupes[(s[0], s[1], s[2])].append(s)
        for (source, budget, concept), liste in sorted(regroupes.items()):
            e = plus_grand(liste, lambda x: x[4])
            lignes.append(f"| {source} | {budget} | {concept} | {plage([x[3] for x in liste])} | "
                          f"{ecart_lisible(e[4], 'euros')} en {e[3]} |")
        lignes.append("")
    return (lignes + partie_fiches_dgcl(listes, fiches) + partie_flux(listes, flux) + partie_fonctions(listes)
            + partie_fiscalite(listes, teom) + partie_rei(teom) + partie_versements(derniers))


def concepts_lisibles(concepts):
    """Une liste de concepts, sans le préfixe de leur norme quand c'est celle des comptes locaux."""
    noms = [c.removeprefix("COMPTES_LOCAUX.") for c in concepts]
    return ", ".join(noms) if noms else "aucun"


def partie_memes_collectivites(listes, memes):
    """Les collectivités que deux jeux donnent : leurs comptes dans l'un contre leurs comptes dans l'autre."""
    if not memes:
        return []
    comparees, en_ecart = sum(m[3] for m in memes), sum(len(m[4]) for m in memes)
    lignes = [f"Collectivités que deux jeux de données donnent : {fr(comparees, 0)} montants comparés de l'un à l'autre, "
              f"{fr(comparees - en_ecart, 0)} égaux, {fr(en_ecart, 0)} en écart. Les agrégats qu'un seul des deux jeux "
              "publie, désignés par leur concept de la norme COMPTES_LOCAUX, ne se comparent pas.", "",
              "| Premier jeu | Second jeu | Collectivités | Exercices | Montants comparés | En écart | "
              "Agrégats du seul premier jeu | Agrégats du seul second |", "|---|---|---|---|---|---|---|---|"]
    regroupes = collections.defaultdict(list)
    for m in memes:
        regroupes[m[2]].append(m)
    for (ja, jb), liste in sorted(regroupes.items()):
        derniers = {}  # siren → dernier exercice où les deux jeux le donnent
        for m in liste:
            derniers[m[1]] = max(derniers.get(m[1], ""), m[0])
        qui = (", ".join(f"{nom(listes, ja, e, s)} ({s})" for s, e in sorted(derniers.items())) if len(derniers) <= 3
               else f"{fr(len(derniers), 0)} collectivités")
        seuls = [sorted(set().union(*(m[k] for m in liste))) for k in (5, 6)]
        lignes.append(f"| {ja} | {jb} | {qui} | {plage([m[0] for m in liste])} | {fr(sum(m[3] for m in liste), 0)} | "
                      f"{fr(sum(len(m[4]) for m in liste), 0)} | {concepts_lisibles(seuls[0])} | "
                      f"{concepts_lisibles(seuls[1])} |")
    lignes.append("")
    ecarts = [(m[1], m[2], m[0], *e) for m in memes for e in m[4]]
    if ecarts:
        lignes += ["| Collectivité | Exercice | Grandeur | Montant | Écart (premier jeu − second) |", "|---|---|---|---|---|"]
        for siren, (ja, _), exercice, concept, budget, ecart in sorted(ecarts):
            lignes.append(f"| {nom(listes, ja, exercice, siren)} ({siren}) | {exercice} | {concept} | {budget} | "
                          f"{ecart_lisible(ecart, 'euros')} |")
        lignes.append("")
    return lignes


def partie_fiches_dgcl(listes, fiches):
    """Le budget principal de chaque département et de chaque région contre sa fiche de la DGCL."""
    if not fiches:
        return []
    justes = sum(1 for f in fiches if f[5])
    lignes = [f"Budget principal de chaque département et de chaque région contre sa fiche dans les publications de la "
              f"DGCL (« Les finances des départements », « Les finances des régions ») : {fr(len(fiches), 0)} "
              f"comparaisons, {fr(justes, 0)} justes, {fr(len(fiches) - justes, 0)} en écart.", ""]
    regroupes = collections.defaultdict(list)
    for f in fiches:
        regroupes[(f[0], f[1])].append(f)
    en_ecart = {cle: [f for f in liste if not f[5]] for cle, liste in sorted(regroupes.items())}
    if any(en_ecart.values()):
        lignes += ["| Jeu de données | Grandeur | Comparaisons | En écart | Années en écart | "
                   "Plus grand écart (OFGL − DGCL) |", "|---|---|---|---|---|---|"]
        for (source, concept), fausses in en_ecart.items():
            if fausses:
                _, _, exercice, siren, ecart, _, _ = plus_grand(fausses, lambda f: f[4])
                lignes.append(f"| {source} | {concept} | {fr(len(regroupes[(source, concept)]), 0)} | "
                              f"{fr(len(fausses), 0)} | {plage([f[2] for f in fausses])} | "
                              f"{ecart_lisible(ecart, 'euros')} : {nom(listes, source, exercice, siren)} ({siren}), "
                              f"{exercice} |")
        lignes.append("")
    return lignes


def un_pour_cent(verse, recu):
    """Vrai si l'écart, non nul, atteint 1 % du plus grand des deux montants."""
    return verse != recu and abs(verse - recu) >= 0.01 * max(abs(verse), abs(recu))


def millions(x):
    return f"{fr(x / 1e6, 1)} M€"


def pour_cent(part):
    """Une part en pour cent, à une décimale ; « moins de 0,1 % » si elle s'arrondirait à zéro."""
    return f"{fr(100 * part, 1, True)} %" if round(100 * part, 1) else "moins de 0,1 %"


def partie_flux(listes, flux):
    """Les flux entre administrations : ce que l'une déclare verser à une autre contre ce que celle-ci déclare
    recevoir."""
    dgf, sdis = flux
    lignes = partie_dgf(listes, dgf) + partie_sdis(listes, sdis)
    if not lignes:
        return []
    return ["## 8. Flux entre administrations", "",
            "Ce qu'une administration déclare verser à une autre doit se retrouver dans les comptes de celle qui le "
            "reçoit. Deux flux se lisent ainsi des deux côtés : la dotation globale de fonctionnement, que l'État notifie "
            "à chaque collectivité et que celle-ci inscrit à ses comptes, et la contribution des départements aux "
            "services départementaux d'incendie et de secours (SDIS). Les comptes des communes et des groupements à "
            "fiscalité propre ne détaillent ni leurs contributions aux SDIS, ni leurs subventions aux centres d'action "
            "sociale : ces flux ne se lisent que chez qui les reçoit.", ""] + lignes


def nom_unite(listes, exercice, unite):
    """Le nom et le numéro Siren, ou le code de département, des comptes auxquels se compare une dotation."""
    jeu, cle = unite
    return f"{' et '.join(nom(listes, jeu, exercice, s) for s in sirens_dgf(listes, exercice, unite))} ({cle})"


def partie_dgf(listes, dgf):
    """La dotation globale de fonctionnement que l'État notifie contre celle qu'inscrit chaque collectivité."""
    identites, comparaisons, sans_comptes, sans_notification, sans_total = dgf
    if not comparaisons:
        return []
    annees = sorted({c[0] for c in comparaisons})
    n, faux = sum(v[0] for v in identites.values()), sum(v[1] for v in identites.values())
    egales = sum(1 for c in comparaisons if c[5])
    lignes = ["### La dotation globale de fonctionnement", "",
              "L'État notifie à chaque commune, à chaque groupement à fiscalité propre et à chaque département le montant "
              "de sa dotation globale de fonctionnement, d'après les fichiers de répartition de la DGCL ; la collectivité "
              "l'inscrit à ses comptes (agrégat « Dotation globale de fonctionnement », compte 741, tous budgets). La "
              "commune se retrouve par son code Insee de l'exercice, le groupement par son numéro Siren, le département par "
              "son code ; le Bas-Rhin et le Haut-Rhin se comparent avec la Collectivité européenne d'Alsace, que les "
              "comptes codent tous 67A. La métropole de Lyon et la Ville de Paris, que deux jeux des comptes donnent, se "
              "comparent une fois, avec les deux parts de leur dotation : de groupement et de département pour la "
              "première, de commune et de département pour la seconde. La collectivité de Corse et les collectivités "
              "territoriales uniques de Martinique et de Guyane se comparent à leurs comptes du jeu des régions, les "
              "syndicats touristiques, auxquels le jeu des groupements notifie la dotation des groupements "
              "touristiques, aux leurs du jeu des syndicats. Le dernier exercice des comptes est provisoire.", "",
              f"Dotation notifiée : pour chaque collectivité et chaque exercice, son total égale la somme de ses parts : "
              f"{fr(n, 0)} identités vérifiées, {fr(n - faux, 0)} justes, {fr(faux, 0)} en écart."
              + (" Dotations notifiées en parties seulement, sans total, qui ne se vérifient ni ne se comparent : "
                 + ", ".join(f"{nom(listes, s, e, c)} ({c}), {e}" for e, s, c in sans_total) + "." if sans_total else ""),
              ""]
    if faux:
        lignes += ["| Jeu de données | Total | Parties | En écart | Plus grand écart |", "|---|---|---|---|---|"]
        for (source, total, parties, _), (verifiees, nombre, pire) in sorted(identites.items()):
            if nombre:
                ecart, code, exercice = pire
                lignes.append(f"| {source} | {total} | {', '.join(parties)} | {fr(nombre, 0)} sur {fr(verifiees, 0)} | "
                              f"{ecart_lisible(ecart, 'euros')} : {nom(listes, source, exercice, code)} ({code}), "
                              f"{exercice} |")
        lignes.append("")
    lignes += [f"Dotation notifiée contre dotation inscrite : {fr(len(comparaisons), 0)} comparaisons de {annees[0]} à "
               f"{annees[-1]}, {fr(egales, 0)} égales à l'arrondi près, {fr(len(comparaisons) - egales, 0)} en écart, "
               f"dont {fr(sum(1 for c in comparaisons if not c[5] and un_pour_cent(c[3], c[4])), 0)} de 1 % ou plus.", "",
               "| Niveau | Exercice | Comparaisons | Égales | En écart | dont de 1 % ou plus | Notifié | Inscrit | "
               "Écart (notifié − inscrit) |", "|---|---|---|---|---|---|---|---|---|"]
    for jeu, niveau in NIVEAUX_DGF.items():
        for annee in annees:
            liste = [c for c in comparaisons if c[0] == annee and c[1][0] == jeu]
            if not liste:
                continue
            notifie, inscrit = sum(c[3] for c in liste), sum(c[4] for c in liste)
            fausses = [c for c in liste if not c[5]]
            lignes.append(f"| {niveau} | {annee} | {fr(len(liste), 0)} | {fr(len(liste) - len(fausses), 0)} | "
                          f"{fr(len(fausses), 0)} | {fr(sum(1 for c in fausses if un_pour_cent(c[3], c[4])), 0)} | "
                          f"{millions(notifie)} | {millions(inscrit)} | {ecart_lisible(notifie - inscrit, 'euros')} |")
    lignes.append("")
    fausses = sorted((c for c in comparaisons if not c[5]), key=lambda c: (-abs(c[3] - c[4]), c[0], c[1]))
    if fausses:
        lignes += [f"Les {fr(min(20, len(fausses)), 0)} plus grands écarts :", "",
                   "| Collectivité | Niveau | Exercice | Notifié | Inscrit | Écart (notifié − inscrit) |",
                   "|---|---|---|---|---|---|"]
        for exercice, unite, _, notifie, inscrit, _ in fausses[:20]:
            part = (notifie - inscrit) / max(abs(notifie), abs(inscrit))
            lignes.append(f"| {nom_unite(listes, exercice, unite)} | {NIVEAUX_DGF[unite[0]]} | {exercice} | "
                          f"{millions(notifie)} | {millions(inscrit)} | {ecart_lisible(notifie - inscrit, 'euros')} "
                          f"({pour_cent(part)}) |")
        lignes.append("")
    if sans_comptes:
        lignes += ["Dotations notifiées à des collectivités qui n'ont pas de comptes dans ces jeux, comme les communes et "
                   "les collectivités d'outre-mer hors du champ des balances comptables de la DGFiP (Saint-Pierre-et-"
                   "Miquelon, Saint-Martin, Wallis-et-Futuna, Polynésie française…) :", "",
                   "| Jeu des dotations | Exercices | Collectivités au dernier exercice | Notifié au dernier exercice | "
                   "Les plus grandes au dernier exercice |", "|---|---|---|---|---|"]
        par_jeu = collections.defaultdict(list)
        for s in sans_comptes:
            par_jeu[s[1]].append(s)
        for source, liste in sorted(par_jeu.items()):
            dernier = max(s[0] for s in liste)
            derniers = sorted((s for s in liste if s[0] == dernier), key=lambda s: (-s[3], s[2]))
            tete = ", ".join(f"{nom(listes, source, dernier, s[2])} ({s[2]})" for s in derniers[:3])
            lignes.append(f"| {source} | {plage([s[0] for s in liste])} | {fr(len(derniers), 0)} | "
                          f"{millions(sum(s[3] for s in derniers))} | {tete} |")
        lignes.append("")
    if sans_notification:
        lignes += ["Dotations inscrites aux comptes de collectivités auxquelles les fichiers de répartition ne notifient "
                   "rien :", "", "| Niveau | Exercices | Collectivités au dernier exercice | Inscrit au dernier exercice | "
                   "Les plus grandes au dernier exercice |", "|---|---|---|---|---|"]
        par_jeu = collections.defaultdict(list)
        for s in sans_notification:
            par_jeu[s[1]].append(s)
        for jeu, liste in sorted(par_jeu.items(), key=lambda e: list(NIVEAUX_DGF).index(e[0])):
            dernier = max(s[0] for s in liste)
            derniers = sorted((s for s in liste if s[0] == dernier), key=lambda s: (-abs(s[3]), s[2]))
            tete = ", ".join(f"{nom(listes, jeu, dernier, s[2])} ({s[2]})" for s in derniers[:3])
            lignes.append(f"| {NIVEAUX_DGF[jeu]} | {plage([s[0] for s in liste])} | {fr(len(derniers), 0)} | "
                          f"{millions(sum(s[3] for s in derniers))} | {tete} |")
        lignes.append("")
    return lignes


def partie_sdis(listes, sdis):
    """Les contributions des départements aux SDIS contre les participations que ceux-ci déclarent recevoir."""
    comparaisons, sans_sdis, orphelines = sdis
    if not comparaisons:
        return []
    annees = sorted({c[0] for c in comparaisons})
    egales = sum(1 for c in comparaisons if c[7])
    lignes = ["### Les contributions des départements aux SDIS", "",
              "Les départements publient leur contribution aux SDIS sous l'agrégat « Contributions aux SDIS », que les "
              "SDIS comptent parmi les participations qu'ils reçoivent. "
              "Chaque département se compare au SDIS de son territoire : sa contribution, tous budgets, contre les "
              "participations des départements que le SDIS inscrit à son budget principal. Le Bas-Rhin, le Haut-Rhin "
              "puis la Collectivité européenne d'Alsace, que le jeu des départements désigne tous par le code 67A, se "
              "comparent aux SDIS du Bas-Rhin et du Haut-Rhin ensemble, comme la collectivité de Corse, depuis 2018, à "
              "ceux de Corse-du-Sud et de Haute-Corse. Le SDIS du Rhône inscrit la contribution de la métropole de "
              "Lyon, depuis 2015, et ceux de Martinique et de Guyane celle de leur collectivité territoriale unique, "
              "depuis 2016, parmi les autres participations, puis parmi celles des groupements à fiscalité propre : "
              "la métropole se compare à ces deux rubriques, chaque collectivité territoriale unique à ces deux "
              "rubriques et aux participations des départements, que le SDIS de Martinique emploie en 2016 ; ces "
              "rubriques peuvent compter d'autres participations que la sienne. Le dernier exercice est provisoire.", "",
              f"{fr(len(comparaisons), 0)} comparaisons de {annees[0]} à {annees[-1]} : {fr(egales, 0)} égales à "
              f"l'arrondi près, {fr(len(comparaisons) - egales, 0)} en écart, dont "
              f"{fr(sum(1 for c in comparaisons if not c[7] and un_pour_cent(c[5], c[6])), 0)} de 1 % ou plus.", "",
              "| Exercice | Comparaisons | Égales | En écart | dont de 1 % ou plus | Versé | Reçu | Écart (versé − reçu) |",
              "|---|---|---|---|---|---|---|---|"]
    for annee in annees:
        liste = [c for c in comparaisons if c[0] == annee]
        verse, recu = sum(c[5] for c in liste), sum(c[6] for c in liste)
        fausses = [c for c in liste if not c[7]]
        lignes.append(f"| {annee} | {fr(len(liste), 0)} | {fr(len(liste) - len(fausses), 0)} | {fr(len(fausses), 0)} | "
                      f"{fr(sum(1 for c in fausses if un_pour_cent(c[5], c[6])), 0)} | {millions(verse)} | "
                      f"{millions(recu)} | {ecart_lisible(verse - recu, 'euros')} |")
    lignes.append("")
    regroupes = collections.defaultdict(list)  # (départements des SDIS, rubriques) → comparaisons
    for c in comparaisons:
        regroupes[(c[2], c[3])].append(c)
    en_ecart = {cle: liste for cle, liste in regroupes.items() if any(not c[7] for c in liste)}
    if en_ecart:
        lignes += ["Comparaisons en écart, territoire par territoire, sous le nom le plus récent de chacun :", "",
                   "| Collectivité | SDIS | Exercices en écart | dont de 1 % ou plus | "
                   "Plus grand écart (versé − reçu) |", "|---|---|---|---|---|"]
        for (codes, _), liste in sorted(en_ecart.items(), key=lambda e: (e[0][0], len(e[0][1]))):
            dernier = max(liste, key=lambda c: c[0])
            payeurs = " et ".join(nom(listes, s, dernier[0], siren) for s, siren in dernier[1])
            fausses = [c for c in liste if not c[7]]
            fortes = [c[0] for c in fausses if un_pour_cent(c[5], c[6])]
            pire = plus_grand(fausses, lambda c: c[5] - c[6])
            part = (pire[5] - pire[6]) / max(abs(pire[5]), abs(pire[6]))
            lignes.append(f"| {payeurs} | {dernier[4]} | {plage([c[0] for c in fausses])} | "
                          f"{plage(fortes) if fortes else 'aucun'} | {ecart_lisible(pire[5] - pire[6], 'euros')} en "
                          f"{pire[0]} ({pour_cent(part)}) |")
        lignes.append("")
    if sans_sdis:
        reconnues = [s for s in sans_sdis if s[4]]
        deps = {listes.get((s[1], s[0]), {}).get(s[2], {}).get("dep_code") for s in reconnues}
        departements = listes.get(("ofgl.base-departements-consolidee", annees[-1]), {}).values()
        muets = sorted(f"{f['lbudg']} ({f['siren']})" for f in departements if f.get("dep_code") in SANS_SDIS - deps)
        lignes += ["Contributions sans SDIS à qui les comparer. Paris et les départements de la petite couronne n'ont pas "
                   "de SDIS : la brigade de sapeurs-pompiers de Paris, unité militaire, y tient ce rôle, et ses comptes ne "
                   "figurent pas dans ces jeux" + (f" ; aucune contribution n'est publiée sous cet agrégat pour "
                                                  f"{', '.join(muets)}" if muets else "") + ".", "",
                   "| Collectivité | Exercices | Contribution au dernier exercice |", "|---|---|---|"]
        par_payeur = collections.defaultdict(list)
        for s in sans_sdis:
            par_payeur[(s[1], s[2], s[4])].append(s)
        for (source, siren, reconnue), liste in sorted(par_payeur.items(), key=lambda e: not e[0][2]):
            dernier = max(liste, key=lambda s: s[0])
            lignes.append(f"| {nom(listes, source, dernier[0], siren)} ({siren}){'' if reconnue else ', territoire non reconnu'}"
                          f" | {plage([s[0] for s in liste])} | {millions(dernier[3])} en {dernier[0]} |")
        lignes.append("")
    if orphelines:
        lignes += ["Participations des départements qu'un SDIS déclare recevoir sans que son département publie de "
                   "contribution sous cet agrégat :", "",
                   "| SDIS | Exercices | Plus grande participation |", "|---|---|---|"]
        par_sdis = collections.defaultdict(list)
        for o in orphelines:
            par_sdis[o[1]].append(o)
        for code, liste in sorted(par_sdis.items()):
            pire = max(liste, key=lambda o: abs(o[3]))
            lignes.append(f"| {max(liste, key=lambda o: o[0])[2]} | {plage([o[0] for o in liste])} | "
                          f"{millions(pire[3])} en {pire[0]} |")
        lignes.append("")
    return lignes


def nom_budget(listes, exercice, budget):
    """Le libellé d'un budget du jeu fonctionnel et son SIRET."""
    return f"{listes.get((FONCTIONNELLE, exercice), {}).get(budget, {}).get('lbudg', '')} ({budget})"


def partie_fonctions(listes):
    """Les dépenses de chaque département par fonction : budgets de chaque nomenclature, fonctions contre leurs
    sous-fonctions, identités comptables dans chaque fonction, fonctions de premier niveau contre les comptes
    consolidés, libellés des fonctions et regroupements du portail."""
    (exercices, sous_fonctions, ecarts_sous_fonctions, identites, consolides, absents, libelles,
     regroupements) = deja_calcule("fonctions_departements", listes)
    if not exercices:
        return []
    lignes = ["## 9. Dépenses de chaque département par fonction", "",
              "La présentation fonctionnelle des comptes des départements, que l'OFGL publie sur data.ofgl.fr, ventile "
              "les dépenses de chaque budget des départements, de la métropole de Lyon et de la Ville de Paris entre "
              "les fonctions de la nomenclature de son instruction budgétaire et comptable : la M52, puis la M57, que "
              "les départements adoptent l'un après l'autre et dont les fonctions ne se correspondent pas toutes ; le "
              "jeu ne porte que sur les dépenses. Chaque montant y figure à chacun des niveaux de sa fonction, d'un à "
              "quatre chiffres, et un montant nul n'a pas de ligne : une fonction doit valoir la somme de ses "
              "sous-fonctions, et les fonctions de premier niveau réunies, le total du budget. Dans chaque fonction "
              "s'appliquent les identités comptables des agrégats de dépenses, une partie sans ligne valant zéro. La "
              "somme des fonctions de premier niveau du budget principal de chaque collectivité se compare au montant "
              "de son budget principal dans le jeu de ses comptes consolidés, celle de ses budgets annexes réunis au "
              "montant de ses budgets annexes. Le dernier exercice est provisoire.", "",
              "| Exercice | Version | Statut | Budgets principaux en M52 | Budgets principaux en M57 | "
              "Budgets annexes | Lignes |", "|---|---|---|---|---|---|---|"]
    for exercice, version, statut, budgets, nombre in exercices:
        annexes = sum(n for (_, t), n in budgets.items() if t == "BA")
        sans_fiche = sum(n for (_, t), n in budgets.items() if t == "?")
        lignes.append(f"| {exercice} | {version} | {statut} | {fr(budgets[('M52', 'BP')], 0)} | "
                      f"{fr(budgets[('M57', 'BP')], 0)} | {fr(annexes, 0)}"
                      f"{f', et {fr(sans_fiche, 0)} sans fiche' if sans_fiche else ''} | {fr(nombre, 0)} |")
    comparees, egales = sous_fonctions
    lignes += ["", f"Fonctions comparées à la somme de leurs sous-fonctions, pour chaque budget et chaque agrégat : "
               f"{fr(comparees, 0)}, dont {fr(egales, 0)} égales à l'arrondi près et {fr(comparees - egales, 0)} en "
               "écart. Un écart peut venir d'un montant que le budget classe dans la fonction sans le ventiler entre ses "
               "sous-fonctions : il se retrouve alors dans chacun des agrégats qui comptent ce montant.", ""]
    if ecarts_sous_fonctions:
        regroupes = collections.defaultdict(list)  # (nomenclature, fonction) → écarts
        for e in ecarts_sous_fonctions:
            regroupes[(e[3], e[5])].append(e)
        lignes += ["| Fonction | Exercices en écart | Budgets en écart, chaque exercice compté | "
                   "Plus grand écart (fonction − sous-fonctions) |", "|---|---|---|---|"]
        for (nomen, fonction), ecarts in sorted(regroupes.items()):
            exercice, _, budget, _, concept, _, libelle, m, somme = plus_grand(ecarts, lambda e: e[7] - e[8])
            lignes.append(f"| {fonction} de la {nomen}{f' ({libelle})' if libelle else ''} | "
                          f"{plage([e[0] for e in ecarts])} | {fr(len({(e[0], e[2]) for e in ecarts}), 0)} | "
                          f"{ecart_lisible(m - somme, 'euros')} ({concept.removeprefix('COMPTES_LOCAUX.')}) : "
                          f"{nom_budget(listes, exercice, budget)}, {exercice} |")
        lignes.append("")
    n, faux = sum(v[0] for v in identites.values()), sum(v[1] for v in identites.values())
    lignes += [f"Identités comptables dans chaque fonction de chaque budget : {fr(n, 0)} vérifiées, {fr(n - faux, 0)} "
               f"justes, {fr(faux, 0)} en écart.", "",
               "| Total | Parties | Vérifiées | En écart | Plus grand écart |", "|---|---|---|---|---|"]
    for (total, parties), (verifiees, nombre, pire) in sorted(identites.items()):
        texte = (f"{ecart_lisible(pire[0], 'euros')} : {nom_budget(listes, pire[1], pire[2])}, fonction {pire[3]}, "
                 f"{pire[1]}" if pire else "aucun")
        lignes.append(f"| {total.removeprefix('COMPTES_LOCAUX.')} | {concepts_lisibles(parties)} | {fr(verifiees, 0)} | "
                      f"{fr(nombre, 0)} | {texte} |")
    lignes.append("")
    principaux = [c for c in consolides if c[2] == "BP"]
    fausses = [c for c in principaux if not c[6]]
    lignes += [f"Fonctions de premier niveau du budget principal de chaque collectivité, réunies, contre le montant de son "
               f"budget principal dans ses comptes consolidés : {fr(len(principaux), 0)} comparaisons, "
               f"{fr(len(principaux) - len(fausses), 0)} égales à l'arrondi près, {fr(len(fausses), 0)} en écart.", ""]
    if fausses:
        lignes += ["| Collectivité | Agrégat | Exercices en écart | Plus grand écart (fonctions − comptes consolidés) |",
                   "|---|---|---|---|"]
        regroupees = collections.defaultdict(list)
        for c in fausses:
            regroupees[(c[1], c[3])].append(c)
        for (siren, concept), liste in sorted(regroupees.items()):
            pire = plus_grand(liste, lambda c: c[4] - c[5])
            lignes.append(f"| {nom(listes, DEPARTEMENTS, max(c[0] for c in liste), siren)} ({siren}) | "
                          f"{concept.removeprefix('COMPTES_LOCAUX.')} | {plage([c[0] for c in liste])} | "
                          f"{ecart_lisible(pire[4] - pire[5], 'euros')} en {pire[0]} |")
        lignes.append("")
    # Les budgets annexes : une collectivité dont un budget annexe n'est pas présenté par fonction a, dans ce jeu, moins
    # de budgets annexes que dans ses comptes consolidés.
    par_collectivite = collections.defaultdict(list)  # (exercice, siren) → comparaisons de ses budgets annexes
    for c in consolides:
        if c[2] == "BA":
            par_collectivite[(c[0], c[1])].append(c)
    if par_collectivite:
        totaux = "COMPTES_LOCAUX.DEP_TOTALES_HORS_REMBOURSEMENTS"
        lignes += ["Budgets annexes : le jeu fonctionnel ne donne que des budgets tenus selon la M52 ou la M57, et un "
                   "budget annexe tenu selon une autre instruction n'y figure pas. Une collectivité dont tous les budgets "
                   "annexes y figurent retrouve, pour chaque agrégat, le montant de ses budgets annexes dans ses comptes "
                   "consolidés ; les autres y ont un montant moindre.", "",
                   "| Exercice | Collectivités qui ont des budgets annexes | dont budgets annexes tous présentés par "
                   "fonction | Dépenses totales hors remboursements des budgets annexes : par fonction | dans les comptes "
                   "consolidés |", "|---|---|---|---|---|"]
        for exercice in sorted({e for e, _ in par_collectivite}):
            groupes = [liste for (e, _), liste in par_collectivite.items() if e == exercice]
            completes = sum(1 for liste in groupes if all(c[6] for c in liste))
            depenses = [c for liste in groupes for c in liste if c[3] == totaux]
            lignes.append(f"| {exercice} | {fr(len(groupes), 0)} | {fr(completes, 0)} | "
                          f"{millions(sum(c[4] for c in depenses))} | {millions(sum(c[5] for c in depenses))} |")
        lignes.append("")
        au_dessus = [c for liste in par_collectivite.values() for c in liste if not c[6] and c[4] > c[5]]
        if au_dessus:
            lignes += ["Budgets annexes dont les fonctions réunies dépassent le montant des comptes consolidés, ce que "
                       "l'absence d'un budget n'explique pas, sauf pour un agrégat qu'un montant négatif réduit :", "",
                       "| Collectivité | Agrégat | Exercices | Plus grand écart (fonctions − comptes consolidés) |",
                       "|---|---|---|---|"]
            regroupees = collections.defaultdict(list)
            for c in au_dessus:
                regroupees[(c[1], c[3])].append(c)
            for (siren, concept), liste in sorted(regroupees.items()):
                pire = plus_grand(liste, lambda c: c[4] - c[5])
                lignes.append(f"| {nom(listes, DEPARTEMENTS, max(c[0] for c in liste), siren)} ({siren}) | "
                              f"{concept.removeprefix('COMPTES_LOCAUX.')} | {plage([c[0] for c in liste])} | "
                              f"{ecart_lisible(pire[4] - pire[5], 'euros')} en {pire[0]} |")
            lignes.append("")
    if absents:
        lignes += ["Collectivités qu'un seul des deux jeux donne :", "",
                   "| Collectivité | Exercices | Absente du jeu |", "|---|---|---|"]
        regroupes = collections.defaultdict(list)
        for exercice, siren, jeu in absents:
            regroupes[(siren, jeu)].append(exercice)
        for (siren, jeu), annees in sorted(regroupes.items()):
            source = FONCTIONNELLE if jeu == DEPARTEMENTS else DEPARTEMENTS
            lignes.append(f"| {nom(listes, source, max(annees), siren)} ({siren}) | {plage(annees)} | {jeu} |")
        lignes.append("")
    changeants = {cle: noms for cle, noms in libelles.items() if len(noms) > 1}
    if changeants:
        lignes += ["Fonctions dont le libellé change d'un exercice à l'autre, ou d'un budget à l'autre dans un même "
                   "exercice : une même fonction peut ne pas désigner les mêmes dépenses d'une année à l'autre.", "",
                   "| Nomenclature | Fonction | Libellés (exercices) |", "|---|---|---|"]
        for (nomen, fonction), noms in sorted(changeants.items(), key=lambda e: (e[0][0], e[0][1])):
            textes = [f"{l} ({plage(sorted(a))})" for l, a in sorted(noms.items(), key=lambda e: min(e[1]))]
            lignes.append(f"| {nomen} | {fonction} | {' ; '.join(textes)} |")
        lignes.append("")
    groupes = collections.defaultdict(list)  # regroupement → fonctions
    for (nomen, fonction), noms in sorted(regroupements.items()):
        for r in noms:
            if r != "Autres":
                groupes[r].append(f"{fonction} de la {nomen}")
    melanges = sorted(f"{fonction} de la {nomen}" for (nomen, fonction), noms in regroupements.items() if len(noms) > 1)
    if groupes:
        lignes += ["Regroupements que le portail fait, pour ses visualisations, de fonctions des deux nomenclatures, les "
                   "autres fonctions étant rangées sous « Autres » : "
                   + " ; ".join(f"« {r} » : {', '.join(fs)}" for r, fs in sorted(groupes.items()))
                   + (f". Fonctions rangées dans plusieurs regroupements : {', '.join(melanges)}." if melanges else "."),
                   ""]
    return lignes


def partie_fiscalite(listes, teom_comptes):
    """La fiscalité directe locale : communes et lignes de chaque exercice, produit contre base multipliée par le taux,
    taux net contre taux voté, taxe d'enlèvement des ordures ménagères recensée contre celle des comptes."""
    exercices, produits, taux, teom = deja_calcule("fiscalite_locale")
    if not exercices:
        return []
    lignes = ["## 10. Fiscalité directe locale", "",
              "Le fichier de recensement des éléments d'imposition à la fiscalité directe locale (REI) de la DGFiP, que "
              "l'OFGL publie sous une forme simplifiée, donne pour le territoire de chaque commune la base, le taux et "
              "le produit des taxes foncières sur les propriétés bâties (TFPB) et non bâties (TFPNB), de la taxe "
              "d'enlèvement des ordures ménagères (TEOM) et de la cotisation foncière des entreprises (CFE), pour "
              "chacun de leurs bénéficiaires : ce sont les impositions primitives de l'année, sans les rôles "
              "supplémentaires. Le produit d'une ligne se compare à sa base multipliée par son taux net, à l'arrondi "
              "près ; la source prévient qu'il peut en différer, notamment du fait du lissage de la révision des "
              "valeurs locatives des locaux professionnels. Le taux net diffère du taux voté en cas d'intégration "
              "fiscale progressive. La TEOM recensée sur l'ensemble des communes se compare à celle qu'inscrivent les "
              "comptes consolidés des communes, des groupements à fiscalité propre et des syndicats, le REI ne disant "
              "pas lequel la perçoit. Le dernier exercice est provisoire.", "",
              "| Exercice | Version | Statut | Communes | Lignes | dont sous secret statistique |", "|---|---|---|---|---|---|"]
    for exercice, version, statut, communes, nombre, secrets in exercices:
        lignes.append(f"| {exercice} | {version} | {statut} | {fr(communes, 0)} | {fr(nombre, 0)} | {fr(secrets, 0)} |")
    comparees = sum(e[0] for e in produits.values())
    lignes += ["", f"Produit contre base multipliée par le taux net : {fr(comparees, 0)} lignes comparées, "
               f"{fr(sum(e[1] for e in produits.values()), 0)} égales à l'arrondi près, "
               f"{fr(sum(e[2] for e in produits.values()), 0)} en écart de moins de {fr(100 * SEUIL_PRODUIT, 0)} %, "
               f"{fr(sum(e[3] for e in produits.values()), 0)} au-delà.", "",
               f"| Taxe | Bénéficiaire | Lignes comparées | Égales à l'arrondi près | Écart de moins de "
               f"{fr(100 * SEUIL_PRODUIT, 0)} % | Au-delà | Plus grand écart au-delà (produit − base × taux) |",
               "|---|---|---|---|---|---|---|"]
    for (taxe, destinataire), (n, egales, faibles, fortes, pire) in sorted(produits.items()):
        texte = "aucun"
        if pire:
            ecart, calcule, exercice, commune = pire
            texte = (f"{ecart_lisible(ecart, 'euros')} ({pour_cent(ecart / calcule) if calcule else 'base nulle'}) : "
                     f"{nom(listes, FISCALE, exercice, commune)} ({commune}), {exercice}")
        lignes.append(f"| {taxe} | {destinataire} | {fr(n, 0)} | {fr(egales, 0)} | {fr(faibles, 0)} | {fr(fortes, 0)} | "
                      f"{texte} |")
    lignes.append("")
    if taux:
        lignes += ["Lignes dont le taux net diffère du taux voté : "
                   + " ; ".join(f"{taxe}, {destinataire} : {fr(n, 0)}" for (taxe, destinataire), n in sorted(taux.items()))
                   + ".", ""]
    annees = sorted(e for e in teom if any((e, s) in teom_comptes for s in COMPTES_TEOM))
    if annees:
        lignes += ["| Exercice | TEOM recensée | TEOM des comptes : communes | groupements à fiscalité propre | syndicats | "
                   "Écart (recensée − comptes) |", "|---|---|---|---|---|---|"]
        for exercice in annees:
            comptes = [teom_comptes.get((exercice, s), [0.0, 0.0])[0] for s in COMPTES_TEOM]
            ecart = teom[exercice][0] - sum(comptes)
            lignes.append(f"| {exercice} | {millions(teom[exercice][0])} | "
                          + " | ".join(millions(c) for c in comptes)
                          + f" | {ecart_lisible(ecart, 'euros')} ({pour_cent(ecart / sum(comptes)) if sum(comptes) else '—'}) |")
        lignes.append("")
    return lignes


def partie_rei(teom_comptes):
    """Le recensement des éléments d'imposition (REI) : les fichiers lus, le produit contre la base multipliée par le
    taux, la base simplifiée de l'OFGL contre le REI, le produit de chaque taxe et de chaque niveau, chaque année, et la
    TEOM recensée de chaque niveau contre celle de ses comptes."""
    annees, produits, comparaisons, par_taxe, communes_taxe, par_niveau, teom = deja_calcule("recensement")
    if not annees:
        return []
    exercices = [i["exercice"] for i, _ in annees]
    lignes = ["## 11. Recensement des éléments d'imposition", "",
              "Le fichier de recensement des éléments d'imposition à la fiscalité directe locale (REI) de la DGFiP donne, "
              "pour le territoire de chaque commune, les bases, les taux et les produits de toutes les impositions "
              "directes locales et de leurs taxes annexes, pour chacun de leurs destinataires : collectivités, "
              "organismes (établissements publics fonciers, chambres consulaires, caisse d'assurance accidents "
              "agricoles, Société du grand projet du Sud-Ouest) et État, qui perçoit des frais sur les impositions, la "
              "cotisation de péréquation de la taxe professionnelle et la cotisation au BAPSA jusqu'en 1997, et, en "
              "2021 et 2022, la taxe d'habitation sur les résidences principales. Ce sont les impositions du rôle "
              "général de l'année, sans les rôles supplémentaires. La base en retient les variables que décrit "
              "tables/variables_rei.csv : chacune figure au tracé de chacune de ses années, son titre y dit sa "
              "grandeur, et aucune ne donne le montant d'une collectivité répété sur chacune de ses communes, ce que "
              "l'import vérifie, sauf en 1998, dont l'archive n'a pas de tracé. Une imposition sans base ni produit "
              "n'est pas retenue. Les fichiers sont en francs jusqu'aux impositions de 2001 : ce rapport en donne les "
              f"produits en euros, au taux fixe de {fr(FRANCS_PAR_EURO, 5)} francs pour un euro.", "",
              "| Exercice | Version | Monnaie | Communes | Variables | Titres de l'en-tête différents du tracé | "
              "Variables absentes du tracé | Valeurs illisibles | Lignes rétablies | Communes en plusieurs lignes | "
              "Impositions retenues |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for inscrit, nombre in annees:
        lignes.append(f"| {inscrit['exercice']} | {inscrit['version']} | {inscrit['monnaie']} | "
                      f"{fr(int(inscrit['communes']), 0)} | {fr(int(inscrit['variables']), 0)} | "
                      f"{fr(int(inscrit['titres_differents']), 0)} | {fr(int(inscrit['hors_trace']), 0)} | "
                      f"{fr(int(inscrit['illisibles']), 0)} | {fr(int(inscrit['lignes_realignees']), 0)} | "
                      f"{fr(int(inscrit['communes_reunies']), 0)} | {fr(nombre, 0)} |")
    lignes += ["", "Les valeurs illisibles sont les marques d'une valeur manquante (« , » en 2011 et 2012, « . » en 2009, "
               "en 2010 et de 2013 à 2015), et quelques textes dans une colonne numérique ; les lignes rétablies sont "
               "celles des communes de Franche-Comté en 2012, où l'export a fondu deux champs en un. Les variables "
               "absentes du tracé n'ont pas de titre : A03 et A04 en 1995, toutes en 1998. En 1988, les 32 communes des "
               "villes nouvelles ont deux lignes, une par sous-rôle (la partie de la commune dans le périmètre du "
               "syndicat d'agglomération nouvelle, et le reste), que l'import réunit : leurs bases et leurs produits "
               "s'additionnent, et un taux reste vide si les deux lignes en donnent de différents.", ""]
    comparees = sum(e[0] for e in produits.values())
    lignes += [f"Produit contre base multipliée par le taux net : {fr(comparees, 0)} impositions comparées, "
               f"{fr(sum(e[1] for e in produits.values()), 0)} égales à l'arrondi près, "
               f"{fr(sum(e[2] for e in produits.values()), 0)} en écart de moins de {fr(100 * SEUIL_PRODUIT, 0)} %, "
               f"{fr(sum(e[3] for e in produits.values()), 0)} au-delà. La source prévient qu'un produit peut différer "
               "de sa base multipliée par son taux, du fait du lissage de la révision des valeurs locatives des locaux "
               "professionnels, des taux moyens d'une commune où plusieurs taux s'appliquent, ou du secret statistique.",
               "", f"| Taxe | Destinataire | Impositions comparées | Égales à l'arrondi près | Écart de moins de "
               f"{fr(100 * SEUIL_PRODUIT, 0)} % | Au-delà | Plus grand écart au-delà (produit − base × taux) |",
               "|---|---|---|---|---|---|---|"]
    for (taxe, destinataire), (n, egales, faibles, fortes, pire) in sorted(produits.items()):
        texte = "aucun"
        if pire:
            ecart, calcule, exercice, commune, nom_commune = pire
            texte = (f"{ecart_lisible(ecart, 'euros')} ({pour_cent(ecart / calcule) if calcule else 'base nulle'}) : "
                     f"{nom_commune} ({commune}), {exercice}")
        lignes.append(f"| {taxe} | {destinataire} | {fr(n, 0)} | {fr(egales, 0)} | {fr(faibles, 0)} | {fr(fortes, 0)} | "
                      f"{texte} |")
    lignes.append("")
    if comparaisons:
        lignes += ["La base simplifiée de la fiscalité directe locale de l'OFGL (section 10) est tirée du REI : son "
                   "produit, pour chaque commune, chaque taxe et chaque bénéficiaire, se compare à celui des "
                   "destinataires du REI dont il vient, à l'euro près. La part intercommunale de la CFE se compare "
                   "toutes zones réunies ; l'effet du coefficient correcteur, que l'OFGL range dans la TFPB des "
                   "communes depuis 2021, n'est pas un impôt et n'a pas d'équivalent ici. Saint-Martin, collectivité "
                   "d'outre-mer, figure au REI (sous le code 97808, que forment son département et son numéro) mais "
                   "pas dans la base simplifiée. Pour les communes de la métropole de Lyon, de 2015 à 2020, le REI "
                   "range dans la part du groupement la TFPB que perçoit la métropole au titre du département, l'OFGL "
                   "dans celle du département : les deux écarts se compensent.", "",
                   "| Taxe | Bénéficiaire (OFGL) | Destinataires (REI) | Exercices | Communes comparées | Égales | "
                   "En écart | Sous secret statistique (OFGL) | Produit OFGL | Produit REI | Plus grand écart (REI − OFGL) |",
                   "|---|---|---|---|---|---|---|---|---|---|---|"]
        for taxe, beneficiaires, destinataires in COMPARAISONS_REI:
            annees_, n, egales, ecarts, secrets, o, r, pire = comparaisons[(taxe, beneficiaires)]
            if not annees_:
                continue
            texte = (f"{ecart_lisible(pire[0], 'euros')} : {pire[3]} ({pire[2]}), {pire[1]}" if pire else "aucun")
            lignes.append(f"| {taxe} | {', '.join(beneficiaires)} | {', '.join(destinataires)} | {plage(annees_)} | "
                          f"{fr(n, 0)} | {fr(egales, 0)} | {fr(ecarts, 0)} | {fr(secrets, 0)} | {millions(o)} | "
                          f"{millions(r)} | {texte} |")
        lignes.append("")
    taxes = {t["taxe"]: t["libelle"] for t in lire("tables/taxes_rei.csv")}
    lignes += ["Produit de chaque taxe, toutes parts réunies, chaque année (en millions d'euros) :", "",
               "| Taxe | " + " | ".join(exercices) + " |", "|---|" + "---|" * len(exercices)]
    for taxe in sorted({t for t, _ in par_taxe}):
        lignes.append(f"| {taxe} ({taxes[taxe]}) | "
                      + " | ".join(fr(par_taxe[(taxe, e)] / 1e6, 1) if (taxe, e) in par_taxe else "—" for e in exercices)
                      + " |")
    lignes += ["", "Communes où le REI donne un produit de chaque taxe, chaque année :", "",
               "| Taxe | " + " | ".join(exercices) + " |", "|---|" + "---|" * len(exercices)]
    for taxe in sorted({t for t, _ in par_taxe}):
        lignes.append(f"| {taxe} | " + " | ".join(fr(communes_taxe[(taxe, e)], 0) if (taxe, e) in communes_taxe else "—"
                                                  for e in exercices) + " |")
    # Une année où une taxe touche moins de la moitié des communes de l'année d'avant et de celle d'après signale un
    # fichier qui ne la donne pas partout ; la taxe sur les résidences secondaires prolonge ici la taxe d'habitation.
    suites = {"THRS": "TH"}
    familles = collections.Counter()
    for (taxe, e), n in communes_taxe.items():
        familles[(suites.get(taxe, taxe), e)] += n
    lacunes = []
    for famille in sorted({f for f, _ in familles}):
        for avant, e, apres in zip(exercices, exercices[1:], exercices[2:]):
            n = familles.get((famille, e), 0)
            if n and n < familles.get((famille, avant), 0) / 2 and n < familles.get((famille, apres), 0) / 2:
                lacunes.append(f"{famille} en {e} : {fr(n, 0)} communes, contre {fr(familles[(famille, avant)], 0)} en "
                               f"{avant} et {fr(familles[(famille, apres)], 0)} en {apres}")
    if lacunes:
        lignes += ["", "Un fichier peut ne pas donner une taxe pour toutes les communes, ses valeurs restant vides : "
                   + " ; ".join(lacunes) + " (pour la taxe d'habitation, celle sur les résidences secondaires depuis "
                   "2023). Le produit de ces années est partiel."]
    lignes += ["", "Produit de chaque niveau qui perçoit, chaque année (en millions d'euros) ; la part fixe de la TEOM est "
               "rapportée au niveau que la fiche de la commune dit la percevoir :", "",
               "| Exercice | " + " | ".join(n for n in ORDRE_NIVEAUX if any((n, e) in par_niveau for e in exercices))
               + " | Ensemble |"]
    niveaux = [n for n in ORDRE_NIVEAUX if any((n, e) in par_niveau for e in exercices)]
    lignes.append("|---|" + "---|" * (len(niveaux) + 1))
    for e in exercices:
        lignes.append(f"| {e} | " + " | ".join(fr(par_niveau.get((n, e), 0.0) / 1e6, 1) for n in niveaux)
                      + f" | {fr(sum(par_niveau.get((n, e), 0.0) for n in niveaux) / 1e6, 1)} |")
    lignes.append("")
    annees_teom = [e for e in exercices if any((e, s) in teom_comptes for _, s in NIVEAUX_COMPTES_TEOM)]
    if annees_teom:
        lignes += ["TEOM recensée de chaque niveau, part fixe et part incitative, contre celle de ses comptes consolidés ; "
                   "le REI range au niveau du groupement la TEOM que celui-ci perçoit pour le compte d'un syndicat :", "",
                   "| Exercice | " + " | ".join(f"{n} : recensée | comptes" for n, _ in NIVEAUX_COMPTES_TEOM)
                   + " | Écart d'ensemble (recensée − comptes) |", "|---|" + "---|---|" * len(NIVEAUX_COMPTES_TEOM) + "---|"]
        for e in annees_teom:
            recensee = [teom.get((n, e), 0.0) for n, _ in NIVEAUX_COMPTES_TEOM]
            comptes = [teom_comptes.get((e, s), [0.0, 0.0])[0] for _, s in NIVEAUX_COMPTES_TEOM]
            ecart = sum(recensee) - sum(comptes)
            lignes.append(f"| {e} | " + " | ".join(f"{millions(r)} | {millions(c)}" for r, c in zip(recensee, comptes))
                          + f" | {ecart_lisible(ecart, 'euros')} ({pour_cent(ecart / sum(comptes)) if sum(comptes) else '—'}) |")
        lignes.append("")
    return lignes


NIVEAUX_LISIBLES = {"commune": "communes", "groupement": "groupements", "ept_ou_groupement": "groupements et EPT",
                    "departement": "départements", "region": "régions", "metropole_lyon": "métropole de Lyon",
                    "collectivite_unique": "collectivités uniques"}
GRANDEURS_LISIBLES = {"montant": "montant de l'année", "definitif_precedent": "définitif de l'année précédente",
                      "solde_precedent": "solde de l'année précédente"}


def versements_dgcl(derniers, detail_par_annee):
    """Chaque collectivité des comptes de gestion de la DGCL contre le REI, chaque année que les deux donnent : pour
    chaque comparaison de COMPARAISONS_DGCL et chaque publication, [collectivités comparées, égales à l'arrondi près,
    en écart de moins de 1 %, au-delà, montant DGCL, montant REI, pire écart (écart, collectivité, exercice)]."""
    resultat = collections.defaultdict(lambda: [0, 0, 0, 0, 0.0, 0.0, None])
    retenus = sorted(((k, l) for k, l in derniers.items()
                     if k[0] in SOURCES_DGCL and k[7] in detail_par_annee and k[6] == "MIO_EUR"), key=lambda e: e[0])
    for (source, _, perimetre, concept, _, _, unite, periode), ligne in retenus:
        comparaison = next((c for c in COMPARAISONS_DGCL if c[1] == concept), None)
        if comparaison is None:
            continue
        if perimetre in PERIMETRES_VERSEMENTS:
            correspondants = PERIMETRES_VERSEMENTS[perimetre]
        elif re.fullmatch(r"(DEP|REG)_[0-9AB]{2,3}_BP", perimetre):
            niveau = "departement" if perimetre.startswith("DEP_") else "region"
            correspondants = [((niveau,), perimetre.split("_")[1])]
        else:
            continue  # un total
        detail = detail_par_annee[periode]
        recense = sum(m for (v, n, g, qui), m in detail.items() if g == "montant" and re.match(comparaison[2], v)
                      and any(n in niveaux and qui == code for niveaux, code in correspondants))
        publie, marge, _ = valeur(ligne)
        entree = resultat[(comparaison[0], SOURCES_DGCL[source])]
        entree[0] += 1
        entree[4] += publie
        entree[5] += recense
        ecart = recense - publie
        if not depasse(ecart, marge + 0.5):
            entree[1] += 1
            continue
        entree[2 if publie and abs(ecart) < 0.01 * abs(publie) else 3] += 1
        if entree[6] is None or abs(ecart) > abs(entree[6][0]):
            entree[6] = (ecart, perimetre, periode)
    return resultat


def versements_individuels(detail_par_annee):
    """Les fractions de TVA du REI contre celles qu'inscrit chaque collectivité à ses comptes, d'après les comptes
    individuels de la DGFiP, chaque année que les deux donnent : {(niveau des comptes individuels, exercice):
    [collectivités comparées, proches (écart de moins de SEUIL_TVA), fractions du REI, fractions des comptes]}."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    referentiel = lire("tables/variables_comptes_individuels.csv")
    resultat = {}
    for (source, exercice), inscrit in sorted(comptes_individuels_retenus().items()):
        lue = next((t for t in TVA_INDIVIDUELLES if t[0] == source), None)
        if lue is None or exercice not in detail_par_annee:
            continue
        _, variable, niveaux = lue
        recenses = collections.defaultdict(float)
        for (versement, niveau, grandeur, qui), montant in detail_par_annee[exercice].items():
            if versement.startswith("TVA") and grandeur == "montant" and niveau in niveaux:
                recenses[qui] += montant
        if not recenses:
            continue
        _, lues, _, _ = individuels.comptes(fichiers[inscrit["fichier_id"]], referentiel)
        entree = resultat.setdefault((source, exercice), [0, 0, 0.0, 0.0])
        for code, _, valeurs in lues:
            if source == individuels.GFP:
                qui = code
            elif code in OUTRE_MER_INSEE:
                qui = OUTRE_MER_INSEE[code][0 if source == individuels.DEPARTEMENTS else 1]
            else:
                qui = code[1:]
            if variable not in valeurs or qui not in recenses:
                continue
            inscrite, notifiee = valeurs[variable] * 1000, recenses[qui]
            entree[0] += 1
            entree[1] += abs(inscrite - notifiee) < SEUIL_TVA * abs(notifiee)
            entree[2] += notifiee
            entree[3] += inscrite
    return resultat


REGIONS_OFGL = "ofgl.base-regions-consolidee"
PREMIER_EXERCICE_TVA_REGIONS = 2017  # l'année avant la fraction de TVA, que les régions reçoivent depuis 2018


def tva_regions(detail_par_annee):
    """La TVA de chaque région, chaque année depuis 2017, d'après ses comptes : l'agrégat « TVA » de son budget
    principal que publie l'OFGL, la fraction de TVA qu'inscrivent ses comptes individuels (depuis 2019), et la fraction
    compensant la CVAE que donne le REI (depuis 2021) : {exercice: [régions, OFGL, comptes individuels, régions
    comparées aux comptes individuels, proches, REI]}. Les collectivités territoriales uniques, qui reçoivent aussi les
    fractions de leur part départementale, n'y sont pas."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    agregats = {a["agregat"]: a for a in lire("tables/agregats_ofgl.csv")}
    listes = {(i["source_id"], i["exercice"]): i for i in lire("tables/fichiers_collectivites.csv")
              if i["contenu"] == "collectivites"}
    individuelles = comptes_individuels_retenus()
    referentiel = lire("tables/variables_comptes_individuels.csv")
    resultat = {}
    for (jeu, exercice), inscrit in sorted(montants_retenus().items()):
        if jeu != REGIONS_OFGL or int(exercice) < PREMIER_EXERCICE_TVA_REGIONS or (jeu, exercice) not in listes:
            continue
        fiches, _ = ofgl.collectivites(fichiers[listes[(jeu, exercice)]["fichier_id"]])
        regions = {s: f["reg_code"] for s, f in fiches.items() if f.get("categ") != "CTU"}
        tva = {regions[s]: bp for s, agregat, bp, *_ in ofgl.montants(fichiers[inscrit["fichier_id"]], agregats)
               if s in regions and agregats[agregat]["concept_id"] == "COMPTES_LOCAUX.TVA"}
        entree = resultat[exercice] = [len(regions), sum(tva.values()), 0.0, 0, 0, 0.0]
        recense = collections.defaultdict(float)
        for (versement, niveau, grandeur, qui), montant in detail_par_annee.get(exercice, {}).items():
            if versement.startswith("TVA") and niveau == "region" and grandeur == "montant":
                recense[qui] += montant
        entree[5] = sum(recense.values())
        lue = individuelles.get((individuels.REGIONS, exercice))
        if lue is None:
            continue
        _, comptes, _, _ = individuels.comptes(fichiers[lue["fichier_id"]], referentiel)
        for code, _, valeurs in comptes:
            qui = OUTRE_MER_INSEE[code][1] if code in OUTRE_MER_INSEE else code[1:]
            if "f1rftva" not in valeurs or qui not in tva:
                continue
            inscrite = valeurs["f1rftva"] * 1000
            entree[2] += inscrite
            entree[3] += 1
            entree[4] += abs(inscrite - tva[qui]) < SEUIL_TVA * abs(tva[qui]) if tva[qui] else inscrite == 0
    return resultat


def subventions_par_annee(listes):
    """Les subventions d'investissement de l'État, d'après la copie la plus récente de chaque exercice de la liste de la
    DGCL : ({exercice: {dotation: [projets, bénéficiaires, montant]}}, {exercice: inscription},
    {exercice: {type de bénéficiaire: [projets, montant]}}, contrôles des communes par année, détails par contrôle)."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    retenues = {}
    for i in lire("tables/fichiers_subventions.csv"):
        if i["exercice"] not in retenues or i["version"] > retenues[i["exercice"]]["version"]:
            retenues[i["exercice"]] = i
    par_dotation, par_type, controles = {}, {}, {}
    details = {"conflits": [], "noms": [], "repetitions": [], "depassements": []}
    referentiel = lire("tables/dispositifs_subventions.csv")
    for exercice, inscrit in sorted(retenues.items()):
        _, lignes = subventions.projets(fichiers[inscrit["fichier_id"]], referentiel)
        dotations = collections.defaultdict(lambda: [0, set(), decimal.Decimal(0)])
        types = collections.defaultdict(lambda: [0, decimal.Decimal(0)])
        fiches = listes.get((COMMUNES, exercice), {})
        effectifs, engagements = collections.Counter(), decimal.Decimal(0)
        for numero, l, etat, siren_attendu, insee_attendu, autre, premiere in subventions.controles_projets(lignes, fiches):
            montant = l["montant"] or decimal.Decimal(0)
            effectifs[etat] += 1
            depassement = subventions.depasse_cout(l)
            projet = {"exercice": exercice, "fichier_id": inscrit["fichier_id"], "ligne_source": numero,
                      "dispositif": l["dispositif"], "nom_declare": l["beneficiaire_nom"],
                      "code_insee": l["beneficiaire_code_insee"], "siren": l["beneficiaire_siren"],
                      "subvention_euros": l["montant"]}
            if etat == "conflit":
                engagements += montant
                details["conflits"].append(dict(projet, intitule=l["intitule"], siren_selon_insee=siren_attendu,
                                                 nom_selon_insee=fiches[siren_attendu]["lbudg"],
                                                 insee_selon_siren=insee_attendu,
                                                 nom_selon_siren=fiches[l["beneficiaire_siren"].strip()]["lbudg"]))
            if autre:
                details["noms"].append(dict(projet, departement=l["beneficiaire_dep"],
                                             nom_selon_codes=fiches[siren_attendu]["lbudg"], siren_selon_nom=autre,
                                             insee_selon_nom=fiches[autre]["insee"], nom_ofgl=fiches[autre]["lbudg"]))
            if premiere is not None:
                details["repetitions"].append(dict(projet, repetition_de=premiere, cout_ht_euros=l["cout"]))
            if depassement:
                details["depassements"].append(dict(projet, cout_ht_euros=l["cout"]))
            entree = dotations[l["dispositif"]]
            entree[0] += 1
            if l["cle"]:
                entree[1].add(l["cle"])
            entree[2] += montant
            genre = types[l["beneficiaire_type"] or "non précisé"]
            genre[0] += 1
            genre[1] += montant
        par_dotation[exercice] = {d: [n, len(b), float(m)] for d, (n, b, m) in dotations.items()}
        par_type[exercice] = {g: [n, float(m)] for g, (n, m) in types.items()}
        controles[exercice] = effectifs, engagements
    return par_dotation, retenues, par_type, controles, details


def partie_subventions(listes):
    """Les subventions d'investissement que l'État accorde aux collectivités au titre de la DETR, de la DSIL, de la DPV
    et de la DSID, projet par projet, d'après la DGCL."""
    par_dotation, retenues, par_type, controles, details = subventions_par_annee(listes)
    if not par_dotation:
        return [], details
    libelles = {d["dispositif"]: d["libelle"] for d in lire("tables/dispositifs_subventions.csv")}
    dotations = sorted({d for e in par_dotation.values() for d in e}, key=lambda d: (d.split()[0], d))
    exercices = sorted(par_dotation)
    lignes = ["### Les subventions d'investissement de l'État", "",
              "L'État subventionne aussi les investissements des collectivités, projet par projet : la dotation "
              "d'équipement des territoires ruraux (DETR), la dotation de soutien à l'investissement local (DSIL), avec "
              "ses enveloppes exceptionnelle (2020 et 2021) et de rénovation thermique (2021), la dotation politique "
              "de la ville (DPV) et la dotation de soutien à l'investissement des départements (DSID), toutes du "
              "programme 119. La DGCL publie chaque année la liste des projets subventionnés, depuis 2018 : le "
              "bénéficiaire, l'intitulé du projet, son coût hors taxe et la subvention accordée. Ce sont des "
              "engagements : l'exercice est celui de l'engagement de la subvention, que l'État paie ensuite au fil des "
              "travaux, si bien que les comptes des collectivités ne la reçoivent pas la même année. La base lit ces "
              "listes dans leurs copies (outils/importer_subventions.py, table subventions_investissement).", "",
              "Subventions accordées chaque année, en millions d'euros :", "",
              "| Exercice | " + " | ".join(dotations) + " | Total | Projets | Bénéficiaires |",
              "|---|" + "---|" * (len(dotations) + 3)]
    for e in exercices:
        cellules = [fr(par_dotation[e][d][2] / 1e6, 1) if d in par_dotation[e] else "—" for d in dotations]
        total = sum(v[2] for v in par_dotation[e].values())
        lignes.append(f"| {e} | " + " | ".join(cellules) + f" | {fr(total / 1e6, 1)} | {fr(int(retenues[e]['projets']), 0)} "
                      f"| {fr(int(retenues[e]['beneficiaires']), 0)} |")
    lignes += ["", "Les dotations : " + " ; ".join(f"{d}, {libelles[d][0].lower() + libelles[d][1:]}" for d in dotations)
               + ". La colonne « Bénéficiaires » compte les codes distincts déclarés avant contrôle, en retenant "
               "le code Insee d'une commune, à défaut le numéro Siren.", "",
               "Ce que la source donne mal, que l'import compte sans le corriger : un bénéficiaire qu'aucun code ne "
               "désigne, une subvention ou un coût absent ou illisible (le projet compte alors pour zéro dans les "
               "totaux s'il n'a pas de subvention lisible), une subvention qui dépasse le coût du projet.", "",
               "| Exercice | Version | Projets | Sans bénéficiaire désigné | Montant illisible | Subvention supérieure "
               "au coût |", "|---|---|---|---|---|---|"]
    for e in exercices:
        r = retenues[e]
        lignes.append(f"| {e} | {r['version']} | {fr(int(r['projets']), 0)} | {fr(int(r['sans_beneficiaire']), 0)} | "
                      f"{fr(int(r['montants_illisibles']), 0)} | {fr(int(r['depassements']), 0)} |")
    lignes += ["", "Le [détail des dépassements](subventions_depassements.csv) donne le coût hors taxe et la "
               "subvention de chaque projet concerné.", "",
               "#### Vérification des communes bénéficiaires", "",
               "Pour chaque projet de type « commune », on recherche le code Insee et le numéro Siren dans la "
               "liste des communes de l'OFGL du même exercice. Il y a conflit si les deux codes désignent chacun "
               "une commune différente sans ambiguïté. Les autres types de bénéficiaires sont hors de ce contrôle.", "",
               "| Exercice | Projets communaux | Codes concordants | Incomplets | Inconnus | Ambigus | Sans liste "
               "OFGL | Conflits | Engagements en conflit (€) |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for e, (effectifs, engagements) in controles.items():
        nombres = [effectifs.total() - effectifs["hors_champ"]]
        nombres += [effectifs[k] for k in ("concordant", "incomplet", "inconnu", "ambigu", "sans_referentiel", "conflit")]
        lignes.append(f"| {e} | " + " | ".join(fr(n, 0) for n in nombres) + f" | {fr(engagements, 2)} |")
    lignes += ["", "Une paire incomplète comporte un code absent ou mal formé. Un code inconnu est absent de la "
               "liste et un code ambigu y correspond à plusieurs communes. Les montants lisibles restent tous dans "
               "les totaux. En cas de conflit ou d'ambiguïté, la base conserve les deux codes et laisse la clé "
               "`beneficiaire` vide. Seul l'état `concordant` confirme la correspondance des deux codes.", "",
               "Le [détail des conflits](subventions_conflits.csv) permet de retrouver chaque projet dans la copie "
               "de la DGCL. Le numéro de ligne compte les enregistrements CSV à partir de 1 pour l'en-tête. "
               "Ces écarts portent sur l'identité du bénéficiaire et ne prouvent aucune perte d'argent.", "",
               "#### Noms à vérifier et lignes répétées", "",
               "Même si les codes concordent, le [nom déclaré](subventions_noms.csv) peut correspondre à une autre "
               "commune. On signale seulement une correspondance unique dans la liste OFGL du même exercice et du "
               "même département, lorsque les deux sources s'accordent sur ce département. On neutralise la casse, "
               "les accents, les ligatures, la ponctuation, les espaces multiples et les préfixes « commune », "
               "« commune de » et « commune d' ». Ce rapprochement ne change aucune attribution.", "",
               "Pour tous les types de bénéficiaires, le [détail des répétitions](subventions_repetitions.csv) "
               "relie chaque ligne identique sur les douze champs bruts à sa première apparition dans le fichier. "
               "Seules les occurrences après la première figurent dans les colonnes des répétitions. Une répétition "
               "ne prouve pas un double paiement. Les contrôles peuvent se recouper et les totaux conservent "
               "toutes les lignes.", "",
               "| Exercice | Noms à vérifier | Engagements concernés (€) | Répétitions | Engagements répétés (€) |",
               "|---|---:|---:|---:|---:|"]
    for e in exercices + ["Total"]:
        cellules = [e]
        for controle in ("noms", "repetitions"):
            montants = [p["subvention_euros"] for p in details[controle] if e == "Total" or p["exercice"] == e]
            cellules.extend([fr(len(montants), 0), fr(sum(m for m in montants if m is not None), 2)])
        lignes.append("| " + " | ".join(cellules) + " |")
    signalees = collections.Counter((p["fichier_id"], p["ligne_source"])
                                   for projets in details.values() for p in projets)
    multiples = sum(n > 1 for n in signalees.values())
    nombre = sum(int(r["projets"]) for r in retenues.values())
    lignes += ["", f"Sur {fr(nombre, 0)} lignes, **{fr(len(signalees), 0)}** présentent au moins une des quatre "
               "alertes détaillées (conflit de codes, nom à vérifier, répétition ou subvention supérieure au coût). "
               f"Ce chiffre inclut les lignes cumulant plusieurs alertes ({fr(multiples, 0)}).", ""]
    dernier = exercices[-1]
    lignes += [f"Les bénéficiaires de {dernier}, selon leur type dans la source :", "",
               "| Type | Projets | Subventions |", "|---|---|---|"]
    for genre, (n, m) in sorted(par_type[dernier].items(), key=lambda e: -e[1][1]):
        lignes.append(f"| {genre} | {fr(n, 0)} | {millions(m)} |")
    lignes.append("")
    return lignes, details


def ecrire_details_subventions(details):
    """Toujours écrire les en-têtes, même quand les alertes d'une édition précédente sont résolues."""
    projet = ["exercice", "fichier_id", "ligne_source", "dispositif", "nom_declare", "code_insee"]
    champs = {
        "conflits": ["siren_selon_insee", "nom_selon_insee", "siren", "insee_selon_siren", "nom_selon_siren", "intitule"],
        "noms": ["siren", "departement", "nom_selon_codes", "insee_selon_nom", "siren_selon_nom", "nom_ofgl"],
        "repetitions": ["siren", "repetition_de", "cout_ht_euros"],
        "depassements": ["siren", "cout_ht_euros"],
    }
    for controle, colonnes in champs.items():
        ecrire(RAPPORT.with_name(f"subventions_{controle}.csv"), projet + colonnes + ["subvention_euros"],
               details[controle], cle=lambda l: (l["exercice"], l["ligne_source"]))


def partie_versements(derniers):
    """Ce que l'État verse à chaque collectivité, d'après le REI : les montants de chaque année, l'équilibre du FNGIR,
    les fractions de TVA d'une année à l'autre, et chaque collectivité contre les comptes de gestion de la DGCL et
    contre ses comptes individuels."""
    par_annee = deja_calcule("versements_par_annee")
    if not par_annee:
        return []
    exercices = [e for e, _, _ in par_annee]
    totaux = {e: t for e, t, _ in par_annee}
    detail = {e: d for e, _, d in par_annee}
    libelles = {v["versement"]: v["libelle"] for v in lire("tables/versements_rei.csv")}
    lignes = ["### Ce que l'État verse à chaque collectivité", "",
              "Le REI donne aussi, chaque année, des montants qui ne sont pas des impôts : les allocations "
              "compensatrices que l'État verse pour les exonérations et abattements qu'il décide, la dotation de "
              "compensation de la réforme de la taxe professionnelle (DCRTP), les reversements et prélèvements du "
              "fonds national de garantie individuelle des ressources (FNGIR), les fractions de TVA que l'État verse "
              "depuis 2021 en compensation de la taxe d'habitation, de la taxe foncière des départements et de la CVAE, "
              "et l'effet du coefficient correcteur, qui compense aux communes la perte de leur taxe d'habitation. Ce "
              "sont les montants d'une collectivité : la base les lit collectivité par collectivité, d'après "
              "tables/variables_versements_rei.csv, et l'import vérifie que le montant d'un groupement, d'un "
              "département ou d'une région est le même sur chacune de ses communes qui le donnent "
              "(outils/versements_rei.py). Dans la métropole du Grand Paris, la DCRTP, le FNGIR et les allocations "
              "compensatrices de CFE sont ceux de chaque établissement public territorial. Le REI ne donne pas les "
              "allocations compensatrices en 2012, ni la fraction de TVA que les régions reçoivent depuis 2018 à la "
              "place de leur dotation globale de fonctionnement.", "",
              "Montants de chaque année, en millions d'euros (fractions de TVA : le montant de l'année, actualisé "
              "depuis 2023 ; prélèvements du coefficient correcteur : négatifs, comme au REI) :", "",
              "| Exercice | " + " | ".join(f for f, _ in FAMILLES_VERSEMENTS) + " | Collectivités |",
              "|---|" + "---|" * (len(FAMILLES_VERSEMENTS) + 1)]
    for e in exercices:
        cellules = []
        for _, motif in FAMILLES_VERSEMENTS:
            montants = [m for (v, _, g), (_, m) in totaux[e].items() if g == "montant" and re.match(motif, v)]
            cellules.append(fr(sum(montants) / 1e6, 1) if montants else "—")
        nombre = sum(n for (_, _, g), (n, _) in totaux[e].items() if g == "montant")
        lignes.append(f"| {e} | " + " | ".join(cellules) + f" | {fr(nombre, 0)} |")
    lignes += ["", "La dernière colonne compte les montants non nuls de l'année : une collectivité en a autant que de "
               "versements qu'elle reçoit.", "",
               f"Détail de {exercices[-1]}, par nature, niveau et grandeur :", "",
               "| Versement | Niveau | Grandeur | Collectivités | Montant |", "|---|---|---|---|---|"]
    for (v, n, g), (nombre, montant) in sorted(totaux[exercices[-1]].items()):
        lignes.append(f"| {libelles.get(v, v)} | {NIVEAUX_LISIBLES[n]} | {GRANDEURS_LISIBLES[g]} | {fr(nombre, 0)} | "
                      f"{millions(montant)} |")
    # Le FNGIR reverse ce qu'il prélève.
    lignes += ["", "Le FNGIR reverse aux collectivités que la réforme de la taxe professionnelle a appauvries ce qu'il "
               "prélève sur celles qu'elle a enrichies : chaque année, ses prélèvements doivent égaler ses "
               "reversements.", "", "| Exercice | Prélèvements | Reversements | Écart (reversements − prélèvements) |",
               "|---|---|---|---|"]
    for e in exercices:
        prel, rev = (sum(m for (v, _, g), (_, m) in totaux[e].items() if v == f"FNGIR_{x}" and g == "montant")
                     for x in ("PRELEVEMENT", "REVERSEMENT"))
        lignes.append(f"| {e} | {millions(prel)} | {millions(rev)} | {ecart_lisible(rev - prel, 'euros')} |")
    # Les fractions de TVA d'une année à l'autre.
    identites = collections.defaultdict(lambda: [set(), 0, 0, None])
    for precedente, e in zip(exercices, exercices[1:]):
        for (v, n, g, qui), definitif in detail[e].items():
            if g != "definitif_precedent":
                continue
            # En 2022, le REI ne disait pas ce que compensait la fraction de TVA d'un département, d'un groupement,
            # d'une région ou de la Ville de Paris : chacun n'en recevait qu'une.
            verse = detail[precedente].get((v, n, "montant", qui), detail[precedente].get(("TVA", n, "montant", qui), 0.0))
            solde = detail[e].get((v, n, "solde_precedent", qui), 0.0)
            entree = identites[(v, n)]
            entree[0].add(e)
            ecart = definitif - verse - solde
            if depasse(ecart, 1.5):
                entree[2] += 1
                if entree[3] is None or abs(ecart) > abs(entree[3][0]):
                    entree[3] = (ecart, qui, e)
            else:
                entree[1] += 1
    if identites:
        lignes += ["", "Depuis 2023, le REI donne pour chaque fraction de TVA le montant actualisé de l'année, le "
                   "montant définitif de l'année précédente et le solde qui en résulte : le montant définitif doit "
                   "égaler le montant actualisé que donnait le REI de l'année précédente, plus le solde, à l'euro "
                   "près (chacun des trois montants est arrondi à l'euro). Pour 2022, le montant de l'année est la "
                   "fraction de TVA de la collectivité, dont le REI ne disait pas ce qu'elle compensait.", "",
                   "| Versement | Niveau | Exercices | Égaux | En écart | Plus grand écart (définitif − actualisé − solde) |",
                   "|---|---|---|---|---|---|"]
        for (v, n), (annees, egaux, ecarts, pire) in sorted(identites.items()):
            texte = f"{ecart_lisible(pire[0], 'euros')} : {pire[1]}, {pire[2]}" if pire else "aucun"
            lignes.append(f"| {libelles.get(v, v)} | {NIVEAUX_LISIBLES[n]} | {plage(annees)} | {fr(egaux, 0)} | "
                          f"{fr(ecarts, 0)} | {texte} |")
    # Les comptes de gestion de la DGCL.
    dgcl = versements_dgcl(derniers, detail)
    if dgcl:
        annees_dgcl = sorted({k[7] for k in derniers if k[0] in SOURCES_DGCL and k[7] in detail})
        lignes += ["", "Les comptes de gestion de chaque département et de chaque région que publie la DGCL (« Les "
                   f"finances des départements », « Les finances des régions », {plage(annees_dgcl)}) donnent, "
                   "collectivité par collectivité, les prélèvements et reversements du FNGIR (tableau T07) et les "
                   "péréquations et compensations fiscales des concours de l'État (tableau T04.2), que forment pour "
                   "l'essentiel la DCRTP et les allocations compensatrices. Ils se comparent au REI de la même année, "
                   "à l'arrondi près ; la DGCL réunit ce que le REI distingue : la Ville de Paris, commune et "
                   "département, la métropole de Lyon, groupement et département, les deux départements alsaciens "
                   "dans la Collectivité européenne d'Alsace, et, dans les collectivités de Corse, de Martinique et de "
                   "Guyane, les parts du département et de la région. Les péréquations et compensations fiscales "
                   "comprennent d'autres dotations que celles du REI : un écart y est attendu.", "",
                   "| Comparaison | Publication | Collectivités comparées | Égales | Écart de moins de 1 % | Au-delà | "
                   "DGCL | REI | Plus grand écart (REI − DGCL) |", "|---|---|---|---|---|---|---|---|---|"]
        for (nom, publication), (n, egales, proches, loin, publie, recense, pire) in sorted(
                dgcl.items(), key=lambda e: ([c[0] for c in COMPARAISONS_DGCL].index(e[0][0]), e[0][1])):
            texte = f"{ecart_lisible(pire[0], 'euros')} : {pire[1]}, {pire[2]}" if pire else "aucun"
            lignes.append(f"| {nom} | {publication} | {fr(n, 0)} | {fr(egales, 0)} | {fr(proches, 0)} | {fr(loin, 0)} | "
                          f"{millions(publie)} | {millions(recense)} | {texte} |")
    # Les comptes individuels de la DGFiP.
    individuelles = versements_individuels(detail)
    if individuelles:
        lignes += ["", "Les fractions de TVA que le REI donne pour l'année (le montant actualisé depuis 2023) contre "
                   "celles que chaque collectivité inscrit à ses comptes, d'après ses comptes individuels (section "
                   "13) : l'État verse chaque mois un douzième du montant prévu, puis régularise l'année suivante ; un "
                   f"écart de quelques pour cent est donc attendu. Sont dites proches les fractions à moins de "
                   f"{fr(100 * SEUIL_TVA, 0)} % l'une de l'autre.", "",
                   "| Niveau | Exercice | Collectivités comparées | Proches | REI | Comptes | Écart (comptes − REI) |",
                   "|---|---|---|---|---|---|---|"]
        for (source, e), (n, proches, notifiee, inscrite) in sorted(individuelles.items()):
            lignes.append(f"| {NIVEAUX_INDIVIDUELS[source]} | {e} | {fr(n, 0)} | {fr(proches, 0)} | {millions(notifiee)} | "
                          f"{millions(inscrite)} | {pour_cent((inscrite - notifiee) / notifiee) if notifiee else '—'} |")
    # La TVA des régions.
    regions = tva_regions(detail)
    if regions:
        lignes += ["", "Depuis 2018, les régions reçoivent une fraction de TVA à la place de leur dotation globale de "
                   "fonctionnement, et depuis 2021 une autre, à la place de leur part de CVAE. Le REI ne donne que la "
                   "seconde : la première se lit dans les comptes de chaque région, l'agrégat « TVA » de son budget "
                   "principal que publie l'OFGL (section 7) et la fraction de TVA de ses comptes individuels (section "
                   "13, depuis 2019). Ce qui reste de l'agrégat de l'OFGL une fois ôtée la fraction compensant la CVAE "
                   "est, pour l'essentiel, la fraction qui remplace la dotation globale de fonctionnement. Régions "
                   "seules, hors collectivités territoriales uniques ; sont dites proches les fractions des comptes "
                   f"individuels à moins de {fr(100 * SEUIL_TVA, 0)} % de l'agrégat de l'OFGL.", "",
                   "| Exercice | Régions | TVA (OFGL) | Comptes individuels | Régions comparées | Proches | "
                   "Dont compensation de la CVAE (REI) | Reste : à la place de la DGF |", "|---|---|---|---|---|---|---|---|"]
        for e, (n, publie, inscrite, comparees, proches, recense) in sorted(regions.items()):
            lignes.append(f"| {e} | {fr(n, 0)} | {millions(publie)} | {millions(inscrite) if comparees else '—'} | "
                          f"{fr(comparees, 0) if comparees else '—'} | {fr(proches, 0) if comparees else '—'} | "
                          f"{millions(recense) if recense else '—'} | {millions(publie - recense)} |")
    lignes.append("")
    return lignes


def liste_de_fonctions(fonctions):
    """« ensemble », « GF01 et GF04 », ou « ensemble, 10 divisions et 42 groupes »."""
    if fonctions == {""}:
        return "ensemble"
    nommees = sorted(fonctions - {""})
    if len(nommees) <= 3:
        noms = (["ensemble"] if "" in fonctions else []) + nommees
        return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]
    divisions = sum(1 for f in nommees if len(f) == 4)
    parties = (["ensemble"] if "" in fonctions else []) + [f"{n} {nom}{'s' if n > 1 else ''}" for n, nom in
                                                            ((divisions, "division"), (len(nommees) - divisions, "groupe")) if n]
    return parties[0] if len(parties) == 1 else ", ".join(parties[:-1]) + " et " + parties[-1]


# Ce que la base couvre des unités publiques : les décomptes officiels contre les unités dont elle a les comptes un à
# un, que donnent les listes des jeux de l'OFGL (leurs numéros Siren distincts, le jeu des SDIS et celui des centres
# d'action sociale étant publiés budget par budget). Chaque catégorie de la DGCL se compare aux unités de l'exercice
# qui y correspondent : (catégorie, périmètre, [(jeu, fiches retenues)], unités retenues).
UNITES_DGCL, UNITES_ODAL = "dgcl.collectivites-locales-en-chiffres", "insee.liste-odal"
NOMBRE_1ER_JANVIER, NOMBRE_DANS_LE_CHAMP = "UNITES_PUBLIQUES.NOMBRE_1ER_JANVIER", "UNITES_PUBLIQUES.NOMBRE_DANS_LE_CHAMP"
CCAS, EPL = "ofgl.base-ccas-cias", "ofgl.base-epl-consolidee"
MDPH_SYNDICATS, MDPH_EPL = "Maison départementale des personnes handicapées (MDPH)", "GIP - MDPH"
COUVERTURE_DGCL = [
    ("Communes", "COMMUNES", [(COMMUNES, lambda f: True)], "le jeu des communes, Ville de Paris comprise"),
    ("Départements", "CONSEILS_DEPARTEMENTAUX", [(DEPARTEMENTS, lambda f: f.get("categ") == "DEPT")],
     "la catégorie « DEPT » du jeu des départements, qui comprend le Département de Mayotte"),
    ("Régions", "CONSEILS_REGIONAUX", [(REGIONS, lambda f: f.get("categ") == "REG")],
     "la catégorie « REG » du jeu des régions"),
    ("Collectivités à statut particulier", "COLLECTIVITES_STATUT_PARTICULIER",
     [(REGIONS, lambda f: f.get("categ") == "CTU"), (GFP, lambda f: f.get("categ") == "ML")],
     "les collectivités territoriales uniques du jeu des régions (Corse, Martinique, Guyane) et la métropole de Lyon ; "
     "le Département de Mayotte est compté avec les départements"),
    ("Groupements à fiscalité propre", "GFP", [(GFP, lambda f: f.get("categ") == "GFP")],
     "la catégorie « GFP » du jeu des groupements, sans la métropole de Lyon ni les établissements publics territoriaux"),
    ("Syndicats", "SYNDICATS", [(SYNDICATS, lambda f: f.get("categorie_synd") != MDPH_SYNDICATS),
                                (GFP, lambda f: f.get("categ") == "EPT")],
     "le jeu des syndicats sans les maisons départementales des personnes handicapées, et les établissements publics "
     "territoriaux du jeu des groupements, que la DGCL compte parmi les syndicats")]
COUVERTURE_ODAL = {
    "ODAL_SDIS": ([(SDIS, lambda f: True)], "le jeu des SDIS"),
    "ODAL_CCAS": ([(CCAS, lambda f: True)], "le jeu des centres d'action sociale : centres communaux et intercommunaux, et "
                                            "celui de la Ville de Paris"),
    "ODAL_MDPH": ([(SYNDICATS, lambda f: f.get("categorie_synd") == MDPH_SYNDICATS),
                   (EPL, lambda f: f.get("categorie_epl_abr") == MDPH_EPL)],
                  "les maisons départementales des personnes handicapées des jeux des syndicats et des établissements "
                  "publics locaux")}
EPL_HORS_MDPH = [(EPL, lambda f: f.get("categorie_epl_abr") != MDPH_EPL)]
# Les périmètres des autres normes qui décrivent un sous-secteur sans être rangés sous lui : l'État des lois de finances et
# de ses comptes annuels, les ensembles des comptes de la sécurité sociale présentés au Parlement.
AUTRES_PERIMETRES = {"S13111": ("ETAT_LF", "ETAT_CGE"), "S13112": ("OPERATEURS_ETAT",),
                     "S1314": ("ROBSS", "ROBSS_FSV", "SECU_LFSS")}


def sirens(listes, exercice, jeux):
    """Les numéros Siren distincts des fiches retenues de jeux de l'OFGL pour un exercice ; None s'il manque un jeu."""
    retenus = set()
    for jeu, retenue in jeux:
        if (jeu, exercice) not in listes:
            return None
        retenus |= {f["siren"] for f in listes[(jeu, exercice)].values() if retenue(f)}
    return retenus


def nombre_officiel(derniers, source, concept, perimetre, periode):
    ligne = derniers.get((source, "FR", perimetre, concept, "", "", "NOMBRE", periode))
    return round(float(ligne["valeur"])) if ligne else None


def officiel_contre_base(officiel, base):
    """« 34 935 / 34 932 (−3) » : le décompte officiel, les unités de la base, et leur écart s'il y en a un."""
    texte = f"{'—' if officiel is None else fr(officiel, 0)} / {'—' if base is None else fr(len(base), 0)}"
    return texte + (f" ({fr(len(base) - officiel, 0, True)})" if None not in (officiel, base) and len(base) != officiel
                    else "")


def noms_compacts(noms):
    """Des noms de sources d'un producteur : « bdm-dette-trim-apu, t3101 à t3105, t3203 » ; au-delà de quinze, leur nombre,
    le premier et le dernier."""
    noms = sorted(noms)
    if len(noms) > 15:
        return f"{len(noms)} sources ({noms[0]} … {noms[-1]})"
    suites, autres = [], [n for n in noms if not re.fullmatch(r"t[0-9]{4}", n)]
    for n in sorted(int(n[1:]) for n in noms if re.fullmatch(r"t[0-9]{4}", n)):
        if suites and n == suites[-1][-1] + 1:
            suites[-1].append(n)
        else:
            suites.append([n])
    return ", ".join(autres + [f"t{s[0]} à t{s[-1]}" if len(s) >= 3 else ", ".join(f"t{n}" for n in s) for s in suites])


def sources_du_sous_secteur(derniers, perimetre, autres=()):
    """Les sources dont des chiffres portent sur le sous-secteur, sur un périmètre qu'il contient ou sur l'un des
    `autres`, hors décomptes d'unités, groupées par producteur : « insee : t3204, t7304 ; senat : 22 sources (pjl06-051 …
    tas22-018) »."""
    parents = {p["id"]: p["parent_id"] for p in lire("tables/perimetres.csv")}

    def dedans(p):
        while p:
            if p == perimetre or p in autres:
                return True
            p = parents.get(p)
        return False

    par_producteur = collections.defaultdict(set)
    for k in derniers:
        if not k[3].startswith("UNITES_PUBLIQUES.") and dedans(k[2]):
            producteur, nom = k[0].split(".", 1)
            par_producteur[producteur].add(nom)
    return " ; ".join(f"{p} : {noms_compacts(n)}" for p, n in sorted(par_producteur.items()))


def partie_organismes(derniers, listes):
    inscrits = lire("tables/organismes.csv")
    annees_dgcl = sorted({k[7] for k in derniers if k[0] == UNITES_DGCL and k[3] == NOMBRE_1ER_JANVIER})
    annees_odal = sorted({k[7] for k in derniers if k[0] == UNITES_ODAL and k[3] == NOMBRE_DANS_LE_CHAMP})
    if not (inscrits or annees_dgcl or annees_odal):
        return []
    par_liste = collections.defaultdict(list)
    for o in inscrits:
        par_liste[(o["annee"], o["fichier_id"])].append(o)
    (annee_odac, _), odac = max(par_liste.items()) if par_liste else ((None, None), [])
    annee = annee_odac or max(annees_odal or annees_dgcl)
    libelles = {p["id"]: p["libelle"] for p in lire("tables/perimetres.csv")}
    jeux_dgcl = [j for _, _, jeux, _ in COUVERTURE_DGCL for j in jeux]
    jeux_odal = [j for jeux, _ in COUVERTURE_ODAL.values() for j in jeux] + EPL_HORS_MDPH
    lignes = ["## 12. Organismes publics : ce que la base couvre", "",
              "Le secteur des administrations publiques, unité par unité, d'après les listes et décomptes officiels : la "
              "liste des organismes divers d'administration centrale (ODAC) et le nombre d'organismes divers "
              "d'administration locale (ODAL) par catégorie, que l'Insee établit pour les comptes nationaux, le nombre de "
              "collectivités territoriales et de groupements au 1er janvier que publie la DGCL. Ils se comparent aux "
              "unités dont la base a les comptes une à une, d'après les listes des jeux de l'OFGL (numéros Siren "
              "distincts). Un écart n'est pas une erreur : un décompte à une date et la liste des comptes d'un exercice "
              "ne retiennent pas toujours les mêmes unités.", "",
              f"### Les sous-secteurs en {annee}", "",
              "| Sous-secteur | Unités selon les décomptes officiels | Unités dont la base a les comptes, une à une | "
              "Sources de la base sur le sous-secteur ou ses parties |", "|---|---|---|---|"]
    collectivites = nombre_officiel(derniers, UNITES_DGCL, NOMBRE_1ER_JANVIER, "COLLECTIVITES_ET_GROUPEMENTS", annee)
    odal = nombre_officiel(derniers, UNITES_ODAL, NOMBRE_DANS_LE_CHAMP, "S13132", annee)
    base_collectivites, base_odal = sirens(listes, annee, jeux_dgcl), sirens(listes, annee, jeux_odal)
    selon_ofgl = f"jeux de l'OFGL, exercice {annee}"
    # Les opérateurs de l'État, dont la plupart sont des ODAC, ont leurs comptes d'autres années (importer_operateurs.py).
    annees_operateurs = sorted({k[7] for k in derniers if k[2].startswith("OPERATEUR_")})
    nombre_operateurs = len({k[2] for k in derniers if k[2].startswith("OPERATEUR_")})
    operateurs = (f" pour {annee} ; {fr(nombre_operateurs, 0)} opérateurs de l'État ou catégories d'opérateurs, la "
                  f"plupart des ODAC, en {' et en '.join(annees_operateurs)}, d'après les annexes budgétaires"
                  if annees_operateurs else "")
    sous_secteurs = [
        ("État (S13111)", "S13111", "l'État",
         "l'État, d'après son budget voté (lois de finances initiales), son budget exécuté et ses comptes annuels "
         "(projets de loi de règlement ou d'approbation des comptes)"),
        ("Organismes divers d'administration centrale (S13112)", "S13112",
         f"{fr(len(odac), 0)} (liste des ODAC, {annee_odac})" if odac else "—", f"aucun{operateurs}"),
        ("Collectivités locales (S13131)", "S13131",
         "—" if collectivites is None else f"{fr(collectivites, 0)} au 1er janvier (DGCL)",
         "—" if base_collectivites is None else f"{fr(len(base_collectivites), 0)} ({selon_ofgl})"),
        ("Organismes divers d'administration locale (S13132)", "S13132",
         "—" if odal is None else f"{fr(odal, 0)} (liste des ODAL)",
         "—" if base_odal is None else f"{fr(len(base_odal), 0)} : SDIS, centres d'action sociale, établissements "
                                       f"publics locaux ({selon_ofgl})"),
        ("Administrations de sécurité sociale (S1314)", "S1314",
         "pas de liste dans la documentation des comptes nationaux de l'Insee",
         "aucune unité individuelle. Les tableaux présentés au Parlement couvrent le régime général, les régimes "
         "obligatoires de base, le FSV, la CADES et le FRR")]
    lignes += [f"| {nom} | {officiel} | {base} | "
               f"{sources_du_sous_secteur(derniers, perimetre, AUTRES_PERIMETRES.get(perimetre, ()))} |"
               for nom, perimetre, officiel, base in sous_secteurs] + [""]
    annees = [a for a in annees_dgcl if sirens(listes, a, jeux_dgcl) is not None]
    if annees:
        lignes += ["### Collectivités territoriales et groupements", "",
                   "Pour chaque catégorie, le nombre que la DGCL décompte au 1er janvier (tableaux 2.2 et 2.5a de « Les "
                   "collectivités locales en chiffres »), puis le nombre d'unités dont la base a les comptes de "
                   "l'exercice, et leur écart.", "",
                   "| Catégorie | " + " | ".join(annees) + " |", "|---|" + "---|" * len(annees)]
        for libelle, perimetre, jeux, _ in COUVERTURE_DGCL + [("Ensemble", "COLLECTIVITES_ET_GROUPEMENTS", jeux_dgcl, "")]:
            lignes.append(f"| {libelle} | " + " | ".join(officiel_contre_base(
                nombre_officiel(derniers, UNITES_DGCL, NOMBRE_1ER_JANVIER, perimetre, a), sirens(listes, a, jeux))
                for a in annees) + " |")
        lignes += ["", "Unités retenues dans la base :", ""]
        lignes += [f"- {libelle} : {retenues}." for libelle, _, _, retenues in COUVERTURE_DGCL] + [""]
    if annees_odal:
        a = max(annees_odal)
        lignes += [f"### Organismes divers d'administration locale en {a}", "",
                   "Pour chaque catégorie de la liste de l'Insee, le nombre de ses organismes, puis celui des unités dont "
                   f"la base a les comptes de l'exercice {a}, pour les catégories que publie un jeu de l'OFGL.", "",
                   "| Catégorie | Organismes (Insee) | Dans la base |", "|---|---|---|"]
        for perimetre in list(organismes.CATEGORIES_ODAL.values()) + ["S13132"]:
            jeux = COUVERTURE_ODAL.get(perimetre, ([],))[0] if perimetre != "S13132" else jeux_odal
            base = sirens(listes, a, jeux) if jeux else None
            libelle = "Ensemble" if perimetre == "S13132" else libelles.get(perimetre, perimetre)
            officiel = nombre_officiel(derniers, UNITES_ODAL, NOMBRE_DANS_LE_CHAMP, perimetre, a)
            lignes.append(f"| {libelle} | {'—' if officiel is None else fr(officiel, 0)} | "
                          f"{'—' if base is None else fr(len(base), 0)} |")
            if perimetre == list(organismes.CATEGORIES_ODAL.values())[-1]:
                epl = sirens(listes, a, EPL_HORS_MDPH)
                lignes.append(f"| Établissements publics locaux (jeu de l'OFGL), hors MDPH | — | "
                              f"{'—' if epl is None else fr(len(epl), 0)} |")
        activites = collections.Counter(f.get("libelle_cacti_simplifie") or "non dite" for f in listes.get((EPL, a), {}).values()
                                        if f.get("categorie_epl_abr") != MDPH_EPL)
        lignes += ["", "Unités retenues dans la base :", ""]
        lignes += [f"- {libelles.get(p, p)} : {retenues}." for p, (_, retenues) in COUVERTURE_ODAL.items()]
        if activites:
            premieres, autres = activites.most_common()[:6], activites.most_common()[6:]
            lignes.append("- Établissements publics locaux : établissements publics administratifs, régies personnalisées "
                          "et groupements d'intérêt public, que l'Insee range dans plusieurs de ses catégories ; par "
                          "activité : " + ", ".join(f"{n.lower()} {fr(c, 0)}" for n, c in premieres)
                          + (f", et {fr(sum(c for _, c in autres), 0)} dans {len(autres)} autres activités" if autres else "")
                          + ".")
        lignes.append("")
    if odac:
        fonctions = {f["id"]: f["libelle"] for f in lire("tables/fonctions.csv")}
        par_fonction = collections.Counter(o["fonction_id"] for o in odac)
        lignes += [f"### Organismes divers d'administration centrale en {annee_odac}", "",
                   f"La liste de l'Insee, que la table des organismes reprend organisme par organisme : "
                   f"{fr(len(odac), 0)} organismes, par fonction (premier niveau de la COFOG). La base n'a les comptes "
                   f"d'aucun d'eux un à un{operateurs}.", "", "| Fonction | Organismes |", "|---|---|"]
        lignes += [f"| {f} {fonctions.get(f, '')} | {fr(n, 0)} |" for f, n in sorted(par_fonction.items())]
        lignes += [f"| Ensemble | {fr(len(odac), 0)} |", ""]
    return lignes


# --- Comptes individuels de la DGFiP -------------------------------------------------------------------------------

def _ci(composante):
    """« -CHARGES_FONCTIONNEMENT » → « -COMPTES_INDIVIDUELS.CHARGES_FONCTIONNEMENT »."""
    signe = composante[0] if composante[0] in "-?!" else ""
    return signe + "COMPTES_INDIVIDUELS." + composante.lstrip("-?!")


# Identités que les maquettes des comptes individuels énoncent dans leurs libellés (« Résultat comptable = A - B = R »,
# « Résultat d'ensemble = R - E »…) : jusqu'en 2024, le besoin de financement de la section d'investissement (E) est le
# besoin résiduel (D − C) plus le solde des opérations pour compte de tiers ; la maquette de 2025, qui ne donne plus le
# besoin résiduel, le dit égal à D − C (« ! » : cette identité-là ne s'applique pas quand le besoin résiduel est
# publié). La capacité d'autofinancement nette l'est « du remboursement en capital des emprunts ».
IDENTITES_INDIVIDUELLES = [(_ci(t), [_ci(c) for c in cs]) for t, cs in [
    ("RESULTAT_COMPTABLE", ["PRODUITS_FONCTIONNEMENT", "-CHARGES_FONCTIONNEMENT"]),
    ("BESOIN_FINANCEMENT_RESIDUEL", ["EMPLOIS_INVESTISSEMENT", "-RESSOURCES_INVESTISSEMENT"]),
    ("BESOIN_FINANCEMENT_INVESTISSEMENT", ["BESOIN_FINANCEMENT_RESIDUEL", "SOLDE_OPERATIONS_TIERS"]),
    ("BESOIN_FINANCEMENT_INVESTISSEMENT", ["EMPLOIS_INVESTISSEMENT", "-RESSOURCES_INVESTISSEMENT",
                                           "!BESOIN_FINANCEMENT_RESIDUEL"]),
    ("RESULTAT_ENSEMBLE", ["RESULTAT_COMPTABLE", "-BESOIN_FINANCEMENT_INVESTISSEMENT"]),
    ("CAF_NETTE", ["CAF", "-REMBOURSEMENTS_EMPRUNTS_DETTES"])]]
NIVEAUX_INDIVIDUELS = {individuels.COMMUNES: "communes", individuels.GFP: "groupements à fiscalité propre",
                       individuels.DEPARTEMENTS: "départements et collectivités territoriales uniques",
                       individuels.REGIONS: "régions"}
# Les comptes de l'OFGL auxquels se comparent ceux de chaque niveau : son jeu, et son montant, celui du budget principal
# (0), ou, pour les groupements, que la DGFiP donne budgets annexes compris, le montant consolidé (3). Les collectivités
# territoriales uniques, que les comptes individuels rangent parmi les départements, sont dans le jeu des régions de
# l'OFGL.
RAPPROCHEMENTS_OFGL = {individuels.COMMUNES: ("ofgl.base-communes-consolidee", 0),
                       individuels.GFP: ("ofgl.base-gfp-consolidee", 3),
                       individuels.DEPARTEMENTS: ("ofgl.base-departements-consolidee", 0),
                       individuels.REGIONS: ("ofgl.base-regions-consolidee", 0)}
# Les codes de département et de région de la DGFiP outre-mer, et ceux de l'Insee et de l'OFGL ; les codes de région
# des collectivités territoriales uniques de Guyane, de Martinique et de Corse (« 02A » depuis 2018), à défaut d'un
# département de même code.
OUTRE_MER_INSEE = {"101": ("971", "01"), "102": ("973", "03"), "103": ("972", "02"), "104": ("974", "04"),
                   "106": ("976", "06")}
CTU_INDIVIDUELLES = {"102": "03", "103": "02", "02A": "94"}
# Agrégats de même intitulé, ou de même objet, des deux publications : (concept des comptes individuels, concept des
# comptes locaux). Elles sont établies d'après les mêmes comptes de gestion ; l'OFGL définit ses agrégats compte par
# compte, en opérations réelles et hors gestion active de la dette (définitions de la DGCL), quand la maquette de la
# DGFiP ne dit pas les siens.
PAIRES_OFGL = [(_ci(i), "COMPTES_LOCAUX." + o) for i, o in [
    ("CHARGES_PERSONNEL", "FRAIS_PERSONNEL"), ("ACHATS_CHARGES_EXTERNES", "ACHATS_CHARGES_EXTERNES"),
    ("CHARGES_FINANCIERES", "CHARGES_FINANCIERES"), ("DGF", "DGF"), ("PRODUITS_SERVICES_DOMAINE", "VENTES_BIENS_SERVICES"),
    ("FCTVA", "FCTVA"), ("IMPOTS_LOCAUX", "IMPOTS_LOCAUX"), ("AUTRES_IMPOTS_TAXES", "AUTRES_IMPOTS_TAXES"),
    ("FISCALITE_REVERSEE", "FISCALITE_REVERSEE"), ("TICPE", "TICPE"), ("CVAE", "CVAE"),
    ("PRODUITS_FONCTIONNEMENT_CAF", "REC_FONCTIONNEMENT"), ("CHARGES_FONCTIONNEMENT_CAF", "DEP_FONCTIONNEMENT"),
    ("EXCEDENT_BRUT_FONCTIONNEMENT", "EPARGNE_GESTION_COURANTE"), ("CAF", "EPARGNE_BRUTE"), ("CAF_NETTE", "EPARGNE_NETTE"),
    ("DEPENSES_EQUIPEMENT", "DEPENSES_EQUIPEMENT"), ("SUBVENTIONS_EQUIPEMENT_VERSEES", "SUBVENTIONS_EQUIPEMENT_VERSEES"),
    ("EMPRUNTS_DETTES_ASSIMILEES", "EMPRUNTS"), ("REMBOURSEMENTS_EMPRUNTS_DETTES", "REMBOURSEMENTS_DETTE"),
    ("ANNUITE_DETTE", "ANNUITE_DETTE_CHARGES_FINANCIERES"), ("ENCOURS_DETTE", "DETTE"),
    ("ENCOURS_DETTES_BANCAIRES", "DETTE_BANCAIRE"), ("FONDS_ROULEMENT", "FONDS_ROULEMENT")]]


def formule(total, parties):
    """Les parties d'une identité des comptes individuels, avec leurs signes : « PRODUITS_FONCTIONNEMENT −
    CHARGES_FONCTIONNEMENT »."""
    for t, composantes in IDENTITES_INDIVIDUELLES:
        signes = [("−" if c.startswith("-") else "+", c.lstrip("-?")) for c in composantes if not c.startswith("!")]
        if t == total and tuple(c for _, c in signes) == parties:
            texte = " ".join(f"{s} {c.removeprefix('COMPTES_INDIVIDUELS.')}" for s, c in signes)
            return texte[2:] if texte.startswith("+ ") else texte
    return " + ".join(parties)


def comptes_individuels_retenus():
    """{(source, exercice): inscription} : la copie de comptes la plus récente de chaque exercice de chaque niveau."""
    retenus = {}
    for i in lire("tables/fichiers_comptes_individuels.csv"):
        cle = (i["source_id"], i["exercice"])
        if i["contenu"] == "comptes" and (cle not in retenus or i["version"] > retenus[cle]["version"]):
            retenus[cle] = i
    return retenus


def uniques(fiches, champ, filtre=lambda f: True):
    """{code: siren} des collectivités d'une liste de l'OFGL, pour les codes qu'une seule porte."""
    par_code = collections.defaultdict(list)
    for siren, f in fiches.items():
        if filtre(f):
            par_code[f.get(champ, "")].append(siren)
    return {code: s[0] for code, s in par_code.items() if len(s) == 1}


def rapprochement(listes, source, exercice):
    """{collectivité des comptes individuels: (jeu de l'OFGL, siren)} pour un niveau et un exercice : une commune par son
    code Insee, un groupement par son numéro Siren, un département par son code (« 001 » → « 01 », « 101 » → « 971 »),
    ou, à défaut, une collectivité territoriale unique par son code de région, une région par le sien (« 011 » → « 11 »).
    Un code que l'OFGL donne à plusieurs collectivités ne se rapproche pas (« 67A », au Bas-Rhin et au Haut-Rhin jusqu'en
    2020)."""
    jeu = RAPPROCHEMENTS_OFGL[source][0]
    fiches = listes.get((jeu, exercice))
    if fiches is None:
        return None
    if source == individuels.COMMUNES:
        return {code: (jeu, s) for code, s in uniques(fiches, "insee").items()}
    if source == individuels.GFP:
        return {s: (jeu, s) for s in fiches}
    regions = listes.get((RAPPROCHEMENTS_OFGL[individuels.REGIONS][0], exercice), {})
    if source == individuels.REGIONS:
        par_region = uniques(regions, "reg_code")
        return lambda code: ((jeu, par_region[r]) if (r := OUTRE_MER_INSEE[code][1] if code in OUTRE_MER_INSEE
                                                      else code[1:]) in par_region else None)
    par_departement = uniques(fiches, "dep_code")
    ctu = uniques(regions, "reg_code", lambda f: f.get("categ") == "CTU")

    def correspondant(code):
        d = OUTRE_MER_INSEE[code][0] if code in OUTRE_MER_INSEE else code[1:]
        if d in par_departement:
            return jeu, par_departement[d]
        if CTU_INDIVIDUELLES.get(code) in ctu:
            return RAPPROCHEMENTS_OFGL[individuels.REGIONS][0], ctu[CTU_INDIVIDUELLES[code]]
        return None
    return correspondant


def montants_ofgl(fichiers, agregats, retenus, jeu, exercice, k, concepts):
    """{siren: {concept: (montant, marge)}} d'un exercice d'un jeu de l'OFGL, pour les concepts demandés et le montant
    de rang `k`, et les concepts que le jeu publie cet exercice ; rien si le jeu n'a pas l'exercice."""
    inscrit = retenus.get((jeu, exercice))
    if inscrit is None:
        return None, set()
    par_siren, publies = collections.defaultdict(dict), set()
    for siren, agregat, *m in ofgl.montants(fichiers[inscrit["fichier_id"]], agregats, marges=True):
        concept = agregats[agregat]["concept_id"]
        if concept in concepts:
            par_siren[siren][concept] = (m[k], m[4 + k])
            publies.add(concept)
    return par_siren, publies


def comptes_individuels_controles(listes):
    """Pour chaque niveau des comptes individuels et chaque exercice, dans sa version la plus récente : le nombre de
    collectivités, de valeurs lues et absentes ; les identités de la maquette, collectivité par collectivité ; et,
    chaque exercice que publie aussi l'OFGL, chaque collectivité rapprochée de la sienne, agrégat par agrégat."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    referentiel = lire("tables/variables_comptes_individuels.csv")
    agregats = {a["agregat"]: a for a in lire("tables/agregats_ofgl.csv")}
    retenus_ofgl = montants_retenus()
    exercices = []  # (source, exercice, collectivités, valeurs lues, valeurs absentes)
    identites = collections.defaultdict(lambda: [0, 0, None])  # (source, total, parties, budget) → [vérifiées, en écart, pire]
    annees_en_ecart = collections.defaultdict(set)  # (source, total, parties, budget) → exercices où l'identité est en écart
    # (source, exercice) → (collectivités, rapprochées, collectivités de l'OFGL qu'aucune ne rejoint)
    rapprochees = {}
    # (source, concept de la DGFiP, concept de l'OFGL) → [comparés, égaux, plus grand écart (écart, collectivité, exercice), exercices]
    comparaisons = collections.defaultdict(lambda: [0, 0, None, set()])
    noms = {}  # (source, exercice, collectivité) → nom, pour les collectivités citées
    concepts_ofgl = {o for _, o in PAIRES_OFGL}
    for (source, exercice), inscrit in sorted(comptes_individuels_retenus().items()):
        _, lues, absentes, decimales = individuels.comptes(fichiers[inscrit["fichier_id"]], referentiel)
        variables = individuels.retenues(source, exercice, referentiel)
        montants_par_variable = {v: l["concept_id"] for v, l in variables.items() if l["grandeur"] == "montant"}
        if len(set(montants_par_variable.values())) != len(montants_par_variable):
            raise SystemExit(f"{source}, {exercice} : deux montants de même concept")
        exercices.append((source, exercice, len(lues), sum(len(v) for _, _, v in lues), absentes))
        correspondant = rapprochement(listes, source, exercice)
        ofgl_par_jeu = {}
        if correspondant is not None:
            k = RAPPROCHEMENTS_OFGL[source][1]
            jeux = {RAPPROCHEMENTS_OFGL[source][0]} | ({RAPPROCHEMENTS_OFGL[individuels.REGIONS][0]}
                                                       if source == individuels.DEPARTEMENTS else set())
            ofgl_par_jeu = {j: montants_ofgl(fichiers, agregats, retenus_ofgl, j, exercice, k, concepts_ofgl) for j in jeux}
        trouves = set()
        avant = {cle: v[1] for cle, v in identites.items() if cle[0] == source}
        for code, fiche, valeurs in lues:
            montants = {montants_par_variable[v]: (m, 0.5 * 10 ** -decimales[v]) for v, m in valeurs.items()
                        if v in montants_par_variable}
            identites_comptables(identites, IDENTITES_INDIVIDUELLES, source, exercice, code, montants,
                                 [("budget principal", 0, 1)])
            if correspondant is None:
                continue
            cible = correspondant(code) if callable(correspondant) else correspondant.get(code)
            if cible is None:
                continue
            jeu, siren = cible
            trouves.add(cible)
            par_siren, publies = ofgl_par_jeu.get(jeu, (None, set()))
            if par_siren is None:
                continue
            for concept_dgfip, concept_ofgl in PAIRES_OFGL:
                if concept_dgfip not in montants or concept_ofgl not in publies:
                    continue
                v, m = montants[concept_dgfip]
                o, mo = par_siren.get(siren, {}).get(concept_ofgl, (0.0, 0.0))
                ecart = 1000 * v - o
                entree = comparaisons[(source, concept_dgfip, concept_ofgl)]
                entree[0] += 1
                entree[3].add(exercice)
                if depasse(ecart, 1000 * m + mo):
                    if entree[2] is None or abs(ecart) > abs(entree[2][0]):
                        entree[2] = (ecart, code, exercice)
                else:
                    entree[1] += 1
        for cle, v in identites.items():
            if cle[0] == source and v[1] > avant.get(cle, 0):
                annees_en_ecart[cle].add(exercice)
        # Le nom des collectivités que citent les plus grands écarts de cet exercice.
        cites = {e[2][1] for cle, e in itertools.chain(identites.items(), comparaisons.items())
                 if cle[0] == source and e[2] is not None and e[2][2] == exercice}
        noms.update({(source, exercice, code): fiche.get("inom") or fiche.get("lbudg") or ""
                     for code, fiche, _ in lues if code in cites})
        if correspondant is not None:
            jeu = RAPPROCHEMENTS_OFGL[source][0]
            sans = {(jeu, s) for s in listes.get((jeu, exercice), {})} - trouves
            if source == individuels.REGIONS:
                sans = {(j, s) for j, s in sans if listes[(j, exercice)][s].get("categ") != "CTU"}
            if source == individuels.DEPARTEMENTS:
                sans = {(j, s) for j, s in sans if listes[(j, exercice)][s].get("categ") == "DEPT"}
            rapprochees[(source, exercice)] = (len(lues), len(trouves), len(sans))
    return exercices, identites, annees_en_ecart, rapprochees, comparaisons, noms


def partie_comptes_individuels(listes):
    exercices, identites, annees_en_ecart, rapprochees, comparaisons, noms = deja_calcule(
        "comptes_individuels_controles", listes)
    if not exercices:
        return []
    lignes = ["## 13. Comptes individuels de la DGFiP", "",
              "Les comptes individuels que la DGFiP publie pour chaque commune depuis 2000, chaque groupement à fiscalité "
              "propre depuis 2007, chaque département et chaque région depuis 2008 : l'analyse des équilibres financiers "
              "fondamentaux du budget principal (budgets annexes compris pour les groupements) et les éléments de la "
              "fiscalité directe locale, en milliers d'euros, dans la version la plus récente de chaque exercice. Une "
              "valeur est exacte à la demi-unité de la dernière décimale que sa variable publie dans l'exercice.", "",
              "| Niveau | Exercices | Collectivités au dernier exercice | Collectivités-exercices | Valeurs lues | "
              "Valeurs absentes |", "|---|---|---|---|---|---|"]
    par_source = collections.defaultdict(list)
    for e in exercices:
        par_source[e[0]].append(e)
    for source, liste in sorted(par_source.items(), key=lambda e: list(NIVEAUX_INDIVIDUELS).index(e[0])):
        dernier = max(liste, key=lambda e: e[1])
        lignes.append(f"| {NIVEAUX_INDIVIDUELS[source]} | {plage([e[1] for e in liste])} | {fr(dernier[2], 0)} | "
                      f"{fr(sum(e[2] for e in liste), 0)} | {fr(sum(e[3] for e in liste), 0)} | "
                      f"{fr(sum(e[4] for e in liste), 0)} |")
    n, faux = sum(v[0] for v in identites.values()), sum(v[1] for v in identites.values())
    lignes += ["", "Identités que les maquettes énoncent, de chaque collectivité : le résultat comptable (R) est la "
               "différence des produits (A) et des charges (B) de fonctionnement ; le besoin de financement de la section "
               "d'investissement (E), jusqu'en 2024, le besoin résiduel (D − C, emplois moins ressources) plus le solde "
               "des opérations pour compte de tiers, et en 2025 D − C ; le résultat d'ensemble, R − E ; la capacité "
               "d'autofinancement nette, la capacité d'autofinancement moins le remboursement des emprunts et dettes "
               f"assimilées. {fr(n, 0)} vérifiées, {fr(n - faux, 0)} justes, {fr(faux, 0)} en écart.", ""]
    lignes += ["| Niveau | Total | Parties | Vérifiées | En écart | Exercices en écart | Plus grand écart |",
               "|---|---|---|---|---|---|---|"]
    rangs = {(t, tuple(c.lstrip("-?") for c in cs if not c.startswith("!"))): i
             for i, (t, cs) in enumerate(IDENTITES_INDIVIDUELLES)}
    for (source, total, parties, _), (verifiees, nombre, pire) in sorted(
            identites.items(), key=lambda e: (list(NIVEAUX_INDIVIDUELS).index(e[0][0]), rangs[e[0][1:3]])):
        texte = "aucun" if pire is None else (f"{fr(pire[0], 2, True)} k€ : {noms.get((source, pire[2], pire[1]), '')} "
                                              f"({pire[1]}), {pire[2]}")
        annees = annees_en_ecart.get((source, total, parties, _))
        lignes.append(f"| {NIVEAUX_INDIVIDUELS[source]} | {total.removeprefix('COMPTES_INDIVIDUELS.')} | "
                      f"{formule(total, parties)} | {fr(verifiees, 0)} | "
                      f"{fr(nombre, 0)} | {plage(sorted(annees)) if annees else 'aucun'} | {texte} |")
    lignes.append("")
    if rapprochees:
        lignes += ["### Les mêmes collectivités dans les comptes de l'OFGL", "",
                   "Chaque exercice que publient aussi les jeux de l'OFGL (section 7), chaque collectivité rapprochée de "
                   "la sienne : une commune par son code Insee, un groupement par son numéro Siren, un département ou une "
                   "région par son code, une collectivité territoriale unique, que l'OFGL range parmi les régions, par son "
                   "code de région. Le budget principal, ou, pour les groupements, le montant consolidé des budgets "
                   "principal et annexes. Un code que l'OFGL donne à plusieurs collectivités ne se rapproche pas : "
                   "jusqu'en 2015, celui de la région qui a absorbé chacune des régions fusionnées en 2016 ; jusqu'en "
                   "2020, « 67A », celui du Bas-Rhin et du Haut-Rhin.", "",
                   "| Niveau | Exercices | Collectivités | Rapprochées | Sans correspondant | Collectivités de l'OFGL sans "
                   "correspondant |", "|---|---|---|---|---|---|"]
        par_source = collections.defaultdict(list)
        for (source, exercice), r in sorted(rapprochees.items()):
            par_source[source].append((exercice, *r))
        for source, liste in sorted(par_source.items(), key=lambda e: list(NIVEAUX_INDIVIDUELS).index(e[0])):
            lignes.append(f"| {NIVEAUX_INDIVIDUELS[source]} | {plage([e[0] for e in liste])} | "
                          f"{fr(sum(e[1] for e in liste), 0)} | {fr(sum(e[2] for e in liste), 0)} | "
                          f"{fr(sum(e[1] - e[2] for e in liste), 0)} | {fr(sum(e[3] for e in liste), 0)} |")
        lignes += ["", "Agrégats de même intitulé, ou de même objet, des deux publications, établies d'après les mêmes "
                   "comptes de gestion. L'OFGL définit les siens compte par compte, en opérations réelles et hors gestion "
                   "active de la dette (définitions de la DGCL) ; les maquettes de la DGFiP ne disent pas les leurs. Un "
                   "agrégat que le jeu de l'OFGL publie pour d'autres collectivités de l'exercice, mais pas pour celle-ci, "
                   "y vaut zéro. La part d'égaux mesure combien les deux définitions se recouvrent.", "",
                   "| Niveau | Comptes individuels | Comptes de l'OFGL | Exercices | Comparés | Égaux à l'arrondi près | "
                   "Part | Plus grand écart (DGFiP − OFGL) |", "|---|---|---|---|---|---|---|---|"]
        for (source, dgfip, ofgl_), (compares, egaux, pire, annees) in sorted(
                comparaisons.items(), key=lambda e: (list(NIVEAUX_INDIVIDUELS).index(e[0][0]), PAIRES_OFGL.index(e[0][1:]))):
            texte = "aucun" if pire is None else (f"{ecart_lisible(pire[0], 'euros')} : "
                                                  f"{noms.get((source, pire[2], pire[1]), '')} ({pire[1]}), {pire[2]}")
            lignes.append(f"| {NIVEAUX_INDIVIDUELS[source]} | {dgfip.removeprefix('COMPTES_INDIVIDUELS.')} | "
                          f"{ofgl_.removeprefix('COMPTES_LOCAUX.')} | {plage(annees)} | {fr(compares, 0)} | "
                          f"{fr(egaux, 0)} | {fr(100 * egaux / compares, 1)} % | {texte} |")
        lignes.append("")
    return lignes


# 14. Balances des comptes de l'État. Le bilan et le compte de résultat qu'on tire d'une balance, par les indicateurs de
# synthèse que la DGFiP donne à ses lignes : chaque ligne des états financiers est la somme des lignes de ses
# indicateurs, chacune au signe de l'indicateur, plus celle de ses composantes ; la situation nette est l'actif moins le
# passif, et non la somme de ses lignes, la balance laissant le solde de l'exercice dans les comptes de charges et de
# produits.
COMPOSITIONS_ETAT = dict(_RESULTAT)
COMPOSITIONS_ETAT.update({t + s: [c + s for c in cs] for t, cs in _ACTIF for s in ("_BRUT", "_AMORTISSEMENTS")})
COMPOSITIONS_ETAT.update({t: cs for t, cs in _PASSIF if t != "SITUATION_NETTE"})
# La ligne dont chacune est une composante, dans la présentation des états financiers.
PARENTS_ETAT = {c.lstrip("-"): t for t, cs in _RESULTAT + _ACTIF + _PASSIF for c in cs}
PARENTS_ETAT.update({c + s: t + s for t, cs in _ACTIF for c in cs for s in ("_BRUT", "_AMORTISSEMENTS")})
ENGAGEMENTS = "EHB"
COMPOSITIONS_ETAT_SITUATION = dict(_PASSIF)["SITUATION_NETTE"]


def etats_depuis_balance(directs):
    """La fonction qui donne, en millions d'euros (decimal.Decimal), chaque ligne du bilan et du compte de résultat de
    l'État que donne une balance, d'après `directs`, {ligne: somme des lignes de ses indicateurs} ; rien pour une ligne
    dont la balance n'a ni indicateur ni composante."""
    memoire = {}

    def ligne(x):
        if x not in memoire:
            if x == "SITUATION_NETTE":
                memoire[x] = ligne("ACTIF") - ligne("PASSIF")
            elif x in _LIGNES_ACTIF:
                brut, amortissements = ligne(x + "_BRUT"), ligne(x + "_AMORTISSEMENTS")
                memoire[x] = (None if brut is None and amortissements is None
                              else (brut or 0) - (amortissements or 0))
            else:
                parties = [(ligne(c.lstrip("-")), -1 if c.startswith("-") else 1) for c in COMPOSITIONS_ETAT.get(x, [])]
                presentes = [s * v for v, s in parties if v is not None]
                memoire[x] = (directs.get(x) if not presentes
                              else directs.get(x, decimal.Decimal(0)) + sum(presentes))
        return memoire[x]
    return ligne


def balances_retenues():
    """{exercice: inscription de sa balance la plus récente}."""
    retenues = {}
    for i in lire("tables/fichiers_balances_etat.csv"):
        if i["contenu"] == "balance" and (i["exercice"] not in retenues or i["version"] > retenues[i["exercice"]]["version"]):
            retenues[i["exercice"]] = i
    return retenues


def premieres_versions(derniers, perimetre, prefixe, unite):
    """{(concept sans son préfixe, période): ligne} : pour chaque chiffre d'un périmètre dans une unité, sa première
    version publiée dans le projet de loi d'approbation des comptes de l'exercice. Les exercices suivants peuvent
    reprendre le même chiffre à titre de comparaison."""
    retenues = {}
    for l in derniers.values():
        if l["perimetre_id"] == perimetre and l["concept_id"].startswith(prefixe) and l["unite_id"] == unite:
            k = (l["concept_id"].removeprefix(prefixe), l["periode"])
            if k not in retenues or l["version"] < retenues[k]["version"]:
                retenues[k] = l
    return retenues


def balances_etat_controlees(derniers):
    """Pour chaque exercice, la balance inscrite la plus récente, et ce qu'elle donne : (exercice, inscription, comptes
    absents du plan comptable, somme des soldes, {indicateur d'engagements hors bilan: somme}, résultat, {ligne des
    états financiers: (projet, marge, balance)})."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    referentiel = lire("tables/indicateurs_balances_etat.csv")
    plans = [i for i in lire("tables/fichiers_balances_etat.csv") if i["contenu"] == "plan"]
    plan = balances.plan(fichiers[max(plans, key=lambda i: i["version"])["fichier_id"]]) if plans else {}
    lois = premieres_versions(derniers, "ETAT_CGE", "COMPTES_ETAT.", "MIO_EUR")
    resultat = []
    for exercice, inscrit in sorted(balances_retenues().items()):
        _, decrites, soldes = balances.balance(fichiers[inscrit["fichier_id"]], referentiel)
        rattaches = balances.indicateurs_de(exercice, referentiel)
        directs, engagements = collections.defaultdict(decimal.Decimal), collections.defaultdict(decimal.Decimal)
        resultat_exercice = decimal.Decimal(0)
        for d, solde in zip(decrites, soldes):
            indicateur = rattaches[d["indicateurs_de_synthese"]]
            if indicateur["categorie"] == ENGAGEMENTS:
                engagements[indicateur["indicateur"]] += solde
            if indicateur["categorie"] in ("Charges", "Produits"):
                resultat_exercice += solde
            if indicateur["concept_id"]:
                directs[indicateur["concept_id"].removeprefix("COMPTES_ETAT.")] += int(indicateur["signe"]) * solde / 10 ** 6
        ligne = etats_depuis_balance(directs)
        etats = {concept: (decimal.Decimal(l["valeur"]), decimal.Decimal(valeur(l)[1]) / 10 ** 6, ligne(concept))
                 for (concept, periode), l in lois.items() if periode == exercice}
        absents = len({d["compte"] for d in decrites} - set(plan))
        resultat.append((exercice, inscrit, absents, sum(soldes), dict(engagements), resultat_exercice, etats))
    return resultat


def ecart_etat(etats, concept):
    """L'écart (projet − balance) d'une ligne des états financiers, quand il dépasse l'arrondi du projet. Renvoie
    zéro dans la marge d'arrondi ou None si la balance ne donne pas cette ligne."""
    if concept not in etats or etats[concept][2] is None:
        return None
    loi, marge, balance_ = etats[concept]
    return loi - balance_ if abs(loi - balance_) > marge else decimal.Decimal(0)


def sous(concept, total):
    """Vrai si une ligne des états financiers est une composante, directe ou non, d'un total."""
    while concept in PARENTS_ETAT:
        concept = PARENTS_ETAT[concept]
        if concept == total:
            return True
    return False


def explication_ecart(concept, etats):
    """Ce qui explique l'écart d'une ligne des états financiers entre le projet et la balance, quand le calcul le montre :
    le report des exercices antérieurs qui comprend le solde de l'exercice ; un reclassement entre les composantes d'un
    total juste ; une compensation de créances et de dettes, qui réduit d'un même montant l'actif et le passif du projet,
    et laisse la situation nette juste."""
    loi, marge, balance_ = etats[concept]
    if balance_ is None:
        return "la balance ne distingue pas cette ligne"
    ecart = loi - balance_
    solde = etats.get("SOLDE_OPERATIONS_EXERCICE")
    if concept == "REPORT_EXERCICES_ANTERIEURS" and solde is not None and abs(ecart - solde[0]) <= marge + solde[1]:
        return "le projet y ajoute le solde des opérations de l'exercice"
    parent = PARENTS_ETAT.get(concept)
    if ecart_etat(etats, parent) == 0:
        return f"reclassement entre les composantes de {parent}, total juste"
    actif, passif = ecart_etat(etats, "ACTIF"), ecart_etat(etats, "PASSIF")
    if actif and passif and abs(actif - passif) <= 1 and (concept in ("ACTIF", "PASSIF") or sous(concept, "ACTIF")
                                                          or sous(concept, "PASSIF")):
        if abs(ecart - actif) <= 1:
            return f"la compensation de créances et de dettes réduit l'actif et le passif du projet de {fr(-actif, 1)} M€"
        if parent and ecart_etat(etats, parent) and abs(ecart_etat(etats, parent) - actif) <= 1:
            return f"reclassement entre les composantes de {parent}, qui porte la compensation"
    return ""


def partie_balances_etat(derniers):
    exercices = deja_calcule("balances_etat_controlees", derniers)
    if not exercices:
        return []
    lignes = ["## 14. Balances des comptes de l'État", "",
              "Les balances générales des comptes de l'État que publie la DGFiP, telles qu'à la clôture de chaque exercice "
              "elles ont servi à produire le compte général de l'État : une ligne par compte, mission, programme et nature "
              "budgétaire, avec son solde de sortie, au centime, un solde créditeur étant négatif. Les comptes de charges "
              "et de produits n'y sont pas soldés : leur somme est le résultat de l'exercice, ici un déficit quand elle "
              "est positive. Chaque balance doit s'équilibrer, et les engagements hors bilan (classe 8) avec leur "
              "contrepartie.", "",
              "| Exercice | Lignes | Comptes | Comptes absents du plan comptable joint | Somme des soldes | "
              "Somme des engagements hors bilan | Charges et produits réunis |", "|---|---|---|---|---|---|---|"]
    for exercice, inscrit, absents, total, engagements, resultat, _ in exercices:
        lignes.append(f"| {exercice} | {fr(int(inscrit['lignes']), 0)} | {fr(int(inscrit['comptes']), 0)} | "
                      f"{fr(absents, 0)} | {fr(total + 0, 2)} € | {fr(sum(engagements.values()) + 0, 2)} € | "
                      f"{fr(resultat / 10 ** 6, 1, True)} M€ |")
    indicateurs = sorted({i for *_, engagements, _, _ in exercices for i in engagements})
    referentiel = {i["indicateur"]: i for i in lire("tables/indicateurs_balances_etat.csv")}
    lignes += ["", "Engagements hors bilan de l'État, en milliards d'euros, au signe de leur présentation (un engagement "
               "donné, solde créditeur, est positif) :", "",
               "| Indicateur | " + " | ".join(e[0] for e in exercices) + " |",
               "|---|" + "---|" * len(exercices)]
    for i in indicateurs:
        signe = int(referentiel[i]["signe"])
        lignes.append(f"| {i} | " + " | ".join(fr(signe * e[4][i] / 10 ** 9, 1) if i in e[4] else "—"
                                               for e in exercices) + " |")
    comparees = [(e[0], concept, *v) for e in exercices for concept, v in e[6].items()]
    # Une ligne que la balance n'alimente pas et que le projet donne nulle est égale.
    egales = [c for c in comparees if abs(c[2] - (c[4] or 0)) <= c[3] and (c[4] is not None or c[2] == 0)]
    lignes += ["", "Le bilan et le compte de résultat que donne chaque balance, par les indicateurs de synthèse que la DGFiP "
               "rattache aux lignes des états financiers (tables/indicateurs_balances_etat.csv), contre ceux du projet "
               "de loi d'approbation des comptes de l'exercice, ligne par ligne et total par total, en millions d'euros. "
               "Le projet arrondit les montants au million près. La situation nette que donne la balance est l'actif "
               f"moins le passif. {fr(len(comparees), 0)} lignes comparées, {fr(len(egales), 0)} égales à l'arrondi "
               f"près.", "",
               "| Exercice | Lignes comparées | Égales | Autres |", "|---|---|---|---|"]
    for exercice in [e[0] for e in exercices]:
        n = sum(1 for c in comparees if c[0] == exercice)
        k = sum(1 for c in egales if c[0] == exercice)
        lignes.append(f"| {exercice} | {fr(n, 0)} | {fr(k, 0)} | {fr(n - k, 0)} |")
    autres = [c for c in comparees if c not in egales]
    # Le montant brut d'un actif qui n'a ni amortissement ni dépréciation n'est pas répété : sa ligne nette, de même écart à
    # l'arrondi près, le donne.
    nets = {(c[0], c[1]): c[2] - (c[4] or 0) for c in autres}
    autres = [c for c in autres if not (c[1].endswith("_BRUT") and (c[0], c[1].removesuffix("_BRUT")) in nets
                                        and abs(nets[(c[0], c[1].removesuffix("_BRUT"))] - (c[2] - (c[4] or 0))) <= 1)]
    if autres:
        lignes += ["", "Le tableau explique les écarts quand le calcul le permet. Le projet peut inclure dans le report "
                   "des exercices antérieurs le solde des opérations de l'exercice après affectation. Un reclassement "
                   "entre les lignes d'un même total laisse ce total inchangé. Une compensation de créances et de "
                   "dettes réduit l'actif et le passif d'un même montant sans modifier la situation nette. Enfin, la "
                   "balance ne distingue pas toujours la ligne du projet. Le montant brut d'un actif n'est pas répété "
                   "quand sa ligne nette porte le même écart.",
                   "",
                   "| Exercice | Ligne | Projet de loi | Balance | Écart (projet − balance) | Explication |",
                   "|---|---|---|---|---|---|"]
        etats = {e[0]: e[6] for e in exercices}
        for exercice, concept, loi, _, balance_ in sorted(autres):
            lignes.append(f"| {exercice} | {concept} | {fr(loi, 0)} | "
                          f"{'—' if balance_ is None else fr(balance_, 1)} | "
                          f"{'—' if balance_ is None else fr(loi - balance_, 1, True)} | "
                          f"{explication_ecart(concept, etats[exercice])} |")
    # Le projet peut inclure le solde de l'exercice dans la situation nette sans le faire figurer dans le détail.
    for exercice, *_, etats in exercices:
        lignes_sn = [etats[c][0] for c in COMPOSITIONS_ETAT_SITUATION if c in etats]
        if "SITUATION_NETTE" in etats and "SOLDE_OPERATIONS_EXERCICE" in etats and lignes_sn:
            reste = etats["SITUATION_NETTE"][0] - sum(lignes_sn)
            solde = etats["SOLDE_OPERATIONS_EXERCICE"][0]
            if abs(reste) > len(lignes_sn) and abs(reste - solde) <= len(lignes_sn) + 1:
                lignes += ["", f"En {exercice}, la situation nette du projet comprend le solde des opérations de "
                           f"l'exercice ({fr(solde, 0, True)} M€) sans qu'aucune de ses lignes le porte. La balance "
                           f"donne la même situation nette (l'actif moins le passif) mais laisse ce solde dans les "
                           f"comptes de charges et de produits. La somme des lignes du projet s'écarte donc de son "
                           f"total d'autant (section 1)."]
    lignes.append("")
    return lignes


# 15. Dette négociable de l'État. L'encours que l'Insee reprend de l'Agence France Trésor, contre les variations que
# l'Insee publie avec lui, le tableau de financement des projets d'approbation des comptes et les titres de la
# balance de l'État, que la DGFiP détaille par indicateur : le nominal des titres, le différentiel d'indexation des
# titres indexés sur l'inflation, et des intérêts, que l'encours ne compte pas. Un indicateur de détail que
# DETAILS_TITRES ne classe pas est signalé dans le rapport.
DETTE_NEGOCIABLE = "insee.bdm-dette-negociable-etat"
DETAILS_TITRES = {"P001": "nominal", "P002": "nominal", "P009": "nominal", "P012": "nominal",
                  "P005": "indexation", "P014": "indexation",
                  "P004": "interets", "P008": "interets", "P016": "interets", "P017": "interets", "P084": "interets",
                  "P085": "interets"}
BTF = "P012"
# Les OAT que la balance dit « à taux variable », qui sont les OAT indexées, et les différentiels d'indexation.
INDEXES = ("P002", "P005", "P014")
COURT_TERME = ["COURT_TERME_EUROS", "COURT_TERME_DEVISES"]
MOYEN_LONG_TERME = ["MOYEN_LONG_TERME_EUROS", "MOYEN_LONG_TERME_DEVISES"]


def titres_negociables_des_balances():
    """{exercice: {indicateur de détail: montant, en euros}} : les lignes de chaque balance dont l'indicateur de
    synthèse alimente les titres négociables du bilan, au signe du bilan."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    referentiel = lire("tables/indicateurs_balances_etat.csv")
    resultat = {}
    for exercice, inscrit in sorted(balances_retenues().items()):
        _, decrites, soldes = balances.balance(fichiers[inscrit["fichier_id"]], referentiel)
        rattaches = balances.indicateurs_de(exercice, referentiel)
        detail = collections.defaultdict(decimal.Decimal)
        for d, solde in zip(decrites, soldes):
            indicateur = rattaches[d["indicateurs_de_synthese"]]
            if indicateur["concept_id"] == "COMPTES_ETAT.TITRES_NEGOCIABLES":
                detail[d["indicateurs_de_detail"]] += int(indicateur["signe"]) * solde
        resultat[exercice] = dict(detail)
    return resultat


def code_detail(indicateur):
    """Le code d'un indicateur de détail, tel que la balance l'écrit avant son libellé (« P012_BTF »)."""
    return indicateur.partition("_")[0]


def signe_arrondi(x, decimales):
    """Un écart arrondi, signé, sans « −0 »."""
    return fr(round(x, decimales) + 0.0, decimales, True)


def sur(n, total, mot):
    """« 9 années sur 10 », « 0 exercice sur 10 »."""
    return f"{fr(n, 0)} {mot}{'s' if n >= 2 else ''} sur {fr(total, 0)}"


def partie_dette_negociable(derniers):
    encours, variations = {}, {}
    for l in derniers.values():
        if l["source_id"] == DETTE_NEGOCIABLE:
            cible = variations if l["traitements"] == "variation_depuis_decembre" else encours
            cible[(l["concept_id"].removeprefix("DETTE_NEGOCIABLE."), l["periode"])] = l
    if not encours:
        return []

    def fin(concepts, mois_):
        """(euros, marge) de la somme des encours de la fin d'un mois, ou rien s'il en manque un."""
        lus = [encours.get((c, mois_)) for c in concepts]
        return None if None in lus else (sum(valeur(l)[0] for l in lus), sum(valeur(l)[1] for l in lus))

    mois = sorted({m for _, m in encours})
    # Les mois où un encours n'est pas la somme de ses parts (section 1), et ceux où cette somme est l'encours du mois
    # précédent.
    exceptions = []
    for precedent, m in zip([None] + mois, mois):
        for total, parts in _DETTE_NEGOCIABLE:
            t, s = fin([total], m), fin(parts, m)
            if t is not None and s is not None and depasse(t[0] - s[0], t[1] + s[1]):
                avant = fin([total], precedent) if precedent else None
                exceptions.append((m, total, parts, t[0], s[0],
                                   avant is not None and not depasse(s[0] - avant[0], s[1] + avant[1])))
    devises = [valeur(l)[0] for (c, _), l in encours.items() if c.endswith("_DEVISES")]
    lignes = ["## 15. Dette négociable de l'État", "",
              f"L'encours de la dette négociable de l'État à la fin de chaque mois, de {mois[0]} à {mois[-1]}, que l'Insee "
              "reprend de l'Agence France Trésor : les titres à court terme et à moyen et long terme, en euros et en "
              "devises, à taux fixe et indexés sur l'inflation"
              + (" ; les titres en devises sont nuls sur toute la période" if devises and not any(devises) else "")
              + ". Chaque encours est la somme de ses parts (section 1)"
              + ("" if not exceptions else ", sauf " + " ; ".join(
                  f"en {m}, où {' et '.join(parts)} font {fr(s / 1e6, 0)} M€ et {total} {fr(t / 1e6, 0)} M€"
                  + (f" (leur somme est {total} du mois précédent)" if avant else "")
                  for m, total, parts, t, s, avant in exceptions)) + ".", ""]
    # Les variations depuis le début de l'année, contre la différence des encours.
    ecarts, verifiees = [], 0
    for (concept, m), l in sorted(variations.items()):
        debut, actuel = fin([concept], f"{int(m[:4]) - 1}-12"), fin([concept], m)
        if debut is not None and actuel is not None:
            verifiees += 1
            publiee, marge, _ = valeur(l)
            if depasse(publiee - (actuel[0] - debut[0]), marge + actuel[1] + debut[1]):
                ecarts.append((m, concept, publiee, actuel[0] - debut[0]))
    lignes += [f"Les variations depuis le début de l'année que l'Insee publie avec l'encours, contre la différence de "
               f"l'encours de la fin du mois et de celui de la fin de l'année précédente : {fr(verifiees, 0)} "
               f"vérifiées, {fr(len(ecarts), 0)} en écart" + (" (en millions d'euros) :" if ecarts else "."), ""]
    if ecarts:
        lignes += ["| Mois | Encours | Variation publiée | Différence des encours | Écart |", "|---|---|---|---|---|"]
        lignes += [f"| {m} | {c} | {fr(v / 1e6, 0, True)} | {fr(d / 1e6, 0, True)} | {signe_arrondi((v - d) / 1e6, 0)} |"
                   for m, c, v, d in ecarts]
        lignes.append("")
    # Le tableau de financement : la variation de chaque encours d'une fin d'année à l'autre, contre ses flux.
    tf = {k: valeur(l)[:2] for k, l in premieres_versions(derniers, "ETAT_LF", "LOLF.", "MD_EUR").items()}
    titres = deja_calcule("titres_negociables_des_balances")

    def part(exercice, classes):
        """En euros, la part des titres négociables d'une balance que des classes de DETAILS_TITRES réunissent."""
        return float(sum((v for k, v in titres[exercice].items() if DETAILS_TITRES.get(code_detail(k)) in classes),
                         decimal.Decimal(0)))

    lignes += ["Le tableau de financement de l'État figure dans le projet de loi d'approbation des comptes de chaque "
               "année. Le contrôle compare, en milliards d'euros, la variation de l'encours à court terme d'une fin "
               "d'année à l'autre à la variation nette "
               "des titres à court terme et celle de l'encours à moyen et long terme aux émissions nettes des "
               "rachats moins les amortissements. L'écart de celle-ci est la revalorisation des titres indexés sur "
               "l'inflation : l'encours compte leur supplément d'indexation, que les émissions et les amortissements du "
               "tableau ne comptent pas, sauf les suppléments versés à l'échéance des titres, qu'il range dans les "
               "amortissements. La revalorisation est donc la variation du différentiel d'indexation de la balance de "
               "l'État (section 14), plus les suppléments versés"
               + (f" ; elle ne se calcule qu'à partir de {int(min(titres)) + 1}, la première balance de la base étant "
                  f"celle de {min(titres)}." if titres else "."), "",
               "| Année | Court terme : variation de l'encours | Variation nette des titres à court terme | Écart | Moyen et "
               "long terme : variation de l'encours | Émissions moins amortissements | Écart | Revalorisation des titres "
               "indexés | Reste |", "|---|---|---|---|---|---|---|---|---|"]
    courts, restes = [], []
    for annee in range(int(mois[0][:4]) + 1, int(mois[-1][:4]) + 1):
        a, p = str(annee), str(annee - 1)
        c1, c0 = fin(COURT_TERME, f"{a}-12"), fin(COURT_TERME, f"{p}-12")
        l1, l0 = fin(MOYEN_LONG_TERME, f"{a}-12"), fin(MOYEN_LONG_TERME, f"{p}-12")
        if None in (c1, c0, l1, l0) or ("EMISSIONS_DETTE_MLT", a) not in tf:
            continue
        court, long_ = c1[0] - c0[0], l1[0] - l0[0]
        cellules = [signe_arrondi(court / 1e9, 1)]
        variation = tf.get(("VARIATION_TITRES_COURT_TERME", a))
        if variation is None:
            cellules += ["—", "—"]
        else:
            courts.append(not depasse(court - variation[0], c1[1] + c0[1] + variation[1]))
            cellules += [signe_arrondi(variation[0] / 1e9, 1), signe_arrondi((court - variation[0]) / 1e9, 1)]
        amortissements = tf.get(("AMORTISSEMENT_DETTE_MLT", a))
        if amortissements is None and ("AMORTISSEMENT_DETTE_LT", a) in tf and ("AMORTISSEMENT_DETTE_MT", a) in tf:
            amortissements = tuple(x + y for x, y in zip(tf[("AMORTISSEMENT_DETTE_LT", a)],
                                                         tf[("AMORTISSEMENT_DETTE_MT", a)]))
        supplements = tf.get(("SUPPLEMENTS_INDEXATION", a))
        cellules.append(signe_arrondi(long_ / 1e9, 1))
        if amortissements is None:
            cellules += ["—", "—", "—", "—"]
        else:
            flux = tf[("EMISSIONS_DETTE_MLT", a)][0] - amortissements[0]
            cellules += [signe_arrondi(flux / 1e9, 1), signe_arrondi((long_ - flux) / 1e9, 1)]
            if a in titres and p in titres and supplements is not None:
                revalorisation = part(a, ["indexation"]) - part(p, ["indexation"]) + supplements[0]
                reste = long_ - flux - revalorisation
                restes.append(not depasse(reste, l1[1] + l0[1] + tf[("EMISSIONS_DETTE_MLT", a)][1] + amortissements[1]
                                          + supplements[1]))
                cellules += [signe_arrondi(revalorisation / 1e9, 1), signe_arrondi(reste / 1e9, 1)]
            else:
                cellules += ["—", "—"]
        lignes.append(f"| {a} | " + " | ".join(cellules) + " |")
    lignes += ["", f"La variation de l'encours à court terme est la variation nette des titres à court terme du tableau "
               f"de financement {sur(sum(courts), len(courts), 'année')}, à l'arrondi près ; à moyen et long terme, la "
               f"revalorisation des titres indexés explique l'écart à l'arrondi près "
               f"{sur(sum(restes), len(restes), 'année')}.", ""]
    # La balance et le bilan à la fin de l'exercice.
    inconnus = sorted({k for d in titres.values() for k in d if code_detail(k) not in DETAILS_TITRES})
    bilan = premieres_versions(derniers, "ETAT_CGE", "COMPTES_ETAT.", "MIO_EUR")
    lignes += ["L'encours de la fin de chaque exercice contre les titres négociables de la balance de l'État (section 14), "
               "que la DGFiP détaille par indicateur : le nominal des OAT, des BTAN et des BTF ; le différentiel "
               "d'indexation des titres indexés ; les intérêts courus, les coupons courus, les intérêts capitalisés et les "
               "intérêts constatés d'avance. L'encours à court terme est comparé aux BTF ; l'encours indexé sur "
               "l'inflation, aux OAT que la balance dit « à taux variable » et aux différentiels d'indexation. En millions "
               "d'euros." + (f" Indicateurs de détail que la base ne classe pas : {', '.join(inconnus)}." if inconnus
                            else ""), "",
               "| Exercice | Encours | Nominal et indexation (balance) | Écart | Court terme | BTF | Écart | Indexé sur "
               "l'inflation | OAT indexées et indexation | Écart |", "|---|---|---|---|---|---|---|---|---|---|"]
    justes, ecarts_totaux, bilans = collections.defaultdict(list), [], []
    for exercice, detail in sorted(titres.items()):
        total = fin(["ENCOURS"], f"{exercice}-12")
        if total is None:
            continue
        nominal = part(exercice, ["nominal", "indexation"])
        cellules = []
        for nom_, aft, balance_ in (
                ("total", total, nominal),
                ("court", fin(COURT_TERME, f"{exercice}-12"),
                 float(sum((v for k, v in detail.items() if code_detail(k) == BTF), decimal.Decimal(0)))),
                ("indexe", fin(["INDEXEE_INFLATION"], f"{exercice}-12"),
                 float(sum((v for k, v in detail.items() if code_detail(k) in INDEXES), decimal.Decimal(0))))):
            if aft is None:
                cellules += ["—", fr(balance_ / 1e6, 1), "—"]
                continue
            justes[nom_].append(not depasse(aft[0] - balance_, aft[1]))
            cellules += [fr(aft[0] / 1e6, 0), fr(balance_ / 1e6, 1), signe_arrondi((aft[0] - balance_) / 1e6, 1)]
        lignes.append(f"| {exercice} | " + " | ".join(cellules) + " |")
        ecarts_totaux.append((total[0] - nominal, total[0]))
        if ("TITRES_NEGOCIABLES", exercice) in bilan:
            bilans.append((exercice, valeur(bilan[("TITRES_NEGOCIABLES", exercice)]), total[0], nominal,
                           part(exercice, ["interets"])))
    lignes += ["", f"À l'arrondi près, l'encours égale le nominal et l'indexation de la balance "
               f"{sur(sum(justes['total']), len(justes['total']), 'exercice')} ; l'encours à court terme, les BTF, "
               f"{sur(sum(justes['court']), len(justes['court']), 'exercice')} ; l'encours indexé, les OAT indexées et "
               f"leur indexation, {sur(sum(justes['indexe']), len(justes['indexe']), 'exercice')}."]
    if not all(justes["total"]):
        hors = [abs(e) for e, _ in ecarts_totaux]
        lignes[-1] += (f" L'écart de l'encours au nominal et à l'indexation va de {fr(min(hors) / 1e6, 0)} à "
                       f"{fr(max(hors) / 1e6, 0)} millions d'euros"
                       + (", dans un sens ou dans l'autre" if min(e for e, _ in ecarts_totaux) < 0
                          < max(e for e, _ in ecarts_totaux) else "")
                       + f", soit au plus {fr(max(abs(e) / t for e, t in ecarts_totaux) * 100, 3)} % de l'encours ; ni "
                       "l'Insee ni la balance n'en donnent la cause.")
    lignes.append("")
    if bilans:
        lignes += ["Les titres négociables du premier bilan publié dans le projet de loi d'approbation des comptes, "
                   "contre l'encours et les intérêts que la balance range avec les titres, en millions d'euros :", "",
                   "| Exercice | Titres négociables du bilan | Encours | Différence | Intérêts (balance) | Reste |",
                   "|---|---|---|---|---|---|"]
        for exercice, (titres_bilan, _, _), total, _, interets in bilans:
            lignes.append(f"| {exercice} | {fr(titres_bilan / 1e6, 0)} | {fr(total / 1e6, 0)} | "
                          f"{fr((titres_bilan - total) / 1e6, 0, True)} | {fr(interets / 1e6, 1)} | "
                          f"{signe_arrondi((titres_bilan - total - interets) / 1e6, 1)} |")
        # Le reste est l'écart de l'encours à la balance, au signe près, quand le bilan donne les titres de la balance.
        if all(not depasse(t - nominal - interets, marge) for _, (t, marge, _), _, nominal, interets in bilans):
            lignes += ["", "La différence est celle des intérêts ; le reste est, au signe et à l'arrondi du bilan près, "
                       "l'écart de l'encours au nominal et à l'indexation de la balance, ci-dessus : les titres "
                       "négociables du bilan sont ceux de la balance."]
        lignes.append("")
    return lignes


# 16. Comptes de la protection sociale (DREES). Les sections 1 à 3 vérifient les sommes de l'export et du classeur : chaque
# prestation contre ses parties, chaque secteur contre ses régimes, l'ensemble des régimes contre ses secteurs, les
# emplois et les ressources contre leurs lignes et contre leurs groupes de secteurs, les prestations de l'ensemble contre
# celles en espèces et en nature du classeur. Celle-ci rapproche les prestations de chaque groupe de secteurs du classeur
# de celles de ses secteurs dans l'export, et explique l'écart de l'ensemble par le double compte d'un secteur.
GROUPES_CPS = ["CPS_ASSO", "CPS_APUC_APUL", "CPS_SF_SNF"]


def partie_protection_sociale(derniers):
    prestations, especes_nature = {}, collections.defaultdict(lambda: [0.0, 0.0])
    for l in derniers.values():
        if not l["concept_id"].startswith("CPS."):
            continue
        v, m, _ = valeur(l)
        if l["concept_id"] == cps.PRESTATIONS and not l["fonction_id"]:
            prestations[(l["perimetre_id"], l["periode"])] = (v, m)
        elif l["concept_id"] in ("CPS.PRESTATIONS_ESPECES", "CPS.PRESTATIONS_NATURE"):
            especes_nature[(l["perimetre_id"], l["periode"])][0] += v
            especes_nature[(l["perimetre_id"], l["periode"])][1] += m
    if not prestations:
        return []
    parents = {p["id"]: p["parent_id"] for p in lire("tables/perimetres.csv") if p["norme_id"] == "CPS"}
    regimes = set(cps.REGIMES.values())
    annees = sorted({a for _, a in prestations})
    par_annee = collections.Counter(a for p, a in prestations if p in regimes)
    lignes = ["## 16. Comptes de la protection sociale", "",
              f"Les comptes de la protection sociale de la DREES : les prestations de l'ensemble des régimes de "
              f"{annees[0]} à {annees[-1]}, de chaque secteur et de chaque régime depuis {min(par_annee)}, jusqu'à "
              f"{fr(max(par_annee.values()), 0)} régimes une même année ({fr(len({p for p, _ in prestations if p in regimes}), 0)} "
              f"en tout, la nomenclature des régimes changeant en 1990), et les emplois et les ressources de l'ensemble "
              f"des régimes et, depuis {min(a for p, a in especes_nature if p in GROUPES_CPS)}, de chaque groupe de "
              f"secteurs. Les sections 1 à 3 en vérifient les sommes.", ""]
    # Les prestations de chaque groupe de secteurs dans le classeur, contre celles de ses secteurs dans l'export.
    comparees, ecarts = 0, []
    for (groupe, annee), (v, m) in sorted(especes_nature.items()):
        if groupe not in GROUPES_CPS:
            continue
        parties = [prestations[(s, annee)] for s in _CPS_SECTEURS if parents[s] == groupe and (s, annee) in prestations]
        comparees += 1
        somme = sum(x for x, _ in parties)
        if depasse(v - somme, m + sum(x for _, x in parties)):
            ecarts.append((groupe, annee, v, somme))
    lignes += [f"Prestations en espèces et en nature de chaque groupe de secteurs dans le classeur, contre la somme des "
               f"prestations de ses secteurs dans l'export : {fr(comparees, 0)} comparées, {fr(len(ecarts), 0)} en "
               f"écart" + (" (en millions d'euros) :" if ecarts else "."), ""]
    if ecarts:
        lignes += ["| Groupe | Année | Classeur | Export | Écart |", "|---|---|---|---|---|"]
        lignes += [f"| {g} | {a} | {fr(v / 1e6, 1)} | {fr(s / 1e6, 1)} | {signe_arrondi((v - s) / 1e6, 1)} |"
                   for g, a, v, s in ecarts]
        lignes.append("")
    # L'ensemble des régimes : l'écart de l'export au classeur, contre l'excédent des secteurs de l'export sur leurs
    # régimes.
    rangees = []
    for annee in annees:
        if ("CPS_ENSEMBLE", annee) not in prestations or ("CPS_ENSEMBLE", annee) not in especes_nature:
            continue
        (total, marge), (classeur, marge_c) = prestations[("CPS_ENSEMBLE", annee)], especes_nature[("CPS_ENSEMBLE", annee)]
        if not depasse(total - classeur, marge + marge_c):
            continue
        excedents = []
        for s in _CPS_SECTEURS:
            if (s, annee) in prestations:
                parties = [prestations[(r, annee)] for r in regimes if parents[r] == s and (r, annee) in prestations]
                somme = sum(x for x, _ in parties)
                if parties and depasse(prestations[(s, annee)][0] - somme, prestations[(s, annee)][1]
                                       + sum(x for _, x in parties)):
                    excedents.append((s, prestations[(s, annee)][0], somme))
        rangees.append((annee, total, classeur, excedents))
    if rangees:
        lignes += ["Prestations de l'ensemble des régimes, dans l'export et dans le classeur (prestations en espèces et en "
                   "nature), quand elles diffèrent, et secteurs dont l'export donne un total supérieur à la somme de ses "
                   "régimes, en millions d'euros :", "",
                   "| Année | Export | Classeur | Écart | Secteur | Total du secteur | Somme de ses régimes | Excédent |",
                   "|---|---|---|---|---|---|---|---|"]
        for annee, total, classeur, excedents in rangees:
            for k, (s, v, somme) in enumerate(excedents or [("—", None, None)]):
                debut = (f"| {annee} | {fr(total / 1e6, 1)} | {fr(classeur / 1e6, 1)} | "
                         f"{signe_arrondi((total - classeur) / 1e6, 1)}") if k == 0 else "| | | |"
                lignes.append(debut + (f" | {s} | — | — | — |" if v is None else
                                       f" | {s} | {fr(v / 1e6, 1)} | {fr(somme / 1e6, 1)} | "
                                       f"{signe_arrondi((v - somme) / 1e6, 1)} |"))
        doubles = [a for a, total, classeur, e in rangees if len(e) == 1 and abs(e[0][1] - 2 * e[0][2]) <= 1
                   and abs((total - classeur) - (e[0][1] - e[0][2])) <= 1]
        if doubles:
            secteurs_ = sorted({e[0][0] for a, _, _, e in rangees if a in doubles})
            quand = (f"De {doubles[0]} à {doubles[-1]}" if len(doubles) == int(doubles[-1]) - int(doubles[0]) + 1
                     else f"En {plage(doubles)}")
            lignes += ["", f"{quand}, le total de l'export pour {' et '.join(secteurs_)} est le double de la "
                       f"somme de ses régimes, et l'écart de l'ensemble des régimes au classeur est cet excédent, à "
                       f"l'euro près : l'export y compte deux fois ce secteur, le classeur une seule."]
        lignes.append("")
    return lignes


# 17. Budget voté et budget exécuté. Les crédits qu'ouvre la loi de finances initiale de chaque année (états B, C et D)
# contre ce que présente le projet de loi d'approbation des comptes de la même année : dépenses et autorisations d'engagement
# consommées (articles 4 à 6). La section 2 vérifie que chaque mission votée égale la somme de ses programmes, et chaque
# total celle de ses missions. Une mission se rapproche de son exécution par son identifiant, formé de son libellé.
VOTE_EXECUTE = {"BG": ("Budget général", "LOLF.BG_DEPENSES_BRUTES", "LOLF.BG_AE_CONSOMMEES"),
                "BA": ("Budgets annexes", "LOLF.BA_DEPENSES", "LOLF.BA_AE_CONSOMMEES"),
                "CAS": ("Comptes d'affectation spéciale", "LOLF.CAS_DEPENSES", "LOLF.CAS_AE_CONSOMMEES"),
                "CCF": ("Comptes de concours financiers", "LOLF.CCF_DEPENSES", "LOLF.CCF_AE_CONSOMMEES")}
# La mission des dotations pour dépenses accidentelles et imprévisibles et pour mesures générales de rémunérations
# (article 7 de la loi organique relative aux lois de finances), qu'un décret répartit entre les programmes des autres
# missions (article 11) : « Provisions », puis « Crédits non répartis ».
DOTATIONS = ("LOLF.PROVISIONS", "LOLF.CREDITS_NON_REPARTIS")
GRANDS_ECARTS = 15  # missions du budget général citées pour leur écart


def partie_budget_vote(derniers):
    votes, executes, arretees = {}, {}, collections.defaultdict(set)
    concepts_executes = {c for _, d, a in VOTE_EXECUTE.values() for c in (d, a)}
    for l in derniers.values():
        if l["perimetre_id"] != "ETAT_LF" or l["unite_id"] != "EUR":
            continue
        k = (l["concept_id"], l["fonction_id"], l["periode"])
        if l["concept_id"].endswith("_LFI"):
            votes[k] = valeur(l)[0]
            continue
        if l["source_id"].startswith(_LOI[:-1]) and l["fonction_id"]:
            # Les missions et les comptes cités dans le projet d'approbation, quelle que soit la grandeur.
            arretees[(l["concept_id"].split(".")[1].split("_")[0], l["periode"])].add(l["fonction_id"])
        if l["concept_id"] in concepts_executes and l["source_id"].startswith(_LOI[:-1]):
            # Le premier projet publié pour l'exercice prime sur les rappels des projets suivants.
            if k not in executes or l["version"] < executes[k]["version"]:
                executes[k] = l
    executes = {k: valeur(l)[0] for k, l in executes.items()}
    if not votes:
        return []
    parents = {f["id"]: f["parent_id"] for f in lire("tables/fonctions.csv")}
    libelles = {f["id"]: f["libelle"] for f in lire("tables/fonctions.csv")}
    annees = sorted({p for _, _, p in votes})
    md = lambda x: "—" if x is None else fr(x / 1e9, 1)
    ecart = lambda a, b: "—" if a is None or b is None else signe_arrondi((b - a) / 1e9, 1)
    lignes = ["## 17. Budget voté et budget exécuté", "",
              f"Les crédits qu'ouvre la loi de finances initiale de chaque année, de {annees[0]} à {annees[-1]} (états B, C "
              f"et D), contre ce que présente le projet de loi d'approbation des comptes de la même année : les dépenses, fonds de "
              f"concours compris, et les autorisations d'engagement consommées (articles 4 à 6). L'écart vient des lois de "
              f"finances rectificatives, que la section 21 ajoute aux crédits votés, des décrets d'avance, de virement, de "
              f"transfert et d'annulation, des reports de crédits de l'année précédente, des fonds de concours et des "
              f"crédits restés sans emploi : la base n'a pas encore ceux-ci un à un. Pour {annees[0]}, le texte lu ne "
              f"donne que les crédits du budget général. La section 2 vérifie que chaque mission votée égale la somme de "
              f"ses programmes.", ""]
    v = lambda c, a: votes.get((c, "", a))
    e = lambda c, a: executes.get((c, "", a))
    lignes += ["Budget général, en milliards d'euros :", "",
               "| Année | Crédits de paiement votés | Dépenses | Écart | Autorisations d'engagement votées | "
               "Autorisations d'engagement consommées | Écart |", "|---|---|---|---|---|---|---|"]
    for a in annees:
        cp, dep, ae, cons = v("LOLF.BG_CP_LFI", a), e("LOLF.BG_DEPENSES_BRUTES", a), v("LOLF.BG_AE_LFI", a), \
            e("LOLF.BG_AE_CONSOMMEES", a)
        lignes.append(f"| {a} | {md(cp)} | {md(dep)} | {ecart(cp, dep)} | {md(ae)} | {md(cons)} | {ecart(ae, cons)} |")
    lignes += ["", "Budgets annexes et comptes spéciaux dotés de crédits : crédits de paiement votés contre dépenses, en "
               "milliards d'euros :", "",
               "| Année | " + " | ".join(f"{VOTE_EXECUTE[c][0]} : votés | dépenses" for c in ("BA", "CAS", "CCF")) + " |",
               "|---|" + "---|---|" * 3]
    for a in annees:
        lignes.append(f"| {a} | " + " | ".join(f"{md(v(f'LOLF.{c}_CP_LFI', a))} | {md(e(VOTE_EXECUTE[c][1], a))}"
                                              for c in ("BA", "CAS", "CCF")) + " |")
    # Une mission, un budget annexe ou un compte apparaît au vote si la loi de finances lui ouvre des autorisations
    # d'engagement ou des crédits de paiement. Il apparaît à l'exécution si le projet d'approbation des comptes
    # donne un montant consommé, ouvert ou annulé, ou encore, pour un compte, une recette ou un solde.
    sans_vis_a_vis, rapprochees, comptees, ecarts = [], 0, 0, []
    programmes_votes, programmes_rapproches = 0, 0
    for a in annees:
        for c, (nom, depenses, consommees) in VOTE_EXECUTE.items():
            def par_fonction(concepts, source):
                return {f: tuple(source.get((k, f, a)) for k in concepts)
                        for (k, f, p) in source if k in concepts and p == a and f}
            votees = par_fonction((f"LOLF.{c}_AE_LFI", f"LOLF.{c}_CP_LFI"), votes)
            executees = par_fonction((consommees, depenses), executes)
            if not votees or not executees:
                continue
            missions_v = {f for f in votees if parents.get(f) == ""}
            missions_e = {f for f in arretees[(c, a)] if parents.get(f) == ""}
            executees.update({f: (None, None) for f in missions_e if f not in executees})
            comptees += len(missions_v)
            rapprochees += len(missions_v & missions_e)
            programmes = {f for f in votees if parents.get(f, "") != ""}
            programmes_votes += len(programmes)
            programmes_rapproches += len(programmes & arretees[(c, a)])
            for f in sorted(missions_v - missions_e):
                sans_vis_a_vis.append((a, nom, f, "votée seule", *votees[f]))
            for f in sorted(missions_e - missions_v):
                sans_vis_a_vis.append((a, nom, f, "exécutée seule", *executees[f]))
            if c == "BG":
                ecarts += [(a, libelles[f], votees[f][1], executees[f][1]) for f in missions_v & missions_e
                           if votees[f][1] is not None and executees[f][1] is not None]
    nulles = collections.defaultdict(list)  # missions votées sans aucun crédit, qui n'ont rien à exécuter
    for a, nom, f, quoi, ae, cp in sans_vis_a_vis:
        if quoi == "votée seule" and not ae and not cp:
            nulles[libelles[f]].append(a)
    # Les années où le projet d'approbation des comptes ne donne aucun montant pour la mission des dotations,
    # et celles où il indique une dépense ou une consommation.
    dotations_seules = sorted({a for a, nom, f, quoi, ae, cp in sans_vis_a_vis
                               if f in DOTATIONS and quoi == "votée seule" and (ae or cp)})
    depensees = sorted({p for (k, f, p), x in executes.items() if f in DOTATIONS and x})
    autres = [s for s in sans_vis_a_vis
              if not (s[3] == "votée seule" and ((not s[4] and not s[5]) or s[2] in DOTATIONS))]
    millions = lambda x: "—" if x is None else fr(x / 1e6, 1)
    lignes += ["", f"Missions, budgets annexes et comptes : {fr(rapprochees, 0)} des {fr(comptees, 0)} missions votées se "
               f"retrouvent, sous le même identifiant, dans le projet de loi d'approbation des comptes de l'année, et "
               f"{fr(programmes_rapproches, 0)} des {fr(programmes_votes, 0)} programmes votés. "
               + ("Les missions votées sans aucun crédit n'ont rien à exécuter : "
                  + " ; ".join(f"{libelle} ({plage(a)})" for libelle, a in sorted(nulles.items())) + ". " if nulles else "")
               + "Les crédits des missions « Provisions », puis « Crédits non répartis », n'ont pas d'exécution propre : "
               "un décret les répartit en cours d'année entre les programmes des autres missions (article 11 de la loi "
               "organique relative aux lois de finances). Le projet de loi d'approbation des comptes "
               + (f"n'y indique de dépense qu'en {plage(depensees)}" if depensees else "n'y indique aucune dépense")
               + (f". En {plage(dotations_seules)}, il ne leur donne aucun montant" if dotations_seules else "")
               + ". Les autres missions sans vis-à-vis figurent sous le même identifiant dans un seul texte, soit la "
               "loi de finances initiale (« votée seule »), soit le projet d'approbation des comptes (« exécutée seule »). "
               "Le tableau donne leurs crédits votés ou les montants consommés, en millions d'euros.", "",
               "| Année | Catégorie | Mission ou compte | Rapprochement | Autorisations d'engagement | Crédits de paiement "
               "ou dépenses |", "|---|---|---|---|---|---|"]
    lignes += [f"| {a} | {nom} | {libelles[f]} | {quoi} | {millions(ae)} | {millions(cp)} |"
               for a, nom, f, quoi, ae, cp in autres]
    ecarts.sort(key=lambda x: -abs(x[3] - x[2]))
    lignes += ["", f"Les {GRANDS_ECARTS} plus grands écarts entre les dépenses d'une mission du budget général et ses "
               f"crédits de paiement votés, en milliards d'euros :", "",
               "| Année | Mission | Votés | Dépenses | Écart |", "|---|---|---|---|---|"]
    lignes += [f"| {a} | {libelle} | {md(x)} | {md(y)} | {ecart(x, y)} |" for a, libelle, x, y in ecarts[:GRANDS_ECARTS]]
    lignes.append("")
    return lignes


# 18. Recettes votées et solde voté. Les recettes qu'évalue la loi de finances initiale de chaque année (état A) et
# les soldes que fixe son article d'équilibre, contre ceux que présente le projet de loi d'approbation des comptes de la même
# année (article 1er, et articles 5 et 6 pour chaque budget annexe et compte spécial).
RECETTES_VOTEES = (("Recettes fiscales nettes : votées | exécutées", "LOLF.BG_RECETTES_FISCALES_NETTES"),
                   ("Recettes non fiscales : votées | exécutées", "LOLF.BG_RECETTES_NON_FISCALES"),
                   ("Prélèvements sur recettes : votés | exécutés", "LOLF.BG_PRELEVEMENTS_SUR_RECETTES"))
COMPTES_VOTES = (("Budgets annexes", "LOLF.BA_RECETTES", "LOLF.BA_RECETTES_HORS_FDC"),
                 ("Comptes d'affectation spéciale", "LOLF.CAS_RECETTES", "LOLF.CAS_RECETTES"),
                 ("Comptes de concours financiers", "LOLF.CCF_RECETTES", "LOLF.CCF_RECETTES"))
GRANDS_ECARTS_RECETTES = 10  # comptes cités pour l'écart entre leurs recettes et leur évaluation


def partie_recettes_votees(derniers):
    votes, executes = {}, {}
    for l in derniers.values():
        if l["perimetre_id"] != "ETAT_LF" or valeur(l)[2] != "euros":
            continue
        k = (l["concept_id"], l["fonction_id"], l["periode"])
        if l["concept_id"].endswith("_LFI"):
            if k not in votes or valeur(l)[1] < valeur(votes[k])[1]:
                votes[k] = l  # le montant le plus précis, quand deux tableaux le donnent
        elif l["source_id"].startswith(_LOI[:-1]):
            # Le premier projet publié pour l'exercice prime sur les rappels des projets suivants.
            if k not in executes or l["version"] < executes[k]["version"]:
                executes[k] = l
    v = lambda c, a, f="": valeur(votes[(c + "_LFI", f, a)])[0] if (c + "_LFI", f, a) in votes else None
    e = lambda c, a, f="": valeur(executes[(c, f, a)])[0] if (c, f, a) in executes else None
    annees = sorted({k[2] for k in votes if k[0] == "LOLF.RESULTAT_BUDGETAIRE_LFI"})
    if not annees:
        return []
    md = lambda x: "—" if x is None else fr(x / 1e9, 1)
    ecart = lambda a, b: "—" if a is None or b is None else signe_arrondi((b - a) / 1e9, 1)
    lignes = ["## 18. Recettes votées et solde voté", "",
              f"Les recettes qu'évalue la loi de finances initiale de chaque année, de {annees[0]} à {annees[-1]} (état A), "
              f"et les soldes que fixe son article d'équilibre, contre ce que présente le projet de loi d'approbation des comptes "
              f"de la même année. Une évaluation de recettes n'est pas un plafond : l'écart vient de la conjoncture, des "
              f"mesures votées en cours d'année et de la prévision elle-même. Les recettes fiscales sont nettes des "
              f"remboursements et dégrèvements ; jusqu'à la loi pour 2022, l'état A les évalue brutes, et le tableau de "
              f"l'article d'équilibre donne leur total net, en millions d'euros. L'import vérifie chaque division de "
              f"l'état A contre ses lignes, chaque compte contre ses sections et ses lignes, et les montants du tableau "
              f"d'équilibre entre eux et contre les états A à D, au million près ; la section 2 refait les sommes de "
              f"l'état A.", "", "Budget général, en milliards d'euros :", "",
              "| Année | " + " | ".join(f"{colonnes} | Écart" for colonnes, _ in RECETTES_VOTEES) + " |",
              "|---|" + "---|---|---|" * len(RECETTES_VOTEES)]
    for a in annees:
        lignes.append(f"| {a} | " + " | ".join(f"{md(v(c, a))} | {md(e(c, a))} | {ecart(v(c, a), e(c, a))}"
                                              for _, c in RECETTES_VOTEES) + " |")
    lignes += ["", "Soldes, en milliards d'euros ; jusqu'aux comptes de 2012, le solde général exécuté est le solde "
               "d'exécution des lois de finances, présenté hors budgets annexes, presque toujours équilibrés :",
               "", "| Année | Solde du budget général : voté | exécuté | Écart | Solde général : voté | exécuté | Écart |",
               "|---|---|---|---|---|---|---|"]
    for a in annees:
        bg_v, bg_e = v("LOLF.SOLDE_BUDGET_GENERAL", a), e("LOLF.SOLDE_BUDGET_GENERAL", a)
        sg_v = v("LOLF.RESULTAT_BUDGETAIRE", a)
        sg_e = e("LOLF.RESULTAT_BUDGETAIRE", a)
        sg_e = e("LOLF.RESULTAT_EXECUTION", a) if sg_e is None else sg_e
        lignes.append(f"| {a} | {md(bg_v)} | {md(bg_e)} | {ecart(bg_v, bg_e)} | {md(sg_v)} | {md(sg_e)} | "
                      f"{ecart(sg_v, sg_e)} |")
    lignes += ["", "Budgets annexes (fonds de concours compris) et comptes spéciaux : recettes votées contre recettes "
               "exécutées, en milliards d'euros :", "",
               "| Année | " + " | ".join(f"{nom} : votées | exécutées" for nom, _, _ in COMPTES_VOTES) + " |",
               "|---|" + "---|---|" * len(COMPTES_VOTES)]
    for a in annees:
        lignes.append(f"| {a} | " + " | ".join(f"{md(v(c, a))} | {md(e(c, a))}" for _, c, _ in COMPTES_VOTES) + " |")
    # Pour les années dont l'exécution est publiée, les recettes de chaque budget annexe (hors fonds de concours)
    # et de chaque compte spécial, sous l'identifiant utilisé pour le projet de loi d'approbation des comptes.
    arretees = [a for a in annees if e("LOLF.RESULTAT_BUDGETAIRE", a) is not None
                or e("LOLF.RESULTAT_EXECUTION", a) is not None]
    libelles = {f["id"]: f["libelle"] for f in lire("tables/fonctions.csv")}
    parents = {f["id"]: f["parent_id"] for f in lire("tables/fonctions.csv")}
    ecarts, comptes, absents = [], 0, collections.defaultdict(list)
    for nom, _, c in COMPTES_VOTES:
        for (k, f, a) in votes:
            if k != c + "_LFI" or not f or parents.get(f) != "" or a not in arretees:
                continue
            comptes += 1
            x, y = v(c, a, f), e(c, a, f)
            if y is None:
                absents[libelles.get(f, f)].append((a, x))
            else:
                ecarts.append((a, nom, libelles.get(f, f), x, y))
    ecarts.sort(key=lambda t: -abs(t[4] - t[3]))
    autres = [f"« {compte} » ({plage([a for a, _ in l])}{', évaluées à zéro' if not any(x for _, x in l) else ''})"
              for compte, l in sorted(absents.items(), key=lambda t: (-len(t[1]), t[0]))]
    lignes += ["", f"Compte par compte : {fr(len(ecarts), 0)} des {fr(comptes, 0)} recettes de budgets annexes et de comptes "
               f"spéciaux votées pour les années dont l'exécution est publiée, de {arretees[0]} à {arretees[-1]}, se "
               f"retrouvent, sous le même identifiant, dans le projet de loi d'approbation des comptes de l'année."
               + (f" Les {fr(comptes - len(ecarts), 0)} autres n'y ont pas de recettes sous cet identifiant : "
                  f"{', '.join(autres[:-1]) + ' et ' if len(autres) > 1 else ''}{autres[-1]}." if autres else "")
               + f" Les {GRANDS_ECARTS_RECETTES} plus grands écarts entre les recettes d'un compte et leur évaluation, "
               f"en milliards d'euros :", "", "| Année | Catégorie | Compte | Votées | Exécutées | Écart |",
               "|---|---|---|---|---|---|"]
    lignes += [f"| {a} | {nom} | {libelle} | {md(x)} | {md(y)} | {ecart(x, y)} |"
               for a, nom, libelle, x, y in ecarts[:GRANDS_ECARTS_RECETTES]]
    lignes.append("")
    return lignes


# 19. Financement voté. Le tableau de financement de l'article d'équilibre de chaque loi de finances initiale et le
# plafond de la variation de la dette négociable à plus d'un an, contre le tableau de financement du projet de loi
# d'approbation des comptes de la même année (article 2).
def amortissement_nominal(x):
    """L'amortissement du nominal de la dette à moyen et long termes d'un tableau de financement (concept → montant) :
    sa ligne, depuis 2016 ; à défaut, l'amortissement à moyen et long termes moins les suppléments d'indexation ; à
    défaut, l'amortissement à long terme et à moyen terme ; None si le tableau ne donne aucun amortissement."""
    if "LOLF.AMORTISSEMENT_DETTE_NOMINAL" in x:
        return x["LOLF.AMORTISSEMENT_DETTE_NOMINAL"]
    if "LOLF.AMORTISSEMENT_DETTE_MLT" in x:
        return x["LOLF.AMORTISSEMENT_DETTE_MLT"] - x.get("LOLF.SUPPLEMENTS_INDEXATION", 0)
    if "LOLF.AMORTISSEMENT_DETTE_LT" in x or "LOLF.AMORTISSEMENT_DETTE_MT" in x:
        return x.get("LOLF.AMORTISSEMENT_DETTE_LT", 0) + x.get("LOLF.AMORTISSEMENT_DETTE_MT", 0)
    return None


def partie_financement_vote(derniers):
    votes, executes, versions = collections.defaultdict(dict), collections.defaultdict(dict), {}
    for l in derniers.values():
        if l["perimetre_id"] != "ETAT_LF" or l["unite_id"] != "MD_EUR" or l["fonction_id"]:
            continue
        if l["concept_id"].endswith("_LFI"):
            votes[l["periode"]][l["concept_id"].removesuffix("_LFI")] = valeur(l)[0]
        elif l["source_id"].startswith(_LOI[:-1]):
            # Le premier projet publié pour l'exercice prime sur les rappels des projets suivants.
            k = (l["concept_id"], l["periode"])
            if k not in versions or l["version"] < versions[k]:
                versions[k] = l["version"]
                executes[l["periode"]][l["concept_id"]] = valeur(l)[0]
    annees = sorted(a for a in votes if "LOLF.PLAFOND_VARIATION_DETTE" in votes[a])
    if not annees:
        return []
    md = lambda x: "—" if x is None else fr(x / 1e9, 1)
    variation = lambda x: (x["LOLF.EMISSIONS_DETTE_MLT"] - amortissement_nominal(x)
                           if "LOLF.EMISSIONS_DETTE_MLT" in x and amortissement_nominal(x) is not None else None)
    lignes = ["## 19. Financement voté", "",
              f"Le tableau de financement que prévoit l'article d'équilibre de la loi de finances initiale de chaque année, "
              f"de {annees[0]} à {annees[-1]}, et le plafond qu'elle fixe à la variation nette, appréciée en fin d'année, de "
              f"la dette négociable de l'État d'une durée supérieure à un an, contre le tableau de financement du projet "
              f"de loi d'approbation des comptes de la même année. La variation de la dette est, pour l'un et l'autre, les "
              f"émissions de dette à moyen et long termes, nettes des rachats, moins l'amortissement du nominal de cette "
              f"dette. L'import vérifie que le tableau voté s'additionne, que son déficit est l'opposé du solde général de "
              f"l'article d'équilibre, et que le plafond égale la variation qu'il prévoit. Les lois de finances "
              f"rectificatives réécrivent le tableau et relèvent souvent le plafond en cours d'année (section 21).", "",
              "En milliards d'euros :", "",
              "| Année | Besoin de financement : voté | exécuté | Émissions de dette à moyen et long termes, nettes des "
              "rachats : votées | exécutées | Variation de la dette à plus d'un an : plafond voté | exécutée |",
              "|---|---|---|---|---|---|---|"]
    au_dessus = []
    for a in annees:
        v, e = votes[a], executes.get(a, {})
        plafond, constatee = v["LOLF.PLAFOND_VARIATION_DETTE"], variation(e)
        # Au-delà des arrondis au dixième de milliard des montants en jeu.
        if constatee is not None and constatee - plafond > 0.05e9 * 4:
            au_dessus.append(a)
        lignes.append(f"| {a} | {md(v.get('LOLF.BESOIN_FINANCEMENT'))} | {md(e.get('LOLF.BESOIN_FINANCEMENT'))} | "
                      f"{md(v.get('LOLF.EMISSIONS_DETTE_MLT'))} | {md(e.get('LOLF.EMISSIONS_DETTE_MLT'))} | {md(plafond)} | "
                      f"{md(constatee)} |")
    executees = [a for a in annees if variation(executes.get(a, {})) is not None]
    lignes += ["", f"Sur les {fr(len(executees), 0)} années dont l'exécution est publiée, la variation exécutée dépasse le "
               f"plafond de la loi de finances initiale en {fr(len(au_dessus), 0)} : "
               f"{', '.join(au_dessus[:-1]) + ' et ' if len(au_dessus) > 1 else ''}{au_dessus[-1] if au_dessus else ''}. "
               f"La base ne dit pas si le plafond en vigueur en fin d'année, celui de la dernière loi de finances de "
               f"l'année, a été respecté.", ""]
    return lignes


# 20. Plafonds d'emplois votés : celui des emplois de l'État que fixe l'article d'équilibre de chaque loi de finances
# initiale, sa répartition par ministère et par budget annexe, et ceux des opérateurs, des établissements à autonomie
# financière et des autorités publiques indépendantes. Pour les emplois consommés, voir la section 22.
EMPLOIS_VOTES = ("LOLF.PLAFOND_EMPLOIS_LFI", "LOLF.BG_PLAFOND_EMPLOIS_LFI", "LOLF.BA_PLAFOND_EMPLOIS_LFI",
                 "LOLF.OPERATEURS_PLAFOND_EMPLOIS_LFI", "LOLF.EAF_PLAFOND_EMPLOIS_LFI", "LOLF.API_PLAFOND_EMPLOIS_LFI")


def partie_emplois_votes(derniers):
    v = {}
    for l in derniers.values():
        if l["perimetre_id"] == "ETAT_LF" and l["concept_id"] in EMPLOIS_VOTES and not l["fonction_id"]:
            v[(l["concept_id"], l["periode"], l["unite_id"])] = int(float(l["valeur"]))
    annees = sorted({a for _, a, _ in v})
    if not annees:
        return []
    n = lambda c, a, u="ETPT": "—" if (c, a, u) not in v else fr(v[(c, a, u)], 0)
    etat, bg, ba = EMPLOIS_VOTES[:3]
    ecarts = [(a, v[(etat, a, "ETPT")], v[(bg, a, "ETPT")] + v[(ba, a, "ETPT")]) for a in annees
              if (etat, a, "ETPT") in v and v[(etat, a, "ETPT")] != v[(bg, a, "ETPT")] + v[(ba, a, "ETPT")]]
    lignes = ["## 20. Plafonds d'emplois votés", "",
              f"Les plafonds d'emplois que fixe la loi de finances initiale de chaque année, de {annees[0]} à {annees[-1]} : "
              f"celui des emplois rémunérés par l'État, que fixe l'article d'équilibre et que la seconde partie de la loi "
              f"répartit par ministère et par budget annexe, puis ceux des opérateurs de l'État, des agents de droit local "
              f"des établissements à autonomie financière et des autorités publiques indépendantes. Les emplois de l'État "
              f"et des autorités se comptent en équivalents temps plein travaillé (ETPT), ceux des établissements à "
              f"autonomie financière en équivalents temps plein (ETP), et ceux des opérateurs en ETP jusqu'à la loi pour "
              f"2014, en ETPT depuis. L'import vérifie chaque tableau contre ses lignes et contre la phrase qui l'annonce, "
              f"et la section 2 refait ces sommes ; les lois de finances rectificatives les modifient en cours d'année "
              f"(section 21). Les projets de loi d'approbation des comptes ne donnent pas les emplois consommés. "
              f"La section 22 compare ces plafonds aux emplois que publient la Cour des comptes, la direction du "
              f"budget et la DGAFP.", "",
              "| Année | État (article d'équilibre) | Budget général | Budgets annexes | Opérateurs (ETP) | Opérateurs (ETPT) "
              "| Établissements à autonomie financière (ETP) | Autorités publiques indépendantes |",
              "|---|---|---|---|---|---|---|---|"]
    for a in annees:
        lignes.append(f"| {a} | {n(etat, a)} | {n(bg, a)} | {n(ba, a)} | {n(EMPLOIS_VOTES[3], a, 'ETP')} | "
                      f"{n(EMPLOIS_VOTES[3], a)} | {n(EMPLOIS_VOTES[4], a, 'ETP')} | {n(EMPLOIS_VOTES[5], a)} |")
    lignes.append("")
    if ecarts:
        lignes += [" ".join(f"Pour {a}, le tableau qui répartit le plafond des emplois de l'État par ministère et par "
                            f"budget annexe en compte {fr(t, 0)}, {fr(abs(t - e), 0)} de {'plus' if t > e else 'moins'} "
                            f"que l'article d'équilibre ({fr(e, 0)}) ; ses lignes en font la somme exacte."
                            for a, e, t in ecarts), ""]
    else:
        lignes += ["Chaque année, le tableau qui répartit le plafond des emplois de l'État en fait la somme exacte.", ""]
    return lignes


# 21. Lois de finances rectificatives. Les crédits qu'ouvre et qu'annule chacune, ajoutés à ceux de la loi de finances
# initiale de l'année, contre les dépenses et les engagements que présente le projet de loi d'approbation des comptes.
CATEGORIES_LFR = (("BG", "Budget général"), ("BA", "Budgets annexes"), ("CAS", "Comptes d'affectation spéciale"),
                  ("CCF", "Comptes de concours financiers"))
GRANDS_MOUVEMENTS = 15  # missions du budget général citées pour les crédits qu'une loi leur ouvre ou leur annule


def partie_lfr(derniers):
    lfr, lfi, executes = collections.defaultdict(float), {}, {}
    par_loi = collections.defaultdict(lambda: collections.defaultdict(float))  # (année, source) → (concept, fonction)
    lois = collections.defaultdict(set)
    concepts_executes = {c for _, d, a in VOTE_EXECUTE.values() for c in (d, a)}
    for l in derniers.values():
        if l["perimetre_id"] != "ETAT_LF" or l["unite_id"] != "EUR":
            continue
        c, k = l["concept_id"], (l["concept_id"], l["fonction_id"], l["periode"])
        if re.search(r"_LFR_(?:OUVERTURES|ANNULATIONS)", c):
            # Plusieurs lois dans l'année, et dans une même loi deux états d'une même catégorie : leurs crédits
            # s'ajoutent.
            lfr[k] += valeur(l)[0]
            par_loi[(l["periode"], l["source_id"])][(c, l["fonction_id"])] += valeur(l)[0]
            lois[l["periode"]].add(l["source_id"])
        elif c.endswith("_LFI"):
            lfi[k] = valeur(l)[0]
        elif c in concepts_executes and l["source_id"].startswith(_LOI[:-1]):
            if k not in executes or l["version"] < executes[k]["version"]:
                executes[k] = l
    executes = {k: valeur(l)[0] for k, l in executes.items()}
    if not lfr:
        return []
    titres = {s["id"]: s["titre"] for s in lire("tables/sources.csv")}
    numero = lambda s: (re.search(r"loi n° ([0-9]{4}-[0-9]+)", titres.get(s, "")) or re.search("(.*)", s)).group(1)
    libelles = {f["id"]: f["libelle"] for f in lire("tables/fonctions.csv")}
    parents = {f["id"]: f["parent_id"] for f in lire("tables/fonctions.csv")}
    annees = sorted(lois)
    md = lambda x: "—" if x is None else fr(x / 1e9, 1)
    mio = lambda x: "—" if not x else fr(x / 1e6, 1)
    ecart = lambda a, b: "—" if a is None or b is None else signe_arrondi((b - a) / 1e9, 1)
    lignes = ["## 21. Lois de finances rectificatives", "",
              f"Les crédits qu'ouvrent et qu'annulent, en cours d'année, les lois de finances rectificatives, et depuis "
              f"2023 les lois de finances de fin de gestion, de {annees[0]} à {annees[-1]} : "
              f"{fr(sum(len(s) for s in lois.values()), 0)} lois. La loi n° 2010-606 du 7 juin 2010, qui accorde la "
              f"garantie de l'État au mécanisme européen de stabilisation, n'en ouvre ni n'en annule. L'import vérifie "
              f"que le total de chaque état égale ce qu'ouvrent et annulent les articles de la loi, et la section 2 "
              f"refait les sommes des missions et des programmes. Les crédits votés de l'année sont ceux de la loi de "
              f"finances initiale (section 17), plus les ouvertures et moins les annulations de ces lois ; l'écart qui "
              f"reste avec les dépenses que présente le projet de loi d'approbation des comptes vient des décrets d'avance et "
              f"d'annulation, des reports de crédits de l'année précédente, des fonds de concours et des crédits restés "
              f"sans emploi, que la base ne lit pas encore.", "",
              "Lois de chaque année : " + " ; ".join(
                  f"{a} : {', '.join(sorted((numero(s) for s in lois[a]), key=lambda n: int(n.split('-')[1])))}"
                  for a in annees) + ".", ""]
    g = lambda c, a: lfr.get((c, "", a))
    for colonne, quoi, execute in (("CP", "Crédits de paiement", "Dépenses"),
                                   ("AE", "Autorisations d'engagement", "Autorisations d'engagement consommées")):
        lignes += [f"Budget général, {quoi[0].lower() + quoi[1:]}, en milliards d'euros :", "",
                   f"| Année | Loi de finances initiale | Ouverts | Annulés | Crédits votés | {execute} | Écart |",
                   "|---|---|---|---|---|---|---|"]
        for a in annees:
            initiale = lfi.get((f"LOLF.BG_{colonne}_LFI", "", a))
            ouverts, annules = g(f"LOLF.BG_{colonne}_LFR_OUVERTURES", a), g(f"LOLF.BG_{colonne}_LFR_ANNULATIONS", a)
            votes = None if initiale is None else initiale + (ouverts or 0) - (annules or 0)
            depenses = executes.get((VOTE_EXECUTE["BG"][1 if colonne == "CP" else 2], "", a))
            lignes.append(f"| {a} | {md(initiale)} | {md(ouverts)} | {md(annules)} | {md(votes)} | {md(depenses)} | "
                          f"{ecart(votes, depenses)} |")
        lignes.append("")
    lignes += ["Budgets annexes et comptes spéciaux dotés de crédits, crédits de paiement ouverts et annulés, en millions "
               "d'euros :", "",
               "| Année | " + " | ".join(f"{nom} : ouverts | annulés" for c, nom in CATEGORIES_LFR[1:]) + " |",
               "|---|" + "---|---|" * 3]
    for a in annees:
        lignes.append(f"| {a} | " + " | ".join(f"{mio(g(f'LOLF.{c}_CP_LFR_OUVERTURES', a))} | "
                                              f"{mio(g(f'LOLF.{c}_CP_LFR_ANNULATIONS', a))}"
                                              for c, _ in CATEGORIES_LFR[1:]) + " |")
    # Les missions et les programmes de ces lois contre ceux de la loi de finances initiale et du projet de loi
    # d'approbation des comptes de la même année.
    connus = collections.defaultdict(set)
    for (c, f, a) in list(lfi) + list(executes):
        connus[a].add(f)
    for l in derniers.values():
        if l["perimetre_id"] == "ETAT_LF" and l["source_id"].startswith(_LOI[:-1]) and l["fonction_id"]:
            connus[l["periode"]].add(l["fonction_id"])
    fonctions = {(f, a) for (c, f, a) in lfr if f}
    seules = sorted((a, f) for f, a in fonctions if f not in connus[a])
    lignes += ["", f"Missions et programmes : {fr(len(fonctions) - len(seules), 0)} des {fr(len(fonctions), 0)} missions, "
               f"budgets annexes, comptes et programmes que dotent ou annulent ces lois, année par année, se retrouvent "
               f"sous le même identifiant dans la loi de finances initiale ou le projet de loi d'approbation des comptes "
               f"de l'année. Les autres sont souvent des programmes créés par les lois rectificatives.", "",
               "| Année | Mission ou programme |", "|---|---|"]
    lignes += [f"| {a} | {libelles[f]}" + (f" ({libelles[parents[f]]})" if parents.get(f) else "") + " |"
               for a, f in seules]
    mouvements = []
    for (a, s), montants in par_loi.items():
        for (c, f), x in montants.items():
            if c in ("LOLF.BG_CP_LFR_OUVERTURES", "LOLF.BG_CP_LFR_ANNULATIONS") and f and parents.get(f) == "":
                mouvements.append((a, numero(s), libelles[f], "ouverts" if c.endswith("OUVERTURES") else "annulés", x))
    mouvements.sort(key=lambda m: -m[4])
    lignes += ["", f"Les {GRANDS_MOUVEMENTS} plus grandes ouvertures ou annulations de crédits de paiement d'une mission "
               f"du budget général par une seule loi, en milliards d'euros :", "",
               "| Année | Loi | Mission | Mouvement | Montant |", "|---|---|---|---|---|"]
    lignes += [f"| {a} | {n} | {m} | {sens} | {md(x)} |" for a, n, m, sens, x in mouvements[:GRANDS_MOUVEMENTS]]
    lignes.append("")
    return lignes


# Section 21, suite : les évaluations de recettes révisées (état A) et l'article d'équilibre des lois de finances
# rectificatives. Chaque loi donne la révision de ce qu'elle change ; celles d'une même année s'additionnent.
REVISIONS_LFR = (("Recettes fiscales nettes", "LOLF.BG_RECETTES_FISCALES_NETTES"),
                 ("Recettes non fiscales", "LOLF.BG_RECETTES_NON_FISCALES"),
                 ("Prélèvements sur recettes", "LOLF.BG_PRELEVEMENTS_SUR_RECETTES"))
GRANDES_REVISIONS = 10  # divisions de recettes du budget général citées pour la révision qu'une loi leur apporte
CONCEPTS_ETAT_A_LFR = {"LOLF.BG_RECETTES_FISCALES_BRUTES", "LOLF.BG_RECETTES_FISCALES_NETTES",
                       "LOLF.BG_RECETTES_NON_FISCALES", "LOLF.BG_PRELEVEMENTS_SUR_RECETTES",
                       "LOLF.BA_RECETTES_HORS_FDC", "LOLF.CAS_RECETTES", "LOLF.CCF_RECETTES"}


def partie_lfr_recettes(derniers):
    revisions = collections.defaultdict(float)  # (concept sans suffixe, fonction, année) → somme des lois, en euros
    par_loi = collections.defaultdict(dict)  # (année, source) → {(concept sans suffixe, fonction) : euros}
    initiales, executes, fonctions_lfi = {}, {}, collections.defaultdict(set)
    for l in derniers.values():
        if l["perimetre_id"] != "ETAT_LF" or valeur(l)[2] != "euros":
            continue
        c, f, a = l["concept_id"], l["fonction_id"], l["periode"]
        if c.endswith("_LFR"):
            revisions[(c[:-4], f, a)] += valeur(l)[0]
            par_loi[(a, l["source_id"])][(c[:-4], f)] = valeur(l)[0]
        elif c.endswith("_LFI"):
            fonctions_lfi[a].add(f)
            if (c[:-4], f, a) not in initiales or valeur(l)[1] < valeur(initiales[(c[:-4], f, a)])[1]:
                initiales[(c[:-4], f, a)] = l  # le montant le plus précis, quand deux tableaux le donnent
        elif l["source_id"].startswith(_LOI[:-1]):
            if (c, f, a) not in executes or l["version"] < executes[(c, f, a)]["version"]:
                executes[(c, f, a)] = l
    if not revisions:
        return []
    initiale = lambda c, a: valeur(initiales[(c, "", a)])[0] if (c, "", a) in initiales else None
    execute = lambda c, a: valeur(executes[(c, "", a)])[0] if (c, "", a) in executes else None
    titres = {s["id"]: s["titre"] for s in lire("tables/sources.csv")}
    numero = lambda s: (re.search(r"loi n° ([0-9]{4}-[0-9]+)", titres.get(s, "")) or re.search("(.*)", s)).group(1)
    libelles = {f["id"]: f["libelle"] for f in lire("tables/fonctions.csv")}
    parents = {f["id"]: f["parent_id"] for f in lire("tables/fonctions.csv")}
    md = lambda x: "—" if x is None else fr(x / 1e9, 1)
    ecart = lambda x, y: "—" if x is None or y is None else signe_arrondi((y - x) / 1e9, 1)
    # Toutes les lois, crédits compris ; celles dont la base ne lit pas le tableau d'équilibre laissent leur année
    # incomplète.
    lois = {l["source_id"]: l["periode"] for l in derniers.values()
            if l["perimetre_id"] == "ETAT_LF" and re.search(r"_LFR(?:_|$)", l["concept_id"])}
    equilibres = {s for (a, s), x in par_loi.items() if ("LOLF.RESULTAT_BUDGETAIRE", "") in x}
    non_lues = sorted(s for s in lois if s in rectificatives.EQUILIBRE_EN_IMAGE or s in illisibles_lfr())
    incompletes = {lois[s] for s in non_lues}
    annees = sorted(set(lois.values()))
    lignes = ["### Recettes et soldes révisés", "",
              f"Ce que ces lois révisent des évaluations de recettes de l'état A et des soldes de l'article d'équilibre : "
              f"{fr(len(lois), 0)} lois, dont la base lit le tableau d'équilibre de {fr(len(equilibres), 0)}. Chacune "
              f"ne donne que ce qu'elle change, et celles d'une même année s'additionnent : l'évaluation révisée est "
              f"celle de la loi de finances initiale (section 18) plus ces révisions. L'import vérifie chaque division "
              f"de l'état A révisé contre ses lignes, chaque compte contre ses sections et ses lignes, chaque catégorie "
              f"de la récapitulation contre ses divisions ; le tableau d'équilibre entre ses lignes, ses ressources "
              f"contre l'état A et ses charges contre les crédits que la loi ouvre et annule, au million près, et "
              f"chaque solde contre celui que donnent les états. La section 2 refait les sommes de l'état A."]
    if non_lues:
        lignes[-1] += ((" Années incomplètes, faute du tableau d'équilibre d'une de leurs lois : " if len(incompletes) > 1
                        else " Année incomplète, faute du tableau d'équilibre d'une de ses lois : ")
                       + plage(sorted(incompletes)) + " (" + " ; ".join(
                           f"loi n° {numero(s)}, " + ("tableau en image dans la page" if s in
                                                      rectificatives.EQUILIBRE_EN_IMAGE else
                                                      "page dont des octets nuls recouvrent les articles")
                           for s in sorted(non_lues, key=lambda s: lois[s])) + ").")
    lignes += ["", "Budget général et solde général, en milliards d'euros :", "",
               "| Année | Recettes fiscales nettes : initiale | révisions | révisée | exécutées | Écart | "
               "Solde général : initial | variations | révisé | exécuté | Écart |",
               "|---|---|---|---|---|---|---|---|---|---|---|"]
    for a in annees:
        r_i, r_r = initiale("LOLF.BG_RECETTES_FISCALES_NETTES", a), revisions.get(("LOLF.BG_RECETTES_FISCALES_NETTES",
                                                                                    "", a), 0)
        s_i, s_r = initiale("LOLF.RESULTAT_BUDGETAIRE", a), revisions.get(("LOLF.RESULTAT_BUDGETAIRE", "", a), 0)
        r_v = None if r_i is None else r_i + r_r
        s_v = None if s_i is None else s_i + s_r
        r_e = execute("LOLF.BG_RECETTES_FISCALES_NETTES", a)
        s_e = execute("LOLF.RESULTAT_BUDGETAIRE", a)
        s_e = execute("LOLF.RESULTAT_EXECUTION", a) if s_e is None else s_e
        lignes.append(f"| {a}{' *' if a in incompletes else ''} | {md(r_i)} | {md(r_r)} | {md(r_v)} | {md(r_e)} | "
                      f"{ecart(r_v, r_e)} | {md(s_i)} | {md(s_r)} | {md(s_v)} | {md(s_e)} | {ecart(s_v, s_e)} |")
    if incompletes:
        lignes += ["", "\\* Année incomplète : les révisions n'y comptent pas une loi dont la base ne lit pas le "
                   "tableau d'équilibre."]
    lignes += ["", "Loi par loi, révisions du budget général et variation du solde général, en milliards d'euros ; les "
               "dépenses nettes sont les crédits de paiement ouverts moins annulés, hors remboursements et dégrèvements :",
               "", "| Année | Loi | " + " | ".join(nom for nom, _ in REVISIONS_LFR) + " | Dépenses nettes | "
               "Solde général |", "|---|---|" + "---|" * (len(REVISIONS_LFR) + 2)]
    for s in sorted(lois, key=lambda s: (lois[s], int(numero(s).split("-")[1]) if "-" in numero(s) else 0)):
        a = lois[s]
        x = {c: v for (c, f), v in par_loi.get((a, s), {}).items() if f == ""}
        # Sans tableau d'équilibre, l'état A donne encore les recettes non fiscales et les prélèvements, pas les
        # recettes fiscales nettes ; une page sans l'état A ne donne rien.
        lu, etat_a = s in equilibres, s not in illisibles_lfr()
        cases = [md(x.get(c, 0)) if lu or (etat_a and c != "LOLF.BG_RECETTES_FISCALES_NETTES") else "—"
                 for _, c in REVISIONS_LFR]
        lignes.append(f"| {a} | {numero(s)} | " + " | ".join(cases) + " | "
                      f"{md(x.get('LOLF.BG_DEPENSES_NETTES_HORS_FDC', 0)) if lu else '—'} | "
                      f"{md(x.get('LOLF.RESULTAT_BUDGETAIRE', 0)) if lu else '—'} |")
    # Le solde général de chaque tableau d'équilibre contre la somme de ses soldes, à l'arrondi au million près.
    justes = [s for (a, s), x in par_loi.items() if s in equilibres and abs(
        x.get(("LOLF.RESULTAT_BUDGETAIRE", ""), 0) - x.get(("LOLF.SOLDE_BUDGET_GENERAL", ""), 0)
        - x.get(("LOLF.BA_SOLDE_HORS_FDC", ""), 0) - x.get(("LOLF.SOLDE_COMPTES_SPECIAUX", ""), 0)) <= 2e6]
    lignes += ["", f"Le solde général égale, à l'arrondi au million près de chacun de ses montants, la somme des soldes "
               f"du budget général, des budgets annexes et des comptes spéciaux dans {fr(len(justes), 0)} des "
               f"{fr(len(equilibres), 0)} tableaux d'équilibre."]
    # Les divisions, les lignes, les comptes et les sections de recettes que révisent ces lois, contre ceux de la loi
    # de finances initiale de la même année.
    revises = {(f, a) for (c, f, a) in revisions if f and c in CONCEPTS_ETAT_A_LFR}
    toutes = set().union(*fonctions_lfi.values())
    ailleurs = [(a, f) for f, a in revises if f not in fonctions_lfi[a] and f in toutes]
    seules = sorted((a, f) for f, a in revises if f not in toutes)
    lignes += ["", f"Divisions, lignes, comptes et sections de recettes : "
               f"{fr(len(revises) - len(ailleurs) - len(seules), 0)} des {fr(len(revises), 0)} que révisent ces lois, "
               f"année par année, se retrouvent sous le même identifiant dans la loi de finances initiale de l'année ; "
               f"{fr(len(ailleurs), 0)} autres, dans celle d'une autre année, dont la page écrit leur libellé comme "
               f"celle de la loi rectificative (« Retenue » ou « Retenues à la source », « assurance » ou « assurances »)"
               f". Les {fr(len(seules), 0)} dernières n'ont d'identifiant que dans ces lois : des lignes qu'elles créent, "
               f"ou que leur page écrit autrement que toute loi de finances initiale (un numéro de ligne que celle-ci "
               f"n'imprime pas, une section qu'elle omet) :", "", "| Année | Ligne | Rattachée à |", "|---|---|---|"]
    lignes += [f"| {a} | {libelles.get(f, f)} | {libelles.get(parents.get(f), '') or '—'} |" for a, f in seules]
    grandes = []
    for (a, s), x in par_loi.items():
        for (c, f), v in x.items():
            if f.startswith("LOLF.RECETTES.") and parents.get(f) == "" and c in CONCEPTS_ETAT_A_LFR:
                grandes.append((a, numero(s), libelles.get(f, f), v))
    grandes.sort(key=lambda t: -abs(t[3]))
    lignes += ["", f"Les {GRANDES_REVISIONS} plus grandes révisions d'une division de recettes du budget général par "
               f"une seule loi, en milliards d'euros :", "", "| Année | Loi | Division | Révision |", "|---|---|---|---|"]
    lignes += [f"| {a} | {n} | {d} | {signe_arrondi(v / 1e9, 1)} |" for a, n, d, v in grandes[:GRANDES_REVISIONS]]
    lignes.append("")
    return lignes


def illisibles_lfr():
    """Les lois de finances rectificatives dont la base ne lit pas les articles ni l'état A : page déclarée sans articles
    (SANS_ARTICLES), sauf quand le PDF du même texte les donne (TEXTE_EN_PDF)."""
    return set(rectificatives.SANS_ARTICLES) - set(rectificatives.TEXTE_EN_PDF)


# Section 21, fin : le tableau de financement que réécrit chaque loi de finances rectificative, et les plafonds de la
# dette et des emplois qu'elle change : des niveaux, que la loi suivante remplace. Le déficit du tableau se compare à
# celui que donnent la loi de finances initiale et les variations du solde général des lois de l'année jusqu'à celle-ci,
# à l'arrondi du tableau (0,05 Md€) et des soldes (0,5 M€ chacun) près ; la note du chiffre dit d'où vient un écart.
def partie_lfr_financement(derniers):
    titres = {s["id"]: s["titre"] for s in lire("tables/sources.csv")}
    numero = lambda s: re.search(r"loi n° ([0-9]{4}-[0-9]+)", titres[s]).group(1)
    initial, variations, niveaux, notes, lois = {}, {}, collections.defaultdict(dict), {}, {}
    for l in derniers.values():
        if l["perimetre_id"] != "ETAT_LF" or l["fonction_id"]:
            continue
        c, a, s = l["concept_id"], l["periode"], l["source_id"]
        if c == "LOLF.RESULTAT_BUDGETAIRE_LFI":
            initial[a] = valeur(l)[0]
        if not re.search(r"_LFR(?:_|$)", c):
            continue
        lois[s] = (a, l["version"])
        if c == "LOLF.RESULTAT_BUDGETAIRE_LFR":
            variations[s] = valeur(l)[0]
        elif c.endswith("_LFR_REVISE"):
            niveaux[s][c[:-len("_LFR_REVISE")]] = valeur(l)[0]
            if c.startswith("LOLF.DEFICIT_A_FINANCER") and l["notes"]:
                notes[s] = l["notes"]
    if not any(niveaux.values()):
        return []
    illisibles = illisibles_lfr()
    sans_equilibre = set(rectificatives.EQUILIBRE_EN_IMAGE) | illisibles  # variation du solde non lue
    md = lambda x: fr(x / 1e9, 1)
    ordre = lambda s: tuple(int(x) for x in numero(s).split("-"))

    def liste(ss, article=True):  # « les lois n° 2006-1771 et 2007-1824 », « loi n° 2011-900 »
        n = [numero(s) for s in sorted(ss, key=ordre)]
        quoi = ("la " if article else "") + "loi n° " if len(n) == 1 else ("les " if article else "") + "lois n° "
        return quoi + (", ".join(n[:-1]) + " et " if len(n) > 1 else "") + n[-1]

    absent = lambda s, sans: "illisible" if s in illisibles else "non mentionné" if s in sans else "inchangé"
    lignes_, compares, ecarts, rompues, dettes, emplois_ = [], 0, [], [], [], []
    for a in sorted({a for a, _ in lois.values()}):
        vote, termes, rompu = (-initial[a] if a in initial else None), 1, None
        for s in sorted((s for s in lois if lois[s][0] == a), key=lambda s: lois[s][1]):
            if s in sans_equilibre:
                rompu = rompu or s
            elif vote is not None and not rompu:
                vote -= variations.get(s, 0)
                termes += s in variations
            x = niveaux.get(s, {})
            deficit = x.get("LOLF.DEFICIT_A_FINANCER_DEFICIT_BUDGETAIRE", x.get("LOLF.DEFICIT_A_FINANCER"))
            compare = deficit is not None and vote is not None and not rompu
            if compare:
                compares += 1
                if abs(deficit - vote) > 0.05e9 + 0.5e6 * termes:
                    ecarts.append((a, s, deficit - vote))
            elif deficit is not None and rompu:
                rompues.append((a, s, rompu))
            dette, emplois = x.get("LOLF.PLAFOND_VARIATION_DETTE"), x.get("LOLF.PLAFOND_EMPLOIS")
            dettes += [a] if dette is not None else []
            emplois_ += [a] if emplois is not None else []
            if deficit is not None:
                cellule = md(deficit)
            elif s in rectificatives.FINANCEMENT_EN_IMAGE:
                cellule = "image"
            else:
                cellule = absent(s, rectificatives.SANS_FINANCEMENT)
            lignes_.append(
                f"| {a} | {numero(s)} | {cellule} | {md(vote) if vote is not None and not rompu else '—'} | "
                f"{signe_arrondi((deficit - vote) / 1e9, 1) if compare else '—'} | "
                f"{md(dette) if dette is not None else absent(s, rectificatives.SANS_FINANCEMENT)} | "
                f"{fr(emplois, 0) if emplois is not None else absent(s, rectificatives.SANS_PLAFOND_EMPLOIS)} |")
    lignes = ["### Financement et plafonds révisés", "",
              "Le tableau de financement de l'article d'équilibre, que chaque loi réécrit, et les plafonds de la "
              "variation de la dette négociable de l'État d'une durée supérieure à un an et des emplois rémunérés par "
              "l'État, qu'elle change : des niveaux, que la loi suivante de l'année remplace, et non des variations. "
              "L'import vérifie que chaque tableau s'additionne, et qu'un plafond de la dette que fixe une loi égale "
              "les émissions de dette à moyen et long termes, nettes des rachats, moins l'amortissement de leur "
              "nominal, à l'arrondi de ces montants près. Le déficit du tableau est l'évaluation du Gouvernement pour "
              "l'année ; il se compare ici au déficit voté, celui de la loi de finances initiale (section 18) et des "
              "variations du solde général que donnent les tableaux d'équilibre des lois de l'année jusqu'à celle-ci "
              "(partie précédente), à l'arrondi du tableau près (0,05 Md€).",
              "", "Loi par loi, en milliards d'euros, et en équivalents temps plein travaillé pour les emplois. Un "
              "plafond « inchangé » reste celui de la loi précédente de l'année, à défaut celui de la loi de finances "
              "initiale ; « non mentionné » : la loi n'en dit rien (ni tableau de financement ni plafond de la dette "
              f"dans {liste(rectificatives.SANS_FINANCEMENT)}, pas de plafond des emplois dans "
              f"{liste(rectificatives.SANS_PLAFOND_EMPLOIS)}) ; « image » : la page donne le tableau en image "
              f"({liste(rectificatives.FINANCEMENT_EN_IMAGE, False)})"
              + (f" ; « illisible » : la page ne laisse pas lire les articles ({liste(illisibles, False)})"
                 if illisibles else "") + " :",
              "", "| Année | Loi | Déficit à financer | Déficit voté | Écart | Plafond de la dette | "
              "Plafond des emplois |", "|---|---|---|---|---|---|---|"] + lignes_
    lignes += ["", f"Le déficit à financer égale le déficit voté dans {fr(compares - len(ecarts), 0)} des "
               f"{fr(compares, 0)} lois où les deux se comparent."]
    if ecarts:
        lignes += [f"Il s'en écarte dans {fr(len(ecarts), 0)} ; la note du chiffre dit d'où vient l'écart, d'après les "
                   "documents parlementaires :", ""]
        lignes += [f"- {a}, loi n° {numero(s)} : {signe_arrondi(e / 1e9, 1)} Md€. "
                   + (notes[s] if s in notes else "**Écart sans explication déclarée.**") for a, s, e in ecarts]
    if rompues:
        par_cause = collections.defaultdict(list)
        for a, s, r in rompues:
            par_cause[(a, r)].append(s)
        causes = [f"en {a}, {liste(ss)} ({'page illisible' if r in illisibles else 'tableau d’équilibre en image'} "
                  f"de la loi n° {numero(r)})" for (a, r), ss in sorted(par_cause.items())]
        lignes += ["", "Ne se comparent pas, faute de la variation du solde d'une loi précédente de l'année : "
                   + " ; ".join(causes) + "."]
    sans_ecart = sorted(s for s in notes if s not in {s for _, s, _ in ecarts})
    if sans_ecart:
        lignes += ["", "**Note d'écart sur un déficit qui ne s'écarte pas du déficit voté** : "
                   + ", ".join(f"loi n° {numero(s)}" for s in sans_ecart) + "."]
    def compte(annees):  # « 2008 (2 lois), 2009 (3 lois), 2010 et 2020 (4 lois) »
        n = [f"{a}{f' ({fr(annees.count(a), 0)} lois)' if annees.count(a) > 1 else ''}" for a in sorted(set(annees))]
        return (", ".join(n[:-1]) + " et " if len(n) > 1 else "") + n[-1]

    lignes += ["", f"Le plafond de la dette est fixé de nouveau par {fr(len(dettes), 0)} lois, en {compte(dettes)} ; "
               f"celui des emplois par {fr(len(emplois_), 0)}, en {compte(emplois_)}. La plupart de ces lois modifient "
               "aussi, en seconde partie, sa répartition par ministère et par budget annexe : partie suivante.", ""]
    return lignes


# Section 21, fin : les tableaux de la seconde partie de la loi de finances initiale qui répartissent les plafonds
# d'emplois, que modifient des lois rectificatives. Une loi ne donne que les lignes qu'elle change ou insère : le tableau
# qu'elle révise est celui de la loi de finances initiale, ou de la loi précédente de l'année qui l'a modifié, dont elle
# remplace ces lignes. Il doit faire les mêmes sommes que celui de la loi de finances initiale, et le total général du
# tableau de l'État égaler le plafond des emplois que fixe l'article d'équilibre de la loi, ou celui qui court.
PLAFONDS_TABLEAUX = re.compile(r"LOLF\.(BG|BA|OPERATEURS|EAF|API)_PLAFOND_EMPLOIS_(LFI|LFR_REVISE)")
NOMS_TABLEAUX_EMPLOIS = {"ETAT": "État", "OPERATEURS": "Opérateurs", "EAF": "Établissements à autonomie financière",
                         "API": "Autorités publiques indépendantes"}
nom_tableau = lambda sorte: NOMS_TABLEAUX_EMPLOIS[sorte] if sorte == "ETAT" else NOMS_TABLEAUX_EMPLOIS[sorte].lower()


def ecarts_emplois(sorte, table, plafond, parents):
    """Les sommes d'un tableau de plafonds d'emplois qui ne tombent pas juste : [(ligne, nombre, somme de ses
    parties)]. `table` : (partie, fonction) → nombre, la fonction vide pour un total ; `plafond` : celui que le total
    général du tableau de l'État doit égaler, ou None."""
    ecarts = []
    if sorte == "ETAT":
        for p in ("BG", "BA"):
            somme = sum(v for (q, f), v in table.items() if q == p and f)
            if table.get((p, "")) != somme:
                ecarts.append(("budget général" if p == "BG" else "budgets annexes", table.get((p, "")), somme))
        total = table.get(("BG", ""), 0) + table.get(("BA", ""), 0)
        if plafond is not None and total != plafond:
            ecarts.append(("plafond de l'article d'équilibre", plafond, total))
        return ecarts
    fonctions_ = {f: v for (_, f), v in table.items() if f}
    parties = list(fonctions_.values())
    if sorte in ("OPERATEURS", "EAF"):
        for f, v in fonctions_.items():
            enfants = [w for g, w in fonctions_.items() if parents.get(g) == f]
            if enfants and v != sum(enfants):
                ecarts.append((f, v, sum(enfants)))
        parties = [v for f, v in fonctions_.items() if parents.get(f) not in fonctions_]
    if table.get((sorte, "")) != sum(parties):
        ecarts.append(("total", table.get((sorte, "")), sum(parties)))
    return ecarts


def partie_lfr_emplois(derniers):
    titres = {s["id"]: s["titre"] for s in lire("tables/sources.csv")}
    numero = lambda s: re.search(r"loi n° ([0-9]{4}-[0-9]+)", titres[s]).group(1)
    parents = {f["id"]: f["parent_id"] for f in lire("tables/fonctions.csv")}
    initial, revise = collections.defaultdict(dict), collections.defaultdict(lambda: collections.defaultdict(dict))
    unites, versions, notes, plafonds_lfi, plafonds_lfr = {}, {}, collections.defaultdict(collections.Counter), {}, {}
    for l in derniers.values():
        if l["perimetre_id"] != "ETAT_LF":
            continue
        a, s, c = l["periode"], l["source_id"], l["concept_id"]
        if c == "LOLF.PLAFOND_EMPLOIS_LFI" and not l["fonction_id"]:
            plafonds_lfi[a] = int(float(l["valeur"]))
        elif c == "LOLF.PLAFOND_EMPLOIS_LFR_REVISE" and not l["fonction_id"]:
            plafonds_lfr[s] = (a, int(float(l["valeur"])))
            versions[s] = l["version"]
        m = PLAFONDS_TABLEAUX.fullmatch(c)
        if m is None:
            continue
        sorte = "ETAT" if m.group(1) in ("BG", "BA") else m.group(1)
        if m.group(2) == "LFI":
            initial[(a, sorte)][(m.group(1), l["fonction_id"])] = int(float(l["valeur"]))
            unites[(a, sorte)] = l["unite_id"]
        else:
            revise[(a, sorte)][s][(m.group(1), l["fonction_id"])] = int(float(l["valeur"]))
            versions[s] = l["version"]
            if l["notes"]:
                notes[(s, sorte)][l["notes"]] += 1
    if not revise:
        return []
    total = lambda sorte, table: table.get(("BG", ""), 0) + table.get(("BA", ""), 0) if sorte == "ETAT" \
        else table.get((sorte, ""))
    lignes_, en_ecart, compares, remarques = [], [], 0, []
    # Une loi qui fixe un nouveau plafond des emplois de l'État sans changer le tableau qui le répartit : le tableau de
    # l'année doit déjà en faire la somme.
    for a in {a for a, _ in plafonds_lfr.values()} - {a for a, sorte in revise if sorte == "ETAT"}:
        revise[(a, "ETAT")] = {}
    for (a, sorte) in sorted(revise, key=lambda x: (x[0], list(NOMS_TABLEAUX_EMPLOIS).index(x[1]))):
        table, plafond = dict(initial[(a, sorte)]), plafonds_lfi.get(a)
        # Les lois rectificatives de l'année, dans l'ordre de leurs textes : chacune peut fixer le plafond de l'État.
        for s in sorted({s for (b, _), lois in revise.items() if b == a for s in lois} |
                        {s for s, (b, _) in plafonds_lfr.items() if b == a}, key=lambda s: versions[s]):
            plafond = plafonds_lfr[s][1] if s in plafonds_lfr else plafond
            if s not in revise[(a, sorte)]:
                if sorte == "ETAT" and s in plafonds_lfr and initial[(a, sorte)]:
                    compares += 1
                    ecarts = ecarts_emplois(sorte, table, plafond, parents)
                    en_ecart += [(a, s, sorte, e) for e in ecarts]
                    lignes_.append(f"| {a} | {numero(s)} | {NOMS_TABLEAUX_EMPLOIS[sorte]} ({unites[(a, sorte)]}) | "
                                   f"aucun | {fr(total(sorte, table), 0)} | {fr(total(sorte, table), 0)} | "
                                   f"{'justes' if not ecarts else '**en écart**'} |")
                continue
            avant = total(sorte, table)
            table.update(revise[(a, sorte)][s])
            ecarts = ecarts_emplois(sorte, table, plafond if sorte == "ETAT" else None, parents)
            compares += 1
            en_ecart += [(a, s, sorte, e) for e in ecarts]
            lignes_.append(f"| {a} | {numero(s)} | {NOMS_TABLEAUX_EMPLOIS[sorte]} ({unites[(a, sorte)]}) | "
                           f"{fr(len(revise[(a, sorte)][s]), 0)} | {fr(avant, 0) if avant is not None else '—'} | "
                           f"{fr(total(sorte, table), 0)} | {'justes' if not ecarts else '**en écart**'} |")
            remarques += [f"- {a}, loi n° {numero(s)}, {nom_tableau(sorte)} ({fr(k, 0)} "
                          f"chiffre{'s' if k > 1 else ''}) : « {n} »" for n, k in sorted(notes[(s, sorte)].items())]
    lignes = ["### Plafonds d'emplois révisés", "",
              "Les tableaux de la seconde partie de la loi de finances initiale qui répartissent les plafonds d'emplois "
              "(section 20), que modifient des lois rectificatives : celui des emplois de l'État, par ministère et par "
              "budget annexe, celui des opérateurs de l'État, par mission et par programme, et celui des autorités "
              "publiques indépendantes. Une loi ne donne que les lignes qu'elle change ou insère, des niveaux : le "
              "tableau qu'elle révise est celui de la loi de finances initiale, dont elle remplace ces lignes. L'import "
              "vérifie l'ancien nombre de chaque ligne contre la loi de finances initiale ; le rapport refait ici les "
              "sommes de chaque tableau révisé (ministères et budget général, budgets annexes, programmes et mission, "
              "missions et total, autorités et total), et compare le total général du tableau de l'État au plafond des "
              "emplois que fixe l'article d'équilibre de la même loi (partie précédente).", "",
              "| Année | Loi | Tableau | Chiffres de la loi | Total initial | Total révisé | Sommes |",
              "|---|---|---|---|---|---|---|"] + lignes_
    justes = compares - len({(a, s, t) for a, s, t, _ in en_ecart})
    lignes += ["", f"Les {fr(compares, 0)} tableaux révisés font toutes leurs sommes." if justes == compares else
               f"{fr(justes, 0)} des {fr(compares, 0)} tableaux révisés font toutes leurs sommes ; les autres :"]
    if en_ecart:
        lignes += [""] + [f"- {a}, loi n° {numero(s)}, {nom_tableau(t)} : {quoi} "
                          f"{fr(v, 0) if v is not None else '—'}, ses parties {fr(somme, 0)}."
                          for a, s, t, (quoi, v, somme) in en_ecart]
    if remarques:
        lignes += ["", "Les notes des chiffres disent ce que la loi fait d'autre que changer le nombre d'une ligne :", ""]
        lignes += remarques
    return lignes + [""]


# 22. Emplois consommés : ceux de l'État budgets annexes compris, du budget général et des budgets annexes, tels que
# les donnent la Cour des comptes, la direction du budget et la DGAFP, contre le plafond de même champ que fixent la loi de finances initiale de
# l'année (l'article d'équilibre, ou la ligne « I. Budget général » ou « II. Budgets annexes » du tableau qui le
# répartit) et, s'il y a lieu, la dernière loi rectificative de l'année qui le change.
EMPLOIS_CONSOMMES = {"LOLF.EMPLOIS_CONSOMMES": ("État, budgets annexes compris", "LOLF.PLAFOND_EMPLOIS"),
                     "LOLF.BG_EMPLOIS_CONSOMMES": ("budget général", "LOLF.BG_PLAFOND_EMPLOIS"),
                     "LOLF.BA_EMPLOIS_CONSOMMES": ("budgets annexes", "LOLF.BA_PLAFOND_EMPLOIS")}
PRODUCTEURS_EMPLOIS = {"ccomptes": "Cour des comptes", "budget": "Direction du budget", "dgafp": "DGAFP"}
# Les données d'un projet de loi de règlement de la direction du budget (budget.emplois-plr<année>) reprennent les
# emplois de l'année précédente : ceux de l'année que porte la source l'emportent, à défaut ce rappel.
SOURCE_EMPLOIS_BUDGET = re.compile(r"budget\.emplois-plr([0-9]{4})")


def suite_annees(annees):
    """« 2006, 2007, 2010, 2011 et 2016 à 2020 » : des années, celles qui se suivent réunies."""
    groupes = []
    for a in sorted(annees):
        if groupes and a == groupes[-1][-1] + 1:
            groupes[-1].append(a)
        else:
            groupes.append([a])
    textes = []
    for g in groupes:
        textes += [f"{g[0]} à {g[-1]}"] if len(g) > 2 else [str(a) for a in g]
    return textes[0] if len(textes) == 1 else ", ".join(textes[:-1]) + " et " + textes[-1]


def etpt(x):
    """Un nombre d'ETPT, avec les décimales qu'il a."""
    return fr(x, decimales_utiles(x))


def partie_emplois_consommes(derniers):
    consommes, initiaux, revises, rappels = collections.defaultdict(dict), {}, {}, set()
    for l in sorted(derniers.values(), key=lambda l: l["source_id"], reverse=True):
        if l["perimetre_id"] != "ETAT_LF" or l["fonction_id"] or l["unite_id"] != "ETPT":
            continue
        c, a = l["concept_id"], l["periode"]
        budget = SOURCE_EMPLOIS_BUDGET.fullmatch(l["source_id"])
        if c in EMPLOIS_CONSOMMES and (budget is None or budget.group(1) == a
                                       or "budget" not in consommes[(a, c)]):
            consommes[(a, c)][l["source_id"].split(".")[0]] = float(l["valeur"])
            if budget is not None:
                (rappels.add if budget.group(1) != a else rappels.discard)((a, c))
        for consomme, (_, plafond) in EMPLOIS_CONSOMMES.items():
            if c == plafond + "_LFI":
                initiaux[(a, consomme)] = int(float(l["valeur"]))
            elif c == plafond + "_LFR_REVISE" and ((a, consomme) not in revises
                                                    or l["version"] > revises[(a, consomme)][0]):
                revises[(a, consomme)] = (l["version"], int(float(l["valeur"])))  # la dernière loi de l'année
    if not consommes:
        return []
    lignes = ["## 22. Emplois consommés", "",
              "Les emplois de l'État consommés dans l'année, en équivalents temps plein travaillé (ETPT) : tels que les "
              "donne le rapport de la Cour des comptes sur le budget de l'année (sur l'année suivante pour 2008), pour "
              "l'État budgets annexes compris ou pour le budget général seul, selon ce que dit le rapport ; tels que "
              "la direction du budget les publie avec les données des projets de loi de règlement pour 2019 et 2020 "
              "(synthèse des rapports annuels de performances), pour le budget général et les budgets annexes, et pour "
              "2018 tels que les reprend la synthèse de 2019 (marqués « rappel ») ; et tels que la DGAFP les reprend "
              "des textes de règlement et des rapports annuels de performances dans son rapport annuel de l'année "
              "suivante, pour 2006, 2007, 2010, 2011, 2016, 2017 et depuis 2021, pour l'État, le budget général et "
              "les budgets annexes (2006 : le rappel qu'en donne l'édition 2007-2008). Chacun se "
              "compare au plafond de même champ, celui de l'article d'équilibre ou la ligne « I. Budget général » ou "
              "« II. Budgets annexes » du tableau qui le répartit, que fixe la loi de finances initiale (section 20) et "
              "que peut changer une loi rectificative (section 21) : le plafond de l'année est celui de la dernière loi "
              "qui le fixe ; l'écart se calcule sur le chiffre de la Cour, à défaut sur celui de la direction du budget, "
              "à défaut sur celui de la DGAFP. L'import "
              "vérifie que chaque plafond que cite la Cour est celui que la base lit dans ces lois ; la section 6 "
              "compare les deux sources.", "",
              "| Année | Emplois | Cour des comptes | Direction du budget | DGAFP | Plafond initial | Plafond rectifié | "
              "Consommés − plafond de l'année |", "|---|---|---|---|---|---|---|---|"]
    ecarts, rang = [], lambda x: (x[0][0], list(EMPLOIS_CONSOMMES).index(x[0][1]))
    for (a, c), valeurs in sorted(consommes.items(), key=rang):
        initial, revise = initiaux.get((a, c)), revises.get((a, c), (None, None))[1]
        plafond = revise if revise is not None else initial
        v = next(valeurs[p] for p in PRODUCTEURS_EMPLOIS if p in valeurs)
        if plafond is not None:
            ecarts.append((a, c, v - plafond))
        lignes.append(f"| {a} | {EMPLOIS_CONSOMMES[c][0]} | "
                      + " | ".join(etpt(valeurs[p]) + (" (rappel)" if p == "budget" and (a, c) in rappels else "")
                                   if p in valeurs else "—" for p in PRODUCTEURS_EMPLOIS) + " | "
                      f"{fr(initial, 0) if initial is not None else '—'} | "
                      f"{fr(revise, 0) if revise is not None else '—'} | "
                      f"{fr(v - plafond, decimales_utiles(v - plafond), True) if plafond is not None else '—'} |")
    lignes.append("")
    dessous = [e for e in ecarts if e[2] < 0]
    if ecarts and len(dessous) == len(ecarts):
        champs_ = []
        for c in EMPLOIS_CONSOMMES:
            liste = [e for e in dessous if e[1] == c]
            if liste:
                petit, grand = min(liste, key=lambda e: -e[2]), max(liste, key=lambda e: -e[2])
                champs_.append(f"{EMPLOIS_CONSOMMES[c][0]}, de {etpt(-petit[2])} ETPT de moins ({petit[0]}) à "
                               f"{etpt(-grand[2])} ({grand[0]})")
        lignes += [f"Chaque année, les emplois consommés restent sous le plafond de l'année : {' ; '.join(champs_)}.",
                   ""]
    elif ecarts:
        lignes += [f"Les emplois consommés dépassent ou atteignent le plafond de l'année en "
                   f"{', '.join(f'{a} ({EMPLOIS_CONSOMMES[c][0]})' for a, c, e in ecarts if e >= 0)}.", ""]
    votees = {int(a) for a, _ in initiaux}
    manquantes = set(range(min(votees), max(int(a) for a, _ in consommes) + 1)) - {int(a) for a, _ in consommes}
    if manquantes:
        lignes += [f"La base n'a pas d'emplois consommés pour {suite_annees(manquantes)}, faute d'un chiffre qu'elle "
                   f"sache lire dans les rapports de la Cour ; la direction du budget ne les donne en données ouvertes "
                   f"que de 2018 à 2020, et la DGAFP que pour 2006, 2007, 2010, 2011, 2016, 2017 et depuis 2021 : "
                   f"outils/importer_cour_comptes.py dit pourquoi, "
                   f"année par année.", ""]
    return lignes


# 23. Fonction publique (DGAFP) : les effectifs physiques au 31 décembre de chaque versant et de ses parties, et leurs
# sommes ; la consommation des emplois de l'État par ministère, ses sommes, et les ministères que la DGAFP nomme comme la
# loi de finances initiale de l'année.
VERSANTS = [("FP", "Ensemble"), ("FPE", "État"), ("FPE_MINISTERES", "dont ministères"), ("FPE_EPA", "dont EPA"),
            ("FPT", "Territoriale"), ("FPT_COLLECTIVITES", "dont collectivités"), ("FPT_EPA", "dont EPA"),
            ("FPH", "Hospitalière")]
SOMMES_VERSANTS = [("FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES", "FPE", ("FPE_MINISTERES", "FPE_EPA")),
                   ("FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES", "FPT", ("FPT_COLLECTIVITES", "FPT_EPA")),
                   ("FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES", "FP", ("FPE", "FPT", "FPH")),
                   ("FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES_YC_CONTRATS_AIDES", "FP", ("FPE", "FPT", "FPH"))]
NOMS_SOMMES = {("FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES", "FPE"): "État : ministères + EPA",
               ("FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES", "FPT"): "territoriale : collectivités + EPA",
               ("FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES", "FP"): "ensemble : trois versants",
               ("FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES_YC_CONTRATS_AIDES", "FP"): "ensemble avec contrats aidés : trois "
                                                                                 "versants avec contrats aidés"}
CONSOMMATION_DGAFP = {"LOLF.BG_EMPLOIS_CONSOMMES", "LOLF.BA_EMPLOIS_CONSOMMES", "LOLF.EMPLOIS_CONSOMMES",
                      "LOLF.BG_EMPLOIS_ECART_PLAFOND", "LOLF.BA_EMPLOIS_ECART_PLAFOND", "LOLF.EMPLOIS_ECART_PLAFOND",
                      "LOLF.BG_EMPLOIS_ECART_PLAFOND_LFI", "LOLF.BA_EMPLOIS_ECART_PLAFOND_LFI",
                      "LOLF.EMPLOIS_ECART_PLAFOND_LFI"}


def demi_unite(decimales):
    return 0.5 * 10 ** -decimales


def partie_fonction_publique(derniers):
    effectifs, emplois, decimales = {}, collections.defaultdict(dict), {}
    for k, l in sorted(derniers.items()):  # pour une même grandeur, la plus récente des éditions l'emporte
        if l["concept_id"].startswith("FONCTION_PUBLIQUE."):
            effectifs[(l["concept_id"], l["perimetre_id"], l["periode"])] = (float(l["valeur"]), int(l["decimales"]))
        elif l["source_id"].startswith("dgafp.") and l["concept_id"] in CONSOMMATION_DGAFP:
            emplois[l["periode"]][(l["concept_id"], l["fonction_id"])] = (float(l["valeur"]), int(l["decimales"]))
    if not effectifs and not emplois:
        return []
    lignes = ["## 23. Fonction publique : effectifs et emplois de l'État par ministère", ""]
    annees_ = sorted({a for _, _, a in effectifs})
    if annees_:
        hors, avec = "FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES", "FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES_YC_CONTRATS_AIDES"
        n = lambda c, p, a: fr(effectifs[(c, p, a)][0], 1) if (c, p, a) in effectifs else "—"
        lignes += [f"Les effectifs physiques au 31 décembre de la fonction publique, en milliers de personnes, de "
                   f"{annees_[0]} à {annees_[-1]}, tels que les donne la DGAFP dans son rapport annuel (emplois principaux, "
                   f"tous statuts, en France hors Mayotte ; Siasp depuis 2009, d'autres sources avant) : hors "
                   f"bénéficiaires de contrats aidés, pour l'ensemble, chaque versant et leurs parties, et avec eux pour "
                   f"l'ensemble. Les notes des chiffres disent les ruptures de la série (2004, 2005, 2009, 2023, 2024).",
                   "", "| Année | " + " | ".join(nom for _, nom in VERSANTS) + " | Ensemble avec contrats aidés |",
                   "|---" * (len(VERSANTS) + 2) + "|"]
        for a in annees_:
            lignes.append(f"| {a} | " + " | ".join(n(hors, p, a) for p, _ in VERSANTS) + f" | {n(avec, 'FP', a)} |")
        lignes += ["", "Chaque total contre la somme de ses parties, à l'arrondi de leurs décimales près :", "",
                   "| Somme | Années comparées | Années en écart | Plus grand écart (total − parties) |", "|---|---|---|---|"]
        for c, total, parties in SOMMES_VERSANTS:
            comparees, en_ecart = [], []
            for a in annees_:
                if (c, total, a) not in effectifs or any((c, p, a) not in effectifs for p in parties):
                    continue
                v, d = effectifs[(c, total, a)]
                somme = sum(effectifs[(c, p, a)][0] for p in parties)
                marge = demi_unite(d) + sum(demi_unite(effectifs[(c, p, a)][1]) for p in parties)
                comparees.append(a)
                if depasse(v - somme, marge):
                    en_ecart.append((a, v - somme))
            if comparees:
                pire = plus_grand(en_ecart, lambda e: e[1]) if en_ecart else None
                lignes.append(f"| {NOMS_SOMMES[(c, total)]} | {plage(comparees)} | "
                              f"{suite_annees(int(a) for a, _ in en_ecart) if en_ecart else 'aucune'} | "
                              f"{fr(pire[1] * 1000, 0, True) + ' personnes en ' + pire[0] if pire else '—'} |")
        lignes += ["", "La DGAFP rétropole chaque ligne de ces tableaux à part : un total ne fait pas toujours la somme "
                   "de ses parties, ce que montre ce tableau sans le corriger.", ""]
    if emplois:
        fonctions_ = {f["id"]: f["libelle"] for f in lire("tables/fonctions.csv")}
        plafonds = collections.defaultdict(dict)
        for l in derniers.values():
            if l["concept_id"] in ("LOLF.BG_PLAFOND_EMPLOIS_LFI", "LOLF.BG_PLAFOND_EMPLOIS_LFR_REVISE") \
                    and l["fonction_id"]:
                cle = (l["periode"], l["fonction_id"])
                if l["concept_id"].endswith("_LFI"):
                    plafonds[cle].setdefault("initial", float(l["valeur"]))
                elif "revise" not in plafonds[cle] or l["version"] > plafonds[cle]["revise"][0]:
                    plafonds[cle]["revise"] = (l["version"], float(l["valeur"]))
        lignes += ["La consommation des emplois de l'État par ministère et par budget annexe, en ETPT, et son écart au "
                   "plafond de la loi de finances rectificative « corrigé des transferts d'emplois intervenus en cours de "
                   "gestion » (pour 2007, 2016 et 2017, au plafond de la loi de finances initiale corrigé de ces transferts ; "
                   "pour 2006, la consommation seule, que rappelle l'édition 2007-2008), "
                   "tels que les donne la DGAFP (section 22 pour les totaux). Chaque somme du tableau, à "
                   "l'arrondi de ses lignes près ; et les ministères qui ont une ligne du même nom dans la loi de "
                   "finances initiale de l'année, seuls à pouvoir se comparer à leur plafond.", "",
                   "| Année | Ministères | avec une ligne du même nom dans la loi de l'année | Ministères − budget général | "
                   "Budgets annexes − leur total | Budget général + budgets annexes − total | Écarts au plafond : "
                   "ministères − budget général |", "|---|---|---|---|---|---|---|"]
        autrement, au_dessus = [], []

        def ecart_somme(table, concept_total, parties):
            if (concept_total, "") not in table:
                return "—"
            v, d = table[(concept_total, "")]
            termes = [table[p] for p in parties if p in table]
            ecart = v - sum(x for x, _ in termes)
            marge = demi_unite(d) + sum(demi_unite(e) for _, e in termes)
            return "juste" if not depasse(ecart, marge) else f"**{fr(ecart, 0 if ecart == int(ecart) else 2, True)}**"

        for a in sorted(emplois):
            table = emplois[a]
            ministeres = sorted({f for c, f in table if c.startswith("LOLF.BG_") and f})
            nommes = [f for f in ministeres if "initial" in plafonds.get((a, f), {})]
            autrement += [f"{a} : {fonctions_.get(f, f)}" for f in ministeres if f not in nommes]
            for f in nommes:
                v = table.get(("LOLF.BG_EMPLOIS_CONSOMMES", f))
                limite = plafonds[(a, f)].get("revise", (None, plafonds[(a, f)]["initial"]))[1]
                if v is not None and v[0] > limite:
                    au_dessus.append(f"{a} : {fonctions_.get(f, f)} ({etpt(v[0])} contre {etpt(limite)})")
            ba = sorted({f for c, f in table if c.startswith("LOLF.BA_") and f})
            bg, ba_, etat, ecart_bg = ("LOLF.BG_EMPLOIS_CONSOMMES", "LOLF.BA_EMPLOIS_CONSOMMES", "LOLF.EMPLOIS_CONSOMMES",
                                       "LOLF.BG_EMPLOIS_ECART_PLAFOND")
            if ("LOLF.BG_EMPLOIS_ECART_PLAFOND_LFI", "") in table:  # éditions 2017 et 2018 : écart au plafond initial
                ecart_bg = "LOLF.BG_EMPLOIS_ECART_PLAFOND_LFI"
            sommes_ = [ecart_somme(table, bg, [(bg, f) for f in ministeres]),
                       ecart_somme(table, ba_, [(ba_, f) for f in ba]),
                       ecart_somme(table, etat, [(bg, ""), (ba_, "")]),
                       ecart_somme(table, ecart_bg, [(ecart_bg, f) for f in ministeres])]
            lignes.append(f"| {a} | {len(ministeres)} | {len(nommes)} | " + " | ".join(sommes_) + " |")
        lignes.append("")
        if autrement:
            lignes += ["Ministères sans ligne du même nom dans la loi de finances initiale de l'année, qui ne se "
                       "comparent donc pas à un plafond : " + " ; ".join(autrement) + ".", ""]
        lignes += [("Ministères dont la consommation dépasse le plafond voté de l'année, celui de la dernière loi "
                    "rectificative qui change leur ligne, à défaut de la loi de finances initiale : "
                    + " ; ".join(au_dessus) + ". La DGAFP compare la consommation à un plafond corrigé des transferts "
                    "d'emplois de la gestion, qui peut être plus haut.") if au_dessus else
                   "Aucun ministère ne consomme plus que le plafond voté de l'année.", ""]
    return lignes


# 24. Dépenses fiscales : le coût que chiffre chaque tome II des « Évaluations des voies et moyens », au total, par impôt
# et d'un tome à l'autre, face aux recettes fiscales nettes du budget général.
SOURCE_DEPENSES_FISCALES = re.compile(r"budget\.depenses-fiscales-plf([0-9]{4})")


def md(x, decimales=1, signe=False):
    """Des millions d'euros écrits en milliards."""
    return fr(x / 1000, decimales, signe)


def partie_depenses_fiscales(derniers):
    tomes = collections.defaultdict(dict)  # projet de loi → {(numéro, année): ligne}
    for l in derniers.values():
        trouve = SOURCE_DEPENSES_FISCALES.fullmatch(l["source_id"])
        if trouve and l["concept_id"] == "LOLF.DEPENSE_FISCALE":
            tomes[int(trouve.group(1))][(l["fonction_id"].rsplit(".", 1)[1], int(l["periode"]))] = l
    if not tomes:
        return []
    libelles = {f["id"].rsplit(".", 1)[1]: f["libelle"] for f in lire("tables/fonctions.csv")
                if f["parent_id"] == "LOLF.DEPENSE_FISCALE"}
    recettes = {}
    for l in derniers.values():
        if l["concept_id"] == "LOLF.BG_RECETTES_FISCALES_NETTES" and l["perimetre_id"] == "ETAT_LF" \
                and not l["fonction_id"] and not l["traitements"]:
            recettes[int(l["periode"])] = valeur(l)[0] / 1e6
    lignes = ["## 24. Dépenses fiscales", "",
              "Le coût de chaque dépense fiscale, en millions d'euros, tel que le chiffre le tome II de l'annexe "
              "« Évaluations des voies et moyens » des projets de loi de finances pour "
              f"{suite_annees(set(tomes))} : pour chaque dépense, l'avant-dernière année (« réalisation », une estimation), "
              "la dernière et celle du projet de loi (prévisions). Les tomes des projets de loi pour 2020 à 2023 sont lus dans "
              "les classeurs de data.economie.gouv.fr, les autres dans leur PDF (budget.gouv.fr, qui refuse les robots, "
              "ou l'Assemblée nationale) ; budget.gouv.fr ne publie plus les tomes d'avant le projet de loi pour 2019. "
              "Un tome ne chiffre pas toutes les "
              "dépenses qu'il recense (« nc », non chiffré ; « ε », moins de 0,5 million d'euros ; « - », sans effet "
              "budgétaire) : la somme ci-dessous est celle des seules dépenses chiffrées, année par année. Elle est "
              "inférieure au total que le tome annonce pour les années de prévision, où il reprend le dernier montant "
              "connu d'une dépense qu'il ne chiffre pas ; ce total annoncé n'est pas lu. Les recettes "
              "fiscales nettes du budget général sont celles que présente le projet de loi d'approbation des comptes de l'année "
              "(section 18) : le rapport des deux n'est qu'un ordre de grandeur, une dépense fiscale n'étant pas une "
              "recette perdue à comportement inchangé, et certaines portant sur des impôts locaux ou affectés.", "",
              "| Projet de loi de finances | Année | Statut | Dépenses chiffrées | Somme (Md€) | Recettes fiscales nettes "
              "constatées (Md€) | Somme / recettes |", "|---|---|---|---|---|---|---|"]
    sommes = {}
    for plf in sorted(tomes):
        for annee in sorted({a for _, a in tomes[plf]}):
            chiffres = [l for (_, a), l in tomes[plf].items() if a == annee]
            somme = sum(float(l["valeur"]) for l in chiffres)
            sommes[(plf, annee)] = (somme, {n for (n, a) in tomes[plf] if a == annee})
            statut = "réalisation" if chiffres[0]["statut"] == "estimation" else "prévision"
            recette = recettes.get(annee)
            lignes.append(f"| {plf} | {annee} | {statut} | {len(chiffres)} | {md(somme)} | "
                          f"{md(recette) if recette is not None else '—'} | "
                          f"{fr(100 * somme / recette, 1) + ' %' if recette else '—'} |")
    # D'un tome à l'autre : les dépenses qu'ils chiffrent tous deux pour une même année.
    lignes += ["", "D'un tome au suivant, le chiffrage d'une même année change : la prévision devient une réalisation, "
               "et des dépenses entrent dans le chiffrage ou en sortent. Sur les seules dépenses que deux tomes "
               "successifs chiffrent tous deux pour une année, en milliards d'euros :", "",
               "| Année | Tome | Tome suivant | Dépenses chiffrées par les deux | Somme, premier tome | Somme, tome suivant "
               "| Révision | Dépenses révisées |", "|---|---|---|---|---|---|---|---|"]
    for plf in sorted(tomes):
        if plf + 1 not in tomes:
            continue
        for annee in sorted({a for _, a in tomes[plf]} & {a for _, a in tomes[plf + 1]}):
            communs = sorted(sommes[(plf, annee)][1] & sommes[(plf + 1, annee)][1])
            avant = sum(float(tomes[plf][(n, annee)]["valeur"]) for n in communs)
            apres = sum(float(tomes[plf + 1][(n, annee)]["valeur"]) for n in communs)
            revisees = sum(1 for n in communs if float(tomes[plf][(n, annee)]["valeur"])
                           != float(tomes[plf + 1][(n, annee)]["valeur"]))
            lignes.append(f"| {annee} | {plf} | {plf + 1} | {len(communs)} | {md(avant)} | {md(apres)} | "
                          f"{md(apres - avant, 1, True)} | {revisees} |")
    # Par impôt, pour l'année de réalisation de chaque tome.
    par_impot = collections.defaultdict(dict)
    for plf in sorted(tomes):
        for (_, annee), l in tomes[plf].items():
            if annee == plf - 2:
                impot = l["notes"].removeprefix("Catégorie : ")
                par_impot[impot][plf] = par_impot[impot].get(plf, 0) + float(l["valeur"])
    lignes += ["", "Par impôt, pour l'année de réalisation de chaque tome, sous le nom que le tome donne à l'impôt (la "
               "taxe intérieure de consommation sur les produits énergétiques devient « Taxes intérieures de "
               "consommation », puis « Accise sur les énergies »), en milliards d'euros :", "",
               "| Impôt | " + " | ".join(f"{plf - 2} (tome {plf})" for plf in sorted(tomes)) + " |",
               "|---|" + "---|" * len(tomes)]
    for impot in sorted(par_impot, key=lambda i: -max(par_impot[i].values())):
        lignes.append(f"| {impot} | " + " | ".join(md(par_impot[impot][plf]) if plf in par_impot[impot] else "—"
                                                    for plf in sorted(tomes)) + " |")
    lignes.append("| Ensemble | " + " | ".join(md(sum(v.get(plf, 0) for v in par_impot.values()))
                                               for plf in sorted(tomes)) + " |")
    dernier = max(tomes)
    premieres = sorted(((float(l["valeur"]), n) for (n, a), l in tomes[dernier].items() if a == dernier - 2),
                       reverse=True)[:10]
    total = sommes[(dernier, dernier - 2)][0]
    lignes += ["", f"Les dix dépenses fiscales les plus coûteuses en {dernier - 2}, d'après le tome du projet de loi de "
               f"finances pour {dernier} : elles font {fr(100 * sum(v for v, _ in premieres) / total, 1)} % de la somme "
               "des dépenses chiffrées.", "", "| Numéro | Dépense fiscale | Coût (M€) |", "|---|---|---|"]
    for v, n in premieres:
        lignes.append(f"| {n} | {libelles.get(n, '')} | {fr(v, 0)} |")
    lignes.append("")
    return lignes


# 25. Niches sociales : le coût des allègements généraux, des exonérations ciblées et des exemptions d'assiette que
# donnent les annexes des projets de loi de financement et d'approbation des comptes de la sécurité sociale ; les sommes
# de leurs tableaux, et une édition contre l'autre.
SOURCE_NICHES = re.compile(r"secu\.(plfss|placss)([0-9]{4})-annexe[0-9]")
RUBRIQUES_NICHES = [("Allègements généraux", re.compile(r"ALL[EÈ]GEMENTS G[EÉ]N[EÉ]RAUX")),
                    ("Exonérations ciblées compensées", re.compile(r"EXON[EÉ]RATIONS CIBL[EÉ]ES COMPENS[EÉ]ES")),
                    ("Exonérations non compensées", re.compile(r"EXON[EÉ]RATIONS NON COMPENS[EÉ]ES"))]


def edition_niches(source):
    sorte, annee = SOURCE_NICHES.fullmatch(source).groups()
    return f"{'PLFSS' if sorte == 'plfss' else 'PLACSS'} {annee}"


def rang_edition(source):
    """Les éditions dans l'ordre où elles paraissent : le PLACSS d'une année au printemps suivant, avant le PLFSS de
    l'automne."""
    sorte, annee = SOURCE_NICHES.fullmatch(source).groups()
    return (int(annee) + 1, 0) if sorte == "placss" else (int(annee), 1)


def partie_niches_sociales(derniers):
    couts, exemptions = collections.defaultdict(list), collections.defaultdict(dict)
    pdf = collections.Counter()  # (source, branche) → chiffres lus dans une annexe 5 en PDF
    for l in derniers.values():
        if not SOURCE_NICHES.fullmatch(l["source_id"]):
            continue
        trouve = re.fullmatch(r"feuille=([^;]+);cellule=([A-Z]+)([0-9]+)", l["emplacement"])
        if trouve is None:
            pdf[(l["source_id"], l["perimetre_id"])] += 1
            continue
        if l["concept_id"] == "LFSS.EXONERATION_COUT":
            couts[(l["source_id"], trouve.group(1), int(l["periode"]))].append((int(trouve.group(3)), l))
        elif l["concept_id"].startswith("LFSS.EXEMPTION_"):
            exemptions[(l["source_id"], int(l["periode"]), l["concept_id"])][int(trouve.group(3))] = l
    if not couts:
        return []
    libelles = {f["id"]: f["libelle"] for f in lire("tables/fonctions.csv") if f["id"].startswith("COMPTES_SECU.EX")}
    sources = sorted({s for s, _, _ in couts}, key=rang_edition)
    lignes = ["## 25. Niches sociales", "",
              "Le coût des mesures de réduction et d'exonération de cotisations et de contributions de sécurité sociale, "
              "d'après les classeurs de l'annexe 4 des projets de loi de financement de la sécurité sociale (PLFSS) et de "
              "l'annexe 2 des projets de loi d'approbation des comptes (PLACSS) : "
              f"{', '.join(edition_niches(s) for s in sources)} ; les annexes 5 des PLFSS pour 2008 à 2022, publiées "
              "en PDF, sont lues branche par branche (voir plus bas) ; le classeur de l'annexe 2 du PLACSS de 2025 ne donne pas le coût "
              "des mesures. Les allègements généraux et les exonérations ciblées sont en millions d'euros, en droits "
              "constatés, sur le champ des régimes obligatoires de base ; les exemptions d'assiette en milliards "
              "d'euros.", "",
              "Dans chaque tableau des coûts, une ligne de titre porte la somme des mesures rangées sous elle (les "
              "lignes « Dont… » précisent une mesure et ne s'y ajoutent pas), le titre des exonérations ciblées "
              "compensées celle des missions du budget de l'État qui le suivent, et le total, quand le tableau en a un, "
              "celle des trois rubriques. Un titre est comparé à sa somme à la demi-unité près de chaque montant en jeu.",
              "", "| Édition | Année | Titres comparés à leur somme | Égaux | Autres |", "|---|---|---|---|---|"]
    ecarts, rubriques = [], collections.defaultdict(dict)
    for source in sources:
        for annee in sorted({a for s, _, a in couts if s == source}):
            compares = egaux = 0
            for feuille in sorted({f for s, f, a in couts if s == source and a == annee}):
                tableau = sorted(couts[(source, feuille, annee)], key=lambda e: e[0])
                blocs = []  # [titre, [mesures]]
                for _, l in tableau:
                    libelle = libelles[l["fonction_id"]]
                    if l["notes"] == "Ligne de titre du tableau.":
                        blocs.append([l, []])
                    elif blocs and not libelle.lower().startswith("dont "):
                        blocs[-1][1].append(l)
                controles = []
                for i, (titre, mesures) in enumerate(blocs):
                    nom = libelles[titre["fonction_id"]]
                    for rubrique, motif in RUBRIQUES_NICHES:
                        if motif.match(nom):
                            rubriques[(rubrique, annee)].setdefault(source, titre)
                    if nom.startswith("TOTAL"):
                        # Chaque rubrique une fois : son premier titre.
                        parties = [next(t for t, _ in blocs[:i] if m.match(libelles[t["fonction_id"]]))
                                   for _, m in RUBRIQUES_NICHES
                                   if any(m.match(libelles[t["fonction_id"]]) for t, _ in blocs[:i])]
                        rubriques[("Total", annee)][source] = titre
                    elif mesures:
                        parties = mesures
                    else:
                        parties = []
                        for t, m in blocs[i + 1:]:
                            if not libelles[t["fonction_id"]].startswith("MISSION"):
                                break
                            parties.append(t)
                    if parties:
                        controles.append((titre, parties))
                for titre, parties in controles:
                    compares += 1
                    ecart = float(titre["valeur"]) - sum(float(p["valeur"]) for p in parties)
                    marge = sum(demi_unite(int(p["decimales"])) for p in parties + [titre])
                    if abs(ecart) <= marge + 1e-6:
                        egaux += 1
                    else:
                        ecarts.append((source, annee, libelles[titre["fonction_id"]], float(titre["valeur"]), ecart))
            lignes.append(f"| {edition_niches(source)} | {annee} | {compares} | {egaux} | {compares - egaux} |")
    if ecarts:
        lignes += ["", "Titres qui ne sont pas la somme des lignes rangées sous eux, en millions d'euros :", "",
                   "| Édition | Année | Titre | Montant du titre | Titre − somme |", "|---|---|---|---|---|"]
        for source, annee, nom, v, ecart in ecarts:
            lignes.append(f"| {edition_niches(source)} | {annee} | {nom} | {fr(v, 1)} | {fr(ecart, 1, True)} |")
    lignes += ["", "Une édition contre l'autre : le coût de chaque rubrique pour une année, tel que le donne chaque "
               "édition, en milliards d'euros ; « p » marque une prévision, les autres montants sont des réalisés. "
               "Le total est celui que donne l'édition quand son tableau en a un, sinon la somme de ses trois "
               "rubriques (« = »).", "",
               "| Année | Rubrique | " + " | ".join(edition_niches(s) for s in sources) + " |",
               "|---|---|" + "---|" * len(sources)]
    annees = sorted({a for _, a in rubriques})
    realises = {}
    for annee in annees:
        for rubrique in [r for r, _ in RUBRIQUES_NICHES] + ["Total"]:
            cases = []
            for s in sources:
                l = rubriques.get((rubrique, annee), {}).get(s)
                if l is None and rubrique == "Total":
                    parties = [rubriques.get((r, annee), {}).get(s) for r, _ in RUBRIQUES_NICHES]
                    if all(parties):
                        somme = sum(float(p["valeur"]) for p in parties)
                        marque = " p" if parties[0]["statut"] == "prevision" else ""
                        cases.append(f"= {md(somme)}{marque}")
                        if not marque:
                            realises.setdefault(annee, (somme, s))
                        continue
                if l is None:
                    cases.append("—")
                    continue
                cases.append(md(float(l["valeur"])) + (" p" if l["statut"] == "prevision" else ""))
                if rubrique == "Total" and l["statut"] != "prevision":
                    realises.setdefault(annee, (float(l["valeur"]), s))
            lignes.append(f"| {annee} | {rubrique} | " + " | ".join(cases) + " |")
    if pdf:
        editions = sorted({s for s, _ in pdf}, key=rang_edition)
        branches = [b for b in ("ROBSS_MALADIE", "ROBSS_ATMP", "ROBSS_VIEILLESSE", "ROBSS_FAMILLE", "ROBSS_AUTONOMIE")
                    if any(b == p for _, p in pdf)]
        lignes += ["", "Annexes 5 des PLFSS pour 2008 à 2022, en PDF (outils/importer_niches_sociales_pdf.py) : leurs "
                   "tableaux donnent le coût de chaque mesure branche par branche, tous régimes de base confondus, et "
                   "rangent leurs titres et sous-totaux tantôt avant, tantôt après les mesures qu'ils somment ; les "
                   "sommes n'en sont pas encore comparées ici. Nombre de chiffres lus, par édition et par branche :", "",
                   "| Édition | " + " | ".join(b.removeprefix("ROBSS_").capitalize().replace("Atmp", "AT-MP")
                                             for b in branches) + " |", "|---|" + "---|" * len(branches)]
        for s in editions:
            lignes.append(f"| {edition_niches(s)} | " + " | ".join(str(pdf[(s, b)]) if pdf[(s, b)] else "—"
                                                                     for b in branches) + " |")
    # Exemptions d'assiette : le total contre ses groupes, et le total de chaque édition.
    lignes += ["", "Exemptions d'assiette : le total de chaque tableau est comparé à la somme de ses groupes (les lignes "
               "numérotées en chiffres romains), au dixième ou au centième près de chaque montant selon l'édition ; "
               "puis, pour chaque année, l'assiette exemptée et les cotisations équivalentes nettes au total, en "
               "milliards d'euros, d'après chaque édition (« p » : prévision).", ""]
    compares = egaux = 0
    ecarts_ex, totaux = [], collections.defaultdict(dict)
    for (source, annee, concept), tableau in sorted(exemptions.items()):
        groupes = [l for _, l in sorted(tableau.items()) if re.match(r"[IVX]+\. ", libelles[l["fonction_id"]])]
        total = [l for l in tableau.values() if libelles[l["fonction_id"]].upper().startswith("TOTAL")]
        if not total or not groupes:
            continue
        totaux[(annee, concept)][source] = total[0]
        compares += 1
        ecart = float(total[0]["valeur"]) - sum(float(g["valeur"]) for g in groupes)
        marge = sum(max(demi_unite(int(g["decimales"])), 0.005) for g in groupes + total)
        if abs(ecart) <= marge + 1e-9:
            egaux += 1
        else:
            ecarts_ex.append((source, annee, concept, float(total[0]["valeur"]), ecart))
    lignes += [f"{compares} totaux comparés à la somme de leurs groupes, {egaux} égaux à l'arrondi près."
               + ("" if not ecarts_ex else " Les autres, en milliards d'euros : "
                  + " ; ".join(f"{edition_niches(s)}, {a}, {c.removeprefix('LFSS.EXEMPTION_').lower().replace('_', ' ')} "
                               f"({fr(v, 2)}, {fr(e, 2, True)} par rapport à la somme)" for s, a, c, v, e in ecarts_ex)
                  + "."), "",
               "| Année | Grandeur | " + " | ".join(edition_niches(s) for s in sources) + " |",
               "|---|---|" + "---|" * len(sources)]
    for annee in sorted({a for a, _ in totaux}):
        for concept, nom in (("LFSS.EXEMPTION_ASSIETTE", "Assiette exemptée"),
                             ("LFSS.EXEMPTION_COTISATIONS_NETTES", "Cotisations équivalentes nettes")):
            cases = [fr(float(l["valeur"]), 1) + (" p" if l["statut"] == "prevision" else "") if l else "—"
                     for l in (totaux.get((annee, concept), {}).get(s) for s in sources)]
            lignes.append(f"| {annee} | {nom} | " + " | ".join(cases) + " |")
    # Face aux recettes des régimes obligatoires de base présentées au Parlement.
    recettes = {}
    for l in derniers.values():
        if l["concept_id"] == "COMPTES_SECU.RECETTES" and l["perimetre_id"] == "ROBSS" and not l["fonction_id"] \
                and not l["traitements"] and l["statut"] != "prevision":
            if int(l["periode"]) not in recettes or l["version"] > recettes[int(l["periode"])][0]:
                recettes[int(l["periode"])] = (l["version"], valeur(l)[0] / 1e6)
    communes = sorted(set(realises) & set(recettes))
    if communes:
        lignes += ["", "Le coût réalisé des allègements généraux et des exonérations ciblées, d'après la première "
                   "édition qui le donne, face aux recettes des régimes obligatoires de base selon les lois de "
                   "financement et les projets de loi d'approbation des comptes de la sécurité sociale, en milliards "
                   "d'euros. Le "
                   "rapport n'est qu'un ordre de grandeur : les mesures compensées par l'État sont déjà dans ces "
                   "recettes, par leur compensation.", "",
                   "| Année | Coût réalisé | Édition | Recettes des régimes de base | Coût / recettes |",
                   "|---|---|---|---|---|"]
        for annee in communes:
            cout, source = realises[annee]
            lignes.append(f"| {annee} | {md(cout)} | {edition_niches(source)} | {md(recettes[annee][1])} | "
                          f"{fr(100 * cout / recettes[annee][1], 1)} % |")
    lignes.append("")
    return lignes


# 26. Engagements hors bilan de l'État : le tableau du compte général que reproduisent les rapports de certification de
# la Cour des comptes ; chaque ligne contre celles qui en dépendent, et le tableau contre les balances des comptes.
SOURCE_CERTIFICATION = re.compile(r"ccomptes\.certification-([0-9]{4})")
# Indicateur de la balance → (partie du tableau, début du libellé de la ligne, ou None pour l'ensemble de la partie).
BALANCE_ET_TABLEAU = [("S801_Dette garantie par l'Etat", "DONNES", "Dette garantie par l'État"),
                      ("S802_Garanties liées à des missions d'int gén", "DONNES",
                       "Garanties liées à des missions d'intérêt général"),
                      ("S803_Garanties de passif", "DONNES", "Garanties de passif"),
                      ("S804_Engagements financiers de l'Etat", "DONNES", "Engagements financiers de l'État"),
                      ("S805_Dispositifs d'intervention", "DONNES",
                       "Engagements découlant de la mission de régulateur économique et social de l'État"),
                      ("S806_Engagements reçus", "RECUS", None)]
_BALANCES = {}


def balances_etat_en_memoire(derniers):
    """Les balances contrôlées (balances_etat_controlees), lues une seule fois."""
    if id(derniers) not in _BALANCES:
        _BALANCES[id(derniers)] = balances_etat_controlees(derniers)
    return _BALANCES[id(derniers)]


def partie_engagements_hors_bilan(derniers):
    tableaux = collections.defaultdict(dict)  # (exercice du rapport, exercice du montant, retraité) → {fonction: ligne}
    for l in derniers.values():
        trouve = SOURCE_CERTIFICATION.fullmatch(l["source_id"])
        if trouve and l["concept_id"].startswith("COMPTES_ETAT.ENGAGEMENTS_HORS_BILAN_"):
            tableaux[(int(trouve.group(1)), int(l["periode"]), bool(l["traitements"]))][l["fonction_id"]] = l
    if not tableaux:
        return []
    fonctions = {f["id"]: f for f in lire("tables/fonctions.csv") if f["id"].startswith("COMPTES_ETAT.EHB")}
    enfants = collections.defaultdict(list)
    for f in fonctions.values():
        enfants[f["parent_id"]].append(f["id"])
    rapports = sorted({r for r, _, _ in tableaux})

    def montant(tableau, fonction):
        """Le montant d'une ligne, en millions d'euros : le sien, sinon la somme des lignes qui en dépendent et qui
        sont dans ce tableau (les « dont » ne s'ajoutent pas) ; None si aucune n'en a."""
        if fonction in tableau:
            return valeur(tableau[fonction])[0] / 1e6
        parties = [montant(tableau, e) for e in enfants.get(fonction, [])
                   if not fonctions[e]["libelle"].lower().startswith("dont ")]
        parties = [p for p in parties if p is not None]
        return sum(parties) if parties else None

    lignes = ["## 26. Engagements hors bilan de l'État", "",
              "Le tableau des principaux engagements hors bilan du compte général de l'État, tel que la Cour des comptes "
              f"le reproduit en annexe de son rapport de certification des comptes de {suite_annees(set(rapports))} : "
              "engagements donnés et reçus, ligne par ligne, à la clôture de l'exercice, avec le montant de la clôture "
              "précédente. Le compte général lui-même est sur budget.gouv.fr, qui refuse les robots ; les rapports sur "
              "2021 et 2025 donnent ce tableau en image, ceux sur 2013 et les exercices d'avant ne le reproduisent pas, "
              "et la base n'a pas trouvé ceux sur 2012, 2014 et 2015 à l'adresse des autres. À l'import, chaque ligne a "
              "été vérifiée : son montant, moins celui de la clôture précédente, égale la variation que donne le "
              "rapport, à une unité près. Ici, chaque ligne qui a un montant est comparée à la somme des lignes qui en "
              "dépendent, quand elles en ont (les « dont » ne s'ajoutent pas), à la demi-unité près de chaque montant "
              "en jeu.", "",
              "| Rapport sur | Unité | Lignes à la clôture | Lignes de la clôture précédente | Lignes comparées à leur "
              "somme | Égales | Autres |", "|---|---|---|---|---|---|---|"]
    ecarts = []
    for r in rapports:
        tableau, precedent = tableaux[(r, r, False)], tableaux.get((r, r - 1, True), {})
        compares = egaux = 0
        for jeu, exercice in ((tableau, r), (precedent, r - 1)):
            for f, l in jeu.items():
                parties = [jeu[e] for e in enfants.get(f, []) if e in jeu
                           and not fonctions[e]["libelle"].lower().startswith("dont ")]
                sommes = [montant(jeu, e) for e in enfants.get(f, [])
                          if not fonctions[e]["libelle"].lower().startswith("dont ")]
                sommes = [s for s in sommes if s is not None]
                if not sommes:
                    continue
                compares += 1
                unite = valeur(l)[0] / float(l["valeur"]) / 1e6 if float(l["valeur"]) else 1
                ecart = valeur(l)[0] / 1e6 - sum(sommes)
                if abs(ecart) <= 0.5 * unite * (len(sommes) + 1) + 1e-6:
                    egaux += 1
                else:
                    ecarts.append((r, exercice, fonctions[f]["libelle"], f.split(".")[2], valeur(l)[0] / 1e6, ecart))
        unite = "milliards d'euros" if next(iter(tableau.values()))["unite_id"] == "MD_EUR" else "millions d'euros"
        lignes.append(f"| {r} | {unite} | {len(tableau)} | {len(precedent)} | {compares} | {egaux} | "
                      f"{compares - egaux} |")
    if ecarts:
        lignes += ["", "Lignes qui ne sont pas la somme de celles qui en dépendent, en millions d'euros : le tableau "
                   "ne détaille pas toujours tout ce qu'une ligne réunit, et quelques lignes ne s'additionnent pas "
                   "dans le rapport lui-même.", "",
                   "| Rapport sur | Clôture | Partie | Ligne | Montant | Ligne − somme |", "|---|---|---|---|---|---|"]
        for r, exercice, nom, partie, v, ecart in ecarts:
            lignes.append(f"| {r} | {exercice} | {'donnés' if partie == 'DONNES' else 'reçus'} | {nom} | {fr(v, 0)} | "
                          f"{fr(ecart, 0, True)} |")
    # Les grandes lignes de chaque clôture : celles du premier rang de chaque partie.
    clotures = {}
    for (r, exercice, retraite), tableau in sorted(tableaux.items()):
        if not retraite:
            clotures[exercice] = (tableau, f"rapport sur {r}")
    for (r, exercice, retraite), tableau in sorted(tableaux.items()):
        if retraite and exercice not in clotures:
            clotures[exercice] = (tableau, f"rapport sur {r}, montant de la clôture précédente")
    rangs = collections.OrderedDict()
    for exercice in sorted(clotures):
        for partie in ("DONNES", "RECUS"):
            for f in sorted(enfants.get(f"COMPTES_ETAT.EHB.{partie}", [])):
                if montant(clotures[exercice][0], f) is not None:
                    rangs.setdefault((partie, fonctions[f]["libelle"]), {})[exercice] = montant(clotures[exercice][0], f)
    exercices = sorted(clotures)
    lignes += ["", "Les lignes du premier rang du tableau à chaque clôture, en milliards d'euros ; une ligne sans montant "
               "y est la somme de celles qui en dépendent. "
               + " ; ".join(f"{e} : {clotures[e][1]}" for e in exercices if "précédente" in clotures[e][1])
               + (". " if any("précédente" in clotures[e][1] for e in exercices) else "")
               + "Les engagements de retraite, valeur actualisée de pensions futures, dépendent du taux d'actualisation "
               "retenu à chaque clôture : leurs variations ne mesurent pas des droits nouveaux.", "",
               "| Partie | Ligne | " + " | ".join(str(e) for e in exercices) + " |",
               "|---|---|" + "---|" * len(exercices)]
    for (partie, nom), valeurs in rangs.items():
        lignes.append(f"| {'Donnés' if partie == 'DONNES' else 'Reçus'} | {nom} | "
                      + " | ".join(md(valeurs[e]) if e in valeurs else "—" for e in exercices) + " |")
    # Contre les balances des comptes de l'État.
    par_exercice = {e[0]: e[4] for e in balances_etat_en_memoire(derniers)}
    referentiel = {i["indicateur"]: i for i in lire("tables/indicateurs_balances_etat.csv")}
    lignes += ["", "Le tableau contre les balances des comptes de l'État (section 14), qui portent en classe 8 les "
               "engagements que l'État inscrit dans ses comptes, par indicateur : chaque indicateur de la balance d'un "
               "exercice est rapproché de la ligne de même objet du tableau à la clôture de cet exercice, en milliards "
               "d'euros. Les engagements de retraite, la mise en jeu de la responsabilité de l'État et les « autres "
               "informations » du tableau n'ont pas d'indicateur dans les balances : ils ne sont pas inscrits en classe 8.",
               "", "| Exercice | Indicateur de la balance | Balance | Tableau | Tableau − balance |",
               "|---|---|---|---|---|"]
    proches = collections.defaultdict(list)  # indicateur → [(exercice, vrai si le tableau et la balance concordent)]
    for exercice in exercices:
        if str(exercice) not in par_exercice or "précédente" in clotures[exercice][1]:
            continue
        tableau = clotures[exercice][0]
        for indicateur, partie, debut in BALANCE_ET_TABLEAU:
            if indicateur not in par_exercice[str(exercice)]:
                continue
            balance = int(referentiel[indicateur]["signe"]) * float(par_exercice[str(exercice)][indicateur]) / 1e6
            if debut is None:
                candidats = [f"COMPTES_ETAT.EHB.{partie}"]
            else:
                candidats = [f for f in fonctions if f.startswith(f"COMPTES_ETAT.EHB.{partie}.")
                             and fonctions[f]["libelle"].startswith(debut) and montant(tableau, f) is not None
                             and f.count(".") <= 4]
            if len(candidats) != 1:
                continue
            v = montant(tableau, candidats[0])
            proches[indicateur].append((exercice, abs(v - balance) <= max(1000, 0.005 * abs(balance))))
            lignes.append(f"| {exercice} | {indicateur} | {md(balance)} | {md(v)} | {md(v - balance, 1, True)} |")
    lignes += ["", "Par indicateur, les exercices où le tableau et la balance concordent à moins d'un milliard d'euros "
               "ou de 0,5 % : "
               + " ; ".join(f"{i} : {sum(ok for _, ok in liste)} sur {len(liste)}"
                            + (f" ({suite_annees({e for e, ok in liste if ok})})"
                               if 0 < sum(ok for _, ok in liste) < len(liste) else "")
                            for i, liste in proches.items())
               + ". Là où ils s'écartent, le tableau est toujours au-dessus de la balance : il range sous ces lignes "
               "des engagements que la balance ne porte pas sous l'indicateur de même nom, ou ne porte pas en classe 8 ; "
               "la base ne sait pas dire lesquels sans le compte général lui-même, et les donne tels quels.", ""]
    return lignes


# --- Les calculs lourds, faits d'avance -----------------------------------------------------------------
#
# Lire les copies archivées prend l'essentiel du temps du rapport : les comptes de chaque collectivité, le REI, les
# comptes individuels, les balances de l'État. Ces lectures ne dépendent pas les unes des autres : elles se font
# d'avance, chacune dans un processus, pendant que le rapport s'écrit, qui prend le résultat de chacune quand il en a
# besoin. Les processus héritent des chiffres et des listes de collectivités déjà chargés (ENTREES), sans qu'il faille
# les leur envoyer : là où un processus ne peut pas hériter de son parent, chaque calcul se fait à son tour, comme
# avec un seul processeur.
# 27. Balances comptables des collectivités. Chaque agrégat que l'OFGL publie pour un département ou une région est
# recalculé à partir de la balance de chacun de ses budgets, avec les formules que publie l'OFGL : le montant du budget
# principal, celui des budgets annexes et les flux croisés entre eux. Une collectivité se recalcule avec les formules de
# la catégorie du jeu de l'OFGL qui la publie, d'après la balance qui la porte, quel que soit le jeu de la DGFiP où elle
# figure : les collectivités territoriales uniques de Guyane et de Martinique sont dans les balances des départements et
# dans le jeu des régions de l'OFGL.
JEUX_RECALCULES = {"ofgl.base-departements-consolidee": "Départements", "ofgl.base-regions-consolidee": "Régions",
                   "ofgl.base-communes-consolidee": "Communes",
                   "ofgl.base-gfp-consolidee": "Groupements à fiscalité propre",
                   "ofgl.base-syndicats-consolidee": "Syndicats", "ofgl.base-epl-consolidee": "EPL"}
NIVEAUX_BALANCES = {"dgfip.balances-departements": "Départements", "dgfip.balances-regions": "Régions",
                    "dgfip.balances-communes": "Communes", "dgfip.balances-gfp": "Groupements à fiscalité propre",
                    "dgfip.balances-syndicats": "Syndicats", "dgfip.balances-epl": "Établissements publics locaux"}
JEU_DES_BALANCES = {"dgfip.balances-communes": "ofgl.base-communes-consolidee",
                    "dgfip.balances-gfp": "ofgl.base-gfp-consolidee",
                    "dgfip.balances-syndicats": "ofgl.base-syndicats-consolidee",
                    "dgfip.balances-epl": "ofgl.base-epl-consolidee"}
MONTANTS_RECALCULES = ("budget principal", "budgets annexes", "flux croisés")
ECARTS_CITES = 15  # écarts cités, les plus grands d'abord


def balances_collectivites_retenues():
    """({(source, exercice): inscription de sa balance la plus récente}, inscription des formules les plus récentes)."""
    retenues, formules = {}, None
    for i in lire("tables/fichiers_balances_collectivites.csv"):
        if i["contenu"] == "formules":
            if formules is None or i["version"] > formules["version"]:
                formules = i
            continue
        cle = (i["source_id"], i["exercice"])
        if cle not in retenues or i["version"] > retenues[cle]["version"]:
            retenues[cle] = i
    return retenues, formules


def recalcul_exercice(exercice, balances_, formules, montants, agregats):
    """Pour un exercice : {jeu de l'OFGL: (collectivités du jeu, recalculées, numéros Siren de celles sans balance,
    montants comparés, égaux, {agrégat: montants non recalculés}, agrégats absents du jeu, [écarts])}, un écart étant
    (|écart|, siren, nom, agrégat, montant, recalculé, publié), en euros. Les balances se lisent budget par budget, et
    chaque collectivité se recalcule dès que ses budgets, qui se suivent, sont lus : une balance des communes a plusieurs
    millions de lignes."""
    publies, jeux_de, formulaires = {}, collections.defaultdict(list), {}
    for jeu, categorie in JEUX_RECALCULES.items():
        if jeu not in montants:
            continue
        publies[jeu] = collections.defaultdict(dict)
        for siren, agregat, *valeurs in ofgl.montants(montants[jeu], agregats):
            publies[jeu][siren][agregat] = valeurs[:3]
        for siren in publies[jeu]:
            jeux_de[siren].append(jeu)
        formulaires[jeu] = formules_ofgl.Formulaire(formules, categorie, exercice)
    publies_ailleurs = {jeu: {a for p in liste.values() for a in p} for jeu, liste in publies.items()}
    stats = {jeu: {"avec": set(), "compares": 0, "egaux": 0, "absents": 0, "ecarts": [],
                   "non_recalcules": collections.Counter()} for jeu in publies}
    def comparer(siren, groupe):
        nom = next((f["nom"] for _, f, _ in groupe if f["type_budget"] == "principal"), None)
        if nom is None:
            return
        for jeu in jeux_de[siren]:
            s = stats[jeu]
            s["avec"].add(siren)
            recalcules = formules_ofgl.recalculer(formulaires[jeu], groupe)
            for agregat in sorted(publies_ailleurs[jeu]):
                calcules = recalcules.get(agregat, [None, None, None])
                if agregat not in publies[jeu][siren]:
                    s["absents"] += any(c for c in calcules)
                    continue
                for k, (calcule, publie) in enumerate(zip(calcules, publies[jeu][siren][agregat])):
                    if calcule is None and k < 2:
                        if publie != 0:
                            s["non_recalcules"][agregat] += 1
                        continue
                    calcule = (calcule or 0) / 100
                    s["compares"] += 1
                    if abs(calcule - publie) <= 1:
                        s["egaux"] += 1
                    else:
                        s["ecarts"].append((abs(calcule - publie), siren, nom, agregat, MONTANTS_RECALCULES[k],
                                            calcule, publie))

    # Les budgets d'une collectivité se suivent presque toujours : elle se recalcule dès qu'ils sont lus. Ceux des
    # quelques collectivités dont les budgets sont dispersés, dans un fichier ou d'un fichier à l'autre, attendent la
    # fin de la lecture.
    lues, disperses = set(), collections.defaultdict(list)
    eparses, deja = set(), set()
    for fichier in balances_:
        disperses_ici, presents = balances_collectivites.sirens_disperses(fichier)
        eparses |= disperses_ici | (presents & deja)
        deja |= presents
    for fichier in balances_:
        for siren, groupe in itertools.groupby(balances_collectivites.budgets(fichier, []), key=lambda b: b[1]["siren"]):
            if siren not in jeux_de:
                continue
            if siren in eparses:
                disperses[siren] += list(groupe)
                continue
            if siren in lues:
                raise ValueError(f"{fichier['id']} : les budgets de la collectivité {siren} ne se suivent pas")
            lues.add(siren)
            comparer(siren, list(groupe))
    for siren, groupe in disperses.items():
        comparer(siren, groupe)
    resultat = {}
    for jeu, s in stats.items():
        if not s["avec"]:
            continue  # aucune balance de l'exercice ne porte les collectivités du jeu
        resultat[jeu] = (len(publies[jeu]), len(s["avec"]), sorted(set(publies[jeu]) - s["avec"]), s["compares"], s["egaux"], s["non_recalcules"],
                         s["absents"], sorted(s["ecarts"], reverse=True))
    return resultat


def exercices_recalcules():
    """[exercice] qui ont des balances et des formules, et {(source, exercice): inscription} des balances retenues."""
    retenues, formules_inscrites = balances_collectivites_retenues()
    if not retenues or not formules_inscrites:
        return [], retenues
    exercices = sorted({e for _, e in retenues if 2012 <= int(e)})
    return exercices, retenues


def recalcul_balances_exercice(exercice):
    """Le recalcul d'un exercice (recalcul_exercice), avec les balances et les formules retenues : chaque exercice se
    recalcule dans son processus, les balances des communes ayant chacune des millions de lignes."""
    retenues, formules_inscrites = balances_collectivites_retenues()
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    agregats = {a["agregat"]: a for a in lire("tables/agregats_ofgl.csv")}
    formules = [f for f in formules_ofgl.formules(fichiers[formules_inscrites["fichier_id"]]) if f["annee"] == exercice]
    montants = montants_retenus()
    publies = {jeu: fichiers[montants[(jeu, exercice)]["fichier_id"]] for jeu in JEUX_RECALCULES
               if (jeu, exercice) in montants}
    # Une balance des communes, des groupements, des syndicats ou des établissements publics locaux ne se lit que si
    # l'OFGL publie l'exercice pour sa catégorie (depuis 2018) : sinon, rien à recalculer.
    balances_ = [fichiers[i["fichier_id"]] for (s, e), i in sorted(retenues.items()) if e == exercice
                 and (s not in JEU_DES_BALANCES or JEU_DES_BALANCES[s] in publies)]
    return recalcul_exercice(exercice, balances_, formules, publies, agregats)


def balances_collectivites_recalculees():
    """[(exercice, {jeu de l'OFGL: résultat du recalcul})] pour chaque exercice qui a des balances et des formules, et
    {(source, exercice): inscription} des balances retenues."""
    exercices, retenues = exercices_recalcules()
    resultat = [(e, recalcul_balances_exercice(e)) for e in exercices]
    return [(e, r) for e, r in resultat if r], retenues


def partie_balances_collectivites():
    recalculs, retenues = deja_calcule("balances_collectivites_recalculees")
    if not retenues:
        return []
    lignes = ["## 27. Balances comptables des collectivités", "",
              "Les balances comptables que la DGFiP publie pour chaque budget, principal ou annexe, de chaque département, "
              "de chaque région, de chaque commune, de chaque groupement à fiscalité propre, de chaque syndicat et de "
              "chaque établissement public local depuis 2010 : pour chaque compte, la balance d'entrée, les opérations "
              "de l'exercice et le solde de sortie, au centime, dans la version la plus récente de chaque exercice. Leur "
              "import vérifie, au centime, que le solde de sortie de chaque ligne est la balance d'entrée plus les "
              "opérations budgétaires et non budgétaires de l'exercice, et compte les budgets qui ne s'équilibrent pas : "
              "ceux dont la somme des soldes débiteurs n'est pas celle des soldes créditeurs, tels que les publie la "
              "DGFiP. Les balances de 2016 des groupements, des syndicats et des établissements publics locaux sont des "
              "archives RAR, que la base décompresse elle-même (`outils/rar.py`) après contrôle de leur taille et de leur "
              "empreinte CRC-32.", "",
              "| Niveau | Exercices | Lignes | Budgets au dernier exercice | Collectivités au dernier exercice | "
              "Budgets déséquilibrés |",
              "|---|---|---|---|---|---|"]
    par_source = collections.defaultdict(list)
    for (source, exercice), inscrit in sorted(retenues.items()):
        par_source[source].append(inscrit)
    for source, liste in sorted(par_source.items(), key=lambda e: list(NIVEAUX_BALANCES).index(e[0])):
        dernier = max(liste, key=lambda i: i["exercice"])
        lignes.append(f"| {NIVEAUX_BALANCES[source]} | {plage([i['exercice'] for i in liste])} | "
                      f"{fr(sum(int(i['lignes']) for i in liste), 0)} | {fr(int(dernier['budgets']), 0)} | "
                      f"{fr(int(dernier['collectivites']), 0)} | "
                      f"{fr(sum(int(i['desequilibres'] or 0) for i in liste), 0)} |")
    if not recalculs:
        return lignes + [""]
    lignes += ["", "### Les agrégats de l'OFGL recalculés", "",
               "Chaque agrégat que l'OFGL publie pour une collectivité (section 7) est recalculé à partir de ses "
               "balances, avec les formules que publie l'OFGL pour la catégorie de collectivités, l'exercice, la sorte de "
               "budget et la nomenclature de chacun (`outils/formules_ofgl.py`) : le montant du budget principal, la "
               "somme de ceux des budgets annexes et les flux croisés entre eux, que l'OFGL retranche de leur somme "
               "pour consolider. Un montant est égal s'il ne s'écarte pas de plus d'un euro du montant publié. Une "
               "collectivité territoriale unique se recalcule avec les formules des régions, où la range l'OFGL, "
               "même quand ses balances sont parmi celles des départements ; la Ville de Paris et la métropole de Lyon, "
               "que l'OFGL publie aussi parmi les départements, se recalculent avec les formules de chacun des jeux qui "
               "les publient. Les remarques des formules désignent les collectivités auxquelles elles s'appliquent : la "
               "Ville de Paris, les communes de la Métropole du Grand Paris, ses établissements publics territoriaux, la "
               "métropole de Lyon, les collectivités territoriales uniques. Les balances des communes, des groupements, "
               "des syndicats et des établissements publics locaux ne sont recalculées que pour les exercices que "
               "l'OFGL publie pour eux, depuis 2018. Les collectivités de l'OFGL sans balance sont celles qu'aucune "
               "balance lue ne porte (que la DGFiP range ailleurs). Un montant non recalculé est un montant publié non nul que ne donne "
               "aucune formule pour la nomenclature du budget ; un agrégat absent du jeu est un agrégat que le jeu "
               "publie pour d'autres collectivités de l'exercice, pas pour celle-ci, et que les balances donnent non "
               "nul.", "",
               "| Jeu de l'OFGL | Exercice | Collectivités | Recalculées | Sans balance | Montants comparés | Égaux | "
               "Part | Non recalculés | Agrégats absents du jeu |", "|---|---|---|---|---|---|---|---|---|---|"]
    tous, manquantes = [], collections.defaultdict(list)
    for exercice, jeux in recalculs:
        for jeu, (n, avec, sans, compares, egaux, non_recalcules, absents, ecarts) in sorted(
                jeux.items(), key=lambda e: list(JEUX_RECALCULES).index(e[0])):
            lignes.append(f"| {JEUX_RECALCULES[jeu]} | {exercice} | {fr(n, 0)} | {fr(avec, 0)} | {fr(len(sans), 0)} | "
                          f"{fr(compares, 0)} | {fr(egaux, 0)} | "
                          f"{fr(100 * egaux / compares, 2) if compares else '—'} % | "
                          f"{fr(sum(non_recalcules.values()), 0)} | "
                          f"{fr(absents, 0)} |")
            tous += [(e, exercice, jeu) for e in ecarts]
            for agregat, nombre in non_recalcules.items():
                manquantes[(JEUX_RECALCULES[jeu], agregat)].append((exercice, nombre))
    total = sum(j[3] for _, jeux in recalculs for j in jeux.values())
    egaux = sum(j[4] for _, jeux in recalculs for j in jeux.values())
    lignes += ["", f"Au total, {fr(egaux, 0)} montants égaux sur {fr(total, 0)} comparés"
               + (f" ({fr(100 * egaux / total, 3)} %)." if total else ".") + " Par jeu :", "",
               "| Jeu de l'OFGL | Exercices | Montants comparés | Égaux | Part |", "|---|---|---|---|---|"]
    for jeu in JEUX_RECALCULES:
        par_jeu = [(e, j[jeu]) for e, j in recalculs if jeu in j]
        if par_jeu:
            n, k = sum(r[3] for _, r in par_jeu), sum(r[4] for _, r in par_jeu)
            lignes.append(f"| {JEUX_RECALCULES[jeu]} | {plage([e for e, _ in par_jeu])} | {fr(n, 0)} | {fr(k, 0)} | "
                          f"{fr(100 * k / n, 3) if n else '—'} % |")
    lignes.append("")
    _, formules_inscrites = balances_collectivites_retenues()
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    ambigues = formules_ofgl.ambigues(formules_ofgl.formules(fichiers[formules_inscrites["fichier_id"]]))
    if ambigues:
        lignes += ["Formules que la base n'applique pas : le jeu en donne deux qui s'appliquent aux mêmes "
                   "collectivités, et qui diffèrent : "
                   + " ; ".join(f"{c}, {e}, {a} ({n})" for c, e, a, _, n in ambigues) + ".", ""]
    if manquantes:
        lignes += ["Montants non recalculés : le jeu des formules n'en donne aucune pour l'agrégat, la sorte de budget et "
                   "la nomenclature, alors que l'OFGL publie un montant.", "",
                   "| Jeu | Agrégat | Exercices | Montants |", "|---|---|---|---|"]
        for (categorie, agregat), liste in sorted(manquantes.items()):
            lignes.append(f"| {categorie} | {agregat} | {plage([e for e, _ in liste])} | "
                          f"{fr(sum(n for _, n in liste), 0)} |")
        lignes.append("")
    if tous:
        lignes += [f"Les {min(ECARTS_CITES, len(tous))} plus grands écarts, sur {fr(len(tous), 0)} :", "",
                   "| Jeu | Exercice | Collectivité | Agrégat | Montant | Recalculé | Publié |",
                   "|---|---|---|---|---|---|---|"]
        for (ecart, siren, nom_, agregat, quoi, calcule, publie), exercice, jeu in sorted(tous, reverse=True)[:ECARTS_CITES]:
            lignes.append(f"| {JEUX_RECALCULES[jeu]} | {exercice} | {nom_} ({siren}) | {agregat} | {quoi} | "
                          f"{fr(calcule, 2)} € | {fr(publie, 2)} € |")
        lignes.append("")
    return lignes


ENTREES = {}  # « derniers », « listes » : les arguments des calculs faits d'avance
TACHES = {}  # nom du calcul → sa tâche, ou la liste de ses tâches pour le recensement, fait année par année
# nom du calcul → (ses arguments parmi les entrées, son poids : les plus lourds partent d'abord)
D_AVANCE = {"collectivites": (("derniers", "listes"), 5), "comptes_individuels_controles": (("listes",), 4),
            "fonctions_departements": (("listes",), 2), "fiscalite_locale": ((), 2),
            "balances_etat_controlees": (("derniers",), 1), "titres_negociables_des_balances": ((), 1)}


class AvecDefaut:
    """Un dictionnaire à valeur par défaut (collections.defaultdict), sous une forme qui passe d'un processus à
    l'autre : son contenu et un modèle de sa valeur par défaut, la fonction qui la fabrique ne passant pas."""

    def __init__(self, modele, contenu):
        self.modele, self.contenu = modele, contenu


def emballe(x):
    """Un résultat prêt à passer d'un processus à l'autre : ses dictionnaires à valeur par défaut emballés (AvecDefaut),
    où qu'ils soient dans ses tuples, ses listes et ses dictionnaires."""
    if isinstance(x, collections.defaultdict):
        modele = None if x.default_factory is None else emballe(x.default_factory())
        return AvecDefaut(modele, {k: emballe(v) for k, v in x.items()})
    if type(x) is dict:  # pas un compteur (collections.Counter), qui passe tel quel
        return {k: emballe(v) for k, v in x.items()}
    if type(x) in (list, tuple):
        return type(x)(emballe(v) for v in x)
    return x


def deballe(x):
    """Le résultat tel que l'a rendu son calcul : chaque dictionnaire emballé redevient un dictionnaire à valeur par
    défaut, dont chaque nouvelle valeur est une copie du modèle."""
    if isinstance(x, AvecDefaut):
        modele = deballe(x.modele)
        return collections.defaultdict(None if x.modele is None else (lambda: copy.deepcopy(modele)),
                                       {k: deballe(v) for k, v in x.contenu.items()})
    if type(x) is dict:
        return {k: deballe(v) for k, v in x.items()}
    if type(x) in (list, tuple):
        return type(x)(deballe(v) for v in x)
    return x


def calcul_d_avance(nom, *arguments):
    """Un calcul fait dans un processus à part : la fonction de ce nom, avec les entrées dont le processus a hérité
    puis ses autres arguments ; son résultat est emballé pour revenir au processus qui écrit le rapport."""
    return emballe(globals()[nom](*[ENTREES[e] for e in D_AVANCE.get(nom, ((),))[0]], *arguments))


def deja_calcule(nom, *arguments):
    """Le résultat d'un calcul lourd : celui du processus qui l'a fait d'avance, s'il y en a un, sinon fait ici."""
    if nom not in TACHES:
        return globals()[nom](*arguments)
    if nom == "recensement":
        return recensement([deballe(tache.result()) for tache in TACHES[nom]])
    if nom == "versements_par_annee":
        return [deballe(tache.result()) for tache in TACHES[nom]]
    if nom == "balances_collectivites_recalculees":
        taches, retenues = TACHES[nom]
        resultat = [(e, deballe(tache.result())) for e, tache in taches]
        return [(e, r) for e, r in resultat if r], retenues
    return deballe(TACHES[nom].result())


def lancer_calculs(bassin):
    """Lance d'avance les calculs lourds, les plus lourds d'abord ; le recensement, année par année, les plus gros
    fichiers d'abord."""
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    annees = exercices_du_recensement()
    recenses = {a[0]: None for a in annees}
    lourds = [(nom, poids * 1e12) for nom, (_, poids) in D_AVANCE.items()]
    lourds += [(a, 3e12 + int(fichiers[a[1]["fichier_id"]]["octets"])) for a in annees]
    lourds += [(("versements",) + a[:2], 3e12 + int(fichiers[a[1]["fichier_id"]]["octets"]) - 1) for a in annees]
    verses = {a[0]: None for a in annees}
    # Le recalcul des balances des collectivités, exercice par exercice, part le premier : c'est le plus lourd, les
    # exercices les plus récents d'abord, qui ont les montants de l'OFGL de toutes les catégories.
    exercices, retenues = exercices_recalcules()
    TACHES["balances_collectivites_recalculees"] = (
        [(e, bassin.submit(calcul_d_avance, "recalcul_balances_exercice", e)) for e in sorted(exercices, reverse=True)],
        retenues)
    for calcul, _ in sorted(lourds, key=lambda c: -c[1]):
        if isinstance(calcul, str):
            TACHES[calcul] = bassin.submit(calcul_d_avance, calcul)
        elif calcul[0] == "versements":
            verses[calcul[1]] = bassin.submit(calcul_d_avance, "versements_exercice", *calcul[1:])
        else:
            recenses[calcul[0]] = bassin.submit(calcul_d_avance, "recensement_exercice", *calcul)
    TACHES["recensement"] = list(recenses.values())
    TACHES["versements_par_annee"] = list(verses.values())


def ecrire_rapport(derniers):
    listes = listes_collectivites()
    ENTREES.update(derniers=derniers, listes=listes)
    processus = int(os.environ.get("PROCESSUS") or os.cpu_count() or 1)
    if processus < 2 or "fork" not in multiprocessing.get_all_start_methods():
        return rediger_rapport(derniers, listes)
    with concurrent.futures.ProcessPoolExecutor(processus, mp_context=multiprocessing.get_context("fork")) as bassin:
        lancer_calculs(bassin)
        try:
            return rediger_rapport(derniers, listes)
        finally:
            TACHES.clear()


def rediger_rapport(derniers, listes):
    lignes = ["# Cohérence des chiffres enregistrés", "",
              "Fichier généré par `outils/controler_coherence.py` à partir de la base : ne pas le modifier à la main.", "",
              "Un écart n'est signalé que s'il dépasse ce que peuvent expliquer les arrondis de publication : la "
              "demi-unité de la dernière décimale de chaque valeur en jeu, ou l'unité entière pour l'OFGL, qui arrondit "
              "ou tronque selon les cas ses montants à l'euro ; un nombre de budgets ou un plafond d'emplois voté "
              "n'est pas arrondi et doit être exact, à la différence des emplois consommés et des effectifs, mesures "
              "qu'une source peut donner arrondies. Une incohérence signalée ici est un constat "
              "sur la source, pas une erreur d'enregistrement : chaque chiffre a été relu dans sa copie archivée.", ""]
    lignes += partie_sources(derniers) + partie_sommes(derniers) + partie_ventilations(derniers)
    lignes += partie_additivite(derniers) + partie_passerelles(derniers) + partie_ratios(derniers)
    lignes += partie_concordances(derniers) + partie_collectivites(derniers, listes)
    dotations, details_subventions = partie_subventions(listes)
    lignes += dotations + partie_organismes(derniers, listes)
    lignes += partie_comptes_individuels(listes) + partie_balances_etat(derniers) + partie_dette_negociable(derniers)
    lignes += partie_protection_sociale(derniers) + partie_budget_vote(derniers) + partie_recettes_votees(derniers)
    lignes += partie_financement_vote(derniers) + partie_emplois_votes(derniers) + partie_lfr(derniers)
    lignes += partie_lfr_recettes(derniers) + partie_lfr_financement(derniers) + partie_lfr_emplois(derniers)
    lignes += partie_emplois_consommes(derniers) + partie_fonction_publique(derniers)
    lignes += partie_depenses_fiscales(derniers) + partie_niches_sociales(derniers)
    lignes += partie_engagements_hors_bilan(derniers) + partie_balances_collectivites()
    RAPPORT.parent.mkdir(exist_ok=True)
    ecrire_details_subventions(details_subventions)
    RAPPORT.write_text("\n".join(lignes).rstrip("\n") + "\n", encoding="utf-8")
    print(f"écrit : {RAPPORT.relative_to(RACINE)}")


if __name__ == "__main__":
    ecrire_rapport(charger())
