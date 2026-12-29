# Vérification du budget général de l'État

Ce rapport accompagne la [synthèse des comptes constatés](../SYNTHESE.md). Les contrôles utilisent les copies archivées et se refont avec `python3 outils/recouper_budget.py`.

## Recettes de décembre et comptes annuels

Sur 20 exercices clos, 17 disposent d'un cumul des recettes de décembre. Pour 4 exercices, la différence dépasse la marge d'arrondi.

Pour comparer les deux publications avant prélèvements sur recettes, on ajoute ces prélèvements aux recettes nettes annuelles. On retrouve exactement ce montant, au centime, en additionnant les recettes fiscales nettes, les recettes non fiscales et les fonds de concours de chaque compte annuel.

Le tableau présente les exercices concernés en millions d'euros. Chaque année renvoie à son tableau d'exécution. Les écarts correspondent au cumul de décembre publié par l'Insee moins le montant annuel à périmètre comparable. Les arrondis interviennent après les calculs.

| Exercice | Fiscales nettes | Non fiscales | Fonds de concours | Recettes annuelles avant prélèvements | Cumul Insee | Écart de recettes | Écart de dépenses |
|---|---:|---:|---:|---:|---:|---:|---:|
| [2010](../base/tables/chiffres/senat/pjl10-672.csv) | 253 593,764 | 18 156,383 | 3 137,243 | 274 887,391 | 274 888 | +0,609 | −0,053 |
| [2016](../base/tables/chiffres/senat/pjl16-643.csv) | 284 096,565 | 16 238,332 | 3 631,960 | 303 966,857 | 304 019 | +52,143 | −0,147 |
| [2017](../base/tables/chiffres/senat/pjl17-595.csv) | 295 632,839 | 13 818,230 | 4 136,347 | 313 587,416 | 313 589 | +1,584 | −0,271 |
| [2018](../base/tables/chiffres/senat/pjl18-686.csv) | 295 391,931 | 13 885,666 | 4 508,478 | 313 786,075 | 313 815 | +28,925 | +0,147 |

La [série mensuelle de l'Insee](../base/tables/chiffres/insee/bdm-comptes-etat.csv) donne les recettes agrégées (001717257) et les dépenses (001717256) au million d'euros. Pour les dépenses, on ajoute aussi les prélèvements au montant net annuel. La dernière colonne donne l'écart de dépenses même s'il reste dans la marge d'arrondi de 0,5 million d'euros.

Le détail annuel permet d'écarter une erreur d'addition dans ces tableaux. La série mensuelle ne ventile pas les recettes. Pour identifier l'origine des écarts, il faudrait les états détaillés de décembre et les écritures de clôture correspondantes. Les deux valeurs sont conservées.

## Prélèvements sur recettes et balances de la DGFiP

Les prélèvements servent à comparer les comptes annuels aux cumuls de décembre. Ce contrôle porte uniquement sur cette composante. Les balances de comptabilité générale et les comptes budgétaires peuvent enregistrer une opération à des dates différentes.

Montants en euros. Dans le programme RBG, on relève les soldes des comptes 65311… pour les collectivités (natures 31xxxx) et 6543… pour l'Union européenne (32xxxx). L'écart brut est la somme de ces deux colonnes moins les prélèvements du compte annuel.

| Exercice | Collectivités | Union européenne | Prélèvements annuels | Écart brut | Variation des 4651 | Écart après variation |
|---|---:|---:|---:|---:|---:|---:|
| 2016 | 46 461 265 956,77 | 18 995 500 711,35 | 65 456 766 668,12 | 0,00 | — | — |
| 2017 | 43 780 710 930,38 | 16 379 909 318,27 | 60 160 620 248,65 | 0,00 | 0,00 | 0,00 |
| 2018 | 40 325 906 553,70 | 20 645 062 165,70 | 60 969 872 183,40 | 1 096 536,00 | 0,00 | 1 096 536,00 |
| 2019 | 40 889 962 451,93 | 21 024 622 699,87 | 61 914 585 151,80 | 0,00 | 0,00 | 0,00 |
| 2020 | 41 998 855 778,16 | 23 691 480 784,74 | 65 690 338 012,70 | −1 449,80 | 1 449,80 | 0,00 |
| 2021 | 43 371 082 595,72 | 26 368 305 312,71 | 69 739 386 458,63 | 1 449,80 | −1 449,80 | 0,00 |
| 2022 | 43 033 806 188,05 | 24 229 677 858,91 | 67 263 209 046,96 | 275 000,00 | −275 000,00 | 0,00 |
| 2023 | 44 253 354 136,01 | 23 873 139 856,92 | 68 127 153 343,93 | −659 351,00 | 659 351,00 | 0,00 |
| 2024 | 45 457 229 324,56 | 22 276 393 818,24 | 67 733 238 791,80 | 384 351,00 | −384 351,00 | 0,00 |
| 2025 | 46 076 657 228,33 | 22 961 730 323,08 | 69 035 887 551,41 | 2 500 000,00 | 0,00 | 2 500 000,00 |

La dernière colonne teste une explication possible. On ajoute à l'écart brut la variation du solde signé des comptes de tiers 4651… liés aux collectivités (RBG, natures 31xxxx), entre deux clôtures consécutives. Le tiret indique l'absence de la balance précédente. Une concordance après ce calcul ne démontre pas la cause du décalage. Aucun montant budgétaire n'est modifié.

L'écart après variation est nul pour 7 exercices sur 9. Un écart subsiste en 2018 (+1 096 536,00 €) et en 2025 (+2 500 000,00 €).

Voir [l'inventaire des balances de la DGFiP](../base/tables/fichiers_balances_etat.csv) et [les copies utilisées](../base/archives/dgfip.balances-comptes-etat/).

## Budget général dans les rapports de la Cour des comptes

Les montants de la Cour sont lus dans les colonnes d'exécution des PDF archivés. Chaque écart correspond au montant de la Cour moins le montant du compte annuel, en millions d'euros. Un écart en gras dépasse la demi-unité de publication du tableau. Les totaux publiés peuvent aussi résulter de composantes déjà arrondies.

| Exercice | Recettes Cour | Dépenses Cour | Solde Cour | Écart recettes | Écart dépenses | Écart solde | Demi-unité | Rapport et page PDF |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 2006 | 230 400 | 272 880 | −42 480 | −3,238 | **−6,999** | +3,761 | 5,0 | [2009, p. 14](../base/archives/ccomptes.rbde-2009/2026-11-02-fd260bb1.pdf#page=14) |
| 2007 | 232 440 | 270 630 | −38 190 | −2,024 | −2,155 | +0,131 | 5,0 | [2009, p. 14](../base/archives/ccomptes.rbde-2009/2026-11-02-fd260bb1.pdf#page=14) |
| 2008 | 221 250 | 278 240 | −56 990 | +4,650 | **+5,360** | −0,710 | 5,0 | [2009, p. 14](../base/archives/ccomptes.rbde-2009/2026-11-02-fd260bb1.pdf#page=14) |
| 2009 | 161 020 | 290 920 | −129 900 | +0,952 | −4,866 | **+5,818** | 5,0 | [2009, p. 14](../base/archives/ccomptes.rbde-2009/2026-11-02-fd260bb1.pdf#page=14) |
| 2011 | 201 160 | 291 250 | −90 100 | +1,003 | −1,200 | **−7,798** | 5,0 | [2013, p. 22](../base/archives/ccomptes.rbde-2013/2026-11-02-7b51b725.pdf#page=22) |
| 2012 | 211 380 | 299 540 | −88 160 | +1,161 | +4,715 | −3,554 | 5,0 | [2013, p. 22](../base/archives/ccomptes.rbde-2013/2026-11-02-7b51b725.pdf#page=22) |
| 2013 | 223 220 | 298 650 | −75 430 | +0,871 | +1,944 | −1,074 | 5,0 | [2013, p. 22](../base/archives/ccomptes.rbde-2013/2026-11-02-7b51b725.pdf#page=22) |
| 2014 | 217 170 | 302 880 | −85 710 | −2,179 | −2,587 | +0,408 | 5,0 | [2014, p. 20](../base/archives/ccomptes.rbde-2014/2026-11-02-d25ae2bb.pdf#page=20) |
| 2020 | 217 000 | 389 678 | −172 678 | +0,473 | +0,141 | +0,332 | 0,5 | [2021, p. 24](../base/archives/ccomptes.rbde-2021/2026-11-02-ee21bab8.pdf#page=24) |
| 2021 | 255 215 | 426 732 | −171 518 | +0,329 | −0,417 | −0,254 | 0,5 | [2021, p. 24](../base/archives/ccomptes.rbde-2021/2026-11-02-ee21bab8.pdf#page=24) |
| 2022 | 287 476 | 445 671 | −158 195 | **−0,531** | **−0,638** | +0,107 | 0,5 | [2022, p. 28](../base/archives/ccomptes.rbde-2022/2026-11-02-ec94973d.pdf#page=28) |
| 2023 | 286 406 | 454 565 | −168 159 | −0,351 | −0,410 | +0,060 | 0,5 | [2023, p. 28](../base/archives/ccomptes.rbde-2023/2026-11-02-011f4434.pdf#page=28) |
| 2024 | 289 467 | 443 413 | −153 946 | +0,145 | −0,251 | +0,396 | 0,5 | [2025, p. 30](../base/archives/ccomptes.rbde-2025/2026-11-02-fdc6127d.pdf#page=30) |
| 2025 | 318 707 | 441 194 | −122 488 | +0,214 | −0,313 | −0,473 | 0,5 | [2025, p. 30](../base/archives/ccomptes.rbde-2025/2026-11-02-fdc6127d.pdf#page=30) |

Aucun tableau directement comparable n'a été retenu pour les exercices 2010, 2015, 2016, 2017, 2018, 2019. Une colonne retraitée ou hors fonds de concours ne remplace pas les comptes exécutés sur leur périmètre d'origine.

Rapports de la Cour des comptes publiés sur www.ccomptes.fr

- [Résultats et gestion budgétaire de l'État, exercice 2009 (mai 2010)](https://www.ccomptes.fr/fr/publications/resultats-et-gestion-budgetaire-exercice-2009)
- [Le budget de l'État en 2013 : résultats et gestion (mai 2014)](https://www.ccomptes.fr/fr/publications/le-budget-de-letat-en-2013-resultats-et-gestion)
- [Le budget de l'État en 2014 : résultats et gestion (mai 2015)](https://www.ccomptes.fr/fr/publications/le-budget-de-letat-en-2014-resultats-et-gestion)
- [Le budget de l'État en 2021 : résultats et gestion (juin 2022)](https://www.ccomptes.fr/fr/publications/le-budget-de-letat-en-2021-resultats-et-gestion)
- [Le budget de l'État en 2022 : résultats et gestion (avril 2023)](https://www.ccomptes.fr/fr/publications/le-budget-de-letat-en-2022-resultats-et-gestion)
- [Le budget de l'État en 2023 : résultats et gestion (avril 2024)](https://www.ccomptes.fr/fr/publications/le-budget-de-letat-en-2023-resultats-et-gestion)
- [Le budget de l'État en 2025 : résultats et gestion (avril 2026)](https://www.ccomptes.fr/fr/publications/le-budget-de-letat-en-2025-resultats-et-gestion)
