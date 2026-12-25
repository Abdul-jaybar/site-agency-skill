#!/usr/bin/env python3
"""SiteAgency site generator: one content file + one style -> a polished, single-file website.

Usage:
  build_site.py site.json [--agency agency.json] [--out sites/<slug>/index.html] [--style bold]
  build_site.py --styles          # list the styles

site.json holds only the business's content (see assets/site.example.json). Sections with no
content are left out automatically. Photos: "unsplash:<id>" (see assets/photo-library.json),
any https URL, or a relative file path once the client sends their own photos.
"""
import argparse
import html
import json
import os
import re
import sys
import urllib.parse
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- styles
STYLES = {
    "bold": {
        "for": "urgent trades: plumber, electrician, locksmith, HVAC, pest control, towing",
        "fonts": "family=Archivo:wght@500;700;800;900&family=Inter:wght@400;500;600",
        "head": "'Archivo', system-ui, sans-serif", "body": "'Inter', system-ui, sans-serif",
        "bg": "#ffffff", "surface": "#f3f5f8", "ink": "#0e141b", "muted": "#566170",
        "accent": "#ff5a1f", "accent_ink": "#ffffff", "dark": "#0e141b", "dark_ink": "#ffffff",
        "radius": "16px", "btn_radius": "12px", "head_weight": "900", "head_transform": "none",
        "head_spacing": "-0.03em", "hero": "full",
    },
    "earth": {
        "for": "builders, roofers, landscapers, carpenters, kitchen fitters, painters",
        "fonts": "family=Barlow+Condensed:wght@600;700;800&family=Barlow:wght@400;500;600",
        "head": "'Barlow Condensed', system-ui, sans-serif", "body": "'Barlow', system-ui, sans-serif",
        "bg": "#fbfaf7", "surface": "#eeebe3", "ink": "#1d211c", "muted": "#5d6358",
        "accent": "#2f6b3a", "accent_ink": "#ffffff", "dark": "#1d211c", "dark_ink": "#f4f1e8",
        "radius": "6px", "btn_radius": "4px", "head_weight": "800", "head_transform": "uppercase",
        "head_spacing": "0.005em", "hero": "full",
    },
    "warm": {
        "for": "cafes, bakeries, restaurants, takeaways, food trucks, bars",
        "fonts": "family=Fraunces:opsz,wght@9..144,600;9..144,800&family=DM+Sans:wght@400;500;700",
        "head": "'Fraunces', Georgia, serif", "body": "'DM Sans', system-ui, sans-serif",
        "bg": "#fff9f1", "surface": "#f6eadb", "ink": "#2a1b12", "muted": "#6e5a4c",
        "accent": "#c2410c", "accent_ink": "#ffffff", "dark": "#2a1b12", "dark_ink": "#fff4e6",
        "radius": "22px", "btn_radius": "999px", "head_weight": "800", "head_transform": "none",
        "head_spacing": "-0.02em", "hero": "split",
    },
    "luxe": {
        "for": "barbers, hair & beauty salons, nails, spas, tattoo studios",
        "fonts": "family=Cormorant+Garamond:wght@500;600;700&family=Manrope:wght@400;500;700",
        "head": "'Cormorant Garamond', Georgia, serif", "body": "'Manrope', system-ui, sans-serif",
        "bg": "#0f0e0d", "surface": "#1a1816", "ink": "#f3ede4", "muted": "#b5aa9b",
        "accent": "#c9a66b", "accent_ink": "#141210", "dark": "#080707", "dark_ink": "#f3ede4",
        "radius": "4px", "btn_radius": "2px", "head_weight": "600", "head_transform": "none",
        "head_spacing": "-0.01em", "hero": "full",
    },
    "calm": {
        "for": "dentists, physio, clinics, therapists, accountants, solicitors, tutors",
        "fonts": "family=Plus+Jakarta+Sans:wght@400;500;600;700;800",
        "head": "'Plus Jakarta Sans', system-ui, sans-serif", "body": "'Plus Jakarta Sans', system-ui, sans-serif",
        "bg": "#ffffff", "surface": "#eef6f5", "ink": "#0f2a2e", "muted": "#557074",
        "accent": "#0f7c78", "accent_ink": "#ffffff", "dark": "#0c3b3d", "dark_ink": "#ffffff",
        "radius": "20px", "btn_radius": "999px", "head_weight": "800", "head_transform": "none",
        "head_spacing": "-0.025em", "hero": "split",
    },
    "fresh": {
        "for": "cleaners, pet groomers, florists, retail, car wash, phone repair, fitness",
        "fonts": "family=Outfit:wght@400;500;600;700;800",
        "head": "'Outfit', system-ui, sans-serif", "body": "'Outfit', system-ui, sans-serif",
        "bg": "#ffffff", "surface": "#f0f6ff", "ink": "#101828", "muted": "#596579",
        "accent": "#2563eb", "accent_ink": "#ffffff", "dark": "#0b1b3a", "dark_ink": "#ffffff",
        "radius": "24px", "btn_radius": "999px", "head_weight": "700", "head_transform": "none",
        "head_spacing": "-0.025em", "hero": "split",
    },
}

# ---------------------------------------------------------------- icons (24x24 stroke, from Lucide / Feather: see THIRD-PARTY-NOTICES.md)
ICONS = {
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "chat": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 5L2 7"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "star": '<path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01z" fill="currentColor" stroke="none"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
    "arrow": '<path d="M5 12h14M12 5l7 7-7 7"/>',
    "droplet": '<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5S5 13 5 15a7 7 0 0 0 7 7z"/>',
    "zap": '<path d="M13 2 3 14h9l-1 8 10-12h-9z"/>',
    "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94z"/>',
    "flame": '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.07-2.14-.22-4.05 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.15.43-2.29 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
    "home": '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "sparkles": '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 3v4M17 5h4M5 17v4M3 19h4"/>',
    "scissors": '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.12 15.88M14.47 14.48 20 20M8.12 8.12 12 12"/>',
    "coffee": '<path d="M17 8h1a4 4 0 1 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4z"/><path d="M6 2v2M10 2v2M14 2v2"/>',
    "utensils": '<path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2M7 2v20M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3zm0 0v7"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
    "hammer": '<path d="m15 12-8.5 8.5a2.12 2.12 0 1 1-3-3L12 9"/><path d="M17.64 15 22 10.64"/><path d="m20.91 11.7-1.25-1.25c-.6-.6-.93-1.4-.93-2.25v-.86L16.01 4.6a5.56 5.56 0 0 0-3.94-1.64H9l.92.82A6.18 6.18 0 0 1 12 8.4v1.56l2 2h2.47l2.26 1.91"/>',
    "truck": '<path d="M10 17h4V5H2v12h3"/><path d="M20 17h2v-3.34a4 4 0 0 0-1.17-2.83L19 9h-5v8h1"/><circle cx="7.5" cy="17.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
    "heart": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7z"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "brush": '<path d="M18 2H6a2 2 0 0 0-2 2v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2z"/><path d="M20 5h1a1 1 0 0 1 1 1v3a2 2 0 0 1-2 2h-8v3"/><path d="M10 14h4v7a1 1 0 0 1-1 1h-2a1 1 0 0 1-1-1z"/>',
    "car": '<path d="M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9L18.4 10.5 16 7H8l-2.4 3.5-2.1.6C2.7 11.3 2 12.1 2 13v3c0 .6.4 1 1 1h2"/><circle cx="7" cy="17" r="2"/><circle cx="17" cy="17" r="2"/><path d="M9 17h6"/>',
    "smile": '<circle cx="12" cy="12" r="10"/><path d="M8 14s1.5 2 4 2 4-2 4-2M9 9h.01M15 9h.01"/>',
    "dumbbell": '<path d="M6.5 6.5v11M17.5 6.5v11M3 9v6M21 9v6M6.5 12h11"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    "tag": '<path d="M12.59 2.59A2 2 0 0 0 11.17 2H4a2 2 0 0 0-2 2v7.17a2 2 0 0 0 .59 1.42l8.7 8.7a2.43 2.43 0 0 0 3.42 0l6.58-6.58a2.43 2.43 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
    "thermometer": '<path d="M14 4v10.54a4 4 0 1 1-4 0V4a2 2 0 0 1 4 0z"/>',
    "key": '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6M15.5 7.5l3 3L22 7l-3-3"/>',
    "paw": '<circle cx="11" cy="4" r="2"/><circle cx="18" cy="8" r="2"/><circle cx="20" cy="16" r="2"/><path d="M9 10a5 5 0 0 1 5 5v3.5a3.5 3.5 0 0 1-6.84 1.05Q6.52 17.48 4.46 16.84A3.5 3.5 0 0 1 5.5 10z"/>',
    "flower": '<circle cx="12" cy="12" r="3"/><path d="M12 9V3M12 21v-6M9 12H3M21 12h-6M7.8 7.8 5 5M19 19l-2.8-2.8M16.2 7.8 19 5M5 19l2.8-2.8"/>',
}


def icon(name, size=22):
    body = ICONS.get(name, ICONS["check"])
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>')


# ---------------------------------------------------------------- helpers
def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def img_url(src, w=1200, h=None):
    if not src:
        return ""
    if src.startswith("unsplash:"):
        q = f"auto=format&fit=crop&w={w}&q=75" + (f"&h={h}" if h else "")
        return f"https://images.unsplash.com/photo-{src.split(':', 1)[1]}?{q}"
    return src


def img_tag(src, alt, w=900, h=None, cls="", eager=False):
    if not src:
        return ""
    srcset = ""
    if src.startswith("unsplash:"):
        srcset = ", ".join(f"{img_url(src, ww, int(h * ww / w) if h else None)} {ww}w" for ww in (480, 800, 1200, 1600) if ww <= w * 2)
        srcset = f' srcset="{e(srcset)}" sizes="(max-width: 760px) 100vw, 50vw"'
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img class="{cls}" src="{e(img_url(src, w, h))}"{srcset} alt="{e(alt)}" {load}>'


def digits(s):
    return re.sub(r"\D", "", s or "")


def tel(s):
    s = (s or "").strip()
    return ("+" if s.startswith("+") else "") + digits(s)


# ---------------------------------------------------------------- sections
def nav(b, has):
    links = [("#services", b.get("services_label") or "Services", has["services"]), ("#about", "About", has["about"]),
             ("#work", "Our work", has["gallery"]), ("#reviews", "Reviews", has["reviews"]),
             ("#contact", "Contact", True)]
    items = "".join(f'<a href="{h}">{t}</a>' for h, t, ok in links if ok)
    call = (f'<a class="btn btn-accent btn-sm" href="tel:{e(tel(b.get("phone")))}">{icon("phone", 18)}'
            f'<span>{e(b.get("phone"))}</span></a>') if b.get("phone") else ""
    mark = e((b.get("name") or "?")[0])
    return f'''<header class="nav" id="top"><div class="wrap nav-in">
  <a class="brand" href="#top"><span class="mark">{mark}</span><span>{e(b.get("name"))}</span></a>
  <nav class="links">{items}</nav>{call}
</div></header>'''


def rating_chip(b):
    r = b.get("rating")
    if not r or not r.get("score"):
        return ""
    stars = icon("star", 16) * 5
    cnt = f' · {e(r.get("count"))} reviews' if r.get("count") else ""
    src = f' on {e(r.get("source"))}' if r.get("source") else ""
    return f'<span class="rating"><span class="stars">{stars}</span><strong>{e(r["score"])}</strong>{src}{cnt}</span>'


def hero(d, b, style):
    h = d.get("hero", {})
    p = h.get("cta_primary") or ({"label": f"Call {b.get('phone')}", "href": f"tel:{tel(b.get('phone'))}", "icon": "phone"} if b.get("phone") else None)
    wa = digits(b.get("whatsapp"))
    s = h.get("cta_secondary") or ({"label": "WhatsApp us", "href": f"https://wa.me/{wa}?text=" + urllib.parse.quote(h.get("whatsapp_text") or f"Hi {b.get('name')}, "), "icon": "chat"} if wa else None)
    btns = ""
    if p:
        btns += f'<a class="btn btn-accent btn-lg" href="{e(p["href"])}">{icon(p.get("icon", "arrow"), 20)}<span>{e(p["label"])}</span></a>'
    if s:
        btns += f'<a class="btn btn-ghost btn-lg" href="{e(s["href"])}">{icon(s.get("icon", "arrow"), 20)}<span>{e(s["label"])}</span></a>'
    chips = "".join(f'<li>{icon("check", 18)}{e(x)}</li>' for x in d.get("highlights", [])[:4])
    eyebrow = f'<p class="eyebrow">{icon("pin", 16)}{e(h.get("eyebrow"))}</p>' if h.get("eyebrow") else ""
    text = f'''{eyebrow}<h1>{e(h.get("headline") or b.get("name"))}</h1>
      <p class="hero-sub">{e(h.get("sub"))}</p>
      <div class="hero-ctas">{btns}</div>
      {rating_chip(b)}
      {f'<ul class="hero-points">{chips}</ul>' if chips else ''}'''
    image = h.get("image")
    if style["hero"] == "full":
        card = ""
        if b.get("phone"):
            today = (b.get("hours") or [[None, None]])[0]
            hours_line = f'<p class="hc-row">{icon("clock", 18)}{e(today[0])}: {e(today[1])}</p>' if today[0] else ""
            card = f'''<aside class="hero-card reveal">
        <p class="hc-label">{e(h.get("card_label") or "Talk to us today")}</p>
        <a class="hc-phone" href="tel:{e(tel(b.get("phone")))}">{e(b.get("phone"))}</a>
        {hours_line}
        {f'<p class="hc-row">{icon("pin", 18)}{e(", ".join(b.get("areas", [])[:3]) or b.get("town"))}</p>' if (b.get("areas") or b.get("town")) else ''}
      </aside>'''
        bg = f'style="--hero-img:url(\'{e(img_url(image, 2000))}\')"' if image else ""
        return f'''<section class="hero hero-full" {bg}><div class="wrap hero-grid">
    <div class="hero-text reveal">{text}</div>{card}
  </div></section>'''
    badge = ""
    if b.get("rating", {}).get("score"):
        badge = f'<div class="hero-badge">{icon("star", 18)}<strong>{e(b["rating"]["score"])}</strong><span>{e(b["rating"].get("source", ""))}</span></div>'
    elif b.get("town"):
        badge = f'<div class="hero-badge">{icon("pin", 18)}<span>{e(b.get("town"))}</span></div>'
    return f'''<section class="hero hero-split"><div class="wrap hero-grid">
    <div class="hero-text reveal">{text}</div>
    <div class="hero-media reveal">{img_tag(image, h.get("image_alt") or b.get("name"), 1000, 1100, "hero-img", eager=True)}{badge}</div>
  </div></section>'''


def section_head(kicker, title, sub=""):
    k = f'<p class="kicker">{e(kicker)}</p>' if kicker else ""
    s = f'<p class="sec-sub">{e(sub)}</p>' if sub else ""
    return f'<div class="sec-head reveal">{k}<h2>{e(title)}</h2>{s}</div>'


def services(d):
    sv = d.get("services") or []
    if not sv:
        return ""
    meta = d.get("services_meta", {})
    cards = []
    for x in sv:
        media = (f'<div class="svc-img">{img_tag(x["image"], x.get("title"), 700, 460)}</div>' if x.get("image")
                 else f'<div class="svc-icon">{icon(x.get("icon", "check"), 26)}</div>')
        price = f'<p class="svc-price">{e(x["price"])}</p>' if x.get("price") else ""
        cards.append(f'<article class="svc reveal">{media}<div class="svc-body"><h3>{e(x.get("title"))}</h3><p>{e(x.get("text"))}</p>{price}</div></article>')
    return f'''<section id="services" class="sec"><div class="wrap">
  {section_head(meta.get("kicker", "What we do"), meta.get("title", "Services"), meta.get("sub", ""))}
  <div class="svc-grid{" svc-n3" if len(cards) % 3 == 0 else ""}">{"".join(cards)}</div></div></section>'''


def strip(d):
    items = d.get("stats") or []
    if not items:
        return ""
    cells = "".join(f'<div class="stat"><strong>{e(x.get("value"))}</strong><span>{e(x.get("label"))}</span></div>' for x in items[:4])
    return f'<section class="stats"><div class="wrap stats-in reveal">{cells}</div></section>'


def about(d):
    a = d.get("about")
    if not a:
        return ""
    pts = "".join(f'<li>{icon("check", 18)}<span>{e(x)}</span></li>' for x in a.get("points", []))
    return f'''<section id="about" class="sec sec-soft"><div class="wrap split">
  <div class="split-media reveal">{img_tag(a.get("image"), a.get("heading"), 1000, 1000, "rounded")}</div>
  <div class="split-text reveal"><p class="kicker">{e(a.get("kicker", "About us"))}</p><h2>{e(a.get("heading"))}</h2>
  {"".join(f"<p>{e(p)}</p>" for p in (a.get("text") if isinstance(a.get("text"), list) else [a.get("text", "")]))}
  {f'<ul class="ticks">{pts}</ul>' if pts else ''}</div></div></section>'''


def steps(d):
    st = d.get("steps") or []
    if not st:
        return ""
    meta = d.get("steps_meta", {})
    cells = "".join(f'<li class="step reveal"><span class="step-n">{i}</span><h3>{e(x.get("title"))}</h3><p>{e(x.get("text"))}</p></li>' for i, x in enumerate(st, 1))
    return f'''<section class="sec"><div class="wrap">{section_head(meta.get("kicker", "How it works"), meta.get("title", "Simple from start to finish"))}
  <ol class="steps">{cells}</ol></div></section>'''


def gallery(d, demo):
    g = d.get("gallery") or []
    if not g:
        return ""
    meta = d.get("gallery_meta", {})
    imgs = "".join(f'<figure class="g-item reveal">{img_tag(x, meta.get("alt", "Our work"), 900, 900)}</figure>' for x in g[:7])
    n = min(len(g), 7)
    note_text = meta.get("note", "Sample photos — your own photos go here.") if demo else ""
    note = f'<p class="sample-note">{e(note_text)}</p>' if note_text else ""
    return f'''<section id="work" class="sec sec-dark"><div class="wrap">{section_head(meta.get("kicker", "Our work"), meta.get("title", "Recent work"), meta.get("sub", ""))}
  <div class="gallery g-n{n}">{imgs}</div>{note}</div></section>'''


def reviews(d):
    rv = d.get("reviews") or []
    if not rv:
        return ""
    cards = "".join(f'''<figure class="review reveal"><div class="stars">{icon("star", 16) * max(1, min(5, int(x.get("stars", 5))))}</div>
      <blockquote>{e(x.get("text"))}</blockquote><figcaption><strong>{e(x.get("name"))}</strong>{f" · {e(x.get('source'))}" if x.get("source") else ""}</figcaption></figure>''' for x in rv[:6])
    return f'''<section id="reviews" class="sec sec-soft"><div class="wrap">{section_head("Reviews", d.get("reviews_title", "What customers say"))}
  <div class="reviews">{cards}</div></div></section>'''


def prices(d):
    """Price list or menu: {"kicker","title","note","groups":[{"name","items":[{"name","price","text"}]}]}"""
    pr = d.get("prices") or {}
    if not pr.get("groups"):
        return ""
    cols = ""
    for g in pr["groups"]:
        rows = "".join(f'''<li><span class="pr-n">{e(x.get("name"))}{f"<small>{e(x.get('text'))}</small>" if x.get("text") else ""}</span><span class="pr-p">{e(x.get("price"))}</span></li>''' for x in g.get("items", []))
        cols += f'<div class="pr-g reveal"><h3>{e(g.get("name"))}</h3><ul>{rows}</ul></div>'
    note = f'<p class="sample-note">{e(pr["note"])}</p>' if pr.get("note") else ""
    return f'''<section id="prices" class="sec"><div class="wrap">{section_head(pr.get("kicker", "Prices"), pr.get("title", "Price list"))}
  <div class="pr">{cols}</div>{note}</div></section>'''


def request(d, b, demo):
    """Booking / quote request form: {"title","text","button","options":[...],"ask_date":true}.
    Sends through the visitor's own email or text app to the business, so it needs no server."""
    q = d.get("request")
    if not q:
        return ""
    opts = "".join(f"<option>{e(o)}</option>" for o in q.get("options", []))
    sel = f'<label>{e(q.get("options_label", "Service"))}<select name="Service">{opts}</select></label>' if opts else ""
    when = ('<label>Preferred day<input type="date" name="Day"></label><label>Preferred time<input type="time" name="Time"></label>'
            if q.get("ask_date", True) else "")
    return f'''<section id="request" class="sec sec-soft"><div class="wrap">{section_head(q.get("kicker", "Book"), q.get("title", "Request an appointment"), q.get("text", ""))}
  <form class="req reveal" id="req-form" data-email="{e(b.get("email") or "")}" data-phone="{e(tel(b["phone"]) if b.get("phone") else "")}" data-demo="{1 if demo else 0}">
    <label>Your name<input name="Name" autocomplete="name" required></label><label>Phone<input name="Phone" type="tel" autocomplete="tel" required></label>
    {sel}{when}<label class="wide">Notes<textarea name="Notes" rows="3"></textarea></label>
    <div class="wide"><button class="btn btn-accent btn-lg" type="submit">{icon("calendar", 20)}<span>{e(q.get("button", "Send request"))}</span></button>
    <p class="req-msg" role="status"></p></div></form></div></section>'''


def faq(d):
    f = d.get("faq") or []
    if not f:
        return ""
    items = "".join(f'<details class="qa reveal"><summary>{e(x.get("q"))}<span class="plus"></span></summary><p>{e(x.get("a"))}</p></details>' for x in f)
    return f'<section class="sec"><div class="wrap narrow">{section_head("FAQ", "Good questions")}{items}</div></section>'


def cta_band(d, b):
    c = d.get("cta") or {}
    if not (c or b.get("phone")):
        return ""
    if c.get("href"):
        btn = f'<a class="btn btn-dark btn-lg" href="{e(c["href"])}">{icon(c.get("icon", "arrow"), 20)}<span>{e(c.get("button") or "Get started")}</span></a>'
    elif b.get("phone"):
        btn = f'<a class="btn btn-dark btn-lg" href="tel:{e(tel(b.get("phone")))}">{icon("phone", 20)}<span>{e(c.get("button") or "Call " + (b.get("phone") or ""))}</span></a>'
    else:
        btn = ""
    return f'''<section class="cta"><div class="wrap cta-in reveal"><div><h2>{e(c.get("heading") or "Ready when you are")}</h2>
  <p>{e(c.get("text") or "")}</p></div>{btn}</div></section>'''


def contact(d, b):
    hrs = b.get("hours") or []
    rows = "".join(f'<tr><td>{e(a)}</td><td>{e(t)}</td></tr>' for a, t in hrs)
    areas = "".join(f'<li>{e(x)}</li>' for x in b.get("areas", []))
    q = b.get("map_query") or b.get("address") or ", ".join(x for x in [b.get("name"), b.get("town")] if x)
    mapf = f'<iframe class="map" title="Map" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q={e(urllib.parse.quote(q))}&z=13&output=embed"></iframe>' if q else ""
    lines = ""
    if b.get("phone"):
        lines += f'<a class="c-line" href="tel:{e(tel(b["phone"]))}">{icon("phone")}<span>{e(b["phone"])}</span></a>'
    if b.get("whatsapp"):
        lines += f'<a class="c-line" href="https://wa.me/{e(digits(b["whatsapp"]))}">{icon("chat")}<span>WhatsApp</span></a>'
    if b.get("email"):
        lines += f'<a class="c-line" href="mailto:{e(b["email"])}">{icon("mail")}<span>{e(b["email"])}</span></a>'
    if b.get("address"):
        lines += f'<p class="c-line">{icon("pin")}<span>{e(b["address"])}</span></p>'
    return f'''<section id="contact" class="sec"><div class="wrap contact">
  <div class="reveal"><p class="kicker">Contact</p><h2>{e(d.get("contact_title") or "Get in touch")}</h2>{lines}
    {f'<h3 class="mini">Areas we cover</h3><ul class="chips">{areas}</ul>' if areas else ''}
    {f'<h3 class="mini">Opening hours</h3><table class="hours">{rows}</table>' if rows else ''}</div>
  <div class="reveal">{mapf}</div></div></section>'''


def claim(d, b, ag):
    pk = ag.get("packages") or []
    sym = ag.get("currency_symbol", "")
    opts = []
    for i, p in enumerate(pk[:2]):
        price = p.get("price")
        price_s = f"{sym}{price:g}" if isinstance(price, (int, float)) else e(price)
        monthly = p.get("monthly")
        mon = f'<p class="pk-mon">then {sym}{monthly:g}/month</p>' if isinstance(monthly, (int, float)) else (f'<p class="pk-mon">{e(monthly)}</p>' if monthly else "")
        feats = "".join(f"<li>{icon('check', 16)}{e(f)}</li>" for f in p.get("features", []))
        label = f'{p.get("name")} ({price_s}' + (f' + {sym}{monthly:g}/mo' if isinstance(monthly, (int, float)) else "") + ")"
        opts.append(f'''<label class="pk"><input type="radio" name="pkg" value="{e(label)}" {"checked" if i == 0 else ""}>
      <span class="pk-card"><span class="pk-name">{e(p.get("name"))}</span><span class="pk-price">{price_s}</span>{mon}
      <span class="pk-desc">{e(p.get("desc", ""))}</span>{f'<ul class="pk-feats">{feats}</ul>' if feats else ''}</span></label>''')
    opts.append(f'''<label class="pk"><input type="radio" name="pkg" value="My own budget"><span class="pk-card"><span class="pk-name">Your budget</span>
      <span class="pk-price">You say</span><span class="pk-desc">Tell {e(ag.get("owner_first_name", "us"))} what you'd like to spend and they'll suggest what fits.</span></span></label>''')
    return f'''<section class="claim" id="claim"><div class="wrap">
  <div class="claim-head"><p class="kicker">For {e(b.get("name"))}</p><h2>Like this website? It can be yours.</h2>
  <p>{e(ag.get("owner_first_name", "We"))} at {e(ag.get("agency_name", ""))} made this preview for you. Pick an option and tap send — it goes straight to {e(ag.get("owner_first_name", "us"))}. No obligation.</p></div>
  <form class="claim-form" id="claim-form" onsubmit="return false">
    <div class="pks">{"".join(opts)}</div>
    <div class="claim-fields">
      <label>Your name<input id="c-name" autocomplete="name"></label>
      <label>Budget (optional)<input id="c-budget" placeholder="e.g. {e(sym)}300"></label>
      <label class="wide">Anything you'd change? (optional)<textarea id="c-msg" rows="2"></textarea></label>
    </div>
    <div class="claim-actions">
      {f'<button class="btn btn-accent btn-lg" type="button" data-send="whatsapp">{icon("chat", 20)}<span>Send on WhatsApp</span></button>' if ag.get("whatsapp_digits") else ''}
      {f'<button class="btn btn-ghost btn-lg" type="button" data-send="email">{icon("mail", 20)}<span>Send by email</span></button>' if ag.get("email") else ''}
    </div>
    <p class="claim-alt">Or contact {e(ag.get("owner_first_name", ""))} directly: {e(ag.get("email", ""))} · {e(ag.get("phone_display", ""))}</p>
  </form></div></section>'''


def footer(b, ag, demo, year):
    credit = f' · Website preview by {e(ag.get("agency_name"))}' if demo and ag.get("agency_name") else ""
    return f'''<footer class="foot"><div class="wrap foot-in"><a class="brand" href="#top"><span class="mark">{e((b.get("name") or "?")[0])}</span><span>{e(b.get("name"))}</span></a>
  <p>© {year} {e(b.get("name"))}{(" · " + e(b.get("town"))) if b.get("town") else ""}{credit}</p></div></footer>'''


def mobile_bar(b):
    parts = []
    if b.get("phone"):
        parts.append(f'<a class="btn btn-accent" href="tel:{e(tel(b["phone"]))}">{icon("phone", 18)}<span>Call</span></a>')
    if b.get("whatsapp"):
        parts.append(f'<a class="btn btn-dark" href="https://wa.me/{e(digits(b["whatsapp"]))}">{icon("chat", 18)}<span>WhatsApp</span></a>')
    return f'<div class="mbar">{"".join(parts)}</div>' if parts else ""


# ---------------------------------------------------------------- css / js
def css(s, d):
    c = dict(s)
    c.update({k: v for k, v in (d.get("colors") or {}).items() if v})
    return f""":root{{--bg:{c['bg']};--surface:{c['surface']};--ink:{c['ink']};--muted:{c['muted']};--accent:{c['accent']};--accent-ink:{c['accent_ink']};--dark:{c['dark']};--dark-ink:{c['dark_ink']};--r:{c['radius']};--br:{c['btn_radius']};--head:{c['head']};--body:{c['body']};--hw:{c['head_weight']};--ht:{c['head_transform']};--hs:{c['head_spacing']}}}
*{{box-sizing:border-box;min-width:0}}html{{scroll-behavior:smooth;scroll-padding-top:80px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 var(--body);-webkit-font-smoothing:antialiased;overflow-x:clip}}
img{{max-width:100%;display:block}}a{{color:inherit;text-decoration:none}}
h1,h2,h3{{font-family:var(--head);font-weight:var(--hw);text-transform:var(--ht);letter-spacing:var(--hs);line-height:1.05;margin:0 0 .5em}}
h1{{font-size:clamp(40px,6.4vw,78px)}}h2{{font-size:clamp(32px,4.4vw,54px)}}h3{{font-size:clamp(20px,2vw,24px);line-height:1.2}}
p{{margin:0 0 1em}}.wrap{{max-width:1240px;margin:0 auto;padding:0 clamp(18px,4vw,40px)}}.narrow{{max-width:820px}}
.btn{{display:inline-flex;align-items:center;justify-content:center;gap:.55em;font:600 16px/1 var(--body);padding:15px 22px;border-radius:var(--br);border:2px solid transparent;cursor:pointer;transition:transform .2s,box-shadow .2s,background .2s;white-space:nowrap}}
.btn:hover{{transform:translateY(-2px)}}.btn:focus-visible,a:focus-visible,summary:focus-visible{{outline:3px solid var(--accent);outline-offset:3px}}
.btn-lg{{padding:18px 26px;font-size:17px}}.btn-sm{{padding:11px 16px;font-size:15px}}
.btn-accent{{background:var(--accent);color:var(--accent-ink);box-shadow:0 10px 30px -10px var(--accent)}}
.btn-ghost{{border-color:currentColor;background:transparent;color:inherit}}.btn-dark{{background:var(--dark);color:var(--dark-ink)}}
.preview{{background:#000;color:#fff;font:500 13px/1.4 var(--body);text-align:center;padding:9px 16px}}.preview a{{color:#fff;font-weight:700;text-decoration:underline}}
.nav{{position:sticky;top:0;z-index:50;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-bottom:1px solid color-mix(in srgb,var(--ink) 9%,transparent)}}
.nav-in{{display:flex;align-items:center;gap:28px;height:74px}}.brand{{display:flex;align-items:center;gap:12px;font:var(--hw) 21px/1 var(--head);text-transform:var(--ht);letter-spacing:var(--hs)}}
.mark{{width:40px;height:40px;border-radius:calc(var(--r) * .6);background:var(--accent);color:var(--accent-ink);display:grid;place-items:center;font-size:20px;flex:none}}
.links{{display:flex;gap:26px;margin-left:auto;font-weight:500;font-size:15px}}.links a{{opacity:.78}}.links a:hover{{opacity:1}}
.hero{{position:relative}}.hero .eyebrow{{display:inline-flex;align-items:center;gap:8px;font-weight:600;font-size:15px;padding:8px 14px;border-radius:999px;margin-bottom:22px}}
.hero-sub{{font-size:clamp(18px,1.6vw,21px);max-width:560px;margin-bottom:30px}}.hero-ctas{{display:flex;flex-wrap:wrap;gap:12px;margin-bottom:26px}}
.rating{{display:inline-flex;align-items:center;gap:8px;font-size:15px;flex-wrap:wrap}}.stars{{display:inline-flex;color:#f5b301;gap:1px}}
.hero-points{{list-style:none;padding:0;margin:22px 0 0;display:flex;flex-wrap:wrap;gap:10px 22px;font-weight:500;font-size:15px}}.hero-points li{{display:flex;align-items:center;gap:7px}}.hero-points svg{{color:var(--accent)}}
.hero-full{{background:var(--dark) var(--hero-img) center/cover no-repeat;color:#fff;min-height:min(88vh,820px);display:flex;align-items:center;padding:90px 0}}
.hero-full::before{{content:"";position:absolute;inset:0;background:linear-gradient(100deg,rgba(0,0,0,.86) 0%,rgba(0,0,0,.62) 48%,rgba(0,0,0,.2) 100%)}}
.hero-full .wrap{{position:relative;width:100%}}.hero-full .eyebrow{{background:rgba(255,255,255,.14);backdrop-filter:blur(6px)}}.hero-full .hero-sub{{color:rgba(255,255,255,.88)}}
.hero-full .hero-grid{{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,.8fr);gap:48px;align-items:end}}
.hero-card{{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border-radius:var(--r);padding:28px}}
.hc-label{{font-size:14px;text-transform:uppercase;letter-spacing:.08em;opacity:.8;margin:0 0 6px}}.hc-phone{{display:block;font:var(--hw) clamp(28px,3vw,36px)/1.1 var(--head);margin-bottom:16px}}
.hc-row{{display:flex;gap:10px;align-items:center;margin:8px 0 0;font-size:15px;opacity:.9}}
.hero-split{{padding:clamp(40px,7vw,90px) 0 clamp(50px,7vw,100px);background:radial-gradient(1200px 500px at 85% -10%,color-mix(in srgb,var(--accent) 16%,transparent),transparent 60%)}}
.hero-split .hero-grid{{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:clamp(30px,5vw,70px);align-items:center}}
.hero-split .eyebrow{{background:color-mix(in srgb,var(--accent) 12%,transparent);color:var(--accent)}}.hero-split .hero-sub{{color:var(--muted)}}
.hero-media{{position:relative}}.hero-img{{width:100%;aspect-ratio:10/11;object-fit:cover;border-radius:calc(var(--r) * 1.6);box-shadow:0 40px 80px -30px rgba(0,0,0,.35)}}
.hero-badge{{position:absolute;left:-18px;bottom:28px;background:var(--bg);color:var(--ink);border-radius:var(--r);padding:14px 18px;display:flex;align-items:center;gap:8px;box-shadow:0 20px 50px -15px rgba(0,0,0,.3);font-size:15px}}.hero-badge svg{{color:#f5b301}}
.hero-badge strong{{font:var(--hw) 22px/1 var(--head)}}
.sec{{padding:clamp(64px,9vw,120px) 0}}.sec-soft{{background:var(--surface)}}.sec-dark{{background:var(--dark);color:var(--dark-ink)}}
.sec-head{{max-width:720px;margin-bottom:clamp(32px,5vw,56px)}}.kicker{{color:var(--accent);font-weight:700;font-size:14px;text-transform:uppercase;letter-spacing:.12em;margin-bottom:12px}}
.sec-sub{{color:var(--muted);font-size:19px}}.sec-dark .sec-sub{{color:inherit;opacity:.75}}
.svc-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,270px),1fr));gap:20px}}
@media (min-width:900px){{.svc-n3{{grid-template-columns:repeat(3,minmax(0,1fr))}}}}
.svc{{background:var(--bg);border:1px solid color-mix(in srgb,var(--ink) 10%,transparent);border-radius:var(--r);overflow:hidden;transition:transform .25s,box-shadow .25s}}
.svc:hover{{transform:translateY(-4px);box-shadow:0 24px 50px -24px rgba(0,0,0,.25)}}.svc-img img{{width:100%;aspect-ratio:3/2;object-fit:cover}}
.svc-icon{{margin:28px 28px 0;width:56px;height:56px;border-radius:calc(var(--r) * .8);background:color-mix(in srgb,var(--accent) 13%,transparent);color:var(--accent);display:grid;place-items:center}}
.svc-body{{padding:22px 28px 28px}}.svc-body p{{color:var(--muted);margin:0}}.svc-price{{margin-top:12px!important;font-weight:700;color:var(--ink)!important}}
.stats{{background:var(--accent);color:var(--accent-ink)}}.stats-in{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:20px;padding-top:34px;padding-bottom:34px}}
.stat strong{{display:block;font:var(--hw) clamp(30px,3.6vw,44px)/1.1 var(--head)}}.stat span{{opacity:.9;font-size:15px}}
.split{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(30px,6vw,80px);align-items:center}}
.rounded{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:calc(var(--r) * 1.4)}}.split-text p{{color:var(--muted)}}
.ticks{{list-style:none;padding:0;margin:24px 0 0;display:grid;gap:12px}}.ticks li{{display:flex;gap:12px;align-items:flex-start;font-weight:500}}
.ticks svg{{flex:none;color:var(--accent-ink);background:var(--accent);border-radius:50%;padding:3px;width:24px;height:24px;margin-top:2px}}
.steps{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:20px;counter-reset:s}}
.step{{padding:30px;border-radius:var(--r);background:var(--surface)}}.step p{{color:var(--muted);margin:0}}
.step-n{{display:grid;place-items:center;width:46px;height:46px;border-radius:50%;background:var(--accent);color:var(--accent-ink);font:var(--hw) 20px/1 var(--head);margin-bottom:18px}}
.gallery{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));grid-auto-rows:clamp(150px,18vw,240px);gap:14px}}
.g-item{{margin:0;overflow:hidden;border-radius:var(--r)}}.gallery>.g-item:first-child{{grid-column:span 2;grid-row:span 2}}
.g-n1{{grid-template-columns:1fr}}.g-n1>.g-item:first-child,.g-n2>.g-item:first-child{{grid-column:auto;grid-row:span 2}}.g-n2{{grid-template-columns:repeat(2,minmax(0,1fr))}}
.g-n3{{grid-template-columns:repeat(3,minmax(0,1fr))}}.g-n3>.g-item:first-child{{grid-column:auto;grid-row:span 2}}.g-n3>.g-item{{grid-row:span 2}}
.g-n4>.g-item:nth-child(4){{grid-column:span 2}}.g-n6>.g-item:nth-child(6){{grid-column:span 2}}
.g-item img{{width:100%;height:100%;object-fit:cover;transition:transform .6s}}.g-item:hover img{{transform:scale(1.05)}}
.sample-note{{margin:16px 0 0;font-size:13px;opacity:.6}}
.reviews{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:20px}}
.review{{margin:0;background:var(--bg);border-radius:var(--r);padding:30px;border:1px solid color-mix(in srgb,var(--ink) 9%,transparent)}}
.review blockquote{{margin:14px 0 18px;font-size:18px}}.review figcaption{{color:var(--muted);font-size:15px}}
.qa{{border-bottom:1px solid color-mix(in srgb,var(--ink) 12%,transparent);padding:6px 0}}.qa summary{{list-style:none;cursor:pointer;display:flex;justify-content:space-between;gap:20px;padding:16px 0;font-weight:600;font-size:18px}}
.qa summary::-webkit-details-marker{{display:none}}.plus{{position:relative;width:18px;height:18px;flex:none;margin-top:5px}}.plus::before,.plus::after{{content:"";position:absolute;background:var(--accent);inset:8px 0;border-radius:2px}}
.plus::after{{inset:0 8px;transition:transform .2s}}.qa[open] .plus::after{{transform:scaleY(0)}}.qa p{{color:var(--muted);padding-bottom:12px}}
.pr{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:clamp(28px,4vw,56px)}}.pr ul{{list-style:none;padding:0;margin:0}}
.pr li{{display:flex;justify-content:space-between;gap:20px;padding:13px 0;border-bottom:1px solid color-mix(in srgb,var(--ink) 12%,transparent)}}.pr-n{{font-weight:500}}.pr-n small{{display:block;color:var(--muted);font-weight:400;font-size:14px}}.pr-p{{font-weight:700;white-space:nowrap}}
.req{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:16px;max-width:860px}}.req label{{display:flex;flex-direction:column;gap:7px;font-size:15px;font-weight:600}}.req .wide{{grid-column:1/-1}}
.req ::-webkit-calendar-picker-indicator{{filter:{'invert(1)' if c['bg'].lstrip('#')[:1] in '0123' else 'none'}}}
.req input,.req select,.req textarea{{font:16px var(--body);color:var(--ink);background:var(--bg);padding:14px;border-radius:calc(var(--r) * .6);border:1px solid color-mix(in srgb,var(--ink) 22%,transparent);width:100%}}.req-msg{{margin:14px 0 0;font-weight:600}}
.cta{{background:var(--accent);color:var(--accent-ink)}}.cta-in{{display:flex;align-items:center;justify-content:space-between;gap:30px;flex-wrap:wrap;padding-top:clamp(48px,6vw,80px);padding-bottom:clamp(48px,6vw,80px)}}
.cta h2{{margin-bottom:.25em}}.cta p{{margin:0;opacity:.9;font-size:19px}}
.contact{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(30px,5vw,70px);align-items:start}}
.c-line{{display:flex;align-items:center;gap:14px;font-size:19px;font-weight:600;margin:0 0 14px}}.c-line svg{{color:var(--accent);flex:none}}
.mini{{font-size:15px;text-transform:uppercase;letter-spacing:.1em;font-family:var(--body);font-weight:700;margin:32px 0 12px;color:var(--muted)}}
.chips{{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:8px}}.chips li{{background:var(--surface);padding:7px 14px;border-radius:999px;font-size:15px;font-weight:500}}
.hours{{width:100%;max-width:420px;border-collapse:collapse}}.hours td{{padding:9px 0;border-bottom:1px solid color-mix(in srgb,var(--ink) 10%,transparent)}}.hours td:last-child{{text-align:right;font-weight:600}}
.map{{width:100%;aspect-ratio:4/3.4;border:0;border-radius:var(--r);filter:saturate(.9)}}
.claim,.sec-dark{{--on-dark:color-mix(in srgb,var(--accent) 45%,#fff)}}.claim .kicker,.sec-dark .kicker{{color:var(--on-dark)}}
.claim{{background:var(--dark);color:var(--dark-ink);padding:clamp(64px,9vw,110px) 0}}.claim-head{{max-width:720px;margin-bottom:34px}}.claim-head p{{opacity:.8}}
.pks{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:16px;margin-bottom:22px}}
.pk{{cursor:pointer;display:block}}.pk input{{position:absolute;opacity:0;pointer-events:none}}
.pk-card{{display:flex;flex-direction:column;height:100%;padding:26px;border-radius:var(--r);background:rgba(255,255,255,.06);border:2px solid rgba(255,255,255,.14);transition:border-color .2s,background .2s}}
.pk input:checked+.pk-card{{border-color:var(--on-dark);background:rgba(255,255,255,.1)}}.pk input:focus-visible+.pk-card{{outline:3px solid var(--accent);outline-offset:3px}}
.pk-name{{font-weight:700;opacity:.85}}.pk-price{{font:var(--hw) 44px/1.1 var(--head);margin:6px 0 2px}}.pk-mon{{margin:0 0 10px;color:var(--on-dark);font-weight:600}}
.pk-desc{{opacity:.75;font-size:15px}}.pk-feats{{list-style:none;padding:0;margin:14px 0 0;display:grid;gap:7px;font-size:15px}}.pk-feats li{{display:flex;gap:8px;align-items:center}}.pk-feats svg{{color:var(--on-dark);flex:none}}
.claim-fields{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:14px;margin-bottom:20px}}
.claim-fields label{{display:flex;flex-direction:column;gap:7px;font-size:15px;font-weight:600}}.claim-fields .wide{{grid-column:1/-1}}
.claim-fields input,.claim-fields textarea{{font:16px var(--body);padding:14px;border-radius:calc(var(--r) * .6);border:1px solid rgba(255,255,255,.25);background:rgba(255,255,255,.07);color:inherit}}
.claim-actions{{display:flex;flex-wrap:wrap;gap:12px}}.claim-alt{{margin-top:18px;font-size:14px;opacity:.65}}
.foot{{padding:34px 0;border-top:1px solid color-mix(in srgb,var(--ink) 10%,transparent)}}.foot-in{{display:flex;justify-content:space-between;align-items:center;gap:20px;flex-wrap:wrap}}.foot p{{margin:0;color:var(--muted);font-size:14px}}
.mbar{{display:none}}
.reveal{{opacity:0;transform:translateY(24px);transition:opacity .7s ease,transform .7s ease}}.reveal.in{{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){{.reveal{{opacity:1;transform:none;transition:none}}html{{scroll-behavior:auto}}.btn,.svc,.g-item img{{transition:none}}}}
@media (max-width:960px){{.links{{display:none}}.nav .btn{{margin-left:auto}}.hero-full .hero-grid,.hero-split .hero-grid,.split,.contact{{grid-template-columns:minmax(0,1fr)}}.hero-card{{max-width:420px}}.hero-badge{{left:14px}}}}
@media (max-width:640px){{body{{font-size:16px}}.nav .btn span{{display:none}}.nav .btn{{padding:11px}}.hero-full{{min-height:auto;padding:70px 0 60px}}.hero-ctas .btn{{flex:1 1 100%}}
.gallery{{grid-template-columns:repeat(2,minmax(0,1fr))!important;grid-auto-rows:150px}}.gallery>.g-item{{grid-column:auto!important;grid-row:auto!important}}.gallery>.g-item:first-child{{grid-column:span 2!important;grid-row:span 2!important}}
.mbar{{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:10px;position:fixed;left:12px;right:12px;bottom:12px;z-index:60;padding:8px;border-radius:calc(var(--br) + 8px);background:color-mix(in srgb,var(--bg) 85%,transparent);backdrop-filter:blur(14px);box-shadow:0 12px 40px -10px rgba(0,0,0,.35)}}
.mbar .btn{{padding:14px}}.foot{{padding-bottom:110px}}}}"""


JS = """<script>
(function(){
  var io='IntersectionObserver' in window ? new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})},{rootMargin:'0px 0px -8% 0px'}) : null;
  document.querySelectorAll('.reveal').forEach(function(el){io?io.observe(el):el.classList.add('in')});
  var rq=document.getElementById('req-form');
  if(rq) rq.addEventListener('submit',function(ev){ev.preventDefault();
    var out=rq.querySelector('.req-msg');
    if(rq.dataset.demo==='1'){out.textContent='This is a preview, so nothing was sent. On the live site this request goes straight to the business.';return}
    var t=[];new FormData(rq).forEach(function(v,k){if(v)t.push(k+': '+v)});t=t.join('\\n');
    if(rq.dataset.email) location.href='mailto:'+rq.dataset.email+'?subject='+encodeURIComponent('Booking request')+'&body='+encodeURIComponent(t);
    else if(rq.dataset.phone) location.href='sms:'+rq.dataset.phone+'?&body='+encodeURIComponent(t);
    out.textContent='Press send in your email or text app to finish.';
  });
  var f=document.getElementById('claim-form'); if(!f) return;
  function msg(){
    var pkg=(f.querySelector('input[name=pkg]:checked')||{}).value||'', n=f.querySelector('#c-name').value.trim(),
        b=f.querySelector('#c-budget').value.trim(), m=f.querySelector('#c-msg').value.trim();
    return "Hi, I'd like to make the "+BIZ+" website mine.\\nOption: "+pkg+(b?"\\nBudget: "+b:"")+(n?"\\nName: "+n:"")+(m?"\\nNotes: "+m:"")+"\\nPreview: "+location.href.split('#')[0];
  }
  f.querySelectorAll('[data-send]').forEach(function(btn){btn.addEventListener('click',function(){
    var t=msg();
    if(btn.dataset.send==='whatsapp') location.href='https://wa.me/'+AG_WA+'?text='+encodeURIComponent(t);
    else location.href='mailto:'+AG_EMAIL+'?subject='+encodeURIComponent('Website for '+BIZ)+'&body='+encodeURIComponent(t);
  })});
})();
</script>"""


# ---------------------------------------------------------------- build
def js_str(s):
    """A string that is safe inside an inline <script>."""
    return json.dumps(s or "").replace("<", "\\u003c")


def build(d, ag, style_name=None, year=None):
    year = year or date.today().year
    style_name = style_name or d.get("style") or "bold"
    if style_name not in STYLES:
        sys.exit(f"Unknown style '{style_name}'. Choose from: {', '.join(STYLES)}")
    s = dict(STYLES[style_name])
    if d.get("hero_layout") in ("full", "split"):
        s["hero"] = d["hero_layout"]
    b = d.get("business", {})
    demo = d.get("demo", True)
    has = {k: bool(d.get(k)) for k in ("services", "about", "gallery", "reviews")}
    title = d.get("seo_title") or (b.get("name") or "") + (f' — {b["trade"]}' if b.get("trade") else "") + (f' in {b["town"]}' if b.get("town") else "")
    desc = d.get("seo_description") or (d.get("hero", {}).get("sub") or "")
    hero_img = d.get("hero", {}).get("image")
    preload = f'<link rel="preload" as="image" href="{e(img_url(hero_img, 2000))}">' if hero_img and s["hero"] == "full" else ""
    ribbon = (f'<div class="preview">Preview made for {e(b.get("name"))} by {e(ag.get("agency_name", ""))} · '
              f'<a href="#claim">Make it yours</a></div>') if demo else ""
    js_vars = (f"<script>var BIZ={js_str(b.get('name'))},AG_WA={js_str(digits(ag.get('whatsapp_digits')))},"
               f"AG_EMAIL={js_str(ag.get('email'))};</script>") if demo else ""
    body = "\n".join(x for x in [
        ribbon, nav(b, has), "<main>", hero(d, b, s), strip(d), services(d), prices(d), about(d), steps(d),
        gallery(d, demo), reviews(d), request(d, b, demo), faq(d), cta_band(d, b), contact(d, b),
        claim(d, b, ag) if demo else "", "</main>", footer(b, ag, demo, year), mobile_bar(b),
        js_vars, JS] if x)
    theme = s["dark"] if style_name != "luxe" else s["bg"]
    return f"""<!DOCTYPE html>
<html lang="{e(d.get('lang', 'en'))}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' if demo else ''}
<meta name="theme-color" content="{theme}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
{f'<meta property="og:image" content="{e(img_url(hero_img, 1200, 630))}">' if hero_img else ''}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://images.unsplash.com">
<link href="https://fonts.googleapis.com/css2?{s['fonts']}&display=swap" rel="stylesheet">
{preload}
<style>{css(s, d)}</style>
</head>
<body>
{body}
</body>
</html>
"""


def leftover_markers(htmldoc):
    return sorted(set(re.findall(r"\[CHECK[^\]]*\]|\{\{[^}]*\}\}", htmldoc)))


def main():
    p = argparse.ArgumentParser(description="Build a demo/client website from a content file")
    p.add_argument("site", nargs="?")
    p.add_argument("--agency", default="agency.json")
    p.add_argument("--out")
    p.add_argument("--style")
    p.add_argument("--styles", action="store_true", help="list styles and exit")
    a = p.parse_args()
    if a.styles or not a.site:
        for k, v in STYLES.items():
            print(f"  {k:6} {v['for']}")
        return
    with open(a.site, encoding="utf-8") as f:
        d = json.load(f)
    ag = {}
    if os.path.exists(a.agency):
        with open(a.agency, encoding="utf-8") as f:
            ag = json.load(f)
    elif d.get("demo", True):
        print(f"warning: {a.agency} not found — claim section will have no contact details", file=sys.stderr)
    out = a.out or os.path.join("sites", d.get("slug") or re.sub(r"[^a-z0-9]+", "-", (d.get("business", {}).get("name", "site") + " " + d.get("business", {}).get("town", "")).lower()).strip("-"), "index.html")
    doc = build(d, ag, a.style)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)
    marks = leftover_markers(doc)
    print(f"Built {out} ({len(doc) // 1024} KB, style={a.style or d.get('style') or 'bold'})")
    if marks:
        print("Still to check before sending: " + ", ".join(marks))


if __name__ == "__main__":
    main()
