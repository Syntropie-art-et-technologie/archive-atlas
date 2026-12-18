#!/usr/bin/env python3
"""Génère le corpus fictif de La Traverse des Brumes, 2018-2027.

Volumes (spec §5.5) : 40 artistes, 120 œuvres, 25 expositions,
20 institutions partenaires, 100 documents, 80 images, 30 notices
audiovisuelles, 600 relations. Les 80 miniatures sont des SVG
originaux générés (palette Syntropie : noir et bleus).
"""
import json
import os
import random

ICI = os.path.dirname(os.path.abspath(__file__))
MINIATURES = os.path.join(ICI, "thumbnails")
rng = random.Random(4027)

ARTISTES = [
    "Anaïs Perrot", "Karim Belaïd", "Sofia Lindqvist", "Tomás Rivera",
    "Inès Fabre", "Jonas Weber", "Marta Kowalczyk", "Léa Charpentier",
    "Omar Haddad", "Nina Petrova", "Hugo Lambert", "Awa Diallo",
    "Petr Novak", "Clara Fontaine", "Yanis Roche", "Elif Yilmaz",
    "Marc Aubert", "Ruth Kaminsky", "Diego Fuentes", "Sara Benali",
    "Paul Verdier", "Mina Kessler", "Antoine Roche", "Lena Fischer",
    "Ravi Menon", "Chloé Barbier", "Igor Sokolov", "Emma Laurent",
    "Noor Haddad", "Felix Braun", "Camille Roy", "Anders Lind",
    "Yuki Tanabe", "Olga Sorokina", "Pablo Herrera", "Greta Weiss",
    "Samir Khalil", "Alice Vasseur", "Bruno Cattaneo", "Ingrid Holm",
]
EXPOS_CURATED = [
    (2018, "Géographies de la lumière", "Art et perception"),
    (2020, "Organismes intermittents", "Art et biologie"),
    (2022, "Les machines sensibles", "Cybernétique"),
    (2024, "Territoires résonants", "Art sonore et cartographie"),
    (2026, "Écologies de la mémoire", "Archives et environnement"),
    (2027, "Matières instables", "Art, science et technologie"),
]
EXPOS_TITRES = [
    "Champs magnétiques", "Le pli des choses", "Signaux faibles",
    "Matière et mémoire", "Horizons partagés", "Les eaux dormantes",
    "Fréquences communes", "Ateliers du vent", "Corps conducteurs",
    "La nuit des capteurs", "Jardins de données", "Seuils",
    "Les archives chantent", "Topographies douces", "Reliefs",
    "Circuits ouverts", "Le temps des spores", "Marées intérieures",
    "Points de bascule",
]
INSTITUTIONS = [
    "Musée des Ondes", "Centre d'art du Canal", "Fondation Hélia",
    "Université des Arts Appliqués", "Bibliothèque municipale de Lyon",
    "Festival Traversées", "Galerie Parallèle", "Maison des Sciences",
    "Théâtre du Levant", "Centre de recherche Sonoris", "FRAC Exemple",
    "École des Beaux-Arts de Rennes", "Planétarium du Jardin",
    "Association Rives", "Institut de Mécanique Poétique",
    "Galerie Nord", "Centre culturel Lisière", "Fondation Matière",
    "Résidence des Forges", "Observatoire des Pratiques",
]
SUJETS = ["résonance", "cartographie", "cybernétique", "son",
          "lumière", "mémoire", "écologie", "machine", "perception",
          "territoire", "signal", "matière"]
TYPES_OEUVRES = ["installation", "dessin génératif", "pièce sonore",
                 "sculpture", "vidéo", "photographie", "performance",
                 "dispositif interactif"]
DROITS = (["libre"] * 5 + ["restreint"] * 3 + ["inconnu"] * 2)


def svg_miniature(n):
    rng_local = random.Random(1000 + n)
    cercles = []
    for _ in range(5):
        cx = rng_local.randint(10, 90)
        cy = rng_local.randint(10, 60)
        r = rng_local.randint(4, 22)
        bleu = rng_local.choice(["#2b6cb0", "#3182ce", "#63b3ed", "#90cdf4"])
        cercles.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" '
            f'stroke="{bleu}" stroke-width="1.5" opacity="0.8"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="100" '
            'height="70" viewBox="0 0 100 70">'
            '<rect width="100" height="70" fill="#0b0e13"/>'
            + "".join(cercles) + "</svg>\n")


def main():
    os.makedirs(MINIATURES, exist_ok=True)
    entites, ressources, relations = [], [], []

    for i, nom in enumerate(ARTISTES, 1):
        entites.append({"id": f"ART-{i:02d}", "type": "artiste",
                        "nom": nom})
    expos = list(EXPOS_CURATED)
    for k, titre in enumerate(EXPOS_TITRES):
        expos.append((2018 + (k % 10), titre, "Programme Traverse"))
    for i, (annee, titre, theme) in enumerate(expos, 1):
        entites.append({"id": f"EXP-{i:02d}", "type": "exposition",
                        "nom": f"{titre} ({annee})"})
    for i, nom in enumerate(INSTITUTIONS, 1):
        entites.append({"id": f"INS-{i:02d}", "type": "institution",
                        "nom": nom})

    def droits():
        return DROITS[rng.randrange(len(DROITS))]

    # Œuvres
    for i in range(1, 121):
        artiste = ARTISTES[(i - 1) % 40]
        expo_idx = (i - 1) % 25
        annee = expos[expo_idx][0]
        sujet = SUJETS[i % len(SUJETS)]
        type_oeuvre = TYPES_OEUVRES[i % len(TYPES_OEUVRES)]
        ressources.append({
            "id": f"OEUV-{i:03d}", "type": "oeuvre",
            "titre": f"{type_oeuvre.capitalize()} — {sujet} n° {i}",
            "description": f"Œuvre de {type_oeuvre} explorant {sujet}, "
                           f"présentée dans {expos[expo_idx][1]}.",
            "createur": artiste, "annee": annee,
            "lieu": "La Traverse des Brumes",
            "sujets": f"{sujet}; {expos[expo_idx][2]}",
            "droits": droits(),
            "provenance": "Fonds La Traverse des Brumes",
            "texte": f"Notice de l'œuvre {i} : {type_oeuvre} autour de "
                     f"{sujet} et de la résonance entre corps, machines "
                     f"et organismes.",
        })
        relations.append({"source_id": f"OEUV-{i:03d}",
                          "cible_id": f"ART-{(i - 1) % 40 + 1:02d}",
                          "relation": "a_pour_createur"})
        relations.append({"source_id": f"OEUV-{i:03d}",
                          "cible_id": f"EXP-{expo_idx + 1:02d}",
                          "relation": "presentee_dans"})
    # Documents
    for i in range(1, 101):
        expo_idx = (i - 1) % 25
        sujet = SUJETS[(i + 3) % len(SUJETS)]
        ressources.append({
            "id": f"DOC-{i:03d}", "type": "document",
            "titre": f"Document {i} — {expos[expo_idx][1]}",
            "description": "Texte de production, correspondance ou "
                           "compte rendu lié à l'exposition.",
            "createur": "La Traverse des Brumes",
            "annee": expos[expo_idx][0],
            "lieu": "Archives Traverse",
            "sujets": sujet, "droits": droits(),
            "provenance": "Archives administratives Traverse",
            "texte": f"Document d'archive {i} : préparation, budgets, "
                     f"médiation et traces de l'exposition "
                     f"{expos[expo_idx][1]} ; mention de {sujet} et de "
                     f"résonance documentaire.",
        })
        relations.append({"source_id": f"DOC-{i:03d}",
                          "cible_id": f"EXP-{expo_idx + 1:02d}",
                          "relation": "documente"})
        if i <= 60:
            relations.append({"source_id": f"DOC-{i:03d}",
                              "cible_id": f"OEUV-{i:03d}",
                              "relation": "concerne"})
    # Images (+ miniatures SVG)
    for i in range(1, 81):
        nom_fichier = f"img-{i:03d}.svg"
        with open(os.path.join(MINIATURES, nom_fichier), "w",
                  encoding="utf-8") as f:
            f.write(svg_miniature(i))
        ressources.append({
            "id": f"IMG-{i:03d}", "type": "image",
            "titre": f"Vue d'atelier {i}",
            "description": "Illustration originale générée pour "
                           "l'atlas (SVG), champ de résonance.",
            "createur": ARTISTES[(i + 7) % 40],
            "annee": 2018 + (i % 10),
            "lieu": "La Traverse des Brumes",
            "sujets": "résonance; visualisation",
            "droits": droits(),
            "provenance": f"data/thumbnails/{nom_fichier}",
            "texte": f"Image {i} : cercles concentriques, champ de "
                     f"résonance graphique.",
        })
        relations.append({"source_id": f"IMG-{i:03d}",
                          "cible_id": f"OEUV-{i:03d}",
                          "relation": "illustre"})
    # Audiovisuels
    for i in range(1, 31):
        expo_idx = (i * 3) % 25
        ressources.append({
            "id": f"AV-{i:02d}", "type": "audiovisuel",
            "titre": f"Captation {i} — {expos[expo_idx][1]}",
            "description": "Notice audiovisuelle : captation de "
                           "l'exposition, durée et conditions de "
                           "projection.",
            "createur": "La Traverse des Brumes",
            "annee": expos[expo_idx][0],
            "lieu": "La Traverse des Brumes",
            "sujets": "captation; exposition", "droits": droits(),
            "provenance": "Fonds audiovisuel Traverse",
            "texte": f"Captation vidéo {i} de l'exposition "
                     f"{expos[expo_idx][1]}.",
        })
        relations.append({"source_id": f"AV-{i:02d}",
                          "cible_id": f"EXP-{expo_idx + 1:02d}",
                          "relation": "projete_dans"})
    # Relations institutionnelles et entre œuvres
    for i in range(1, 26):
        relations.append({"source_id": f"EXP-{i:02d}",
                          "cible_id": f"INS-{(i - 1) % 20 + 1:02d}",
                          "relation": "accueillie_par"})
    for i in range(1, 41):
        relations.append({"source_id": f"ART-{i:02d}",
                          "cible_id": f"INS-{(i * 2 - 1) % 20 + 1:02d}",
                          "relation": "en_residence_chez"})
    for i in range(1, 26):
        relations.append({"source_id": f"OEUV-{i:03d}",
                          "cible_id": f"OEUV-{i + 40:03d}",
                          "relation": "repond_a"})

    dataset = {"entites": entites, "ressources": ressources,
               "relations": relations}
    chemin = os.path.join(ICI, "dataset.json")
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=1)
    print(f"Dataset généré : {len(entites)} entités, "
          f"{len(ressources)} ressources, {len(relations)} relations, "
          f"80 miniatures SVG -> {chemin}")


if __name__ == "__main__":
    main()
