---
# EXEMPLE DE FORMAT — ne jamais publier ce fichier (draft: true, et son nom commence par « _ »).
# Pour un vrai article : copiez ce fichier en content/blog/<slug>.md, remplacez chaque valeur,
# mettez draft: false, ajoutez l'image dans assets/blog/, puis lancez python3 tools/build.py.
title: Titre de l'article avec le mot-clé principal
slug: titre-de-l-article
description: Meta description unique de 70 à 165 caractères qui donne envie de cliquer et contient le mot-clé principal.
keyword: mot-clé principal
secondary_keywords: [mot-clé secondaire un, mot-clé secondaire deux]
category: Guides
date: 2026-12-18
updated: 2026-12-18
image: /assets/blog/titre-de-l-article.webp
image_alt: mot-clé principal : description fidèle de ce que montre la photo
excerpt: Résumé de une ou deux phrases affiché sur la carte de la page /blog/.
draft: true
---
Paragraphe d'introduction : il annonce le sujet et utilise le **mot-clé principal** une fois, naturellement.

## Premier intertitre (H2)

Un paragraphe simple. Les liens internes pointent vers des pages qui existent, par exemple [nos tarifs](/tarifs/) ou le [guide d'installation](/installation/).

### Sous-partie (H3, toujours sous un H2)

- Un point de liste
- Un autre point avec du **gras**
- Un lien officiel uniquement, par exemple [VLC](https://www.videolan.org/vlc/)

## Deuxième intertitre (H2)

1. Première étape
2. Deuxième étape
3. Troisième étape

> Une citation ou un conseil mis en avant.

Paragraphe de conclusion. Pas de tableau de prix, pas de FAQ, pas de numéro de téléphone : le bloc « Voir les tarifs » + « Essai gratuit 24 h » est ajouté automatiquement en fin d'article.
