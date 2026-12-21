# AGENTS.md — IPTV France One (instructions permanentes pour Codex)

Site : **IPTV France One** — https://iptvfranceone.com · repo `degitalwork00-eng/iptv-france-one`, branche `main`.
Site statique généré par `tools/build.py`. Vercel déploie automatiquement chaque push sur `main` (aucune autre étape).

Ta seule mission dans ce repo : **publier des articles de blog**. Tout le reste est hors de ton périmètre.

## 1. Ce que tu as le droit de modifier

- `content/blog/<slug>.md` : un nouvel article (ou la correction d'un article existant si on te le demande).
- `content/blog/planning.csv` : uniquement la colonne `statut` de la ligne que tu viens de publier.
- `assets/blog/<slug>.webp` (ou `.jpg` / `.png`) : l'image de cet article.
- Les fichiers générés par `python3 tools/build.py` (`blog/`, `sitemap.xml`, et les pages réécrites à l'identique). Tu ne les édites jamais à la main.

**Interdit sans l'accord explicite de Walid** : modifier les prix ou les formules, les pages légales, `site-config.json`, `tools/build.py`, `keywords.csv`, le CSS, le JS, les pages existantes, `vercel.json`, `CLAUDE.md`, ce fichier ; faire un force-push ; réécrire l'historique ; supprimer un article publié.

## 2. Publier un article : étapes

1. Vérifie que tu es dans le bon repo : `site-config.json` doit contenir `"brand": "IPTV France One"` et `"domain": "iptvfranceone.com"`. Sinon, arrête-toi.
2. `git pull` sur `main`.
3. Copie `content/blog/_exemple-article.md` vers `content/blog/<slug>.md` et remplis tous les champs (format ci-dessous). Mets `draft: false`.
4. Ajoute l'image dans `assets/blog/` (règles images ci-dessous).
5. Fais les contrôles manuels de la section 5.
6. Lance `python3 tools/build.py`. Si le build affiche « BLOG : publication bloquée », corrige les points listés. Si tu ne peux pas les corriger sans enfreindre une règle, **arrête-toi et signale-le** : ne publie pas.
7. Vérifie le diff (`git status`, `git diff --stat`) : seuls doivent changer ton article, son image, `blog/`, `sitemap.xml`, `tools/lastmod.json` (dates du sitemap, mises à jour par le build) et les pages réécrites à l'identique (les autres pages ne changent que si l'article est lié). Si une autre modification apparaît, arrête-toi et signale-la.
8. Un article = un commit. Message : `Blog : <titre de l'article>`. Puis `git push origin main` (jamais `--force`).
9. Après ~90 s, ouvre `https://iptvfranceone.com/blog/<slug>/` et `https://iptvfranceone.com/blog/` : les deux doivent répondre 200 et afficher l'article ; `https://iptvfranceone.com/sitemap.xml` doit le lister.

## 3. Format d'un article (`content/blog/<slug>.md`)

```
---
title: Titre de l'article (le seul H1)
slug: titre-de-l-article          # = nom du fichier sans .md ; minuscules, chiffres, tirets
description: Meta description unique, 70 à 165 caractères.
keyword: mot-clé principal
secondary_keywords: [secondaire un, secondaire deux]   # exactement 2
category: Guides                  # ex. Guides, Installation, Sport, Actualités
date: 2026-12-18                  # AAAA-MM-JJ, date de publication
updated: 2026-12-18               # AAAA-MM-JJ, >= date
image: /assets/blog/titre-de-l-article.webp
image_alt: mot-clé principal : description fidèle de la photo
excerpt: Une ou deux phrases pour la carte de /blog/.
draft: false
---
Texte en Markdown simple.
```

Markdown accepté : paragraphes, `## H2`, `### H3`, listes `- ` ou `1. `, `> citation`, `**gras**`, `*italique*`, `[lien](url)`.
Pas de `# H1` (le titre est le seul H1), pas de `####`, pas de tableau, pas de HTML, pas de section FAQ.
Le premier intertitre est un `##`. Le CTA de fin (« Voir les tarifs » + « Essai gratuit 24 h » WhatsApp) et les articles liés sont ajoutés automatiquement : ne les écris pas.

## 4. Ce que le build vérifie tout seul (et bloque si c'est faux)

Champs présents ; slug valide = nom du fichier ; dates valides ; titre, slug et meta description uniques sur tout le site ; mot-clé principal et secondaires absents de `keywords.csv` et des autres articles ; exactement 2 mots-clés secondaires ; mot-clé principal présent 1 à 5 fois dans le texte visible (titre + corps) ; `image_alt` contient le mot-clé principal ; image présente dans `assets/blog/`, JPG/PNG/WebP, 600 Ko max ; pas de H1 dans le texte, hiérarchie H2 > H3 ; pas de tableau, pas de FAQ ; aucun numéro ni lien WhatsApp dans l'article ; aucune mention CB / American Express / multi-écrans ; liens internes vers des pages qui existent ; pas de lien vers iptvsmarters.com ni vers une app Google Play autre que TiviMate.

## 5. Ce que tu dois vérifier toi-même avant de publier

- Le sujet, le titre et le mot-clé ne font pas doublon avec une page du site (`/`, `/meilleur-iptv-france/`, `/tarifs/`, `/installation/`, `/chaines/`, `/faq/`, `/appareils/`), avec `keywords.csv` ou avec un autre article.
- 1 mot-clé principal + 2 secondaires, jamais répétés d'une page à l'autre.
- Texte 100 % original : rien de copié du blog Blogger de Walid, de ses autres sites ou d'un site tiers.
- Image : photo réelle, **sans logo ni texte lisible**, jamais déjà utilisée sur un autre site de Walid ; si le sujet est le sport, football européen uniquement ; `image_alt` = mot-clé principal + description fidèle de ce que montre la photo. Format conseillé : WebP 1200 × 675, nom de fichier = slug.
- Liens internes utiles vers les pages du site (ex. `/tarifs/`, `/installation/`, `/appareils/`), sans bourrage.

## 6. Jamais inventer

Pas d'avis clients, pas de prix, pas de nombres de chaînes ou de films, pas d'horaires de support inventés. Si l'article parle du service, reprends **exactement** :

- IPTV France Premium : 14,99 € (1 mois), 24,99 € (3 mois), 34,99 € (6 mois), 49,99 € (12 mois), qualité HD & Full HD.
- IPTV France Diamond 4K : 34,99 € (3 mois), 44,99 € (6 mois), 59,99 € (12 mois), qualité 4K.
- 22 000+ chaînes, 50 000+ films et séries, 1 écran par formule, 99 % uptime.
- Support WhatsApp 24h/7j ; essai gratuit 24 h via WhatsApp (sans carte bancaire) ; remboursement 100 % le 1er mois, 50 % le 2e mois.
- Paiement : Visa, Mastercard, Stripe, PayPal, Wise, Taptap Send.
- Jamais : offre multi-écrans payante, CB / Carte Bancaire ou American Express comme moyen de paiement, numéro de téléphone écrit en clair.

## 7. Lecteurs IPTV : liens officiels uniquement

- Smart IPTV : https://siptv.app/
- IBO Player : https://iboplayer.com/
- TiviMate : https://play.google.com/store/apps/details?id=ar.tvplayer.tv
- VLC : https://www.videolan.org/vlc/
- IPTV Smarters Pro n'est pas sur Google Play : ne jamais lier une copie Play Store ni iptvsmarters.com. Si besoin, seulement la page officielle https://getiptvsmarters.com/download.
- Smart IPTV et IBO Player demandent une activation payante séparée : le dire si tu les cites.

## 8. Si un contrôle échoue

Arrête-toi, ne commit pas, ne push pas, et explique à Walid ce qui bloque (le message exact du build ou le contrôle manuel en échec).

## 9. « Article du jour » (planning)

Quand Walid écrit « article du jour » (ou te demande l'article suivant) :
1. Ouvre `content/blog/planning.csv` (séparateur `;`). Prends la **première ligne dont le statut est `à faire`**.
2. Utilise **exactement** son `keyword` et ses 2 `secondary_keywords`, sa `category`, et son `angle`. Ne change pas de sujet.
3. Dans le texte, mets **au moins un lien** vers `page_a_soutenir` avec le texte `ancre_du_lien` (c'est la page que l'article doit faire monter dans Google). Ajoute 1 ou 2 autres liens internes utiles, pas plus.
4. Publie en suivant les sections 2 à 8 (article + image + build + contrôles). **Push directement sur `main`**, jamais de nouvelle branche ni de pull request.
5. Dans **le même commit**, remplace le statut de la ligne par `publié AAAA-MM-JJ https://iptvfranceone.com/blog/<slug>/`.
6. Attends ~90 s, vérifie que l'URL répond 200 et que l'article est dans `https://iptvfranceone.com/sitemap.xml`.
7. Ta réponse finale à Walid : **le lien de l'article**, rien d'autre d'important à lire. Il demandera l'indexation dans Search Console.

Un seul article par demande. Si toutes les lignes sont publiées, dis-le à Walid au lieu d'inventer un sujet. Si un contrôle échoue, arrête-toi (section 8) et laisse le statut à `à faire`.
