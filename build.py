#!/usr/bin/env python3
"""Build the Digistore Hub static site (EN / ES / ZH) into ./docs (served by GitHub Pages)."""
import json, html, os, re, shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent
import sys
PREVIEW = "--preview" in sys.argv
SRC, DIST = BASE / "src", (Path("/home/claude/preview_dist") if PREVIEW else BASE / "docs")

# ---- Site configuration (edit here) -------------------------------------
CONFIG = {
    "domain": "https://digistorehub.app",
    "email": "info@digistorehub.app",
    "phone": "",            # e.g. "+971 50 000 0000" — shown only if filled
    "whatsapp": "",         # digits only, e.g. "971500000000" — shown only if filled
    "supabaseUrl": "https://szeooeqyaivdgptmttqf.supabase.co",
    "supabaseKey": "sb_publishable_9tgT_izPSSGQQhYRVbNIDA_6H5QTlMC",  # publishable (public) key
}
LANGS = ["en", "it", "es", "zh"]
HREFLANG = {"en": "en", "it": "it", "es": "es", "zh": "zh-Hans"}
DB_LANG = {"en": "en", "it": "it", "es": "es", "zh": "zh"}

# Unsplash photos (Unsplash License: free for commercial use)
FALLBACKS = [
    "radial-gradient(120% 90% at 70% 30%, #2E7357 0%, #0F2E2A 68%)",
    "radial-gradient(120% 90% at 30% 20%, #3C6E4E 0%, #10302B 70%)",
    "radial-gradient(120% 90% at 75% 25%, #9C7A35 0%, #2A3B2E 45%, #0F2E2A 80%)",
    "radial-gradient(120% 90% at 60% 20%, #B98A45 0%, #3A3A3A 45%, #0F2E2A 85%)",
    "radial-gradient(120% 90% at 60% 30%, #4A6A7A 0%, #1A3540 50%, #0F2E2A 85%)",
]
HERO = [
    {"photo": "photo-1593069567131-53a0614dde1d", "pos": "center 55%", "origin": "60% 40%"},
    {"photo": "photo-1521480259767-07c6e39fe142", "pos": "center", "origin": "40% 60%"},
    {"photo": "photo-1466611653911-95081537e5b7", "pos": "center 60%", "origin": "70% 50%"},
    {"photo": "photo-1500835556837-99ac94a94552", "pos": "center", "origin": "55% 45%"},
    {"photo": "photo-1497435334941-8c899ee9e8e9", "pos": "center", "origin": "50% 50%"},
]
PHOTOS = {
    "about": "photo-1634007626524-f47fa37810a7",
    "verra": "photo-1570108691072-d03b433fc8c0",
    "gold": "photo-1509391366360-2e959784a276",
    "corsia": "photo-1530545124313-ce5e8eae55af",
    "band": "photo-1589556183130-530470785fab",
}

# ---- Icons ----------------------------------------------------------------
def svg(paths, cls="", sw="1.6", fill="none"):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} viewBox="0 0 24 24" fill="{fill}" stroke="currentColor" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')

ICONS = {
    "tree": '<path d="M12 22v-6"/><path d="M12 16c-4 0-7-2.5-7-6a7 7 0 0 1 14 0c0 3.5-3 6-7 6z"/><path d="M9 22h6"/><path d="M12 12l2.5-2.5"/>',
    "sprout": '<path d="M12 21v-9"/><path d="M12 12c0-4 3-7 8-7 0 4-3 7-8 7z"/><path d="M12 14.5c0-3-2.5-5.5-7-5.5 0 3 2.5 5.5 7 5.5z"/><path d="M7 21h10"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M2.5 12h2M19.5 12h2M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/>',
    "flame": '<path d="M12 21.5c-3.9 0-6.5-2.6-6.5-6 0-4 3.5-6 4-10 2.5 1.5 4 3.5 4 6 .8-.6 1.5-1.6 1.8-2.8 1.6 1.6 3.2 3.9 3.2 6.8 0 3.4-2.6 6-6.5 6z"/>',
    "wave": '<path d="M2 16c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2"/><path d="M2 20c2.5 0 2.5-2 5-2s2.5 2 5 2 2.5-2 5-2 2.5 2 5 2"/><path d="M12 12V5"/><path d="M12 6.5C10.5 4.5 8.5 4 6.5 4.5"/><path d="M12 6.5c1.5-2 3.5-2.5 5.5-2"/>',
    "drop": '<path d="M12 3c3 4 6 7.5 6 11a6 6 0 0 1-12 0c0-3.5 3-7 6-11z"/><path d="M9.5 15a2.5 2.5 0 0 0 2.5 2.5"/>',
    "cube": '<path d="M12 2.5l8.5 4.75v9.5L12 21.5l-8.5-4.75v-9.5z"/><path d="M12 12l8.5-4.75M12 12v9.5M12 12L3.5 7.25"/>',
    "gauge": '<path d="M3.5 17.5a8.5 8.5 0 1 1 17 0"/><path d="M12 17.5l4-6"/><circle cx="12" cy="17.5" r="1.3"/><path d="M6.5 12.5l1 .6M12 8v1.2M17.5 12.5l-1 .6"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5"/>',
    "pin": '<path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "phone": '<path d="M5 3.5h3.5l2 5-2.5 1.6a11 11 0 0 0 5.9 5.9l1.6-2.5 5 2V19a2 2 0 0 1-2 2A16.5 16.5 0 0 1 3 5.5a2 2 0 0 1 2-2z"/>',
    "check": '<path d="M4.5 12.5l4.5 4.5L19.5 7"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "prev": '<path d="M15 5l-7 7 7 7"/>',
    "next": '<path d="M9 5l7 7-7 7"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
}
LEAF = '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M2 14C2 6.5 7 2 14 2c0 7.5-4.5 12-12 12z"/></svg>'
PAUSE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6.5" y="5" width="3.6" height="14" rx="1"/><rect x="13.9" y="5" width="3.6" height="14" rx="1"/></svg>'

def logo_mark():
    return ('<svg viewBox="0 0 40 40" aria-hidden="true">'
            '<circle cx="20" cy="20" r="17.5" fill="none" stroke="currentColor" stroke-width="2.4"/>'
            '<path d="M11 28.5C11 18.5 17.5 11 29 11c0 11.5-7.5 18-18 17.5z" fill="#C8A24A"/>'
            '<path d="M12.5 27.5L23 17" fill="none" stroke="#0F2E2A" stroke-width="1.8" stroke-linecap="round"/>'
            '<circle cx="20" cy="20" r="2" fill="currentColor" opacity="0"/></svg>')

def favicon_svg():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">'
            '<rect width="40" height="40" rx="9" fill="#0F2E2A"/>'
            '<circle cx="20" cy="20" r="14.5" fill="none" stroke="#F7FAF8" stroke-width="2.2"/>'
            '<path d="M12.5 27C12.5 19 17.5 13 27 13c0 9.5-6 14.5-14.5 14z" fill="#C8A24A"/>'
            '<path d="M14 26l8-8" stroke="#0F2E2A" stroke-width="1.6" stroke-linecap="round"/></svg>')

# ---- Helpers --------------------------------------------------------------
def esc(s):
    return html.escape(s, quote=True)

def plain(s):
    """Strip tags (for attributes / meta)."""
    return re.sub(r"<[^>]+>", "", s)

def rel(from_path, to_path):
    root = "../" if from_path else ""
    target = root + to_path
    if PREVIEW:
        return target + "index.html"
    return target or "./"

def unsplash(pid, w=1600):
    return f"https://images.unsplash.com/{pid}?auto=format&fit=crop&w={w}&q=72"

# ---- Sections -------------------------------------------------------------
def header(t, lang, path):
    n = t["nav"]
    links = [("about", n["about"]), ("credits", n["credits"]), ("process", n["process"]),
             ("history", n["history"]), ("faq", n["faq"]), ("contact", n["contact"])]
    lang_links = []
    for l in LANGS:
        d = DATA[l]
        cur = ' aria-current="page"' if l == lang else ""
        code = {"en": "EN", "it": "IT", "es": "ES", "zh": "中文"}[l]
        lang_links.append(f'<a href="{rel(path, d["path"])}" hreflang="{HREFLANG[l]}" lang="{HREFLANG[l]}" title="{esc(d["langLabel"])}" aria-label="{esc(d["langLabel"])}"{cur}>{code}</a>')
    nav_items = "".join(f'<a href="#{i}">{esc(lbl)}</a>' for i, lbl in links)
    return f'''
<a class="skip-link" href="#main">{esc(t["skip"])}</a>
<header class="site-header">
  <div class="container">
    <a class="brand" href="#top" aria-label="Digistore Hub">{logo_mark()}<span class="brand__name">Digistore Hub</span></a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="{esc(n["menu"])}">{svg(ICONS["menu"], sw="1.8")}</button>
    <nav class="nav" id="site-nav" aria-label="Main">
      {nav_items}
      <div class="lang" role="group" aria-label="{esc(n["language"])}">{"".join(lang_links)}</div>
      <a class="btn btn--gold header-cta" href="#contact">{esc(n["cta"])}</a>
    </nav>
  </div>
</header>'''

def hero(t):
    h = t["hero"]
    bgs, copies, dots = [], [], []
    for i, (s, img) in enumerate(zip(h["slides"], HERO)):
        active = " is-active" if i == 0 else ""
        bgs.append(f'<div class="slide-bg{active}" style="--fallback:{FALLBACKS[i]}"><div class="slide-bg__img" data-photo="{img["photo"]}" style="--pos:{img["pos"]};--origin:{img["origin"]}"></div></div>')
        tag = "h1" if i == 0 else "h2"
        copies.append(f'''<div class="slide-copy{active}" data-caption="{esc(s["caption"])}" aria-hidden="{"false" if i == 0 else "true"}">
          <{tag} class="slide-title">{esc(s["title"])}</{tag}>
          <p class="slide-text">{esc(s["text"])}</p>
        </div>''')
        dots.append(f'<button class="hero__dot{" is-active" if i == 0 else ""}" type="button" aria-label="{esc(h["goto"].replace("{n}", str(i + 1)))}"><span></span></button>')
    total = len(h["slides"])
    return f'''
<section class="hero" id="top" aria-roledescription="carousel" aria-label="Digistore Hub">
  <div class="hero__slides" aria-hidden="true">{"".join(bgs)}</div>
  <div class="hero__shade"></div>
  <div class="container hero__inner">
    <div class="hero__copy">{"".join(copies)}</div>
    <div class="hero__actions">
      <a class="btn btn--gold" href="#contact">{esc(h["cta1"])}</a>
      <a class="btn btn--ghost-light" href="#credits">{esc(h["cta2"])}</a>
    </div>
    <div class="hero__bar">
      <p class="hero__count" aria-hidden="true"><b>01</b>/ {total:02d}</p>
      <div class="hero__dots">{"".join(dots)}</div>
      <div class="hero__nav">
        <p class="hero__caption">{esc(h["slides"][0]["caption"])}</p>
        <button class="icon-btn" type="button" data-action="prev" aria-label="{esc(h["prev"])}">{svg(ICONS["prev"], sw="2")}</button>
        <button class="icon-btn" type="button" data-action="pause" aria-label="{esc(h["pause"])}">{PAUSE}</button>
        <button class="icon-btn" type="button" data-action="next" aria-label="{esc(h["next"])}">{svg(ICONS["next"], sw="2")}</button>
      </div>
    </div>
  </div>
</section>'''

def marquee(t):
    items = "".join(f'<span class="marquee__item">{esc(x)}{LEAF}</span>' for x in t["marquee"])
    return f'''
<div class="marquee" role="region" aria-label="{esc(t["nav"]["credits"])}">
  <div class="marquee__track">
    <div class="marquee__group">{items}</div>
    <div class="marquee__group" aria-hidden="true">{items}</div>
  </div>
</div>'''

def about(t):
    a, w = t["about"], t["why"]
    facts = "".join(f'<li>{svg(ICONS["check"], sw="2")}<span>{esc(f)}</span></li>' for f in a["facts"])
    why = "".join(f'<div class="why__item"><h3>{esc(i["title"])}</h3><p>{esc(i["text"])}</p></div>' for i in w["items"])
    offer = "".join(f'<li><span class="offer__name">{esc(i["name"])}</span><span class="offer__text">{esc(i["text"])}</span></li>' for i in a["cardItems"])
    return f'''
<section class="section about" id="about">
  <div class="container">
    <div class="about__grid">
      <div class="about__text">
        <h2 class="h-section">{esc(a["title"])}</h2>
        <p>{esc(a["p1"])}</p>
        <p>{esc(a["p2"])}</p>
        <ul class="facts">{facts}</ul>
      </div>
      <aside class="offer" aria-labelledby="offer-title">
        <h3 class="offer__title" id="offer-title">{esc(a["cardTitle"])}</h3>
        <ul class="offer__list">{offer}</ul>
        <p class="offer__note">{esc(a["cardNote"])}</p>
        <a class="btn btn--gold" href="#contact">{esc(a["cardCta"])}</a>
      </aside>
    </div>
    <div class="why">
      <h3 class="why__title">{esc(w["title"])}</h3>
      <div class="why__grid">{why}</div>
    </div>
  </div>
</section>'''

def credits(t):
    c = t["credits"]
    tabs, panels = [], []
    prefill = {"verra": "verra", "gold": "gold_standard", "corsia": "corsia"}
    for i, p in enumerate(c["tabs"]):
        sel = "true" if i == 0 else "false"
        tabs.append(f'<button class="tab" role="tab" id="tab-{p["id"]}" aria-selected="{sel}" aria-controls="panel-{p["id"]}" tabindex="{0 if i == 0 else -1}">{esc(p["tab"])}</button>')
        hidden = "" if i == 0 else " hidden"
        fb = FALLBACKS[[1, 2, 3][i]]
        panels.append(f'''<div class="panel" role="tabpanel" id="panel-{p["id"]}" aria-labelledby="tab-{p["id"]}" tabindex="0"{hidden}>
        <div class="photo" role="img" aria-label="{esc(p["imgAlt"])}" data-photo-bg="{PHOTOS[p["id"]]}" data-w="1400" style="--fallback:{fb};background-image:var(--img, var(--fallback));background-size:cover;background-position:center">
          <span class="panel__chip">{esc(p["tab"])}</span>
        </div>
        <div>
          <h3>{esc(p["title"])}</h3>
          <p class="panel__text">{p["text"]}</p>
          <dl class="specs">
            <dt>{esc(c["unitLabel"])}</dt><dd>{p["unit"]}</dd>
            <dt>{esc(c["projectsLabel"])}</dt><dd>{esc(p["projects"])}</dd>
            <dt>{esc(c["bestLabel"])}</dt><dd>{esc(p["best"])}</dd>
            <dt>{esc(c["extraLabel"])}</dt><dd>{esc(p["extra"])}</dd>
          </dl>
          <a class="btn btn--ink" href="#contact" data-prefill-standard="{prefill[p["id"]]}">{esc(c["cta"])}</a>
        </div>
      </div>''')
    return f'''
<section class="section credits" id="credits">
  <div class="container">
    <div class="section-head">
      <h2 class="h-section">{esc(c["title"])}</h2>
      <p class="lead">{esc(c["intro"])}</p>
    </div>
    <div class="tabs" role="tablist" aria-label="{esc(c["title"])}">{"".join(tabs)}</div>
    {"".join(panels)}
    <p class="credits__other"><span>{esc(c["other"])}</span></p>
  </div>
</section>'''

def types(t):
    ty = t["types"]
    items = "".join(f'<div class="type">{svg(ICONS[i["icon"]], sw="1.4")}<h3>{esc(i["title"])}</h3><p>{i["text"]}</p></div>' for i in ty["items"])
    return f'''
<section class="section types" id="projects">
  <div class="container">
    <div class="section-head">
      <h2 class="h-section">{esc(ty["title"])}</h2>
      <p class="lead">{esc(ty["intro"])}</p>
    </div>
    <div class="types__grid">{items}</div>
  </div>
</section>'''

def process(t):
    p = t["process"]
    steps = "".join(f'<li class="step"><h3>{esc(s["title"])}</h3><p>{esc(s["text"])}</p></li>' for s in p["steps"])
    return f'''
<section class="section process" id="process">
  <div class="container">
    <div class="section-head">
      <h2 class="h-section">{esc(p["title"])}</h2>
      <p class="lead">{esc(p["intro"])}</p>
    </div>
    <ol class="steps">{steps}</ol>
  </div>
</section>'''

def history(t):
    hs = t["history"]
    items = []
    for i, m in enumerate(hs["items"]):
        now = " milestone--now" if i == len(hs["items"]) - 1 else ""
        items.append(f'<li class="milestone{now}"><span class="milestone__year">{esc(m["year"])}</span><div><h3>{esc(m["title"])}</h3><p>{esc(m["text"])}</p></div></li>')
    return f'''
<section class="section history" id="history">
  <div class="container history__grid">
    <div class="history__head">
      <h2 class="h-section">{esc(hs["title"])}</h2>
      <p class="lead">{esc(hs["intro"])}</p>
    </div>
    <ol class="timeline">{"".join(items)}</ol>
  </div>
</section>'''

def clients(t):
    c = t["clients"]
    items = "".join(f'<div class="client"><h3>{esc(i["title"])}</h3><p>{esc(i["text"])}</p></div>' for i in c["items"])
    return f'''
<section class="section clients" id="clients">
  <div class="container">
    <div class="section-head"><h2 class="h-section">{esc(c["title"])}</h2></div>
    <div class="clients__grid">{items}</div>
  </div>
</section>'''

def band(t):
    c = t["cta"]
    return f'''
<section class="band" aria-labelledby="band-title" style="--fallback:{FALLBACKS[1]}">
  <div class="band__img" data-photo-bg="{PHOTOS["band"]}" data-w="2000"></div>
  <div class="container">
    <h2 id="band-title">{esc(c["title"])}</h2>
    <p>{esc(c["text"])}</p>
    <a class="btn btn--gold" href="#contact">{esc(c["button"])}</a>
  </div>
</section>'''

def faq(t):
    f = t["faq"]
    items = "".join(f'<details><summary><span>{esc(i["q"])}</span>{svg(ICONS["plus"], sw="1.8")}</summary><div class="answer"><p>{i["a"]}</p></div></details>' for i in f["items"])
    return f'''
<section class="section faq" id="faq">
  <div class="container faq__grid">
    <div class="faq__head"><h2 class="h-section">{esc(f["title"])}</h2></div>
    <div class="faq__list">{items}</div>
  </div>
</section>'''

def contact(t, lang):
    c, fm = t["contact"], t["contact"]["form"]
    email = CONFIG["email"]
    info = [f'<li><span class="ico">{svg(ICONS["mail"])}</span><div><strong>{esc(c["emailLabel"])}</strong><a href="mailto:{email}">{email}</a></div></li>']
    if CONFIG["phone"]:
        tel = re.sub(r"[^\d+]", "", CONFIG["phone"])
        wa = f' <a href="https://wa.me/{CONFIG["whatsapp"]}" rel="noopener">WhatsApp</a>' if CONFIG["whatsapp"] else ""
        info.append(f'<li><span class="ico">{svg(ICONS["phone"])}</span><div><strong>{esc(c["phoneLabel"])}</strong><a href="tel:{tel}">{esc(CONFIG["phone"])}</a>{wa}</div></li>')
    info.append(f'<li><span class="ico">{svg(ICONS["pin"])}</span><div><strong>{esc(c["locationLabel"])}</strong><span>{esc(c["location"])}</span></div></li>')
    info.append(f'<li><span class="ico">{svg(ICONS["clock"])}</span><div><strong>{esc(c["hoursLabel"])}</strong><span>{esc(c["hours"])}</span></div></li>')

    intents = "".join(
        f'<label class="chip"><input type="radio" name="inquiry_type" value="{k}"{" checked" if k == "buy" else ""}><span>{esc(v)}</span></label>'
        for k, v in fm["intents"].items())
    standards = "".join(
        f'<label class="chip"><input type="checkbox" name="credit_types" value="{k}"><span>{esc(v)}</span></label>'
        for k, v in fm["standards"].items())
    ptypes = "".join(f'<option value="{"" if k == "any" else k}">{esc(v)}</option>' for k, v in fm["projectTypes"].items())
    req = f' <span class="req">({esc(fm["required"])})</span>'

    return f'''
<section class="section contact" id="contact">
  <div class="container contact__grid">
    <div>
      <h2 class="h-section">{esc(c["title"])}</h2>
      <p class="lead">{esc(c["intro"])}</p>
      <ul class="contact__info">{"".join(info)}</ul>
    </div>
    <form class="form" id="quote-form" novalidate>
      <fieldset>
        <legend>{esc(fm["intentLabel"])}</legend>
        <div class="chips">{intents}</div>
      </fieldset>
      <div class="fields">
        <div class="field">
          <label for="f-name">{esc(fm["name"])}{req}</label>
          <input id="f-name" name="full_name" type="text" autocomplete="name" required maxlength="120" aria-describedby="e-name">
          <p class="field__error" id="e-name">{esc(fm["errName"])}</p>
        </div>
        <div class="field">
          <label for="f-company">{esc(fm["company"])}</label>
          <input id="f-company" name="company" type="text" autocomplete="organization" maxlength="160">
        </div>
        <div class="field">
          <label for="f-email">{esc(fm["email"])}{req}</label>
          <input id="f-email" name="email" type="email" autocomplete="email" required maxlength="200" aria-describedby="e-email">
          <p class="field__error" id="e-email">{esc(fm["errEmail"])}</p>
        </div>
        <div class="field">
          <label for="f-phone">{esc(fm["phone"])}</label>
          <input id="f-phone" name="phone" type="tel" autocomplete="tel" maxlength="40">
        </div>
        <div class="field">
          <label for="f-country">{esc(fm["country"])}</label>
          <input id="f-country" name="country" type="text" autocomplete="country-name" maxlength="80">
        </div>
        <div class="field">
          <label for="f-ptype">{esc(fm["projectType"])}</label>
          <select id="f-ptype" name="project_type">{ptypes}</select>
        </div>
        <fieldset class="field field--full" style="margin:0">
          <legend class="label">{esc(fm["standardsLabel"])}</legend>
          <div class="chips">{standards}</div>
        </fieldset>
        <div class="field">
          <label for="f-volume">{esc(fm["volume"])}</label>
          <input id="f-volume" name="volume_tco2e" type="text" inputmode="numeric" placeholder="{esc(fm["volumePh"])}" maxlength="60">
        </div>
        <div class="field">
          <label for="f-vintage">{esc(fm["vintage"])}</label>
          <input id="f-vintage" name="vintage" type="text" placeholder="{esc(fm["vintagePh"])}" maxlength="60">
        </div>
        <div class="field field--full">
          <label for="f-message">{esc(fm["message"])}</label>
          <textarea id="f-message" name="message" maxlength="4000" placeholder="{esc(fm["messagePh"])}"></textarea>
        </div>
      </div>
      <div class="hp" aria-hidden="true"><label for="f-website">Website</label><input id="f-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
      <div class="consent">
        <input id="f-consent" name="consent" type="checkbox" required aria-describedby="e-consent">
        <label for="f-consent">{esc(fm["consent"])} <button type="button" class="link-btn" data-open-privacy>{esc(fm["consentLink"])}</button>.</label>
        <p class="field__error" id="e-consent">{esc(fm["errConsent"])}</p>
      </div>
      <div class="form__actions">
        <button class="btn btn--gold" type="submit">{esc(fm["submit"])}</button>
      </div>
      <div class="form__status" role="status" tabindex="-1"></div>
    </form>
  </div>
</section>'''

def footer(t, lang, path):
    f, n = t["footer"], t["nav"]
    links = [("about", n["about"]), ("credits", n["credits"]), ("process", n["process"]),
             ("history", n["history"]), ("faq", n["faq"]), ("contact", n["contact"])]
    navs = "".join(f'<li><a href="#{i}">{esc(l)}</a></li>' for i, l in links)
    langs = "".join(f'<li><a href="{rel(path, DATA[l]["path"])}" hreflang="{HREFLANG[l]}" lang="{HREFLANG[l]}">{esc(DATA[l]["langLabel"])}</a></li>' for l in LANGS)
    return f'''
<footer class="site-footer">
  <div class="container">
    <div class="footer__top">
      <div>
        <a class="brand" href="#top" aria-label="Digistore Hub">{logo_mark()}<span class="brand__name">Digistore Hub</span></a>
        <p class="footer__tagline">{esc(f["tagline"])}</p>
        <p class="footer__tagline"><a href="mailto:{CONFIG["email"]}">{CONFIG["email"]}</a></p>
      </div>
      <div><p class="footer__col-title">Digistore Hub</p><ul class="footer__nav">{navs}</ul></div>
      <div><p class="footer__col-title">{esc(n["language"])}</p><ul class="footer__nav">{langs}</ul></div>
    </div>
    <div class="footer__legal">
      <p>DIGISTORE Hub FZ-LLC. {esc(f["licence"])}.</p>
      <p>{esc(f["disclaimer"])}</p>
      <div class="footer__row">
        <span>© <span id="year">2026</span> DIGISTORE Hub FZ-LLC. {esc(f["rights"])}</span>
        <button type="button" class="link-btn" data-open-privacy>{esc(f["privacy"])}</button>
        <span>{esc(f["photos"])}</span>
      </div>
    </div>
  </div>
</footer>
<dialog class="privacy" id="privacy" aria-labelledby="privacy-title">
  <div class="privacy__inner">
    <h2 id="privacy-title">{esc(t["privacy"]["title"])}</h2>
    {"".join(f"<p>{esc(p)}</p>" for p in t["privacy"]["body"])}
    <p><a href="mailto:{CONFIG["email"]}">{CONFIG["email"]}</a></p>
    <button type="button" class="btn btn--ink" data-close>{esc(t["privacy"]["close"])}</button>
  </div>
</dialog>'''

def head(t, lang, path, css):
    m = t["meta"]
    url = f'{CONFIG["domain"]}/{path}'
    alts = "\n".join(f'  <link rel="alternate" hreflang="{HREFLANG[l]}" href="{CONFIG["domain"]}/{DATA[l]["path"]}">' for l in LANGS)
    ld = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "DIGISTORE Hub FZ-LLC",
        "alternateName": "Digistore Hub",
        "url": CONFIG["domain"] + "/",
        "logo": CONFIG["domain"] + "/favicon.svg",
        "email": CONFIG["email"],
        "description": m["description"],
        "address": {"@type": "PostalAddress", "streetAddress": "VUPR0439, Compass Building, Al Hulaila Industrial Zone-FZ", "addressLocality": "Ras Al Khaimah", "addressCountry": "AE"},
        "areaServed": "Worldwide",
        "knowsLanguage": ["en", "es", "zh"],
    }
    root = "../" if path else ""
    return f'''<!DOCTYPE html>
<html lang="{HREFLANG[lang]}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(m["title"])}</title>
  <meta name="description" content="{esc(m["description"])}">
  <link rel="canonical" href="{url}">
{alts}
  <link rel="alternate" hreflang="x-default" href="{CONFIG["domain"]}/">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Digistore Hub">
  <meta property="og:title" content="{esc(m["title"])}">
  <meta property="og:description" content="{esc(m["description"])}">
  <meta property="og:url" content="{url}">
  <meta property="og:locale" content="{m["ogLocale"]}">
  <meta property="og:image" content="{unsplash(HERO[0]["photo"], 1200)}&h=630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#0F2E2A">
  <meta name="msvalidate.01" content="E2E8974AAF2AB3C93FF313C2E1F2054A">
  <link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
  <link rel="preload" href="{root}assets/fonts/archivo-latin-wdth-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preconnect" href="https://images.unsplash.com" crossorigin>
  <link rel="preconnect" href="{CONFIG["supabaseUrl"]}" crossorigin>
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
  <style>
{css}
  </style>
</head>'''

def build_page(lang):
    t = DATA[lang]
    path = t["path"]
    css = (SRC / "styles.css").read_text(encoding="utf-8").replace("{{ROOT}}", "../" if path else "")
    js = (SRC / "app.js").read_text(encoding="utf-8")
    fm = t["contact"]["form"]
    text = {
        "menu": t["nav"]["menu"], "close": t["nav"]["close"],
        "pause": t["hero"]["pause"], "play": t["hero"]["play"],
        "sending": fm["sending"], "success": fm["success"], "error": fm["error"], "errTooFast": fm["errTooFast"],
    }
    cfg = {"supabaseUrl": CONFIG["supabaseUrl"], "supabaseKey": CONFIG["supabaseKey"], "email": CONFIG["email"], "lang": DB_LANG[lang], "preview": PREVIEW}
    body = "".join([
        header(t, lang, path),
        '<main id="main">',
        hero(t), marquee(t), about(t), credits(t), types(t), process(t), history(t), clients(t), band(t), faq(t), contact(t, lang),
        "</main>",
        footer(t, lang, path),
    ])
    banner = ('<div style="position:fixed;left:12px;bottom:12px;z-index:60;max-width:min(420px,calc(100% - 24px));background:#C8A24A;color:#0F2E2A;padding:10px 14px;border-radius:10px;font:500 14px/1.4 Arial,sans-serif;box-shadow:0 10px 30px -10px rgba(0,0,0,.5)">Anteprima: in questa pagina le foto dello slider e l\'invio del modulo sono disattivati. Sul sito pubblicato funzionano.</div>') if PREVIEW else ""
    doc = f'''{head(t, lang, path, css)}
<body>
{body}
{banner}
<script>window.DH_CONFIG = {json.dumps(cfg)}; window.DH_TEXT = {json.dumps(text, ensure_ascii=False)};</script>
<script>
{js}
</script>
</body>
</html>
'''
    out = DIST / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    return out

def build_extras():
    (DIST / "favicon.svg").write_text(favicon_svg(), encoding="utf-8")
    (DIST / "CNAME").write_text(CONFIG["domain"].split("//")[1] + "\n", encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {CONFIG['domain']}/sitemap.xml\n", encoding="utf-8")
    urls = []
    for l in LANGS:
        alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{HREFLANG[x]}" href="{CONFIG["domain"]}/{DATA[x]["path"]}"/>' for x in LANGS)
        urls.append(f'  <url>\n    <loc>{CONFIG["domain"]}/{DATA[l]["path"]}</loc>{alts}\n  </url>')
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")
    (DIST / "404.html").write_text(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Page not found | Digistore Hub</title><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#0F2E2A;color:#F7FAF8;font-family:"Helvetica Neue",Arial,sans-serif;text-align:center;padding:24px}}
a{{display:inline-block;margin:8px;padding:12px 22px;border-radius:999px;background:#C8A24A;color:#0F2E2A;font-weight:600;text-decoration:none}}h1{{font-size:2rem;margin:0 0 12px}}p{{opacity:.8}}</style></head>
<body><main><h1>Page not found</h1><p>Pagina non trovata · Página no encontrada · 页面未找到</p>
<a href="/">English</a><a href="/it/">Italiano</a><a href="/es/">Español</a><a href="/zh/">中文</a></main></body></html>
''', encoding="utf-8")

if __name__ == "__main__":
    DATA = {l: json.loads((SRC / "i18n" / f"{l}.json").read_text(encoding="utf-8")) for l in LANGS}
    for l in LANGS:
        p = build_page(l)
        print("built", p, f"{p.stat().st_size/1024:.0f} KB")
    build_extras()
    print("extras ok")
