#!/usr/bin/env python3
"""Écrit la synthèse lisible de la base : les grands chiffres des comptes publics, chacun avec sa source.

    python3 outils/synthetiser.py

Écrit SYNTHESE.md pour les flux constatés, archives/PREVISIONS.md pour la comparaison avec le budget initial
et annexes/INDICATEURS.md pour les autres indicateurs et l'inventaire. Les versions archivées les plus récentes
sont arrondies à l'affichage. Un chiffre que la base n'a pas s'écrit « — ».
"""

import collections
import re
from decimal import Decimal

from commun import RACINE, lire, ressources_chiffres

SYNTHESE = RACINE / "SYNTHESE.md"
PREVISIONS = RACINE / "archives" / "PREVISIONS.md"
INDICATEURS = RACINE / "annexes" / "INDICATEURS.md"
BUDGET_GENERAL = ("LOLF.BG_RECETTES_NETTES", "LOLF.BG_DEPENSES_NETTES", "LOLF.SOLDE_BUDGET_GENERAL")
PREVISIONS_LFI = {c + "_LFI" for c in BUDGET_GENERAL}
TEXTES = ("senat.", "an.")
OFGL = ("ofgl.annexe-2c", "ofgl.annexe-2d")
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


def exercice_clos(ligne):
    """Un exercice annuel est clos avant la publication de ses résultats. La date seule ne suffit pas
    à distinguer une prévision rééditée d'un compte provisoire portant sur l'année écoulée."""
    if ligne["periode"][:4] >= ligne["version"][:4] or re.search(r"_LF[IR](?:_|$)", ligne["concept_id"]):
        return False
    if ligne["source_id"].startswith("eurostat.") and "f" in ligne["drapeau_source"].lower():
        return False
    if ligne["statut"] in STATUTS:
        return True
    # Ces deux séries rétrospectives n'indiquent pas systématiquement de statut.
    return ligne["statut"] == "non_precise" and (
        (ligne["source_id"] == "eurostat.gov_10a_main" and ligne["concept_id"] in ("SEC2010.TE", "SEC2010.TR"))
        or (ligne["source_id"].startswith("dgafp.") and ligne["concept_id"] == "FONCTION_PUBLIQUE.EFFECTIFS_PHYSIQUES"))


class Base:
    """Conserver les prévisions hors de l'index interrogé par la synthèse, y compris pour les années passées."""

    def __init__(self):
        self.derniers, self.cites, self.nombre = {}, [], 0
        self.budgets_initiaux = collections.defaultdict(dict)
        self.par_producteur = collections.defaultdict(lambda: [set(), 0, set()])
        for r in ressources_chiffres():
            for l in lire(r["path"]):
                self.nombre += 1
                producteur = self.par_producteur[l["source_id"].split(".")[0] if l["nature"] != "cite" else "tiers"]
                producteur[0].add(l["source_id"])
                producteur[1] += 1
                producteur[2].add(l["periode"][:4])
                if l["nature"] != "publie" or l["zone"] != "FR":
                    continue
                # La situation de décembre sert uniquement à recouper les flux annuels du budget général.
                if l["source_id"] == "insee.bdm-comptes-etat":
                    if l["traitements"] != "cumul_depuis_janvier" or not l["periode"].endswith("-12"):
                        continue
                elif l["traitements"] or len(l["periode"]) != 4:
                    continue
                if (l["concept_id"] in PREVISIONS_LFI and l["perimetre_id"] == "ETAT_LF" and not l["fonction_id"]
                        and l["unite_id"] == "MIO_EUR" and l["source_id"].startswith(TEXTES) and len(l["periode"]) == 4):
                    budget = self.budgets_initiaux[l["periode"]]
                    concept = l["concept_id"].removesuffix("_LFI")
                    if concept not in budget or l["version"] > budget[concept]["version"]:
                        budget[concept] = l
                    continue
                if not exercice_clos(l):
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
            return [f"Ces données proviennent de {len(versions)} publications ("
                    + ", ".join(f"{PRODUCTEURS.get(p, p)} dans `base/tables/chiffres/{p}/`" for p in producteurs) + ").", ""]
        cites = []
        for s, v in sorted(versions.items()):
            titre = titres[s]
            if s.startswith("insee.t"):  # « Tableau 3.101 : Dette des administrations… » → « Insee, tableau 3.101 »
                titre = "Insee, t" + titre.split(" : ")[0][1:]
            cites.append(f"{titre} (`{s}`, version du {max(v)})")
        return ["**Sources**", ""] + [f"- {cite}" for cite in cites] + [""]


def n(x, decimales=1, signe=False):
    return "—" if x is None else fr(x, decimales, signe)


def part(x, total):
    return "—" if x is None or not total else fr(100 * x / total, 1)


def retrait(libelle, niveau):
    return ("&nbsp;&nbsp;&nbsp;&nbsp;" * niveau) + libelle


def partie_essentiel(base, annee):
    apu = lambda c, u, s: base.valeur("S13", c, annee, (u,), sources=(s,))
    lignes = [f"## L'essentiel en {annee}", "",
              "Les comptes nationaux (SEC 2010) regroupent ici l'État, les organismes qui en dépendent, les "
              "collectivités locales et la sécurité sociale.", "",
              "| | Milliards d'euros | % du PIB |", "|---|---:|---:|"]
    for libelle, concept, source in [("Dépenses", "SEC2010.TE", "insee.t3215"), ("Recettes", "SEC2010.TR", "insee.t3215"),
                                     ("Solde (un déficit est négatif)", "SEC2010.B9", "insee.t3106")]:
        signe = concept == "SEC2010.B9"
        lignes.append(f"| {libelle} | {n(apu(concept, 'MD_EUR', source), 1, signe)} | "
                      f"{n(apu(concept, 'PC_PIB', source), 1, signe)} |")
    po = lambda u: base.valeur("S13_S212", "INSEE_PO.PO", annee, (u,), sources=("insee.t3216",))
    lignes.append(f"| Prélèvements obligatoires, y compris ceux que perçoit l'Union européenne | {n(po('MD_EUR'))} | "
                  f"{n(po('PC_PIB'))} |")
    statut = base.chiffre("S13", "SEC2010.TE", annee, sources=("insee.t3215",))
    if statut and statut["statut"] in STATUTS:
        lignes += ["", f"Les comptes de {annee} sont {STATUTS[statut['statut']]}s."]
    return lignes + [""]


def ecart_hors_arrondi(total, *termes):
    """Total moins somme en millions d'euros, en tenant compte de la précision publiée dans chaque unité."""
    lignes = (total, *termes)
    if None in lignes:
        return None

    def puissance(l):
        return {"EUR": -6, "MIO_EUR": 0, "MD_EUR": 3}[l.get("unite_id", "MD_EUR")]

    valeurs = [Decimal(l["valeur"]).scaleb(puissance(l)) for l in lignes]
    ecart = valeurs[0] - sum(valeurs[1:])
    marge = sum(Decimal("0.5").scaleb(puissance(l) - int(l["decimales"])) for l in lignes)
    return ecart if abs(ecart) > marge else Decimal(0)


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
    lignes = [f"## Comptes publics de {annees_[0]} à {annees_[-1]}", "",
              "Montants en milliards d'euros courants et en % du PIB.", "",
              "| Année | Dépenses | % du PIB | Recettes | % du PIB | Solde | % du PIB |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    revisables = []
    for a in annees_:
        cases = []
        for concept, source, signe in [("SEC2010.TE", "insee.t3215", False), ("SEC2010.TR", "insee.t3215", False),
                                       ("SEC2010.B9", "insee.t3106", True)]:
            cases += [n(base.valeur("S13", concept, a, (u,), sources=(source,)), 1, signe) for u in ("MD_EUR", "PC_PIB")]
        lignes.append(f"| {a} | " + " | ".join(cases) + " |")
        statut = base.chiffre("S13", "SEC2010.TE", a, sources=("insee.t3215",))["statut"]
        if statut in ("provisoire", "semi_definitif"):
            revisables.append(f"Le compte de {a} est {STATUTS[statut]}.")
    if revisables:
        lignes += ["", " ".join(revisables)]
    ecarts = [note for a in annees_ for note in ecarts_insee(base, a)]
    if ecarts:
        lignes += ["", "**Écarts entre tableaux de l'Insee.** Les dépenses et recettes viennent du tableau 3.215 "
                   "et le solde du tableau 3.106. Les écarts suivants dépassent les arrondis de publication. "
                   "Les calculs utilisent les montants avant l'arrondi d'affichage, en millions d'euros (M€).", ""]
        lignes += ecarts
        lignes += ["Voir le [rapport de cohérence](controles/coherence.md) pour les comparaisons entre sources."]
    return lignes + [""] + base.sources_citees(titres)


def partie_sous_secteurs(base, annee, titres):
    lignes = [f"## Recettes et dépenses par sous-secteur en {annee}", "",
              "En milliards d'euros. Chaque sous-secteur inclut les transferts qu'il verse aux autres administrations "
              "ou qu'il reçoit d'elles. Ces transferts s'annulent dans le total consolidé.", "",
              "| Sous-secteur | Dépenses | Recettes | Solde |", "|---|---:|---:|---:|"]
    for perimetre, libelle in SOUS_SECTEURS:
        v = lambda c, s: base.valeur(perimetre, c, annee, sources=(s,))
        lignes.append(f"| {libelle} | {n(v('SEC2010.TE', 'insee.t3215'))} | {n(v('SEC2010.TR', 'insee.t3215'))} | "
                      f"{n(v('SEC2010.B9', 'insee.t3106'), 1, True)} |")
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
    lignes = [f"## Dépenses par fonction en {annee}", "",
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


def controles_budget(base, annee, recettes, depenses, solde):
    """Recouper le solde annuel et les deux flux. Les séries de décembre incluent les prélèvements sur recettes."""
    annuel = base.chiffre("ETAT_LF", "LOLF.SOLDE_BUDGET_GENERAL", annee, sources=("insee.t3107",))
    psr = base.chiffre("ETAT_LF", "LOLF.BG_PRELEVEMENTS_SUR_RECETTES", annee, ("EUR",), sources=TEXTES)

    def decembre(concept):
        return base.chiffre("ETAT_LF", concept, annee + "-12", ("MIO_EUR",), sources=("insee.bdm-comptes-etat",))

    return {"recettes": ecart_hors_arrondi(decembre("LOLF.BG_RECETTES_AVANT_PSR"), recettes, psr),
            "dépenses": ecart_hors_arrondi(decembre("LOLF.BG_DEPENSES_Y_COMPRIS_PSR"), depenses, psr),
            "solde": ecart_hors_arrondi(annuel, solde)}


def partie_budget_etat(base, titres):
    annees_ = sorted({a for c in BUDGET_GENERAL for a in base.annees("ETAT_LF", c, "EUR", sources=TEXTES)})
    if not annees_:
        return []
    lignes = ["## Exécution du budget général de l'État", "",
              "Montants nets constatés après clôture, fonds de concours compris, en milliards d'euros. "
              "Ce tableau exclut les budgets annexes et les comptes spéciaux. "
              "Le solde budgétaire et le déficit de l'État en comptabilité nationale suivent des règles différentes.", "",
              "| Année | Recettes nettes | Dépenses nettes | Solde exécuté |",
              "|---|---:|---:|---:|"]
    controles = {}
    for a in annees_:
        r, d, s = [base.chiffre("ETAT_LF", c, a, ("EUR",), sources=TEXTES) for c in BUDGET_GENERAL]
        if None in (r, d, s) or len({l["fichier_id"] for l in (r, d, s)}) != 1:
            raise ValueError(f"Budget général {a} incomplet ou issu de plusieurs éditions")
        recettes, depenses, solde = (Decimal(l["valeur"]) for l in (r, d, s))
        if recettes - depenses != solde:
            raise ValueError(f"Budget général {a} incohérent avant arrondi")
        lignes.append(f"| {a} | {fr(recettes / 10**9)} | {fr(depenses / 10**9)} | {fr(solde / 10**9, 1, True)} |")
        controles[a] = controles_budget(base, a, r, d, s)
    lignes += ["", "**Contrôle des résultats**", "",
               "Pour chaque exercice, les recettes moins les dépenses redonnent le solde publié au centime près. "
               "Le [tableau 3.107 de l'Insee](base/tables/chiffres/insee/t3107.csv) permet de vérifier le solde. "
               "Pour comparer les recettes et les dépenses, on retranche des [cumuls de décembre de l'Insee]"
               "(base/tables/chiffres/insee/bdm-comptes-etat.csv) les prélèvements sur recettes du compte annuel. "
               "Ce second contrôle dépend donc en partie du compte vérifié.", "",
               "| Poste | Concordance à l'arrondi près | Années sans comparaison possible |",
               "|---|---:|---|"]
    differences = []
    for poste in ("recettes", "dépenses", "solde"):
        compares = [a for a in annees_ if controles[a][poste] is not None]
        manquants = [a for a in annees_ if a not in compares]
        ecarts = [f"{a} ({fr(controles[a][poste], 3, True)} M€)" for a in compares if controles[a][poste]]
        bilan = f"{len(compares) - len(ecarts)} sur {len(compares)}" if compares else "—"
        lignes.append(f"| {poste.capitalize()} | {bilan} | {', '.join(manquants) or 'Aucune'} |")
        if ecarts:
            differences += ["", f"Pour le poste « {poste} », les écarts dépassent les arrondis en "
                            + ", ".join(ecarts) + ". Le signe indique le sens de l'écart (Insee moins compte annuel)."]
    lignes += differences
    lignes += ["", "Le [contrôle détaillé du budget général](controles/budget_general.md) montre comment "
               "les recettes annuelles sont reconstituées. Il compare aussi les prélèvements avec les balances "
               "de la DGFiP et les montants exécutés avec les rapports de la Cour des comptes."]
    lignes += ["", "**Lecture des votes**", "",
               "Après la clôture de l'exercice, le gouvernement présente les recettes et dépenses réalisées "
               "dans un projet de loi de règlement ou d'approbation des comptes. Le Parlement peut rejeter "
               "ce texte sans que cela remette en cause la réalité des opérations enregistrées.", ""]
    lignes += votes_sur_les_comptes(base.cites, "LOLF.SOLDE_BUDGET_GENERAL")
    return lignes + base.sources_citees(titres)


def archive_previsions(base, titres):
    """Conserver les prévisions initiales, y compris les années sans résultat, et le rapprochement historique."""
    lignes = ["# Archives des prévisions du budget général de l'État", "",
              "Document généré par `outils/synthetiser.py`. [Retour aux comptes constatés](../SYNTHESE.md).", "",
              "Les trois premières colonnes de montants reprennent la loi de finances initiale, en milliards d'euros. "
              "La comparaison utilise le solde exécuté du même exercice. Un tiret indique une valeur indisponible. "
              "Les écarts sont calculés avant arrondi.", "",
              "| Année | Recettes nettes prévues | Dépenses nettes prévues | Solde prévu | Solde exécuté | Exécuté − prévu |",
              "|---|---:|---:|---:|---:|---:|"]
    for a, budget in sorted(base.budgets_initiaux.items()):
        base.cites.extend(budget.values())
        r, d, s = (Decimal(budget[c]["valeur"]) / 1000 if c in budget else None for c in BUDGET_GENERAL)
        resultat = base.chiffre("ETAT_LF", "LOLF.SOLDE_BUDGET_GENERAL", a, ("EUR",), sources=TEXTES)
        execute = Decimal(resultat["valeur"]) / 10**9 if resultat else None
        ecart = None if s is None or execute is None else execute - s
        lignes.append(f"| {a} | {n(r)} | {n(d)} | {n(s, 1, True)} | {n(execute, 1, True)} | {n(ecart, 1, True)} |")
    lignes += [""] + base.sources_citees(titres)
    lignes += ["Les révisions en cours d'année et les autres projections restent accessibles dans les "
               "[tables d'origine](../base/tables/chiffres/) et les [copies archivées](../base/archives/). "
               "Le [rapport de cohérence](../controles/coherence.md) détaille les comparaisons budgétaires."]
    return "\n".join(lignes) + "\n"


def partie_secu(base, titres):
    annees_ = base.annees("ROBSS", "COMPTES_SECU.RESULTAT_COMPTABLE", sources=TEXTES)
    if not annees_:
        return []
    annee = annees_[-1]
    lignes = [f"## Régimes de base de la sécurité sociale en {annee}", "",
              "Les tableaux d'équilibre présentés au Parlement après la clôture de l'exercice donnent les comptes "
              "des régimes obligatoires de base par branche, en milliards d'euros. "
              "Les recettes et les dépenses de l'ensemble excluent les transferts entre branches. Les résultats "
              "des branches s'additionnent aux arrondis près.", "",
              "Le périmètre diffère de celui des administrations de sécurité sociale en comptabilité nationale. "
              "Les régimes de base comprennent le régime des fonctionnaires de l'État et excluent l'assurance chômage "
              "et les régimes complémentaires de retraite.", "",
              "| Branche | Recettes | Dépenses | Résultat |", "|---|---:|---:|---:|"]
    for branche, libelle in BRANCHES:
        v = lambda c: base.valeur("ROBSS", c, annee, fonction=branche, sources=TEXTES)
        lignes.append(f"| {libelle} | {n(v('COMPTES_SECU.RECETTES'))} | {n(v('COMPTES_SECU.DEPENSES'))} | "
                      f"{n(v('COMPTES_SECU.RESULTAT_COMPTABLE'), 1, True)} |")
    fsv = base.valeur("ROBSS_FSV", "COMPTES_SECU.RESULTAT_COMPTABLE", annee, sources=TEXTES)
    if fsv is not None:
        lignes += ["", f"Avec le Fonds de solidarité vieillesse, le résultat est de {fr(fsv, 1, True)} milliards "
                   f"d'euros."]
    lignes += ["", "### Ensemble des régimes de base hors Fonds de solidarité vieillesse", "",
               "Montants en milliards d'euros. Le [tableau 3.108 de l'Insee](base/tables/chiffres/insee/t3108.csv) "
               "donne le résultat comptable du seul régime général. Il ne permet donc pas de vérifier directement "
               "le résultat de l'ensemble des régimes de base.", "",
               "| Année | Recettes | Dépenses | Résultat |", "|---|---:|---:|---:|"]
    for a in annees_:
        r, d, s = (base.valeur("ROBSS", "COMPTES_SECU." + c, a, sources=TEXTES)
                   for c in ("RECETTES", "DEPENSES", "RESULTAT_COMPTABLE"))
        lignes.append(f"| {a} | {n(r)} | {n(d)} | {n(s, 1, True)} |")
    lignes.append("")
    lignes += votes_sur_les_comptes(base.cites, "COMPTES_SECU.RESULTAT_COMPTABLE")
    return lignes + base.sources_citees(titres)


def partie_collectivites(base, titres):
    perimetre_total = "COLLECTIVITES_LOCALES_BP_BA"
    depenses = "COMPTES_LOCAUX.DEP_TOTALES_HORS_REMBOURSEMENTS"
    annees_ = base.annees(perimetre_total, depenses, sources=OFGL)
    if not annees_:
        return []
    annee = annees_[-1]
    statut = base.chiffre(perimetre_total, depenses, annee, sources=OFGL)["statut"]
    lignes = [f"## Les collectivités locales en {annee}", "",
              f"Les comptes {STATUTS[statut]}s de {annee} proviennent des comptes de gestion de la DGFiP, "
              "regroupés par l'Observatoire des finances et de la gestion publique locales. Les montants, en "
              "milliards d'euros, consolident les budgets principaux et annexes. Les transferts entre niveaux "
              "s'annulent dans l'ensemble. Le périmètre diffère de celui des administrations publiques locales "
              "en comptabilité nationale.", "",
              "| Niveau | Recettes hors emprunts | Dépenses hors remboursements de dette | Dont fonctionnement "
              "| Dont investissement |", "|---|---:|---:|---:|---:|"]
    for perimetre, libelle in NIVEAUX:
        v = lambda c: base.valeur(perimetre, f"COMPTES_LOCAUX.{c}", annee, sources=OFGL)
        lignes.append(f"| {libelle} | {n(v('REC_TOTALES_HORS_EMPRUNTS'))} | "
                      f"{n(v('DEP_TOTALES_HORS_REMBOURSEMENTS'))} | {n(v('DEP_FONCTIONNEMENT'))} | "
                      f"{n(v('DEP_INVESTISSEMENT'))} |")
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
    subventions = sum(int(f["projets"]) for f in lire("tables/fichiers_subventions.csv"))
    fichiers = {f["id"]: f for f in lire("tables/fichiers.csv")}
    balances = [f for f in lire("tables/fichiers_balances_collectivites.csv") if f["contenu"] == "balance"]
    locales = sum(int(f["lignes"]) for f in balances if not fichiers[f["fichier_id"]]["chemin"].startswith("releases/"))
    rangees = sum(int(f["lignes"]) for f in balances if fichiers[f["fichier_id"]]["chemin"].startswith("releases/"))
    lignes += ["", "Les archives contiennent aussi les données suivantes.", "",
               f"- {fr(copies['montants'], 0)} lignes de comptes, de fiscalité et de dotations de chaque collectivité "
               f"locale, d'après l'OFGL.",
               f"- {fr(copies['comptes'], 0)} lignes de collectivités dans les comptes individuels de la DGFiP.",
               f"- {fr(copies['balance'], 0)} lignes des balances des comptes de l'État.",
               f"- {fr(locales, 0)} lignes des balances comptables des départements et des régions, budget par budget "
               f"et compte par compte, d'après la DGFiP.",
               f"- {fr(rangees, 0)} lignes des balances comptables des communes, des groupements à fiscalité propre, "
               f"des syndicats et des établissements publics locaux. Ces lignes sont contrôlées directement dans "
               f"les copies des « Releases » de GitHub et restent hors de la base SQLite.",
               f"- {fr(subventions, 0)} lignes de projets dans les listes de subventions d'investissement de la DGCL.",
               f"- {fr(communes, 0)} lignes de communes dans le recensement des éléments d'imposition (REI).", "",
               f"Le tout repose sur {fr(len(lire('tables/fichiers.csv')), 0)} copies archivées des sources, dont "
               f"l'empreinte prouve qu'elles sont intactes. Le détail de chaque table est dans "
               f"[la documentation de la base](../base/README.md) et les contrôles dans "
               f"[le rapport de cohérence](../controles/coherence.md)."]
    return lignes


def indicateurs(base, titres):
    lignes = ["# Indicateurs complémentaires et inventaire", "",
              "Document généré par `outils/synthetiser.py`. Voir aussi la [synthèse des recettes et dépenses]"
              "(../SYNTHESE.md) et les [archives des prévisions](../archives/PREVISIONS.md).", ""]
    source = ("insee.t3101",)
    annees_ = base.annees("S13", "PDE.GD", sources=source)
    if annees_:
        annee = annees_[-1]
        lignes += ["## Dette publique et produit intérieur brut", "",
                   "Dette au sens de Maastricht en fin d'année et PIB annuel en milliards d'euros courants.", "",
                   "| Année | Dette | Dette en % du PIB | PIB | Statut du compte |", "|---|---:|---:|---:|---|"]
        for a in annees_:
            dette = base.chiffre("S13", "PDE.GD", a, sources=source)
            part_pib = base.valeur("S13", "PDE.GD", a, ("PC_PIB",), sources=source)
            pib = base.valeur("S1", "SEC2010.B1GQ", a, sources=source)
            lignes.append(f"| {a} | {fr(Decimal(dette['valeur']))} | {n(part_pib)} | {n(pib)} | "
                          f"{STATUTS[dette['statut']]} |")
        lignes += ["", f"### Contribution des sous-secteurs à la dette en {annee}, en milliards d'euros", "",
                   "| Sous-secteur | Dette |", "|---|---:|"]
        for perimetre, libelle in SOUS_SECTEURS:
            lignes.append(f"| {libelle} | {n(base.valeur(perimetre, 'PDE.GD', annee, sources=source))} |")
        social, autre = (base.chiffre("S1314", "PDE.GD", annee, sources=(s,)) for s in ("insee.t3101", "insee.t3104"))
        ecart = ecart_hors_arrondi(social, autre)
        if ecart:
            lignes += ["", f"Pour les administrations de sécurité sociale en {annee}, le tableau 3.104 donne "
                       f"{fr(Decimal(autre['valeur']))} milliards d'euros. L'écart avec le tableau 3.101 repris "
                       f"ci-dessus atteint {fr(abs(ecart), 0)} M€ et dépasse les arrondis."]
        lignes += [""] + base.sources_citees(titres)
    annees_ = base.annees("COLLECTIVITES_LOCALES_BP_BA", "COMPTES_LOCAUX.DETTE", sources=OFGL)
    if annees_:
        annee = annees_[-1]
        lignes += [f"## Dette des collectivités locales en {annee}", "",
                   "En milliards d'euros, selon les comptes propres des collectivités. Le périmètre et la définition "
                   "de la dette diffèrent de ceux du tableau précédent.", "",
                   "| Niveau | Dette | Statut du compte |", "|---|---:|---|"]
        for perimetre, libelle in NIVEAUX:
            dette = base.chiffre(perimetre, "COMPTES_LOCAUX.DETTE", annee, sources=OFGL)
            montant = fr(Decimal(dette["valeur"])) if dette else "—"
            statut = STATUTS[dette["statut"]] if dette else "—"
            lignes.append(f"| {libelle} | {montant} | {statut} |")
        lignes += [""] + base.sources_citees(titres)
    lignes += partie_fonction_publique(base, titres) + partie_contenu(base)
    return "\n".join(lignes) + "\n"


def synthese(base=None, titres=None):
    if base is None:
        base = Base()
    if titres is None:
        titres = {s["id"]: s["titre"] for s in lire("tables/sources.csv")}
    annees_ = base.annees("S13", "SEC2010.TE", sources=("insee.t3215",))
    annee = annees_[-1] if annees_ else ""
    lignes = ["# Synthèse des comptes publics de la France", "",
              "La synthèse présente uniquement les **recettes et dépenses constatées** et les soldes correspondants "
              "pour des exercices clos. Les comptes provisoires et semi-définitifs portent sur des années terminées. "
              "Les organismes qui les publient peuvent encore les réviser.", "",
              "Les [prévisions budgétaires](archives/PREVISIONS.md) sont conservées dans les archives. "
              "La [dette, le PIB, les effectifs et l'inventaire de la base](annexes/INDICATEURS.md) figurent en annexe.", "",
              "Les montants sont arrondis à l'affichage. Le signe « − » indique un déficit dans la colonne du solde. "
              "Un tiret « — » indique une donnée indisponible.", ""]
    if annee:
        lignes += partie_essentiel(base, annee) + base.sources_citees(titres) + partie_histoire(base, titres)
        lignes += partie_sous_secteurs(base, annee, titres)
        lignes += partie_ventilation(
            base, annee, f"Dépenses par nature en {annee}",
            "Les dépenses de l'ensemble des administrations publiques selon leur nature.", NATURES, "SEC2010.TE", "S13",
            "insee.t3201", titres)
        lignes += partie_fonctions(base, titres)
        lignes += partie_ventilation(
            base, annee, f"Recettes par nature en {annee}",
            "Les recettes de l'ensemble des administrations publiques.", RECETTES, "SEC2010.TR", "S13", "insee.t3201",
            titres)
        lignes += partie_prelevements(base, annee, titres)
    lignes += partie_budget_etat(base, titres) + partie_secu(base, titres) + partie_collectivites(base, titres)
    lignes += ["## Retrouver un montant", "",
               "Le script `outils/synthetiser.py` retient la dernière version admissible de chaque série publiée. "
               "Les [tables des sources](base/tables/chiffres/) indiquent où relire chaque chiffre dans sa copie "
               "archivée. Les pourcentages du total et les écarts sont calculés avant arrondi."]
    return "\n".join(lignes).rstrip("\n") + "\n"


if __name__ == "__main__":
    base = Base()
    titres = {s["id"]: s["titre"] for s in lire("tables/sources.csv")}
    for chemin, rediger in ((SYNTHESE, synthese), (PREVISIONS, archive_previsions), (INDICATEURS, indicateurs)):
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(rediger(base, titres), encoding="utf-8")
        print(f"écrit : {chemin.relative_to(RACINE)}")
