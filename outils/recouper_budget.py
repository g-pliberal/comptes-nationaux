#!/usr/bin/env python3
"""Compare les comptes exécutés du budget général à la situation mensuelle, aux balances et aux rapports de la Cour.

    python3 outils/recouper_budget.py

Les montants des textes et de la DGFiP sont calculés en euros, au centime. La conversion en millions
ne sert qu'au rapprochement avec les publications arrondies. Les copies d'origine restent inchangées.
"""

import re
from decimal import Decimal

import importer_balances_etat as balances
import recouper_cour
from commun import RACINE, lire
from controler_coherence import balances_retenues
from synthetiser import BUDGET_GENERAL, TEXTES, Base, controles_budget, fr, n

RAPPORT = RACINE / "controles" / "budget_general.md"
MILLION = 10 ** 6
POSTES = ("LOLF.BG_RECETTES_FISCALES_NETTES", "LOLF.BG_RECETTES_NON_FISCALES",
          "LOLF.BG_FONDS_DE_CONCOURS_RECETTES", "LOLF.BG_PRELEVEMENTS_SUR_RECETTES")


def compte(base, annee):
    """Deux chemins pour obtenir les recettes avant prélèvements dans le même tableau d'exécution."""
    lignes = [base.chiffre("ETAT_LF", c, annee, ("EUR",), sources=TEXTES) for c in BUDGET_GENERAL + POSTES]
    if None in lignes or len({l["fichier_id"] for l in lignes}) != 1:
        raise ValueError(f"{annee} — tableau d'exécution incomplet ou de plusieurs éditions")
    r, d, s, fiscales, autres, fonds, psr = (Decimal(l["valeur"]) for l in lignes)
    if r - d != s or fiscales + autres + fonds != r + psr:
        raise ValueError(f"{annee} — décomposition des recettes ou solde incohérent au centime")
    return lignes, (r, d, s), (fiscales, autres, fonds, psr)


def comparaison_decembre(base, comptes):
    lignes = []
    comparables = 0
    for annee, (sources, (recettes, depenses, _), (fiscales, autres, fonds, psr)) in comptes.items():
        ecarts = controles_budget(base, annee, *sources[:3])
        if ecarts["recettes"] is None:
            continue
        comparables += 1
        if not ecarts["recettes"]:
            continue
        mensuel = base.chiffre("ETAT_LF", "LOLF.BG_RECETTES_AVANT_PSR", annee + "-12", ("MIO_EUR",),
                               sources=("insee.bdm-comptes-etat",))
        sorties = base.chiffre("ETAT_LF", "LOLF.BG_DEPENSES_Y_COMPRIS_PSR", annee + "-12", ("MIO_EUR",),
                               sources=("insee.bdm-comptes-etat",))
        ecart_dep = Decimal(sorties["valeur"]) - (depenses + psr) / MILLION if sorties else None
        producteur, texte = sources[0]["source_id"].split(".", 1)
        lien = f"[{annee}](../base/tables/chiffres/{producteur}/{texte}.csv)"
        detail = " | ".join(fr(v / MILLION, 3) for v in (fiscales, autres, fonds, recettes + psr))
        lignes.append(f"| {lien} | {detail} | {fr(Decimal(mensuel['valeur']), int(mensuel['decimales']))} | "
                      f"{fr(ecarts['recettes'], 3, True)} | {n(ecart_dep, 3, True)} |")
    intro = ["## Recettes de décembre et comptes annuels", "",
             f"Sur {len(comptes)} exercices clos, {comparables} disposent d'un cumul des recettes de décembre. "
             f"Pour {len(lignes)} exercices, la différence dépasse la marge d'arrondi.", "",
             "Pour comparer les deux publications avant prélèvements sur recettes, on ajoute ces prélèvements "
             "aux recettes nettes annuelles. On retrouve exactement ce montant, au centime, en additionnant les "
             "recettes fiscales nettes, les recettes non fiscales et les fonds de concours de chaque compte annuel.", ""]
    if not lignes:
        return intro
    return intro + [
        "Le tableau présente les exercices concernés en millions d'euros. Chaque année renvoie à son tableau "
        "d'exécution. Les écarts correspondent au cumul de décembre publié par l'Insee moins le montant annuel "
        "à périmètre comparable. Les arrondis interviennent après les calculs.", "",
        "| Exercice | Fiscales nettes | Non fiscales | Fonds de concours | Recettes annuelles avant prélèvements "
        "| Cumul Insee | Écart de recettes | Écart de dépenses |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"] + lignes + [
        "", "La [série mensuelle de l'Insee](../base/tables/chiffres/insee/bdm-comptes-etat.csv) "
        "donne les recettes agrégées (001717257) et les dépenses (001717256) au million d'euros. "
        "Pour les dépenses, on ajoute aussi les prélèvements au montant net annuel. La dernière colonne "
        "donne l'écart de dépenses même s'il reste dans la marge d'arrondi de 0,5 million d'euros.", "",
        "Le détail annuel permet d'écarter une erreur d'addition dans ces tableaux. La série mensuelle ne ventile "
        "pas les recettes. Pour identifier l'origine des écarts, il faudrait les états détaillés de décembre "
        "et les écritures de clôture correspondantes. Les deux valeurs sont conservées.", ""]


def postes_dgfip(lignes):
    """Sélectionner les natures de prélèvements du budget général et garder la variation des tiers à part."""
    collectivites = union = tiers = Decimal(0)
    vus = set()
    for ligne, solde in lignes:
        nature, compte_ = ligne["nature_budgetaire"], ligne["compte"]
        if ligne["programme"] != "RBG" or not re.fullmatch(r"3[12][0-9]{4}", nature):
            continue
        if nature.startswith("31") and compte_.startswith("65311"):
            collectivites += solde
            vus.add("31")
        elif nature.startswith("32") and compte_.startswith("6543"):
            union += solde
            vus.add("32")
        elif nature.startswith("31") and compte_.startswith("4651"):
            tiers += solde
    if len(vus) != 2:
        raise ValueError("Prélèvements DGFiP incomplets pour les collectivités ou l'Union européenne")
    return collectivites, union, tiers


def prelevements_dgfip():
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    referentiel = lire("tables/indicateurs_balances_etat.csv")
    soldes = {}
    for annee, inscription in sorted(balances_retenues().items()):
        fichier = fichiers[inscription["fichier_id"]]
        exercice, lignes, montants = balances.balance(fichier, referentiel)
        if exercice != annee or len(lignes) != int(inscription["lignes"]):
            raise ValueError(f"Balance de {annee} différente de son inventaire")
        soldes[annee] = postes_dgfip(zip(lignes, montants))
    return soldes


def comparaison_dgfip(comptes, soldes):
    lignes = ["## Prélèvements sur recettes et balances de la DGFiP", "",
              "Les prélèvements servent à comparer les comptes annuels aux cumuls de décembre. "
              "Ce contrôle porte uniquement sur cette composante. Les balances de comptabilité générale "
              "et les comptes budgétaires peuvent enregistrer une opération à des dates différentes.", "",
              "Montants en euros. Dans le programme RBG, on relève les soldes des comptes 65311… pour "
              "les collectivités (natures 31xxxx) et 6543… pour l'Union européenne (32xxxx). L'écart brut "
              "est la somme de ces deux colonnes moins les prélèvements du compte annuel.", "",
              "| Exercice | Collectivités | Union européenne | Prélèvements annuels | Écart brut "
              "| Variation des 4651 | Écart après variation |", "|---|---:|---:|---:|---:|---:|---:|"]
    ecarts, compares = [], 0
    for a, (collectivites, union, tiers) in sorted(soldes.items()):
        if a not in comptes:
            continue
        psr = comptes[a][2][-1]
        brut = collectivites + union - psr
        precedent = soldes.get(str(int(a) - 1))
        variation = tiers - precedent[2] if precedent else None
        residu = brut + variation if variation is not None else None
        if residu is not None:
            compares += 1
            if residu:
                ecarts.append(f"{a} ({fr(residu, 2, True)} €)")
        lignes.append(f"| {a} | {fr(collectivites, 2)} | {fr(union, 2)} | {fr(psr, 2)} | {fr(brut, 2)} | "
                      f"{n(variation, 2)} | {n(residu, 2)} |")
    lignes += ["", "La dernière colonne teste une explication possible. On ajoute à l'écart brut la variation "
                     "du solde signé des comptes de tiers 4651… liés aux collectivités (RBG, natures 31xxxx), "
                     "entre deux clôtures consécutives. Le tiret indique l'absence de la balance précédente. "
                     "Une concordance après ce calcul ne démontre pas la cause du décalage. Aucun montant "
                     "budgétaire n'est modifié.", ""]
    if compares:
        lignes += [f"L'écart après variation est nul pour {compares - len(ecarts)} exercices sur {compares}."
                   + (" Un écart subsiste en " + " et en ".join(ecarts) + "." if ecarts else ""), ""]
    return lignes + ["Voir [l'inventaire des balances de la DGFiP](../base/tables/fichiers_balances_etat.csv) "
                     "et [les copies utilisées](../base/archives/dgfip.balances-comptes-etat/).", ""]


def comparaison_cour(comptes, executions, sources):
    lignes = ["## Budget général dans les rapports de la Cour des comptes", "",
              "Les montants de la Cour sont lus dans les colonnes d'exécution des PDF archivés. "
              "Chaque écart correspond au montant de la Cour moins le montant du compte annuel, en millions "
              "d'euros. Un écart en gras dépasse la demi-unité de publication du tableau. "
              "Les totaux publiés peuvent aussi résulter de composantes déjà arrondies.", "",
              "| Exercice | Recettes Cour | Dépenses Cour | Solde Cour | Écart recettes | Écart dépenses | Écart solde "
              "| Demi-unité | Rapport et page PDF |", "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    cites = {}
    for a, (fichier_id, page, r, d, s, marge) in sorted(executions.items()):
        fichier = fichiers[fichier_id]
        source = sources[fichier["source_id"]]
        cites[source["id"]] = f"- [{source['titre']}]({source['url']})"
        lien = f"[{source['id'][-4:]}, p. {page}](../base/{fichier['chemin']}#page={page})"
        ecarts = []
        for v, compte_annuel in zip((r, d, s), comptes[a][1]):
            delta = v - compte_annuel / MILLION
            texte = fr(delta, 3, True)
            ecarts.append(f"**{texte}**" if abs(delta) > marge else texte)
        montants = " | ".join(fr(v, 0) for v in (r, d, s))
        lignes.append(f"| {a} | {montants} | {' | '.join(ecarts)} | {fr(marge)} | {lien} |")
    absents = sorted(set(comptes) - set(executions))
    if absents:
        lignes += ["", "Aucun tableau directement comparable n'a été retenu pour les exercices "
                   + ", ".join(absents) + ". Une colonne retraitée ou hors fonds de concours ne remplace "
                   "pas les comptes exécutés sur leur périmètre d'origine."]
    return lignes + ["", "Rapports de la Cour des comptes publiés sur www.ccomptes.fr", ""] + list(cites.values()) + [""]


def rapport():
    base = Base()
    annees = base.annees("ETAT_LF", "LOLF.SOLDE_BUDGET_GENERAL", "EUR", sources=TEXTES)
    comptes = {a: compte(base, a) for a in annees}
    sources = {s["id"]: s for s in lire("tables/sources.csv")}
    lignes = ["# Vérification du budget général de l'État", "",
              "Ce rapport accompagne la [synthèse des comptes constatés](../SYNTHESE.md). "
              "Les contrôles utilisent les copies archivées et se refont avec `python3 outils/recouper_budget.py`.", ""]
    lignes += comparaison_decembre(base, comptes)
    lignes += comparaison_dgfip(comptes, prelevements_dgfip())
    lignes += comparaison_cour(comptes, recouper_cour.executions(), sources)
    return "\n".join(lignes)


if __name__ == "__main__":
    RAPPORT.write_text(rapport(), encoding="utf-8")
    print(RAPPORT.relative_to(RACINE))
