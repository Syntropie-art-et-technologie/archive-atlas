# Résultats d'exécution — archive-atlas

Exécutions réelles du 18 décembre 2026 (Python 3.12.3).

## Tests unitaires

```
$ python3 -m unittest discover -s tests
Ran 9 tests in 0.086s
OK
```

9 tests : indexation complète, recherche sans accents (« resonance »
retrouve « résonance »), filtre temporel, relation inexistante
signalée au rapport de construction, reconstruction de l'index à
résultats stables, export public excluant les statuts « restreint »
et « inconnu », export conservant références et métadonnées,
volumes du corpus réel, corpus réel sans référence manquante.

## Démonstration sur le corpus fictif (2018-2027)

```
$ python3 data/generate_dataset.py
85 entités, 330 ressources, 600 relations, 80 miniatures SVG

$ python3 cli.py --db demo.db build data/dataset.json
entites 85, ressources 330, relations_inserees 600,
references_manquantes [], mode_index fts5

$ python3 cli.py --db demo.db search résonance
300 résultat(s) — œuvres, documents, images et captations confondus

$ python3 cli.py --db demo.db entity OEUV-001
5 relation(s) : a_pour_createur -> ART-01 Anaïs Perrot ;
presentee_dans -> EXP-01 Géographies de la lumière (2018) ;
repond_a -> OEUV-041 ; concerne <- DOC-001 ; illustre <- IMG-001

$ python3 cli.py --db demo.db timeline
2018:39 2019:28 2020:38 2021:29 2022:37
2023:27 2024:39 2025:27 2026:37 2027:29

$ sélection « Futurs possibles » : OEUV-001 + OEUV-002
export public : 1 ressource exportée, 1 exclue
(OEUV-002, droits « inconnu » — bloquée par défaut)

$ python3 cli.py --db demo.db web
Atlas web écrit : web/atlas.html (explorateur autonome)
```

## API FastAPI (test de fumée, environnement virtuel)

```
GET /search?q=resonance          -> 200, 300 résultats
GET /resources/OEUV-001/neighbors -> 200, 5 relations
GET /timeline                     -> 200, 10 années
```
