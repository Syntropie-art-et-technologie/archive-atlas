# archive-atlas — archives intelligentes, atlas relationnel et temporel

*Un projet du laboratoire public de [Syntropie](https://syntropie.netlify.app), agence de production et d'ingénierie culturelle — Paris.*
*Contact : syntropie.art@gmail.com · GitHub : [Syntropie-art-et-technologie](https://github.com/Syntropie-art-et-technologie)*

---

## Français

### Ce que démontre ce projet

La demande systémique n° 4 du classement Syntropie 2027 — **gestion des connaissances et archives intelligentes** (90/100) : transformer dix années de production dispersée en une mémoire institutionnelle consultable à travers ses documents, personnes, projets, œuvres, lieux et temporalités.

Il prolonge l'agent documentaire et la cartographie relationnelle du laboratoire : le nouveau système organise et enrichit le corpus lui-même, documente ses droits et relie ses formes médiatiques.

### Fonctionnalités

1. **Catalogue multimédia** — œuvres, documents textuels, images et notices audiovisuelles réunis dans un même modèle (métadonnées inspirées de Dublin Core : titre, créateur, date, type, sujets, droits, provenance).
2. **Enrichissement des métadonnées** — auteurs, dates, lieux, catégories, mots-clés et droits associés à chaque ressource.
3. **Recherche documentaire** — plein texte insensible aux accents (SQLite FTS5, avec repli par recherche textuelle simple) : « resonance » retrouve « résonance ».
4. **Cartographie relationnelle** — 600 relations entre artistes, œuvres, expositions et institutions, explorables dans les deux sens.
5. **Navigation temporelle** — frise 2018-2027 et filtres par période.
6. **Provenance et droits** — origine et conditions d'utilisation de chaque ressource ; l'export public **bloque par défaut** les statuts « restreint » et « inconnu ».
7. **Sélections** — constitution de sélections documentaires et export JSON/CSV avec références et métadonnées conservées.

La construction valide le graphe : toute relation pointant vers un identifiant absent est **signalée dans le rapport**, jamais ignorée en silence.

### Architecture

```
archive-atlas/
├── atlas/
│   ├── model.py      # schéma SQLite, index FTS5
│   ├── build.py      # construction de l'index + validation des relations
│   ├── search.py     # recherche, voisins, frise temporelle
│   ├── selections.py # sélections et exports sous contrôle des droits
│   └── normalize.py  # pliage des accents
├── cli.py            # build / search / entity / timeline / selection / web
├── api.py            # API HTTP optionnelle (FastAPI)
├── data/
│   ├── generate_dataset.py
│   ├── dataset.json        # corpus fictif 2018-2027
│   └── thumbnails/         # 80 miniatures SVG originales générées
├── web/atlas.html    # explorateur autonome généré par la CLI
├── tests/            # 9 tests unitaires (unittest)
└── RESULTATS.md
```

### Utilisation

Aucune dépendance pour le cœur (Python 3.10+, bibliothèque standard) :

```bash
python data/generate_dataset.py
python cli.py --db demo.db build data/dataset.json
python cli.py --db demo.db search résonance
python cli.py --db demo.db entity OEUV-001
python cli.py --db demo.db timeline
python cli.py --db demo.db selection new "Futurs possibles"
python cli.py --db demo.db selection add 1 OEUV-001
python cli.py --db demo.db selection export 1 sortie
python cli.py --db demo.db web        # explorateur web/atlas.html
python -m unittest discover -s tests
```

Le corpus représente dix années d'activités fictives de **La Traverse des Brumes** : 40 artistes, 120 œuvres, 25 expositions (dont « Géographies de la lumière », 2018, et « Matières instables », 2027), 20 institutions partenaires, 100 documents, 80 images, 30 notices audiovisuelles, 600 relations — zéro référence manquante, vérifié par les tests. Résultats réels dans `RESULTATS.md`.

### Écarts par rapport à la spécification initiale

- L'explorateur web est en **HTML/CSS/JavaScript natif avec SVG** plutôt qu'en p5.js : zéro dépendance, cohérent avec le démonstrateur dataviz-resonance du laboratoire.
- La recherche sémantique, prévue comme extension facultative dans la spécification, n'est pas incluse ; la recherche textuelle accentuée constitue le socle.
- L'arborescence du dépôt a été construite localement : la spécification d'origine ne la fournissait pas.

### Limites

Le démonstrateur travaille sur des ressources déjà numérisées. Les métadonnées s'inspirent de standards documentaires sans revendiquer une conformité exhaustive. Les statuts de droits sont renseignés par des personnes habilitées. Le projet ne garantit aucune conservation numérique à long terme ; les projets patrimoniaux complexes peuvent demander un archiviste ou un documentaliste.

### Applications commerciales

C'est le socle de l'offre **Syntropie Archives intelligentes** : retrouver en quelques secondes toutes les expositions ayant mobilisé une technologie, les artistes associés, les documents de production et les partenaires historiques d'une institution. L'indicateur suivi est le temps nécessaire pour retrouver une ressource. Les budgets de la spécification d'origine sont des estimations à vérifier : syntropie.art@gmail.com.

---

## English

### What this project demonstrates

Systemic demand #4 in Syntropie's 2027 ranking — **knowledge management and intelligent archives** (90/100): turning ten years of scattered production into an institutional memory searchable across its documents, people, projects, works, places and timelines.

### Features

Multimedia catalogue (works, text documents, images, audiovisual records) with Dublin Core-inspired metadata; full-text search insensitive to accents (SQLite FTS5 with a plain-text fallback); a relational graph of 600 relations among artists, works, exhibitions and institutions; temporal navigation over 2018–2027; provenance and rights on every resource — public export **blocks "restricted" and "unknown" rights by default**; curated selections exported as JSON/CSV with references and metadata preserved. Index construction validates the graph: any relation pointing to a missing identifier is reported, never silently dropped.

### Usage

Standard library only (Python 3.10+):

```bash
python data/generate_dataset.py
python cli.py --db demo.db build data/dataset.json
python cli.py --db demo.db search résonance
python cli.py --db demo.db entity OEUV-001
python -m unittest discover -s tests  # 9 tests, all passing
```

The corpus is the fictional ten-year archive of **La Traverse des Brumes**: 40 artists, 120 works, 25 exhibitions, 20 partner institutions, 100 documents, 80 images, 30 audiovisual records, 600 relations — with zero missing references, verified by the test suite. An optional FastAPI layer (`api.py`) and a generated standalone web explorer (`web/atlas.html`) are included. Real outputs in `RESULTATS.md`.

### Limitations and deviations

The web explorer uses native HTML/CSS/JavaScript with SVG instead of p5.js (zero dependencies). Semantic search, an optional extension in the original specification, is not included; accent-insensitive text search is the foundation. Metadata follows documentary standards without claiming exhaustive conformance, and the demonstrator provides no long-term digital preservation guarantee.

### Commercial applications

The foundation of the **Syntropie Archives intelligentes** offer: retrieving, in seconds, every exhibition that used a given technology, its artists, production documents and historical partners. Contact: syntropie.art@gmail.com · https://syntropie.netlify.app
