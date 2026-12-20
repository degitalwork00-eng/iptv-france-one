# -*- coding: utf-8 -*-
"""
Static site generator for the IPTV site.
Every brand / price / count / WhatsApp value comes from ../site-config.json.
Change site-config.json, then run:  python3 tools/build.py
Output: static HTML at the repo root (index.html + one folder per page).

Live site (custom domain on Vercel, auto-deploys from main): https://iptvfranceone.com
(also stored as "live_url" in site-config.json; check it after every push)
Vercel URL serving the same build: https://iptv-france-one.vercel.app
"""
import json, os, html, urllib.parse, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, "site-config.json"), encoding="utf-8"))

B = C["brand"]
DOMAIN = C["domain"]
BASE = "https://" + DOMAIN
CH = C["channels"]
VOD = C["vod"]
UP = C["uptime"]
CUR = C["currency"]
WA = "".join(ch for ch in str(C["whatsapp"]) if ch.isdigit())
WA_DISPLAY = C.get("whatsapp_display") or "+" + WA
TAGLINE = (C.get("tagline") or "").strip()  # shown under the homepage H1 when not empty
LANG = C.get("language", "fr")
TODAY = datetime.date.today().isoformat()


# ---------------------------------------------------------------- helpers
def esc(t):
    return html.escape(str(t), quote=False).replace('"', "&quot;")


def money(v):
    return ("%.2f" % v).replace(".", ",") + " " + CUR


def plans(tier):
    return sorted([p for p in C["plans"] if p["name"] == tier], key=lambda p: p["months"])


def plan(tier, months):
    for p in C["plans"]:
        if p["name"] == tier and p["months"] == months:
            return p
    return None


TIERS = []
for p in C["plans"]:
    if p["name"] not in TIERS:
        TIERS.append(p["name"])

ALL_PRICES = [p["price"] for p in C["plans"]]
MIN_PRICE = min(ALL_PRICES)
TWELVE = [p for p in C["plans"] if p["months"] == 12]
MIN_12 = min(p["price"] for p in TWELVE) if TWELVE else MIN_PRICE


def months_label(m):
    return "%d mois" % m


def money_plain(v):
    """Price with a normal space (for <title>)."""
    return ("%.2f" % v).replace(".", ",") + " " + CUR


def count_fr(v):
    """'22000+' -> '22 000+' (French thousands separator, for <title>)."""
    digits = "".join(c for c in str(v) if c.isdigit())
    rest = str(v)[len(digits):] if str(v).startswith(digits) else ""
    return "{:,}".format(int(digits)).replace(",", " ") + rest if digits else str(v)


def wa(msg):
    return "https://wa.me/%s?text=%s" % (WA, urllib.parse.quote(msg))


PLAN_PREFIX = C.get("plan_prefix", "").strip()


def plan_title(tier):
    """Display name of a plan family (card titles, tier headings, offers, order messages)."""
    return ("%s %s" % (PLAN_PREFIX, tier)).strip()


def wa_plan(p):
    return wa("Bonjour, je souhaite commander l'abonnement %s %s (%s) sur %s."
              % (plan_title(p["name"]), months_label(p["months"]), money(p["price"]), B))


WA_TRIAL = wa("Bonjour, je souhaite l'essai gratuit 24h de %s. Mon appareil : " % B)
WA_INFO = wa("Bonjour, j'ai une question sur %s." % B)
WA_LIST = wa("Bonjour, pouvez-vous m'envoyer la liste complète des chaînes de %s ?" % B)
WA_HELP = wa("Bonjour, mon IPTV ne fonctionne plus. Mon appareil et mon lecteur : ")


CAP_800 = {"1679840861056-75a41a01fe88", "1577979749830-f1d742b96791"}  # heavy at 1200 -> max 800
CUR_PAGE = None   # set before each page body is built (used for page-specific alt texts)
ALT = {}          # (page, image key) -> alt text containing that page's primary keyword
SIZES_DEFAULT = "(max-width: 900px) 100vw, 560px"
ALT.update({
    ('/', 'projector'): 'France IPTV : grand écran mural allumé dans un salon sombre, idéal pour films et séries',
    ('/', 'stadium'): 'France IPTV : une mère et ses deux filles rient devant l’écran avec du pop-corn',
    ('/', 'tv_cabinet'): 'France IPTV : salon moderne avec grand canapé gris et écran pour toute la famille',
    ('/', 'phone_night'): 'France IPTV : public d’un concert levant son smartphone sous les projecteurs',
    ('/meilleur-iptv-france/', 'auditorium'): 'Couple sur un canapé avec un bol de pop-corn, devant le meilleur IPTV pour leurs soirées télé',
    ('/meilleur-iptv-france/', 'servers'): 'Téléviseur allumé dans une pièce sombre aux lumières violettes : le meilleur IPTV reste stable',
    ('/meilleur-iptv-france/', 'phone_night'): 'Public d’un concert filmant au smartphone : testez le meilleur IPTV gratuitement pendant 24 h',
    ('/tarifs/', 'remote_hand'): 'Femme allongée avec un bol de pop-corn et une télécommande, grâce à son abonnement IPTV 12 mois',
    ('/tarifs/', 'tv_cabinet'): 'Salon moderne avec canapé gris et grand écran, idéal pour un abonnement IPTV 12 mois',
    ('/chaines/', 'crowd'): 'Liste chaîne IPTV : match de football de nuit sous les projecteurs d’un stade',
    ('/chaines/', 'stadium'): 'Liste chaîne IPTV : une mère et ses filles rient devant l’écran avec du pop-corn',
    ('/installation/', 'tv_cabinet'): 'Salon moderne avec canapé gris et grand écran, prêt pour l’application Smart IPTV',
    ('/installation/', 'android'): 'Personne sur un canapé, télécommande en main, pour lancer Smart IPTV ou un lecteur Android',
    ('/installation/', 'phone_sil'): 'Télécommande pointée vers un téléviseur allumé pour saisir son code dans Smart IPTV',
    ('/appareils/', 'screen_room'): 'IPTV sur tous vos appareils : un stade de football plein, à suivre en direct où que vous soyez',
    ('/appareils/', 'tv_cabinet'): 'IPTV sur tous vos appareils : salon moderne avec grand écran, comme une Smart TV Samsung',
    ('/appareils/', 'remote_hand'): 'IPTV sur tous vos appareils : femme détendue avec pop-corn et télécommande devant sa Smart TV',
    ('/appareils/', 'phone_night'): 'IPTV sur tous vos appareils : smartphone levé pendant un concert, comme sur iPhone ou iPad',
    ('/appareils/', 'android'): 'IPTV sur tous vos appareils : personne sur un canapé, télécommande en main',
    ('/appareils/', 'phone_sil'): 'IPTV sur tous vos appareils : télécommande pointée vers un téléviseur allumé',
    ('/faq/', 'cables'): 'Salle de cinéma comble devant l’écran : si votre IPTV ne fonctionne plus, voici les solutions',
    ('/faq/', 'datacenter'): 'Box internet et câble Ethernet à vérifier quand votre IPTV ne fonctionne plus',
    ('/faq/', 'phone_night'): 'Public filmant un concert au smartphone : si votre IPTV ne fonctionne plus, testez notre essai',
})


def unsplash(pid, w, h=None):
    h = h or round(w * 2 / 3)
    return "https://images.unsplash.com/photo-%s?w=%d&h=%d&q=80&auto=format&fit=crop" % (pid, w, h)


def img(pid, alt, cls="", eager=False, sizes=SIZES_DEFAULT):
    key = next((k for k, v in I.items() if v == pid), None)
    alt = ALT.get((CUR_PAGE, key), alt)
    widths = [480, 800] if pid in CAP_800 else [480, 800, 1200]
    w = widths[-1]
    srcset = ", ".join("%s %dw" % (unsplash(pid, x), x) for x in widths)
    load = ' loading="eager" fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
    return ('<img src="%s" srcset="%s" sizes="%s" alt="%s" width="%d" height="%d"%s%s>'
            % (unsplash(pid, w), srcset, sizes, esc(alt), w, round(w * 2 / 3),
               ' class="%s"' % cls if cls else "", load))


# Real Unsplash photos, chosen by section topic (dark / cinematic mood)
I = {
    "screen_room": "1522778119026-d647f0596c20",  # packed football stadium
    "home_split":  "1461151304267-38535e780c79",   # modern living room, big TV (homepage split hero)
    "projector": "1679840861056-75a41a01fe88",  # dark lounge with a large wall screen (portrait, max 800)
    "auditorium": "1555041469-10ba46e6c62e",  # couple on a sofa with a bowl of popcorn
    "stadium": "1665827491450-c6f329f2285c",  # mother and two daughters laughing, popcorn, projector
    "crowd": "1431324155629-1a6deb1dec8d",  # football match at night under a floodlight
    "remote_tv":   "1649731929606-cb8a84d7006e",   # person holding a remote in front of a TV
    "remote_hand": "1521967906867-14ec9d64bee8",  # woman lying down with popcorn and a remote
    "remote_table":"1538131587570-641359811581",   # remote control in front of a television
    "tv_cabinet": "1789381565458-73e4c3a76c18",  # bright modern living room, big grey sofa, screen
    "phone_night": "1501281668745-f7f57925c3b4",  # concert crowd, smartphone raised under stage lights
    "phone_sil": "1560169897-fc0cdbdfa4d5",  # hand pointing a remote at a lit TV
    "android": "1535103493571-33a69ff35a89",  # person on a sofa holding a remote
    "servers": "1577979749830-f1d742b96791",  # TV glowing in a dark purple-lit room (portrait, max 800)
    "cables": "1517604931442-7e0c8ed2963c",  # full cinema audience
    "datacenter":  "1606904825846-647eb07f5be2",   # home Wi-Fi router with ethernet cable (FAQ)
}

NAV = [
    ("/", "Accueil"),
    ("/meilleur-iptv-france/", "Meilleur IPTV"),
    ("/tarifs/", "Tarifs"),
    ("/chaines/", "Chaînes"),
    ("/installation/", "Installation"),
    ("/faq/", "FAQ"),
    ("/blog/", "Blog"),
]
LEGAL = [
    ("/mentions-legales/", "Mentions légales"),
    ("/cgv/", "Conditions générales de vente"),
    ("/confidentialite/", "Politique de confidentialité"),
    ("/remboursement/", "Politique de remboursement"),
]

CSS = r"""
:root{--bg:#07080b;--bg2:#0c0e14;--card:#12151d;--card2:#171b25;--line:#242a39;--txt:#eef0f5;--mut:#a4abbb;--blue:#0055A4;--white:#FFFFFF;--red:#EF4135;--btn-red:#D92D20;--btn-red-rgb:217,45,32;--blue-t:#4C88BF;--blue-rgb:0,85,164;--red-rgb:239,65,53;--tricolore:linear-gradient(90deg,var(--blue) 0 33.34%,var(--white) 33.34% 66.67%,var(--red) 66.67% 100%);--acc:var(--red);--acc2:var(--blue-t);--ok:var(--blue-t);--r:18px}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{background:var(--bg);color:var(--txt);font:16px/1.65 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;overflow-x:hidden}
img{max-width:100%;display:block}
a{color:var(--acc2);text-decoration:none}a:hover{text-decoration:underline}
h1,h2,h3{font-family:Sora,Inter,system-ui,sans-serif;line-height:1.15;letter-spacing:-.02em}
h1{font-size:clamp(2rem,5.4vw,3.6rem);font-weight:800}
h2{font-size:clamp(1.6rem,3.6vw,2.4rem);font-weight:750;margin-bottom:.6em}
h3{font-size:1.15rem;font-weight:700;margin-bottom:.4em}
p+p{margin-top:.8em}
.wrap{width:100%;max-width:1160px;margin:0 auto;padding:0 20px}
.sec{padding:76px 0}.sec.alt{background:var(--bg2)}
.kicker{display:inline-block;color:var(--acc2);font-weight:700;font-size:.8rem;letter-spacing:.14em;text-transform:uppercase;margin-bottom:.8em}
.lead{color:var(--mut);font-size:1.08rem;max-width:760px}
.mut{color:var(--mut)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:.5em;padding:.9em 1.4em;border-radius:999px;font-weight:700;border:1px solid transparent;transition:transform .15s,box-shadow .15s,background .15s;text-decoration:none!important;text-align:center}
.btn:hover{transform:translateY(-2px)}
.btn-p{background:var(--btn-red);color:var(--white);box-shadow:0 10px 30px -10px rgba(var(--btn-red-rgb),.65)}
.btn-s{background:var(--blue);color:var(--white);box-shadow:0 10px 30px -10px rgba(var(--blue-rgb),.8)}
.btn-g{background:rgba(255,255,255,.06);border-color:var(--line);color:var(--txt)}
.btn-wa{background:var(--btn-red);color:var(--white)}
.btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}
/* header */
.hd{position:sticky;top:0;z-index:50;background:rgba(7,8,11,.82);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px)}
.hd::after{content:"";position:absolute;left:0;right:0;bottom:-3px;height:3px;background:var(--red)}
.hd .wrap{display:flex;align-items:center;justify-content:space-between;height:66px;gap:16px}
.logo{font-family:Sora,sans-serif;font-weight:800;font-size:1.15rem;color:var(--txt)!important;white-space:nowrap;text-decoration:none!important}
.logo span{color:var(--acc)}
.nav{display:flex;gap:4px;align-items:center}
.nav a{color:var(--mut);padding:8px 12px;border-radius:10px;font-weight:600;font-size:.94rem;text-decoration:none}
.nav a:hover,.nav a[aria-current]{color:var(--txt);background:rgba(255,255,255,.06)}
.nav .btn{padding:.6em 1.1em;margin-left:8px;color:#fff}
.burger{display:none;background:none;border:1px solid var(--line);color:var(--txt);border-radius:10px;width:44px;height:40px;font-size:1.2rem;cursor:pointer}
@media(min-width:921px) and (max-width:1060px){.nav{gap:2px}.nav a{padding:8px 8px;font-size:.9rem}}
@media(max-width:920px){.burger{display:block}.nav{position:absolute;top:69px;left:0;right:0;flex-direction:column;align-items:stretch;background:#0a0c11;border-bottom:1px solid var(--line);padding:12px 20px 20px;display:none}.nav.open{display:flex}.nav a{padding:12px}.nav .btn{margin:8px 0 0}}
/* hero */
.hero{position:relative;min-height:min(86vh,760px);display:flex;align-items:flex-end;overflow:hidden;isolation:isolate}
.hero>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2;filter:saturate(.9) brightness(.62)}
.hero::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(7,8,11,.35) 0%,rgba(7,8,11,.55) 45%,var(--bg) 100%),radial-gradient(80% 60% at 15% 80%,rgba(var(--blue-rgb),.22),transparent 70%)}
.hero .wrap{padding-top:120px;padding-bottom:64px}
.hero p.lead{color:#cfd3dd;margin-top:18px}
.hero.sm{min-height:min(62vh,560px)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:38px;max-width:880px}
.stat{background:rgba(18,21,29,.72);border:1px solid var(--line);border-radius:14px;padding:14px 16px;backdrop-filter:blur(6px)}
.stat b{display:block;font-family:Sora,sans-serif;font-size:1.45rem;color:#fff}
.stat span{color:var(--mut);font-size:.86rem}
@media(max-width:700px){.stats{grid-template-columns:repeat(2,1fr)}}
/* grids & cards */
.g2{display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:center}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
@media(max-width:900px){.g2{grid-template-columns:1fr;gap:28px}.g3{grid-template-columns:1fr}.g4{grid-template-columns:repeat(2,1fr)}}
@media(max-width:480px){.g4{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:24px}
.card p{color:var(--mut)}
.ico{width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:rgba(var(--red-rgb),.14);color:var(--acc);font-size:1.3rem;margin-bottom:14px}
.ph{border-radius:var(--r);overflow:hidden;border:1px solid var(--line);aspect-ratio:16/10;background:var(--card)}
.ph img{width:100%;height:100%;object-fit:cover;filter:brightness(.85) saturate(.95)}
.list{list-style:none;margin-top:16px}
.list li{padding-left:28px;position:relative;margin:.5em 0;color:var(--mut)}
.list li::before{content:"✓";position:absolute;left:0;color:var(--ok);font-weight:800}
/* pricing */
.tier-h{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:8px;margin:34px 0 14px}
.tier-h h3{font-size:1.35rem;margin:0}
.prices{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.pricing-glass{background:radial-gradient(55% 45% at 12% 28%,rgba(var(--blue-rgb),.24),transparent 70%),radial-gradient(45% 40% at 92% 78%,rgba(var(--red-rgb),.14),transparent 70%)}
.pc{position:relative;background:rgba(255,255,255,.045);-webkit-backdrop-filter:blur(16px) saturate(140%);backdrop-filter:blur(16px) saturate(140%);border:1px solid rgba(255,255,255,.13);border-radius:22px;padding:30px 22px 22px;display:flex;flex-direction:column;box-shadow:0 24px 60px -30px rgba(0,0,0,.85),inset 0 1px 0 rgba(255,255,255,.07)}
.pc.hl{background:rgba(var(--blue-rgb),.18);border-color:rgba(76,136,191,.7);box-shadow:0 28px 70px -30px rgba(var(--blue-rgb),.75),inset 0 1px 0 rgba(255,255,255,.1)}
@media(min-width:901px){.pc.hl{transform:translateY(-6px)}}
.pc .tag{position:absolute;top:-12px;left:22px;background:var(--btn-red);color:var(--white);font-size:.74rem;font-weight:800;padding:4px 10px;border-radius:999px;text-transform:uppercase;letter-spacing:.06em}
.pc .dur{color:var(--mut);font-weight:600}
.pc .amt{font-family:Sora,sans-serif;font-size:2.5rem;font-weight:800;margin:6px 0 2px;letter-spacing:-.02em}
.pc .pm{color:#8ab8e6;font-weight:600;font-size:.92rem}
.pc ul{list-style:none;margin:16px 0 20px;flex:1}
.pc li{color:#c9ced9;font-size:.93rem;padding:4px 0 4px 24px;position:relative}
.pc li::before{content:"✓";position:absolute;left:0;color:var(--ok)}
.pc .pc-cta{text-align:center;margin-top:auto}
.pc .btn-slim{display:inline-flex;width:auto;padding:.62em 1.45em;font-size:.95rem;gap:.5em;transition:transform .18s,box-shadow .18s,filter .18s}
.pc .btn-slim svg{width:1.15em;height:1.15em;fill:currentColor;flex:none}
.pc .btn-slim:hover{transform:translateY(-2px);filter:brightness(1.07);box-shadow:0 14px 30px -12px rgba(var(--btn-red-rgb),.8)}
.payrow{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px 12px;margin-top:16px;min-height:20px}
.payrow span{display:inline-flex;align-items:center;height:20px}
.payrow img{display:block;opacity:.92}
.payrow .tts{height:20px;padding:0 7px;border:1px solid rgba(255,255,255,.55);border-radius:5px;color:#fff;font-size:.68rem;font-weight:700;line-height:18px;letter-spacing:.02em;white-space:nowrap}
.ft .paysec{border-top:1px solid var(--line);margin-top:34px;padding-top:22px;text-align:center}
.ft .paysec p{margin:0 0 10px;color:#c9ced9;font-weight:600;font-size:.9rem}
.ft .paysec .payrow{margin-top:0}
@media(prefers-reduced-motion:reduce){.pc .btn-slim,.pc .btn-slim:hover{transition:none;transform:none}}
/* tables */
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:var(--r);-webkit-overflow-scrolling:touch}
table{width:100%;border-collapse:collapse;min-width:520px}
th,td{padding:14px 16px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
th{background:var(--card2);font-family:Sora,sans-serif;font-size:.92rem}
td{color:var(--mut)}tr:last-child td{border-bottom:0}
td b{color:var(--txt)}
/* steps */
.steps{counter-reset:s;display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.step{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:26px}
.step::before{counter-increment:s;content:counter(s);display:grid;place-items:center;width:42px;height:42px;border-radius:50%;background:var(--btn-red);color:#fff;font-weight:800;font-family:Sora,sans-serif;margin-bottom:14px}
.step p{color:var(--mut)}
@media(max-width:900px){.steps{grid-template-columns:1fr}}
/* devices */
.dev{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.dev span,.dev a{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:8px 14px;font-weight:600;font-size:.92rem}
.dev a{color:var(--txt);text-decoration:none;transition:border-color .15s,background .15s}.dev a:hover{border-color:var(--acc2);background:var(--card2);text-decoration:none}
.anchor{scroll-margin-top:84px}
.dev a.dl{display:inline-flex;align-items:center;gap:8px}.dev a.dl small{font-size:.68rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--acc2)}
.dev a.dl small::before{content:"↓ "}
.ol{margin:12px 0 0 1.2em;color:var(--mut)}.ol li{margin:.45em 0;padding-left:4px}
/* reviews */
.rv{border:1px dashed var(--line);border-radius:var(--r);padding:26px;color:var(--mut);background:rgba(255,255,255,.015);min-height:120px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:.95rem}
/* faq */
.faq{max-width:860px}
.faq details{background:var(--card);border:1px solid var(--line);border-radius:14px;margin-bottom:10px;overflow:hidden}
.faq summary{cursor:pointer;padding:18px 52px 18px 20px;font-weight:700;list-style:none;position:relative}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";position:absolute;right:20px;top:50%;transform:translateY(-50%);font-size:1.4rem;color:var(--acc2)}
.faq details[open] summary::after{content:"–"}
.faq .ans{padding:0 20px 20px;color:var(--mut)}
/* cta band */
.cta{position:relative;overflow:hidden;border-radius:24px;border:1px solid var(--line);isolation:isolate;padding:56px 36px}
.cta>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2;filter:brightness(.4)}
.cta::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,rgba(7,8,11,.92),rgba(7,8,11,.45))}
.cta p{color:#cfd3dd;max-width:620px}
@media(max-width:600px){.cta{padding:40px 22px}}
.prose{max-width:820px}
.prose h2{margin-top:1.6em}.prose h3{margin-top:1.3em}
.prose p,.prose li{color:var(--mut)}
.prose ul,.prose ol{margin:.8em 0 .8em 1.3em}
.note{border-left:3px solid var(--acc2);background:rgba(var(--blue-rgb),.10);padding:14px 18px;border-radius:0 12px 12px 0;color:var(--mut);margin-top:18px}
.crumb{font-size:.86rem;color:var(--mut);margin-bottom:14px}.crumb a{color:var(--mut)}
/* footer */
.ft{position:relative;padding:56px 0 30px;background:#05060a;margin-top:0}
.ft .cols{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:30px}
.ft h3{font-family:Sora,sans-serif;font-size:1rem;font-weight:700;line-height:1.65;letter-spacing:normal;margin:0 0 12px}
.ft a{display:block;color:var(--mut);padding:3px 0}
/* footer WhatsApp button: straight, normal button padding, WhatsApp green */
.ft a.btn-ft{display:inline-flex;align-items:center;gap:.6em;padding:1em 2em;border-radius:999px;background:#25D366;color:#052e16;font-size:1.05rem;font-weight:800;text-decoration:none;box-shadow:0 12px 28px -14px rgba(37,211,102,.75);transition:transform .18s,box-shadow .18s,filter .18s}
.ft a.btn-ft svg{width:1.4em;height:1.4em;fill:#052e16;flex:none}
.ft a.btn-ft:hover{transform:translateY(-2px);filter:brightness(1.05);box-shadow:0 16px 32px -14px rgba(37,211,102,.9);text-decoration:none}
.ft p{color:var(--mut);font-size:.93rem}
.ft .bar{display:flex;flex-wrap:wrap;gap:10px 22px;border-top:1px solid var(--line);margin-top:34px;padding-top:20px;color:var(--mut);font-size:.85rem}
@media(max-width:800px){.ft .cols{grid-template-columns:1fr}}
.wa-f{position:fixed;right:18px;bottom:18px;z-index:60;width:60px;height:60px;border-radius:50%;background:#25D366;display:grid;place-items:center;box-shadow:0 10px 26px -6px rgba(0,0,0,.6),0 4px 14px -4px rgba(37,211,102,.55);transition:transform .18s}
.wa-f::before{content:"";position:absolute;inset:0;border-radius:50%;background:rgba(37,211,102,.55);z-index:-1;pointer-events:none;animation:waring 2.6s ease-out infinite}
.wa-f:hover{transform:scale(1.06)}
.wa-f svg{width:34px;height:34px;fill:#052e16}
@keyframes waring{0%{transform:scale(1);opacity:.7}70%,100%{transform:scale(1.5);opacity:0}}
/* primary CTAs: soft glow pulse + shine sweep every few seconds. The shine runs along the top and bottom edges only (masked out behind the text), so white text stays >=4.5:1 */
.cta-x{position:relative;overflow:hidden;isolation:isolate;animation:glow 3.2s ease-in-out infinite}
.cta-x::after{content:"";position:absolute;top:0;bottom:0;left:0;width:45%;z-index:-1;pointer-events:none;background:linear-gradient(105deg,transparent,rgba(255,255,255,.4),transparent);-webkit-mask-image:linear-gradient(180deg,#000 0,#000 10%,transparent 24%,transparent 76%,#000 90%,#000 100%);mask-image:linear-gradient(180deg,#000 0,#000 10%,transparent 24%,transparent 76%,#000 90%,#000 100%);transform:translateX(-160%) skewX(-12deg);animation:shine 4.8s ease-in-out infinite}
@keyframes glow{0%,100%{box-shadow:0 0 0 0 rgba(var(--red-rgb),0),0 8px 24px -10px rgba(var(--red-rgb),.6)}50%{box-shadow:0 0 0 7px rgba(var(--red-rgb),.18),0 10px 34px -6px rgba(var(--red-rgb),.85)}}
@keyframes shine{0%,62%{transform:translateX(-160%) skewX(-12deg)}86%,100%{transform:translateX(330%) skewX(-12deg)}}
@media(prefers-reduced-motion:reduce){.cta-x,.wa-f::before{animation:none!important}.cta-x::after,.wa-f::before{display:none}.ft a.btn-ft,.ft a.btn-ft:hover,.wa-f,.wa-f:hover{transition:none;transform:none}}
"""

FX_CSS = r"""
/* ===== animated homepage hero (.hero.fx) ===== */
.hero.fx .wrap{padding-bottom:110px}
.hero.fx>img{transform-origin:60% 45%;animation:kb 40s ease-in-out infinite alternate;will-change:transform}
@keyframes kb{from{transform:scale(1)}to{transform:scale(1.14) translate(-1.5%,-1%)}}
.hero.fx .fu{animation:fu .9s cubic-bezier(.2,.7,.2,1) both}
.hero.fx .d0{animation-delay:.1s}.hero.fx .d1{animation-delay:.25s}.hero.fx .d2{animation-delay:.55s}.hero.fx .d3{animation-delay:.85s}.hero.fx .d4{animation-delay:1.15s}
@keyframes fu{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}
.live{display:inline-flex;align-items:center;gap:8px;margin-bottom:18px;padding:6px 13px 6px 11px;border-radius:999px;background:rgba(7,8,11,.55);border:1px solid rgba(255,255,255,.14);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);font-size:.74rem;font-weight:800;letter-spacing:.16em;color:#fff}
.live i{position:relative;width:8px;height:8px;border-radius:50%;background:var(--red)}
.live i::after{content:"";position:absolute;inset:0;border-radius:50%;background:var(--red);animation:ping 1.6s ease-out infinite}
@keyframes ping{from{transform:scale(1);opacity:.75}to{transform:scale(3);opacity:0}}
.hero.fx .stat b{font-variant-numeric:tabular-nums}
.mq{position:absolute;left:0;right:0;bottom:0;overflow:hidden;border-top:1px solid rgba(255,255,255,.08);background:rgba(7,8,11,.6);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);-webkit-mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent);mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent)}
.mq-t{display:flex;width:max-content;animation:mq 38s linear infinite}
.mq-t span{flex:none;padding:15px 0;font-family:Sora,Inter,sans-serif;font-weight:700;font-size:.92rem;letter-spacing:.06em;text-transform:uppercase;color:#d7dbe4;white-space:nowrap}
.mq-t b{color:var(--acc);margin:0 22px;font-weight:800}
@keyframes mq{to{transform:translateX(-50%)}}
@media(max-width:600px){.hero.fx .wrap{padding-bottom:96px}.mq-t span{font-size:.8rem;padding:12px 0}.mq-t b{margin:0 14px}}
/* ----- comparison table IPTV vs câble / satellite ----- */
.cmp-t td{color:var(--mut)}
.cmp-t tbody th{color:var(--txt);font-family:Sora,Inter,sans-serif;font-size:.95rem}
.cmp-t thead th.hl{background:var(--blue);color:var(--white)}
.cmp-t td.hl{background:rgba(var(--blue-rgb),.16);color:var(--txt)}
.cmp-t .ok{color:var(--blue-t);font-weight:800}
.cmp-t .ko{color:var(--red);font-weight:800}
@media(max-width:640px){
.cmp{overflow:visible;border:0;border-radius:0}
.cmp-t{min-width:0}
.cmp-t,.cmp-t tbody,.cmp-t tr,.cmp-t th,.cmp-t td{display:block;width:100%}
.cmp-t thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.cmp-t tr{border:1px solid var(--line);border-radius:14px;margin-bottom:12px;overflow:hidden}
.cmp-t tbody th{background:var(--card2);border-bottom:1px solid var(--line)}
.cmp-t td{border-bottom:1px solid var(--line)}
.cmp-t tr td:last-child{border-bottom:0}
.cmp-t td::before{content:attr(data-label);display:block;font-weight:700;font-size:.8rem;letter-spacing:.04em;text-transform:uppercase;color:var(--txt);margin-bottom:4px}
}
/* ----- trust strip under the homepage hero ----- */
.tstrip{background:var(--bg2);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.tst{list-style:none;margin:0;padding:18px 0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px 20px}
.tst li{display:flex;align-items:center;justify-content:center;gap:10px;font-weight:600;font-size:.95rem;color:var(--txt);text-align:left}
.tchk{flex:none;display:grid;place-items:center;width:24px;height:24px;border-radius:50%;background:rgba(var(--blue-rgb),.22);color:var(--blue-t);font-size:.8rem;font-weight:800}
@media(max-width:760px){.tst{grid-template-columns:repeat(2,minmax(0,1fr));padding:16px 0}.tst li{justify-content:flex-start;font-size:.88rem}}
/* ----- split hero (text left, image right) ----- */
.tagline{display:flex;align-items:center;gap:12px;margin:14px 0 0;font-family:Sora,Inter,sans-serif;font-weight:600;font-size:clamp(.98rem,1.6vw,1.12rem);letter-spacing:.01em;color:#dfe3ea}
.tagline::before,.tagline::after{content:"";flex:none;width:28px;height:3px;border-radius:2px;background:var(--red)}
.hero.split{min-height:0;display:block;overflow:hidden}
.hero.split::after{background:radial-gradient(55% 60% at 8% 30%,rgba(var(--blue-rgb),.22),transparent 70%),radial-gradient(45% 55% at 95% 70%,rgba(var(--red-rgb),.14),transparent 70%)}
.hero.split .wrap.hs{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:56px;align-items:center;padding-top:72px;padding-bottom:112px}
.hero.split h1{font-size:clamp(2rem,4vw,3.25rem)}
.hero.split .stats{grid-template-columns:repeat(4,minmax(0,1fr));max-width:none}
.hs-fig{position:relative;margin:0;border-radius:24px;overflow:hidden;aspect-ratio:4/3;background:var(--card);border:1px solid var(--line);box-shadow:0 40px 90px -30px rgba(0,0,0,.85),0 18px 40px -24px rgba(var(--blue-rgb),.55)}
.hs-fig img{width:100%;height:100%;object-fit:cover;transform-origin:55% 50%;animation:kb 40s ease-in-out infinite alternate;will-change:transform}
.live-f{position:absolute;top:16px;left:16px;margin:0;z-index:1}
@media(max-width:1100px){.hero.split .stats{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:900px){.hero.split .wrap.hs{grid-template-columns:minmax(0,1fr);gap:0;padding-top:56px;padding-bottom:96px}.hero.split::after{display:none}.hero.split .hs-fig{position:absolute;inset:0;z-index:-1;aspect-ratio:auto;border:0;border-radius:0;box-shadow:none;animation:fadein 1s ease both}.hero.split .hs-fig img{object-position:center}.hero.split .hs-fig::after{content:"";position:absolute;inset:0;z-index:0;background:linear-gradient(180deg,rgba(7,8,11,.62) 0%,rgba(7,8,11,.72) 35%,rgba(7,8,11,.86) 65%,rgba(7,8,11,.96) 88%,var(--bg) 100%),radial-gradient(70% 45% at 0% 20%,rgba(var(--blue-rgb),.28),transparent 70%),radial-gradient(60% 40% at 100% 85%,rgba(var(--red-rgb),.18),transparent 70%)}.hero.split .live-f{left:auto;right:16px;top:14px;z-index:1}}
@keyframes fadein{from{opacity:0}to{opacity:1}}
@media(prefers-reduced-motion:reduce){.hs-fig img,.hero.split .hs-fig{animation:none!important}}
@media(prefers-reduced-motion:reduce){.hero.fx>img,.hero.fx .fu,.hero.fx .btn-wa,.live i::after,.mq-t{animation:none!important}.hero.fx .fu{opacity:1;transform:none}}
"""

GENRE_CSS = r"""
.ggrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}
.gcard{background:var(--card);border:1px solid var(--line);border-radius:var(--r);overflow:hidden;display:flex;flex-direction:column}
.gimg{aspect-ratio:3/2;background:var(--card2)}
.gimg img{width:100%;height:100%;object-fit:cover}
.gbody{padding:16px 18px 18px}
.gbody h3{margin-bottom:.3em}
.gbody p{color:var(--mut);font-size:.95rem}
@media(max-width:900px){.ggrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:480px){.ggrid{gap:10px}.gbody{padding:12px}.gbody h3{font-size:1rem}.gbody p{font-size:.86rem}}
"""
SEL_CSS = r"""
.psel{display:none}
.brief{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:26px}
.bf{background:rgba(255,255,255,.045);-webkit-backdrop-filter:blur(16px) saturate(140%);backdrop-filter:blur(16px) saturate(140%);border:1px solid rgba(255,255,255,.13);border-radius:20px;padding:22px}
.bf-k{display:block;color:#8ab8e6;font-size:.78rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
.bf h3{margin:6px 0 6px;font-size:1.25rem}.bf p{margin:0;color:#c9ced9;font-size:.93rem}
@media(max-width:800px){.brief{grid-template-columns:minmax(0,1fr)}}
@media(max-width:640px){
.psel{display:block;margin:4px 0 18px}
.psel-l{margin:0 0 10px;color:#c9ced9;font-size:.86rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase}
.pills{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}
.psel[data-n="3"] .pills{grid-template-columns:repeat(3,minmax(0,1fr))}
.pill{font:inherit;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:2px;min-width:0;padding:8px 2px;border-radius:12px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.06);color:var(--txt);transition:background .2s,border-color .2s}
.pill b{font-size:.84rem;white-space:nowrap}.pill span{font-size:.68rem;color:#c9ced9;white-space:nowrap;letter-spacing:-.01em}
.pill[aria-pressed="true"]{background:var(--btn-red);border-color:var(--btn-red);color:#fff}
.pill[aria-pressed="true"] span{color:#fff}
/* continuous signal: a calm red halo travels 12 → 6 → 3 → 1 over the unselected pills (2.6 s per pill cycle),
   only while the selector is on screen (.live set by JS); the selected pill keeps a slow glow */
.pill{position:relative}
.pill::after{content:"";position:absolute;inset:-1px;border-radius:inherit;pointer-events:none}
.psel.live .pill::after{animation:pillwave 2.6s ease-in-out infinite}
.psel.live .pill:nth-child(2)::after{animation-delay:.65s}.psel.live .pill:nth-child(3)::after{animation-delay:1.3s}.psel.live .pill:nth-child(4)::after{animation-delay:1.95s}
.psel.live[data-n="3"] .pill:nth-child(2)::after{animation-delay:.87s}.psel.live[data-n="3"] .pill:nth-child(3)::after{animation-delay:1.73s}
.pill[aria-pressed="true"]::after{opacity:0}
.psel.live .pill[aria-pressed="true"]{animation:pillsel 3.2s ease-in-out infinite}
.prices.sel .pc{display:none}
.prices.sel .pc.on{display:flex}
}
@media(max-width:350px){.pills{gap:4px}.pill b{font-size:.76rem}.pill span{font-size:.6rem;letter-spacing:-.02em}}
@keyframes pillwave{0%,48%,100%{box-shadow:inset 0 0 0 0 rgba(var(--red-rgb),0),0 0 0 0 rgba(var(--red-rgb),0)}20%{box-shadow:inset 0 0 0 1.5px rgba(var(--red-rgb),.95),0 0 14px 0 rgba(var(--red-rgb),.42)}}
@keyframes pillsel{0%,100%{box-shadow:0 0 0 0 rgba(var(--red-rgb),0),0 6px 16px -8px rgba(var(--red-rgb),.55)}50%{box-shadow:0 0 0 3px rgba(var(--red-rgb),.22),0 8px 22px -6px rgba(var(--red-rgb),.75)}}
@media(prefers-reduced-motion:reduce){.psel .pill,.psel.live .pill,.psel.live .pill::after{animation:none!important}.pill{transition:none}}
"""
JS_SEL = "(function(){var rm=matchMedia('(prefers-reduced-motion: reduce)').matches;document.querySelectorAll('.psel').forEach(function(s){var g=s.nextElementSibling;if(!g||!g.classList.contains('prices'))return;var b=s.querySelectorAll('.pill');function show(btn){b.forEach(function(x){x.setAttribute('aria-pressed',x===btn?'true':'false')});g.querySelectorAll('.pc').forEach(function(c){c.classList.toggle('on',c.id===btn.getAttribute('aria-controls'))})}var d=s.querySelector('.pill[aria-pressed=\"true\"]')||b[0];show(d);g.classList.add('sel');b.forEach(function(x){x.addEventListener('click',function(){show(x)})});if(rm)return;if(!('IntersectionObserver' in window)){s.classList.add('live');return}new IntersectionObserver(function(es){es.forEach(function(e){s.classList.toggle('live',e.isIntersecting)})}).observe(s)})})();"
TGL_CSS = r"""
.tgl{display:none}
.tglw.js .tgl{display:flex;width:max-content;max-width:100%;margin:6px auto 22px;padding:5px;gap:4px;border-radius:999px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.16);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px)}
.tg{font:inherit;cursor:pointer;flex:0 0 auto;white-space:nowrap;min-width:0;border:0;border-radius:999px;padding:.7em 1.3em;background:transparent;color:var(--txt);font-weight:700;font-size:.95rem;line-height:1.25;transition:background .2s,color .2s}
.tg:hover{background:rgba(255,255,255,.08)}
.tg[aria-pressed="true"]{background:var(--btn-red);color:#fff;box-shadow:0 10px 24px -12px rgba(var(--btn-red-rgb),.9)}
.tglw .tblk-alt{display:none}
.tblk{overflow-anchor:none}
.tglw.js .tblk{display:none}.tglw.js .tblk.on{display:block}
.tblk.flip{animation:tflip .38s ease-out}
@keyframes tflip{from{opacity:0;transform:perspective(900px) rotateX(-8deg) translateY(10px)}to{opacity:1;transform:none}}
@media(min-width:1000px){.tblk[data-n="3"] .prices{max-width:calc(75% - 4px);margin:0 auto}}
@media(max-width:640px){.tglw.js .tgl{width:100%}.tg{flex:1 1 0;white-space:normal;padding:.65em .5em;font-size:.84rem}}
.all-t{text-align:center;margin:18px 0 0;font-size:.95rem}
/* attention: the side you can switch to pulses its outline; the selected side glows softly */
.tg[aria-pressed="false"]{animation:tgpulse 2.6s ease-in-out infinite}
.tg[aria-pressed="true"]{animation:glow 3.2s ease-in-out infinite}
@keyframes tgpulse{0%,100%{box-shadow:inset 0 0 0 1px rgba(255,255,255,.14)}50%{box-shadow:inset 0 0 0 2px rgba(var(--red-rgb),.95),0 0 18px rgba(var(--red-rgb),.45)}}
@media(prefers-reduced-motion:reduce){.tblk.flip,.tg[aria-pressed]{animation:none}.tg{transition:none}.tg[aria-pressed="false"]{box-shadow:inset 0 0 0 1px rgba(255,255,255,.2)}}
"""
JS_TGL = "(function(){document.querySelectorAll('.tglw').forEach(function(w){var ks=w.querySelectorAll('.tblk');if(!ks.length)return;function show(id,anim,idx){var y=window.scrollY,hadFocus=document.activeElement&&document.activeElement.classList.contains('tg');ks.forEach(function(k){var on=k.id===id;k.classList.toggle('on',on);k.classList.remove('flip');if(on&&anim){void k.offsetWidth;k.classList.add('flip')}});if(anim){void document.body.offsetHeight;if(Math.abs(window.scrollY-y)>1)window.scrollTo(0,y);var nb=document.getElementById(id).querySelectorAll('.tg')[idx];if(hadFocus&&nb)nb.focus({preventScroll:true})}}w.querySelectorAll('.tg').forEach(function(x){x.addEventListener('click',function(){if(x.getAttribute('aria-pressed')==='true')return;show(x.getAttribute('aria-controls'),true,[].indexOf.call(x.parentNode.children,x))})});show(ks[0].id,false);w.classList.add('js')})})();"
BAND_CSS = r"""
.ctaband{display:flex;align-items:center;justify-content:space-between;gap:18px 28px;flex-wrap:wrap}
.ctaband p{color:var(--txt);font-size:1.05rem;font-weight:600;max-width:560px}
"""
JS_COUNT = "(function(){var h=document.querySelector('.hero.fx');if(!h||!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;var e=h.querySelectorAll('[data-n]');e.forEach(function(x){x.textContent='0'+x.dataset.s});var io=new IntersectionObserver(function(en){if(!en[0].isIntersecting)return;io.disconnect();setTimeout(function(){var t0=performance.now(),D=1800;function f(t){var p=Math.min((t-t0)/D,1),k=1-Math.pow(1-p,3);e.forEach(function(x){x.textContent=Math.round(k*x.dataset.n)+x.dataset.s});if(p<1)requestAnimationFrame(f)}requestAnimationFrame(f)},1100)},{threshold:.25});io.observe(h)})();"
JS = "document.querySelector('.burger').addEventListener('click',function(){var n=document.querySelector('.nav');n.classList.toggle('open');this.setAttribute('aria-expanded',n.classList.contains('open'))});"

WA_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0 4.74 1.21h.01c5.46 0 9.91-4.45 9.91-9.91A9.85 9.85 0 0 0 12.04 2zm5.8 14.13c-.24.68-1.42 1.3-1.95 1.35-.5.05-.97.23-3.27-.68-2.77-1.09-4.52-3.92-4.66-4.1-.13-.18-1.11-1.48-1.11-2.82s.7-2 .95-2.27c.25-.27.54-.34.72-.34h.52c.17 0 .39-.06.61.47.24.56.8 1.94.87 2.08.07.14.11.3.02.48-.09.18-.14.3-.27.46-.14.16-.29.36-.41.48-.14.14-.28.29-.12.56.16.27.71 1.17 1.52 1.9 1.05.93 1.93 1.22 2.2 1.36.27.14.43.11.59-.07.16-.18.68-.79.86-1.07.18-.27.36-.23.61-.14.25.09 1.59.75 1.86.89.27.14.45.2.52.32.07.11.07.66-.17 1.34z"/></svg>')


# ---------------------------------------------------------------- shared sections
def trust():
    return f'''<section class="sec alt"><div class="wrap">
<span class="kicker">Transparence</span>
<h2>Un abonnement simple, sans mauvaise surprise</h2>
<div class="g3" style="margin-top:26px">
<div class="card"><div class="ico">✕</div><h3>Sans contrat</h3><p>Vous choisissez une durée, vous payez une fois. Aucun engagement, aucune résiliation à faire.</p></div>
<div class="card"><div class="ico">€</div><h3>Sans frais cachés</h3><p>Le prix affiché est le prix payé. Pas de frais d'activation ni de supplément ajouté au moment de commander.</p></div>
<div class="card"><div class="ico">↻</div><h3>Sans renouvellement automatique</h3><p>À la fin de votre période, l'abonnement s'arrête. Vous renouvelez seulement si vous le décidez.</p></div>
</div></div></section>'''


def tier_id(tier):
    return "offres-" + "".join(c if c.isalnum() else "-" for c in tier.lower()).strip("-")


def card_id(p):
    return "pc-%s-%d" % (tier_id(p["name"])[len("offres-"):], p["months"])


def selector(t, ps):
    """Mobile-only duration pills (12 → 1 mois). Desktop shows every card; all cards stay in the HTML."""
    pills = "".join(
        '<button type="button" class="pill" aria-pressed="%s" aria-controls="%s" aria-label="%s, %s par mois">'
        '<b>%s</b><span>%s/mois</span></button>'
        % ("true" if p["months"] == 12 else "false", card_id(p), months_label(p["months"]), money(p["price"] / p["months"]),
           months_label(p["months"]), money(p["price"] / p["months"]))
        for p in sorted(ps, key=lambda x: -x["months"]))
    return ('<div class="psel" data-n="%d"><p class="psel-l">Choisissez votre durée</p>'
            '<div class="pills" role="group" aria-label="Durée %s">%s</div></div>' % (len(ps), plan_title(t), pills))


def price_card(p, popular=False):
    pm = p["price"] / p["months"]
    feats = ["%s chaînes" % count_fr(CH), "%s films et séries" % count_fr(VOD),
             "Qualité 4K" if "4K" in p["name"] else "Qualité HD &amp; Full HD",
             "Technologie anti-freeze", "%s uptime" % C["uptime"], "1 écran", "Support WhatsApp 24h/7j"]
    li = "".join("<li>%s</li>" % f for f in feats)
    tag = '<span class="tag">Populaire</span>' if popular else ""
    pmtxt = ("soit %s / mois" % money(pm)) if p["months"] > 1 else ("%s / mois" % money(pm))
    note_best = popular
    return f'''<div class="pc{' hl' if note_best else ''}" id="{card_id(p)}">{tag}
<div class="dur">{plan_title(p["name"])} · {months_label(p["months"])}</div>
<div class="amt">{money(p["price"])}</div><div class="pm">{pmtxt}</div>
<ul>{li}</ul>
<div class="pc-cta"><a class="btn btn-p btn-slim cta-x" href="{wa_plan(p)}" target="_blank" rel="noopener" aria-label="Commander {plan_title(p["name"])} {months_label(p["months"])} sur WhatsApp">{WA_SVG}<span>Commander</span></a></div>
{pay_row()}</div>'''


# Shown right under the price cards (homepage + /tarifs/). Same facts as the CGV and the refund page.
PAYMENT_LINE = "Paiement sécurisé : Visa, Mastercard, Stripe, PayPal, Wise ou Taptap Send."

# Payment icons row (cards + footer). White SVGs from the official simple-icons package, served from /assets/pay/.
# Height per icon: the wide Visa wordmark is drawn a bit lower so it looks the same size as the square marks.
PAY_ICONS = [("visa", "Visa", 14, 3.096), ("mastercard", "Mastercard", 18, 1.618), ("stripe", "Stripe", 18, 0.714),
             ("paypal", "PayPal", 18, 0.848), ("wise", "Wise", 18, 1.052)]


def pay_row(extra_cls=""):
    items = "".join('<span role="listitem"><img src="/assets/pay/%s.svg" alt="%s" width="%d" height="%d" loading="lazy" decoding="async"></span>'
                    % (f, alt, round(h * r), h) for f, alt, h, r in PAY_ICONS)
    items += '<span role="listitem" class="tts">Taptap Send</span>'
    return '<div class="payrow%s" role="list" aria-label="Moyens de paiement acceptés">%s</div>' % ((" " + extra_cls) if extra_cls else "", items)
REFUND_LINE = 'Remboursement : 100% pendant le 1er mois, 50% pendant le 2e mois. <a href="/remboursement/">Voir les conditions</a>'


def pay_info(refund=False):
    lines = '<p style="margin:0">%s</p>' % PAYMENT_LINE
    if refund:
        lines += '<p style="margin:6px 0 0">%s</p>' % REFUND_LINE
    return '<div class="mut" style="margin-top:22px;font-size:.95rem">%s</div>' % lines


def pricing(title="Nos formules IPTV", intro=None, h="h2", after_cards="", tiers=None, toggle=False):
    intro = intro or ("Deux formules, plusieurs durées. Le prix par mois est indiqué sous chaque offre : "
                      "plus la durée est longue, plus le mois revient moins cher.")
    out = [f'<section class="sec pricing-glass" id="tarifs"><div class="wrap"><span class="kicker">Tarifs</span><{h}>{title}</{h}><p class="lead">{intro}</p>']
    tl = tiers or TIERS
    if toggle:
        # Segmented Premium / Diamond switch (homepage). Shown only once JS runs; without JS the first tier shows
        # and the « Voir tous les tarifs » link leads to /tarifs/. Every card stays in the HTML.
        # One copy of the switch sits in each tier block, between the heading row and the cards; the copy in the
        # visible block shows that block's formule as selected.
        def tgl(cur):
            return '<div class="tgl" role="group" aria-label="Choisir la formule">%s</div>' % "".join(
                '<button type="button" class="tg" aria-pressed="%s" aria-controls="blk-%s">%s</button>'
                % ("true" if j == cur else "false", tier_id(x), plan_title(x)) for j, x in enumerate(tl))
        out.append('<div class="tglw">')
    for i, t in enumerate(tl):
        ps = plans(t)
        if toggle:
            out.append(f'<div class="tblk{" tblk-alt" if i else ""}" id="blk-{tier_id(t)}" data-n="{len(ps)}">')
        out.append(f'<div class="tier-h anchor" id="{tier_id(t)}"><h3>{plan_title(t)}</h3><span class="mut">à partir de {money(min(x["price"] for x in ps))}</span></div>{tgl(i) if toggle else ""}{selector(t, ps)}<div class="prices">')
        out += [price_card(p, p["name"] == TIERS[0] and p["months"] == 12) for p in ps]
        out.append("</div>")
        if toggle:
            out.append("</div>")
    if toggle:
        out.append('</div><p class="all-t"><a href="/tarifs/">Voir tous les tarifs</a></p>')
    out.append(after_cards)
    out.append(f'<p class="note">Essai gratuit de 24&nbsp;h, sans carte bancaire, à demander sur WhatsApp : <a href="{WA_TRIAL}" target="_blank" rel="noopener">demander mon essai</a>.</p>')
    out.append("</div></section>")
    return "".join(out)


def price_brief(title, intro):
    """Compact price + guarantees block (pages without the full pricing tables)."""
    return f'''<section class="sec pricing-glass" id="offre"><div class="wrap"><span class="kicker">Tarifs</span><h2>{title}</h2><p class="lead">{intro}</p>
<div class="brief">
<div class="bf"><span class="bf-k">Prix</span><h3>Dès {money(MIN_PRICE)}</h3><p>Paiement unique, sans contrat ni renouvellement automatique.</p></div>
<div class="bf"><span class="bf-k">Essai</span><h3>Essai gratuit 24&nbsp;h</h3><p>Sans carte bancaire, à demander sur WhatsApp.</p></div>
<div class="bf"><span class="bf-k">Garantie</span><h3>Remboursement 100% le 1er mois</h3><p>Puis 50% le 2e mois. <a href="/remboursement/">Voir les conditions</a></p></div>
</div>
<div class="btns" style="justify-content:center;margin-top:26px"><a class="btn btn-s" href="/tarifs/">Voir les tarifs</a><a class="btn btn-wa cta-x" href="{WA_TRIAL}" target="_blank" rel="noopener">Essai gratuit 24 h</a></div>
</div></section>'''


DEVICES = [("smart-tv-samsung", "Smart TV Samsung"), ("smart-tv-lg", "Smart TV LG"), ("box-android", "Box Android"),
           ("android-tv", "Android TV"), ("fire-tv-stick", "Fire TV Stick"), ("iphone-ipad", "iPhone et iPad"),
           ("smartphone-android", "Smartphone Android"), ("pc-mac", "PC et Mac")]


def devices(pid="tv_cabinet", alt="Téléviseur à écran plat posé sur un meuble, prêt pour l'IPTV", links=False):
    if links:
        pills = "".join('<a href="/appareils/#%s">%s</a>' % (a, n) for a, n in DEVICES)
    else:
        pills = "".join("<span>%s</span>" % n for a, n in DEVICES)
    return f'''<section class="sec"><div class="wrap g2">
<div><span class="kicker">Appareils</span><h2>Sur tous vos écrans</h2>
<p class="lead">Smart TV, box Android, clé Fire TV Stick, smartphone, tablette ou ordinateur : il suffit d'une application de lecture IPTV et de vos identifiants.</p>
<div class="dev">{pills}</div>
<div class="btns"><a class="btn btn-g" href="/installation/">Voir le guide d'installation</a></div></div>
<div class="ph">{img(I[pid], alt)}</div>
</div></section>'''


def steps():
    return f'''<section class="sec alt"><div class="wrap">
<span class="kicker">Commander</span><h2>Prêt en 3 étapes</h2>
<div class="steps" style="margin-top:26px">
<div class="step"><h3>Écrivez-nous sur WhatsApp</h3><p>Choisissez votre formule et votre durée, puis cliquez sur « Commander » : le message est déjà prérempli.</p></div>
<div class="step"><h3>Recevez vos identifiants</h3><p>Nous vous envoyons vos accès sur WhatsApp, avec l'aide pour les saisir dans votre application.</p></div>
<div class="step"><h3>Regardez</h3><p>Ouvrez votre lecteur IPTV, entrez vos identifiants et profitez des chaînes, films et séries.</p></div>
</div>
<div class="btns"><a class="btn btn-wa" href="{WA_INFO}" target="_blank" rel="noopener">Écrire sur WhatsApp</a></div>
</div></section>'''


def trial(pid="phone_night", alt="Personne utilisant son smartphone la nuit pour demander un essai IPTV"):
    return f'''<section class="sec"><div class="wrap"><div class="cta">{img(I[pid], alt, sizes="(max-width: 1200px) 100vw, 1160px")}
<span class="kicker">Essai gratuit</span><h2>Testez 24&nbsp;h gratuitement</h2>
<p>Essai gratuit de 24&nbsp;h, sans carte bancaire. Envoyez-nous simplement votre type d'appareil sur WhatsApp et testez la qualité chez vous, sur votre connexion.</p>
<div class="btns"><a class="btn btn-wa cta-x" href="{WA_TRIAL}" target="_blank" rel="noopener">Demander mon essai 24 h</a></div>
</div></div></section>'''


# Real customer reviews ONLY, copied word for word from the customer's own messages.
# Name = first name (+ last-name initial only if visible). Stars/date only if visible in the source.
# Source: WhatsApp screenshot supplied by the owner (customer of the same service under its former brand Keen TV).
REVIEWS_HOME = [
    {"name": "Jimmy", "lines": ["C’est impeccable 👌 No soucis", "Merci de prendre des nouvelles"], "stars": None, "date": None},
    # Ahmad, Angeline, Oliver: owner's own customers (confirmed 2026-12-10; screenshots in English, faithful French translation).
    # No photos, no stars, no dates; first names only, no last-name initial visible.
    {"name": "Ahmad", "lines": ["Bonjour à tous, je voulais juste vous remercier pour le service IPTV que vous m’avez fourni.",
                                "Une qualité incroyable, j’en profite vraiment.",
                                "Je peux regarder toutes mes émissions préférées et le streaming est tellement fluide, j’apprécie."],
     "stars": None, "date": None},
    {"name": "Angeline", "lines": ["Maintenant je vois toutes les chaînes.",
                                   "Le meilleur service, sans aucun doute, merci encore."], "stars": None, "date": None},
    {"name": "Oliver", "lines": ["Ça marche bien.", "Merci beaucoup.", "Comme toujours, vous êtes les meilleurs."],
     "stars": None, "date": None},
]


def review_card(r):
    stars = ('<div style="color:var(--acc2);letter-spacing:2px;margin-bottom:8px" aria-label="%d sur 5">%s</div>'
             % (r["stars"], "★" * r["stars"])) if r.get("stars") else ""
    txt = "<br>".join(esc(x) for x in r["lines"])
    date = " · %s" % esc(r["date"]) if r.get("date") else ""
    return ('<figure class="card" style="display:flex;flex-direction:column;justify-content:space-between;gap:16px;margin:0">' + stars
            + '<blockquote style="font-size:1.08rem;line-height:1.6;color:var(--txt)">« ' + txt + ' »</blockquote>'
            + '<figcaption style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px"><b>' + esc(r["name"]) + '</b>'
            + '<span style="font-size:.8rem;font-weight:700;color:var(--ok)">✓ Avis client vérifié' + date + '</span></figcaption></figure>')


PLACEHOLDER = '<!-- REVIEW PLACEHOLDER %d: real customer review goes here -->\n<div class="rv">Emplacement réservé à un avis client vérifié</div>'


REVIEWS_SHOWN = 3  # number of review cards shown on every page (first N of REVIEWS_HOME)


def trust_strip():
    """Homepage: 4 reassurance points already stated elsewhere on the site (trial, no contract, refund terms, WhatsApp support)."""
    items = ["Essai gratuit 24&nbsp;h", "Sans engagement", "Remboursé à 100% le 1er mois", "Support WhatsApp 24h/7j"]
    lis = "".join('<li><span class="tchk" aria-hidden="true">✓</span>%s</li>' % x for x in items)
    return '<section class="tstrip" aria-label="Nos engagements"><div class="wrap"><ul class="tst">%s</ul></div></section>' % lis


def ctaband(second=("Voir les tarifs", "/tarifs/")):
    """Compact free-trial band: WhatsApp trial button (red) + one blue button."""
    label, href = second
    return ('<section class="sec"><div class="wrap"><div class="card ctaband">\n'
            '<p>Testez gratuitement pendant 24&nbsp;h, sans carte bancaire, puis choisissez votre formule.</p>\n'
            '<div class="btns" style="margin-top:0"><a class="btn btn-wa cta-x" href="%s" target="_blank" rel="noopener">Essai gratuit 24 h</a>'
            '<a class="btn btn-s" href="%s">%s</a></div>\n'
            '</div></div></section>' % (WA_TRIAL, href, label))


def reviews(h2="Avis clients", items=None):
    if items is None:
        items = REVIEWS_HOME  # same real reviews on every page
    # Never invent reviews, names or scores. Empty slots stay as placeholders.
    cards = [review_card(r) for r in list(items)[:REVIEWS_SHOWN]]
    while len(cards) < 3:
        cards.append(PLACEHOLDER % (len(cards) + 1))
    return ('<section class="sec alt" id="avis"><div class="wrap">\n'
            '<span class="kicker">Avis</span><h2>' + h2 + '</h2>\n'
            '<p class="lead">Nous publions ici uniquement des avis de vrais clients.</p>\n'
            '<div class="g3" style="margin-top:24px">\n' + "\n".join(cards) + '\n</div></div></section>')


def faq(items, title="Questions fréquentes"):
    q = "".join(f'<details><summary>{esc(a)}</summary><div class="ans">{b}</div></details>' for a, b in items)
    return f'<section class="sec" id="faq"><div class="wrap"><span class="kicker">FAQ</span><h2>{title}</h2><div class="faq" style="margin-top:22px">{q}</div></div></section>'


def faq_ld(items):
    import re
    def strip(s):
        return re.sub(r"<[^>]+>", "", s).replace("&nbsp;", " ")
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": a,
                            "acceptedAnswer": {"@type": "Answer", "text": strip(b)}} for a, b in items]}


def crumbs_ld(path, name):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Accueil", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": BASE + path}]}


def cu(v):
    """Wrap a stat value for the count-up: the final value stays in the HTML (no-JS / reduced motion)."""
    import re
    raw = v.replace("&nbsp;", "\u00a0")
    m = re.match(r"(\d+)(.*)", raw)
    if not m:
        return "<b>%s</b>" % v
    return '<b data-n="%s" data-s="%s">%s</b>' % (m.group(1), m.group(2), v)


MARQUEE = ["Ligue 1", "Champions League", "Films", "Séries", "Sport", "News", "Kids"]


def hero(pid, alt, h1, lead, crumb=None, small=True, stats=False, ctas=True, fx=False):
    if fx:
        tag = ('<p class="tagline fu d1">%s</p>' % esc(TAGLINE)) if TAGLINE else ""
        items = "".join("<span>%s<b>•</b></span>" % m for m in MARQUEE)
        st = (f'<div class="stats fu d4"><div class="stat">{cu(CH)}<span>chaînes</span></div><div class="stat">{cu(VOD)}<span>films et séries</span></div>'
              f'<div class="stat">{cu(UP)}<span>disponibilité</span></div><div class="stat">{cu("24&nbsp;h")}<span>essai gratuit</span></div></div>') if stats else ""
        bt = f'''<div class="btns fu d3"><a class="btn btn-s" href="/tarifs/">Voir les tarifs</a><a class="btn btn-wa cta-x" href="{WA_TRIAL}" target="_blank" rel="noopener">Essai gratuit 24 h</a></div>''' if ctas else ""
        return ('<section class="hero fx split"><div class="wrap hs">'
                '<div class="hs-txt"><span class="live fu d0"><i></i>EN DIRECT</span>'
                f'<h1 class="fu d1">{h1}</h1>{tag}<p class="lead fu d2">{lead}</p>{bt}{st}</div>'
                f'<figure class="hs-fig fu d2">{img(I[pid], alt, eager=True, sizes="(max-width: 900px) 100vw, 50vw")}<span class="live live-f"><i></i>EN DIRECT</span></figure>'
                '</div>'
                f'<div class="mq" aria-hidden="true"><div class="mq-t">{items}{items}{items}{items}</div></div></section>')
    st = ""
    if stats:
        st = f'''<div class="stats"><div class="stat"><b>{CH}</b><span>chaînes</span></div><div class="stat"><b>{VOD}</b><span>films et séries</span></div><div class="stat"><b>{UP}</b><span>disponibilité</span></div><div class="stat"><b>24&nbsp;h</b><span>essai gratuit</span></div></div>'''
    cr = f'<nav class="crumb" aria-label="Fil d\'Ariane"><a href="/">Accueil</a> › {crumb}</nav>' if crumb else ""
    bt = f'''<div class="btns"><a class="btn btn-s" href="{'#tarifs' if crumb == 'Tarifs' else '/tarifs/'}">Voir les tarifs</a><a class="btn btn-wa cta-x" href="{WA_TRIAL}" target="_blank" rel="noopener">Essai gratuit 24 h</a></div>''' if ctas else ""
    return f'''<section class="hero{' sm' if small else ''}">{img(I[pid], alt, eager=True, sizes="100vw")}<div class="wrap">{cr}<h1>{h1}</h1><p class="lead">{lead}</p>{bt}{st}</div></section>'''


NO_NUMBER_PAGES = {"/mentions-legales/", "/confidentialite/", "/remboursement/"}  # pages where the WhatsApp number must not appear as text

# ---- WhatsApp choice popup (all pages). Triggers: WhatsApp buttons (.btn wa.me links except the pricing
# « Commander » buttons, which stay direct) + floating button; auto-opens once per session at 70% scroll
# except on legal pages. Without JS every button keeps its normal wa.me link.
WA_POP_OPTS = [
    ("Avant de vous abonner", [
        ("info", "Renseignement / Essai gratuit 24h", "",
         "Bonjour IPTV France One, je souhaite un renseignement / un essai gratuit 24h."),
        ("cart", "Achat / Renouvellement", "",
         "Bonjour IPTV France One, je souhaite acheter / renouveler mon abonnement."),
    ]),
    ("Déjà abonné", [
        ("help", "Assistance sur mon accès", "Problème de connexion, codes perdus...",
         "Bonjour IPTV France One, j'ai besoin d'assistance sur mon accès."),
        ("bug", "Signaler un bug", "",
         "Bonjour IPTV France One, je souhaite signaler un bug."),
    ]),
]
WP_ICONS = {
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.5v.5"/>',
    "cart": '<path d="M3 4h2l2.2 10.2a1 1 0 0 0 1 .8h8.9a1 1 0 0 0 1-.8L20 8H6.2"/><circle cx="9.5" cy="19" r="1.3"/><circle cx="17" cy="19" r="1.3"/>',
    "help": '<path d="M4 13a8 8 0 0 1 16 0"/><rect x="3" y="13" width="4" height="6" rx="1.5"/><rect x="17" y="13" width="4" height="6" rx="1.5"/>',
    "bug": '<rect x="7" y="8" width="10" height="12" rx="5"/><path d="M12 8v12M9 5l1.5 2M15 5l-1.5 2M3 12h4M17 12h4M4 18l3-1.5M20 18l-3-1.5"/>',
}


def wa_popup():
    secs = ""
    for label, opts in WA_POP_OPTS:
        items = ""
        for ic, title, sub, msg in opts:
            items += ('<a class="wp-opt" href="%s" target="_blank" rel="noopener">'
                      '<span class="wp-ic" aria-hidden="true"><svg viewBox="0 0 24 24">%s</svg></span>'
                      '<span class="wp-tx"><b>%s</b>%s</span><span class="wp-ch" aria-hidden="true">›</span></a>'
                      % (wa(msg), WP_ICONS[ic], esc(title), ('<small>%s</small>' % esc(sub)) if sub else ""))
        secs += '<p class="wp-sec">%s</p><div class="wp-list">%s</div>' % (esc(label), items)
    return ('<div class="wp" id="wa-pop" hidden><div class="wp-bd" data-wp-close></div>'
            '<div class="wp-box" role="dialog" aria-modal="true" aria-labelledby="wp-t" aria-describedby="wp-d" tabindex="-1">'
            '<button type="button" class="wp-x" data-wp-close aria-label="Fermer">×</button>'
            '<div class="wp-hd"><img src="/favicon.svg" alt="" width="40" height="40"><div><b>%s</b>'
            '<span class="wp-st"><i aria-hidden="true"></i>Support WhatsApp 24h/7j</span></div></div>'
            '<h2 id="wp-t">Comment pouvons-nous vous aider&nbsp;?</h2>'
            '<p id="wp-d" class="wp-sub">Choisissez une option pour être mis en relation avec le bon service.</p>%s</div></div>'
            % (esc(B), secs))


WP_CSS = r"""
.wp[hidden]{display:none}
.wp{position:fixed;inset:0;z-index:100;display:flex;align-items:center;justify-content:center;padding:20px}
html.wp-open{overflow:hidden}
.wp-bd{position:absolute;inset:0;background:rgba(3,4,8,.7);-webkit-backdrop-filter:blur(5px);backdrop-filter:blur(5px)}
.wp-box{position:relative;width:100%;max-width:470px;max-height:calc(100vh - 40px);overflow:auto;overscroll-behavior:contain;padding:24px 22px 22px;border-radius:24px;background:linear-gradient(160deg,rgba(var(--red-rgb),.10),rgba(255,255,255,.04) 40%),rgba(14,16,23,.86);-webkit-backdrop-filter:blur(22px) saturate(140%);backdrop-filter:blur(22px) saturate(140%);border:1px solid rgba(255,255,255,.14);box-shadow:0 30px 80px -20px rgba(0,0,0,.85),0 0 0 1px rgba(var(--red-rgb),.12);animation:wpin .26s ease-out;outline:none}
.wp-box::before{content:"";position:absolute;left:24px;right:24px;top:0;height:3px;border-radius:0 0 3px 3px;background:var(--red)}
.wp-x{position:absolute;top:12px;right:12px;width:40px;height:40px;border-radius:50%;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.06);color:#fff;font-size:1.5rem;line-height:1;cursor:pointer}
.wp-x:hover{background:rgba(255,255,255,.12)}
.wp-hd{display:flex;align-items:center;gap:12px;padding-right:44px}
.wp-hd img{border-radius:12px;flex:none}
.wp-hd b{display:block;font-family:Sora,Inter,sans-serif;font-size:1.02rem}
.wp-st{display:flex;align-items:center;gap:7px;color:#c9ced9;font-size:.84rem;margin-top:2px}
.wp-st i{width:9px;height:9px;border-radius:50%;background:#25D366;box-shadow:0 0 0 3px rgba(37,211,102,.22)}
.wp h2{font-size:1.32rem;margin:20px 0 6px;line-height:1.25}
.wp-sub{color:#c9ced9;margin:0 0 6px;font-size:.95rem}
.wp-sec{margin:18px 0 8px;color:#ff9b92;font-size:.74rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase}
.wp-list{display:grid;gap:8px}
.wp-opt{display:flex;align-items:center;gap:12px;padding:12px 14px;border-radius:16px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);color:var(--txt);text-decoration:none;transition:border-color .18s,background .18s,transform .18s}
.wp-opt:hover,.wp-opt:focus-visible{border-color:rgba(var(--red-rgb),.85);background:rgba(var(--red-rgb),.10);transform:translateX(2px);text-decoration:none}
.wp-ic{flex:none;width:40px;height:40px;border-radius:12px;display:grid;place-items:center;background:rgba(var(--red-rgb),.16)}
.wp-ic svg{width:22px;height:22px;fill:none;stroke:#ff9b92;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.wp-tx{flex:1;min-width:0}.wp-tx b{display:block;font-size:.98rem}.wp-tx small{display:block;color:#c9ced9;font-size:.82rem;margin-top:2px}
.wp-ch{color:#c9ced9;font-size:1.5rem;line-height:1}
@keyframes wpin{from{opacity:0;transform:translateY(10px) scale(.97)}to{opacity:1;transform:none}}
@keyframes wpup{from{transform:translateY(100%)}to{transform:none}}
@media(max-width:640px){.wp{align-items:flex-end;padding:0}.wp-box{max-width:none;max-height:88vh;border-radius:24px 24px 0 0;padding:26px 16px calc(18px + env(safe-area-inset-bottom));animation:wpup .3s ease-out;border-bottom:0}
.wp-box::before{left:50%;right:auto;width:44px;margin-left:-22px;top:9px;height:4px;border-radius:3px;background:rgba(255,255,255,.28)}
.wp h2{font-size:1.18rem;margin-top:16px}.wp-opt{padding:11px 12px}}
@media(prefers-reduced-motion:reduce){.wp-box{animation:none}.wp-opt{transition:none}.wp-opt:hover,.wp-opt:focus-visible{transform:none}}
"""
JS_POP = "(function(){var d=document.getElementById('wa-pop');if(!d)return;var box=d.querySelector('.wp-box'),last=null,K='ifo_wa_pop';function seen(){try{return sessionStorage.getItem(K)==='1'}catch(e){return false}}function mark(){try{sessionStorage.setItem(K,'1')}catch(e){}}function f(){return [].slice.call(box.querySelectorAll('a[href],button'))}function key(e){if(e.key==='Escape'){e.preventDefault();close();return}if(e.key!=='Tab')return;var a=f(),i=a.indexOf(document.activeElement);if(e.shiftKey&&i<=0){e.preventDefault();a[a.length-1].focus()}else if(!e.shiftKey&&(i===a.length-1||i<0)){e.preventDefault();a[0].focus()}}function open(){if(!d.hidden)return;last=document.activeElement;d.hidden=false;document.documentElement.classList.add('wp-open');mark();var o=box.querySelector('.wp-opt');(o||box).focus({preventScroll:true});document.addEventListener('keydown',key)}function close(){if(d.hidden)return;d.hidden=true;document.documentElement.classList.remove('wp-open');document.removeEventListener('keydown',key);if(last&&last.focus&&last!==document.body)last.focus({preventScroll:true})}d.querySelectorAll('[data-wp-close]').forEach(function(x){x.addEventListener('click',close)});d.querySelectorAll('.wp-opt').forEach(function(x){x.addEventListener('click',function(){setTimeout(close,60)})});document.addEventListener('click',function(e){if(e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;var a=e.target.closest&&e.target.closest('a[href^=\"https://wa.me/\"]');if(!a||d.contains(a))return;if(!(a.classList.contains('wa-f')||(a.classList.contains('btn')&&!a.classList.contains('btn-slim'))))return;e.preventDefault();open()});window.waPop=open;if(document.body.hasAttribute('data-wp-noauto'))return;function chk(){if(seen()){window.removeEventListener('scroll',chk);return}var h=document.documentElement.scrollHeight-window.innerHeight;if(h>0&&window.scrollY/h>=0.7){window.removeEventListener('scroll',chk);open()}}window.addEventListener('scroll',chk,{passive:true})})();"
# Auto-open (70% scroll, once per session) only on the homepage; every other page opens the popup on click only.


SEEN_META = []   # (path, title, description) of every generated page, used by the blog checks


def page(path, title, desc, body, ld=(), og_img="screen_room", robots="index,follow", og=None):
    """og (blog articles): dict with type, image (absolute URL), extra (raw meta tags)."""
    SEEN_META.append((path, title, desc))
    og = og or {}
    og_type = og.get("type", "website")
    og_image = og.get("image") or "https://images.unsplash.com/photo-%s?w=1200&h=630&q=80&auto=format&fit=crop" % I[og_img]
    og_extra = og.get("extra", "")
    wa_label = "WhatsApp"  # footer button: no visible number on any page (link still goes to wa.me/<number>)
    nav = "".join(f'<a href="{u}"{" aria-current=\"page\"" if u == path else ""}>{n}</a>' for u, n in NAV)
    fnav = "".join(f'<a href="{u}">{n}</a>' for u, n in NAV)
    flegal = "".join(f'<a href="{u}">{n}</a>' for u, n in LEGAL)
    lds = "".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld)
    return f'''<!DOCTYPE html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}{path}">
<meta name="robots" content="{robots}">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="{esc(B)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{og_image}">{og_extra}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#07080b">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="preconnect" href="https://images.unsplash.com">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Sora:wght@700;800&display=swap" rel="stylesheet">
<style>{CSS}{FX_CSS if 'class="hero fx' in body else ""}{GENRE_CSS if 'class="ggrid"' in body else ""}{BAND_CSS if 'class="card ctaband"' in body else ""}{SEL_CSS if ('class="psel"' in body or 'class="brief"' in body) else ""}{WP_CSS}{TGL_CSS if 'class="tglw"' in body else ""}{BLOG_CSS if 'class="blog-' in body else ""}</style>
{lds}
</head>
<body{'' if path == '/' else ' data-wp-noauto'}>
<header class="hd"><div class="wrap"><a class="logo" href="/">{esc(B)}<span>.</span></a>
<button class="burger" aria-label="Menu" aria-expanded="false">☰</button>
<nav class="nav" aria-label="Navigation principale">{nav}<a class="btn btn-p cta-x" href="{WA_TRIAL}" target="_blank" rel="noopener">Essai gratuit 24 h</a></nav></div></header>
<main>
{body}
</main>
<footer class="ft"><div class="wrap"><div class="cols">
<div><a class="logo" href="/">{esc(B)}<span>.</span></a><p style="margin-top:12px">Abonnement IPTV en France : {CH} chaînes, {VOD} films et séries, essai gratuit de 24&nbsp;h sur WhatsApp. Sans contrat, sans frais cachés, sans renouvellement automatique.</p>
<div class="btns"><a class="btn btn-ft" href="{WA_INFO}" target="_blank" rel="noopener">{WA_SVG}<span>{wa_label}</span></a></div></div>
<div><h3>Le site</h3>{fnav}<a href="/appareils/">Appareils compatibles</a></div>
<div><h3>Informations légales</h3>{flegal}</div>
</div>
<div class="paysec"><p>Paiement sécurisé</p>{pay_row()}</div>
<div class="bar"><span>© {datetime.date.today().year} {esc(B)}</span><span>Paiement unique</span><span>Sans renouvellement automatique</span><span>Disponibilité {UP}</span></div>
</div></footer>
<a class="wa-f" href="{WA_INFO}" target="_blank" rel="noopener" aria-label="Contacter {esc(B)} sur WhatsApp">{WA_SVG}</a>
{wa_popup()}
<script>{JS}{JS_POP}{JS_COUNT if 'class="hero fx' in body else ""}{JS_TGL if 'class="tglw"' in body else ""}{JS_SEL if 'class="psel"' in body else ""}</script>
</body>
</html>'''


PAGES = []
PAGE_HTML = {}   # path -> generated HTML (used for the sitemap lastmod fingerprints)
BLOG_LASTMOD = {}   # blog paths -> lastmod (article "updated" date)


def write(path, html_text):
    d = os.path.join(ROOT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html_text)
    PAGES.append(path)
    PAGE_HTML[path] = html_text


p12 = plan(TIERS[0], 12)
d12 = plan(TIERS[-1], 12)
p1 = plan(TIERS[0], 1)

# ================================================================ HOME  (seed: France IPTV)

def comparison():
    """Homepage: IPTV vs câble / satellite. Counts and price read from site-config.json."""
    ok = '<span class="ok" role="img" aria-label="Avantage IPTV">✓</span> '
    ko = '<span class="ko" role="img" aria-label="Limite câble / satellite">✗</span> '
    rows = [
        ("Engagement", "Sans engagement, sans renouvellement automatique", "Engagement de 12 mois ou plus, en général"),
        ("Installation", "En quelques minutes, sans technicien", "Rendez-vous avec un technicien, parabole ou décodeur à installer"),
        ("Appareils", "Smart TV, box Android, Fire TV, smartphone, tablette, PC", "Décodeur principal, écrans supplémentaires en option"),
        ("Chaînes et contenus", "%s chaînes, %s films et séries" % (CH, VOD), "Bouquet limité selon l’offre souscrite"),
        ("Essai gratuit", "Essai gratuit 24&nbsp;h, sans carte bancaire", "Pas d’essai gratuit, en général"),
        ("Prix", "Dès %s/mois, tout compris" % money(p1["price"] if p1 else MIN_PRICE), "Abonnement + location du décodeur + options"),
        ("Mobilité", "Partout, avec une simple connexion internet", "Uniquement à l’adresse de l’abonnement"),
    ]
    body = "".join(
        f'<tr><th scope="row">{c}</th><td class="hl" data-label="{esc(B)}">{ok}{a}</td>'
        f'<td data-label="Câble / Satellite">{ko}{b}</td></tr>' for c, a, b in rows)
    return (f'<section class="sec" id="comparatif"><div class="wrap">'
            f'<span class="kicker">Comparatif</span><h2>IPTV ou câble / satellite : que choisir ?</h2>'
            f'<div class="tw cmp" style="margin-top:22px"><table class="cmp-t">'
            f'<thead><tr><th scope="col">Critère</th><th scope="col" class="hl">{esc(B)}</th><th scope="col">Câble / Satellite</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>'
            f'<p style="margin-top:16px"><a href="/tarifs/">Voir nos tarifs</a></p>'
            f'</div></section>')


CUR_PAGE = "/"
home_faq = [
    (f"Qu'est-ce que {B} ?",
     f"{B} est un service France IPTV : vous regardez {CH} chaînes et {VOD} films et séries en streaming, via votre connexion internet, sur votre TV, votre box, votre smartphone ou votre ordinateur."),
    ("Comment faire un test IPTV avant de payer ?",
     f"Demandez l'essai gratuit : ce test IPTV dure 24&nbsp;h et ne demande aucune carte bancaire. Écrivez-nous sur WhatsApp en indiquant votre appareil et nous vous envoyons vos accès de test."),
    ("Y a-t-il un engagement ou un renouvellement automatique ?",
     "Non. Vous payez une fois pour la durée choisie. Il n'y a pas de contrat et l'abonnement ne se renouvelle pas automatiquement."),
    ("Combien coûte un abonnement IPTV premium ?",
     f"L'abonnement {TIERS[0]} commence à {money(min(p['price'] for p in plans(TIERS[0])))} et la formule 12 mois est à {money(p12['price'])}. Le détail de chaque <a href=\"/tarifs/\">abonnement IPTV</a> est sur la page tarifs."),
    ("Quels appareils sont compatibles ?",
     "Smart TV Samsung et LG, box Android, Android TV, Fire TV Stick, iPhone, iPad, smartphones Android, PC et Mac. Notre guide explique comment <a href=\"/installation/\">installer IPTV Smarters Pro ou Smart IPTV</a> sur chaque appareil."),
    ("IPTV Suisse : le service fonctionne-t-il depuis la Suisse ?",
     f"{B} est pensé pour le public français. Si vous êtes en Suisse, demandez l'essai gratuit de 24&nbsp;h sur WhatsApp pour vérifier la qualité depuis votre propre connexion avant de vous abonner."),
    ("Où lire des avis IPTV France sur ce service ?",
     "Les avis de nos clients sont publiés dans la section « Avis » de cette page. Nous n'y publions que des avis réels."),
]
home_body = (
    hero("home_split", "Salon moderne avec grande télévision affichant des films et séries en IPTV",
         "France IPTV : vos chaînes, films et séries sur tous vos écrans",
         f"{B} vous donne accès à {CH} chaînes et {VOD} films et séries, sans contrat ni renouvellement automatique. Testez gratuitement pendant 24&nbsp;h sur WhatsApp.",
         small=False, stats=True, fx=True)
    + trust_strip()
    + f'''<section class="sec"><div class="wrap g2">
<div class="ph">{img(I["projector"], "Faisceau de projecteur dans une salle de cinéma vide, pour les films en streaming IPTV")}</div>
<div><span class="kicker">Films et séries</span><h2>{VOD} films et séries à la demande</h2>
<p class="lead">En plus des chaînes en direct, votre abonnement IPTV premium inclut un grand catalogue de films et séries à regarder quand vous voulez.</p>
<ul class="list"><li>Films et séries accessibles depuis votre lecteur IPTV</li><li>Sur TV, smartphone, tablette ou ordinateur</li><li>Inclus dans toutes nos formules</li></ul></div>
</div></section>'''
    + trust()
    + pricing("Abonnements IPTV pas chers, sans engagement",
              f"Que vous cherchiez une IPTV abonnement 12 mois, une IPTV abonnement pas cher ou un simple mois pour essayer, nos abonnements IPTV restent sans engagement. L'abonnement IPTV pas cher par excellence : la formule 12 mois, qui revient à {money(p12['price']/12)} par mois.", toggle=True, after_cards=pay_info(refund=True))
    + comparison()
    + f'''<section class="sec alt"><div class="wrap">
<span class="kicker">Choisir</span><h2>{plan_title(TIERS[0])} ou {TIERS[-1]} ?</h2>
<div class="tw" style="margin-top:22px"><table><thead><tr><th></th><th>{TIERS[0]}</th><th>{TIERS[-1]}</th></tr></thead><tbody>
<tr><td><b>Pour qui</b></td><td>Pour regarder chaînes, films et séries au meilleur prix</td><td>Pour profiter de la qualité 4K sur un téléviseur compatible</td></tr>
<tr><td><b>Durées</b></td><td>{", ".join(months_label(p["months"]) for p in plans(TIERS[0]))}</td><td>{", ".join(months_label(p["months"]) for p in plans(TIERS[-1]))}</td></tr>
<tr><td><b>Prix</b></td><td><a href="/tarifs/#{tier_id(TIERS[0])}">Voir les prix {TIERS[0]}</a></td><td><a href="/tarifs/#{tier_id(TIERS[-1])}">Voir les prix {TIERS[-1]}</a></td></tr>
<tr><td><b>Essai gratuit 24 h</b></td><td>Oui</td><td>Oui</td></tr>
</tbody></table></div>
<p class="mut" style="margin-top:14px">Vous hésitez ? Notre page <a href="/meilleur-iptv-france/">meilleure IPTV France</a> détaille les critères pour bien choisir.</p>
</div></section>'''
    + f'''<section class="sec"><div class="wrap g2">
<div><span class="kicker">Sport</span><h2>Le sport en direct</h2>
<p class="lead">Les chaînes sport font partie du catalogue : football, grands matchs et compétitions, en direct sur votre téléviseur. Toutes les catégories sont détaillées dans notre <a href="/chaines/">liste des chaînes IPTV</a>.</p>
<div class="btns"><a class="btn btn-g" href="/chaines/">Voir la liste des chaînes</a></div></div>
<div class="ph">{img(I["stadium"], "Match de football dans un stade éclairé la nuit, à regarder en direct en IPTV")}</div>
</div></section>'''
    + devices(links=True)
    + steps()
    + trial()
    + reviews("IPTV France avis : ce que disent nos clients", REVIEWS_HOME)
    + f'''<section class="sec"><div class="wrap">
<span class="kicker">Guides</span><h2>Bien démarrer</h2>
<div class="g4" style="margin-top:22px">
<a class="card" href="/meilleur-iptv-france/"><h3>Meilleur IPTV France</h3><p>Les critères pour choisir un bon fournisseur.</p></a>
<a class="card" href="/tarifs/"><h3>Tarifs</h3><p>Toutes les formules et le prix par mois.</p></a>
<a class="card" href="/installation/"><h3>Installation</h3><p>Smart IPTV, lecteurs et box Android.</p></a>
<a class="card" href="/faq/"><h3>IPTV ne fonctionne plus ?</h3><p>Les solutions aux problèmes courants.</p></a>
</div></div></section>'''
    + faq(home_faq)
    + ctaband()
)
write("/", page("/", f"IPTV France : abonnement sans engagement | {B}",
                 f"France IPTV : {CH} chaînes, {VOD} films et séries, essai gratuit 24 h sur WhatsApp. Abonnement IPTV pas cher, sans contrat ni renouvellement automatique.",
                 home_body,
                 ld=[{"@context": "https://schema.org", "@type": "Organization", "name": B, "url": BASE + "/"},
                     {"@context": "https://schema.org", "@type": "WebSite", "name": B, "url": BASE + "/", "inLanguage": LANG},
                     faq_ld(home_faq)]))

# ================================================================ MEILLEUR IPTV  (seed: meilleur iptv)
CUR_PAGE = "/meilleur-iptv-france/"
best_faq = [
    ("Quel est le meilleur IPTV en France ?",
     "Il n'existe pas de réponse unique : le meilleur IPTV est celui qui reste stable chez vous, aux heures de forte affluence, sur votre appareil. Le seul vrai test est l'essai : avec l'essai gratuit de 24&nbsp;h, vous vérifiez par vous-même avant de payer."),
    ("Comment reconnaître un bon fournisseur IPTV ?",
     "Un bon fournisseur IPTV propose un essai gratuit, affiche des prix clairs, ne vous engage pas dans un contrat, ne renouvelle pas l'abonnement sans votre accord et répond quand vous avez un problème."),
    ("Quel est le meilleur abonnement IPTV : 3, 6 ou 12 mois ?",
     f"Le prix par mois baisse avec la durée. Chez {B}, la formule {TIERS[0]} 12 mois revient à {money(p12['price']/12)} par mois, contre {money(p1['price'])} pour un seul mois." if p1 else
     f"Le prix par mois baisse avec la durée. Chez {B}, la formule {TIERS[0]} 12 mois revient à {money(p12['price']/12)} par mois."),
    ("Le meilleur IPTV est-il forcément le plus cher ?",
     "Non. Un prix élevé ne garantit pas la stabilité, et un prix très bas sans essai ni contact est un signal d'alerte. Comparez sur les critères de cette page."),
    ("Les meilleures offres IPTV proposent-elles un essai gratuit ?",
     "C'est un bon indicateur. Un fournisseur sûr de sa qualité vous laisse tester. Notre essai dure 24&nbsp;h, sans carte bancaire."),
]
crit = [
    ("Stabilité", "Pas de coupures aux heures de pointe ni pendant les matchs", f"Disponibilité annoncée de {UP}, vérifiable pendant l'essai"),
    ("Catalogue", "Nombre de chaines IPTV et de films et séries", f"{CH} chaînes, {VOD} films et séries"),
    ("Qualité d'image", "HD et 4K selon votre téléviseur", f"Formule {TIERS[-1]} pour la 4K"),
    ("Essai gratuit", "Pouvoir tester avant de payer", "24 h, sans carte bancaire, sur WhatsApp"),
    ("Engagement", "Pas de contrat, pas de renouvellement automatique", "Paiement unique, sans renouvellement automatique"),
    ("Prix", "Prix clairs, prix par mois visible", f"Dès {money(MIN_PRICE)}, 12 mois à {money(p12['price'])}"),
    ("Contact", "Un vrai moyen de joindre le service", "WhatsApp"),
    ("Appareils", "Smart TV, box Android, Fire TV Stick, mobile, PC", "Tous ces appareils, avec un guide d'installation"),
]
crit_rows = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in crit)
best_body = (
    hero("auditorium", "Spectateurs assis dans une salle sombre devant un écran, pour comparer les meilleurs IPTV",
         "Meilleur IPTV en France : comment bien choisir en 2026",
         "Quel est le meilleur IPTV ? Celui qui tient ses promesses chez vous, et le meilleur IPTV 2026 ne sera pas forcément celui de l'an dernier. Voici les critères concrets pour comparer les meilleurs abonnements IPTV et choisir un fournisseur IPTV fiable.",
         crumb="Meilleur IPTV France")
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Comparatif</span>
<h2>Les critères du meilleur abonnement IPTV</h2>
<p>Les classements « top IPTV » se ressemblent tous et changent souvent. Plutôt qu'une liste de noms, voici ce qu'il faut vérifier chez n'importe quel fournisseur IPTV en France, en comparant les offres IPTV fournisseur par fournisseur. Ce sont ces critères qui séparent les meilleures IPTV France des offres décevantes.</p>
</div><div class="wrap"><div class="tw" style="margin-top:22px"><table><thead><tr><th>Critère</th><th>Ce qu'il faut vérifier</th><th>{B}</th></tr></thead><tbody>{crit_rows}</tbody></table></div></div></section>'''
    + f'''<section class="sec alt"><div class="wrap g2">
<div class="ph">{img(I["servers"], "Baie de serveurs informatiques, base d'un fournisseur IPTV stable")}</div>
<div class="prose"><span class="kicker">Stabilité</span><h2>Le premier critère : la stabilité</h2>
<p>Le meilleur fournisseur IPTV n'est pas celui qui annonce le plus de chaînes, mais celui dont l'image ne se fige pas le soir d'un grand match. Le seul moyen de le savoir : tester aux heures où vous regardez vraiment la télévision.</p>
<p>C'est pour cela que l'essai gratuit de 24&nbsp;h existe : vous testez le soir, sur votre connexion et votre appareil. Chercher l'IPTV le meilleur sur le papier ne suffit pas : c'est chez vous qu'il doit faire ses preuves.</p></div>
</div></section>'''
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Vigilance</span><h2>Les signaux d'alerte avant de payer</h2>
<ul>
<li>Aucun essai possible avant de payer.</li>
<li>Une offre « à vie » ou un prix anormalement bas, sans contact joignable.</li>
<li>Un renouvellement automatique caché dans les conditions.</li>
<li>Aucune réponse quand vous posez une question avant d'acheter.</li>
<li>Une IPTV abonnement pas cher qui exige un paiement sans aucun essai.</li>
</ul>
<h3>Agence IPTV, revendeur ou fournisseur direct ?</h3>
<p>Que vous passiez par une agence IPTV, un revendeur ou directement par le service, demandez toujours qui vous répondra en cas de panne. Certaines agences IPTV revendent des accès sans assurer de support. Un fournisseur IPTV France sérieux vous donne un contact joignable avant même que vous payiez.</p>
<p>Les meilleurs IPTV France 2026 sont ceux qui passent tous ces tests, et la meilleure IPTV 2026 pour vous est celle qui reste fluide chez vous. Parmi les meilleures offres IPTV, retenez celles qui vous laissent essayer et ne vous engagent pas. Pour voir comment notre <a href="/">offre IPTV France</a> répond à chacun de ces critères, commencez par notre page d'accueil.</p>
</div></section>'''
    + price_brief("Notre offre, critère par critère",
              "Un abonnement IPTV 2026 clair : deux formules, plusieurs durées, aucun engagement. Notre IPTV abonnement premium reste sans contrat, quelle que soit la durée. Comparez chaque <a href=\"/tarifs/\">formule d'abonnement IPTV</a> sur notre page tarifs.")
    + trust() + devices("remote_tv", "Personne tenant une télécommande devant un téléviseur") + steps() + trial()
    + reviews() + faq(best_faq)
    + ctaband()
)
write("/meilleur-iptv-france/", page("/meilleur-iptv-france/",
      "Meilleur IPTV France 2027 : comparatif et critères",
      "Meilleur IPTV en France : les critères pour comparer les meilleurs abonnements IPTV en 2026 et choisir un fournisseur fiable. Essai gratuit 24 h.",
      best_body, ld=[crumbs_ld("/meilleur-iptv-france/", "Meilleur IPTV France"), faq_ld(best_faq)], og_img="auditorium"))

# ================================================================ TARIFS  (seed: abonnement iptv 12 mois)
CUR_PAGE = "/tarifs/"
tar_faq = [
    ("IPTV abonnement 12 mois prix : combien faut-il compter ?",
     f"L'abonnement IPTV 12 mois coûte {money(p12['price'])} en {TIERS[0]} et {money(d12['price'])} en {TIERS[-1]}, en paiement unique, sans renouvellement automatique."),
]
if p1:
    tar_faq.append(("Existe-t-il une IPTV 1 mois ?",
                    f"Oui, la formule {TIERS[0]} 1 mois est à {money(p1['price'])}. C'est pratique pour commencer, mais le prix par mois est plus bas sur les durées longues."))
tar_faq += [
    ("Peut-on avoir un abonnement IPTV à vie ?",
     "Nous ne proposons pas d'IPTV abonnement à vie. Notre durée la plus longue est de 12 mois, sans renouvellement automatique : vous restez libre."),
    ("Abonnement IPTV 12 mois Amazon : peut-on l'acheter sur Amazon ?",
     f"Les abonnements {B} se commandent uniquement sur WhatsApp, depuis les boutons de cette page."),
    ("Abonnement Smart IPTV : faut-il payer l'application en plus ?",
     "Smart IPTV est un lecteur : il ne fournit pas les chaînes. L'abonnement IPTV apporte le contenu, l'application sert à le lire. Certaines applications demandent leur propre activation auprès de leur éditeur ; voir notre <a href=\"/installation/\">guide d'installation</a>."),
    ("IPTV France 4K : quelle formule choisir ?",
     f"Pour la 4K, choisissez la formule {TIERS[-1]} : {', '.join('%s à %s' % (months_label(p['months']), money(p['price'])) for p in plans(TIERS[-1]))}."),
    ("Une IPTV pas chère est-elle fiable ?",
     "Le prix seul ne dit rien de la qualité. Avant de prendre une IPTV abonnement pas cher, testez-la : notre essai gratuit dure 24&nbsp;h, sans carte bancaire. La meilleure IPTV 2026 est celle qui tient vos tests, pas la moins chère."),
]
per_month_rows = "".join(
    f"<tr><td><b>{p['name']}</b></td><td>{months_label(p['months'])}</td><td><b>{money(p['price'])}</b></td><td>{money(p['price']/p['months'])}</td></tr>"
    for t in TIERS for p in plans(t))
tar_body = (
    hero("remote_hand", "Main tenant une télécommande noire pour choisir son abonnement IPTV 12 mois",
         "Abonnement IPTV 12 mois et toutes nos formules",
         f"Abonnement IPTV premium dès {money(MIN_PRICE)}, formule 12 mois à {money(p12['price'])}. Paiement unique, sans contrat, sans renouvellement automatique.",
         crumb="Tarifs")
    + pricing("Nos abonnements IPTV premium",
              "Choisir un abonnement premium IPTV, c'est choisir une formule et une durée. Le bouton ouvre WhatsApp avec un message déjà rempli pour la formule choisie.", after_cards=pay_info(refund=True))
    + f'''<section class="sec"><div class="wrap">
<span class="kicker">Calcul</span><h2>Pourquoi l'abonnement IPTV 12 mois est le moins cher</h2>
<p class="lead">Un abonnement IPTV 12 mois pas cher, c'est d'abord un prix par mois plus bas. Comparez :</p>
<div class="tw" style="margin-top:22px"><table><thead><tr><th>Formule</th><th>Durée</th><th>Prix</th><th>Prix par mois</th></tr></thead><tbody>{per_month_rows}</tbody></table></div>
<p class="mut" style="margin-top:14px">Pour une IPTV avec abonnement court, la formule 1 mois permet de commencer ; pour un abonnement IPTV 12 mois en France au meilleur prix mensuel, la formule 12 mois reste la plus avantageuse. Notre abonnement IPTV 12 mois France est pensé pour le public français. Vous découvrez le service ? Commencez par la présentation d'<a href="/">IPTV France One</a> : chaînes, films et séries, appareils compatibles.</p>
</div></section>'''
    + f'''<section class="sec alt"><div class="wrap g2">
<div class="prose"><span class="kicker">4K</span><h2>IPTV France 4K : la formule {TIERS[-1]}</h2>
<p>Vous avez un téléviseur 4K ? L'IPTV abonnement premium {TIERS[-1]} est faite pour profiter de l'image en 4K sur les contenus disponibles dans cette qualité. Pour la 4K, prévoyez une connexion internet suffisante (voir notre <a href="/faq/">FAQ</a>). Pour voir ce qui est inclus, parcourez nos <a href="/chaines/">chaînes IPTV par catégorie</a>.</p></div>
<div class="ph">{img(I["remote_table"], "Télécommande posée devant un téléviseur, pour une IPTV en 4K")}</div>
</div></section>'''
    + trust() + steps() + devices() + reviews() + faq(tar_faq)
    + ctaband(("Guide d'installation", "/installation/"))
)
offers = [{"@type": "Offer", "name": "%s %s" % (plan_title(p["name"]), months_label(p["months"])), "price": "%.2f" % p["price"],
           "priceCurrency": "EUR" if CUR == "€" else CUR, "availability": "https://schema.org/InStock",
           "url": BASE + "/tarifs/"} for p in C["plans"]]
write("/tarifs/", page("/tarifs/",
      f"Abonnement IPTV France 12 mois dès {money_plain(MIN_12)}",
      f"Abonnement IPTV 12 mois à {money(p12['price'])}, formules {', '.join(TIERS)} dès {money(MIN_PRICE)}. IPTV pas cher, sans engagement, essai gratuit 24 h.",
      tar_body, ld=[crumbs_ld("/tarifs/", "Tarifs"),
                    {"@context": "https://schema.org", "@type": "Product", "name": "Abonnement IPTV %s" % B, "brand": {"@type": "Brand", "name": B},
                     "description": f"Abonnement IPTV : {CH} chaînes, {VOD} films et séries.",
                     "offers": {"@type": "AggregateOffer", "lowPrice": "%.2f" % MIN_PRICE, "highPrice": "%.2f" % max(ALL_PRICES),
                                "priceCurrency": "EUR" if CUR == "€" else CUR, "offerCount": len(offers), "offers": offers}},
                    faq_ld(tar_faq)], og_img="remote_hand"))

# ================================================================ INSTALLATION  (seed: Smart IPTV)
CUR_PAGE = "/installation/"
inst_faq = [
    ("Quelle est la meilleure application IPTV ?",
     "Cela dépend de l'appareil : Smart IPTV ou IBO Player sur Smart TV Samsung et LG, TiviMate ou IPTV Smarters Pro sur box Android et Fire TV Stick, IPTV Smarters Pro sur iPhone et iPad, VLC sur ordinateur."),
    ("Quel est le meilleur lecteur IPTV pour Android ?",
     "Sur box Android et Android TV, TiviMate est très apprécié pour son guide des programmes ; IPTV Smarters Pro est plus simple à prendre en main. C'est aussi notre réponse à la recherche « meilleur application IPTV Android » ou « meilleur app IPTV Android ». TiviMate se trouve sur Google Play ; IPTV Smarters Pro n’est plus sur Google Play depuis 2023 et se télécharge en APK depuis son site officiel, <a href=\"https://getiptvsmarters.com/download\" target=\"_blank\" rel=\"noopener\">getiptvsmarters.com/download</a>."),
    ("Smart IPTV est-elle gratuite ?",
     "Smart IPTV propose une période d'essai, puis une activation payante directement auprès de son éditeur. Ce paiement concerne l'application, pas le contenu."),
    ("Peut-on télécharger un lecteur IPTV gratuit sur Android ?",
     "Oui. IPTV Smarters Pro, par exemple, se télécharge gratuitement en APK depuis son site officiel, <a href=\"https://getiptvsmarters.com/download\" target=\"_blank\" rel=\"noopener\">getiptvsmarters.com/download</a> : il n’est plus sur Google Play depuis 2023, et les applications à ce nom sur Google Play sont des copies d’autres développeurs. Téléchargez toujours un lecteur depuis sa source officielle."),
    ("Un boitier IPTV sans abonnement permet-il de regarder les chaînes ?",
     "Non. Un boîtier ou une application ne sont que des lecteurs. Sans abonnement IPTV, il n'y a rien à lire."),
    ("Quel est le meilleur boîtier IPTV ?",
     "Choisissez une box Android TV récente, compatible 4K si votre téléviseur l'est, avec un port Ethernet pour une connexion stable. Une clé Fire TV Stick est une alternative compacte."),
    ("Qu'est-ce qu'un code IPTV ?",
     "C'est l'ensemble de vos accès : identifiant, mot de passe et adresse du serveur, ou un lien M3U. Vous les recevez sur WhatsApp après la commande ou pour l'essai gratuit."),
    ("IPTV Smarters Pro abonnement : faut-il payer dans l'application ?",
     "IPTV Smarters Pro est un lecteur : vous y entrez simplement les identifiants de votre abonnement IPTV."),
]
# Official player download pages (also used by /appareils/). Never a Google Play link for IPTV Smarters Pro.
PLAYER_DL = {
    "Smart IPTV": "https://siptv.app/",
    "IBO Player": "https://iboplayer.com/",
    "TiviMate": "https://play.google.com/store/apps/details?id=ar.tvplayer.tv",
    "IPTV Smarters Pro": "https://getiptvsmarters.com/download",
    "VLC": "https://www.videolan.org/vlc/",
    "Smarters Player Lite": "https://apps.apple.com/fr/app/smarters-player-lite/id1628995509",
}


def player_cell(names):
    return "<br>".join(
        '<b>%s</b> <a href="%s" target="_blank" rel="noopener" aria-label="Télécharger %s (source officielle)" '
        'style="font-size:.85rem;font-weight:700;white-space:nowrap">↓ Télécharger</a>' % (n, PLAYER_DL[n], n) for n in names)


apps_rows = "".join(f"<tr><td><b>{a}</b></td><td>{player_cell(b)}</td><td>{c}</td></tr>" for a, b, c in [
    ("Smart TV Samsung / LG", ["Smart IPTV", "IBO Player"], "Boutique d'applications du téléviseur"),
    ("Box Android / Android TV", ["TiviMate", "IPTV Smarters Pro"], "Google Play (TiviMate) ou site officiel (IPTV Smarters Pro)"),
    ("Fire TV Stick (boîtier IPTV Amazon)", ["TiviMate", "IPTV Smarters Pro"], "Amazon Appstore ou application Downloader"),
    ("iPhone / iPad", ["Smarters Player Lite"], "App Store"),
    ("Smartphone Android", ["IPTV Smarters Pro"], "Site officiel (APK)"),
    ("PC / Mac", ["VLC"], "Site officiel de VLC"),
])
inst_body = (
    hero("remote_tv", "Personne tenant une télécommande devant un téléviseur pour installer Smart IPTV",
         "Comment installer IPTV sur tous vos appareils",
         "Quelle application choisir, comment l'installer et où entrer vos identifiants. Le guide pour Smart TV, box Android, Fire TV Stick, mobile et ordinateur.",
         crumb="Installation")
    + f'''<section class="sec"><div class="wrap g2">
<div class="prose"><span class="kicker">Smart IPTV</span><h2>Smart IPTV, c'est quoi ?</h2>
<p>Smart IPTV est une application de lecture installée sur de nombreuses Smart TV Samsung et LG. Elle ne contient aucune chaîne : elle lit la liste que vous lui donnez.</p>
<h3>Installer Smart IPTV sur votre téléviseur</h3>
<ol><li>Ouvrez la boutique d'applications de votre Smart TV et installez Smart IPTV.</li>
<li>Lancez l'application et notez l'adresse MAC affichée à l'écran.</li>
<li>Sur le site officiel de l'application, indiquez cette adresse MAC et votre lien M3U.</li>
<li>Redémarrez l'application : vos chaînes apparaissent.</li></ol></div>
<div class="ph">{img(I["tv_cabinet"], "Téléviseur à écran plat sur un meuble, prêt pour l'application Smart IPTV")}</div>
</div></section>'''
    + f'''<section class="sec alt"><div class="wrap">
<span class="kicker">Applications</span><h2>Les meilleurs lecteurs IPTV par appareil</h2>
<p class="lead">Un lecteur IPTV (ou lecteur pour IPTV) est l'application qui affiche vos chaînes. Vous cherchez la « meilleur application IPTV », la « meilleur appli IPTV » ou les « meilleurs lecteur IPTV » ? La réponse dépend de votre appareil :</p>
<div class="tw" style="margin-top:22px"><table><thead><tr><th>Appareil</th><th>Applications conseillées</th><th>Où la trouver</th></tr></thead><tbody>{apps_rows}</tbody></table></div>
<p class="mut" style="margin-top:14px">D'autres noms circulent, comme Pi Player IPTV ou TVNado : quel que soit le lecteur, installez-le uniquement depuis la boutique officielle de votre appareil.</p>
<p class="note">Le lecteur et le contenu sont deux choses différentes : l'application lit, l'abonnement fournit les chaînes. Un boîtier IPTV sans abonnement ne donne accès à aucune chaîne.</p>
<p class="mut" style="margin-top:14px">Un abonnement IPTV pas cher ne sert à rien sans un bon lecteur : choisissez d'abord l'application adaptée à votre écran.</p>
</div></section>'''
    + f'''<section class="sec"><div class="wrap g2">
<div class="ph">{img(I["android"], "Homme tenant un smartphone Android pour installer la meilleure application IPTV Android")}</div>
<div class="prose"><span class="kicker">Android</span><h2>Box Android et IPTV Android TV</h2>
<p>Box Android, Android TV box, boitier Android TV, boitier TV Android, boîtier Android pour TV ou box TV Android TV : tous ces noms désignent le même petit appareil qui fait de votre téléviseur une Smart TV Android.</p>
<p>Sur une box Android ou un téléviseur Android TV, installez TiviMate depuis Google Play, et IPTV Smarters Pro en APK depuis son site officiel, <a href="https://getiptvsmarters.com/download" target="_blank" rel="noopener">getiptvsmarters.com/download</a> (il n’est plus sur Google Play depuis 2023). Les meilleures applications IPTV Android sont TiviMate, pour son guide des programmes, et IPTV Smarters Pro, pour sa simplicité. Que vous ayez cherché « meilleur appli IPTV Android » ou « meilleurs applications IPTV Android », ce sont nos deux choix.</p>
<h3>Android TV IPTV : la configuration</h3>
<p>Ouvrez le lecteur, choisissez la connexion par identifiants (ou par lien M3U), entrez les accès reçus sur WhatsApp, puis laissez la liste se charger.</p>
<h3>IPTV Freebox</h3>
<p>Les Freebox fonctionnant sous Android TV permettent aussi d'installer un lecteur depuis Google Play.</p>
<h3>Fire TV Stick</h3>
<p>Sur la clé d'Amazon, installez l'application depuis l'Appstore, ou utilisez l'application Downloader si votre lecteur n'y figure pas. Ouvrez ensuite le lecteur et entrez vos identifiants.</p></div>
</div></section>'''
    + f'''<section class="sec alt"><div class="wrap g2">
<div class="prose"><span class="kicker">Accès</span><h2>Code IPTV : où entrer vos identifiants</h2>
<p>Après la commande ou pour l'essai, vous recevez votre code IPTV sur WhatsApp : identifiant, mot de passe et adresse du serveur, ou un lien M3U.</p>
<ul><li><b>Lien M3U</b> : à coller dans Smart IPTV, VLC ou un autre logiciel IPTV.</li>
<li><b>Identifiant + mot de passe + serveur</b> : à entrer dans IPTV Smarters Pro, TiviMate ou IBO Player.</li></ul>
<p>Besoin d'aide ? Envoyez-nous votre appareil et votre lecteur sur WhatsApp, nous vous guidons.</p>
<div class="btns"><a class="btn btn-wa" href="{WA_INFO}" target="_blank" rel="noopener">Aide à l'installation</a></div></div>
<div class="ph">{img(I["phone_sil"], "Silhouette d'une personne tenant un smartphone pour recevoir son code IPTV")}</div>
</div></section>'''
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Matériel</span><h2>Les meilleurs boîtiers IPTV : nos critères</h2>
<p>La recherche « meilleurs boitier IPTV » revient souvent. Plutôt qu'un modèle précis, voici ce qui compte :</p>
<ul><li>Android TV récent, pour accéder à Google Play et aux meilleurs lecteurs IPTV.</li>
<li>Sortie 4K si votre téléviseur est 4K.</li>
<li>Port Ethernet : une connexion filaire est plus stable que le Wi-Fi.</li>
<li>Assez de mémoire pour que l'application reste fluide.</li></ul>
<p>Pas encore abonné ? Découvrez notre <a href="/">IPTV France sans engagement</a>, avec essai gratuit de 24&nbsp;h.</p>
</div></section>'''
    + steps() + trust() + reviews() + faq(inst_faq)
    + ctaband()
)
write("/installation/", page("/installation/",
      "Installer IPTV en 2027 : guide Smart TV, Android, Fire TV",
      "Installer Smart IPTV, choisir le meilleur lecteur IPTV (TiviMate, IPTV Smarters Pro, IBO Player, VLC), box Android, Fire TV Stick et code IPTV.",
      inst_body, ld=[crumbs_ld("/installation/", "Installation"), faq_ld(inst_faq)], og_img="remote_tv"))

# ================================================================ CHAINES  (seed: liste chaîne iptv)
CUR_PAGE = "/chaines/"
cat = [("Chaînes françaises", "Les chaînes généralistes et thématiques françaises."),
       ("Sport", "Football et grandes compétitions en direct."),
       ("Cinéma", "Chaînes de films, en plus du catalogue à la demande."),
       ("Séries", "Chaînes de séries et séries à la demande."),
       ("Information", "Chaînes d'info en continu."),
       ("Jeunesse", "Programmes pour les enfants."),
       ("Documentaires", "Nature, histoire, sciences."),
       ("International", "Chaînes d'autres pays et en d'autres langues.")]
# Genre photos (Pexels, free licence, verified by the owner). (id, height of the 1200px version, alt with page keyword)
CAT_IMG = {
    "Chaînes françaises": (5813753, 800, "Liste chaîne IPTV : un père et ses deux fils regardent la télévision sur le canapé du salon"),
    "Sport": (4777979, 800, "Liste chaîne IPTV sport : match de football en direct sur téléviseur"),
    "Cinéma": (7513460, 800, "Liste chaîne IPTV cinéma : salle obscure, public face au grand écran"),
    "Séries": (9807277, 800, "Liste chaîne IPTV séries : amis installés sur un canapé devant la télévision le soir"),
    "Information": (10464798, 800, "Liste chaîne IPTV info : journaliste au micro filmée par un caméraman en reportage"),
    "Jeunesse": (4474021, 800, "Liste chaîne IPTV jeunesse : une mère et ses deux enfants applaudissent devant la télé"),
    "Documentaires": (26926276, 824, "Liste chaîne IPTV documentaires : éléphant dans la savane au pied d’une montagne enneigée"),
    "International": (12381329, 800, "Liste chaîne IPTV internationale : globe terrestre illuminé dans une salle sombre"),
}


def pexels(pid, w):
    return "https://images.pexels.com/photos/%d/pexels-photo-%d.jpeg?auto=compress&cs=tinysrgb&w=%d" % (pid, pid, w)


def genre_card(name, desc):
    pid, h, alt = CAT_IMG[name]
    srcset = ", ".join("%s %dw" % (pexels(pid, w), w) for w in (480, 800, 1200))
    return ('<div class="gcard"><div class="gimg"><img src="%s" srcset="%s" '
            'sizes="(max-width: 900px) 50vw, 270px" alt="%s" width="1200" height="%d" loading="lazy" decoding="async"></div>'
            '<div class="gbody"><h3>%s</h3><p>%s</p></div></div>' % (pexels(pid, 1200), srcset, esc(alt), h, name, desc))


cat_html = "".join(genre_card(a, b) for a, b in cat)
ch_faq = [
    ("Où trouver la liste des chaines IPTV complète ?",
     f"Demandez-la sur WhatsApp : nous vous envoyons la liste des chaînes IPTV à jour. Pendant l'essai gratuit de 24&nbsp;h, vous la voyez aussi directement dans votre lecteur."),
    ("Combien de chaînes contient l'abonnement ?",
     f"L'abonnement donne accès à {CH} chaînes et à {VOD} films et séries."),
    ("Que veut dire « IPTV M3U list » ?",
     "C'est le nom anglais de la liste M3U. On voit aussi « IPTV list M3U », « M3U IPTV liste » ou « M3U liste IPTV » : il s'agit toujours du même fichier qui contient vos chaînes."),
    ("Qu'est-ce que l'EPG ?",
     "L'EPG (guide électronique des programmes) affiche ce qui passe maintenant et ensuite sur chaque chaîne, directement dans votre lecteur IPTV."),
    ("Qu'est-ce qu'une liste M3U IPTV ?",
     "C'est un lien ou un fichier qui contient la liste de lecture IPTV : toutes les chaînes, prêtes à être lues par Smart IPTV, VLC ou un autre lecteur."),
    ("Peut-on regarder le football avec l'IPTV ?",
     "Les chaînes sport font partie du catalogue. Pendant l'essai gratuit, vérifiez que les chaînes qui vous intéressent y sont et que l'image reste fluide pendant un match."),
]
ch_body = (
    hero("crowd", "Spectateurs regardant un match de football dans un stade, chaînes sport IPTV",
         f"Liste chaîne IPTV : les chaînes de {B}",
         f"{CH} chaînes classées par catégories, avec guide des programmes (EPG), plus {VOD} films et séries. Demandez la liste des chaînes IPTV complète sur WhatsApp.",
         crumb="Chaînes", stats=True)
    + f'''<section class="sec"><div class="wrap">
<span class="kicker">Catégories</span><h2>La liste des chaines IPTV par catégorie</h2>
<p class="lead">La liste des chaînes IPTV est organisée par catégories dans votre lecteur, pour trouver rapidement ce que vous cherchez. Exemples de catégories :</p>
<div class="ggrid" style="margin-top:22px">{cat_html}</div>
<p class="mut" style="margin-top:18px">Vous cherchez une « liste chaine IPTV » ou une « liste chaines IPTV » à jour ? Demandez-la sur WhatsApp : nous vous envoyons la liste IPTV en vigueur. Toutes ces catégories font partie de notre <a href="/">service IPTV France</a>.</p>
<div class="btns"><a class="btn btn-wa" href="{WA_LIST}" target="_blank" rel="noopener">Recevoir la liste complète</a></div>
</div></section>'''
    + f'''<section class="sec alt"><div class="wrap g2">
<div class="prose"><span class="kicker">Sport</span><h2>IPTV sport et football</h2>
<p>IPTV sports : football, grands matchs et compétitions sont dans les catégories sport. Pour l'IPTV foot comme pour les autres sports, la stabilité compte plus que tout : un match ne se regarde pas en différé. Testez les chaînes de football pendant un vrai match grâce à l'essai gratuit de 24&nbsp;h.</p>
<p>Pour l'IPTV football en 4K, choisissez la formule {TIERS[-1]}.</p></div>
<div class="ph">{img(I["stadium"], "Match de football la nuit dans un stade, IPTV football en direct")}</div>
</div></section>'''
    + f'''<section class="sec"><div class="wrap g2">
<div class="ph">{img(I["remote_tv"], "Personne avec une télécommande consultant le guide des programmes EPG")}</div>
<div class="prose"><span class="kicker">EPG</span><h2>EPG : le guide des programmes</h2>
<p>L'EPG affiche le programme en cours et à venir sur chaque chaîne. Il s'affiche dans les lecteurs qui le prennent en charge, comme TiviMate ou IPTV Smarters Pro.</p>
<h3>Liste M3U et liste de lecture IPTV</h3>
<p>Votre liste M3U IPTV, ou liste IPTV M3U, est la liste de lecture qui contient toutes les chaînes. Vous la recevez avec vos accès, à coller dans votre lecteur : voir le <a href="/installation/">guide d'installation</a>.</p></div>
</div></section>'''
    + ctaband()
    + trust() + steps() + reviews() + faq(ch_faq)
    + ctaband()
)
write("/chaines/", page("/chaines/",
      f"Liste chaîne IPTV : {count_fr(CH)} chaînes et sport",
      f"Liste chaîne IPTV : {CH} chaînes par catégories, IPTV sport et football, EPG, liste M3U et {VOD} films et séries. Liste complète sur WhatsApp.",
      ch_body, ld=[crumbs_ld("/chaines/", "Chaînes"), faq_ld(ch_faq)], og_img="crowd"))

# ================================================================ FAQ  (seed: iptv ne fonctionne plus)
CUR_PAGE = "/faq/"
faq_items = [
    ("Comment choisir un service IPTV stable avec une bonne qualité d'image en France ?",
     "Testez-le avant de payer, le soir et pendant un match, sur votre propre connexion. Un essai gratuit est le meilleur moyen de juger la stabilité et la qualité d'image."),
    ("Comment choisir un fournisseur IPTV garantissant une bonne fluidité en France ?",
     "Vérifiez qu'il propose un essai, qu'il répond quand vous le contactez et qu'il n'impose ni contrat ni renouvellement automatique. Notre page <a href=\"/meilleur-iptv-france/\">meilleur IPTV France</a> détaille ces critères."),
    ("Quelles caractéristiques techniques garantissent une IPTV stable ?",
     "Des serveurs dimensionnés pour les heures de pointe côté fournisseur, et chez vous une connexion suffisante, de préférence en Ethernet, avec un lecteur IPTV à jour."),
    ("Quels sont les critères pour un service IPTV fiable et sans interruption ?",
     "Stabilité aux heures de pointe, prix clairs, essai gratuit, pas de renouvellement automatique et un contact qui répond."),
    ("Quel est le meilleur serveur IPTV ?",
     "Celui qui reste fluide chez vous aux heures où vous regardez. Le seul moyen de le savoir est de tester."),
    ("Quel serveur pour IPTV ?",
     "Vous n'avez pas de serveur à choisir : l'adresse du serveur fait partie des accès que nous vous envoyons. Vous l'entrez dans votre lecteur."),
    ("Comment fonctionne un serveur IPTV ?",
     "Le serveur IPTV reçoit les chaînes et les diffuse sur internet. Votre lecteur s'y connecte avec vos identifiants et affiche le flux."),
    ("Comment fonctionne un système de diffusion de télévision via internet ?",
     "Les chaînes sont envoyées sous forme de flux vidéo via internet (protocole IP) au lieu de passer par l'antenne, le satellite ou le câble. Une application les lit sur votre écran."),
    ("Quelle connexion Internet faut-il pour regarder l'IPTV en HD ?",
     "Comptez généralement au moins 10 Mbit/s par écran pour la HD, et environ 25 Mbit/s pour la 4K. Une connexion filaire est plus stable que le Wi-Fi."),
    ("Quels équipements sont nécessaires pour recevoir la télévision par protocole IP ?",
     "Une connexion internet, un appareil (Smart TV, box Android, Fire TV Stick, smartphone ou ordinateur), une application de lecture IPTV et un abonnement."),
    ("Quel est le boîtier IPTV le plus performant ?",
     "Une box Android TV récente, compatible 4K, avec port Ethernet et assez de mémoire. Voir nos critères, et comment <a href=\"/installation/\">installer IPTV Smarters ou TiviMate sur votre box</a>, dans notre guide."),
    ("Quel est le meilleur serveur IPTV en France ?",
     "Celui qui reste stable chez vous le soir et pendant les matchs. Testez-le pendant 24&nbsp;h avec notre essai gratuit."),
    ("Quel est l'IPTV le plus complet ?",
     f"Regardez le nombre de chaînes, le catalogue de films et séries et le guide des programmes. {B} propose {CH} chaînes et {VOD} films et séries."),
    ("Quel est le meilleur abonnement IPTV en France ?",
     "Celui qui passe vos tests pendant l'essai, à un prix clair et sans engagement. Comparez <a href=\"/tarifs/\">les prix de chaque abonnement IPTV</a> sur notre page tarifs."),
    ("Quel est le meilleur abonnement IPTV pour box Android ?",
     "Tout abonnement IPTV fonctionne sur box Android avec un bon lecteur comme TiviMate ou IPTV Smarters Pro. Choisissez la formule 4K si votre box et votre TV sont 4K."),
    ("Faut-il un VPN pour IPTV ?",
     "Un VPN n'est pas obligatoire. Il chiffre votre connexion ; selon votre fournisseur d'accès, il peut améliorer ou au contraire réduire la fluidité. Testez avec et sans."),
    ("IPTV lien M3U : qu'est-ce qu'un lien IPTV ?",
     "Un lien IPTV (ou lien M3U) est l'adresse de votre liste de chaînes. Vous le collez dans votre lecteur. Ne partagez jamais vos liens IPTV : ils sont liés à votre abonnement."),
]
fix_steps = [
    ("Redémarrez tout", "Éteignez la box internet, le téléviseur ou la box Android pendant 30 secondes, puis rallumez."),
    ("Vérifiez votre connexion", "Faites un test de débit sur le même appareil. Passez en Ethernet si possible."),
    ("Vérifiez vos accès", "Identifiant, mot de passe, adresse du serveur ou lien M3U : une seule faute de frappe bloque tout. Vérifiez aussi la date de fin de votre abonnement."),
    ("Mettez à jour le lecteur", "Mettez à jour l'application, videz son cache, ou testez un autre lecteur IPTV."),
    ("Testez avec et sans VPN", "Si vous utilisez un VPN, désactivez-le ; si vous n'en utilisez pas, l'essayer peut aider dans certains cas."),
    ("Écrivez-nous", "Toujours bloqué ? Envoyez-nous votre appareil, votre lecteur et une photo du message d'erreur sur WhatsApp."),
]
fix_html = "".join(f'<div class="card"><div class="ico">{i+1}</div><h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate(fix_steps))
faqp_body = (
    hero("cables", "Câbles réseau branchés, diagnostic quand l'IPTV ne fonctionne plus",
         "IPTV ne fonctionne plus : solutions et questions fréquentes",
         "Image figée, écran noir, chaînes qui ne chargent plus ? Suivez ces étapes dans l'ordre, puis consultez les réponses aux questions les plus posées.",
         crumb="FAQ", ctas=False)
    + f'''<section class="sec"><div class="wrap">
<span class="kicker">Dépannage</span><h2>Votre IPTV ne fonctionne plus ? 6 étapes</h2>
<div class="g3" style="margin-top:22px">{fix_html}</div>
<div class="btns"><a class="btn btn-wa" href="{WA_HELP}" target="_blank" rel="noopener">Obtenir de l'aide sur WhatsApp</a></div>
</div></section>'''
    + f'''<section class="sec alt"><div class="wrap g2">
<div class="prose"><span class="kicker">Stabilité</span><h2>IPTV stable : ce qui compte</h2>
<p>Une IPTV stable dépend de deux côtés : le serveur IPTV du fournisseur, qui doit tenir les heures de pointe, et votre installation (débit, Wi-Fi ou Ethernet, lecteur à jour).</p>
<h3>Serveur IPTV, lien IPTV et VPN</h3>
<p>L'adresse du serveur et votre lien M3U font partie des accès que nous vous envoyons. IPTV lien M3U ou identifiants : les deux méthodes fonctionnent selon votre lecteur. Un VPN pour IPTV reste facultatif : testez avec et sans pour voir ce qui fonctionne le mieux chez vous.</p></div>
<div class="ph">{img(I["datacenter"], "Salle de serveurs avec câbles bleus, infrastructure d'un service IPTV stable")}</div>
</div></section>'''
    + faq(faq_items, "Toutes les questions fréquentes")
    + trust() + steps() + trial() + reviews()
    + ctaband()
)
write("/faq/", page("/faq/",
      f"IPTV ne fonctionne plus ? Solutions et FAQ | {B}",
      "IPTV ne fonctionne plus : 6 étapes pour réparer. Serveur IPTV, lien M3U, VPN pour IPTV, IPTV stable, connexion nécessaire : toutes les réponses.",
      faqp_body, ld=[crumbs_ld("/faq/", "FAQ"), faq_ld(faq_items)], og_img="cables"))

# ================================================================ APPAREILS  (devices: which players work where)
CUR_PAGE = "/appareils/"
INST = '<a href="/installation/">guide d\'installation</a>'
DEV = [
    dict(id="smart-tv-samsung", name="Smart TV Samsung", diff="Moyen",
         apps=["Smart IPTV", "IBO Player"],
         intro="Les Smart TV Samsung récentes fonctionnent sous Tizen, le système de Samsung. Pas besoin de boîtier : le lecteur IPTV s'installe directement sur le téléviseur, depuis sa boutique d'applications. Smart IPTV et IBO Player sont les deux lecteurs les plus utilisés sur ces téléviseurs.",
         steps=["Connectez le téléviseur à internet, de préférence par câble Ethernet.",
                "Ouvrez la boutique Apps de Samsung et recherchez Smart IPTV ou IBO Player.",
                "Lancez l'application une première fois : elle affiche l'identifiant de l'appareil (adresse MAC).",
                "Envoyez-nous le modèle du téléviseur sur WhatsApp et poursuivez avec le " + INST + "."],
         tip="Selon l'année du modèle et le pays, une application peut ne pas apparaître dans la boutique. Une clé Fire TV Stick ou une box Android branchée en HDMI règle alors le problème.",
         img=("tv_cabinet", "Téléviseur à écran plat sur un meuble, prêt pour le lecteur Smart IPTV")),
    dict(id="smart-tv-lg", name="Smart TV LG", diff="Moyen",
         apps=["Smart IPTV", "IBO Player"],
         intro="Les Smart TV LG utilisent webOS. Comme chez Samsung, le lecteur IPTV s'installe directement sur le téléviseur, sans matériel supplémentaire.",
         steps=["Vérifiez que le téléviseur est bien connecté à internet.",
                "Ouvrez le LG Content Store et recherchez votre lecteur.",
                "Installez-le, puis ouvrez-le pour afficher l'identifiant de l'appareil.",
                "Écrivez-nous sur WhatsApp avec le modèle de votre TV pour la suite."],
         tip="Smart IPTV et IBO Player sont des lecteurs : ils peuvent demander leur propre activation auprès de leur éditeur, indépendamment de votre abonnement IPTV.",
         img=("remote_hand", "Main tenant une télécommande pour ouvrir un lecteur IPTV sur une Smart TV")),
    dict(id="box-android", name="Box Android", diff="Facile",
         apps=["TiviMate", "IPTV Smarters Pro", "VLC"],
         intro="Une box Android, qu'on appelle aussi Android TV box ou boitier Android TV, se branche en HDMI sur n'importe quel téléviseur et le transforme en Smart TV. C'est un boîtier IPTV très souple : la plupart des lecteurs IPTV existent sur Android.",
         steps=["Branchez la box en HDMI et connectez-la à internet (Ethernet conseillé).",
                "Connectez-vous à votre compte Google sur la box.",
                "Installez votre lecteur IPTV depuis Google Play.",
                "Ouvrez-le et saisissez les accès reçus sur WhatsApp."],
         tip="Préférez une box certifiée Android TV : elle donne accès à Google Play. Certaines box d'entrée de gamme tournent sur un Android non officiel, sans Google Play.",
         img=("remote_table", "Télécommande posée devant un téléviseur relié à une box Android")),
    dict(id="android-tv", name="Android TV", diff="Facile",
         apps=["TiviMate", "IPTV Smarters Pro", "VLC"],
         intro="De nombreux téléviseurs (Sony, Philips ou TCL, entre autres) intègrent Android TV ou Google TV. L'IPTV Android TV fonctionne alors sans aucun boîtier : le lecteur s'installe directement sur la TV. Côté IPTV Freebox, les Freebox qui tournent sous Android TV fonctionnent de la même manière.",
         steps=["Ouvrez Google Play depuis le menu du téléviseur.",
                "Recherchez votre lecteur et installez-le.",
                "Ouvrez-le et choisissez la connexion par identifiants.",
                "Saisissez les accès reçus sur WhatsApp."],
         tip="TiviMate est pensé pour la télécommande et affiche un guide des programmes clair : pour beaucoup d'utilisateurs, c'est la meilleure application IPTV sur Android TV au quotidien.",
         img=("remote_tv", "Personne tenant une télécommande devant un téléviseur, pour l'IPTV Android TV")),
    dict(id="fire-tv-stick", name="Fire TV Stick", diff="Moyen",
         apps=["TiviMate", "IPTV Smarters Pro", "VLC"],
         intro="La Fire TV Stick est une petite clé HDMI d'Amazon. Ce boîtier IPTV Amazon se branche à l'arrière du téléviseur et convient très bien à une TV ancienne ou non connectée.",
         steps=["Branchez la clé sur un port HDMI et connectez-la au Wi-Fi.",
                "Cherchez votre lecteur dans l'Appstore Amazon.",
                "S'il n'y figure pas, installez l'application Downloader, puis autorisez-la dans les paramètres à installer des applications.",
                "Ouvrez le lecteur et entrez vos accès."],
         tip="Si le Wi-Fi est faible derrière le téléviseur, rapprochez la box internet ou utilisez l'adaptateur Ethernet d'Amazon pour Fire TV.",
         img=None),
    dict(id="iphone-ipad", name="iPhone et iPad", diff="Facile",
         apps=["IPTV Smarters Pro", "VLC"],
         intro="Sur iPhone et iPad, l'IPTV se regarde partout dans la maison, sans téléviseur. Le nom exact de l'application IPTV Smarters peut varier sur l'App Store.",
         steps=["Ouvrez l'App Store.",
                "Installez votre lecteur IPTV.",
                "Ouvrez-le et ajoutez votre compte avec les accès reçus sur WhatsApp."],
         tip="Avec AirPlay, vous pouvez envoyer l'image vers une Apple TV ou un téléviseur compatible AirPlay, si le lecteur le permet.",
         img=("phone_night", "Smartphone tenu en main la nuit, pour regarder l'IPTV sur iPhone ou iPad")),
    dict(id="smartphone-android", name="Smartphone Android", diff="Facile",
         apps=["IPTV Smarters Pro", "VLC"],
         intro="Votre smartphone Android devient un téléviseur de poche. Les lecteurs s'installent depuis Google Play, comme n'importe quelle application.",
         steps=["Ouvrez Google Play.",
                "Installez votre lecteur IPTV.",
                "Ajoutez votre compte avec les accès reçus sur WhatsApp."],
         tip="Sur le réseau mobile, la vidéo HD consomme beaucoup de données : préférez le Wi-Fi.",
         img=("android", "Homme tenant un smartphone Android, prêt pour un lecteur IPTV")),
    dict(id="pc-mac", name="PC et Mac", diff="Facile",
         apps=["VLC"],
         intro="Sur ordinateur, un logiciel IPTV suffit : pas besoin de matériel en plus. VLC est un lecteur IPTV gratuit qui fonctionne sur Windows comme sur Mac.",
         steps=["Téléchargez VLC depuis son site officiel, videolan.org.",
                "Installez-le, puis ouvrez-le.",
                "Dans le menu, choisissez l'ouverture d'un flux réseau et collez le lien reçu sur WhatsApp."],
         tip="Branchez l'ordinateur en Ethernet et mettez en pause les téléchargements en cours pour une image plus fluide.",
         img=None),
]
# Official download sources only (checked 2026-11-30). Key: (player, device id) or player.
# IPTV Smarters Pro: removed from Google Play in 2023 -> never link the Google Play copies, and not iptvsmarters.com (dead).
# Android-type sections use the official download page getiptvsmarters.com/download (APK).
# iOS = official "Smarters Player Lite" by WHMCS Smarters on the App Store.
APP_LINKS = {
    "Smart IPTV": PLAYER_DL["Smart IPTV"],
    "IBO Player": PLAYER_DL["IBO Player"],
    "TiviMate": PLAYER_DL["TiviMate"],
    "VLC": PLAYER_DL["VLC"],
    ("IPTV Smarters Pro", "iphone-ipad"): PLAYER_DL["Smarters Player Lite"],
    ("IPTV Smarters Pro", "box-android"): "https://getiptvsmarters.com/download",
    ("IPTV Smarters Pro", "android-tv"): "https://getiptvsmarters.com/download",
    ("IPTV Smarters Pro", "fire-tv-stick"): "https://getiptvsmarters.com/download",
    ("IPTV Smarters Pro", "smartphone-android"): "https://getiptvsmarters.com/download",
}


def app_pill(app, dev_id):
    url = APP_LINKS.get((app, dev_id)) or (APP_LINKS.get(app) if app != "IPTV Smarters Pro" else None)
    if not url:
        return "<span>%s</span>" % app
    return '<a class="dl" href="%s" target="_blank" rel="noopener">%s <small>Télécharger</small></a>' % (url, app)


dev_rows = "".join(f'<tr><td><b><a href="#{d["id"]}">{d["name"]}</a></b></td><td>{", ".join(d["apps"])}</td><td>{d["diff"]}</td></tr>' for d in DEV)
dev_secs = []
for i, d in enumerate(DEV):
    chips = "".join(app_pill(a, d["id"]) for a in d["apps"])
    stp = "".join("<li>%s</li>" % x for x in d["steps"])
    inner = f'''<span class="kicker">Appareil {i+1} / {len(DEV)}</span><h2>{d["name"]}</h2>
<p class="lead">{d["intro"]}</p>
<h3 style="margin-top:22px">Lecteurs compatibles</h3><div class="dev" style="margin-top:10px">{chips}</div>
<h3 style="margin-top:22px">Mise en route</h3><ol class="ol">{stp}</ol>
<p class="note"><b>Astuce :</b> {d["tip"]}</p>'''
    body_d = (f'<div class="wrap g2"><div>{inner}</div><div class="ph">{img(I[d["img"][0]], d["img"][1])}</div></div>'
              if d["img"] else f'<div class="wrap"><div style="max-width:820px">{inner}</div></div>')
    dev_secs.append(f'<section class="sec{" alt" if i % 2 == 0 else ""} anchor" id="{d["id"]}">{body_d}</section>')

WA_ORDER = wa("Bonjour, je souhaite commander un abonnement %s. Mon appareil : " % B)
app_faq = [
    ("Quel appareil choisir pour regarder l'IPTV ?",
     "Si votre téléviseur est une Smart TV Samsung, LG ou Android TV, commencez par lui : rien à acheter. Sinon, une box Android ou une Fire TV Stick branchée en HDMI fait l'affaire."),
    ("Faut-il un boîtier IPTV si j'ai déjà une Smart TV ?",
     "Non, pas forcément. Un boîtier devient utile si le lecteur voulu n'est pas disponible sur votre téléviseur, ou si l'application de la TV est lente."),
    ("Peut-on utiliser le même abonnement sur plusieurs appareils ?",
     "Vous pouvez installer le lecteur sur plusieurs appareils ; chaque formule comprend 1 écran (voir les <a href=\"/tarifs/\">tarifs</a>)."),
]
app_body = (
    hero("screen_room", "Grand écran dans une pièce sombre : l'IPTV sur tous vos écrans",
         "Sur tous vos écrans — appareils compatibles IPTV",
         "Smart TV, box Android, Fire TV Stick, smartphone, tablette ou ordinateur : voici quel lecteur IPTV utiliser sur chaque appareil, et comment le mettre en route.",
         crumb="Appareils compatibles", ctas=False)
    + f'''<section class="sec"><div class="wrap">
<span class="kicker">En résumé</span><h2>Quel lecteur IPTV pour quel appareil ?</h2>
<p class="lead">Un lecteur IPTV, ou lecteur pour IPTV, est l'application qui affiche vos chaînes. Que vous ayez cherché « meilleur application IPTV », « meilleur appli IPTV » ou « meilleur app IPTV Android », la bonne réponse dépend d'abord de votre écran :</p>
<div class="tw" style="margin-top:22px"><table><thead><tr><th>Appareil</th><th>Lecteurs IPTV</th><th>Difficulté</th></tr></thead><tbody>{dev_rows}</tbody></table></div>
<p class="note"><b>Important :</b> téléchargez vos lecteurs uniquement depuis les sources officielles indiquées sur cette page (site de l'éditeur, Google Play ou App Store) : des copies non officielles circulent sous les mêmes noms. Smart IPTV et IBO Player demandent une activation payante séparée, en plus de votre abonnement IPTV.</p>
<p class="mut" style="margin-top:14px">Pour <a href="/installation/">installer IPTV pas à pas</a>, lecteur par lecteur, suivez notre guide d'installation.</p>
</div></section>'''
    + "".join(dev_secs)
    + trust() + steps()
    + f'''<section class="sec"><div class="wrap"><div class="cta">{img(I["phone_sil"], "Silhouette d'une personne tenant un smartphone pour commander sur WhatsApp", sizes="(max-width: 1200px) 100vw, 1160px")}
<span class="kicker">Commander</span><h2>Votre appareil est dans la liste ?</h2>
<p>Commandez sur WhatsApp en indiquant votre appareil : nous vous envoyons vos accès et vous aidons à choisir le bon lecteur.</p>
<div class="btns"><a class="btn btn-wa" href="{WA_ORDER}" target="_blank" rel="noopener">Commander sur WhatsApp</a><a class="btn btn-g" href="/installation/">Guide d'installation</a><a class="btn btn-g" href="/tarifs/">Voir les tarifs</a></div>
</div></div></section>'''
    + faq(app_faq)
    + ctaband()
)
write("/appareils/", page("/appareils/",
      "Appareils compatibles IPTV : TV, box, mobile, PC",
      "Smart TV Samsung et LG, box Android, Android TV, Fire TV Stick, iPhone, iPad, smartphone Android, PC et Mac : quel lecteur IPTV utiliser sur chaque appareil.",
      app_body, ld=[crumbs_ld("/appareils/", "Appareils compatibles"), faq_ld(app_faq)], og_img="screen_room"))

# ================================================================ LEGAL (owner must complete)
TODO = '<span style="color:var(--acc2)">[À compléter par le propriétaire]</span>'
legal = {
    "/mentions-legales/": ("Mentions légales", f'''<h2>Éditeur du site</h2><p>{B}<br>Raison sociale : {esc(C["publisher_name"]) if C.get("publisher_name") else TODO}<br>Adresse : {esc(C["publisher_address"]) if C.get("publisher_address") else TODO}<br>Contact : <a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp</a></p>
<h2>Hébergement</h2><p>Vercel Inc., 340 S Lemon Ave #4133, Walnut, CA 91789, États-Unis — <a href="https://vercel.com" target="_blank" rel="noopener">https://vercel.com</a></p><h2>Propriété intellectuelle</h2><p>Les textes de ce site appartiennent à {B}. Photos : Unsplash.</p>'''),
    "/cgv/": ("Conditions générales de vente", f'''<h2>Commande</h2><p>Les commandes se font sur WhatsApp. Les prix affichés sur le site sont ceux de <a href="/tarifs/">la page tarifs</a>.</p>
<h2>Durée</h2><p>L'abonnement est valable pour la durée choisie. Il n'y a pas de renouvellement automatique.</p>
<h2>Paiement</h2><p>Paiement unique par Visa, Mastercard, Stripe, PayPal, Wise ou Taptap Send.</p><div class="dev" style="margin-top:12px" role="list" aria-label="Moyens de paiement acceptés"><span role="listitem">Visa</span><span role="listitem">Mastercard</span><span role="listitem">Stripe</span><span role="listitem">PayPal</span><span role="listitem">Wise</span><span role="listitem">Taptap Send</span></div><h2>Autres conditions</h2><p><b>Utilisation personnelle</b> : l'abonnement est destiné à un usage personnel. Les identifiants d'accès sont strictement personnels : le partage, la revente ou la redistribution de l'accès sont interdits et peuvent entraîner la suspension immédiate de l'abonnement, sans remboursement.</p><p><b>Qualité de service</b> : la qualité de l'image et la fluidité dépendent de la connexion Internet du client (10 Mbit/s minimum par écran en HD, 25 Mbit/s en 4K). Le fournisseur ne peut être tenu responsable des interruptions dues à la connexion du client, à son équipement ou à son fournisseur d'accès Internet.</p><p><b>Assistance</b> : le support client est disponible via WhatsApp.</p><p><b>Modification des conditions</b> : le fournisseur peut modifier les présentes conditions ; les clients en sont informés avant leur entrée en vigueur.</p>'''),
    "/confidentialite/": ("Politique de confidentialité", f'''<h2>Données collectées</h2><p>Ce site ne contient pas de formulaire. Lorsque vous nous écrivez sur WhatsApp, nous utilisons votre numéro et vos messages uniquement pour traiter votre demande.</p>'''),
    "/remboursement/": ("Politique de remboursement", f'''<h2>Essai avant achat</h2><p>Un essai gratuit de 24&nbsp;h, sans carte bancaire, est proposé avant tout achat.</p><h2>Conditions de remboursement</h2><p>Dans le mois suivant l'achat, vous pouvez demander le remboursement intégral de votre abonnement. Entre 1 et 2 mois après l'achat, le remboursement est de 50 % du montant payé. Au-delà de 2 mois, aucun remboursement n'est possible. Pour demander un remboursement, contactez-nous sur <a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp</a>.</p>'''),
}
for path, (name, content) in legal.items():
    body = f'''<section class="sec" style="padding-top:110px"><div class="wrap prose"><nav class="crumb"><a href="/">Accueil</a> › {name}</nav><h1 style="font-size:clamp(1.8rem,4vw,2.6rem)">{name}</h1>{content}</div></section>'''
    write(path, page(path, f"{name} | {B}", f"{name} du site {B}.", body, ld=[crumbs_ld(path, name)]))

# ================================================================ BLOG  (content/blog/*.md -> /blog/ + /blog/<slug>/)
# One article = one Markdown file with a simple frontmatter (no external dependency). Drafts (draft: true) are
# never built. /blog/ stays noindex,follow and out of the sitemap until the first article is published.
# Every published article is checked; any failed check stops the build (exit code 1) so nothing broken ships.
import re as _re, struct as _struct, sys as _sys

BLOG_DIR = os.path.join(ROOT, "content", "blog")
BLOG_IMG_DIR = "/assets/blog/"
BLOG_FIELDS = ["title", "slug", "description", "keyword", "secondary_keywords", "category", "date", "updated",
               "image", "image_alt", "excerpt", "draft"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
OFFICIAL_PLAY_IDS = {"ar.tvplayer.tv"}


def fr_date(iso):
    d = datetime.date.fromisoformat(iso)
    return "%d %s %d" % (d.day, MOIS[d.month - 1], d.year)


def parse_frontmatter(raw, fname):
    if not raw.startswith("---"):
        raise ValueError("%s : le fichier doit commencer par un frontmatter entre deux lignes ---" % fname)
    end = raw.find("\n---", 3)
    if end < 0:
        raise ValueError("%s : frontmatter non fermé (ligne --- manquante)" % fname)
    meta = {}
    for line in raw[3:end].strip().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError("%s : ligne de frontmatter invalide : %r" % (fname, line))
        k, v = line.split(":", 1)
        k, v = k.strip(), v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        meta[k] = v
    sec = meta.get("secondary_keywords", "").strip()
    if sec.startswith("[") and sec.endswith("]"):
        sec = sec[1:-1]
    meta["secondary_keywords"] = [s.strip().strip("\"'") for s in sec.split(",") if s.strip()]
    meta["draft"] = meta.get("draft", "false").strip().lower() in ("true", "oui", "yes", "1")
    body = raw[end + 4:].lstrip("\n")
    return meta, body


def md_inline(t):
    t = esc(t)
    t = _re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = _re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", t)

    def link(m):
        text, url = m.group(1), m.group(2).strip()
        ext = url.startswith("http")
        return '<a href="%s"%s>%s</a>' % (url.replace('"', "&quot;"), ' target="_blank" rel="noopener"' if ext else "", text)
    return _re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)


def md_to_html(md):
    """Small Markdown subset: ## / ### headings, paragraphs, - or * lists, 1. lists, > quotes, **bold**, *italic*, [links](url)."""
    out, para, lst, ltype = [], [], [], None

    def flush():
        nonlocal para, lst, ltype
        if para:
            out.append("<p>%s</p>" % md_inline(" ".join(para)))
            para = []
        if lst:
            out.append("<%s>%s</%s>" % (ltype, "".join("<li>%s</li>" % md_inline(x) for x in lst), ltype))
            lst, ltype = [], None
    for line in md.splitlines():
        s = line.strip()
        if not s:
            flush(); continue
        m = _re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            flush()
            lvl = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (lvl, md_inline(m.group(2).strip()), lvl)); continue
        m = _re.match(r"^[-*]\s+(.*)$", s)
        if m:
            if para: flush()
            if ltype not in (None, "ul"): flush()
            ltype = "ul"; lst.append(m.group(1)); continue
        m = _re.match(r"^\d+[.)]\s+(.*)$", s)
        if m:
            if para: flush()
            if ltype not in (None, "ol"): flush()
            ltype = "ol"; lst.append(m.group(1)); continue
        if s.startswith(">"):
            flush(); out.append("<blockquote><p>%s</p></blockquote>" % md_inline(s.lstrip("> ").strip())); continue
        if lst:
            flush()
        para.append(s)
    flush()
    return "\n".join(out)


def visible_text(h):
    return _re.sub(r"\s+", " ", html.unescape(_re.sub(r"<[^>]+>", " ", h))).strip()


def img_size(fs_path):
    """(width, height) of a JPEG / PNG / WebP file, read from its header (no dependency)."""
    with open(fs_path, "rb") as f:
        head = f.read(32)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return _struct.unpack(">II", head[16:24])
        if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
            kind = head[12:16]
            if kind == b"VP8X":
                return 1 + int.from_bytes(head[24:27], "little"), 1 + int.from_bytes(head[27:30], "little")
            if kind == b"VP8 ":
                f.seek(26); w, h = _struct.unpack("<HH", f.read(4)); return w & 0x3FFF, h & 0x3FFF
            if kind == b"VP8L":
                f.seek(21); bb = f.read(4)
                return 1 + (((bb[1] & 0x3F) << 8) | bb[0]), 1 + (((bb[3] & 0xF) << 10) | (bb[2] << 2) | ((bb[1] & 0xC0) >> 6))
        if head[:2] == b"\xff\xd8":
            f.seek(2)
            while True:
                mk = f.read(2)
                if len(mk) < 2 or mk[0] != 0xFF:
                    break
                ln = _struct.unpack(">H", f.read(2))[0]
                if mk[1] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    f.read(1); h_, w_ = _struct.unpack(">HH", f.read(4)); return w_, h_
                f.seek(ln - 2, 1)
    return None


def site_keywords():
    import csv
    kws = set()
    with open(os.path.join(ROOT, "keywords.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            for k in [row.get("seed", "")] + (row.get("related") or "").split(";"):
                if k.strip():
                    kws.add(k.strip().lower())
    return kws


def load_articles():
    arts, errors = [], []
    if not os.path.isdir(BLOG_DIR):
        return arts, errors
    for fn in sorted(os.listdir(BLOG_DIR)):
        if not fn.endswith(".md"):
            continue
        try:
            meta, body = parse_frontmatter(open(os.path.join(BLOG_DIR, fn), encoding="utf-8").read(), fn)
        except ValueError as e:
            errors.append(str(e)); continue
        meta["_file"], meta["_md"] = fn, body
        if meta["draft"]:
            continue          # drafts are never built, listed or put in the sitemap
        arts.append(meta)
    return arts, errors


def check_articles(arts, errors):
    built_paths = set(p for p, _, _ in SEEN_META) | {"/", "/blog/"}
    known_titles = {t.lower() for _, t, _ in SEEN_META}
    known_descs = {d.lower() for _, _, d in SEEN_META}
    site_kw = site_keywords()
    seen = {"slug": {}, "title": {}, "description": {}, "kw": {}}
    art_paths = {"/blog/%s/" % a.get("slug", "") for a in arts}
    for a in arts:
        f = a["_file"]
        e = lambda msg: errors.append("%s : %s" % (f, msg))
        missing = [k for k in BLOG_FIELDS if k not in a or (k != "draft" and a[k] in ("", []))]
        if missing:
            e("champs manquants ou vides : " + ", ".join(missing)); continue
        slug = a["slug"]
        if not _re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            e("slug invalide (minuscules, chiffres, tirets) : " + slug)
        if f != slug + ".md":
            e("le nom du fichier doit être <slug>.md (attendu %s.md)" % slug)
        if "/blog/%s/" % slug in built_paths or "/%s/" % slug in built_paths:
            e("slug déjà utilisé par une page du site : " + slug)
        for fld in ("date", "updated"):
            try:
                datetime.date.fromisoformat(a[fld])
            except ValueError:
                e("%s doit être au format AAAA-MM-JJ : %s" % (fld, a[fld]))
        if a["updated"] < a["date"]:
            e("updated ne peut pas être avant date")
        if a["title"].lower() in known_titles or a["title"].lower() + " | " + B.lower() in known_titles:
            e("titre déjà utilisé sur le site : " + a["title"])
        if a["description"].lower() in known_descs:
            e("meta description déjà utilisée sur le site")
        if not 70 <= len(a["description"]) <= 165:
            e("meta description : 70 à 165 caractères (actuellement %d)" % len(a["description"]))
        if len(a["secondary_keywords"]) != 2:
            e("secondary_keywords : exactement 2 mots-clés")
        for key, val in (("slug", slug), ("title", a["title"].lower()), ("description", a["description"].lower())):
            if val in seen[key]:
                e("%s identique à l'article %s" % (key, seen[key][val]))
            seen[key][val] = f
        for kw in [a["keyword"]] + a["secondary_keywords"]:
            k = kw.lower()
            if k in site_kw:
                e("mot-clé déjà ciblé par une page du site (keywords.csv) : " + kw)
            if k in seen["kw"]:
                e("mot-clé déjà utilisé par l'article %s : %s" % (seen["kw"][k], kw))
            seen["kw"][k] = f
        img_path = a["image"]
        if not img_path.startswith(BLOG_IMG_DIR) or not _re.search(r"\.(jpe?g|png|webp)$", img_path, _re.I):
            e("image : chemin attendu %s<fichier>.jpg|.jpeg|.png|.webp" % BLOG_IMG_DIR)
        else:
            fs = os.path.join(ROOT, img_path.lstrip("/"))
            if not os.path.isfile(fs):
                e("image introuvable : " + img_path)
            else:
                if os.path.getsize(fs) > 600 * 1024:
                    e("image trop lourde (%d Ko, max 600 Ko)" % (os.path.getsize(fs) // 1024))
                a["_size"] = img_size(fs)
                if not a["_size"]:
                    e("format d'image non lisible : " + img_path)
        if a["keyword"].lower() not in a["image_alt"].lower():
            e("image_alt doit contenir le mot-clé principal")
        md = a["_md"]
        if _re.search(r"^#\s", md, _re.M):
            e("pas de titre # (H1) dans le texte : le seul H1 est le title")
        levels = [len(m) for m in _re.findall(r"^(#{2,6})\s", md, _re.M)]
        if levels and levels[0] != 2:
            e("le premier intertitre doit être un ## (H2)")
        if any(l > 3 for l in levels):
            e("intertitres limités à ## (H2) et ### (H3)")
        if _re.search(r"^\s*\|.*\|\s*$", md, _re.M):
            e("pas de tableau dans les articles (aucun tableau de prix)")
        if _re.search(r"^#{2,3}\s.*(faq|questions fréquentes)", md, _re.M | _re.I):
            e("pas de section FAQ dans les articles")
        a["_html"] = md_to_html(md)
        text = visible_text(a["title"] + " " + a["_html"])
        n = text.lower().count(a["keyword"].lower())
        if n == 0:
            e("le mot-clé principal n'apparaît ni dans le titre ni dans le texte")
        if n > 5:
            e("mot-clé principal %d fois dans le texte visible (max 5)" % n)
        low = (md + " " + " ".join(str(v) for k, v in a.items() if not k.startswith("_"))).lower()
        if WA_NUM in _re.sub(r"\D", "", low) or "wa.me" in low:
            e("jamais de numéro ni de lien WhatsApp dans l'article (le CTA de fin s'en charge)")
        if _re.search(r"american express|\bamex\b|\bcb\b|carte bancaire \(cb\)|multi-?écrans?", low):
            e("mention interdite (CB, American Express ou multi-écrans)")
        for url in _re.findall(r"\]\(([^)\s]+)\)", md):
            if url.startswith("/"):
                target = url.split("#")[0].split("?")[0]
                if not target.endswith("/") and not os.path.isfile(os.path.join(ROOT, target.lstrip("/"))):
                    target += "/"
                if target not in built_paths and target not in art_paths and not os.path.isfile(os.path.join(ROOT, target.lstrip("/"))):
                    e("lien interne invalide : " + url)
            elif url.startswith("http"):
                host = urllib.parse.urlparse(url).netloc.lower()
                if "iptvsmarters.com" in host and not host.endswith("getiptvsmarters.com"):
                    e("lien interdit (site non officiel IPTV Smarters) : " + url)
                if host.endswith("play.google.com") and urllib.parse.parse_qs(urllib.parse.urlparse(url).query).get("id", [""])[0] not in OFFICIAL_PLAY_IDS:
                    e("lien Google Play non autorisé (seul TiviMate ar.tvplayer.tv) : " + url)
            else:
                e("lien non pris en charge : " + url)
    return errors


def blog_card(a):
    w, h = a.get("_size") or (1200, 675)
    return f'''<article class="blog-card"><a class="blog-card-img" href="/blog/{a["slug"]}/" tabindex="-1" aria-hidden="true"><img src="{a["image"]}" alt="{esc(a["image_alt"])}" width="{w}" height="{h}" loading="lazy" decoding="async"></a>
<div class="blog-card-body"><p class="blog-meta"><span class="blog-cat">{esc(a["category"])}</span><time datetime="{a["date"]}">{fr_date(a["date"])}</time></p>
<h2><a href="/blog/{a["slug"]}/">{esc(a["title"])}</a></h2><p>{esc(a["excerpt"])}</p></div></article>'''


WA_NUM = C["whatsapp"]
BLOG_CSS = r"""
.blog-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin-top:30px}
@media(max-width:980px){.blog-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:640px){.blog-grid{grid-template-columns:minmax(0,1fr)}}
.blog-card{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:var(--r);overflow:hidden}
.blog-card-img img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover}
.blog-card-body{padding:18px 20px 22px}
.blog-card h2,.blog-card h3{font-size:1.12rem;margin:8px 0 8px;line-height:1.3}.blog-card h2 a,.blog-card h3 a{color:var(--txt);text-decoration:none}.blog-card h2 a:hover,.blog-card h3 a:hover{text-decoration:underline}
.blog-card p{color:var(--mut);margin:0;font-size:.95rem}
.blog-meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;font-size:.84rem;color:var(--mut)}
.blog-cat{color:var(--acc2);font-weight:700;letter-spacing:.06em;text-transform:uppercase;font-size:.76rem}
.blog-empty{margin-top:30px;max-width:640px}
.blog-head{padding-top:110px}
.blog-art h1{font-size:clamp(1.8rem,4.4vw,2.7rem);line-height:1.15}
.blog-art .blog-meta{margin:14px 0 22px}
.blog-hero{margin:0 0 26px}.blog-hero img{display:block;width:100%;height:auto;border-radius:var(--r);aspect-ratio:16/9;object-fit:cover}
.blog-art .prose a:not(.btn){color:var(--acc2)}
.blog-art .prose blockquote{margin:1.2em 0;padding:12px 18px;border-left:3px solid var(--red);background:rgba(255,255,255,.04);border-radius:0 12px 12px 0}
.blog-art .prose strong{color:var(--txt)}
.blog-end{margin-top:40px;text-align:center}
.blog-end h2{margin-top:0}.blog-end .btns{justify-content:center}
.blog-rel{margin-top:10px}
"""

articles, blog_errors = load_articles()
blog_errors = check_articles(articles, blog_errors)
if blog_errors:
    print("\nBLOG : publication bloquée, corrigez ces points puis relancez python3 tools/build.py :", file=_sys.stderr)
    for err in blog_errors:
        print("  - " + err, file=_sys.stderr)
    _sys.exit(1)
articles.sort(key=lambda a: (a["date"], a["updated"], a["slug"]), reverse=True)

BLOG_TITLE = "Blog : conseils et actualités pour votre abonnement | " + B
BLOG_DESC = "Le blog de %s : conseils pratiques, explications et nouveautés pour profiter de votre abonnement sur tous vos écrans." % B
blog_intro = "Conseils pratiques, explications et nouveautés pour profiter de votre abonnement sur tous vos écrans."
if articles:
    cards = '<div class="blog-grid">%s</div>' % "".join(blog_card(a) for a in articles)
else:
    cards = ('<div class="card blog-empty"><p style="margin:0">Les premiers articles arrivent bientôt. En attendant, découvrez '
             '<a href="/tarifs/">nos tarifs</a> ou demandez votre essai gratuit de 24&nbsp;h sur WhatsApp.</p></div>')
blog_body = f'''<section class="sec blog-head"><div class="wrap"><nav class="crumb" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › Blog</nav>
<h1 style="font-size:clamp(1.9rem,4.4vw,2.8rem)">Le blog {esc(B)}</h1><p class="lead" style="margin-top:12px">{blog_intro}</p>{cards}</div></section>'''
blog_html = page("/blog/", BLOG_TITLE, BLOG_DESC, blog_body, ld=[crumbs_ld("/blog/", "Blog")],
                 robots="index,follow" if articles else "noindex,follow")
if articles:
    write("/blog/", blog_html)
else:   # built but kept out of the sitemap and out of Google until the first article is published
    os.makedirs(os.path.join(ROOT, "blog"), exist_ok=True)
    open(os.path.join(ROOT, "blog", "index.html"), "w", encoding="utf-8").write(blog_html)

for a in articles:
    path = "/blog/%s/" % a["slug"]
    w, h = a["_size"]
    rel = [x for x in articles if x is not a and x["category"] == a["category"]] + [x for x in articles if x is not a and x["category"] != a["category"]]
    rel_html = ""
    if rel:
        rel_html = ('<section class="sec blog-rel"><div class="wrap"><h2>Articles liés</h2><div class="blog-grid">%s</div></div></section>'
                    % "".join(blog_card(x).replace("<h2>", "<h3>").replace("</h2>", "</h3>") for x in rel[:3]))
    words = len(visible_text(a["_html"]).split())
    body = f'''<article class="sec blog-head blog-art"><div class="wrap prose">
<nav class="crumb" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › <a href="/blog/">Blog</a> › {esc(a["title"])}</nav>
<h1>{esc(a["title"])}</h1>
<p class="blog-meta"><span class="blog-cat">{esc(a["category"])}</span><span>Publié le <time datetime="{a["date"]}">{fr_date(a["date"])}</time></span>{"" if a["updated"] == a["date"] else '<span>Mis à jour le <time datetime="%s">%s</time></span>' % (a["updated"], fr_date(a["updated"]))}<span>{max(1, round(words / 200))} min de lecture</span></p>
<figure class="blog-hero"><img src="{a["image"]}" alt="{esc(a["image_alt"])}" width="{w}" height="{h}" fetchpriority="high" decoding="async"></figure>
{a["_html"]}
<div class="card blog-end"><h2>Prêt à essayer {esc(B)}&nbsp;?</h2><p>Comparez nos formules sans engagement ou demandez votre essai gratuit de 24&nbsp;h sur WhatsApp.</p>
<div class="btns"><a class="btn btn-s" href="/tarifs/">Voir les tarifs</a><a class="btn btn-wa cta-x" href="{WA_TRIAL}" target="_blank" rel="noopener">Essai gratuit 24 h</a></div></div>
</div></article>{rel_html}'''
    img_abs = BASE + a["image"]
    art_ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["description"],
              "image": [img_abs], "datePublished": a["date"], "dateModified": a["updated"], "inLanguage": "fr-FR",
              "articleSection": a["category"], "keywords": ", ".join([a["keyword"]] + a["secondary_keywords"]),
              "mainEntityOfPage": {"@type": "WebPage", "@id": BASE + path},
              "author": {"@type": "Organization", "name": B, "url": BASE + "/"},
              "publisher": {"@type": "Organization", "name": B, "url": BASE + "/", "logo": {"@type": "ImageObject", "url": BASE + "/favicon.svg"}}}
    bc_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Accueil", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": BASE + "/blog/"},
        {"@type": "ListItem", "position": 3, "name": a["title"], "item": BASE + path}]}
    full_title = a["title"] if len(a["title"]) > 52 else "%s | %s" % (a["title"], B)
    extra = ('\n<meta property="article:published_time" content="%s">\n<meta property="article:modified_time" content="%s">'
             '\n<meta property="article:section" content="%s">' % (a["date"], a["updated"], esc(a["category"]).replace('"', "&quot;")))
    write(path, page(path, full_title, a["description"], body, ld=[art_ld, bc_ld],
                     og={"type": "article", "image": img_abs, "extra": extra}))
    BLOG_LASTMOD[path] = a["updated"]
if articles:
    BLOG_LASTMOD["/blog/"] = max(a["updated"] for a in articles)

# ================================================================ 404, sitemap, robots
nf = page("/404", f"Page introuvable | {B}", "Page introuvable.",
          '<section class="sec" style="padding-top:140px"><div class="wrap"><h1>Page introuvable</h1><p class="lead" style="margin-top:14px">Cette page n\'existe pas.</p><div class="btns"><a class="btn btn-p" href="/">Retour à l\'accueil</a></div></div></section>')
nf = nf.replace('<meta name="robots" content="index,follow">', '<meta name="robots" content="noindex">')  # 404 stays noindex
open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(nf)

prio = {"/": "1.0", "/tarifs/": "0.9", "/meilleur-iptv-france/": "0.9", "/chaines/": "0.8", "/installation/": "0.8", "/faq/": "0.7", "/appareils/": "0.7"}
# lastmod = the day a page's CONTENT last changed (title, meta description, text and images of <main>), not the build day.
# Design, CSS, JS, header/footer or popup changes do not count. Dates are kept in tools/lastmod.json (committed, not deployed).
import hashlib as _hashlib, json as _json, re as _re2


def content_fingerprint(h):
    title = (_re2.search(r"<title>(.*?)</title>", h, _re2.S) or [None, ""])[1]
    desc = (_re2.search(r'<meta name="description" content="([^"]*)"', h) or [None, ""])[1]
    m = _re2.search(r"<main[^>]*>(.*)</main>", h, _re2.S)
    main = m.group(1) if m else h
    main = _re2.sub(r"<(script|style)\b.*?</\1>", " ", main, flags=_re2.S)
    imgs = " ".join(_re2.findall(r'<img[^>]*\ssrc="([^"]+)"', main))
    text = _re2.sub(r"\s+", " ", html.unescape(_re2.sub(r"<[^>]+>", " ", main))).strip()
    return _hashlib.sha256(("%s|%s|%s|%s" % (title, desc, text, imgs)).encode("utf-8")).hexdigest()[:16]


LASTMOD_FILE = os.path.join(ROOT, "tools", "lastmod.json")
try:
    LASTMOD = _json.load(open(LASTMOD_FILE, encoding="utf-8"))
except (OSError, ValueError):
    LASTMOD = {}
lastmod_out = {}
for pth in PAGES:
    fp = content_fingerprint(PAGE_HTML[pth])
    old = LASTMOD.get(pth)
    day = old["date"] if old and old.get("hash") == fp else TODAY
    lastmod_out[pth] = {"hash": fp, "date": day}
if lastmod_out != LASTMOD:
    open(LASTMOD_FILE, "w", encoding="utf-8").write(_json.dumps(lastmod_out, indent=1, sort_keys=True, ensure_ascii=False) + "\n")

sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for pth in PAGES:
    sm.append(f"<url><loc>{BASE}{pth}</loc><lastmod>{BLOG_LASTMOD.get(pth) or lastmod_out[pth]["date"]}</lastmod><priority>{prio.get(pth, '0.6' if pth.startswith('/blog/') else '0.3')}</priority></url>")
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
print("Built %d pages:" % len(PAGES), *PAGES, sep="\n  ")
