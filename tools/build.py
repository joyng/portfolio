#!/usr/bin/env python3
"""Build the static portfolio from content/site.json.

    python3 tools/build.py

Writes index.html, one folder per project (e.g. crowdtasksg/index.html) and
redirect pages for the old /work and /visual-work addresses. All links are
relative, so the site works at username.github.io and at username.github.io/repo.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = json.loads((ROOT / "content" / "site.json").read_text())

NAME = "Joy Ng"
ROLE = "UX Designer"
EMAIL = "joyngxueqi@gmail.com"
LINKS = [
    ("LinkedIn", "https://www.linkedin.com/in/joy-ng"),
    ("LottieFiles", "https://lottiefiles.com/joyng"),
    ("Facebook", "https://www.facebook.com/joyngxueqi/"),
]
SECTION_IDS = {"work": "ux-work", "visual-work": "visual-work"}

esc = html.escape


def head(title, prefix, description=""):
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
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600&family=Inter:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{prefix}css/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <a class="wordmark" href="{prefix or './'}">{NAME}</a>
  <nav class="topnav" aria-label="Main">
    <a href="{prefix or './'}#ux-work">UX work</a>
    <a href="{prefix or './'}#visual-work">Visual work</a>
    <a href="{prefix}contact/">Contact</a>
  </nav>
</header>
<main id="main">
"""


def foot(prefix):
    links = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(n)}</a></li>' for n, u in LINKS)
    return f"""</main>
<footer class="footer">
  <div class="footer-inner">
    <p class="footer-cta">Let's work together.</p>
    <a class="footer-mail" href="mailto:{EMAIL}">{EMAIL}</a>
    <ul class="footer-links">{links}</ul>
    <p class="footer-small">&copy; {NAME}</p>
  </div>
</footer>
<div class="lightbox" hidden><button class="lightbox-close" aria-label="Close">&times;</button><img alt=""></div>
<script src="{prefix}js/site.js" defer></script>
</body>
</html>
"""


def card(c, prefix):
    meta = " · ".join(x for x in [c.get("date")] if x)
    return f"""<a class="card" href="{prefix}{c['slug']}/">
  <div class="card-media"><img src="{prefix}{c['cover']}" alt="" loading="lazy" decoding="async"></div>
  <div class="card-body">
    <h3 class="card-title">{esc(c['title'])}</h3>
    {f'<p class="card-desc">{esc(c["description"])}</p>' if c.get('description') else ''}
    {f'<p class="card-meta">{esc(meta)}</p>' if meta else ''}
  </div>
</a>"""


def render_text(items):
    out = []
    for it in items:
        k = it["kind"]
        if k in ("ul", "ol"):
            lis = "".join(f"<li>{i}</li>" for i in it["items"])
            out.append(f"<{k}>{lis}</{k}>")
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
        return (f'<figure class="media"{style}><video src="{prefix}{b["src"]}" poster="{prefix}{b["poster"]}" '
                f'controls muted loop playsinline preload="metadata"{mw}></video>{figcaption(b)}</figure>')
    if t == "embed":
        mw = f"max-width:{b['maxw']}px;" if b.get("maxw") else ""
        return (f'<figure class="media embed" style="{mw}"><div class="ratio" style="padding-bottom:{b["ratio"]}%">'
                f'<iframe src="{esc(b["src"])}" title="{esc(title)}" loading="lazy" allowfullscreen></iframe></div>'
                f"{figcaption(b)}</figure>")
    if t == "form":
        return ""  # replaced by the contact page layout
    raise ValueError(t)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


# ---------- home ----------
p = ""
sections = []
for group in SITE["nav"]:
    covers = SITE["galleries"][group["slug"]]
    sid = SECTION_IDS.get(group["slug"], group["slug"])
    sections.append(f"""<section class="section" id="{sid}">
  <div class="section-head"><h2>{esc(group['title'])}</h2><span class="count">{len(covers)} projects</span></div>
  <div class="grid">{''.join(card(c, p) for c in covers)}</div>
</section>""")

home = head(f"{NAME} — {ROLE} Portfolio", p, f"{NAME}, {ROLE}. Selected UX and visual work.") + f"""
<section class="hero">
  <p class="eyebrow">{ROLE}</p>
  <h1>Hi, I'm {NAME.split()[0]}. <span class="wave" aria-hidden="true">٩(˘◡˘)۶</span></h1>
  <p class="hero-sub">This is my portfolio: product and service design for government, finance and research projects, plus some visual work.</p>
  <div class="hero-actions">
    <a class="btn" href="#ux-work">See my work</a>
    <a class="btn btn-ghost" href="contact/">Get in touch</a>
  </div>
</section>
{''.join(sections)}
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
    prev_p = order[idx - 1][1] if idx > 0 else None
    next_p = order[idx + 1][1] if idx < len(order) - 1 else None
    body = "\n".join(render_block(b, p, page["title"]) for b in page["blocks"])
    pager = '<nav class="pager" aria-label="More projects">'
    pager += (f'<a class="pager-prev" href="{p}{prev_p["slug"]}/"><span>Previous</span>{esc(prev_p["title"])}</a>'
              if prev_p else "<span></span>")
    pager += (f'<a class="pager-next" href="{p}{next_p["slug"]}/"><span>Next</span>{esc(next_p["title"])}</a>'
              if next_p else "<span></span>")
    pager += "</nav>"
    desc = page.get("description") or info.get("description") or ""
    html_out = head(f"{page['title']} — {NAME}", p, desc) + f"""
<article class="project">
  <header class="project-head">
    <a class="back" href="{p}#{sid}">&larr; {esc(group['title'])}</a>
    <h1>{esc(page['title'])}</h1>
    {f'<p class="project-desc">{esc(desc)}</p>' if desc else ''}
    {f'<p class="project-meta">{esc(info["date"])}</p>' if info.get('date') else ''}
  </header>
  <div class="project-body">
{body}
  </div>
  {pager}
</article>
""" + foot(p)
    write(ROOT / proj["slug"] / "index.html", html_out)

# ---------- contact ----------
links = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(n)} &rarr;</a></li>' for n, u in LINKS)
contact = head(f"Contact — {NAME}", p, f"Get in touch with {NAME}.") + f"""
<section class="contact">
  <p class="eyebrow">Contact</p>
  <h1>Say hello.</h1>
  <p class="hero-sub">The quickest way to reach me is by email. I'm also on LinkedIn.</p>
  <a class="btn" href="mailto:{EMAIL}">Email me</a>
  <ul class="contact-links">{links}</ul>
</section>
""" + foot(p)
write(ROOT / "contact" / "index.html", contact)

# ---------- redirects for old gallery URLs ----------
for slug, anchor in SECTION_IDS.items():
    write(ROOT / slug / "index.html",
          f'<!DOCTYPE html><meta charset="utf-8"><title>{NAME}</title>'
          f'<meta http-equiv="refresh" content="0; url=../#{anchor}">'
          f'<link rel="canonical" href="../#{anchor}"><a href="../#{anchor}">Continue</a>')

print("built", len(order) + 4, "pages")
