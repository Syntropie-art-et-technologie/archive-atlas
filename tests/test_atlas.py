"""Tests minimaux d'archive-atlas (spec §5.6)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from atlas import build, model, search, selections

ICI = os.path.dirname(os.path.abspath(__file__))
DATASET = os.path.join(ICI, "..", "data", "dataset.json")

PETIT = {
    "entites": [
        {"id": "ART-01", "type": "artiste", "nom": "Anaïs Perrot"},
        {"id": "EXP-01", "type": "exposition",
         "nom": "Territoires résonants (2024)"},
    ],
    "ressources": [
        {"id": "OEUV-001", "type": "oeuvre",
         "titre": "Installation — résonance n° 1",
         "description": "Pièce sonore.", "createur": "Anaïs Perrot",
         "annee": 2024, "lieu": "La Traverse des Brumes",
         "sujets": "résonance", "droits": "libre",
         "provenance": "Fonds Traverse",
         "texte": "Notice sur la résonance des corps."},
        {"id": "OEUV-002", "type": "oeuvre",
         "titre": "Sculpture — matière n° 2",
         "description": "Sculpture.", "createur": "Anaïs Perrot",
         "annee": 2019, "lieu": "La Traverse des Brumes",
         "sujets": "matière", "droits": "restreint",
         "provenance": "Fonds Traverse", "texte": "Notice matière."},
        {"id": "OEUV-003", "type": "oeuvre",
         "titre": "Dessin — signal n° 3",
         "description": "Dessin.", "createur": "Anaïs Perrot",
         "annee": 2024, "lieu": "La Traverse des Brumes",
         "sujets": "signal", "droits": "inconnu",
         "provenance": "Fonds Traverse", "texte": "Notice signal."},
    ],
    "relations": [
        {"source_id": "OEUV-001", "cible_id": "ART-01",
         "relation": "a_pour_createur"},
        {"source_id": "OEUV-001", "cible_id": "EXP-01",
         "relation": "presentee_dans"},
    ],
}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = model.ouvrir(os.path.join(self.tmp.name, "test.db"))
        self.rapport = build.construire(self.db, PETIT)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()


class TestRecherche(Base):
    def test_indexation_complete(self):
        self.assertEqual(self.rapport["ressources"], 3)
        self.assertEqual(self.rapport["references_manquantes"], [])
        resultats = search.rechercher(self.db, "notice")
        self.assertEqual(len(resultats), 3)

    def test_recherche_sans_accent(self):
        resultats = search.rechercher(self.db, "resonance")
        self.assertEqual([r["id"] for r in resultats], ["OEUV-001"])

    def test_filtre_temporel(self):
        resultats = search.rechercher(self.db, "notice",
                                      annee_debut=2024, annee_fin=2024)
        self.assertEqual({r["id"] for r in resultats},
                         {"OEUV-001", "OEUV-003"})

    def test_relation_inexistante_signalee(self):
        dataset = json_copie(PETIT)
        dataset["relations"].append(
            {"source_id": "OEUV-001", "cible_id": "EXP-99",
             "relation": "presentee_dans"})
        db2 = model.ouvrir(os.path.join(self.tmp.name, "test2.db"))
        try:
            rapport = build.construire(db2, dataset)
            self.assertEqual(len(rapport["references_manquantes"]), 1)
            self.assertEqual(rapport["references_manquantes"][0]
                             ["identifiant_absent"], "EXP-99")
            self.assertEqual(rapport["relations_inserees"], 2)
        finally:
            db2.close()

    def test_reconstruction_index_resultats_stables(self):
        avant = [r["id"] for r in search.rechercher(self.db, "resonance")]
        model.creer_index(self.db)
        apres = [r["id"] for r in search.rechercher(self.db, "resonance")]
        self.assertEqual(avant, apres)


class TestDroitsEtSelections(Base):
    def _selection_complete(self):
        sid = selections.creer_selection(self.db, "Test")
        for rid in ("OEUV-001", "OEUV-002", "OEUV-003"):
            selections.ajouter(self.db, sid, rid)
        return sid

    def test_export_public_exclut_restreint_et_inconnu(self):
        sid = self._selection_complete()
        resultat = selections.exporter(self.db, sid, public=True)
        self.assertEqual(resultat["nb_exportees"], 1)
        exclues = {e["id"]: e["droits"]
                   for e in resultat["exclues_droits"]}
        self.assertEqual(exclues, {"OEUV-002": "restreint",
                                   "OEUV-003": "inconnu"})

    def test_export_conserve_references_et_metadonnees(self):
        sid = self._selection_complete()
        resultat = selections.exporter(self.db, sid, public=True)
        import json as _json
        items = _json.loads(resultat["json"])
        self.assertEqual(items[0]["id"], "OEUV-001")
        self.assertEqual(items[0]["provenance"], "Fonds Traverse")
        self.assertIn("OEUV-001", resultat["csv"])


class TestCorpusReel(unittest.TestCase):
    def test_volumes_du_corpus(self):
        dataset = build.charger_dataset(DATASET)
        types_entites = {}
        for e in dataset["entites"]:
            types_entites[e["type"]] = types_entites.get(e["type"], 0) + 1
        types_ressources = {}
        for r in dataset["ressources"]:
            types_ressources[r["type"]] = \
                types_ressources.get(r["type"], 0) + 1
        self.assertEqual(types_entites, {"artiste": 40,
                                         "exposition": 25,
                                         "institution": 20})
        self.assertEqual(types_ressources, {"oeuvre": 120,
                                            "document": 100,
                                            "image": 80,
                                            "audiovisuel": 30})
        self.assertEqual(len(dataset["relations"]), 600)

    def test_corpus_sans_reference_manquante(self):
        tmp = tempfile.TemporaryDirectory()
        db = model.ouvrir(os.path.join(tmp.name, "corpus.db"))
        try:
            dataset = build.charger_dataset(DATASET)
            rapport = build.construire(db, dataset)
            self.assertEqual(rapport["references_manquantes"], [])
            self.assertEqual(rapport["relations_inserees"], 600)
            resultats = search.rechercher(db, "résonance")
            self.assertGreater(len(resultats), 50)
        finally:
            db.close()
            tmp.cleanup()


def json_copie(obj):
    import copy
    return copy.deepcopy(obj)


if __name__ == "__main__":
    unittest.main()
