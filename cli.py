#!/usr/bin/env python3
"""Interface en ligne de commande d'archive-atlas.

    python data/generate_dataset.py
    python cli.py --db atlas.db build data/dataset.json
    python cli.py --db atlas.db search résonance
    python cli.py --db atlas.db search resonance --debut 2022 --fin 2024
    python cli.py --db atlas.db entity OEUV-001
    python cli.py --db atlas.db timeline
    python cli.py --db atlas.db selection new "Futurs possibles"
    python cli.py --db atlas.db selection add 1 OEUV-001
    python cli.py --db atlas.db selection export 1 sortie
    python cli.py --db atlas.db web
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from atlas import build, model, search, selections

ICI = os.path.dirname(os.path.abspath(__file__))


def main(argv=None):
    p = argparse.ArgumentParser(prog="archive-atlas")
    p.add_argument("--db", default="archive-atlas.db")
    sous = p.add_subparsers(dest="cmd", required=True)

    s = sous.add_parser("build")
    s.add_argument("dataset")
    s = sous.add_parser("search")
    s.add_argument("terme")
    s.add_argument("--debut", type=int)
    s.add_argument("--fin", type=int)
    s = sous.add_parser("entity")
    s.add_argument("id")
    sous.add_parser("timeline")
    sous.add_parser("stats")
    s = sous.add_parser("selection")
    s.add_argument("action", choices=["new", "add", "export"])
    s.add_argument("arguments", nargs="+")
    sous.add_parser("web")

    args = p.parse_args(argv)
    db = model.ouvrir(args.db)
    try:
        if args.cmd == "build":
            dataset = build.charger_dataset(args.dataset)
            rapport = build.construire(db, dataset)
            print(json.dumps(rapport, ensure_ascii=False, indent=2))
        elif args.cmd == "search":
            resultats = search.rechercher(db, args.terme, args.debut,
                                          args.fin)
            print(f"{len(resultats)} résultat(s) pour « {args.terme} »")
            for r in resultats[:20]:
                print(f"  {r['id']} [{r['type']}] {r['titre']} "
                      f"({r['annee']}) droits={r['droits']}")
        elif args.cmd == "entity":
            voisins = search.voisins(db, args.id)
            print(f"{len(voisins)} relation(s) pour {args.id}")
            for v in voisins:
                print(f"  {v['relation']} -> {v['autre_id']} "
                      f"{v['autre_nom']} ({v['direction']})")
        elif args.cmd == "timeline":
            for annee, n in search.frise(db).items():
                print(f"{annee} : {'#' * n} {n}")
        elif args.cmd == "stats":
            print(json.dumps(build.statistiques(db),
                             ensure_ascii=False, indent=2))
        elif args.cmd == "selection":
            if args.action == "new":
                sid = selections.creer_selection(db, args.arguments[0])
                print(f"sélection créée : id {sid}")
            elif args.action == "add":
                selections.ajouter(db, int(args.arguments[0]),
                                   args.arguments[1])
                print("ressource ajoutée")
            elif args.action == "export":
                sid = int(args.arguments[0])
                dossier = args.arguments[1]
                resultat = selections.exporter(db, sid, public=True)
                os.makedirs(dossier, exist_ok=True)
                with open(os.path.join(dossier, "selection.json"), "w",
                          encoding="utf-8") as f:
                    f.write(resultat["json"])
                with open(os.path.join(dossier, "selection.csv"), "w",
                          encoding="utf-8") as f:
                    f.write(resultat["csv"])
                print(f"{resultat['nb_exportees']} ressources exportées, "
                      f"{len(resultat['exclues_droits'])} exclues pour "
                      f"droits non libres : {resultat['exclues_droits']}")
        elif args.cmd == "web":
            chemin = os.path.join(ICI, "web", "atlas.html")
            with open(chemin, "w", encoding="utf-8") as f:
                f.write(_html_atlas(db))
            print(f"Atlas web écrit : {chemin}")
    finally:
        db.close()
    return 0


def _html_atlas(db):
    ressources = []
    for row in db.execute(
            "SELECT id, type, titre, annee, droits FROM ressources "
            "ORDER BY annee, id"):
        ressources.append(dict(row))
    entites = [dict(r) for r in db.execute("SELECT * FROM entites")]
    relations = [dict(r) for r in db.execute("SELECT * FROM relations")]
    donnees = json.dumps({"ressources": ressources, "entites": entites,
                          "relations": relations}, ensure_ascii=False)
    return """<!DOCTYPE html>
<html lang="fr">
<head><meta charset="utf-8">
<title>archive-atlas — Syntropie</title>
<style>body{font-family:system-ui,sans-serif;margin:2rem;background:#0b0e13;
color:#e8ecf1}input{padding:.4rem;width:20rem}li{margin:.2rem 0}
a{color:#7ab3ff}</style></head>
<body>
<h1>archive-atlas — La Traverse des Brumes, 2018-2027</h1>
<p>Atlas relationnel et temporel d'une mémoire institutionnelle fictive.
Un démonstrateur de <a href="https://syntropie.netlify.app">Syntropie</a>
— syntropie.art@gmail.com</p>
<input id="q" type="search" placeholder="Rechercher (ex. résonance)"
 aria-label="Rechercher dans l'atlas">
<p id="compte"></p>
<ul id="resultats"></ul>
<div id="detail"></div>
<script>
const DATA = """ + donnees + """;
const parId = {};
DATA.ressources.forEach(r => parId[r.id] = {nom: r.titre});
DATA.entites.forEach(e => parId[e.id] = {nom: e.nom});
const pli = s => s.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase();
const q = document.getElementById('q');
const ul = document.getElementById('resultats');
const compte = document.getElementById('compte');
const detail = document.getElementById('detail');
function afficher(liste) {
  compte.textContent = liste.length + ' ressource(s)';
  ul.innerHTML = '';
  liste.slice(0, 60).forEach(r => {
    const li = document.createElement('li');
    const a = document.createElement('a');
    a.href = '#'; a.textContent = r.id + ' — ' + r.titre + ' (' + r.annee + ')';
    a.onclick = ev => { ev.preventDefault(); montrer(r.id); };
    li.appendChild(a);
    ul.appendChild(li);
  });
}
function montrer(id) {
  const rels = DATA.relations.filter(x => x.source_id === id || x.cible_id === id);
  detail.innerHTML = '<h2>' + id + ' — ' + parId[id].nom + '</h2>' +
    rels.map(x => {
      const autre = x.source_id === id ? x.cible_id : x.source_id;
      return '<p>' + x.relation + ' → ' + autre + ' — ' +
        (parId[autre] ? parId[autre].nom : autre) + '</p>';
    }).join('');
}
q.addEventListener('input', () => {
  const terme = pli(q.value);
  afficher(DATA.ressources.filter(r =>
    pli(r.titre).includes(terme) || pli(r.type).includes(terme)));
});
afficher(DATA.ressources);
</script>
</body></html>
"""


if __name__ == "__main__":
    raise SystemExit(main())
