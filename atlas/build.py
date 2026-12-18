"""Construction de l'index de l'atlas depuis le jeu de données JSON.

La construction valide les relations : toute relation pointant vers
un identifiant absent est signalée dans le rapport, jamais ignorée
en silence.
"""
import json

from . import model
from .normalize import plier


def charger_dataset(chemin):
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def construire(db, dataset):
    """Insère entités, ressources et relations. Retourne un rapport."""
    db.executescript(
        "DELETE FROM relations; DELETE FROM ressources; "
        "DELETE FROM entites;")
    ids_connus = set()
    for entite in dataset.get("entites", []):
        db.execute(
            "INSERT INTO entites (id, type, nom) VALUES (?,?,?)",
            (entite["id"], entite["type"], entite["nom"]))
        ids_connus.add(entite["id"])
    for ressource in dataset.get("ressources", []):
        texte = " ".join([
            ressource.get("titre", ""), ressource.get("description", ""),
            ressource.get("createur", ""), ressource.get("sujets", ""),
            ressource.get("texte", "")])
        db.execute(
            "INSERT INTO ressources (id, type, titre, description,"
            " createur, annee, lieu, sujets, droits, provenance, texte,"
            " texte_plier) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (ressource["id"], ressource["type"], ressource["titre"],
             ressource.get("description", ""),
             ressource.get("createur", ""),
             ressource.get("annee"), ressource.get("lieu", ""),
             ressource.get("sujets", ""),
             ressource.get("droits", "inconnu"),
             ressource.get("provenance", ""), ressource.get("texte", ""),
             plier(texte)))
        ids_connus.add(ressource["id"])
    relations_inserees = 0
    references_manquantes = []
    for relation in dataset.get("relations", []):
        for cote in ("source_id", "cible_id"):
            if relation[cote] not in ids_connus:
                references_manquantes.append(
                    {"relation": relation, "identifiant_absent":
                     relation[cote]})
        if (relation["source_id"] in ids_connus
                and relation["cible_id"] in ids_connus):
            db.execute(
                "INSERT INTO relations (source_id, cible_id, relation)"
                " VALUES (?,?,?)",
                (relation["source_id"], relation["cible_id"],
                 relation["relation"]))
            relations_inserees += 1
    db.commit()
    mode_index = model.creer_index(db)
    return {
        "entites": len(dataset.get("entites", [])),
        "ressources": len(dataset.get("ressources", [])),
        "relations_inserees": relations_inserees,
        "references_manquantes": references_manquantes,
        "mode_index": mode_index,
    }


def statistiques(db):
    stats = {}
    for type_, n in db.execute(
            "SELECT type, COUNT(*) FROM entites GROUP BY type"):
        stats[f"entites_{type_}"] = n
    for type_, n in db.execute(
            "SELECT type, COUNT(*) FROM ressources GROUP BY type"):
        stats[f"ressources_{type_}"] = n
    stats["relations"] = db.execute(
        "SELECT COUNT(*) FROM relations").fetchone()[0]
    stats["par_annee"] = {
        annee: n for annee, n in db.execute(
            "SELECT annee, COUNT(*) FROM ressources "
            "WHERE annee IS NOT NULL GROUP BY annee ORDER BY annee")}
    return stats
