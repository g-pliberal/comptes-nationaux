"""Fonctions partagées par les outils de la base : chemins, lecture et écriture des tables, empreintes."""

import bisect
import bz2
import concurrent.futures
import contextlib
import csv
import datetime
import hashlib
import html
import io
import itertools
import json
import math
import os
import pathlib
import re
import sqlite3
import struct
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
import zlib
from html.parser import HTMLParser

RACINE = pathlib.Path(__file__).resolve().parent.parent
BASE = RACINE / "base"
PAQUET = BASE / "datapackage.json"
SCHEMA_CHIFFRES = "schemas/chiffres.json"

# Le dépôt GitHub de la base, où ses « Releases » publient la base construite.
DEPOT = "g-pliberal/comptes-nationaux"

# Certains serveurs (dont celui de l'OCDE) refusent l'agent par défaut de Python.
AGENT = f"comptes-nationaux (+https://github.com/{DEPOT})"

# Composantes de l'identifiant d'un chiffre, dans l'ordre. Une composante vide s'écrit « - ».
COMPOSANTES_ID = ["source_id", "zone", "perimetre_id", "concept_id", "fonction_id", "traitements",
                  "unite_id", "periode", "version"]


# Une copie trop grosse pour tenir dans un seul fichier du dépôt (GitHub refuse les fichiers de plus de 100 Mo) est
# archivée en morceaux de TAILLE_MORCEAU octets au plus, nommés d'après son chemin : « .partie01 », « .partie02 »… ; on
# la lit en les recollant, et son empreinte est celle du contenu recollé.
TAILLE_MORCEAU = 45 << 20


def morceaux(chemin):
    """Les morceaux d'une copie découpée, dans l'ordre ; aucun pour une copie d'un seul tenant."""
    chemin = pathlib.Path(chemin)
    if not chemin.parent.is_dir():
        return []
    motif = re.compile(re.escape(chemin.name) + r"\.partie[0-9]{2}")
    return sorted(p for p in chemin.parent.iterdir() if motif.fullmatch(p.name))


# Une copie trop grosse pour le dépôt lui-même (les balances comptables des communes) est rangée dans la « Release »
# ARCHIVES du dépôt GitHub : son chemin, « releases/archives/<nom> », est celui de son fichier joint à cette Release, et
# la table des fichiers garde, comme pour toute copie, son adresse d'origine, son empreinte et sa taille. On la lit dans
# base/releases/, où elle est téléchargée de la Release à sa première lecture, puis gardée (le dépôt l'ignore). Le
# contrôle de la base vérifie que la copie téléchargée a bien l'empreinte inscrite.
ARCHIVES = "archives"
RELEASES = "releases"


def adresse_release(chemin):
    """L'adresse de téléchargement d'une copie rangée dans une Release, ou None pour une copie du dépôt."""
    parties = pathlib.PurePosixPath(chemin).parts
    if len(parties) != 3 or parties[0] != RELEASES:
        return None
    return f"https://github.com/{os.environ.get('GITHUB_REPOSITORY') or DEPOT}/releases/download/{parties[1]}/{parties[2]}"


def rapatrier(chemin):
    """Télécharge de sa Release, si elle n'est pas déjà là, une copie rangée dans une Release ; rien pour une autre.
    Faux si la Release ne l'a pas (encore)."""
    chemin = pathlib.Path(chemin)
    try:
        relatif = chemin.resolve().relative_to(BASE)
    except ValueError:
        return True
    adresse = adresse_release(relatif.as_posix())
    if adresse is None or chemin.exists():
        return True
    import urllib.error
    import urllib.request
    chemin.parent.mkdir(parents=True, exist_ok=True)
    # Un nom provisoire propre au processus : des contrôles menés en parallèle peuvent rapatrier la même copie.
    provisoire = chemin.with_name(f"{chemin.name}.{os.getpid()}.telechargement")
    for essai in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(adresse, headers={"User-Agent": AGENT}),
                                        timeout=300) as reponse, provisoire.open("wb") as f:
                while bloc := reponse.read(1 << 20):
                    f.write(bloc)
            provisoire.replace(chemin)
            return True
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return False
            if essai == 5:
                raise
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            if essai == 5:
                raise
    return False


def copie_presente(chemin):
    """Vrai si la copie est archivée, d'un seul tenant ou en morceaux, dans le dépôt ou dans une Release."""
    return rapatrier(chemin) and (pathlib.Path(chemin).exists() or bool(morceaux(chemin)))


class _Recollee(io.RawIOBase):
    """Les morceaux d'une copie découpée, lus comme un seul fichier, où l'on peut se déplacer comme dans un fichier
    (zipfile lit le répertoire d'une archive à sa fin)."""

    def __init__(self, parties):
        super().__init__()
        self._fichiers = [p.open("rb") for p in parties]
        self._tailles = [p.stat().st_size for p in parties]
        self._debuts = list(itertools.accumulate([0] + self._tailles[:-1]))
        self._taille, self._position = sum(self._tailles), 0

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self._position

    def seek(self, decalage, origine=io.SEEK_SET):
        depart = {io.SEEK_SET: 0, io.SEEK_CUR: self._position, io.SEEK_END: self._taille}[origine]
        self._position = max(0, depart + decalage)
        return self._position

    def readinto(self, tampon):
        if self._position >= self._taille:
            return 0
        k = bisect.bisect_right(self._debuts, self._position) - 1
        self._fichiers[k].seek(self._position - self._debuts[k])
        reste = self._debuts[k] + self._tailles[k] - self._position
        n = self._fichiers[k].readinto(memoryview(tampon)[:min(len(tampon), reste)])
        self._position += n
        return n

    def close(self):
        for f in self._fichiers:
            f.close()
        super().close()


def ouvrir_copie(chemin):
    """Une copie archivée, ouverte en lecture binaire telle que reçue : décompressée si elle a été archivée compressée
    (« .bz2 »), recollée si elle l'a été en morceaux, téléchargée de sa Release si elle y est rangée."""
    chemin = pathlib.Path(chemin)
    rapatrier(chemin)
    if chemin.suffix == ".bz2":
        return bz2.open(chemin, "rb")
    if not chemin.exists() and (parties := morceaux(chemin)):
        return io.BufferedReader(_Recollee(parties), buffer_size=1 << 20)
    return chemin.open("rb")


def empreinte_et_taille(chemin):
    """Empreinte SHA-256 et taille en octets du contenu reçu, décompressé pour une copie compressée, recollé pour une
    copie découpée."""
    h, n = hashlib.sha256(), 0
    with ouvrir_copie(chemin) as f:
        while bloc := f.read(1 << 20):
            h.update(bloc)
            n += len(bloc)
    return h.hexdigest(), n


def empreinte_schema(chemin):
    """Empreinte des définitions SQL, y compris les vues et index, indépendamment de l'ordre de création
    et des statistiques que SQLite calcule avec ANALYZE."""
    with contextlib.closing(sqlite3.connect(chemin.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        definitions = db.execute("""
            SELECT type, name, sql FROM sqlite_master
            WHERE sql IS NOT NULL AND name NOT GLOB 'sqlite_*'
            ORDER BY type, name""").fetchall()
    return hashlib.sha256(json.dumps(definitions, ensure_ascii=False).encode("utf-8")).hexdigest()


def empreinte(chemin):
    return empreinte_et_taille(chemin)[0]


def lire_export_ofgl(chemin):
    """Les lignes d'un export csv d'un portail Opendatasoft, data.ofgl.fr, data.economie.gouv.fr ou data.drees
    (point-virgule, marque d'ordre des octets en tête) : (en-tête, lignes). Une pièce jointe d'un jeu de
    data.economie.gouv.fr peut être encodée en Windows-1252 : un fichier qui n'est pas de l'UTF-8 se lit ainsi."""
    with ouvrir_copie(chemin) as f:
        contenu = f.read()
    try:
        texte = contenu.decode("utf-8-sig")
    except UnicodeDecodeError:
        texte = contenu.decode("cp1252")
    lecteur = csv.reader(io.StringIO(texte, newline=""), delimiter=";")
    entete = next(lecteur, [])
    return entete, list(lecteur)


def en_parallele(fonction, appels, poids=None):
    """Les résultats de fonction(*a) pour chaque a de `appels`, dans leur ordre, calculés par autant de processus que la
    machine a de processeurs (ou que le dit la variable d'environnement PROCESSUS) ; `poids` donne un nombre par appel,
    et les plus lourds partent d'abord. Avec un seul processus, ou pour un seul appel, tout se calcule ici. La fonction
    et ses arguments passent d'un processus à l'autre : la fonction est définie au niveau d'un module, et rend son
    résultat plutôt que d'arrêter le programme."""
    appels = [tuple(a) for a in appels]
    processus = min(int(os.environ.get("PROCESSUS") or os.cpu_count() or 1), len(appels))
    if processus < 2:
        return [fonction(*a) for a in appels]
    ordre = sorted(range(len(appels)), key=lambda k: -(poids[k] if poids else 0))
    resultats = [None] * len(appels)
    with concurrent.futures.ProcessPoolExecutor(processus) as bassin:
        taches = {bassin.submit(fonction, *appels[k]): k for k in ordre}
        for tache in concurrent.futures.as_completed(taches):
            resultats[taches[tache]] = tache.result()
    return resultats


def maintenant():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def aujourdhui():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def identifiant(ligne):
    return ":".join(ligne.get(c) or "-" for c in COMPOSANTES_ID)


def paquet():
    """Le paquet de données : liste des tables, avec le schéma de chacune."""
    description = json.loads(PAQUET.read_text(encoding="utf-8"))
    for ressource in description["resources"]:
        ressource["schema_chemin"] = ressource["schema"]
        ressource["schema"] = json.loads((BASE / ressource["schema"]).read_text(encoding="utf-8"))
    return description


def champs(nom):
    return [c["name"] for c in ressource(nom)["schema"]["fields"]]


def ressources_chiffres():
    """Les tables de chiffres : une par source, toutes au même schéma."""
    return [r for r in paquet()["resources"] if r["schema_chemin"] == SCHEMA_CHIFFRES]


def champs_chiffres():
    return [c["name"] for c in json.loads((BASE / SCHEMA_CHIFFRES).read_text(encoding="utf-8"))["fields"]]


def table_des_chiffres(source_id):
    """Chemin de la table des chiffres d'une source (« insee.t3201 » → tables/chiffres/insee/t3201.csv),
    déclarée dans le paquet de données à sa première écriture."""
    producteur, nom = source_id.split(".", 1)
    chemin = f"tables/chiffres/{producteur}/{nom}.csv"
    description = json.loads(PAQUET.read_text(encoding="utf-8"))
    if not any(r["path"] == chemin for r in description["resources"]):
        description["resources"].append({"name": f"chiffres-{producteur}-{nom}", "path": chemin, "schema": SCHEMA_CHIFFRES})
        ecrire_paquet(description)
    return chemin


def ecrire_paquet(description):
    """Réécrit datapackage.json, une table par ligne : les tables de référence, celles des chiffres par ordre
    alphabétique, puis le journal des corrections."""
    def rang(element):
        i, r = element
        if r["schema"] == SCHEMA_CHIFFRES:
            return 1, r["name"]
        return (2 if r["name"] == "corrections" else 0), f"{i:04d}"
    ressources = [r for _, r in sorted(enumerate(description["resources"]), key=rang)]
    entete = json.dumps({k: v for k, v in description.items() if k != "resources"}, ensure_ascii=False, indent=2)
    texte = (entete[:-2] + ',\n  "resources": [\n' + ",\n".join("    " + json.dumps(r, ensure_ascii=False) for r in ressources)
             + "\n  ]\n}\n")
    PAQUET.write_text(texte, encoding="utf-8")


def ressource(nom):
    return next(r for r in paquet()["resources"] if r["name"] == nom)


def lire(chemin):
    chemin = BASE / chemin if not pathlib.Path(chemin).is_absolute() else pathlib.Path(chemin)
    if not chemin.exists():
        return []
    with chemin.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ecrire(chemin, champs, lignes, cle="id"):
    """Écrit une table triée par sa clé, pour que les différences d'une version à l'autre restent lisibles ; la clé est
    le nom d'un champ, ou la fonction qui la donne pour une ligne."""
    chemin = BASE / chemin
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", newline="", encoding="utf-8") as f:
        ecrivain = csv.DictWriter(f, fieldnames=champs, lineterminator="\n")
        ecrivain.writeheader()
        ecrivain.writerows(sorted(lignes, key=cle if callable(cle) else lambda l: l[cle]))


def lire_jsonstat(chemin):
    """Renvoie (dimensions, {tuple de codes: (valeur, drapeau)}, date de mise à jour) d'un fichier JSON-stat 2.0."""
    jeu = json.loads(pathlib.Path(chemin).read_text(encoding="utf-8"))
    dims, tailles = jeu["id"], jeu["size"]
    codes = {d: {pos: code for code, pos in jeu["dimension"][d]["category"]["index"].items()} for d in dims}
    drapeaux = jeu.get("status", {})
    valeurs = {}
    for position, valeur in jeu["value"].items():
        n, cle = int(position), []
        for d, taille in zip(reversed(dims), reversed(tailles)):
            cle.append(codes[d][n % taille])
            n //= taille
        valeurs[tuple(reversed(cle))] = (valeur, drapeaux.get(position, ""))
    return dims, valeurs, jeu.get("updated", "")


# --- Fichiers Excel (xlsx), lus sans bibliothèque extérieure ---------------------------------------

_XLSX = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
         "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
         "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
         "dcterms": "http://purl.org/dc/terms/"}


def _textes(element):
    return "".join(t.text or "" for t in element.iter(f"{{{_XLSX['m']}}}t"))


def lire_xlsx(chemin, feuille=None):
    """Renvoie (nom de la feuille, {référence de cellule: valeur}) pour une feuille d'un classeur xlsx.

    Les valeurs sont celles enregistrées dans le fichier : nombres en float, textes en str."""
    with zipfile.ZipFile(chemin) as classeur:
        partagees = []
        if "xl/sharedStrings.xml" in classeur.namelist():
            partagees = [_textes(si) for si in ET.fromstring(classeur.read("xl/sharedStrings.xml"))
                         .findall("m:si", _XLSX)]
        cibles = {lien.get("Id"): lien.get("Target")
                  for lien in ET.fromstring(classeur.read("xl/_rels/workbook.xml.rels"))}
        feuilles = {f.get("name"): cibles[f.get(f"{{{_XLSX['r']}}}id")]
                    for f in ET.fromstring(classeur.read("xl/workbook.xml")).find("m:sheets", _XLSX)}
        nom = feuille or next(iter(feuilles))
        cible = feuilles[nom]
        xml_feuille = classeur.read(cible.lstrip("/") if cible.startswith("/") else f"xl/{cible}")
    cellules = {}
    for c in ET.fromstring(xml_feuille).iter(f"{{{_XLSX['m']}}}c"):
        type_, v = c.get("t"), c.find("m:v", _XLSX)
        if type_ == "inlineStr":
            cellules[c.get("r")] = _textes(c)
        elif v is None or v.text is None:
            continue
        elif type_ == "s":
            cellules[c.get("r")] = partagees[int(v.text)]
        elif type_ in ("str", "e", "b"):
            cellules[c.get("r")] = v.text
        else:
            cellules[c.get("r")] = float(v.text)
    return nom, cellules


def lire_xlsx_dans_zip(chemin, membre, feuille=None):
    """lire_xlsx d'un classeur que porte une archive zip archivée, désigné par son chemin dans l'archive."""
    with zipfile.ZipFile(ouvrir_copie(chemin)) as archive:
        return lire_xlsx(io.BytesIO(archive.read(membre)), feuille)


def feuilles_xlsx(chemin):
    with zipfile.ZipFile(chemin) as classeur:
        return [f.get("name") for f in ET.fromstring(classeur.read("xl/workbook.xml")).find("m:sheets", _XLSX)]


# Lecture en flux d'une feuille trop grande pour lire_xlsx (des dizaines de millions de cellules) : les lignes une à une,
# sans construire l'arbre XML. La valeur d'une cellule qui n'a qu'elle (« <v>…</v> », le cas de presque toutes) se lit
# d'emblée ; celle d'une autre (texte en ligne, formule) dans son contenu. Un texte peut y échapper un caractère sous la
# forme « _x0030_ » (ici « 0 »).
_CELLULE = re.compile(rb'<c r="([A-Z]+)[0-9]+"([^>]*?)(?:/>|><v>([^<]*)</v></c>|>(.*?)</c>)', re.S)
_VALEUR = re.compile(rb"<v>([^<]*)</v>")
_TEXTE = re.compile(rb"<t[^>]*>([^<]*)</t>")
_TYPE = re.compile(rb' t="([a-zA-Z]+)"')
_ECHAPPEMENT = re.compile(r"_x([0-9A-Fa-f]{4})_")


def texte_xlsx(texte):
    """Un texte d'une cellule, ses caractères échappés (« _x0030_ ») rétablis."""
    return _ECHAPPEMENT.sub(lambda m: chr(int(m.group(1), 16)), texte)


def lignes_xlsx(classeur, feuille):
    """Les lignes d'une feuille d'un classeur xlsx ouvert (zipfile.ZipFile), lues en flux : pour chacune, {colonne:
    texte} ; un nombre reste écrit comme dans le fichier, une cellule vide est absente."""
    cibles = {lien.get("Id"): lien.get("Target")
              for lien in ET.fromstring(classeur.read("xl/_rels/workbook.xml.rels"))}
    feuilles = {f.get("name"): cibles[f.get(f"{{{_XLSX['r']}}}id")]
                for f in ET.fromstring(classeur.read("xl/workbook.xml")).find("m:sheets", _XLSX)}
    cible = feuilles[feuille]
    partagees = []
    if "xl/sharedStrings.xml" in classeur.namelist():
        partagees = [texte_xlsx(_textes(si)) for si in ET.fromstring(classeur.read("xl/sharedStrings.xml"))
                     .findall("m:si", _XLSX)]
    reste = b""
    with classeur.open(cible.lstrip("/") if cible.startswith("/") else f"xl/{cible}") as flux:
        while bloc := flux.read(1 << 24):
            reste += bloc
            fin = reste.rfind(b"</row>")
            if fin < 0:
                continue
            complet, reste = reste[:fin + 6], reste[fin + 6:]
            for rangee in complet.split(b"</row>")[:-1]:
                debut = rangee.find(b"<row")
                if debut < 0:
                    continue
                valeurs = {}
                for colonne, attributs, valeur, contenu in _CELLULE.findall(rangee, debut):
                    type_ = _TYPE.search(attributs) if b" t=" in attributs else None
                    type_ = type_.group(1) if type_ else b"n"
                    if type_ == b"inlineStr":
                        valeurs[colonne.decode()] = texte_xlsx(html.unescape(
                            "".join(t.decode() for t in _TEXTE.findall(contenu))))
                        continue
                    if not valeur:
                        v = _VALEUR.search(contenu) if contenu else None
                        if v is None or not v.group(1):
                            continue
                        valeur = v.group(1)
                    texte = valeur.decode()
                    valeurs[colonne.decode()] = (partagees[int(texte)] if type_ == b"s" else
                                                 texte_xlsx(html.unescape(texte)) if type_ == b"str" else texte)
                yield valeurs


def date_zip(contenu):
    """Date de modification la plus récente des fichiers que porte une archive zip, telle que l'y a inscrite son
    producteur."""
    with zipfile.ZipFile(io.BytesIO(contenu)) as archive:
        dates = [i.date_time for i in archive.infolist() if not i.is_dir()]
    return "%04d-%02d-%02dT%02d:%02d:%02d" % max(dates) if dates else ""


def date_xlsx(chemin):
    """Date de dernière modification inscrite par le producteur dans les propriétés du classeur, à défaut
    date de création (les classeurs générés par programme n'ont souvent que celle-ci) ; vide pour un classeur sans
    propriétés."""
    with zipfile.ZipFile(chemin) as classeur:
        if "docProps/core.xml" not in classeur.namelist():
            return ""
        proprietes = ET.fromstring(classeur.read("docProps/core.xml"))
    for propriete in ("dcterms:modified", "dcterms:created"):
        date = proprietes.find(propriete, _XLSX)
        if date is not None and date.text:
            return date.text
    return ""


# --- Classeurs Excel 97-2003 (xls), lus sans bibliothèque extérieure ----------------------------------------------
#
# Un classeur xls est un « fichier composé » (Compound File Binary Format) : un petit système de fichiers découpé en
# secteurs, dont un flux, « Workbook », porte le classeur au format BIFF8, une suite d'enregistrements (type, longueur,
# données). Seuls les enregistrements qui donnent la valeur d'une cellule sont lus : nombres (NUMBER, RK, MULRK),
# textes (LABELSST, LABEL, RSTRING), résultats de formules (FORMULA, avec STRING pour un texte) et booléens ou erreurs
# (BOOLERR). Un texte BIFF8 est en UTF-16 ou « compressé » (un octet par caractère, le premier octet de son UTF-16) ;
# un enregistrement CONTINUE prolonge un enregistrement trop long, la table des textes partagés (SST) en particulier,
# et y recommence un texte coupé par l'octet de ses options.

_FIN_DE_CHAINE, _SECTEUR_LIBRE = 0xFFFFFFFE, 0xFFFFFFFF


def _flux_cfb(donnees, nom):
    """Le contenu d'un flux d'un fichier composé, désigné par son nom (« Workbook »)."""
    if donnees[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        raise ValueError("pas un fichier composé (xls)")
    taille = 1 << int.from_bytes(donnees[0x1E:0x20], "little")
    petite = 1 << int.from_bytes(donnees[0x20:0x22], "little")
    (n_fat, premier_repertoire, _, seuil, premier_minifat, _, premier_difat,
     n_difat) = struct.unpack_from("<IIIIIIII", donnees, 0x2C)
    secteur = lambda s: donnees[512 + s * taille:512 + (s + 1) * taille]
    difat = list(struct.unpack_from("<109I", donnees, 0x4C))
    s = premier_difat
    for _ in range(n_difat):
        bloc = struct.unpack(f"<{taille // 4}I", secteur(s))
        difat += bloc[:-1]
        s = bloc[-1]
    fat = []
    for s in difat[:n_fat]:
        fat += struct.unpack(f"<{taille // 4}I", secteur(s))

    def chaine(depart, table, lire_secteur):
        morceaux, s, vus = [], depart, set()
        while s not in (_FIN_DE_CHAINE, _SECTEUR_LIBRE) and s < len(table) and s not in vus:
            vus.add(s)
            morceaux.append(lire_secteur(s))
            s = table[s]
        return b"".join(morceaux)

    repertoire = chaine(premier_repertoire, fat, secteur)
    entrees = []
    for k in range(0, len(repertoire) - 127, 128):
        e = repertoire[k:k + 128]
        longueur = int.from_bytes(e[0x40:0x42], "little")
        entrees.append((e[:max(longueur - 2, 0)].decode("utf-16-le"), e[0x42], int.from_bytes(e[0x74:0x78], "little"),
                        int.from_bytes(e[0x78:0x7C], "little")))
    racine = next(e for e in entrees if e[1] == 5)
    for e_nom, type_, depart, octets in entrees:
        if type_ != 2 or e_nom.lower() != nom.lower():
            continue
        if octets >= seuil:
            return chaine(depart, fat, secteur)[:octets]
        flux_petits = chaine(racine[2], fat, secteur)
        minifat = struct.unpack(f"<{len(m) // 4}I", m) if (m := chaine(premier_minifat, fat, secteur)) else ()
        return chaine(depart, minifat, lambda s: flux_petits[s * petite:(s + 1) * petite])[:octets]
    raise KeyError(nom)


def _enregistrements_biff(flux, debut=0):
    """(type, données) des enregistrements BIFF à partir d'une position du flux, jusqu'à la fin de la feuille (EOF)."""
    i = debut
    while i + 4 <= len(flux):
        type_, longueur = struct.unpack_from("<HH", flux, i)
        yield type_, flux[i + 4:i + 4 + longueur]
        i += 4 + longueur
        if type_ == 0x000A:  # EOF
            return


def _texte_biff(octets, i, nombre, options):
    """(texte, position après lui) de `nombre` caractères, en UTF-16 si le bit 0 des options est mis, compressés sinon."""
    if options & 1:
        return octets[i:i + 2 * nombre].decode("utf-16-le"), i + 2 * nombre
    return octets[i:i + nombre].decode("latin-1"), i + nombre


def _chaine_biff(octets, i=0, octet_longueur=False):
    """(texte, position après lui) d'une chaîne BIFF8 simple (LABEL, STRING, nom de feuille), sans mise en forme."""
    if octet_longueur:
        nombre, i = octets[i], i + 1
    else:
        nombre, i = int.from_bytes(octets[i:i + 2], "little"), i + 2
    options, i = octets[i], i + 1
    if options & 0x08:
        i += 2
    if options & 0x04:
        i += 4
    return _texte_biff(octets, i, nombre, options)


def _textes_partages(morceaux):
    """Les textes de la table SST, dont le contenu est réparti entre l'enregistrement SST (sans ses 8 premiers octets)
    et ses enregistrements CONTINUE : `morceaux`, la liste de leurs données. Un texte coupé reprend, au début du morceau
    suivant, par un octet qui dit si la suite est en UTF-16."""
    textes, k, i = [], 0, 8
    total = int.from_bytes(morceaux[0][4:8], "little")

    def avancer(n):  # passe n octets, d'un morceau au suivant s'il le faut (mise en forme et extensions)
        nonlocal k, i
        while n > 0:
            reste = len(morceaux[k]) - i
            if n < reste:
                i += n
                return
            n -= reste
            k, i = k + 1, 0

    def lire_octets(n):
        nonlocal k, i
        if i >= len(morceaux[k]):
            k, i = k + 1, 0
        valeur = morceaux[k][i:i + n]
        i += n
        return valeur

    while len(textes) < total:
        nombre = int.from_bytes(lire_octets(2), "little")
        options = lire_octets(1)[0]
        n_formes = int.from_bytes(lire_octets(2), "little") if options & 0x08 else 0
        n_extension = int.from_bytes(lire_octets(4), "little") if options & 0x04 else 0
        parties, restants = [], nombre
        while True:
            if i >= len(morceaux[k]):
                k, i = k + 1, 0
                options = (options & ~1) | (morceaux[k][0] & 1)
                i = 1
            largeur = 2 if options & 1 else 1
            dispo = min(restants, (len(morceaux[k]) - i) // largeur)
            texte, i = _texte_biff(morceaux[k], i, dispo, options)
            parties.append(texte)
            restants -= dispo
            if restants == 0:
                break
        textes.append("".join(parties))
        avancer(4 * n_formes + n_extension)
    return textes


def _valeur_rk(rk):
    if rk & 2:
        valeur = float(rk >> 2 if rk < 1 << 31 else (rk >> 2) - (1 << 30))
    else:
        valeur = struct.unpack("<d", b"\0\0\0\0" + struct.pack("<I", rk & 0xFFFFFFFC))[0]
    return valeur / 100 if rk & 1 else valeur


def reference(ligne, colonne):
    """(0, 0) → « A1 » : la référence d'une cellule désignée par ses rangs, comptés depuis 0."""
    lettres, n = "", colonne + 1
    while n:
        n, r = divmod(n - 1, 26)
        lettres = chr(65 + r) + lettres
    return f"{lettres}{ligne + 1}"


def date_xls(chemin):
    """Date du dernier enregistrement inscrite par le producteur dans les propriétés du classeur xls (flux
    « SummaryInformation », propriété 13), à défaut date de création (propriété 12) ; vide pour un classeur sans
    propriétés."""
    with ouvrir_copie(chemin) as f:
        try:
            flux = _flux_cfb(f.read(), "\x05SummaryInformation")
        except KeyError:
            return ""
    section = int.from_bytes(flux[44:48], "little")  # la première section, après l'en-tête et son identifiant
    dates = {}
    for k in range(int.from_bytes(flux[section + 4:section + 8], "little")):
        propriete, position = struct.unpack_from("<II", flux, section + 8 + 8 * k)
        if int.from_bytes(flux[section + position:section + position + 4], "little") == 0x40:  # VT_FILETIME
            centaines_ns = int.from_bytes(flux[section + position + 4:section + position + 12], "little")
            if centaines_ns:
                dates[propriete] = datetime.datetime(1601, 1, 1) + datetime.timedelta(microseconds=centaines_ns // 10)
    date = dates.get(13) or dates.get(12)
    return date.strftime("%Y-%m-%dT%H:%M:%S") if date else ""


def feuilles_xls(chemin):
    """{nom de la feuille: position de son début dans le flux} d'un classeur xls."""
    with ouvrir_copie(chemin) as f:
        flux = _flux_cfb(f.read(), "Workbook")
    feuilles = {}
    for type_, d in _enregistrements_biff(flux):
        if type_ == 0x0085:  # BOUNDSHEET
            feuilles[_chaine_biff(d, 6, octet_longueur=True)[0]] = int.from_bytes(d[:4], "little")
    return feuilles


def lire_xls(chemin, feuille=None):
    """Renvoie (nom de la feuille, {référence de cellule: valeur}) pour une feuille d'un classeur xls (BIFF8), comme
    lire_xlsx : nombres en float, textes en str ; un booléen ou une erreur reste son code, en texte."""
    with ouvrir_copie(chemin) as f:
        flux = _flux_cfb(f.read(), "Workbook")
    feuilles, sst, morceaux_sst = {}, [], None
    for type_, d in _enregistrements_biff(flux):
        if type_ == 0x0085:
            feuilles[_chaine_biff(d, 6, octet_longueur=True)[0]] = int.from_bytes(d[:4], "little")
        elif type_ == 0x00FC:  # SST
            morceaux_sst = [d]
        elif type_ == 0x003C and morceaux_sst is not None:  # CONTINUE de la SST
            morceaux_sst.append(d)
        elif morceaux_sst is not None:
            sst, morceaux_sst = _textes_partages(morceaux_sst), None
    if morceaux_sst is not None:
        sst = _textes_partages(morceaux_sst)
    nom = feuille or next(iter(feuilles))
    cellules, formule = {}, None
    for type_, d in _enregistrements_biff(flux, feuilles[nom]):
        if type_ in (0x0203, 0x027E, 0x00FD, 0x0204, 0x00D6, 0x0006, 0x0205):
            ligne, colonne = struct.unpack_from("<HH", d)
            ref = reference(ligne, colonne)
        if type_ == 0x0203:  # NUMBER
            cellules[ref] = struct.unpack_from("<d", d, 6)[0]
        elif type_ == 0x027E:  # RK
            cellules[ref] = _valeur_rk(int.from_bytes(d[6:10], "little"))
        elif type_ == 0x00BD:  # MULRK
            ligne, premiere = struct.unpack_from("<HH", d)
            for n in range((len(d) - 6) // 6):
                cellules[reference(ligne, premiere + n)] = _valeur_rk(int.from_bytes(d[6 + 6 * n:10 + 6 * n], "little"))
        elif type_ == 0x00FD:  # LABELSST
            cellules[ref] = sst[int.from_bytes(d[6:10], "little")]
        elif type_ in (0x0204, 0x00D6):  # LABEL, RSTRING
            cellules[ref] = _chaine_biff(d, 6)[0]
        elif type_ == 0x0205:  # BOOLERR
            cellules[ref] = str(d[6])
        elif type_ == 0x0006:  # FORMULA : un nombre, sauf si ses deux derniers octets de résultat valent 0xFFFF
            resultat = d[6:14]
            if resultat[6:8] != b"\xff\xff":
                cellules[ref] = struct.unpack("<d", resultat)[0]
            elif resultat[0] == 0:
                formule = ref  # le texte suit, dans l'enregistrement STRING
            elif resultat[0] in (1, 2):
                cellules[ref] = str(resultat[2])
        elif type_ == 0x0207 and formule:  # STRING
            cellules[formule], formule = _chaine_biff(d)[0], None
    return nom, cellules


# --- Classeurs OpenDocument (ods), lus sans bibliothèque extérieure -------------------------------------

_ODS = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0", "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
        "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0", "meta": "urn:oasis:names:tc:opendocument:xmlns:meta:1.0",
        "dc": "http://purl.org/dc/elements/1.1/"}


def lire_ods(chemin):
    """Les feuilles d'un classeur ods : {nom de la feuille: [ligne, …]}, chaque ligne étant la liste des textes de ses
    cellules, de gauche à droite (une cellule répétée l'est autant de fois, sans les cellules vides qui finissent la
    ligne) ; les lignes vides qui finissent une feuille ne sont pas rendues."""
    t = "{%s}" % _ODS["table"]
    with zipfile.ZipFile(ouvrir_copie(chemin)) as classeur:
        racine = ET.fromstring(classeur.read("content.xml"))
    feuilles = {}
    for feuille in racine.iter(t + "table"):
        lignes, vides = [], 0  # vides : lignes vides en attente, rendues seulement si une ligne pleine les suit
        for rangee in feuille.iter(t + "table-row"):
            cellules, attente = [], 0  # attente : cellules vides en attente, de même
            for cellule in rangee:
                if cellule.tag not in (t + "table-cell", t + "covered-table-cell"):
                    continue
                texte = "\n".join("".join(p.itertext()) for p in cellule.findall("text:p", _ODS))
                repetee = int(cellule.get(t + "number-columns-repeated", "1"))
                if texte:
                    cellules += [""] * attente + [texte] * repetee
                    attente = 0
                else:
                    attente += repetee
            repetee = int(rangee.get(t + "number-rows-repeated", "1"))
            if cellules:
                lignes += [[]] * vides + [cellules] * repetee
                vides = 0
            else:
                vides += repetee
        feuilles[feuille.get(t + "name")] = lignes
    return feuilles


def date_ods(chemin):
    """Date de dernière modification inscrite dans les propriétés d'un classeur ods, à défaut date de création."""
    with zipfile.ZipFile(ouvrir_copie(chemin)) as classeur:
        proprietes = ET.fromstring(classeur.read("meta.xml"))
    for propriete in ("office:meta/dc:date", "office:meta/meta:creation-date"):
        date = proprietes.find(propriete, _ODS)
        if date is not None and date.text:
            return date.text
    return ""


def position(reference):
    """« BQ7 » → (7, « BQ »)."""
    lettres, chiffres = re.fullmatch(r"([A-Z]+)([0-9]+)", reference).groups()
    return int(chiffres), lettres


def nombre(valeur):
    """Texte d'un nombre lu dans un fichier, débarrassé des artefacts de la virgule flottante, et ses décimales."""
    texte = repr(round(float(valeur), 9))
    texte = texte[:-2] if texte.endswith(".0") else texte
    return texte, len(texte.split(".")[1]) if "." in texte else 0


# --- Pages HTML (textes de loi publiés par le Sénat) et séries SDMX de l'Insee ---------------------------

_SANS_FIN = {"br", "img", "hr", "col", "input", "meta", "link", "wbr"}
_BLOCS = {"p", "br", "div", "td", "th", "tr", "li", "h1", "h2", "h3", "h4", "h5", "h6"}  # séparent les mots


def _graisse(balise, attributs):
    """True si la balise met son texte en gras, False si elle l'annule, None si elle hérite de son parent."""
    poids = re.search(r"font-weight:(\w+)", re.sub(r"\s+", "", (attributs.get("style") or "").lower()))
    if poids:
        return poids.group(1) in ("bold", "bolder", "600", "700", "800", "900")
    return True if balise in ("b", "strong", "th") else None


class _Tableaux(HTMLParser):
    """Les tableaux d'une page, numérotés dans l'ordre où ils s'ouvrent ; un tableau imbriqué a son propre numéro.
    Chaque cellule garde ses paragraphes, sa hauteur (rowspan), sa largeur (colspan), et si tout son texte est en
    gras. Chaque tableau garde aussi sa légende : le paragraphe, hors tableau, qui le précède immédiatement. Le flux
    est le texte de la page dans l'ordre de lecture, cellules comprises, où « ⟦k⟧ » marque l'ouverture du tableau k
    et « ⟦/k⟧ » sa fermeture."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tableaux, self.ouverts, self.cellule, self.balises = [], [], None, []
        self.legendes, self.libre, self.dernier_libre = [], [], ""
        self.flux, self.numeros = [], []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): v for k, v in attrs}
        if tag in _BLOCS:
            self.flux.append(" ")
        if tag == "p" and self.cellule is None:
            self.libre = []
        if tag == "table":
            self.flux.append(f" ⟦{len(self.tableaux)}⟧ ")
            self.numeros.append(len(self.tableaux))
            self.ouverts.append([])
            self.tableaux.append(self.ouverts[-1])
            self.legendes.append(self.dernier_libre)
            self.dernier_libre = ""
        elif tag == "tr" and self.ouverts:
            self.ouverts[-1].append([])
        elif tag in ("td", "th") and self.ouverts:
            self.cellule = {"paragraphes": [[]], "hauteur": int(a.get("rowspan") or 1), "largeur": int(a.get("colspan") or 1),
                            "gras": []}
            self.balises = [(tag, bool(_graisse(tag, a)))]
        elif self.cellule is not None and tag not in _SANS_FIN:
            graisse = _graisse(tag, a)
            self.balises.append((tag, self.balises[-1][1] if graisse is None else graisse))
        if tag in ("p", "br") and self.cellule is not None:
            self.cellule["paragraphes"].append([])

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cellule is not None and self.ouverts:
            if not self.ouverts[-1]:
                self.ouverts[-1].append([])
            paragraphes = [" ".join("".join(p).split()) for p in self.cellule["paragraphes"]]
            self.cellule["paragraphes"] = [p for p in paragraphes if p] if self.cellule["hauteur"] == 1 else \
                [p for i, p in enumerate(paragraphes) if p or i > 0]
            self.cellule["gras"] = bool(self.cellule["gras"]) and all(self.cellule["gras"])
            self.ouverts[-1][-1].append(self.cellule)
            self.cellule = None
        elif tag == "table" and self.ouverts:
            self.ouverts.pop()
            self.flux.append(f" ⟦/{self.numeros.pop()}⟧ ")
        elif tag == "p" and self.cellule is None:
            self.dernier_libre = " ".join("".join(self.libre).split()) or self.dernier_libre
        elif self.cellule is not None and tag not in _SANS_FIN:
            ouverte = next((k for k in range(len(self.balises) - 1, 0, -1) if self.balises[k][0] == tag), None)
            if ouverte is not None:
                del self.balises[ouverte:]
        if tag in _BLOCS:
            self.flux.append(" ")

    def handle_data(self, data):
        self.flux.append(data)
        if self.cellule is None:
            self.libre.append(data)
        else:
            self.cellule["paragraphes"][-1].append(data)
            if data.strip():
                self.cellule["gras"].append(self.balises[-1][1])


def _grille(lignes):
    """Place les cellules d'un tableau sur sa grille, fusions comprises. Une cellule fusionnée sur n lignes qui
    contient n paragraphes donne un paragraphe à chacune de ces lignes ; sinon, son texte va à sa case de départ,
    et la cellule est notée parmi les fusions : {(ligne, colonne) de départ : nombre de lignes}. Le texte d'une cellule
    fusionnée sur plusieurs colonnes va à la première. Renvoie la grille et sa mise en forme : ces fusions, les
    largeurs des cellules qui couvrent plusieurs colonnes ({(ligne, colonne) : nombre de colonnes}, pour chaque case
    qui reçoit leur texte), et l'ensemble des cases dont le texte est en gras ; lire_tableaux_html y ajoute la légende
    du tableau."""
    grille, occupees, fusions, largeurs, gras = {}, set(), {}, {}, set()
    for r, ligne in enumerate(lignes):
        c = 0
        for cellule in ligne:
            while (r, c) in occupees:
                c += 1
            h, l, paragraphes = cellule["hauteur"], cellule["largeur"], cellule["paragraphes"]
            for dr in range(h):
                for dc in range(l):
                    occupees.add((r + dr, c + dc))
            cases = range(h) if h > 1 and len(paragraphes) == h else range(1)
            if h > 1 and len(paragraphes) == h:
                for dr, texte in enumerate(paragraphes):
                    grille[(r + dr, c)] = texte
            else:
                grille[(r, c)] = " ".join(paragraphes)
                if h > 1:
                    fusions[(r, c)] = h
            if l > 1:
                largeurs.update(((r + dr, c), l) for dr in cases)
            if cellule["gras"]:
                gras.update((r + dr, c) for dr in cases)
            c += l
    largeur = max((c for _, c in occupees), default=-1) + 1
    hauteur = max((r for r, _ in occupees), default=-1) + 1
    return [[grille.get((r, c), "") for c in range(largeur)] for r in range(max(hauteur, len(lignes)))], \
        {"fusions": fusions, "largeurs": largeurs, "gras": gras}


def decoder_html(octets):
    """Le texte d'une page HTML, décodé selon le jeu de caractères qu'elle déclare, UTF-8 à défaut. Les anciennes pages
    de l'Assemblée nationale se déclarent en ISO-8859-1 : comme un navigateur, on les lit en windows-1252, qui
    l'étend (apostrophes typographiques, « œ », « € »)."""
    declare = re.search(rb"<meta[^>]+charset=[\"']?([A-Za-z0-9_-]+)", octets[:4096], re.I)
    jeu = declare.group(1).decode("ascii").lower() if declare else "utf-8"
    if jeu in ("iso-8859-1", "latin-1", "latin1"):
        try:
            return octets.decode("cp1252")
        except UnicodeDecodeError:
            return octets.decode("latin-1")
    return octets.decode(jeu)


def lire_texte_html(chemin):
    """Le contenu d'une page HTML archivée, décodé (voir decoder_html)."""
    return decoder_html(pathlib.Path(chemin).read_bytes())


def lire_page_html(chemin):
    """Tableaux d'une page HTML, chacun sous forme de grille (liste de lignes, chacune liste des textes de ses
    colonnes), la mise en forme de chaque tableau (voir _grille) et le texte de la page dans l'ordre de lecture, où
    « ⟦k⟧ » marque l'ouverture du tableau k et « ⟦/k⟧ » sa fermeture."""
    lecteur = _Tableaux()
    lecteur.feed(lire_texte_html(chemin))
    lus = [_grille(t) for t in lecteur.tableaux]
    return [g for g, _ in lus], [{**f, "legende": l} for (_, f), l in zip(lus, lecteur.legendes)], \
        " ".join("".join(lecteur.flux).split())


def lire_tableaux_html(chemin, mise_en_forme=False):
    """Tableaux d'une page HTML, chacun sous forme de grille : liste de lignes, chacune liste des textes de ses
    colonnes. Avec mise_en_forme=True, renvoie aussi la mise en forme de chaque tableau (voir _grille)."""
    grilles, formes, _ = lire_page_html(chemin)
    return (grilles, formes) if mise_en_forme else grilles


def texte_html(contenu):
    """Le texte d'une page HTML, sans balises ni entités."""
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", contenu)).split())


def nombre_texte(texte):
    """« -3 377 967 838,47 » → (« -3377967838.47 », 2) ; None si le texte n'est pas un nombre. Un appel de note,
    astérisque avant ou après le nombre ou numéro entre parenthèses après lui (« 164,0 (1) »), n'en fait pas
    partie, ni le signe + d'un nombre positif, ni le signe % d'un pourcentage (« 26,7 % » → 26,7)."""
    # Les marques de direction du texte, invisibles, que certaines pages laissent dans un nombre n'en font pas partie ;
    # un trait d'union, insécable ou non, devant un nombre en est le signe moins.
    t = re.sub(r"[\s\u00a0\u202f\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", texte)
    t = re.sub(r"^[\u2010\u2011]", "-", t.replace("−", "-").replace("–", "-")).replace(",", ".")
    t = re.sub(r"^\(?\*\)?|\(?\*\)?$|(?<=[0-9])\([0-9]\)$|(?<=[0-9])%$", "", t)
    if not re.fullmatch(r"[-+]?[0-9]+(\.[0-9]+)?", t):
        return None
    t = t.lstrip("+")
    return t, len(t.split(".")[1]) if "." in t else 0


def nombre_de_phrase(phrase):
    """Le montant qu'énonce une phrase d'un texte (« …, s'élevant à 2,2 milliards d'euros ») : son seul nombre, lu
    comme par nombre_texte, ou zéro si elle le dit nul (« …, lesquelles sont nulles ») ; None sinon. Un nombre dont
    les milliers sont séparés par des blancs (« 2 351 034 ») compte pour un."""
    if re.search(r"\bnul(?:le)?s?$", phrase):
        return None if re.search(r"[0-9]", phrase) else ("0", 0)
    nombres = re.findall(r"[0-9]{1,3}(?:[ \u00a0\u202f][0-9]{3})+(?:,[0-9]+)?|[0-9]+(?:,[0-9]+)?", phrase)
    return nombre_texte(nombres[0]) if len(nombres) == 1 else None


def montants_de_case(texte):
    """Les montants d'une case qui réunit ceux de plusieurs lignes, séparés par des blancs (« 70,6 82,6 -12,0 1,8 »),
    chacun lu comme par nombre_texte ; None si l'un d'eux n'est pas un nombre."""
    nombres = [nombre_texte(x) for x in texte.split()]
    return nombres if nombres and None not in nombres else None


MOIS = {m: i for i, m in enumerate(["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
                                     "octobre", "novembre", "décembre"], start=1)}


def date_html(texte):
    """Date qu'un texte publié par le Sénat ou par l'Assemblée nationale porte lui-même : enregistrement, transmission
    ou adoption ; à défaut, celle de la séance au procès-verbal de laquelle il est annexé, ou celle qui suit la session
    dans l'en-tête d'un texte adopté. Les pages de l'Assemblée nationale coupent parfois un nombre en morceaux
    (« le 1 9 décembre 20 19 », « SESSION ORDINAIRE DE 20 17 -20 18 ») : la date se lit sans ces blancs."""
    date = r"([0-9](?: ?[0-9])?)(?: ?er)? (" + "|".join(MOIS) + r") ([0-9](?: ?[0-9]){3})"
    for annonce in (r"(?:Enregistré à la Présidence du Sénat|transmis au Sénat|adopté (?:définitivement )?par le Sénat) le ",
                    r"considéré comme adopté par l[’']Assemblée nationale le ", r"Délibéré en séance publique, à Paris, le ",
                    r"Annexe au procès-verbal de la séance du ",
                    r"SESSION (?:ORDINAIRE|EXTRAORDINAIRE) DE [0-9](?: ?[0-9]){3} ?- ?[0-9](?: ?[0-9]){3} "):
        trouve = re.search(annonce + date, texte)
        if trouve:
            jour, mois, annee = (x.replace(" ", "") for x in trouve.groups())
            return f"{annee}-{MOIS[mois]:02d}-{int(jour):02d}"
    return ""


def lire_sdmx(chemin):
    """Série SDMX 2.1 de l'Insee (StructureSpecificData) : {idbank: (attributs de la série, {période: attributs de
    l'observation})}. Refuser une clé absente ou répétée avant qu'une valeur en écrase une autre."""
    series = {}
    for serie in ET.parse(chemin).getroot().iter():
        if serie.tag.split("}")[-1] != "Series":
            continue
        identifiant = serie.get("IDBANK", "").strip()
        if not identifiant or identifiant in series:
            raise ValueError(f"SDMX : identifiant de série absent ou répété ({identifiant})")
        observations = {}
        for obs in serie:
            if obs.tag.split("}")[-1] != "Obs":
                continue
            periode = obs.get("TIME_PERIOD", "").strip()
            if not periode or periode in observations:
                raise ValueError(f"SDMX {identifiant} : période absente ou répétée ({periode})")
            observations[periode] = dict(obs.attrib)
        series[identifiant] = (dict(serie.attrib), observations)
    return series


# --- Fichiers PDF, lus sans bibliothèque extérieure ----------------------------------------------------
#
# Le lecteur suffit aux PDF qu'écrivent les traitements de texte et les logiciels de mise en page, comme les listes
# d'organismes de l'Insee ou les rapports de la Cour des comptes : flux compressés (FlateDecode), objets rangés dans des
# flux d'objets, PDF chiffrés sans mot de passe d'ouverture (RC4), toute police munie d'une table ToUnicode, polices
# simples à l'encodage WinAnsi, MacRoman ou standard, ou que leurs « Differences » décrivent par des noms de glyphes, polices de symboles, polices composites (Identity-H) dont la
# police TrueType embarquée donne ses caractères. Il rend le texte tel que la page le dessine, morceau par morceau, à la
# position où commence chacun ; ce qu'il ne sait pas lire l'arrête, plutôt que de lui faire rendre un texte faux, et un
# signe qu'il ne sait pas lire dans une police de symboles (une puce) se lit « � ». Le texte d'une page faite d'images
# ne se lit pas.

_BLANCS_PDF = b" \t\r\n\f\x00"
_MOT_PDF = re.compile(rb"[^\s()<>\[\]{}/%]+")
_NOMBRE_PDF = re.compile(rb"[-+]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)$")
_REFERENCE_PDF = re.compile(rb"([0-9]+)\s+[0-9]+\s+R(?![^\s()<>\[\]{}/%])")
_OBJET_PDF = re.compile(rb"(?<![0-9])([0-9]+)\s+[0-9]+\s+obj\b")
_IDENTITE_PDF = (1, 0, 0, 1, 0, 0)


class _NomPdf(str):
    """Un nom PDF (« /Font »), sans sa barre oblique."""


class _OperateurPdf(bytes):
    """Un opérateur d'un flux de contenu (« BT », « Tj »…)."""


def _blancs_pdf(texte, i):
    """La position du prochain élément, après les blancs et les commentaires."""
    while i < len(texte):
        if texte[i] in _BLANCS_PDF:
            i += 1
        elif texte[i] == 0x25:  # « % » : un commentaire, jusqu'à la fin de la ligne
            while i < len(texte) and texte[i] not in b"\r\n":
                i += 1
        else:
            break
    return i


def _chaine_pdf(texte, i):
    """(octets, position qui suit) de la chaîne littérale qui commence en `i`, sur « ( » : ses parenthèses équilibrées
    en font partie, ses caractères échappés sont rétablis."""
    sortie, profondeur, i = bytearray(), 1, i + 1
    echappes = {ord("n"): b"\n", ord("r"): b"\r", ord("t"): b"\t", ord("b"): b"\b", ord("f"): b"\f"}
    while i < len(texte):
        c = texte[i]
        if c == 0x5C:  # « \ »
            suivant = texte[i + 1:i + 2]
            if suivant and suivant[0] in echappes:
                sortie += echappes[suivant[0]]
                i += 2
            elif suivant and suivant in b"01234567":
                octal = re.match(rb"[0-7]{1,3}", texte[i + 1:i + 4]).group(0)
                sortie.append(int(octal, 8) & 0xFF)
                i += 1 + len(octal)
            elif suivant in (b"\r", b"\n"):  # fin de ligne échappée : la chaîne continue sur la ligne suivante
                i += 3 if texte[i + 1:i + 3] == b"\r\n" else 2
            else:
                sortie += suivant
                i += 2
            continue
        profondeur += {0x28: 1, 0x29: -1}.get(c, 0)
        if profondeur == 0:
            return bytes(sortie), i + 1
        sortie.append(c)
        i += 1
    raise ValueError("chaîne PDF non fermée")


def _objet_pdf(texte, i=0):
    """(objet, position qui suit) de l'objet PDF qui commence en `i` : dictionnaire (dict), tableau (list), nom
    (_NomPdf), nombre, chaîne (bytes), référence ((numéro,)), booléen, None ; un autre mot est un opérateur
    (_OperateurPdf)."""
    i = _blancs_pdf(texte, i)
    if texte[i:i + 2] == b"<<":
        dictionnaire, i = {}, i + 2
        while (i := _blancs_pdf(texte, i)) < len(texte) and texte[i:i + 2] != b">>":
            cle, i = _objet_pdf(texte, i)
            dictionnaire[cle], i = _objet_pdf(texte, i)
        if i >= len(texte):
            raise ValueError("dictionnaire PDF non fermé")
        return dictionnaire, i + 2
    if texte[i:i + 1] == b"[":
        tableau, i = [], i + 1
        while (i := _blancs_pdf(texte, i)) < len(texte) and texte[i:i + 1] != b"]":
            element, i = _objet_pdf(texte, i)
            tableau.append(element)
        if i >= len(texte):
            raise ValueError("tableau PDF non fermé")
        return tableau, i + 1
    if texte[i:i + 1] == b"(":
        return _chaine_pdf(texte, i)
    if texte[i:i + 1] == b"<":
        fin = texte.index(b">", i)
        hexa = re.sub(rb"\s", b"", texte[i + 1:fin])
        return bytes.fromhex((hexa + b"0" * (len(hexa) % 2)).decode("ascii")), fin + 1
    if texte[i:i + 1] == b"/":
        mot = _MOT_PDF.match(texte, i + 1)
        nom = mot.group(0) if mot else b""
        return _NomPdf(re.sub(rb"#([0-9A-Fa-f]{2})", lambda m: bytes([int(m.group(1), 16)]), nom).decode("latin-1")), \
            i + 1 + len(nom)
    if reference := _REFERENCE_PDF.match(texte, i):
        return (int(reference.group(1)),), reference.end()
    mot = _MOT_PDF.match(texte, i)
    if mot is None:
        raise ValueError(f"objet PDF illisible à la position {i}")
    mot = mot.group(0)
    if _NOMBRE_PDF.match(mot):
        return (float(mot) if b"." in mot else int(mot)), i + len(mot)
    return {b"true": True, b"false": False, b"null": None}.get(mot, _OperateurPdf(mot)), i + len(mot)


def _objets_pdf(donnees):
    """{numéro: (valeur, flux brut ou None)} des objets d'un PDF, ceux de ses flux d'objets compris. Un objet défini
    deux fois (un PDF mis à jour) garde sa définition la plus tardive dans le fichier."""
    objets, positions = {}, {}
    for entete in _OBJET_PDF.finditer(donnees):
        try:
            valeur, i = _objet_pdf(donnees, entete.end())
        except (ValueError, IndexError, RecursionError, UnicodeDecodeError):
            continue  # pas un objet : ces octets appartiennent au flux d'un autre
        brut = None
        if donnees.startswith(b"stream", debut := _blancs_pdf(donnees, i)):
            debut += len(b"stream")
            debut += 2 if donnees[debut:debut + 2] == b"\r\n" else 1
            longueur = valeur.get("Length") if isinstance(valeur, dict) else None
            if isinstance(longueur, int) and re.match(rb"\s*endstream", donnees[debut + longueur:debut + longueur + 12]):
                brut = donnees[debut:debut + longueur]
            else:
                fin = donnees.index(b"endstream", debut)
                brut = donnees[debut:fin - (2 if donnees[fin - 2:fin] == b"\r\n" else 1 if donnees[fin - 1:fin] in b"\r\n"
                                            else 0)]
        objets[int(entete.group(1))] = (valeur, brut)
        positions[int(entete.group(1))] = entete.start()
    _dechiffrer_pdf(donnees, objets)
    for numero, (valeur, brut) in list(objets.items()):
        if isinstance(valeur, dict) and valeur.get("Type") == "ObjStm":
            contenu, premier, n = _flux_pdf(objets, (numero,)), *(_resoudre_pdf(objets, valeur[c]) for c in ("First", "N"))
            nombres = [int(x) for x in contenu[:premier].split()]
            for numero_contenu, decalage in zip(nombres[0:2 * n:2], nombres[1:2 * n:2]):
                if positions.get(numero_contenu, -1) < positions[numero]:
                    objets[numero_contenu] = (_objet_pdf(contenu, premier + decalage)[0], None)
                    positions[numero_contenu] = positions[numero]
    return objets


def _rc4(cle, octets):
    """Les octets chiffrés ou déchiffrés par RC4 avec cette clé (l'opération est la même dans les deux sens)."""
    s, j = list(range(256)), 0
    for i in range(256):
        j = (j + s[i] + cle[i % len(cle)]) & 0xFF
        s[i], s[j] = s[j], s[i]
    sortie, i, j = bytearray(len(octets)), 0, 0
    for k, octet in enumerate(octets):
        i = (i + 1) & 0xFF
        j = (j + s[i]) & 0xFF
        s[i], s[j] = s[j], s[i]
        sortie[k] = octet ^ s[(s[i] + s[j]) & 0xFF]
    return bytes(sortie)


# Remplissage du mot de passe d'un PDF chiffré (norme PDF, 7.6.3.3, algorithme 2).
_REMPLISSAGE_PDF = bytes.fromhex("28BF4E5E4E758A4164004E56FFFA01082E2E00B6D0683E802F0CA9FE6453697A")


def _dechiffrer_pdf(donnees, objets):
    """Déchiffre en place les flux et les chaînes des objets d'un PDF chiffré par le gestionnaire de sécurité standard
    (RC4, révisions 2 et 3) sans mot de passe d'ouverture : celui des PDF qui ne restreignent que la copie ou la
    modification, et que tout lecteur ouvre. Un autre chiffrement arrête la lecture ; un PDF non chiffré est laissé tel
    quel."""
    references = re.findall(rb"/Encrypt\s+([0-9]+)\s+[0-9]+\s+R", donnees)
    if not references:
        return
    numero_chiffrement = int(references[-1])
    chiffrement = _resoudre_pdf(objets, (numero_chiffrement,))
    identifiants = re.findall(rb"/ID\s*\[\s*<([0-9A-Fa-f]+)>", donnees)
    if not isinstance(chiffrement, dict) or chiffrement.get("Filter") != "Standard" or chiffrement.get("V") not in (1, 2) \
            or chiffrement.get("R") not in (2, 3) or not identifiants:
        raise ValueError("PDF chiffré d'une façon que le lecteur ne connaît pas")
    longueur = (chiffrement.get("Length") or 40) // 8
    empreinte = hashlib.md5(_REMPLISSAGE_PDF + chiffrement["O"] + struct.pack("<i", chiffrement["P"])
                            + bytes.fromhex(identifiants[-1].decode("ascii"))).digest()
    if chiffrement["R"] == 3:
        for _ in range(50):
            empreinte = hashlib.md5(empreinte[:longueur]).digest()
    cle = empreinte[:longueur]

    def dechiffrer(valeur, cle_objet):
        if isinstance(valeur, bytes) and not isinstance(valeur, _OperateurPdf):
            return _rc4(cle_objet, valeur)
        if isinstance(valeur, dict):
            return {k: dechiffrer(v, cle_objet) for k, v in valeur.items()}
        if isinstance(valeur, list):
            return [dechiffrer(v, cle_objet) for v in valeur]
        return valeur

    generations = {int(n): int(g) for n, g in re.findall(rb"(?<![0-9])([0-9]+)\s+([0-9]+)\s+obj\b", donnees)}
    for numero, (valeur, brut) in list(objets.items()):
        if numero == numero_chiffrement:
            continue
        cle_objet = hashlib.md5(cle + numero.to_bytes(3, "little")
                                + generations.get(numero, 0).to_bytes(2, "little")).digest()[:min(longueur + 5, 16)]
        objets[numero] = (dechiffrer(valeur, cle_objet), None if brut is None else _rc4(cle_objet, brut))


def _resoudre_pdf(objets, valeur):
    """La valeur d'un objet, la référence qui la désigne suivie."""
    while isinstance(valeur, tuple):
        valeur = objets[valeur[0]][0] if valeur[0] in objets else None
    return valeur


def _flux_pdf(objets, reference):
    """Le contenu, décompressé, du flux que désigne une référence."""
    dictionnaire, brut = objets.get(reference[0], (None, None))
    if brut is None:
        raise ValueError(f"l'objet PDF {reference[0]} n'est pas un flux")
    filtres = _resoudre_pdf(objets, dictionnaire.get("Filter"))
    parametres = _resoudre_pdf(objets, dictionnaire.get("DecodeParms"))
    for filtre in filtres if isinstance(filtres, list) else [filtres] if filtres else []:
        if filtre != "FlateDecode":
            raise ValueError(f"flux PDF compressé par un filtre que le lecteur ne connaît pas : {filtre}")
        brut = zlib.decompressobj().decompress(brut)
    if any(isinstance(p, dict) and p.get("Predictor", 1) > 1 for p in (parametres if isinstance(parametres, list)
                                                                         else [parametres])):
        raise ValueError("flux PDF à prédicteur, que le lecteur ne connaît pas")
    return brut


def _table_tounicode(texte):
    """La table d'une CMap ToUnicode : code (entier) → texte."""
    table = {}
    for bloc in re.findall(rb"beginbfchar(.*?)endbfchar", texte, re.S):
        for code, destination in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]*)>", bloc):
            table[int(code, 16)] = bytes.fromhex(destination.decode("ascii")).decode("utf-16-be")
    for bloc in re.findall(rb"beginbfrange(.*?)endbfrange", texte, re.S):
        for debut, fin, destination in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*(<[0-9A-Fa-f]*>|\[[^\]]*\])",
                                                   bloc):
            debut, fin = int(debut, 16), int(fin, 16)
            if destination.startswith(b"["):
                for k, d in enumerate(re.findall(rb"<([0-9A-Fa-f]*)>", destination)):
                    table[debut + k] = bytes.fromhex(d.decode("ascii")).decode("utf-16-be")
            else:  # la destination du premier code, dont le dernier octet augmente d'un code à l'autre
                octets = bytes.fromhex(destination[1:-1].decode("ascii"))
                for k in range(fin - debut + 1):
                    suivant = octets[:-1] + bytes([octets[-1] + k]) if octets else b""
                    table[debut + k] = suivant.decode("utf-16-be")
    return table


# Polices simples sans table ToUnicode. Leur encodage dit, pour chaque code, le nom d'un glyphe (« eacute »), que
# _unicode_glyphe traduit : l'encodage WinAnsi, l'encodage standard d'Adobe, propre aux polices de texte standard
# (Times, Helvetica, Courier) qui n'en déclarent pas d'autre, et les noms qu'y substituent ses « Differences ». Une
# police de symboles (Symbol, ZapfDingbats, Wingdings…) ne rend que ses codes sûrs (chiffres et ponctuation, et pour la
# police Symbol sans autre encodage, signe moins, puce, ≥…) et ceux que ses « Differences » nomment ; un autre de ses
# codes, la puce ou la flèche d'une police Wingdings, se lit « � », jamais comme un autre caractère.
_STANDARD_PDF = dict(zip(range(0x20, 0x7F), (
    "space exclam quotedbl numbersign dollar percent ampersand quoteright parenleft parenright asterisk plus comma "
    "hyphen period slash zero one two three four five six seven eight nine colon semicolon less equal greater "
    "question at " + " ".join("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + " bracketleft backslash bracketright asciicircum "
    "underscore quoteleft " + " ".join("abcdefghijklmnopqrstuvwxyz") + " braceleft bar braceright asciitilde").split()))
_STANDARD_PDF.update({
    0xA1: "exclamdown", 0xA2: "cent", 0xA3: "sterling", 0xA4: "fraction", 0xA5: "yen", 0xA6: "florin", 0xA7: "section",
    0xA8: "currency", 0xA9: "quotesingle", 0xAA: "quotedblleft", 0xAB: "guillemotleft", 0xAC: "guilsinglleft",
    0xAD: "guilsinglright", 0xAE: "fi", 0xAF: "fl", 0xB1: "endash", 0xB2: "dagger", 0xB3: "daggerdbl",
    0xB4: "periodcentered", 0xB6: "paragraph", 0xB7: "bullet", 0xB8: "quotesinglbase", 0xB9: "quotedblbase",
    0xBA: "quotedblright", 0xBB: "guillemotright", 0xBC: "ellipsis", 0xBD: "perthousand", 0xBF: "questiondown",
    0xC1: "grave", 0xC2: "acute", 0xC3: "circumflex", 0xC4: "tilde", 0xC5: "macron", 0xC6: "breve", 0xC7: "dotaccent",
    0xC8: "dieresis", 0xCA: "ring", 0xCB: "cedilla", 0xCD: "hungarumlaut", 0xCE: "ogonek", 0xCF: "caron",
    0xD0: "emdash", 0xE1: "AE", 0xE3: "ordfeminine", 0xE8: "Lslash", 0xE9: "Oslash", 0xEA: "OE", 0xEB: "ordmasculine",
    0xF1: "ae", 0xF5: "dotlessi", 0xF8: "lslash", 0xF9: "oslash", 0xFA: "oe", 0xFB: "germandbls"})
# Noms de glyphes qui ne se déduisent pas d'une lettre et de son accent ; une ligature se lit en ses lettres.
_GLYPHES_PDF = {
    "space": " ", "exclam": "!", "quotedbl": '"', "numbersign": "#", "dollar": "$", "percent": "%", "ampersand": "&",
    "quotesingle": "'", "quoteright": "’", "quoteleft": "‘", "parenleft": "(", "parenright": ")", "asterisk": "*",
    "plus": "+", "comma": ",", "hyphen": "-", "period": ".", "slash": "/", "zero": "0", "one": "1", "two": "2",
    "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "colon": ":",
    "semicolon": ";", "less": "<", "equal": "=", "greater": ">", "question": "?", "at": "@", "bracketleft": "[",
    "backslash": "\\", "bracketright": "]", "asciicircum": "^", "underscore": "_", "grave": "`", "braceleft": "{",
    "bar": "|", "braceright": "}", "asciitilde": "~", "exclamdown": "¡", "cent": "¢", "sterling": "£", "fraction": "⁄",
    "yen": "¥", "florin": "ƒ", "section": "§", "currency": "¤", "quotedblleft": "“", "quotedblright": "”",
    "quotesinglbase": "‚", "quotedblbase": "„", "guillemotleft": "«", "guillemotright": "»", "guilsinglleft": "‹",
    "guilsinglright": "›", "fi": "fi", "fl": "fl", "ff": "ff", "ffi": "ffi", "ffl": "ffl", "endash": "–",
    "emdash": "—", "dagger": "†", "daggerdbl": "‡", "periodcentered": "·", "paragraph": "¶", "bullet": "•",
    "ellipsis": "…", "perthousand": "‰", "questiondown": "¿", "acute": "´", "circumflex": "ˆ", "tilde": "˜",
    "macron": "¯", "breve": "˘", "dotaccent": "˙", "dieresis": "¨", "ring": "˚", "cedilla": "¸", "hungarumlaut": "˝",
    "ogonek": "˛", "caron": "ˇ", "AE": "Æ", "ae": "æ", "OE": "Œ", "oe": "œ", "Oslash": "Ø", "oslash": "ø",
    "Lslash": "Ł", "lslash": "ł", "germandbls": "ß", "dotlessi": "ı", "Eth": "Ð", "eth": "ð", "Thorn": "Þ",
    "thorn": "þ", "ordfeminine": "ª", "ordmasculine": "º", "degree": "°", "copyright": "©", "registered": "®",
    "trademark": "™", "plusminus": "±", "multiply": "×", "divide": "÷", "onehalf": "½", "onequarter": "¼",
    "threequarters": "¾", "onesuperior": "¹", "twosuperior": "²", "threesuperior": "³", "mu": "µ", "Euro": "€",
    "brokenbar": "¦", "logicalnot": "¬", "minus": "−", "nbspace": " ", "nonbreakingspace": " ",
    "sfthyphen": "­", "asteriskmath": "∗", "greaterequal": "≥", "lessequal": "≤", "notequal": "≠",
    "approxequal": "≈", "infinity": "∞", "arrowright": "→", "arrowleft": "←", "arrowboth": "↔", "dotmath": "⋅"}
_ACCENTS_PDF = {"acute": "ACUTE", "grave": "GRAVE", "circumflex": "CIRCUMFLEX", "dieresis": "DIAERESIS",
                "tilde": "TILDE", "ring": "RING ABOVE", "cedilla": "CEDILLA", "caron": "CARON", "macron": "MACRON",
                "breve": "BREVE", "ogonek": "OGONEK", "dotaccent": "DOT ABOVE", "hungarumlaut": "DOUBLE ACUTE"}
# Codes d'une police de symboles qu'on sait lire : ceux qu'elle partage avec l'ASCII, et ses signes les plus courants
# (encodage de la police Symbol d'Adobe) ; ZapfDingbats et Wingdings n'en ont pas d'autre que l'espace.
_SYMBOLES_SURS = set(b" !#%&()+,./0123456789:;<=>?")
_SYMBOL_PDF = {**{c: chr(c) for c in _SYMBOLES_SURS}, 0x2D: "−", 0xA3: "≤", 0xB0: "°", 0xB1: "±",
               0xB3: "≥", 0xB4: "×", 0xB7: "•", 0xB8: "÷", 0xB9: "≠", 0xBB: "≈", 0xBC: "…", 0xAC: "←", 0xAE: "→"}
_POLICES_SYMBOLES = re.compile(r"(?:[A-Z]{6}\+)?(Symbol|ZapfDingbats|Dingbats|Wingdings|Webdings|MonotypeSorts)")
_POLICES_STANDARD = re.compile(r"(?:[A-Z]{6}\+)?(Times|Helvetica|Courier)(-|$)")


def _unicode_glyphe(nom):
    """Le texte d'un nom de glyphe (« eacute » → « é », « uni00E9 », « f_i » → « fi », « one.numr » → « 1 ») ; None
    pour un nom qui ne dit pas son caractère (« g123 », « .notdef »)."""
    texte = []
    for partie in nom.split(".")[0].split("_") if nom and not nom.startswith(".") else [None]:
        if partie in _GLYPHES_PDF:
            texte.append(_GLYPHES_PDF[partie])
        elif partie and re.fullmatch(r"[A-Za-z]", partie):
            texte.append(partie)
        elif partie and (m := re.fullmatch(r"uni((?:[0-9A-F]{4})+)", partie)):
            texte += [chr(int(m.group(1)[k:k + 4], 16)) for k in range(0, len(m.group(1)), 4)]
        elif partie and (m := re.fullmatch(r"u([0-9A-F]{4,6})", partie)):
            texte.append(chr(int(m.group(1), 16)))
        elif partie and (m := re.fullmatch(r"([A-Za-z])(" + "|".join(_ACCENTS_PDF) + ")", partie)):
            casse = "CAPITAL" if m.group(1).isupper() else "SMALL"
            try:
                texte.append(unicodedata.lookup(f"LATIN {casse} LETTER {m.group(1).upper()} WITH "
                                                f"{_ACCENTS_PDF[m.group(2)]}"))
            except KeyError:
                return None
        else:
            return None
    return "".join(texte)


def _table_simple(objets, police):
    """(table code → texte, symbolique) d'une police simple sans table ToUnicode, d'après son encodage ; None quand le
    lecteur ne sait pas l'établir (une police embarquée qui ne déclare pas son encodage)."""
    nom = str(police.get("BaseFont") or "")
    symboles = _POLICES_SYMBOLES.match(nom)
    encodage = _resoudre_pdf(objets, police.get("Encoding"))
    base, differences = (encodage.get("BaseEncoding"), _resoudre_pdf(objets, encodage.get("Differences")) or []) \
        if isinstance(encodage, dict) else (encodage, [])
    descripteur = _resoudre_pdf(objets, police.get("FontDescriptor")) or {}
    embarquee = any(k in descripteur for k in ("FontFile", "FontFile2", "FontFile3"))
    if base == "WinAnsiEncoding":
        table = {}
        for c in range(256):
            try:
                table[c] = bytes([c]).decode("cp1252")
            except UnicodeDecodeError:
                pass
    elif base == "MacRomanEncoding":
        table = {c: bytes([c]).decode("mac_roman") for c in range(0x20, 256) if c != 0x7F}
    elif base == "StandardEncoding" or base is None and not embarquee and _POLICES_STANDARD.match(nom):
        table = {c: _unicode_glyphe(g) for c, g in _STANDARD_PDF.items()}
    elif base is None and symboles:
        table = dict(_SYMBOL_PDF) if symboles.group(1) == "Symbol" else {0x20: " "}
    else:
        return None
    if symboles and base is not None:
        # Une police de symboles qui déclare l'encodage d'une police de texte : seuls ses chiffres et sa ponctuation
        # s'y lisent sûrement ; un autre de ses codes, que ses « Differences » ne nomment pas, se lit « � ».
        table = {c: t for c, t in table.items() if c in _SYMBOLES_SURS}
    code = None
    for element in differences:
        if isinstance(element, int):
            code = element
        elif isinstance(element, str) and code is not None:
            table[code] = _unicode_glyphe(element)
            code += 1
    return {c: t for c, t in table.items() if t is not None}, bool(symboles)


def _unicode_truetype(donnees):
    """La table glyphe → texte d'une police TrueType, d'après ses tables cmap Unicode (formats 4 et 12) : un glyphe
    que plusieurs caractères désignent se lit comme le premier d'entre eux, hors zone d'usage privé."""
    nombre = int.from_bytes(donnees[4:6], "big")
    tables = {donnees[12 + 16 * k:16 + 16 * k]: int.from_bytes(donnees[20 + 16 * k:24 + 16 * k], "big")
              for k in range(nombre)}
    if b"cmap" not in tables:
        return {}
    debut = tables[b"cmap"]
    u16 = lambda i: int.from_bytes(donnees[i:i + 2], "big")
    u32 = lambda i: int.from_bytes(donnees[i:i + 4], "big")
    glyphes = {}
    for k in range(u16(debut + 2)):
        plateforme, codage, decalage = u16(debut + 4 + 8 * k), u16(debut + 6 + 8 * k), u32(debut + 8 + 8 * k)
        if (plateforme, codage) not in ((3, 1), (3, 10), (0, 3), (0, 4)):
            continue
        t = debut + decalage
        if u16(t) == 4:
            n = u16(t + 6) // 2
            fins, debuts = t + 14, t + 16 + 2 * n
            deltas, plages = debuts + 2 * n, debuts + 4 * n
            for s in range(n):
                premier, dernier = u16(debuts + 2 * s), u16(fins + 2 * s)
                delta, plage = u16(deltas + 2 * s), u16(plages + 2 * s)
                for c in range(premier, min(dernier, 0xFFFE) + 1):
                    g = (c + delta) & 0xFFFF if plage == 0 else u16(plages + 2 * s + plage + 2 * (c - premier))
                    if plage and g:
                        g = (g + delta) & 0xFFFF
                    if g:
                        glyphes.setdefault(g, []).append(c)
        elif u16(t) == 12:
            for k2 in range(u32(t + 12)):
                premier, dernier, g = u32(t + 16 + 12 * k2), u32(t + 20 + 12 * k2), u32(t + 24 + 12 * k2)
                for c in range(premier, dernier + 1):
                    glyphes.setdefault(g + c - premier, []).append(c)
    table = {}
    for g, codes in glyphes.items():
        codes = sorted(set(codes), key=lambda c: (0xE000 <= c <= 0xF8FF, c))
        if not 0xE000 <= codes[0] <= 0xF8FF:
            table[g] = chr(codes[0])
    return table


def _table_composite(objets, police):
    """La table code → texte d'une police composite Identity-H sans table ToUnicode, dont la police descendante est
    une police TrueType embarquée (CIDFontType2) : chaque code est un identifiant, qui désigne un glyphe directement ou
    par la table CIDToGIDMap ; None sinon."""
    if police.get("Encoding") not in ("Identity-H", "Identity-V"):
        return None
    descendante = _resoudre_pdf(objets, (_resoudre_pdf(objets, police.get("DescendantFonts")) or [None])[0])
    descripteur = _resoudre_pdf(objets, (descendante or {}).get("FontDescriptor")) or {}
    if not descendante or descendante.get("Subtype") != "CIDFontType2" or "FontFile2" not in descripteur:
        return None
    glyphes = _unicode_truetype(_flux_pdf(objets, descripteur["FontFile2"]))
    correspondance = descendante.get("CIDToGIDMap", "Identity")
    if correspondance == "Identity":
        return glyphes
    table_cid = _flux_pdf(objets, correspondance)
    return {cid: glyphes[g] for cid in range(len(table_cid) // 2)
            if (g := int.from_bytes(table_cid[2 * cid:2 * cid + 2], "big")) in glyphes}


def _polices_pdf(objets, ressources):
    """{nom: (octets par code, table code → texte ou None, encodage simple ou None, repli)} des polices de ressources.
    Le repli vaut « � » pour une police de symboles, dont un code inconnu se lit ainsi ; pour une police que le lecteur
    ne sait pas lire, c'est le message de l'erreur, qui ne survient qu'au premier texte qu'elle dessine."""
    polices = {}
    for nom, reference in (_resoudre_pdf(objets, ressources.get("Font")) or {}).items():
        police = _resoudre_pdf(objets, reference)
        table = _table_tounicode(_flux_pdf(objets, police["ToUnicode"])) if "ToUnicode" in police else None
        if police.get("Subtype") == "Type0":
            if police.get("Encoding") in ("Identity-H", "Identity-V") and table is not None:
                polices[nom] = (2, table, None, None)
            elif table is None and (composite := _table_composite(objets, police)) is not None:
                polices[nom] = (2, composite, None, None)
            else:
                polices[nom] = (2, {}, None, f"police composite {police.get('BaseFont')} sans table ToUnicode ou à "
                                             f"l'encodage {police.get('Encoding')}, que le lecteur ne connaît pas")
            continue
        encodage = _resoudre_pdf(objets, police.get("Encoding"))
        if isinstance(encodage, dict):
            encodage = None if "Differences" in encodage else encodage.get("BaseEncoding")
        if encodage == "WinAnsiEncoding" or table is not None:
            # Un code que la table ToUnicode ne donne pas se lit d'après l'encodage de la police, quand il le décrit.
            simple = _table_simple(objets, police) if table is not None and encodage != "WinAnsiEncoding" else None
            polices[nom] = (1, {**simple[0], **table} if simple else table,
                            "cp1252" if encodage == "WinAnsiEncoding" else None, "\ufffd" if simple and simple[1] else None)
            continue
        simple = _table_simple(objets, police)
        polices[nom] = (1, simple[0], None, "\ufffd" if simple[1] else None) if simple else \
            (1, {}, None, f"police {police.get('BaseFont')} à l'encodage {encodage}, que le lecteur ne connaît pas")
    return polices


def _decoder_pdf(octets, police):
    largeur, table, encodage, repli = police
    if len(octets) % largeur:
        raise ValueError("chaîne PDF d'une longueur qui ne convient pas à sa police")
    texte = []
    for k in range(0, len(octets), largeur):
        code = int.from_bytes(octets[k:k + largeur], "big")
        if table is not None and code in table:
            texte.append(table[code])
        elif encodage is not None:
            texte.append(bytes([code]).decode(encodage))
        elif repli == "\ufffd":
            texte.append(repli)
        else:
            raise ValueError(repli or f"code {code:#x} sans correspondance dans sa police")
    return "".join(texte)


def _produit_pdf(m, n):
    """Le produit de deux matrices de transformation [a b c d e f] : m, puis n."""
    a, b, c, d, e, f = m
    a2, b2, c2, d2, e2, f2 = n
    return (a * a2 + b * c2, a * b2 + b * d2, c * a2 + d * c2, c * b2 + d * d2, e * a2 + f * c2 + e2, e * b2 + f * d2 + f2)


def _chasses_pdf(objets, ressources):
    """{nom: (octets par code, {code: chasse}, chasse par défaut)} des polices de ressources : la chasse de chaque
    caractère, en millièmes de la taille de la police, d'après les « Widths » d'une police simple ou les « W » de la
    police descendante d'une police composite ; un code qu'elles ne donnent pas a la chasse par défaut (« DW », ou une
    demi-taille pour une police simple, dont les quatorze polices standard ne déclarent pas leurs chasses)."""
    chasses = {}
    for nom, reference in (_resoudre_pdf(objets, ressources.get("Font")) or {}).items():
        police = _resoudre_pdf(objets, reference)
        if police.get("Subtype") == "Type0":
            descendante = _resoudre_pdf(objets, (_resoudre_pdf(objets, police.get("DescendantFonts")) or [None])[0]) or {}
            table, w, k = {}, _resoudre_pdf(objets, descendante.get("W")) or [], 0
            while k < len(w):
                premier, suivant = _resoudre_pdf(objets, w[k]), _resoudre_pdf(objets, w[k + 1])
                if isinstance(suivant, list):
                    table.update({premier + j: _resoudre_pdf(objets, c) for j, c in enumerate(suivant)})
                    k += 2
                else:
                    table.update({c: _resoudre_pdf(objets, w[k + 2]) for c in range(premier, suivant + 1)})
                    k += 3
            chasses[nom] = (2, table, _resoudre_pdf(objets, descendante.get("DW")) or 1000)
        else:
            largeurs = _resoudre_pdf(objets, police.get("Widths")) or []
            premier = _resoudre_pdf(objets, police.get("FirstChar")) or 0
            chasses[nom] = (1, {premier + j: _resoudre_pdf(objets, c) for j, c in enumerate(largeurs)}, 500)
    return chasses


def _morceaux_pdf(objets, contenu, ressources, matrice, morceaux, cellules=False, fins=False):
    """Ajoute à `morceaux` ceux d'un flux de contenu : (x, y, texte), à la position où commence chacun, dans l'espace de
    la page ; un formulaire (XObject) que dessine le flux y ajoute les siens. Avec `cellules` ou `fins`, voir
    lire_pdf."""
    polices, pile, etats = _polices_pdf(objets, ressources), [], []
    chasses = _chasses_pdf(objets, ressources) if fins else {}
    police, taille, tm, tlm, interligne, i = None, 1, _IDENTITE_PDF, _IDENTITE_PDF, 0, 0
    nom_police, espacement, espacement_mots, echelle = None, 0, 0, 1
    while (i := _blancs_pdf(contenu, i)) < len(contenu):
        element, i = _objet_pdf(contenu, i)
        if not isinstance(element, _OperateurPdf):
            pile.append(element)
            continue
        operateur = bytes(element)
        if operateur == b"BI":  # une image en ligne : ses données, jusqu'à « EI », ne sont pas des objets
            i = re.compile(rb"\sEI(?![^\s()<>\[\]{}/%])").search(contenu, contenu.index(b"ID", i) + 3).end()
        elif operateur == b"q":
            etats.append(matrice)
        elif operateur == b"Q" and etats:
            matrice = etats.pop()
        elif operateur == b"cm":
            matrice = _produit_pdf(pile[-6:], matrice)
        elif operateur == b"BT":
            tm = tlm = _IDENTITE_PDF
        elif operateur == b"Tf":
            if pile[-2] not in polices:
                raise ValueError(f"police {pile[-2]} absente des ressources de la page")
            police, taille, nom_police = polices[pile[-2]], pile[-1], pile[-2]
        elif operateur == b"Tc":
            espacement = pile[-1]
        elif operateur == b"Tw":
            espacement_mots = pile[-1]
        elif operateur == b"Tz":
            echelle = pile[-1] / 100
        elif operateur == b"TL":
            interligne = pile[-1]
        elif operateur == b"Tm":
            tm = tlm = tuple(pile[-6:])
        elif operateur in (b"Td", b"TD", b"T*", b"'", b'"'):
            if operateur == b"TD":
                interligne = -pile[-1]
            dx, dy = pile[-2:] if operateur in (b"Td", b"TD") else (0, -interligne)
            tm = tlm = _produit_pdf((1, 0, 0, 1, dx, dy), tlm)
        if operateur in (b"Tj", b"TJ", b"'", b'"'):
            if police is None:
                raise ValueError("texte PDF dessiné sans police")
            chaines = pile[-1] if operateur == b"TJ" else [pile[-1]]
            if fins:
                # Chaque morceau va de son début à sa fin, que donnent la chasse de ses caractères et les écarts. Un
                # écart d'au moins un cadratin dans un TJ, ou un blanc d'au moins trois points sur la page entre deux
                # caractères que les seuls écarts ajoutés aux chasses (TJ, espacement des caractères ou des mots)
                # séparent, commence un nouveau morceau.
                largeur, table, defaut = chasses[nom_police]
                vers_page = math.hypot(*_produit_pdf(tm, matrice)[:2])
                avance, ecart, pieces = 0.0, 0.0, [[0.0, "", 0.0]]
                for c in chaines:
                    if isinstance(c, bytes):
                        for k in range(0, len(c) - largeur + 1, largeur):
                            code, caractere = int.from_bytes(c[k:k + largeur], "big"), _decoder_pdf(c[k:k + largeur], police)
                            if caractere.strip() and pieces[-1][1].strip() and ecart * vers_page >= 3:
                                pieces.append([avance, "", avance])
                            pieces[-1][1] += caractere
                            avance += table.get(code, defaut) / 1000 * taille * echelle
                            if caractere.strip():  # la fin du texte, blancs exclus
                                pieces[-1][2], ecart = avance, 0.0
                            mots = espacement_mots if largeur == 1 and code == 32 else 0
                            avance += (espacement + mots) * echelle
                            ecart += (espacement + mots) * echelle
                    elif isinstance(c, (int, float)):
                        avance -= c / 1000 * taille * echelle
                        ecart -= c / 1000 * taille * echelle
                        if c <= -1000:
                            pieces.append([avance, "", avance])
                for debut, texte, fin in pieces:
                    if texte:
                        x, y = _produit_pdf(_produit_pdf((1, 0, 0, 1, debut, 0), tm), matrice)[4:]
                        morceaux.append((x, y, texte, _produit_pdf(_produit_pdf((1, 0, 0, 1, fin, 0), tm), matrice)[4]))
                # Le texte suivant commence où finit celui-ci, s'il n'est pas placé ailleurs.
                tm = _produit_pdf((1, 0, 0, 1, avance, 0), tm)
            elif not cellules:
                x, y = _produit_pdf(tm, matrice)[4:]
                morceaux.append((x, y, "".join(_decoder_pdf(c, police) for c in chaines if isinstance(c, bytes))))
            else:
                # Un écart d'au moins un cadratin entre deux chaînes d'un même TJ sépare deux cellules : chacune est un
                # morceau, placé après la précédente du seul cumul des écarts (le lecteur ignore la chasse des
                # caractères), ce qui garde leur ordre.
                decalage, textes = 0.0, [[0.0, ""]]
                for c in chaines:
                    if isinstance(c, bytes):
                        try:
                            textes[-1][1] += _decoder_pdf(c, police)
                        except ValueError:
                            textes[-1][1] += "\ufffd" * max(len(c) // police[0], 1)
                    elif c <= -1000:
                        decalage -= c / 1000 * taille
                        textes.append([decalage, ""])
                    else:
                        decalage -= c / 1000 * taille
                for dx, texte in textes:
                    if texte:
                        x, y = _produit_pdf(_produit_pdf((1, 0, 0, 1, dx, 0), tm), matrice)[4:]
                        morceaux.append((x, y, texte))
        elif operateur == b"Do":
            reference = (_resoudre_pdf(objets, ressources.get("XObject")) or {}).get(pile[-1])
            formulaire = _resoudre_pdf(objets, reference)
            if isinstance(formulaire, dict) and formulaire.get("Subtype") == "Form":
                _morceaux_pdf(objets, _flux_pdf(objets, reference),
                              _resoudre_pdf(objets, formulaire.get("Resources")) or ressources,
                              _produit_pdf(formulaire.get("Matrix", _IDENTITE_PDF), matrice), morceaux, cellules, fins)
        pile = []
    return morceaux


def _pages_pdf(donnees, objets):
    """Les pages d'un PDF dans l'ordre, chacune (dictionnaire, ressources, héritées au besoin de l'arbre des pages)."""
    racine = re.findall(rb"/Root\s+([0-9]+)\s+[0-9]+\s+R", donnees)
    catalogue = _resoudre_pdf(objets, (int(racine[-1]),)) if racine else None
    if not isinstance(catalogue, dict) or "Pages" not in catalogue:
        raise ValueError("PDF sans catalogue de ses pages")
    noeuds = [(catalogue["Pages"], {})]
    pages = []
    while noeuds:
        noeud, ressources = noeuds.pop(0)
        noeud = _resoudre_pdf(objets, noeud)
        ressources = _resoudre_pdf(objets, noeud.get("Resources")) or ressources
        if noeud.get("Type") == "Pages":
            noeuds[:0] = [(fils, ressources) for fils in _resoudre_pdf(objets, noeud["Kids"])]
        else:
            pages.append((noeud, ressources))
    return pages


def lignes_pdf(morceaux, tolerance=1.0):
    """Les morceaux d'une page en lignes, de haut en bas : (ordonnée, [(abscisse, texte)…]), de gauche à droite ; deux
    morceaux sont sur une même ligne si leurs ordonnées diffèrent d'au plus `tolerance` points. Un morceau qui dit où il
    finit (lire_pdf(…, fins=True)) garde cette abscisse : (abscisse, texte, fin)."""
    lignes = []
    for x, y, texte, *fin in sorted(morceaux, key=lambda m: -m[1]):
        if lignes and lignes[-1][0] - y <= tolerance:
            lignes[-1][1].append((x, texte, *fin))
        else:
            lignes.append((y, [(x, texte, *fin)]))
    return [(y, sorted(ligne, key=lambda m: m[0])) for y, ligne in lignes]


def lire_pdf(chemin, seules=None, cellules=False, fins=False):
    """Le texte d'un PDF, page par page : pour chaque page, ses lignes de haut en bas (voir lignes_pdf). Avec `seules`,
    un ensemble de numéros de pages (depuis 1), les autres pages restent vides : un long rapport peut avoir des polices
    que le lecteur ne sait pas lire hors des pages qu'on lit.

    Avec `cellules`, pour un tableau dont chaque ligne est une seule chaîne où des écarts séparent les cellules
    (« [(16 664)-3710(16 463)]TJ »), un écart d'au moins un cadratin commence un nouveau morceau, et un texte d'une
    police que le lecteur ne sait pas lire se lit « � » au lieu d'arrêter la lecture (un en-tête ou un numéro de page,
    dans les tableaux lus ainsi : les nombres qu'on y lit doivent, eux, se lire).

    Avec `fins`, chaque morceau dit aussi l'abscisse où finit son texte, blancs exclus, d'après la chasse de ses
    caractères : (abscisse, texte, fin) ; comme avec `cellules`, un écart d'au moins un cadratin dans une chaîne commence un nouveau morceau, placé
    cette fois à sa vraie position, et un texte que la page dessine à la suite d'un autre commence où celui-ci finit.
    Les lignes sont celles de la lecture sans `fins`. Un tableau aux montants alignés à
    droite range ainsi chacun dans sa colonne."""
    with ouvrir_copie(chemin) as f:
        donnees = f.read()
    objets, pages = _objets_pdf(donnees), []
    for numero, (page, ressources) in enumerate(_pages_pdf(donnees, objets), 1):
        if seules is not None and numero not in seules:
            pages.append([])
            continue
        contenus = page.get("Contents")
        if isinstance(_resoudre_pdf(objets, contenus), list):  # un tableau de flux, désigné par une référence
            contenus = _resoudre_pdf(objets, contenus)
        references = contenus if isinstance(contenus, list) else [contenus] if contenus is not None else []
        contenu = b"\n".join(_flux_pdf(objets, r) for r in references)
        pages.append(lignes_pdf(_morceaux_pdf(objets, contenu, ressources, _IDENTITE_PDF, [], cellules, fins)))
    return pages


def texte_pdf(morceaux):
    """Le texte de morceaux d'une ligne, (abscisse, texte) : mis bout à bout, ses blancs réduits à une espace."""
    return " ".join("".join(m[1] for m in morceaux).split())


def texte_page_pdf(page):
    """Le texte d'une page de PDF (lignes_pdf), ses lignes mises bout à bout."""
    return " ".join(texte_pdf(m) for _, m in page)


def nombre_phrase_pdf(pages, page, phrase):
    """Le nombre qu'énonce un extrait d'une page de PDF (« page=42;phrase=… ») : l'extrait doit figurer une seule fois
    dans le texte de la page, sans couper un nombre (_coupe_un_nombre), et ne porter qu'un nombre, lu comme par
    nombre_de_phrase, où des milliers séparés par des points (« 2.088.767 ») font un seul nombre ; None sinon."""
    texte = texte_page_pdf(pages[page - 1]) if 1 <= page <= len(pages) else ""
    if not phrase or texte.count(phrase) != 1:
        return None
    i = texte.index(phrase)
    if _coupe_un_nombre(texte[:i], phrase, texte[i + len(phrase):]):
        return None
    return nombre_de_phrase(re.sub(r"(?<![0-9.,])([0-9]{1,3}(?:\.[0-9]{3})+)(?![0-9]|[.,][0-9])",
                                   lambda m: m.group(1).replace(".", " "), phrase))


def _coupe_un_nombre(avant, phrase, apres):
    """Vrai si un extrait commence ou finit au milieu d'un nombre du texte : un chiffre collé à lui, un groupe de
    milliers qui le prolonge (« 2 » avant « 166 900 », « 900 » après « 2 166 ») ou des décimales après lui. Un nombre
    qui ne commence pas par trois chiffres ne peut pas prolonger les milliers d'un autre : « 79 1 954 921 » est l'appel
    de note 79, puis 1 954 921."""
    debut, fin = re.match(r"[0-9]+", phrase), re.search(r"[0-9]+$", phrase)
    if debut and (re.search(r"[0-9]$", avant) or len(debut.group()) == 3 and re.search(r"[0-9][ \u00a0.]$", avant)):
        return True
    return bool(fin and re.match(r"[0-9]|[ \u00a0.][0-9]{3}(?![0-9])|,[0-9]", apres))


# Un montant qui finit un texte : chiffres groupés par trois, signe moins et décimales compris ; ce qui le précède ne
# finit pas par un chiffre (les points de conduite d'un libellé, eux, peuvent le toucher).
NOMBRE_FINAL = re.compile(r"(?<![0-9,])[-\u2011\u2212]?[0-9]{1,3}(?:[ \u00a0][0-9]{3})*(?:,[0-9]+)?$")


def montant_pdf(morceaux, debut, fin):
    """Le montant qui finit le texte des morceaux d'une ligne de PDF dont l'abscisse est dans [debut, fin[, lu comme
    par nombre_texte ; None s'il n'y en a pas. Un montant que la page coupe en plusieurs morceaux (« 62 », « 888 »,
    « 000 »), ou qu'elle écrit dans le morceau de son libellé, se lit en entier."""
    trouve = NOMBRE_FINAL.search(texte_pdf([(x, t) for x, t in sorted(morceaux) if debut <= x < fin]))
    return nombre_texte(trouve.group(0)) if trouve else None


def montant_colonne_pdf(morceaux, debut, fin):
    """Le montant d'une cellule de tableau de PDF lu avec lire_pdf(…, fins=True) : les morceaux de la ligne dont
    l'abscisse est dans [debut, fin[, mis
    bout à bout, lus comme par nombre_texte ; None s'ils ne font pas un nombre (une cellule vide, un tiret). Une page
    qui dessine chaque chiffre à part (« 1 », « 9 », « 4 ») et sans l'espace des milliers se lit ainsi en entier."""
    return nombre_texte("".join(t for x, t, *_ in sorted(morceaux) if debut <= x < fin))


# Un nombre entier d'un tableau : chiffres groupés par trois, signe moins compris.
_ENTIER_GROUPE = re.compile(r"[-\u2011\u2212]?[0-9]{1,3}(?: [0-9]{3})*")


def montants_lies_pdf(morceaux, debut, fin):
    """Les trois montants entiers d'une ligne de tableau de PDF qui donne un montant, celui de la clôture précédente et
    leur variation, lus dans les morceaux dont l'abscisse est dans [debut, fin[. Si ces morceaux sont trois nombres
    bien formés dont le premier, moins le deuxième, égale le troisième à une unité près (les trois sont arrondis), ce
    sont eux. Sinon la page les colle (« 1 590 9321 543 28847 644 »), parfois à la fin du libellé : le seul découpage
    en trois nombres bien formés de la fin du texte, depuis son dernier caractère qui n'est ni un chiffre, ni un
    blanc, ni un signe moins, qui se plie à la même égalité les sépare. Renvoie (montant, montant précédent,
    variation), ou None si aucun découpage ou plusieurs s'y plient."""
    entier = lambda t: int(t.replace(" ", "").replace("\u2011", "-").replace("\u2212", "-"))
    choisis = [(x, t) for x, t in sorted(morceaux) if debut <= x < fin]
    textes = [" ".join(t.split()) for _, t in choisis if t.strip()]
    if len(textes) == 3 and all(_ENTIER_GROUPE.fullmatch(t) for t in textes) \
            and abs(entier(textes[0]) - entier(textes[1]) - entier(textes[2])) <= 1:
        return tuple(entier(t) for t in textes)
    texte = re.search(r"[-0-9 \u2011\u2212]*$", texte_pdf(choisis)).group(0).strip()
    lectures = set()
    for i in range(1, len(texte)):
        a = texte[:i].strip()
        if not _ENTIER_GROUPE.fullmatch(a):
            continue
        for j in range(i + 1, len(texte)):
            b, c = texte[i:j].strip(), texte[j:].strip()
            if _ENTIER_GROUPE.fullmatch(b) and _ENTIER_GROUPE.fullmatch(c) \
                    and abs(entier(a) - entier(b) - entier(c)) <= 1:
                lectures.add((entier(a), entier(b), entier(c)))
    return lectures.pop() if len(lectures) == 1 else None


def cellules_nombres_pdf(morceaux):
    """Les cellules d'une ligne de tableau de PDF lue avec lire_pdf(…, cellules=True) qui portent un nombre entier aux
    milliers bien groupés (« 16 664 », « -1 169 ») ou un tiret seul, de gauche à droite : leurs textes, sans blancs
    autour."""
    return [t for t in (" ".join(t.split()) for _, t in sorted(morceaux, key=lambda m: m[0]))
            if t == "-" or _ENTIER_GROUPE.fullmatch(t)]


def cellule_nombre_pdf(morceaux, rang):
    """Le nombre de la cellule de ce rang (depuis 1) parmi les cellules_nombres_pdf d'une ligne, lu comme par
    nombre_texte ; None s'il n'y en a pas, ou si c'est un tiret."""
    cellules = cellules_nombres_pdf(morceaux)
    return nombre_texte(cellules[rang - 1]) if 1 <= rang <= len(cellules) else None


def date_pdf(donnees):
    """Date de dernière modification que le producteur a inscrite dans un PDF, à défaut date de création : « D:2026051815
    4927+02'00' » → « 2026-05-18T15:49:27+02:00 » ; vide s'il n'en porte pas."""
    infos = re.findall(rb"/Info\s+([0-9]+)\s+[0-9]+\s+R", donnees)
    info = _resoudre_pdf(_objets_pdf(donnees), (int(infos[-1]),)) if infos else None
    for cle in ("ModDate", "CreationDate"):
        date = info.get(cle) if isinstance(info, dict) else None
        if isinstance(date, bytes):
            date = date[2:].decode("utf-16-be") if date.startswith(b"\xfe\xff") else date.decode("latin-1")
            m = re.match(r"D:([0-9]{4})([0-9]{2})?([0-9]{2})?([0-9]{2})?([0-9]{2})?([0-9]{2})?(Z|[-+][0-9]{2}'?[0-9]{2})?",
                         date)
            if m:
                annee, mois, jour, heure, minute, seconde, zone = m.groups()
                texte = "-".join(p for p in (annee, mois, jour) if p)
                if heure:
                    texte += f"T{heure}:{minute or '00'}:{seconde or '00'}"
                    texte += "" if zone is None else "Z" if zone == "Z" else f"{zone[:3]}:{zone[-2:]}"
                return texte
    return ""


# --- Fusion des chiffres importés ----------------------------------------------------------------------

def meme_valeur(a, b):
    return (math.isclose(float(a["valeur"]), float(b["valeur"]), rel_tol=1e-12, abs_tol=1e-9)
            and a["statut"] == b["statut"])


def fusionner(existants, nouveaux, origine):
    """Ajoute à `existants` (identifiant → ligne) les chiffres nouveaux d'une copie archivée.

    Une valeur déjà enregistrée à l'identique est ignorée, de même qu'une valeur qu'une version plus
    récente de la source reprend sans changement : seule la version où elle apparaît est enregistrée. La
    comparaison se fait avec la version qui précède, pour qu'importer de nouveau un fichier n'ajoute rien.
    Deux valeurs différentes pour un même identifiant arrêtent l'import.
    Renvoie (nombre de chiffres ajoutés, nombre de chiffres inchangés)."""
    cle = lambda l: tuple(l[c] for c in COMPOSANTES_ID[:-1])
    versions = {}  # clé sans la version → lignes enregistrées
    for l in existants.values():
        versions.setdefault(cle(l), []).append(l)
    ajoutes, inchanges, conflits = 0, 0, []
    for l in nouveaux:
        ancien = existants.get(l["id"])
        if ancien is not None:
            if meme_valeur(ancien, l):
                inchanges += 1
            else:
                conflits.append(f"{l['id']} : {ancien['valeur']} ({ancien['statut']}) déjà enregistré, "
                                f"{l['valeur']} ({l['statut']}) dans {origine}")
            continue
        anterieures = [v for v in versions.get(cle(l), []) if v["version"] < l["version"]]
        precedent = max(anterieures, key=lambda v: v["version"]) if anterieures else None
        if precedent is not None and meme_valeur(precedent, l):
            inchanges += 1
            continue
        existants[l["id"]] = l
        versions.setdefault(cle(l), []).append(l)
        ajoutes += 1
    if conflits:
        sys.exit("Import interrompu, valeurs contradictoires pour une même version :\n" + "\n".join(conflits))
    return ajoutes, inchanges
