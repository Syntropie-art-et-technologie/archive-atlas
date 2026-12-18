"""Sélections documentaires et exports, sous contrôle des droits.

Règle de diffusion : l'export public ne contient que les ressources
au statut de droits « libre ». Les ressources « restreint » ou
« inconnu » sont bloquées par défaut — un statut inconnu ne vaut
jamais autorisation.
"""
import csv
import io
import json
from datetime import datetime, timezone


class ErreurDroits(Exception):
    pass


def creer_selection(db, nom):
    cur = db.execute(
        "INSERT INTO selections (nom, cree_le) VALUES (?,?)",
        (nom, datetime.now(timezone.utc).isoformat(timespec="seconds")))
    db.commit()
    return cur.lastrowid


def ajouter(db, selection_id, ressource_id):
    row = db.execute(
        "SELECT id FROM ressources WHERE id = ?",
        (ressource_id,)).fetchone()
    if row is None:
        raise ValueError(f"ressource {ressource_id} introuvable")
    db.execute(
        "INSERT OR IGNORE INTO selection_items (selection_id,"
        " ressource_id) VALUES (?,?)", (selection_id, ressource_id))
    db.commit()


def contenu(db, selection_id):
    rows = db.execute(
        "SELECT r.* FROM ressources r JOIN selection_items s "
        "ON s.ressource_id = r.id WHERE s.selection_id = ? ORDER BY r.id",
        (selection_id,)).fetchall()
    sorties = []
    for row in rows:
        d = dict(row)
        d.pop("texte_plier", None)
        sorties.append(d)
    return sorties


def exporter(db, selection_id, public=True):
    """Exporte une sélection (JSON + CSV). En mode public, les
    ressources non libres sont exclues et signalées."""
    items = contenu(db, selection_id)
    exclues = []
    if public:
        gardes = []
        for item in items:
            if item["droits"] == "libre":
                gardes.append(item)
            else:
                exclues.append({"id": item["id"],
                                "droits": item["droits"]})
        items = gardes
    champs = ["id", "type", "titre", "createur", "annee", "lieu",
              "sujets", "droits", "provenance"]
    tampon = io.StringIO()
    w = csv.DictWriter(tampon, fieldnames=champs)
    w.writeheader()
    for item in items:
        w.writerow({c: item.get(c) or "" for c in champs})
    return {
        "json": json.dumps(items, ensure_ascii=False, indent=2),
        "csv": tampon.getvalue(),
        "nb_exportees": len(items),
        "exclues_droits": exclues,
    }
