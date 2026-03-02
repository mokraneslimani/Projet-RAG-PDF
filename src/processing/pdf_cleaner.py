import re
from collections import Counter

_RE_NUM_PAGE = re.compile(r"^(page\s*)?\d+(\s*/\s*\d+)?$", re.IGNORECASE)
_RE_NUM_PAGE_FIN = re.compile(r"\b\d+\s*/\s*\d+\s*$")


def nettoyer_ligne(line: str) -> str:
    """Nettoie une ligne en conservant la structure vide/non-vide."""
    line = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", line)
    line = line.strip()
    line = re.sub(r"[ \t]+", " ", line)
    return line


def limiter_vides(texte: str, max_vides_consecutifs: int = 1) -> str:
    """Limite les lignes vides consécutives dans un texte."""
    if max_vides_consecutifs < 0:
        raise ValueError("max_vides_consecutifs doit etre >= 0")

    # Normalisation des fins de ligne.
    texte = texte.replace("\r\n", "\n").replace("\r", "\n")

    max_n = max_vides_consecutifs + 2
    remplacement = "\n" * (max_vides_consecutifs + 1)
    texte = re.sub(r"\n{" + str(max_n) + r",}", remplacement, texte)
    return texte.strip("\n")


def texte_vers_lignes(texte: str) -> list[str]:
    """Convertit un texte en lignes nettoyées en conservant les vides."""
    return [nettoyer_ligne(ligne) for ligne in texte.splitlines()]


def detecter_bruit_recurrent(
    pages_lignes: list[list[str]],
    n_haut: int = 2,
    n_bas: int = 2,
    ratio_min: float = 0.6,
) -> set[str]:
    """Détecte les lignes récurrentes dans les en-têtes et pieds de page."""
    compteur = Counter()
    nb_pages = len(pages_lignes)
    if nb_pages == 0:
        return set()

    for lignes in pages_lignes:
        lignes_non_vides = [ligne for ligne in lignes if ligne.strip() != ""]
        if not lignes_non_vides:
            continue

        haut = lignes_non_vides[:n_haut]
        # Si la page est trop courte, on ne prend pas "tout le bas" pour eviter
        # de marquer du contenu normal comme bruit recurrent.
        bas = lignes_non_vides[-n_bas:] if len(lignes_non_vides) >= n_bas else []

        for ligne in set(haut + bas):
            candidat = ligne.strip()
            if candidat:
                compteur[candidat] += 1

    seuil = max(2, int(ratio_min * nb_pages))
    return {texte for texte, nb in compteur.items() if nb >= seuil}


def filtrer_bruit_pagination(lignes: list[str], bruit_recurrent: set[str]) -> list[str]:
    """Supprime pagination et bruit récurrent, sans compacter les lignes vides."""
    lignes_filtrees = []
    for ligne in lignes:
        ligne_stripped = ligne.strip()

        if ligne_stripped == "":
            lignes_filtrees.append("")
            continue

        if _RE_NUM_PAGE.match(ligne_stripped):
            continue

        if _RE_NUM_PAGE_FIN.search(ligne_stripped):
            continue

        if ligne_stripped in bruit_recurrent:
            continue

        lignes_filtrees.append(ligne)

    return lignes_filtrees


def fusionner_titres(lignes: list[str], max_titre: int = 60) -> list[str]:
    """Fusionne un titre court avec sa première ligne de texte suivante."""
    lignes_fusionnees = []
    i = 0
    while i < len(lignes):
        ligne = lignes[i].strip()

        est_titre = (
            ligne != ""
            and len(ligne) < max_titre
            and not ligne.endswith((".", ":", "?", "!"))
        )

        if est_titre and i + 1 < len(lignes):
            j = i + 1
            while j < len(lignes) and lignes[j].strip() == "":
                j += 1

            if j < len(lignes):
                texte = lignes[j].strip()
                lignes_fusionnees.append(f"{ligne} : {texte}")
                i = j + 1
                continue

        lignes_fusionnees.append(lignes[i])
        i += 1

    return lignes_fusionnees


def lignes_vers_texte(lignes: list[str]) -> str:
    """Recompose le texte à partir d'une liste de lignes."""
    return "\n".join(lignes).strip("\n")
