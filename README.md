# Comptes publics de la France

Reconstituer de façon vérifiable les comptes de l'ensemble des administrations publiques françaises : recettes et dépenses, du total jusqu'au détail, sur le plus d'années possible.

Chaque chiffre est enregistré avec sa fiche d'identité et sa source, et chaque calcul se refait avec le code du dépôt. Les règles sont fixées par la [charte d'indépendance et d'exactitude](CHARTE.md). Les étapes à venir sont dans la [feuille de route](FEUILLE_DE_ROUTE.md).

La [synthèse](SYNTHESE.md) présente les recettes et dépenses constatées pour les exercices clos, avec les soldes correspondants et leurs sources. Les comptes provisoires portent sur des années terminées et restent révisables.

Les [archives des prévisions](archives/PREVISIONS.md) permettent de comparer le budget initial aux résultats de chaque exercice. Un projet de loi d'approbation des comptes peut présenter les montants exécutés même si le Parlement rejette le texte. La synthèse précise les votes documentés et signale les écarts entre sources.

Le [contrôle du budget général de l'État](controles/budget_general.md) rapproche les recettes annuelles des cumuls de décembre de l'Insee. Il vérifie aussi les prélèvements sur recettes à partir des balances de la DGFiP et compare les comptes exécutés aux tableaux de la Cour des comptes. Un écart entre publications appelle une vérification et ne suffit pas à établir une erreur.

Avant de comparer les subventions par commune, consulter les [contrôles des subventions](controles/coherence.md#vérification-des-communes-bénéficiaires). On peut retrouver chaque ligne signalée dans sa copie d'origine.

| Point à vérifier | Liste des projets |
|---|---|
| Le code Insee et le numéro Siren désignent deux communes différentes | [Conflits entre codes](controles/subventions_conflits.csv) |
| Les codes concordent mais le nom correspond à une autre commune du département | [Noms à vérifier](controles/subventions_noms.csv) |
| Les douze champs d'une ligne sont identiques à ceux d'une ligne antérieure du fichier | [Répétitions](controles/subventions_repetitions.csv) |
| La subvention dépasse le coût hors taxe déclaré | [Dépassements](controles/subventions_depassements.csv) |

Une ligne peut figurer dans plusieurs listes. Les montants sont des engagements. Ces alertes ne prouvent ni une erreur d'attribution ni un double paiement. La base conserve toutes les lignes et tous les montants lisibles.

## Contenu

| Dossier | Contenu |
|---|---|
| [base/](base/) | la base des chiffres : tables, schémas, copies archivées des sources ; pour l'instant, les comptes des administrations publiques de l'Insee et d'Eurostat, dont les dépenses par fonction, les recettes impôt par impôt, les comptes complets de l'ensemble et de chaque sous-secteur depuis 1949, de la production à la capacité de financement, la dette au sens de Maastricht par instrument, la dette nette, la dette à la fin de chaque trimestre, et le passage du budget de l'État et des comptes de la sécurité sociale au déficit au sens de Maastricht, puis du déficit à la variation de la dette ; le budget de l'État voté de 2006 à 2026, par mission et par programme, tel que l'ouvre chaque loi de finances initiale, avec les recettes qu'elle évalue, ligne par ligne, le solde qu'elle prévoit, son tableau de financement, le plafond de la variation de la dette et les plafonds d'emplois de l'État, de ses opérateurs et des autorités publiques indépendantes, les crédits qu'ouvre et qu'annule en cours d'année chaque loi de finances rectificative de 2006 à 2025, mission par mission et programme par programme, avec les évaluations de recettes qu'elle révise, ligne par ligne, les soldes qu'elle modifie, son tableau de financement et les plafonds de la dette et des emplois qu'elle fixe de nouveau, et les plafonds d'emplois par ministère, des opérateurs et des autorités publiques indépendantes qu'elle modifie, et le budget exécuté depuis 2006, par mission et par programme, et chacun de ses budgets annexes et comptes spéciaux, son tableau de financement, son compte de résultat et son bilan, d'après les projets de loi de règlement ou d'approbation des comptes transmis au Sénat, et, depuis 2016, la balance de ses comptes, compte par compte, mission par mission et programme par programme, avec ses engagements hors bilan, d'après la DGFiP ; les emplois de l'État consommés en 2008, 2009, 2012 à 2015 et 2021 à 2025, d'après les rapports de la Cour des comptes sur le budget de l'État, de 2018 à 2020 programme par programme, et en 2019 et 2020 pour le budget général, les budgets annexes et chaque mission, d'après les données des projets de loi de règlement de la direction du budget, et en 2006, 2007, 2010, 2011, 2016, 2017 et de 2021 à 2025 ministère par ministère, d'après la DGAFP ; les effectifs de la fonction publique au 31 décembre depuis 1996, pour chacun de ses trois versants, d'après la DGAFP ; sa dette négociable à la fin de chaque mois depuis 2009, d'après l'Agence France Trésor ; les comptes de la sécurité sociale depuis 2004, par branche, pour l'ensemble des régimes de base et le régime général, avec le Fonds de solidarité vieillesse, l'ONDAM, le Fonds de réserve pour les retraites et la CADES, d'après les lois de financement jusqu'aux comptes de 2021 et les projets de loi d'approbation des comptes à partir de 2022, et depuis 2010 leur situation patrimoniale : bilan, fonds propres, dettes financières, entité par entité ; les prestations de chaque régime de protection sociale depuis 1981, risque par risque, et les emplois et les ressources de la protection sociale depuis 1959, d'après la DREES ; les comptes de chaque opérateur de l'État (agences, établissements publics…) en 2010, au budget primitif et au compte financier, et son budget initial 2018, d'après les annexes des projets de loi de finances pour 2012 et 2019 ; les comptes des collectivités locales depuis 2017, niveau par niveau (communes, intercommunalités, départements, régions, syndicats), budgets principaux, budgets annexes, et tous budgets consolidés jusqu'à l'ensemble des collectivités sans double compte, d'après les rapports de l'Observatoire des finances et de la gestion publique locales, et, d'après son portail de données, ceux de chaque commune, de chaque intercommunalité, de chaque syndicat et de chaque établissement public local depuis 2018, de chaque département et de chaque région depuis 2012, avec les dépenses de chaque département par fonction (action sociale, collèges, voirie, transports…), et, budget par budget, ceux de chaque service d'incendie et de secours depuis 2012 et de chaque centre d'action sociale depuis 2018 ; d'après les comptes individuels que publie la DGFiP, l'analyse des équilibres financiers et la fiscalité directe locale de chaque commune depuis 2000, de chaque intercommunalité depuis 2007, de chaque département et de chaque région depuis 2008 ; depuis 2020, ceux de chaque département et de chaque région aussi d'après la Direction générale des collectivités locales ; depuis 2018, la dotation globale de fonctionnement que l'État notifie à chaque commune, à chaque intercommunalité et à chaque département ; depuis 2012, ce que l'État verse à chaque collectivité en compensation de ses impôts, ou lui prélève, d'après le recensement de la DGFiP : allocations compensatrices, dotation de compensation de la réforme de la taxe professionnelle, fonds national de garantie individuelle des ressources, fractions de TVA et coefficient correcteur ; depuis 2018, chaque subvention d'investissement que l'État accorde à un projet d'une collectivité au titre de la DETR, de la DSIL, de la DPV et de la DSID, d'après la Direction générale des collectivités locales ; depuis 2012, les bases, taux et produits de toutes les impositions directes locales sur le territoire de chaque commune (taxes foncières, taxe d'habitation, cotisation foncière des entreprises, part de la CVAE, taxe d'enlèvement des ordures ménagères, taxe sur les surfaces commerciales, impositions forfaitaires sur les entreprises de réseaux), pour chacun de leurs destinataires, des communes à l'État en passant par les chambres consulaires, d'après le recensement de la DGFiP et sa version simplifiée par l'Observatoire ; enfin, ce que compte le secteur public, unité par unité : la liste des organismes divers d'administration centrale et le nombre de ceux d'administration locale, par catégorie, que l'Insee établit pour les comptes nationaux, et le nombre de collectivités territoriales et de groupements au 1er janvier, d'après la Direction générale des collectivités locales ; le coût de chaque dépense fiscale de 2018 à 2023, d'après le tome II des « Évaluations des voies et moyens » des projets de loi de finances pour 2020 à 2023 ; le coût de chaque allègement, exonération ou exemption d'assiette de cotisations de sécurité sociale de 2021 à 2027, et projeté jusqu'en 2030, d'après les annexes des projets de loi de financement et d'approbation des comptes de la sécurité sociale ; et le détail des engagements hors bilan de l'État de 2015 à 2024, engagements de retraite compris, d'après le tableau du compte général de l'État que reproduit la Cour des comptes dans ses rapports de certification |
| [Synthèse](SYNTHESE.md) | recettes, dépenses et soldes constatés depuis 1978, détail par sous-secteur, nature et fonction, principaux impôts, budget général exécuté de l'État, sécurité sociale et collectivités locales |
| [Archives des prévisions](archives/PREVISIONS.md) | recettes, dépenses et soldes prévus par les lois de finances initiales du budget général de l'État depuis 2006, avec les écarts au solde exécuté quand il est disponible |
| [Indicateurs complémentaires](annexes/INDICATEURS.md) | dette, PIB, effectifs de la fonction publique et inventaire de la base complète |
| [controles/](controles/) | le [rapport de cohérence](controles/coherence.md) des sources : sommes, ventilations, soldes, passerelles entre tableaux, ratios, écarts entre sources, comptes de chaque collectivité, flux entre administrations, dépenses des départements par fonction, fiscalité directe locale, recensement des éléments d'imposition, ce que l'État verse à chaque collectivité contre les comptes de gestion de la DGCL, la TVA des régions, les subventions d'investissement de l'État, ce que la base couvre des organismes publics, comptes individuels de la DGFiP, balances des comptes de l'État contre leurs états financiers, dette négociable de l'État contre son tableau de financement et sa balance, comptes de la protection sociale régime par régime, budget de l'État voté contre budget exécuté, mission par mission, lois de finances rectificatives comprises (crédits, recettes, soldes, financement et plafonds d'emplois), emplois consommés contre ces plafonds, effectifs de la fonction publique, dépenses fiscales d'un tome à l'autre et face aux recettes fiscales, niches sociales d'une édition à l'autre, et engagements hors bilan de l'État contre les balances de ses comptes |
| [outils/](outils/) | archivage des sources, import, contrôle, construction, publication et téléchargement de la base, synthèse, veille des sources |
| [reports/](reports/), [research_notes/](research_notes/) | recherche documentaire de départ sur les sources des comptes publics |

## Utiliser la base sans la reconstruire

La base SQLite, prête à interroger, est publiée dans les [« Releases »](https://github.com/g-pliberal/comptes-nationaux/releases) du dépôt chaque fois qu'elle change. Python 3 suffit, sans aucune bibliothèque à installer.

```sh
python3 outils/telecharger.py          # télécharge la dernière base publiée, vérifie ses empreintes
                                       # et écrit base/construite/comptes.sqlite
```

Elle se télécharge aussi à la main : les parties d'une publication, mises bout à bout, font un fichier xz ordinaire (`cat comptes.sqlite.xz.partie* | xz -d > comptes.sqlite`).

## Protéger son identité avant un envoi

Dans chaque nouvelle copie du projet, configurer Git avec son pseudonyme et l'adresse masquée fournie dans les [paramètres de messagerie de GitHub](https://github.com/settings/emails). Installer ensuite le contrôle local depuis la racine du dépôt.

```sh
git config --local user.name "VOTRE_PSEUDONYME"
git config --local user.email "VOTRE_ADRESSE_GITHUB_NOREPLY"
python3 outils/controler_confidentialite.py --installer
python3 outils/controler_confidentialite.py
```

Le script installé dans `.git/hooks/pre-push` vérifie chaque version envoyée, y compris les versions intermédiaires. Il contrôle les noms et adresses des signatures, les messages, les chemins et les lignes de texte ajoutées. Il signale les adresses non masquées, les liens de conversation et certains formats de clés. Si le profil Git global contient un nom en plusieurs mots, il recherche aussi ces mots localement, sans les transmettre. Un changement de configuration ne corrige pas les signatures déjà enregistrées.

GitHub exécute un second contrôle après réception, avant l'envoi des archives et la publication de la base. Il vérifie aussi le titre et la description des demandes de fusion, sans connaître le nom privé du contributeur. Il ne peut pas empêcher l'affichage initial sur GitHub. Vérifier séparément les documents binaires et leurs métadonnées.

## Vérifier

```sh
PYTHONPATH=outils python3 -m unittest discover -s tests -v
python3 outils/valider.py              # contrôle les tables, les références et l'intégrité des copies archivées,
                                       # et relit chaque chiffre publié dans sa copie archivée
python3 outils/controler_coherence.py  # refait le rapport de cohérence des sources
python3 outils/synthetiser.py          # refait la synthèse, les archives des prévisions et les indicateurs
python3 outils/recouper_budget.py      # recoupe les comptes exécutés avec l'Insee, la DGFiP et la Cour des comptes
python3 outils/construire.py           # construit la base SQLite interrogeable
PYTHONPATH=outils python3 tests/verifier_base.py  # compare les totaux et les alertes de la base aux listes de contrôle
```

Le contrôle, le rapport de cohérence et la construction lisent plusieurs copies archivées à la fois, sur tous les processeurs de la machine (`PROCESSUS=1` devant la commande pour n'en utiliser qu'un, avec moins de mémoire) ; leurs résultats ne dépendent pas du nombre de processeurs. Les mêmes contrôles tournent sur GitHub à chaque modification, en même temps sur plusieurs machines. Une base reconstruite se compare à la base publiée : `base/construite/empreintes.csv` donne l'empreinte du contenu de chaque table, la publication aussi.

## Tenir la base à jour

```sh
python3 outils/surveiller.py           # compare ce que publie chaque source à sa copie archivée
```

GitHub lance cette veille chaque lundi et tient à jour un [ticket « Sources à revoir »](https://github.com/g-pliberal/comptes-nationaux/issues?q=is%3Aissue+label%3Aveille). Il indique les jeux modifiés, les nouveaux millésimes, les adresses disparues et les sources que la veille n'a pas pu vérifier. Pour les classeurs XLSX et les séries SDMX de l'Insee, le rapport précise combien de valeurs numériques ont changé. Une nouvelle version s'ajoute à la base en l'archivant puis en l'important. Les copies déjà archivées ne changent jamais.

Pour le budget de l'État, la veille distingue les mois ajoutés ou retirés des montants et statuts révisés. Elle détaille chaque changement de cumul en décembre. Elle recherche également les nouveaux rapports budgétaires et certifications de la Cour des comptes selon les adresses annuelles récentes. Un changement d'adresse peut lui échapper. Toute nouvelle publication reste à examiner avant son intégration.

Quand le script de veille ou son automatisation change sur `main`, [GitHub teste la veille du budget](https://github.com/g-pliberal/comptes-nationaux/actions/workflows/veille.yml) en lecture seule. Seule la veille complète met à jour le ticket.

## Principes

- La norme de référence est le système européen des comptes (SEC 2010) ; les autres comptabilités (budget de l'État, comptes de la sécurité sociale, comptes des collectivités) s'y rattachent par des passerelles documentées.
- On ajoute, on n'efface jamais : les révisions des sources deviennent de nouvelles versions.
- Tout reste sur GitHub : les données, le code, l'historique et les contrôles.
