"""Recherche documentaire et exploration relationnelle et temporelle.

La recherche interroge le texte plié (accents retirés) : « resonance »
retrouve « résonance ». FTS5 est utilisé quand SQLite le propose,
avec un repli par recherche textuelle simple sinon.
"""
from . import model
from .normalize import plier


def rechercher(db, requete, annee_debut=None, annee_fin=None):
    """Recherche plein texte, filtrable par période. Retourne les
    ressources triées par pertinence simple (nombre d'occurrences)."""
    terme = plier(requete)
    if not terme:
        return []
    resultats = []
    if model.fts5_disponible(db) and _fts_existe(db):
        requete_fts = " ".join(f'"{mot}"' for mot in terme.split())
        try:
            rows = db.execute(
                "SELECT ressource_id FROM recherche_fts "
                "WHERE recherche_fts MATCH ?", (requete_fts,)).fetchall()
            ids = [r[0] for r in rows]
        except Exception:
            ids = _recherche_repli(db, terme)
    else:
        ids = _recherche_repli(db, terme)
    for rid in ids:
        row = db.execute(
            "SELECT * FROM ressources WHERE id = ?", (rid,)).fetchone()
        if row is None:
            continue
        d = dict(row)
        if annee_debut is not None and (d["annee"] or 0) < annee_debut:
            continue
        if annee_fin is not None and (d["annee"] or 9999) > annee_fin:
            continue
        d["score"] = d["texte_plier"].count(terme)
        d.pop("texte_plier", None)
        d.pop("texte", None)
        resultats.append(d)
    return sorted(resultats, key=lambda d: -d["score"])


def _fts_existe(db):
    row = db.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' "
        "AND name = 'recherche_fts'").fetchone()
    return row is not None


def _recherche_repli(db, terme):
    mots = terme.split()
    ids = None
    for mot in mots:
        rows = db.execute(
            "SELECT id FROM ressources WHERE texte_plier LIKE ?",
            (f"%{mot}%",)).fetchall()
        trouves = {r[0] for r in rows}
        ids = trouves if ids is None else ids & trouves
    return sorted(ids or [])


def voisins(db, identifiant):
    """Relations directes d'une entité ou d'une ressource."""
    sorties = []
    for row in db.execute(
            "SELECT * FROM relations WHERE source_id = ? "
            "OR cible_id = ?", (identifiant, identifiant)):
        autre = (row["cible_id"] if row["source_id"] == identifiant
                 else row["source_id"])
        sorties.append({
            "relation": row["relation"],
            "autre_id": autre,
            "autre_nom": _nom(db, autre),
            "direction": ("sortante" if row["source_id"] == identifiant
                          else "entrante"),
        })
    return sorties


def _nom(db, identifiant):
    row = db.execute(
        "SELECT nom FROM entites WHERE id = ?", (identifiant,)).fetchone()
    if row:
        return row[0]
    row = db.execute(
        "SELECT titre FROM ressources WHERE id = ?",
        (identifiant,)).fetchone()
    return row[0] if row else identifiant


def frise(db):
    """Répartition des ressources par année (navigation temporelle)."""
    return {annee: n for annee, n in db.execute(
        "SELECT annee, COUNT(*) FROM ressources WHERE annee IS NOT NULL "
        "GROUP BY annee ORDER BY annee")}
