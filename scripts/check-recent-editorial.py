"""Guard contextual reader journeys after all release-time content transforms.

This test checks the generated HTML, not editorial input files. It does not
test Google indexing, browser rendering or the submission of any lead form.
"""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import json
import re
import sys

HOST = "https://www.mybnbdesign.com"
ROOT = Path(sys.argv[1])
def clean(s):
    return " ".join(s.split())

class Page(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.main = 0
        self.main_count = 0
        self.main_ids = []
        self.main_text = []
        self.links = []
        self.ids = []
        self.canon = []
        self.robots = []
        self.in_script = False
        self.in_style = False
        self.first_link = None
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "main":
            self.main += 1
            self.main_count += 1
            self.main_ids.append((a.get("id"), a.get("tabindex")))
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "a" and a.get("href"):
            if self.first_link is None:
                self.first_link = a["href"]
            if self.main and not self.in_script and not self.in_style:
                self.links.append(a["href"])
        if tag == "link" and a.get("rel") == "canonical":
            self.canon.append(a.get("href"))
        if tag == "meta" and a.get("name") == "robots":
            self.robots.append(a.get("content", ""))
        if tag == "script":
            self.in_script = True
        if tag == "style":
            self.in_style = True

    def handle_endtag(self, tag):
        if tag == "main":
            self.main -= 1
        if tag == "script":
            self.in_script = False
        if tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.main and not self.in_script and not self.in_style:
            self.main_text.append(data)

def route_file(route):
    path = ROOT / unquote(route).lstrip("/")
    return path if route.endswith(".html") else path / "index.html"

def read(route):
    html = route_file(route).read_text(encoding="utf-8")
    p = Page(html)
    assert p.canon == [HOST + route], (route, p.canon)
    assert not any("noindex" in r.lower() for r in p.robots), route
    return html, p

def objects(value):
    if isinstance(value, list):
        for v in value:
            yield from objects(v)
    elif isinstance(value, dict):
        yield value
        for v in value.values():
            if isinstance(v, (dict, list)):
                yield from objects(v)

def check_faq(route, count):
    html, page = read(route)
    data = [obj for raw in re.findall(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.S)
            for obj in objects(json.loads(raw)) if obj.get("@type") == "FAQPage"]
    assert len(data) == 1, (route, "FAQPage count")
    qs = data[0]["mainEntity"]
    assert len(qs) == count, (route, "FAQ count")
    main_text = clean(" ".join(page.main_text))
    for q in qs:
        assert clean(q["name"]) in main_text, (route, q["name"])
        # Link insertion may split a word-punctuation pair across tags.
        answer = clean(q["acceptedAnswer"]["text"])
        def compact(t):
            return re.sub(r"\s+", "", t)
        assert compact(answer) in compact(main_text), (route, q["name"], "answer missing")

def check_link(source, target):
    _, p = read(source)
    absolute = HOST + target
    assert absolute in {urljoin(HOST + source, href) for href in p.links}, (source, target, "main link missing")
    parts = urlsplit(absolute)
    _, dest = read(parts.path)
    if parts.fragment:
        assert dest.ids.count(unquote(parts.fragment)) == 1, (source, target, "missing or duplicate fragment")

PAIRS = [
  [
    "/faq/budget/",
    "/tools/design-budget-calculator/"
  ],
  [
    "/faq/budget/",
    "/resources/rental-furnishing-quote-normalization/"
  ],
  [
    "/faq/budget/",
    "/book/"
  ],
  [
    "/resources/rental-furnishing-quote-normalization/",
    "/faq/budget/#furnishing-budget-example"
  ],
  [
    "/tools/design-budget-calculator/",
    "/faq/budget/#furnishing-budget-example"
  ],
  [
    "/contact.html",
    "/faq/budget/#furnishing-budget-example"
  ],
  [
    "/blog/airbnb-before-after-design.html",
    "/resources/rental-room-photo-readiness-checklist/"
  ],
  [
    "/blog/airbnb-before-after-design.html",
    "/portfolio.html"
  ],
  [
    "/blog/airbnb-before-after-design.html",
    "/services/vacation-rental-furniture-procurement-installation/"
  ],
  [
    "/resources/rental-room-photo-readiness-checklist/",
    "/blog/airbnb-before-after-design.html"
  ]
]
PAIRS += [
  [
    "/field-guides/furniture-replacement-component-map/",
    "/blog/airbnb-furniture-durability-guide.html"
  ],
  [
    "/field-guides/furniture-replacement-component-map/",
    "/resources/guides/replacement-reserve-worksheet/"
  ],
  [
    "/field-guides/furniture-replacement-component-map/",
    "/resources/guides/keep-repair-replace-audit/"
  ],
  [
    "/field-guides/furniture-replacement-component-map/",
    "/services/vacation-rental-furniture-procurement-installation/"
  ],
  [
    "/blog/airbnb-furniture-durability-guide.html",
    "/field-guides/furniture-replacement-component-map/#example"
  ]
]
PAIRS += [
  [
    "/services/vacation-rental-furniture-procurement-installation/",
    "/resources/guides/quote-scope-comparison/"
  ],
  [
    "/services/vacation-rental-furniture-procurement-installation/",
    "/blog/airbnb-furniture-order-confirmation-checklist/"
  ],
  [
    "/services/vacation-rental-furniture-procurement-installation/",
    "/blog/vacation-rental-furniture-warranty-claims-handoff/"
  ],
  [
    "/services/vacation-rental-furniture-procurement-installation/",
    "/book/"
  ],
  [
    "/services.html",
    "/services/vacation-rental-furniture-procurement-installation/#furnishing-invoice-closeout"
  ]
]
PAIRS.append(["/resources/guides/quote-scope-comparison/","/services/vacation-rental-furniture-procurement-installation/#furnishing-invoice-closeout"])
PAIRS += [["/airbnb-full-redesign-vs-targeted-refresh.html","/resources/guides/keep-repair-replace-audit/"],["/airbnb-full-redesign-vs-targeted-refresh.html","/resources/rental-room-photo-readiness-checklist/"],["/airbnb-full-redesign-vs-targeted-refresh.html","/decision-worksheets/refresh-plan-luxury-rental/"],["/airbnb-full-redesign-vs-targeted-refresh.html","/services/vacation-rental-furniture-procurement-installation/"],["/resources/rental-room-photo-readiness-checklist/","/airbnb-full-redesign-vs-targeted-refresh.html#luxury-refresh-acceptance"]]
PAIRS += [["/resources/guides/quote-scope-comparison/","/blog/airbnb-furniture-order-confirmation-checklist/"],["/resources/guides/quote-scope-comparison/","/resources/guides/landed-furnishing-cost/"],["/resources/guides/quote-scope-comparison/","/services/vacation-rental-furniture-procurement-installation/"],["/resources/guides/quote-scope-comparison/","/book/"],["/faq/pricing/","/resources/guides/quote-scope-comparison/#quote-expiry-room-reprice"]]
for source, target in PAIRS:
    check_link(source, target)

check_faq("/faq/budget/", 25)
check_faq("/blog/airbnb-before-after-design.html", 3)

for route in ["/book/","/contact.html","/blog/airbnb-before-after-design.html"]:
    _, page = read(route)
    assert page.main_count == 1 and page.main == 0, (route, "main landmark")
    assert page.main_ids == [("main", "-1")], (route, page.main_ids)
    assert page.ids.count("main") == 1 and page.first_link == "#main", (route, "skip link")


# Confirm the primary reader journeys still have a focusable skip destination.
for route, main_id in [["/services.html","main-content"],["/services/vacation-rental-furniture-procurement-installation/","main-content"],["/compare/full-service-vs-design-only/","main"],["/faq/budget/","main"],["/resources/guides/quote-scope-comparison/","main"]]:
    _, page = read(route)
    assert page.main_count == 1 and page.main == 0, (route, "main landmark")
    assert page.main_ids == [(main_id, "-1")], (route, page.main_ids)
    assert page.ids.count(main_id) == 1 and page.first_link == "#" + main_id, (route, "skip link")
print("Recent editorial release checks passed: 31 contextual links, 28 FAQ answers and 8 main landmarks.")
