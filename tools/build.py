#!/usr/bin/env python3
"""Build the static portfolio from content/site.json.

    python3 tools/build.py

Writes index.html, one folder per project (e.g. crowdtasksg/index.html), a
contact page and redirect pages for the old /work and /visual-work addresses.
All links are relative, so the site works at username.github.io and at
username.github.io/repo.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = json.loads((ROOT / "content" / "site.json").read_text())

NAME = "Joy Ng"
ROLE = "UX designer"
KAO = "٩(˘◡˘)۶"
EMAIL = "joyngxueqi@gmail.com"
LINKS = [
    ("LinkedIn", "https://www.linkedin.com/in/joy-ng"),
    ("LottieFiles", "https://lottiefiles.com/joyng"),
    ("Facebook", "https://www.facebook.com/joyngxueqi/"),
]
SECTION_IDS = {"work": "work", "visual-work": "visual"}

# Topic filters on the home page. Edit freely: keys are project slugs.
TOPICS = {"civic": "Civic tech", "crowd": "Crowdsourcing", "fin": "Fintech", "research": "Research & prototypes"}
PROJECT_TOPICS = {
    "covid19-national-projects": ["civic"],
    "crowdtasksg": ["civic", "crowd"],
    "respondersg": ["civic", "crowd"],
    "personal-alert-button-system": ["civic"],
    "oneservice-mobile-app-v4": ["civic", "crowd"],
    "flowbanker-fx-portal": ["fin"],
    "digital-token-login-biometric-2fa": ["fin"],
    "quizzoo": ["research", "crowd"],
    "smart-tracker-for-people-with-dementia-pwd": ["research"],
    "the-experience-of-collecting-music-in-the-streaming-age": ["research"],
    "crowd-trails-experience-of-places": ["research", "crowd"],
    "sonicbard-real-time-sound-control-for-storytellers": ["research"],
    "scribz-gesture-based-interaction": ["research"],
}

esc = html.escape
ARROW = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'


def head(title, prefix, description="", dark=False):
    home = prefix or "./"
    desc = f'<meta name="description" content="{esc(description)}">' if description else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
{desc}
<link rel="icon" href="{prefix}{SITE['favicon']}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="{prefix}css/style.css">
</head>
<body{' class="dark"' if dark else ''}>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <a class="wordmark" href="{home}">joy ng <span class="kao" aria-hidden="true">{KAO}</span></a>
  <nav class="topnav" aria-label="Main">
    <a href="{home}#work">Work</a>
    <a href="{home}#visual">Visual</a>
    <a href="https://lottiefiles.com/joyng" target="_blank" rel="noopener">Motion</a>
    <a class="pill" href="{prefix}contact/">Say hi</a>
  </nav>
</header>
<main id="main">
"""


def foot(prefix, cta=True):
    links = "".join(f'<a href="{u}" target="_blank" rel="noopener">{esc(n)}</a>' for n, u in LINKS)
    big = f"""<p class="label lime">Contact</p>
    <h2 class="footer-title">Got a crowd to design for? Let's talk.</h2>
    <a class="footer-mail" href="mailto:{EMAIL}">{EMAIL} {ARROW}</a>""" if cta else ""
    return f"""</main>
<footer class="footer" id="contact">
  <div class="wrap">
    {big}
    <div class="footer-bar">
      <div class="footer-links">{links}</div>
      <span>&copy; {NAME} {KAO}</span>
    </div>
  </div>
</footer>
<div class="lightbox" hidden><button class="lightbox-close" aria-label="Close">&times;</button><img alt=""></div>
<script src="{prefix}js/site.js" defer></script>
</body>
</html>
"""


def tag(t):
    return f'<span class="tag">{esc(t)}</span>'


def row(i, c, prefix):
    topics = PROJECT_TOPICS.get(c["slug"], [])
    tags = "".join(tag(TOPICS[t]) for t in topics)
    return f"""<li class="row" data-topics="{' '.join(topics)}">
  <a href="{prefix}{c['slug']}/">
    <span class="row-year">{esc(c.get('date', ''))}</span>
    <span class="row-main">
      <span class="row-head"><span class="row-no">{i:02d}</span><span class="row-title">{esc(c['title'])}</span></span>
      {f'<span class="row-desc">{esc(c["description"])}</span>' if c.get('description') else ''}
      <span class="tags">{tags}</span>
    </span>
    <span class="row-thumb"><img src="{prefix}{c['cover']}" alt="" loading="lazy" decoding="async"></span>
  </a>
</li>"""


def tile(c, prefix):
    return f"""<a class="vtile" href="{prefix}{c['slug']}/">
  <span class="vtile-img"><img src="{prefix}{c['cover']}" alt="" loading="lazy" decoding="async"></span>
  <span class="vtile-meta"><span>{esc(c['title'])}</span><span class="mono">{esc(c.get('date', ''))}</span></span>
</a>"""


def render_text(items):
    out = []
    for it in items:
        k = it["kind"]
        if k in ("ul", "ol"):
            out.append(f"<{k}>" + "".join(f"<li>{i}</li>" for i in it["items"]) + f"</{k}>")
        elif k == "h2":
            out.append(f"<h2>{it['html']}</h2>")
        elif k == "h3":
            out.append(f"<h3>{it['html']}</h3>")
        elif k == "lead":
            out.append(f'<p class="lead">{it["html"]}</p>')
        elif k == "small":
            out.append(f'<p class="small">{it["html"]}</p>')
        else:
            out.append(f"<p>{it['html']}</p>")
    return '<div class="prose">' + "\n".join(out) + "</div>"


def figcaption(b):
    return f"<figcaption>{b['caption']}</figcaption>" if b.get("caption") else ""


def render_block(b, prefix, title):
    t = b["type"]
    if t == "text":
        return render_text(b["content"])
    if t == "image":
        style = f' style="--w:{b["width"]}%"' if b.get("width", 100) < 100 else ""
        return (f'<figure class="media"{style}><img src="{prefix}{b["src"]}" alt="{esc(title)}" '
                f'loading="lazy" decoding="async" data-zoom>{figcaption(b)}</figure>')
    if t == "gallery":
        imgs = "".join(
            f'<div class="tile" style="--r:{(i["w"] or 1) / (i["h"] or 1):.4f}">'
            f'<img src="{prefix}{i["src"]}" alt="{esc(title)}" loading="lazy" decoding="async" data-zoom></div>'
            for i in b["items"])
        return f'<figure class="media gallery"><div class="tiles">{imgs}</div>{figcaption(b)}</figure>'
    if t == "video":
        style = f' style="--w:{b["width"]}%"' if b.get("width", 100) < 100 else ""
        mw = f' style="max-width:{b["maxw"]}px"' if b.get("maxw") and b.get("width", 100) == 100 else ""
        return (f'<figure class="media video"{style}><video src="{prefix}{b["src"]}" poster="{prefix}{b["poster"]}" '
                f'controls muted loop playsinline preload="metadata"{mw}></video>{figcaption(b)}</figure>')
    if t == "embed":
        mw = f"max-width:{b['maxw']}px;" if b.get("maxw") else ""
        return (f'<figure class="media embed" style="{mw}"><div class="ratio" style="padding-bottom:{b["ratio"]}%">'
                f'<iframe src="{esc(b["src"])}" title="{esc(title)}" loading="lazy" allowfullscreen></iframe></div>'
                f"{figcaption(b)}</figure>")
    if t == "form":
        return ""
    raise ValueError(t)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


# ---------- home ----------
ux = SITE["galleries"]["work"]
visual = SITE["galleries"]["visual-work"]
years = [int(c["date"]) for g in SITE["galleries"].values() for c in g if c.get("date", "").isdigit()]
span = f"{min(years)} — {max(years)}"
n_crowd = sum(1 for c in ux if "crowd" in PROJECT_TOPICS.get(c["slug"], []))

chips = [("all", "All", len(ux))] + [
    (k, v, sum(1 for c in ux if k in PROJECT_TOPICS.get(c["slug"], []))) for k, v in TOPICS.items()]
chip_html = "".join(
    f'<button class="chip" type="button" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">'
    f'{esc(label)} <span class="mono">{n}</span></button>' for k, label, n in chips)
ticker = " ✦ ".join(esc(c["title"]) for c in ux)

p = ""
home = head(f"{NAME} — UX designer portfolio", p, f"{NAME}, {ROLE}. Designing for the crowd, one person at a time.") + f"""
<section class="hero wrap" id="top">
  <p class="label">{ROLE} · Portfolio {span}</p>
  <h1>Designing for the <mark>crowd</mark>,<br>one person at a time.</h1>
  <div class="hero-foot">
    <p class="hero-sub">Civic apps that let a nation pitch in, alert systems for seniors living alone, banking flows that have to feel safe. I research, prototype and ship products where many people take part.</p>
    <dl class="stats">
      <div><dt>Case studies</dt><dd>{len(ux)}</dd></div>
      <div><dt>Crowdsourced</dt><dd>{n_crowd}</dd></div>
      <div><dt>Years</dt><dd class="blue">{max(years) - min(years) + 1}</dd></div>
    </dl>
  </div>
</section>

<div class="ticker" aria-hidden="true"><div class="ticker-track"><span>{ticker} ✦ </span><span>{ticker} ✦ </span></div></div>

<section class="wrap section" id="work">
  <div class="section-head">
    <h2>Selected UX work</h2>
    <div class="chips" role="group" aria-label="Filter projects by topic">{chip_html}</div>
  </div>
  <ol class="rows">{''.join(row(i + 1, c, p) for i, c in enumerate(ux))}</ol>
  <p class="empty" hidden>No projects in this topic.</p>
</section>

<section class="wrap section" id="visual">
  <div class="section-head"><h2>Visual work</h2></div>
  <div class="vgrid">{''.join(tile(c, p) for c in visual)}</div>
</section>
""" + foot(p)
write(ROOT / "index.html", home)

# ---------- project pages ----------
order = [(g, pr) for g in SITE["nav"] for pr in g["projects"]]
cover_info = {c["slug"]: c for g in SITE["galleries"].values() for c in g}
p = "../"
for idx, (group, proj) in enumerate(order):
    page = SITE["pages"][proj["slug"]]
    info = cover_info.get(proj["slug"], {})
    sid = SECTION_IDS.get(group["slug"], group["slug"])
    is_ux = group["slug"] == "work"
    number = idx + 1 if is_ux else idx + 1 - len(SITE["nav"][0]["projects"])
    prev_p = order[idx - 1][1] if idx > 0 else None
    next_p = order[idx + 1][1] if idx < len(order) - 1 else None
    body = "\n".join(render_block(b, p, page["title"]) for b in page["blocks"])
    desc = page.get("description") or info.get("description") or ""
    topics = [TOPICS[t] for t in PROJECT_TOPICS.get(proj["slug"], [])]
    chips_top = tag(("Case study " if is_ux else "Visual ") + f"{number:02d}") + "".join(tag(t) for t in topics)
    facts = [("Year", info.get("date", "")), ("Type", "UX work" if is_ux else "Visual work"),
             ("Topics", " · ".join(topics) or "Visual design")]
    facts_html = "".join(f"<div><dt>{k}</dt><dd>{esc(v)}</dd></div>" for k, v in facts if v)
    pager = '<nav class="pager wrap" aria-label="More projects">'
    pager += (f'<a href="{p}{prev_p["slug"]}/"><span class="label">&larr; Previous</span>{esc(prev_p["title"])}</a>'
              if prev_p else "<span></span>")
    pager += (f'<a class="next" href="{p}{next_p["slug"]}/"><span class="label">Next &rarr;</span>{esc(next_p["title"])}</a>'
              if next_p else "<span></span>")
    pager += "</nav>"
    html_out = head(f"{page['title']} — {NAME}", p, desc) + f"""
<article class="project">
  <header class="project-head wrap">
    <a class="back label" href="{p}#{sid}">&larr; All work</a>
    <div class="tags">{chips_top}</div>
    <h1>{esc(page['title'])}</h1>
    {f'<p class="project-desc">{esc(desc)}</p>' if desc else ''}
    <dl class="facts">{facts_html}</dl>
  </header>
  <div class="project-body wrap">
{body}
  </div>
  {pager}
</article>
""" + foot(p)
    write(ROOT / proj["slug"] / "index.html", html_out)

# ---------- contact ----------
links = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(n)} {ARROW}</a></li>' for n, u in LINKS)
contact = head(f"Contact — {NAME}", p, f"Get in touch with {NAME}.", dark=True) + f"""
<section class="contact wrap">
  <p class="label lime">Contact</p>
  <h1>Got a crowd to design for? Let's talk.</h1>
  <a class="footer-mail" href="mailto:{EMAIL}">{EMAIL} {ARROW}</a>
  <ul class="contact-links">{links}</ul>
</section>
""" + foot(p, cta=False)
write(ROOT / "contact" / "index.html", contact)

# ---------- redirects for old gallery URLs ----------
for slug, anchor in SECTION_IDS.items():
    write(ROOT / slug / "index.html",
          f'<!DOCTYPE html><meta charset="utf-8"><title>{NAME}</title>'
          f'<meta http-equiv="refresh" content="0; url=../#{anchor}">'
          f'<link rel="canonical" href="../#{anchor}"><a href="../#{anchor}">Continue</a>')

print("built", len(order) + 4, "pages")
