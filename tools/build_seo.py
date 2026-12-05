"""Structured data (JSON-LD) for every page that has none, so search engines read each page for what it is.

  python tools/build_seo.py          (tools/new_post.py runs it after each post)

Coil Herald posts (herald-YYYYMMDD-HHMM-*.html) become a BlogPosting (headline, description, picture, date from the file
name, author and publisher the Cult of Xal'Reth) with a BreadcrumbList Home > The Herald > the post; every other indexable
page a WebPage (name, description, picture) with a BreadcrumbList Home > the page. Each reads the page's own <title>,
description, canonical address and og:image. Pages that already carry JSON-LD and noindex pages are left alone. Only the
<head> changes: one <script type="application/ld+json"> before </head>.
"""
import datetime, glob, html, json, os, re
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://jcali0351.github.io/xal-reth/"
ORG = {"@type": "Organization", "name": "The Cult of Xal'Reth", "url": SITE, "logo": SITE + "img/xalreth-mark.png"}


def meta(h, attr, name):
    m = re.search(r'<meta %s="%s" content="([^"]*)"' % (attr, re.escape(name)), h)
    return html.unescape(m.group(1)) if m else ""


def build(f, h):
    title = html.unescape((re.search(r"<title>(.*?)</title>", h, re.S) or [0, ""])[1]).strip()
    name = re.sub(r"\s*[|·]\s*(The )?Cult of Xal'Reth\s*$", "", title)
    canon = (re.search(r'<link rel="canonical" href="([^"]+)"', h) or [0, SITE + f])[1]
    desc, img = meta(h, "name", "description"), meta(h, "property", "og:image")
    m = re.match(r"herald-(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})-", f)
    if m:
        y, mo, d, hh, mi = (int(x) for x in m.groups())   # new_post.py names posts in Chicago time
        when = datetime.datetime(y, mo, d, hh, mi, tzinfo=ZoneInfo("America/Chicago")).isoformat()
        page = {"@type": "BlogPosting", "@id": canon + "#post", "headline": name[:110], "name": name, "url": canon, "mainEntityOfPage": canon,
                "datePublished": when, "dateModified": when, "author": ORG, "publisher": ORG, "inLanguage": "en"}
        crumbs = [("The Cult of Xal'Reth", SITE), ("The Coil Herald", SITE + "herald.html"), (name, canon)]
    else:
        page = {"@type": "WebPage", "@id": canon + "#page", "name": name, "url": canon, "inLanguage": "en",
                "isPartOf": {"@type": "WebSite", "name": "The Cult of Xal'Reth", "url": SITE}}
        crumbs = [("The Cult of Xal'Reth", SITE), (name, canon)]
    if desc: page["description"] = desc
    if img: page["image"] = img
    bl = {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}
    return {"@context": "https://schema.org", "@graph": [page, bl]}


def main():
    n = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
        f = os.path.basename(path)
        h = open(path, encoding="utf-8").read()
        if "application/ld+json" in h or "</head>" not in h or re.search(r'<meta name="robots" content="[^"]*noindex', h): continue
        tag = '<script type="application/ld+json">' + json.dumps(build(f, h), ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
        h = h.replace("</head>", tag + "</head>", 1)
        open(path, "w", encoding="utf-8", newline="").write(h); n += 1
    print("structured data added to", n, "pages")


if __name__ == "__main__":
    main()
