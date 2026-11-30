# IPTV France One — static site (GitHub + Vercel)

Plain HTML, CSS and JS. No WordPress, no database. Vercel serves the files as they are.

## Folder
- `index.html` + one folder per page (`tarifs/`, `meilleur-iptv-france/`, `chaines/`, `installation/`, `faq/`, legal pages)
- `sitemap.xml`, `robots.txt`, `404.html`, `vercel.json` (`cleanUrls: true`)
- `site-config.json` is the ONLY place for the brand, domain, prices, counts and WhatsApp number
- `tools/build.py` regenerates every page from `site-config.json`
- `.vercelignore` keeps `tools/`, the config and the briefs off the live site

## Change the brand, a price or the WhatsApp number
1. Edit `site-config.json`
2. Run `python3 tools/build.py`
3. Commit and push. Vercel redeploys on its own.

## Deploy (first time)
1. On github.com create a new empty repo (for example `iptv-france`)
2. In this folder:
   ```
   git init -b main
   git add .
   git commit -m "IPTV France One site"
   git remote add origin https://github.com/<your-account>/iptv-france.git
   git push -u origin main
   ```
3. On vercel.com: Add New → Project → import the repo. Framework preset: **Other**. No build command, output directory: root. Click Deploy.
4. The site goes live on `*.vercel.app`. Connect the domain only when you are ready.

## Before going live
- The WhatsApp number in `site-config.json` (33612345678) looks like a placeholder. Replace it with the real one.
- The legal pages contain `[À compléter par le propriétaire]` markers (company name, address, payment methods, refund terms).
- The reviews sections hold empty placeholders. Add only real customer reviews (search for `REVIEW PLACEHOLDER` in `tools/build.py`).
