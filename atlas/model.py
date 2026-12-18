"""Modèle de données de l'atlas : entités, ressources, relations.

Métadonnées inspirées de Dublin Core (title, creator, date, type,
subject, rights, source) — sans revendiquer une conformité exhaustive
aux standards (voir README, limites).
"""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS entites (
    id TEXT PRIMARY KEY,
    type TEXT NOT NULL,
    nom TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ressources (
    id TEXT PRIMARY KEY,
    type TEXT NOT NULL,
    titre TEXT NOT NULL,
    description TEXT DEFAULT '',
    createur TEXT DEFAULT '',
    annee INTEGER,
    lieu TEXT DEFAULT '',
    sujets TEXT DEFAULT '',
    droits TEXT NOT NULL DEFAULT 'inconnu',
    provenance TEXT DEFAULT '',
    texte TEXT DEFAULT '',
    texte_plier TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS relations (
    source_id TEXT NOT NULL,
    cible_id TEXT NOT NULL,
    relation TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_relations_source ON relations(source_id);
CREATE INDEX IF NOT EXISTS idx_relations_cible ON relations(cible_id);
CREATE TABLE IF NOT EXISTS selections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    cree_le TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS selection_items (
    selection_id INTEGER NOT NULL REFERENCES selections(id),
    ressource_id TEXT NOT NULL,
    UNIQUE(selection_id, ressource_id)
);
"""

TYPES_ENTITES = ("artiste", "exposition", "institution")
TYPES_RESSOURCES = ("oeuvre", "document", "image", "audiovisuel")
STATUTS_DROITS = ("libre", "restreint", "inconnu")


def ouvrir(chemin):
    db = sqlite3.connect(chemin)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.commit()
    return db


def fts5_disponible(db):
    try:
        db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS _fts_test "
                   "USING fts5(x)")
        db.execute("DROP TABLE IF EXISTS _fts_test")
        db.commit()
        return True
    except sqlite3.Error:
        return False


def creer_index(db):
    """(Re)construit l'index de recherche FTS5 si disponible."""
    if fts5_disponible(db):
        db.execute("DROP TABLE IF EXISTS recherche_fts")
        db.execute(
            "CREATE VIRTUAL TABLE recherche_fts USING fts5("
            "ressource_id UNINDEXED, contenu)")
        db.execute(
            "INSERT INTO recherche_fts (ressource_id, contenu) "
            "SELECT id, texte_plier FROM ressources")
        db.commit()
        return "fts5"
    return "repli-texte-simple"
