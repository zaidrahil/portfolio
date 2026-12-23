"""Build Zaid's personal portfolio with Python 3."""
from datetime import date
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
data = json.loads((ROOT / "content/portfolio.json").read_text(encoding="utf-8"))
name = escape(data["name"])
projects = data["projects"]
journal = sorted(data["journal"], key=lambda entry: entry["date"], reverse=True)
entries_by_slug = {entry["slug"]: entry for entry in journal}


def body_text(paragraphs):
    return "".join(f"<p>{escape(p)}</p>" for p in paragraphs)


def url(section, item):
    slug = item["slug"]
    if not slug.isascii() or not slug.replace("-", "").isalnum():
        raise ValueError(f"Invalid slug {slug!r}")
    return f"{section}-{slug}.html"


def page(filename, title, content, section):
    nav_items = [("Work", "index.html#work"), ("Journal", "journal.html"), ("About", "about.html")]
    if any(project.get("group") == "Learning" for project in projects):
        nav_items.insert(1, ("Learning", "index.html#learning"))
    if any(project.get("group") == "Projects" for project in projects):
        nav_items.insert(2, ("Projects", "index.html#projects"))
    nav = "".join(
        f'<a href="{href}"' + (' aria-current="location"' if label == section else '') + f'>{label}</a>'
        for label, href in nav_items
    )
    layout_class = "home" if filename == "index.html" else "inside"
    if section == "Journal":
        layout_class += " journal-page"
    # Keep the earlier preview URLs as complete, locally navigable copies.
    for folder in ("", "paper", "studio", "nocturne", "crimson"):
        output = SITE / folder
        output.mkdir(exist_ok=True)
        root = "../" if folder else ""
        markup = content.replace('src="assets/', f'src="{root}assets/').replace('href="assets/', f'href="{root}assets/')
        (output / filename).write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} — {escape(title)}</title><link rel="stylesheet" href="{root}assets/fonts.css"><link rel="stylesheet" href="{root}style.css"><script defer src="{root}site.js"></script></head>
<body class="{layout_class}"><a class="skip" href="#main">Skip to content</a>
<div class="layout"><header class="mast"><a class="brand" href="index.html">{name}</a><details class="menu"><summary><span class="sr-only">Navigation</span><span class="plus" aria-hidden="true"></span></summary><nav aria-label="Primary">{nav}</nav></details></header>
<div class="pages"><main id="main">{markup}</main><footer><span>{name}</span><a href="#main">Back to top</a></footer></div></div></body></html>""", encoding="utf-8")


def project_link(project):
    label = escape(project.get("project_link", project["title"]))
    return f'<a href="{url("project", project)}">{label}</a>'


def design_figure(project, featured=False):
    artifacts = project.get("artifacts", [])
    if artifacts:
        slides = []
        group = f'draft-{project["slug"]}'
        for number, artifact in enumerate(artifacts):
            key = f'{group}-{number}'
            checked = ' checked' if number == 0 else ''
            crop = ' early' if artifact.get("crop") == "early" else ''
            slides.append(f"""<input type="radio" name="{group}" id="{key}"{checked}>
            <label for="{key}">{escape(artifact["label"])}</label>
            <div class="sheet{crop}"><img src="assets/{escape(artifact["image"])}" alt="{escape(artifact["alt"])}"></div>""")
        evidence = '<fieldset class="proof"><legend class="sr-only">Compare website drafts</legend>' + "".join(slides) + '</fieldset>'
    elif project.get("image"):
        evidence = f'<img class="single" src="assets/{escape(project["image"])}" alt="{escape(project.get("image_alt",""))}">'
    else:
        notes = project.get("paragraphs") or [project.get("summary", "")]
        evidence = f'<blockquote>{escape(notes[0])}</blockquote>'
    caption = escape(project.get("caption", project.get("summary", "")))
    notes = ""
    if featured and len(artifacts) == 2:
        first = escape(artifacts[0]["label"])
        second = escape(artifacts[1]["label"])
        notes = f"""<div class="draft-notes">
        <div class="draft-note" data-draft-note="first"><span class="label">First draft</span><strong>{first}</strong>
        <p>{escape(project.get("first_draft_note", ""))}</p></div>
        <div class="draft-note" data-draft-note="decision"><span class="label">The decision</span><strong>{escape(project.get("decision_heading", ""))}</strong>
        <p>{escape(project.get("decision_note", ""))}</p></div>
        <div class="draft-note" data-draft-note="revision"><span class="label">Name revision</span><strong>{second}</strong>
        <p>{escape(project.get("revision_note", ""))}</p></div>
        </div>"""
    return (f'<figure class="annotated">{evidence}<figcaption>'
            f'<div class="project-note"><span class="label">Project note</span>{caption}</div>{notes}</figcaption></figure>')


def journal_pair(entry):
    return f"""<section class="pair"><p class="label">Related journal entry</p><div class="annotated" data-reveal>
    <div><h2><a href="{url("entry", entry)}">{escape(entry["title"])}</a></h2>
    <blockquote>“{escape(entry["paragraphs"][0])}”</blockquote></div>
    <aside class="note"><time datetime="{entry["date"]}">{date.fromisoformat(entry["date"]):%d %B %Y}</time>
    <a href="{url("entry", entry)}">Read my journal entry</a></aside></div></section>"""


def repository_figure(project, include_entry=False):
    artwork = project["artifact"]
    repository_date = ""
    if project.get("repository_created"):
        day = date.fromisoformat(project["repository_created"])
        repository_date = f'<p class="repository-date">Repository created <time datetime="{day}">{day:%d %B %Y}</time></p>'
    journal_entry = ""
    if include_entry:
        entry = entries_by_slug[project["related_entry"]]
        journal_entry = f'<a href="{url("entry", entry)}">Read the journal entry</a>'
    demo_link = ""
    if project.get("demo"):
        demo_link = f'<a href="{escape(project["demo"])}">Open Sahayog</a>'
    return f"""<figure class="annotated repo-feature">
    <a class="repo-visual" href="assets/{escape(artwork["image"])}">
    <img src="assets/{escape(artwork["image"])}" width="{artwork["width"]}" height="{artwork["height"]}" alt="{escape(artwork["alt"])}">
    <span>View full image</span></a>
    <figcaption>{repository_date}<p>{escape(project["summary"])}</p><p class="visual-caption">{escape(artwork["caption"])}</p>
    <div class="visual-links">{demo_link}{journal_entry}</div></figcaption></figure>"""


def collection(group):
    items = [item for item in projects if item.get("group") == group]
    if not items:
        return ""
    chapters = []
    for item in items:
        chapters.append(f"""<article class="collection-chapter"><div class="section-head" data-reveal>
        <h3><a href="{url("project", item)}">{escape(item["title"])}</a></h3>
        <a href="{escape(item["repository"])}">View repository</a></div>
        {repository_figure(item, include_entry=True)}</article>""")
    return f'<section class="collection" id="{group.lower()}"><h2 data-reveal>{group}</h2>{"".join(chapters)}</section>'


given_name, _, surname = name.partition(" ")
quote_start, quote_join, quote_end = data["intro"].partition(" so ")
if quote_join:
    quote = f'<span>“{escape(quote_start)}</span> <span>{escape((quote_join + quote_end).strip())}”</span>'
else:
    quote = f'<span>“{escape(quote_start)}”</span>'
home = f"""<section class="portrait-opening" aria-labelledby="identity">
<div class="opening-grid"><h1 id="identity"><span>{given_name}</span> <span>{surname}</span></h1>
<div class="portrait-frame"><img class="portrait" src="assets/luffy-avatar.webp" width="800" height="600" alt="Monkey D. Luffy holding the brim of his straw hat"></div>
</div><a class="continue" href="#quote"><span aria-hidden="true">↓</span><span class="sr-only">Read the quote</span></a></section>
<section class="quote" id="quote"><blockquote>{quote}</blockquote></section>"""
if projects:
    featured = projects[0]
    home += f"""<section id="work"><div class="work-stage"><div class="section-head"><div><p class="label">Selected work / {escape(featured["category"])}</p>
    <h2>{escape(featured["title"])}</h2></div>{project_link(featured)}</div>{design_figure(featured, featured=True)}</div></section>"""
    related = entries_by_slug.get(featured.get("related_entry"))
    if related:
        home += journal_pair(related)

else:
    home += '<section id="work"><h2>My work</h2><a href="journal.html">Read my journal</a></section>'
home += collection("Learning") + collection("Projects")
page("index.html", "Work", home, "Work")
page("about.html", "About", '<article class="about-page"><div class="about-copy"><p class="label">About</p><h1>About me</h1>'
     + body_text(data["about"]) + '<p><a href="journal.html">Read my journal</a></p></div><img class="about-photo" src="assets/luffy-avatar.webp" width="800" height="600" alt="Monkey D. Luffy holding the brim of his straw hat"></article>', "About")

rows = []
for entry in journal:
    day = date.fromisoformat(entry["date"])
    rows.append(f'<li data-reveal><time datetime="{day}">{day:%d %B %Y}</time><div><a href="{url("entry", entry)}">{escape(entry["title"])}</a>'
                f'<p>{escape(entry.get("summary", ""))}</p></div></li>')
page("journal.html", "Journal", '<section class="listing"><h1 data-reveal>My journal</h1><ul>' + "".join(rows) + '</ul></section>', "Journal")

for project in projects:
    if project.get("artifact"):
        content = (f'<article class="project-page"><p class="label">{escape(project["category"])}</p>'
                   f'<h1>{escape(project["title"])}</h1><a href="{escape(project["repository"])}">View repository</a>'
                   + repository_figure(project) + '</article>')
    else:
        content = (f'<article class="project-page"><p class="label">{escape(project["category"])}</p><h1>{escape(project["title"])}</h1>'
                   + body_text(project["paragraphs"][:1]) + design_figure(project) + body_text(project["paragraphs"][1:]) + '</article>')
    related = entries_by_slug.get(project.get("related_entry"))
    if related:
        content += journal_pair(related)
    page(url("project", project), project["title"], content, project.get("group", "Work"))

for entry in journal:
    day = date.fromisoformat(entry["date"])
    content = (f'<article class="reading journal-entry"><time datetime="{day}">{day:%d %B %Y}</time><h1>{escape(entry["title"])}</h1>'
               + body_text(entry["paragraphs"]) + '</article>')
    for project in projects:
        if project.get("related_entry") == entry["slug"]:
            label = "Related learning" if project.get("group") == "Learning" else "Related project"
            content += f'<aside class="return" data-reveal><span class="label">{label}</span><h2>{escape(project["title"])}</h2>{project_link(project)}</aside>'
    page(url("entry", entry), entry["title"], content, "Journal")
    for alias in entry.get("aliases", []):
        page(url("entry", {"slug": alias}), entry["title"], content, "Journal")


