#!/usr/bin/env python3
"""Écrit la synthèse lisible de la base : les grands chiffres des comptes publics, chacun avec sa source.

    python3 outils/synthetiser.py

Écrit SYNTHESE.md à la racine du dépôt, à partir des tables de chiffres et des fiches des sources. Les tableaux
reprennent les versions archivées les plus récentes, arrondies à l'affichage. Les parts, les écarts et les soldes de
contrôle sont calculés ici. Un chiffre que la base n'a pas s'écrit « — ».
"""

import collections
import re
from decimal import Decimal

from commun import RACINE, lire, ressources_chiffres

SYNTHESE = RACINE / "SYNTHESE.md"
EN_MILLIARDS = {"EUR": 1e-9, "K_EUR": 1e-6, "MIO_EUR": 1e-3, "MD_EUR": 1}
STATUTS = {"provisoire": "provisoire", "semi_definitif": "semi-définitif", "definitif": "définitif"}

SOUS_SECTEURS = [("S13111", "État"), ("S13112", "Organismes divers d'administration centrale"),
                 ("S1313", "Administrations publiques locales"), ("S1314", "Administrations de sécurité sociale"),
                 ("S13", "**Ensemble des administrations publiques**")]
# (concept, libellé, retrait) : une ligne en retrait est une partie de la ligne sans retrait qui la précède.
NATURES = [("INSEE_APU.DEP_FONCTIONNEMENT", "Dépenses de fonctionnement", 0),
           ("SEC2010.D1PAY", "dont rémunération des salariés", 1),
           ("SEC2010.P2", "dont consommations intermédiaires", 1),
           ("INSEE_APU.DEP_PRESTATIONS_TRANSFERTS", "Prestations et autres transferts", 0),
           ("SEC2010.D62PAY", "dont prestations sociales en espèces", 1),
           ("SEC2010.D632PAY", "dont transferts sociaux en nature de produits marchands (soins de ville, "
                               "médicaments, aides au logement…)", 1),
           ("SEC2010.D3PAY", "dont subventions", 1),
           ("SEC2010.D41PAY", "Intérêts versés", 0),
           ("INSEE_APU.DEP_ACTIFS_NON_FINANCIERS", "Acquisitions moins cessions d'actifs non financiers", 0),
           ("SEC2010.P51G", "dont formation brute de capital fixe (investissement)", 1),
           ("SEC2010.TE", "**Dépenses totales**", 0)]
RECETTES = [("INSEE_APU.REC_IMPOTS_COTISATIONS", "Impôts et cotisations sociales", 0),
            ("SEC2010.D2REC", "dont impôts sur la production et les importations (TVA, accises, taxes foncières…)", 1),
            ("SEC2010.D5REC", "dont impôts courants sur le revenu et le patrimoine (impôt sur le revenu, CSG, impôt sur "
                              "les sociétés…)", 1),
            ("SEC2010.D61REC", "dont cotisations sociales nettes", 1),
            ("SEC2010.D91REC", "dont impôts en capital (notamment les droits de succession et de donation)", 1),
            ("SEC2010.D733REC", "dont transferts de recettes fiscales", 1),
            ("SEC2010.D995REC", "dont correction pour impôts et cotisations dus non recouvrables", 1),
            ("INSEE_APU.REC_PRODUCTION", "Recettes de production", 0),
            ("INSEE_APU.REC_REVENUS_PROPRIETE", "Revenus de la propriété", 0),
            ("INSEE_APU.REC_AUTRES_TRANSFERTS", "Autres transferts reçus", 0),
            ("SEC2010.TR", "**Recettes totales**", 0)]
PRELEVEMENTS = [("INSEE_PO.COTISATIONS_EFFECTIVES", "Cotisations sociales effectives"),
                ("SEC2010.D211REC", "Taxe sur la valeur ajoutée (TVA)"),
                ("INSEE_PO.CSG", "Contribution sociale généralisée (CSG)"),
                ("INSEE_PO.IRPP", "Impôt sur le revenu, avant crédits d'impôt"),
                ("INSEE_PO.IS", "Impôt sur les sociétés, avant crédits d'impôt"),
                ("INSEE_PO.TAXE_FONCIERE", "Taxe foncière"),
                ("INSEE_PO.TICPE", "Accises sur les produits énergétiques (TICPE)"),
                ("INSEE_PO.DMTG", "Droits de succession et de donation"),
                ("INSEE_PO.DROITS_ENREGISTREMENT", "Droits d'enregistrement (transactions immobilières et autres)"),
                ("INSEE_PO.TAXE_SALAIRES", "Taxe sur les salaires"),
                ("INSEE_PO.PO", "**Ensemble des prélèvements obligatoires**")]
BRANCHES = [("COMPTES_SECU.MALADIE", "Maladie"), ("COMPTES_SECU.AT_MP", "Accidents du travail et maladies "
                                                                         "professionnelles"),
            ("COMPTES_SECU.VIEILLESSE", "Vieillesse"), ("COMPTES_SECU.FAMILLE", "Famille"),
            ("COMPTES_SECU.AUTONOMIE", "Autonomie"), ("", "**Ensemble des régimes de base**")]
NIVEAUX = [("COMMUNES_BP_BA", "Communes"), ("GFP_BP_BA", "Groupements de communes à fiscalité propre"),
           ("DEPARTEMENTS_BP_BA", "Départements"), ("REGIONS_CTU_BP_BA", "Régions et collectivités territoriales uniques"),
           ("SYNDICATS_BP_BA", "Syndicats"),
           ("COLLECTIVITES_LOCALES_BP_BA", "**Ensemble, sans double compte**")]
VERSANTS = [("FPE", "Fonction publique de l'État"), ("FPT", "Fonction publique territoriale"),
            ("FPH", "Fonction publique hospitalière"), ("FP", "**Ensemble**")]
PRODUCTEURS = {"insee": "Insee", "eurostat": "Eurostat", "senat": "Sénat (textes de loi)",
               "an": "Assemblée nationale (textes de loi)", "ccomptes": "Cour des comptes", "dgafp": "DGAFP",
               "dgcl": "DGCL", "drees": "DREES", "ofgl": "OFGL", "budget": "Direction du budget",
               "secu": "Direction de la sécurité sociale", "tiers": "Chiffres cités par des tiers"}


def fr(x, decimales=1, signe=False):
    texte = format(x, f"{'+' if signe else ''},.{decimales}f")
    return texte.replace(",", " ").replace(".", ",").replace("-", "−")


class Base:
    """Les chiffres publiés, dans leur version la plus récente, et le relevé de ceux que chaque partie cite."""

    def __init__(self):
        self.derniers, self.cites, self.nombre = {}, [], 0
        self.par_producteur = collections.defaultdict(lambda: [set(), 0, set()])
        for r in ressources_chiffres():
            for l in lire(r["path"]):
                self.nombre += 1
                producteur = self.par_producteur[l["source_id"].split(".")[0] if l["nature"] != "cite" else "tiers"]
                producteur[0].add(l["source_id"])
                producteur[1] += 1
                producteur[2].add(l["periode"][:4])
                if l["nature"] != "publie" or l["traitements"]:
                    continue
                cle = (l["perimetre_id"], l["concept_id"], l["fonction_id"], l["unite_id"], l["periode"])
                self.derniers.setdefault(cle, []).append(l)

    def chiffre(self, perimetre, concept, periode, unites=("MD_EUR",), fonction="", sources=()):
        """Le chiffre de cette fiche dans sa version la plus récente, chez les sources dont l'identifiant commence par
        l'un de `sources` (toutes à défaut), dans la première des unités où il existe ; None s'il n'existe pas."""
        for unite in unites:
            lignes = [l for l in self.derniers.get((perimetre, concept, fonction, unite, str(periode)), [])
                      if not sources or l["source_id"].startswith(tuple(sources))]
            if lignes:
                ligne = max(lignes, key=lambda l: (l["version"], l["source_id"]))
                self.cites.append(ligne)
                return ligne
        return None

    def valeur(self, *fiche, **options):
        """La valeur du chiffre, en milliards d'euros pour un montant ; None s'il n'existe pas."""
        ligne = self.chiffre(*fiche, **options)
        return None if ligne is None else float(ligne["valeur"]) * EN_MILLIARDS.get(ligne["unite_id"], 1)

    def annees(self, perimetre, concept, unite="MD_EUR", fonction="", sources=()):
        """Les années pour lesquelles la base a ce chiffre."""
        return sorted(p for (per, c, f, u, p), lignes in self.derniers.items()
                      if (per, c, f, u) == (perimetre, concept, fonction, unite) and len(p) == 4
                      and (not sources or any(l["source_id"].startswith(tuple(sources)) for l in lignes)))

    def sources_citees(self, titres):
        """La ligne « Source » d'une partie : les sources des chiffres cités depuis le dernier appel, avec leur version."""
        versions = collections.defaultdict(set)
        for l in self.cites:
            versions[l["source_id"]].add(l["version"])
        self.cites = []
        if not versions:
            return []
        if len(versions) > 6:
            producteurs = sorted({s.split(".")[0] for s in versions})
            return [f"Sources : {len(versions)} publications ("
                    + ", ".join(f"{PRODUCTEURS.get(p, p)} : `base/tables/chiffres/{p}/`" for p in producteurs) + ").", ""]
        cites = []
        for s, v in sorted(versions.items()):
            titre = titres[s]
            if s.startswith("insee.t"):  # « Tableau 3.101 : Dette des administrations… » → « Insee, tableau 3.101 »
                titre = "Insee, t" + titre.split(" : ")[0][1:]
            cites.append(f"{titre} (`{s}`, version du {max(v)})")
        return [f"Source{'s' if len(cites) > 1 else ''} : " + " ; ".join(cites) + ".", ""]


def n(x, decimales=1, signe=False):
    return "—" if x is None else fr(x, decimales, signe)


def part(x, total):
    return "—" if x is None or not total else fr(100 * x / total, 1)


def retrait(libelle, niveau):
    return ("&nbsp;&nbsp;&nbsp;&nbsp;" * niveau) + libelle


def partie_essentiel(base, annee):
    apu = lambda c, u, s: base.valeur("S13", c, annee, (u,), sources=(s,))
    lignes = [f"## L'essentiel en {annee}", "",
              "L'ensemble des administrations publiques : l'État, les organismes qui en dépendent, les collectivités "
              "locales et la sécurité sociale, au sens des comptes nationaux (SEC 2010).", "",
              "| | Milliards d'euros | % du PIB |", "|---|---:|---:|"]
    for libelle, concept, source in [("Dépenses", "SEC2010.TE", "insee.t3215"), ("Recettes", "SEC2010.TR", "insee.t3215"),
                                     ("Solde (un déficit est négatif)", "SEC2010.B9", "insee.t3106"),
                                     ("Dette au sens de Maastricht, en fin d'année", "PDE.GD", "insee.t3101")]:
        signe = concept == "SEC2010.B9"
        lignes.append(f"| {libelle} | {n(apu(concept, 'MD_EUR', source), 1, signe)} | "
                      f"{n(apu(concept, 'PC_PIB', source), 1, signe)} |")
    po = lambda u: base.valeur("S13_S212", "INSEE_PO.PO", annee, (u,), sources=("insee.t3216",))
    lignes.append(f"| Prélèvements obligatoires, y compris ceux que perçoit l'Union européenne | {n(po('MD_EUR'))} | "
                  f"{n(po('PC_PIB'))} |")
    lignes.append(f"| Produit intérieur brut | {n(base.valeur('S1', 'SEC2010.B1GQ', annee, sources=('insee.t3101',)))} | |")
    statut = base.chiffre("S13", "SEC2010.TE", annee, sources=("insee.t3215",))
    if statut and statut["statut"] in STATUTS:
        lignes += ["", f"Les comptes de {annee} sont {STATUTS[statut['statut']]}s."]
    return lignes + [""]


def ecart_hors_arrondi(total, *termes):
    """Total moins somme, en millions d'euros. Comparer les chiffres en milliards avant l'arrondi d'affichage."""
    lignes = (total, *termes)
    if None in lignes:
        return None
    ecart = Decimal(total["valeur"]) - sum(Decimal(l["valeur"]) for l in termes)
    marge = sum(Decimal("0.5").scaleb(-int(l["decimales"])) for l in lignes)
    return ecart * 1000 if abs(ecart) > marge else Decimal(0)


def ecarts_insee(base, annee):
    """Vérifier séparément les deux flux et le solde de la ligne historique, même si deux écarts se compensent."""
    def flux(tableau, unite="MD_EUR"):
        return [base.chiffre("S13", c, annee, (unite,), sources=(tableau,)) for c in ("SEC2010.TE", "SEC2010.TR")]

    dep, rec = flux("insee.t3215")
    dep_ref, rec_ref = flux("insee.t3201")
    solde = base.chiffre("S13", "SEC2010.B9", annee, sources=("insee.t3106",))
    depense = ecart_hors_arrondi(dep, dep_ref)
    recette = ecart_hors_arrondi(rec, rec_ref)
    bilan = ecart_hors_arrondi(rec, dep, solde)
    if not (depense or recette or bilan):
        return []
    notes = []
    ecarts = [("Les dépenses et les recettes", depense)] if depense == recette else [
        ("Les dépenses", depense), ("Les recettes", recette)]
    for libelle, ecart in ecarts:
        if ecart:
            sens = "supérieures" if ecart > 0 else "inférieures"
            notes.append(f"{libelle} du tableau 3.215 sont {sens} de {fr(abs(ecart))} M€ à celles du tableau 3.201.")
    if depense and depense == recette:
        notes.append("Ces deux écarts se compensent dans le solde.")
    tableau = []
    if bilan:
        publie = fr(Decimal(solde["valeur"]) * 1000, max(0, int(solde["decimales"]) - 3))
        notes.append(f"Le solde recalculé avec les montants du tableau 3.215 diffère du solde publié dans le "
                     f"tableau 3.106 ({publie} M€), repris dans la série ci-dessus.")
        tableau = ["", f"| Source en {annee} | Recettes | Dépenses | Solde recalculé (recettes − dépenses) |",
                   "|---|---:|---:|---:|"]
        eurostat = flux("eurostat.gov_10a_main", "MIO_EUR")
        for source, d, r, facteur in [("Insee 3.201", dep_ref, rec_ref, 1000), ("Insee 3.215", dep, rec, 1000),
                                     ("Eurostat", *eurostat, 1)]:
            if d and r:
                recettes, depenses = Decimal(r["valeur"]) * facteur, Decimal(d["valeur"]) * facteur
                tableau.append(f"| {source} | {fr(recettes)} | {fr(depenses)} | {fr(recettes - depenses)} |")
    return [f"**{annee}**. " + " ".join(notes)] + tableau + [""]


def partie_histoire(base, titres):
    annees_ = base.annees("S13", "SEC2010.TE", sources=("insee.t3215",))
    if not annees_:
        return []
    lignes = [f"## De {annees_[0]} à {annees_[-1]}", "",
              "Les mêmes grandeurs, année par année, en milliards d'euros courants et en % du PIB.", "",
              "| Année | Dépenses | % du PIB | Recettes | % du PIB | Solde | % du PIB | Dette | % du PIB |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for a in annees_:
        cases = []
        for concept, source, signe in [("SEC2010.TE", "insee.t3215", False), ("SEC2010.TR", "insee.t3215", False),
                                       ("SEC2010.B9", "insee.t3106", True), ("PDE.GD", "insee.t3101", False)]:
            cases += [n(base.valeur("S13", concept, a, (u,), sources=(source,)), 1, signe) for u in ("MD_EUR", "PC_PIB")]
        lignes.append(f"| {a} | " + " | ".join(cases) + " |")
    ecarts = [note for a in annees_ for note in ecarts_insee(base, a)]
    if ecarts:
        lignes += ["", "**Écarts entre tableaux de l'Insee.** Les dépenses et recettes viennent du tableau 3.215 "
                   "et le solde du tableau 3.106. Les écarts suivants dépassent les arrondis de publication. "
                   "Les calculs utilisent les montants avant l'arrondi d'affichage, en millions d'euros (M€).", ""]
        lignes += ecarts
        lignes += ["Voir le [rapport de cohérence](controles/coherence.md) pour les comparaisons entre sources."]
    return lignes + [""] + base.sources_citees(titres)


def partie_sous_secteurs(base, annee, titres):
    lignes = [f"## Qui dépense : les sous-secteurs en {annee}", "",
              "En milliards d'euros. Les dépenses et les recettes d'un sous-secteur comprennent ce qu'il verse aux autres "
              "administrations et ce qu'il en reçoit : leur somme dépasse celles de l'ensemble, où ces transferts "
              "s'annulent.", "",
              "| Sous-secteur | Dépenses | Recettes | Solde | Dette |", "|---|---:|---:|---:|---:|"]
    for perimetre, libelle in SOUS_SECTEURS:
        v = lambda c, s: base.valeur(perimetre, c, annee, sources=(s,))
        lignes.append(f"| {libelle} | {n(v('SEC2010.TE', 'insee.t3215'))} | {n(v('SEC2010.TR', 'insee.t3215'))} | "
                      f"{n(v('SEC2010.B9', 'insee.t3106'), 1, True)} | {n(v('PDE.GD', 'insee.t3101'))} |")
    return lignes + [""] + base.sources_citees(titres)


def partie_ventilation(base, annee, titre, intro, postes, total, perimetre, source, titres):
    """Un tableau des postes d'une dépense ou d'une recette de l'année, avec la part de chacun dans le total."""
    reference = base.valeur(perimetre, total, annee, sources=(source,))
    lignes = [f"## {titre}", "", intro, "", "| | Milliards d'euros | % du total |", "|---|---:|---:|"]
    for concept, libelle, niveau in postes:
        v = base.valeur(perimetre, concept, annee, sources=(source,))
        lignes.append(f"| {retrait(libelle, niveau)} | {n(v)} | {part(v, reference)} |")
    if postes == RECETTES:
        lignes += note_impots(base, annee)
    return lignes + [""] + base.sources_citees(titres)


def note_impots(base, annee):
    """Rapprocher le sous-total et les postes affichés, y compris la correction signée de l'Insee."""
    def chiffre(concept):
        return base.chiffre("S13", concept, annee, sources=("insee.t3201",))

    total = chiffre("INSEE_APU.REC_IMPOTS_COTISATIONS")
    postes = {c: chiffre(c) for c, _, niveau in RECETTES if niveau}
    ecart = ecart_hors_arrondi(total, *postes.values())
    if ecart is None:
        return ["", "Des données manquent pour vérifier le total des impôts et cotisations sociales."]
    if ecart:
        return ["", f"**À vérifier.** Le total des impôts et cotisations publié par l'Insee diffère de la somme des "
                    f"postes de {fr(abs(ecart))} M€, au-delà des arrondis."]
    correction = Decimal(postes.pop("SEC2010.D995REC")["valeur"])
    brut = sum(Decimal(p["valeur"]) for p in postes.values())
    return ["", f"En {annee}, les impôts et cotisations s'élèvent à {fr(brut, 3)} Md€ avant correction. "
            f"L'Insee applique une correction de {fr(correction, 3, True)} Md€ pour les sommes non recouvrables, "
            f"ce qui donne {fr(Decimal(total['valeur']), 3)} Md€."]


def ecart_fonctions(base, annee):
    """Comparer le total ventilé par fonction au montant de la série annuelle, pour le même exercice."""
    def libelle(ligne):
        return "total " + STATUTS[ligne["statut"]] if ligne["statut"] in STATUTS else "total"

    fonctions, serie = (base.chiffre("S13", "SEC2010.TE", annee, sources=(s,))
                        for s in ("insee.t3301", "insee.t3215"))
    ecart = ecart_hors_arrondi(fonctions, serie)
    if not ecart:
        return []
    sens = "supérieur" if ecart > 0 else "inférieur"
    return ["", f"Pour {annee}, le {libelle(fonctions)} du tableau 3.301 est {sens} de {fr(abs(ecart))} M€ "
            f"au {libelle(serie)} du tableau 3.215 repris dans la série annuelle."]


def partie_fonctions(base, titres):
    annees_ = base.annees("S13", "SEC2010.TE", sources=("insee.t3301",))
    if not annees_:
        return []
    annee = annees_[-1]
    fonctions = {f["id"]: f["libelle"] for f in lire("tables/fonctions.csv")}
    v = lambda f: base.valeur("S13", "SEC2010.TE", annee, fonction=f, sources=("insee.t3301",))
    total = v("")
    divisions = sorted((f for f in fonctions if len(f) == 4 and f.startswith("GF")), key=lambda f: -(v(f) or 0))
    lignes = [f"## À quoi sert la dépense : les fonctions en {annee}", "",
              f"La dépense de l'ensemble des administrations publiques selon les dix fonctions de la classification "
              f"internationale COFOG, de la plus grande à la plus petite. La dernière année disponible dans le "
              f"tableau 3.301 archivé est {annee}.", "",
              "| Fonction | Milliards d'euros | % du total |", "|---|---:|---:|"]
    lignes += [f"| {fonctions[f]} | {n(v(f))} | {part(v(f), total)} |" for f in divisions]
    lignes.append(f"| **Dépenses totales** | {n(total)} | {part(total, total)} |")
    return lignes + ecart_fonctions(base, annee) + [""] + base.sources_citees(titres)


def partie_prelevements(base, annee, titres):
    v = lambda c: base.valeur("S13_S212", c, annee, sources=("insee.t3217",))
    total = v("INSEE_PO.PO")
    lignes = [f"## Les principaux prélèvements en {annee}", "",
              "Une sélection d'impôts et de cotisations, tous bénéficiaires confondus. Pour passer des impôts et "
              "cotisations sociales du tableau précédent aux prélèvements obligatoires, on retranche les cotisations "
              "sociales imputées et les crédits d'impôt et on ajoute les impôts perçus par l'Union européenne.", "",
              "| | Milliards d'euros | % des prélèvements obligatoires |", "|---|---:|---:|"]
    lignes += [f"| {libelle} | {n(v(c))} | {part(v(c), total)} |" for c, libelle in PRELEVEMENTS]
    return lignes + [""] + base.sources_citees(titres)


def votes_sur_les_comptes(cites, concept):
    """Ne rapporter que les votes documentés pour les textes dont les soldes sont cités.

    Un rejet en première lecture peut précéder une promulgation. Le titre du projet ou un vote isolé ne
    suffit donc pas à établir l'issue de la procédure.
    """
    exercices = {l["source_id"]: l["periode"] for l in cites if l["concept_id"] == concept}
    lois, rejets, votes_distincts = [], [], []
    for source in lire("tables/sources.csv"):
        annee = exercices.get(source["id"])
        note = source["notes"]
        if not annee:
            continue
        if re.search(r" : loi n° [0-9]{4}-[0-9]+ du ", note):
            lois.append(annee)
            continue
        if "loi n°" in note.lower() or "adopté définitivement" in note.lower():
            continue
        suite = note.partition("Rejeté par l'Assemblée nationale le ")[2].partition(".")[0]
        if ", puis définitivement par le Sénat le " in suite or ", puis par le Sénat le " in suite:
            rejets.append(annee)
        elif ", puis adopté par le Sénat" in suite or ", adopté par le Sénat" in suite:
            votes_distincts.append(annee)

    phrases = []
    if lois:
        lois.sort()
        if len(lois) == 1:
            periode = f"l'exercice {lois[0]}"
        elif int(lois[-1]) - int(lois[0]) + 1 == len(lois):
            periode = f"chaque exercice de {lois[0]} à {lois[-1]}"
        else:
            periode = "les exercices " + ", ".join(lois)
        phrases.append(f"Les fiches des sources donnent la référence de la loi promulguée pour {periode}.")
    if rejets:
        rejets.sort()
        textes = "le projet" if len(rejets) == 1 else "les projets"
        annees = rejets[0] if len(rejets) == 1 else ", ".join(rejets[:-1]) + " et " + rejets[-1]
        phrases.append(f"Les deux assemblées ont rejeté {textes} d'approbation des comptes de {annees}.")
    for annee in sorted(votes_distincts):
        phrases.append(f"Pour {annee}, l'Assemblée nationale a rejeté le projet et le Sénat l'a adopté. "
                       "Les sources archivées n'attestent pas d'une approbation définitive des comptes.")
    return [" ".join(phrases) + " Voir les [fiches des sources](base/tables/sources.csv).", ""] if phrases else []


def partie_budget_etat(base, titres):
    lois = ("senat.", "an.")
    annees_ = sorted(set(base.annees("ETAT_LF", "LOLF.SOLDE_BUDGET_GENERAL_LFI", "MIO_EUR", sources=lois))
                     | set(base.annees("ETAT_LF", "LOLF.SOLDE_BUDGET_GENERAL", "EUR", sources=lois)))
    if not annees_:
        return []
    lignes = ["## Le budget de l'État : voté et exécuté", "",
              "Le tableau compare le solde du budget général prévu par la loi de finances initiale au solde exécuté "
              "que présente le projet de loi de règlement ou d'approbation des comptes, en milliards d'euros. "
              "La comptabilité budgétaire et les comptes nationaux mesurent le déficit de l'État selon des règles "
              "différentes.", "",
              "| Année | Solde prévu par la loi de finances initiale | Solde exécuté | Exécuté − prévu |",
              "|---|---:|---:|---:|"]
    for a in annees_:
        prevu = base.valeur("ETAT_LF", "LOLF.SOLDE_BUDGET_GENERAL_LFI", a, ("MIO_EUR",), sources=lois)
        execute = base.valeur("ETAT_LF", "LOLF.SOLDE_BUDGET_GENERAL", a, ("EUR",), sources=lois)
        ecart = None if prevu is None or execute is None else execute - prevu
        lignes.append(f"| {a} | {n(prevu, 1, True)} | {n(execute, 1, True)} | {n(ecart, 1, True)} |")
    lignes += ["", "La dernière colonne est calculée ici. Les lois de finances rectificatives, que la base enregistre "
               "aussi, révisent la prévision en cours d'année.", ""]
    lignes += votes_sur_les_comptes(base.cites, "LOLF.SOLDE_BUDGET_GENERAL")
    return lignes + base.sources_citees(titres)


def partie_secu(base, titres):
    annees_ = base.annees("ROBSS", "COMPTES_SECU.RESULTAT_COMPTABLE")
    if not annees_:
        return []
    annee = annees_[-1]
    lignes = [f"## La sécurité sociale : les régimes de base en {annee}", "",
              "Les recettes, les dépenses et le résultat de l'ensemble des régimes obligatoires de base de sécurité "
              "sociale, par branche, en milliards d'euros, d'après les tableaux d'équilibre présentés au Parlement. "
              "Les recettes et les dépenses de l'ensemble excluent les transferts entre branches. Les résultats "
              "des branches s'additionnent aux arrondis près.", "",
              "Le périmètre diffère de celui des administrations de sécurité sociale en comptabilité nationale. "
              "Les régimes de base comprennent le régime des fonctionnaires de l'État et excluent l'assurance chômage "
              "et les régimes complémentaires de retraite.", "",
              "| Branche | Recettes | Dépenses | Résultat |", "|---|---:|---:|---:|"]
    for branche, libelle in BRANCHES:
        v = lambda c: base.valeur("ROBSS", c, annee, fonction=branche)
        lignes.append(f"| {libelle} | {n(v('COMPTES_SECU.RECETTES'))} | {n(v('COMPTES_SECU.DEPENSES'))} | "
                      f"{n(v('COMPTES_SECU.RESULTAT_COMPTABLE'), 1, True)} |")
    fsv = base.valeur("ROBSS_FSV", "COMPTES_SECU.RESULTAT_COMPTABLE", annee)
    if fsv is not None:
        lignes += ["", f"Avec le Fonds de solidarité vieillesse, le résultat est de {fr(fsv, 1, True)} milliards "
                   f"d'euros."]
    lignes += ["", "Le résultat de l'ensemble des régimes de base, année par année :", "",
               "| Année | " + " | ".join(annees_) + " |", "|---" * (len(annees_) + 1) + "|",
               "| Résultat | " + " | ".join(n(base.valeur("ROBSS", "COMPTES_SECU.RESULTAT_COMPTABLE", a), 1, True)
                                             for a in annees_) + " |", ""]
    lignes += votes_sur_les_comptes(base.cites, "COMPTES_SECU.RESULTAT_COMPTABLE")
    return lignes + base.sources_citees(titres)


def partie_collectivites(base, titres):
    ofgl = ("ofgl.annexe-2c", "ofgl.annexe-2d")
    annees_ = base.annees("COLLECTIVITES_LOCALES_BP_BA", "COMPTES_LOCAUX.DEP_TOTALES_HORS_REMBOURSEMENTS", sources=ofgl)
    if not annees_:
        return []
    annee = annees_[-1]
    lignes = [f"## Les collectivités locales en {annee}", "",
              "Les comptes des collectivités locales, budgets principaux et annexes consolidés, en milliards d'euros, "
              "d'après l'Observatoire des finances et de la gestion publique locales. Ce sont leurs comptes propres, pas "
              "le sous-secteur des comptes nationaux. Les versements entre niveaux s'annulent dans l'ensemble, qui n'est "
              "donc pas la somme des niveaux.", "",
              "| Niveau | Dépenses de fonctionnement | Dépenses d'investissement | Dépenses totales, hors "
              "remboursements de dette | Dette |", "|---|---:|---:|---:|---:|"]
    for perimetre, libelle in NIVEAUX:
        v = lambda c: base.valeur(perimetre, f"COMPTES_LOCAUX.{c}", annee, sources=ofgl)
        lignes.append(f"| {libelle} | {n(v('DEP_FONCTIONNEMENT'))} | {n(v('DEP_INVESTISSEMENT'))} | "
                      f"{n(v('DEP_TOTALES_HORS_REMBOURSEMENTS'))} | {n(v('DETTE'))} |")
    return lignes + [""] + base.sources_citees(titres)


def partie_fonction_publique(base, titres):
    concept = "FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES"
    annees_ = base.annees("FP", concept, "K_PERSONNES")
    if not annees_:
        return []
    reperes = [a for a in annees_ if a == annees_[0] or a == annees_[-1] or int(a) % 5 == 0]
    v = lambda p, a: base.valeur(p, concept, a, ("K_PERSONNES",))
    lignes = ["## La fonction publique", "",
              "Les agents des trois versants de la fonction publique au 31 décembre en France hors Mayotte, en milliers "
              "de personnes, hors bénéficiaires de contrats aidés. La DGAFP reconstitue chaque série séparément pour les "
              "années anciennes. La somme des trois versants peut donc différer du total publié. Les notes des chiffres "
              "précisent les ruptures de série.", "", "| Versant | " + " | ".join(reperes) + " |",
              "|---" + "|---:" * len(reperes) + "|"]
    lignes += [f"| {libelle} | " + " | ".join(n(v(p, a), 0) for a in reperes) + " |" for p, libelle in VERSANTS]
    return lignes + [""] + base.sources_citees(titres)


def partie_contenu(base):
    lignes = ["## Ce que contient la base", "",
              f"{fr(base.nombre, 0)} chiffres enregistrés un par un, chacun avec sa fiche d'identité et l'endroit exact où "
              f"le relire dans la copie archivée de sa source. Les années couvertes comprennent les prévisions.", "",
              "| Producteur | Publications | Chiffres | Années couvertes |", "|---|---:|---:|---|"]
    for producteur, (sources, nombre, annees_) in sorted(base.par_producteur.items(), key=lambda p: -p[1][1]):
        lignes.append(f"| {PRODUCTEURS.get(producteur, producteur)} | {len(sources)} | {fr(nombre, 0)} | "
                      f"{min(annees_)}-{max(annees_)} |")
    copies = {c: sum(int(f["lignes"]) for f in lire(f"tables/{t}.csv") if f.get("contenu", c) == c)
              for t, c in [("fichiers_collectivites", "montants"), ("fichiers_comptes_individuels", "comptes"),
                           ("fichiers_balances_etat", "balance")]}
    communes = sum(int(f["communes"]) for f in lire("tables/fichiers_rei.csv"))
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    balances = [f for f in lire("tables/fichiers_balances_collectivites.csv") if f["contenu"] == "balance"]
    locales = sum(int(f["lignes"]) for f in balances if not fichiers[f["fichier_id"]]["chemin"].startswith("releases/"))
    rangees = sum(int(f["lignes"]) for f in balances if fichiers[f["fichier_id"]]["chemin"].startswith("releases/"))
    lignes += ["", "S'y ajoutent, lus dans les copies archivées quand la base se construit :", "",
               f"- {fr(copies['montants'], 0)} lignes de comptes, de fiscalité et de dotations de chaque collectivité "
               f"locale, d'après l'OFGL ;",
               f"- {fr(copies['comptes'], 0)} lignes de collectivités dans les comptes individuels de la DGFiP ;",
               f"- {fr(copies['balance'], 0)} lignes des balances des comptes de l'État ;",
               f"- {fr(locales, 0)} lignes des balances comptables des départements et des régions, budget par budget "
               f"et compte par compte, d'après la DGFiP ;",
               f"- {fr(rangees, 0)} lignes des balances comptables des communes, des groupements à fiscalité propre, "
               f"des syndicats et des établissements publics locaux, que la base ne reprend pas mais qu'elle lit et "
               f"contrôle dans leurs copies, rangées dans les « Releases » de GitHub ;",
               f"- {fr(communes, 0)} lignes de communes dans le recensement des éléments d'imposition (REI).", "",
               f"Le tout repose sur {fr(len(lire('tables/fichiers.csv')), 0)} copies archivées des sources, dont "
               f"l'empreinte prouve qu'elles sont intactes. Le détail de chaque table est dans "
               f"[base/README.md](base/README.md), les contrôles de cohérence dans "
               f"[controles/coherence.md](controles/coherence.md)."]
    return lignes


def synthese():
    base = Base()
    titres = {s["id"]: s["titre"] for s in lire("tables/sources.csv")}
    annees_ = base.annees("S13", "SEC2010.TE", sources=("insee.t3215",))
    annee = annees_[-1] if annees_ else ""
    lignes = ["# Synthèse des comptes publics de la France", "",
              "Fichier généré par `outils/synthetiser.py` à partir de la base : ne pas le modifier à la main.", "",
              "Les tableaux reprennent les chiffres publiés dans la version archivée la plus récente de chaque source, "
              "arrondis à l'affichage. Les parts en % d'un total, les écarts et les soldes de contrôle sont calculés "
              "à partir des chiffres publiés. Un déficit s'écrit "
              "avec le signe « − ». Pour relire un chiffre dans sa source, le chercher dans la table de la source "
              "citée sous chaque tableau (`base/tables/chiffres/<producteur>/<tableau>.csv`), qui donne son emplacement "
              "exact dans la copie archivée.", ""]
    if annee:
        lignes += partie_essentiel(base, annee) + base.sources_citees(titres) + partie_histoire(base, titres)
        lignes += partie_sous_secteurs(base, annee, titres)
        lignes += partie_ventilation(
            base, annee, f"Ce que les administrations dépensent : la nature des dépenses en {annee}",
            "Les dépenses de l'ensemble des administrations publiques selon leur nature.", NATURES, "SEC2010.TE", "S13",
            "insee.t3201", titres)
        lignes += partie_fonctions(base, titres)
        lignes += partie_ventilation(
            base, annee, f"D'où vient l'argent : les recettes en {annee}",
            "Les recettes de l'ensemble des administrations publiques.", RECETTES, "SEC2010.TR", "S13", "insee.t3201",
            titres)
        lignes += partie_prelevements(base, annee, titres)
    lignes += partie_budget_etat(base, titres) + partie_secu(base, titres) + partie_collectivites(base, titres)
    lignes += partie_fonction_publique(base, titres) + partie_contenu(base)
    return "\n".join(lignes).rstrip("\n") + "\n"


if __name__ == "__main__":
    SYNTHESE.write_text(synthese(), encoding="utf-8")
    print(f"écrit : {SYNTHESE.relative_to(RACINE)}")
