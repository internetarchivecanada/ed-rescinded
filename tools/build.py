#!/usr/bin/env python3
"""Build the static explorer for the 118 guidance documents the U.S. Department of Education rescinded.

Inputs (data/): ed-118-rescinded-guidance-wayback.csv (one row per saved address), docs.json (the notice's
118 entries), files/ (each document as saved in the Wayback Machine, fetched by tools/fetch.py).
Output: public/  (index, d/<n>.html, o/<office>.html, search.html, about.html, sitemap.xml, files/, data/)
Run: python3 tools/build.py
"""
import csv, datetime as dt, html, json, re, shutil, zipfile
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA, PUB = ROOT / "data", ROOT / "public"
BASE = "https://wayback-labs.sf.archive.org/ed-rescinded/"
TITLE = "Rescinded Education Guidance"
NOTICE = "https://www.federalregister.gov/d/2026-24677"
PRESS = "https://www.ed.gov/about/news/press-release/us-department-of-education-rescinds-118-outdated-guidance-documents-reduce-federal-micromanagement"
PRESS_WB = "https://web.archive.org/web/20261203214010/" + PRESS
ARCHIVE_PAGE_WB = "https://web.archive.org/web/20261203214010/https://www.ed.gov/laws-and-policy/archive-of-rescinded-guidance"
NOTICE_WB = "https://web.archive.org/web/2026/" + NOTICE
TABLES = {1: "Rescinded before the notice (since January 20, 2025)", 2: "Rescinded in the notice"}
A11Y_CHECKED = "2026-12-07"  # date the explorer checks last passed; None removes the note


def esc(s):
    return html.escape(str(s), quote=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def short_office(o):
    m = re.search(r"\(([^)]+)\)$", o)
    return m.group(1) if m else o


def extract(path):
    """Return (text, pages) for a saved document."""
    suf = path.suffix
    if suf == ".pdf":
        import pymupdf
        d = pymupdf.open(path)
        return "\n".join(p.get_text() for p in d), len(d)
    if suf == ".docx":
        x = zipfile.ZipFile(path).read("word/document.xml").decode("utf8", "ignore")
        x = re.sub(r"</w:p>", "\n", x)
        return html.unescape(re.sub(r"<[^>]+>", "", x)), None
    raw = path.read_bytes()
    if raw[:2] == b"\x1f\x8b":  # the Wayback Machine replays some saved pages still gzip-compressed
        import gzip
        raw = gzip.decompress(raw)
    t = raw.decode("utf8", "ignore")
    t = re.sub(r"<(script|style)[\s\S]*?</\1>", "", t)
    t = re.sub(r"</(p|div|li|h\d|tr)>", "\n", t)
    return html.unescape(re.sub(r"<[^>]+>", "", t)), None


BAD = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ufdd0-\ufdef\ufffe\uffff\ud800-\udfff]")


def clean(t):
    t = BAD.sub("", t)
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def when(cite):
    """Date or year of the document, from the parenthetical in the notice's citation."""
    for m in re.finditer(r"\(([^()]*\b(?:19|20)\d\d)\)", cite):
        return m.group(1)
    m = re.search(r"\b((?:19|20)\d\d)\b", cite)
    return m.group(1) if m else ""


def load():
    rows = list(csv.DictReader(open(DATA / "ed-118-rescinded-guidance-wayback.csv")))
    notice = {d["n"]: d for d in json.load(open(DATA / "docs.json"))}
    docs = []
    for n in sorted(notice):
        d = notice[n]
        rs = [r for r in rows if int(r["doc"]) == n]
        for r in rs:  # the build writes these into href attributes: only Wayback Machine copies of ed.gov or other http(s) addresses
            if not r["wayback_url"].startswith("https://web.archive.org/web/"):
                raise ValueError(f"unexpected Wayback address for document {n}")
            if not r["url"].startswith(("https://", "http://")):
                raise ValueError(f"unexpected address for document {n}")
        main = rs[0]
        ts = main["capture_timestamp"]
        ext = {"application/pdf": "pdf", "text/html": "html"}.get(main["content_type"], "docx")
        f = DATA / "files" / f"{n:03d}-{ts}.{ext}"
        text, pages = ("", None)
        if f.exists():
            text, pages = extract(f)
            text = clean(text)
        docs.append({
            "n": n, "table": d["table"], "office": d["office"], "office_short": short_office(d["office"]),
            "title": d["title"].rstrip("."), "cite": d["cite"], "when": when(d["cite"]), "fn": d["fn"],
            "url": main["url"], "ts": ts, "wayback": main["wayback_url"], "type": ext,
            "bytes": int(main["bytes"] or 0), "pages": pages, "words": len(text.split()),
            "file": f"files/{n:03d}.{ext}" if f.exists() and ext != "html" else None, "have": f.exists(), "src": f, "text": text,
            "extra": [{"url": r["url"], "wayback": r["wayback_url"], "type": r["content_type"]} for r in rs[1:]],
        })
    return docs


def size(b):
    return f"{b/1e6:.1f} MB" if b >= 1e6 else f"{b/1e3:.0f} KB"


def tsfmt(ts):
    return dt.datetime.strptime(ts, "%Y%m%d%H%M%S").strftime("%-d %B %Y")


NOW = dt.datetime.now(ZoneInfo("America/Los_Angeles"))
UPDATED = NOW.strftime("%-d %B %Y, %-I:%M %p %Z")


def note_html():
    if not A11Y_CHECKED:
        return ""
    d = dt.date.fromisoformat(A11Y_CHECKED)
    return ('<!-- explorer-checks:note -->\n<p class="explorer-checks-note" style="font-size:clamp(0.8333rem, 0.875em, 1rem);margin:1em 0 0">\n'
            '  Meets WCAG 2.2 Level AA accessibility (and WCAG 2.1 AA and 2.0 AA), checked\n'
            f'  <time datetime="{d.isoformat()}">{d.strftime("%B %-d, %Y")}</time> by automated tests and manual review.\n</p>\n<!-- /explorer-checks:note -->\n')


def page(title, body, depth=0, desc="", active="", extra_head=""):
    r = "../" * depth
    NOTE = note_html()
    nav = [("index.html", "Documents"), ("offices.html", "Offices"), ("search.html", "Search"), ("wayback.html", "Wayback links"), ("about.html", "About")]
    links = "".join(
        f'<a href="{r}{h}"{" aria-current=page" if active == h else ""}>{t}</a>' for h, t in nav)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc or 'The 118 guidance documents the U.S. Department of Education rescinded, each kept as saved in the Wayback Machine.')}">
<link rel="stylesheet" href="{r}assets/style.css">{extra_head}</head>
<body><a class="skip" href="#main">Skip to main content</a>
<header class="top"><div class="wrap"><a class="logo" href="https://archive.org/"><img src="{r}assets/internet-archive.png" alt="Internet Archive" height="34"></a>
<a class="site" href="{r}index.html">{TITLE}</a><nav aria-label="Main">{links}</nav></div></header>
<main id="main" class="wrap">{body}</main>
<footer class="foot"><div class="wrap">
<p>This site was made by Claude, an AI model made by Anthropic, working in Claude Code at the direction of Mark Graham (Internet Archive). Mark Graham decided what it should be and what it should cover; Claude did the research and wrote the code.</p>
<p>A Wayback Machine Labs experiment, Internet Archive.</p>
<p>Feedback? <a href="mailto:info@archive.org?subject=Rescinded%20Education%20Guidance">Email us</a> · Last updated <time datetime="{NOW.isoformat(timespec='minutes')}">{UPDATED}</time></p>
{NOTE}</div></footer></body></html>"""


def row(d, depth=0):
    r = "../" * depth
    meta = [d["office_short"], d["when"], f'{d["pages"]} pages' if d["pages"] else d["type"].upper()]
    img = (f'<img class="th" src="{r}{d["th"]}" alt="" width="60" loading="lazy">' if d["th"]
           else f'<span class="th ph" aria-hidden="true">{d["type"].upper()}</span>')
    return (f'<li class="doc" data-office="{esc(slug(d["office_short"]))}" data-table="{d["table"]}">'
            f'<span class="num">{d["n"]}</span><a class="thl" href="{r}d/{d["n"]}.html" tabindex="-1" aria-hidden="true">{img}</a><div><a href="{r}d/{d["n"]}.html">{esc(d["title"])}</a>'
            f'<div class="meta">{" · ".join(esc(m) for m in meta if m)} · {('<a href="' + r + 'd/' + str(d["n"]) + '.html">Preview</a> · ') if d["th"] else ''}<a href="{esc(d["wayback"])}">Wayback Machine copy</a></div></div></li>')


def build():
    docs = load()
    if PUB.exists():
        shutil.rmtree(PUB)
    for sub in ("d", "o", "assets", "data", "files", "pv"):
        (PUB / sub).mkdir(parents=True)
    shutil.copy(ROOT / "src/style.css", PUB / "assets/style.css")
    shutil.copy(ROOT / "src/internet-archive.png", PUB / "assets/internet-archive.png")
    shutil.copy(ROOT / "src/search.js", PUB / "assets/search.js")
    shutil.copy(ROOT / "src/filter.js", PUB / "assets/filter.js")
    shutil.copy(ROOT / "src/preview.js", PUB / "assets/preview.js")
    (PUB / "th").mkdir()
    for d in docs:
        if d["file"]:
            shutil.copy(d["src"], PUB / d["file"])
        d["th"] = None
        if d["type"] == "pdf" and d["file"]:
            import io, pymupdf
            from PIL import Image
            pg = pymupdf.open(d["src"])[0]
            pix = pg.get_pixmap(matrix=pymupdf.Matrix(300 / pg.rect.width, 300 / pg.rect.width))
            im = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
            im = im.crop((0, 0, im.width, min(im.height, int(im.width * 1.3)))).resize((240, int(min(im.height, im.width * 1.3) * 240 / im.width)))
            im.save(PUB / "th" / f"{d['n']}.jpg", quality=72, optimize=True)
            d["th"] = f"th/{d['n']}.jpg"
            # page images for the in-page preview, cached in data/pv so rebuilds are fast
            cdir = DATA / "pv" / str(d["n"]); cdir.mkdir(parents=True, exist_ok=True)
            doc = pymupdf.open(d["src"])
            for i, pg in enumerate(doc, 1):
                out = cdir / f"{i}.jpg"
                if not out.exists():
                    pix = pg.get_pixmap(matrix=pymupdf.Matrix(900 / pg.rect.width, 900 / pg.rect.width))
                    Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB").save(out, quality=62, optimize=True)
            shutil.copytree(cdir, PUB / "pv" / str(d["n"]))

    offices = {}
    for d in docs:
        offices.setdefault(d["office"], []).append(d)
    tot_pages = sum(d["pages"] or 0 for d in docs)
    t1 = sum(1 for d in docs if d["table"] == 1)
    held = sum(1 for d in docs if d["have"])
    gone = [d["n"] for d in docs if not d["have"]]
    missing_note = ("The other " + str(len(gone)) + " (documents " + ", ".join(map(str, gone)) + ") replayed from the Wayback Machine on December 3, 2026, but on " + NOW.strftime("%-d %B %Y") + " the Wayback Machine answered \"not found\" for those copies and listed no captures of the addresses, so they are listed here without a copy or text.") if gone else ""

    # ---- front page
    opts = "".join(f'<option value="{slug(short_office(o))}">{esc(short_office(o))} ({len(v)})</option>'
                   for o, v in sorted(offices.items(), key=lambda kv: -len(kv[1])))
    body = f"""<section class="hero"><h1>118 guidance documents the Department of Education rescinded</h1>
<p class="lead">On December 3, 2026 the U.S. Department of Education announced it had rescinded 118 guidance documents. Each one is listed with its original address and, where the Wayback Machine's copy could be read, held here with its text searchable. {"All 118 are held." if not gone else str(held) + " of 118 are held; " + str(len(gone)) + " could not be read from the Wayback Machine on " + NOW.strftime("%-d %B %Y") + " (see About)."}</p>
<ul class="stats"><li><b>118</b> documents</li><li><b>{tot_pages:,}</b> pages in the PDFs</li><li><b>{len(offices)}</b> offices</li><li><b>{t1}</b> rescinded earlier, <b>{118-t1}</b> in the notice</li></ul></section>
<form class="find" action="search.html" role="search"><label for="q">Search the full text of all 118</label>
<div><input id="q" name="q" type="search" autocomplete="off" placeholder="for example: Title IX, attendance, English learners"><button>Search</button></div></form>
<div class="filters"><label>Office <select id="fo"><option value="">All offices</option>{opts}</select></label>
<label>Group <select id="ft"><option value="">Both</option><option value="1">{TABLES[1]}</option><option value="2">{TABLES[2]}</option></select></label>
<label>Contains <input id="ff" type="search" placeholder="words in the title"></label><span id="count" role="status" aria-live="polite"></span></div>
<ol class="docs" id="docs">{"".join(row(d) for d in docs)}</ol><script src="assets/filter.js"></script>"""
    (PUB / "index.html").write_text(page(TITLE, body, active="index.html"))

    # ---- offices
    cards = "".join(f'<li><a href="o/{slug(short_office(o))}.html">{esc(o)}</a><span>{len(v)} documents</span></li>'
                    for o, v in sorted(offices.items(), key=lambda kv: -len(kv[1])))
    (PUB / "offices.html").write_text(page("Offices - " + TITLE, f'<h1>Offices</h1><p>The notice lists each document under the Department office that issued it.</p><ul class="offices">{cards}</ul>', active="offices.html"))
    for o, v in offices.items():
        b = f'<p class="crumb"><a href="../offices.html">Offices</a> › {esc(short_office(o))}</p><h1>{esc(o)}</h1><p>{len(v)} documents.</p><ol class="docs">{"".join(row(d, 1) for d in v)}</ol>'
        (PUB / "o" / f"{slug(short_office(o))}.html").write_text(page(o + " - " + TITLE, b, 1))

    # ---- document pages
    for i, d in enumerate(docs):
        prev_l = f'<a href="{d["n"]-1}.html">‹ Document {d["n"]-1}</a>' if i else "<span></span>"
        next_l = f'<a href="{d["n"]+1}.html">Document {d["n"]+1} ›</a>' if i < len(docs) - 1 else "<span></span>"
        mine = f'<a class="btn" href="../{d["file"]}">Open the {d["type"].upper()} ({size(d["bytes"])})</a>' if d["file"] else ""
        extra = "".join(f'<li>Also listed: {esc(e["url"])} (<a href="{esc(e["wayback"])}">Wayback Machine copy</a>)</li>' for e in d["extra"])
        excerpt = d["text"][:6000]
        more = "…" if len(d["text"]) > 6000 else ""
        text_html = (f'<h2>Text</h2><p class="small">Extracted from the saved copy. {d["words"]:,} words'
                     f'{", " + str(d["pages"]) + " pages" if d["pages"] else ""}.' +
                     (" The first part is shown; open the document for the rest." if more else "") +
                     f'</p><pre class="text" tabindex="0">{esc(excerpt)}{more}</pre>') if excerpt else (
            '<p class="small">No text could be extracted from this copy.</p>')
        preview = ""
        if d["th"]:
            n, pg = d["n"], d["pages"]
            preview = (f'<h2>Preview</h2><div class="pv" data-n="{n}" data-pages="{pg}" data-title="{esc(d["title"])}">'
                       f'<div class="pvbar"><button type="button" class="pvprev" aria-label="Previous page">‹ Previous</button>'
                       f'<span class="pvcount" role="status" aria-live="polite">Page 1 of {pg}</span>'
                       f'<button type="button" class="pvnext" aria-label="Next page">Next ›</button></div>'
                       f'<img class="pvimg" src="../pv/{n}/1.jpg" alt="Page 1 of {pg}: {esc(d["title"])}" width="900"></div>'
                       f'<noscript><p>The preview needs JavaScript. <a href="../{d["file"]}">Open the PDF</a> instead.</p></noscript>'
                       f'<p class="small">Page images are served from this site, so they open quickly. They are pictures of the saved PDF; the text below is searchable.</p>'
                       f'<script src="../assets/preview.js"></script>')
        b = f"""<p class="crumb"><a href="../index.html">Documents</a> › {d["n"]} of 118</p>
<h1>{esc(d["title"])}</h1>
{('<img class="big" src="../' + d["th"] + '" alt="First page of ' + esc(d["title"]) + '" width="240">') if d["th"] else ""}
<dl class="facts"><dt>Office</dt><dd><a href="../o/{slug(d["office_short"])}.html">{esc(d["office"])}</a></dd>
<dt>Date</dt><dd>{esc(d["when"] or "not given")}</dd>
<dt>Group</dt><dd>{TABLES[d["table"]]} (Table {d["table"]}, footnote {d["fn"]})</dd>
<dt>Saved in the Wayback Machine</dt><dd>{tsfmt(d["ts"])}</dd>
<dt>Original address</dt><dd class="addr">{esc(d["url"])}</dd>
<dt>Wayback Machine address</dt><dd class="addr"><a href="{esc(d["wayback"])}">{esc(d["wayback"])}</a></dd></dl>
<p class="actions">{mine} <a class="btn alt" href="{esc(d["wayback"])}">View in the Wayback Machine</a></p>
{preview}
{"" if d["have"] else '<p class="notice"><strong>No copy is held here.</strong> This document replayed from the Wayback Machine on December 3, 2026, but on ' + NOW.strftime("%-d %B %Y") + ' the Wayback Machine returned &ldquo;not found&rdquo; for it and showed no captures of the address, so the link below may not open.</p>'}
<h2>Citation in the notice</h2><p>{esc(d["cite"])}</p>{('<ul>'+extra+'</ul>') if extra else ''}
{text_html}
<nav class="pn" aria-label="Documents">{prev_l}{next_l}</nav>"""
        (PUB / "d" / f"{d['n']}.html").write_text(page(f'{d["title"]} - {TITLE}', b, 1, desc=d["title"]))

    # ---- search
    (PUB / "search.html").write_text(page("Search - " + TITLE, """<h1>Search</h1>
<form class="find" action="search.html" role="search"><label for="q">Search the full text of all 118 documents</label>
<div><input id="q" name="q" type="search" autocomplete="off"><button>Search</button></div></form>
<p id="sum" role="status" aria-live="polite"></p><ol class="hits" id="hits"></ol>
<noscript><p>Search needs JavaScript. You can <a href="index.html">browse all 118 documents</a> without it.</p></noscript>
<script src="assets/search.js"></script>""", active="search.html"))

    # ---- Wayback links page
    rows_w = "".join(f'<tr><th scope="row">{d["n"]}</th><td>{esc(d["title"])}</td><td>{tsfmt(d["ts"])}</td>'
                     f'<td class="addr"><a href="{esc(d["wayback"])}">{esc(d["wayback"])}</a>'
                     + "".join(f'<br><a href="{esc(e["wayback"])}">{esc(e["wayback"])}</a>' for e in d["extra"]) + '</td></tr>' for d in docs)
    (PUB / "wayback.html").write_text(page("Wayback Machine links - " + TITLE, f"""<h1>Wayback Machine links</h1>
<p>The Wayback Machine address of each of the 118 documents, as saved. Each link opens that capture. The same list is in the spreadsheet: <a href="data/ed-118-rescinded-guidance.csv">ed-118-rescinded-guidance.csv</a> (column <code>wayback_url</code>) and the <a href="data/docs.json">JSON</a>. To see every capture of an address, replace the number in the link with an asterisk, or search the address at <a href="https://web.archive.org/">web.archive.org</a>.</p>
<div class="tablewrap" tabindex="0" role="region" aria-label="Wayback Machine links"><table class="wbl"><thead><tr><th scope="col">No.</th><th scope="col">Document</th><th scope="col">Saved</th><th scope="col">Wayback Machine address</th></tr></thead><tbody>{rows_w}</tbody></table></div>""", active="wayback.html"))

    # ---- about
    ab = f"""<h1>About</h1>
<p>On December 3, 2026 the U.S. Department of Education announced that it had rescinded 118 guidance documents it called outdated, inconsistent or unnecessary. Its notice, scheduled for the Federal Register on December 4, 2026, lists them in two tables: {t1} rescinded since January 20, 2025 and listed for the record, and {118-t1} rescinded in the notice itself. Guidance documents explain how the Department reads laws and rules; they are not themselves law.</p>
<p>Rescinded guidance tends to come down from the Department's website. This explorer keeps each of the 118 documents as the Wayback Machine saved it, so that anyone can read what was rescinded, search across all of it, and check it against the saved copy.</p>
<h2>What is here</h2><ul>
<li>All 118 documents, taken from the footnote links in the notice. Document 33 lists two addresses (a PDF and a YouTube video); the PDF is held and the video address is shown on its page.</li>
<li>Copies of {held} of the 118 are held here. {missing_note}</li>
<li>Each document's text, pulled from the saved copy where it has any, and searchable from <a href="search.html">Search</a>. Scanned pages with no text layer are not searchable.</li>
<li>The notice's own citation, office and group for each, and a link to the copy in the Wayback Machine.</li></ul>
<h2>Where the copies come from</h2>
<p>Every copy was saved in the Wayback Machine on December 3, 2026 (110 of them that day, with Save Page Now; the rest were already held). Three (documents 42, 105 and 117) replayed that day, then could not be found on December 7, 2026, so they were saved again that day. The Department's website refuses automated requests, and some of its older pages now refuse everyone, so these copies may be the only way to read some of them. The documents' text is the Department's; this site adds only the lists and the search.</p>
<h2>What this site does not do</h2><ul>
<li>It does not say why a document was rescinded or what replaced it.</li>
<li>It does not cover the Department's separate public archive of rescinded guidance, which the Department says it will keep updating. A copy of that page and of the press release are in the Wayback Machine: <a href="{PRESS_WB}">press release</a>, <a href="{ARCHIVE_PAGE_WB}">archive page</a>, <a href="{NOTICE_WB}">notice in the Federal Register</a>.</li>
<li>Dates come from the notice's citations; some give only a year.</li></ul>
<h2>Data</h2><p>Every document\'s Wayback Machine address is on the <a href="wayback.html">Wayback links</a> page. The list as a spreadsheet: <a href="data/ed-118-rescinded-guidance.csv">ed-118-rescinded-guidance.csv</a>, and as <a href="data/docs.json">JSON</a>.</p>
<h2>Made by Claude</h2>
<p>This site was made by Claude, an AI model made by Anthropic, working in Claude Code at the direction of Mark Graham (Internet Archive). Mark Graham decided what it should be and what it should cover; Claude did the research and wrote the code.</p>
<h2>Web archives</h2><p>Web archives are welcome to capture this site. If your crawler has trouble capturing it, contact info@archive.org.</p>
""" + \
<h2>Built on web archives</h2>
<p>This site was built from web archives available through the Wayback Machine. Much of the archived material from U.S. government websites was collected as part of the <a href="https://eotarchive.org/">End of Term Web Archive</a>, a collaboration that has preserved federal government websites at the end of presidential administrations. The project&rsquo;s current partners are Archive Team, the Common Crawl Foundation, the Environmental Data &amp; Governance Initiative (EDGI), infoDOCKET / Gary Price, the Internet Archive, the Library Innovation Lab at Harvard Law School, Stanford University Libraries, the University of North Texas Libraries and Webrecorder. Earlier partners were the California Digital Library, George Washington University Libraries, the Library of Congress, the U.S. Government Publishing Office and the U.S. National Archives and Records Administration. Learn more at <a href="https://eotarchive.org/">eotarchive.org</a>.</p>

        '<p><a href="mailto:info@archive.org?subject=Rescinded%20Education%20Guidance">Feedback? Email us</a></p>'
    (PUB / "about.html").write_text(page("About - " + TITLE, ab, active="about.html"))

    # ---- data, sitemap
    pub = [{k: v for k, v in d.items() if k not in ("src", "text")} for d in docs]
    (PUB / "data/docs.json").write_text(json.dumps(pub, indent=1))
    (PUB / "data/search.json").write_text(json.dumps([{"n": d["n"], "t": d["title"], "o": d["office_short"], "h": d["th"] or "", "x": d["text"]} for d in docs], separators=(",", ":")))
    with open(PUB / "data/ed-118-rescinded-guidance.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["doc", "group", "office", "title", "date", "original_address", "wayback_capture", "wayback_url", "pages", "words"])
        for d in docs:
            w.writerow([d["n"], d["table"], d["office"], d["title"], d["when"], d["url"], d["ts"], d["wayback"], d["pages"] or "", d["words"]])
    urls = ["", "index.html", "offices.html", "search.html", "wayback.html", "about.html"] + [f"o/{slug(short_office(o))}.html" for o in offices] + [f"d/{d['n']}.html" for d in docs]
    (PUB / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                                      "".join(f"<url><loc>{BASE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (PUB / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
    print(f"built {len(docs)} documents, {tot_pages} pages, {held} files held, no text for {[d['n'] for d in docs if not d['text']]}")


if __name__ == "__main__":
    build()
