"""Include every sitemap-listed company comparison in the searchable directory."""
from html import escape, unescape
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from xml.etree import ElementTree

BASE = "https://www.mybnbdesign.com"
DIRECTORY = "compare/companies/index.html"
RESULTS = '<div id="comparison-results" class="cards">'
CARD = re.compile(r'<article\s+data-comparison\b[^>]*>(.*?)</article>', re.DOTALL)
HREF = re.compile(r'''<a\b[^>]*\bhref=["']([^"']+)["']''')
H1 = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.IGNORECASE | re.DOTALL)
TOTAL = re.compile(r'(id="search-count"[^>]*>)\d[\d,]* comparisons')
COMPANY_PAIR = re.compile(r"/compare/(?:companies/[^/]+-vs-[^/]+/|mybnbdesign-vs-[^/]+\.html)")

def comparison_paths(sitemap):
    tree = ElementTree.parse(sitemap)
    return {
        urlsplit(loc.text).path
        for loc in tree.findall(".//{*}loc")
        if loc.text and loc.text.startswith(BASE + "/") and COMPANY_PAIR.fullmatch(urlsplit(loc.text).path)
    }

def comparison_label(root, route):
    file = root / route.lstrip("/")
    if route.endswith("/"):
        file /= "index.html"
    heading = H1.search(file.read_text())
    if not heading:
        raise ValueError(f"Missing comparison heading for {route}")
    label = " ".join(unescape(re.sub(r"<[^>]+>", " ", heading[1])).split())
    if not label:
        raise ValueError(f"Empty comparison heading for {route}")
    return label

def update_directory(root):
    path = root / DIRECTORY
    original = path.read_text()
    if original.count(RESULTS) != 1:
        raise ValueError("Expected a single company comparison results container")
    before, results = original.split(RESULTS, 1)
    cards = CARD.findall(results)
    listed = {
        urlsplit(unescape(href[1])).path
        for card in cards
        if (href := HREF.search(card))
    }
    missing = sorted(comparison_paths(root / "sitemap.xml") - listed)
    additions = [
        f'<article data-comparison><h3><a href="{escape(route, quote=True)}">'
        f'{escape(comparison_label(root, route))}</a></h3></article>'
        for route in missing
    ]
    count = len(cards) + len(additions)
    before, matches = TOTAL.subn(lambda match: match[1] + f"{count:,} comparisons", before)
    if matches != 1:
        raise ValueError("Expected one company comparison count")
    prefix = "\n" + "\n".join(additions) if additions else ""
    updated = before + RESULTS + prefix + results
    if updated != original:
        path.write_text(updated)
    print(f"Company comparison directory: {count:,} search cards, {len(additions)} added from sitemap")

if __name__ == "__main__":
    update_directory(Path(sys.argv[1]))
