"""Pliage de texte pour une recherche insensible aux accents."""
import re
import unicodedata


def plier(texte):
    if texte is None:
        return ""
    texte = unicodedata.normalize("NFKD", str(texte))
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", texte.lower()).strip()
