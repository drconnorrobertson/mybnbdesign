"""Expose registered city cost and package guides in the blog archive and sitemap."""
import re
import sys
from collections import defaultdict
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

ORIGIN = 'https://www.mybnbdesign.com'
NAMESPACE = 'http://www.sitemaps.org/schemas/sitemap/0.9'
ROUTE = re.compile(
    re.escape(ORIGIN)
    + r'/blog/(?P<city>[a-z0-9]+(?:-[a-z0-9]+)*)-(?P<state>[a-z]{2})-'
    + r'(?:airbnb|furnished-rental)-(?P<intent>interior-design-cost|furnishing-packages)/'
)
# These live guides predate the state-qualified URL convention.
LEGACY_CITY_STATES = {'eugene': 'or', 'norfolk': 'va', 'victorville': 'ca'}
LEGACY_ROUTE = re.compile(
    re.escape(ORIGIN) + r'/blog/(?P<city>eugene|norfolk|victorville)-'
    r'airbnb-(?P<intent>interior-design-cost|furnishing-packages)/'
)
START = '<!-- city-buying-guides:start -->'
END = '<!-- city-buying-guides:end -->'
FILTER = '<label for="blog-filter">Find a guide</label>'
LINK_LABELS = {'interior-design-cost': 'Design costs', 'furnishing-packages': 'Furnishing packages'}
CITY_NAMES = {'lees-summit': 'Lee’s Summit', 'ofallon': 'O’Fallon', 'lee-s-summit': 'Lee’s Summit'}


class IndexMetadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical = None
        self.noindex = False

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if tag == 'link' and 'canonical' in attributes.get('rel', '').lower().split():
            self.canonical = attributes.get('href')
        if tag == 'meta' and attributes.get('name', '').lower() in ('robots', 'googlebot'):
            self.noindex |= 'noindex' in attributes.get('content', '').lower()


def sitemap_tag(tag):
    return f'{{{NAMESPACE}}}{tag}'


def render_directory(cities):
    rows = []
    for (city, state), links in sorted(cities.items()):
        city_name = escape(CITY_NAMES.get(city, city.replace('-', ' ').title()))
        place = f'{city_name}, {state.upper()}'
        items = ' · '.join(
            f'<a href="{escape(links[intent])}" aria-label="{label} in {place}">{label}</a>'
            for intent, label in LINK_LABELS.items() if intent in links
        )
        rows.append(f'<li><strong>{place}</strong> — {items}</li>')
    return '\n'.join([
        START,
        '<section aria-labelledby="city-buying-guides-title">',
        '<h2 id="city-buying-guides-title">Design costs and furnishing packages by city</h2>',
        '<p>Plan an installed budget or compare what a furnishing package covers in the city where your rental is located. To price the design work separately from furniture and installation, <a href="/resources/design-questions/how-much-does-an-airbnb-interior-designer-cost/">compare Airbnb interior designer fees</a>.</p>',
        f'<details><summary>Browse {len(cities)} cities</summary><ul>',
        *rows,
        '</ul></details></section>',
        END,
    ])


def main(out):
    primary = ET.parse(out / 'sitemap.xml')
    blog_path = out / 'sitemap-blog.xml'
    blog = ET.parse(blog_path)
    blog_root = blog.getroot()
    existing = {row.findtext(sitemap_tag('loc')): row for row in blog_root.findall(sitemap_tag('url'))}
    cities = defaultdict(dict)
    for row in primary.getroot().findall(sitemap_tag('url')):
        url = row.findtext(sitemap_tag('loc'), default='')
        match = ROUTE.fullmatch(url) or LEGACY_ROUTE.fullmatch(url)
        if not match:
            continue
        city = match['city']
        state = match.groupdict().get('state') or LEGACY_CITY_STATES[city]
        intent = match['intent']
        path = url.removeprefix(ORIGIN)
        meta = IndexMetadata()
        meta.feed((out / path.strip('/') / 'index.html').read_text())
        if meta.noindex or meta.canonical != url:
            continue
        cities[(city, state)].setdefault(intent, path)
        if url not in existing:
            entry = ET.SubElement(blog_root, sitemap_tag('url'))
            ET.SubElement(entry, sitemap_tag('loc')).text = url
            if modified := row.findtext(sitemap_tag('lastmod')):
                ET.SubElement(entry, sitemap_tag('lastmod')).text = modified
            existing[url] = entry

    if not cities:
        raise RuntimeError('No canonical city design-cost or furnishing-package guides found')
    ET.register_namespace('', NAMESPACE)
    blog.write(blog_path, encoding='utf-8', xml_declaration=True)

    archive = out / 'blog' / 'index.html'
    markup = archive.read_text()
    directory = render_directory(cities)
    if START in markup:
        pattern = re.escape(START) + r'.*?' + re.escape(END)
        markup, count = re.subn(pattern, lambda _: directory, markup, flags=re.S)
        if count != 1:
            raise RuntimeError('Expected one city guide directory in the blog archive')
    else:
        if markup.count(FILTER) != 1:
            raise RuntimeError('Expected one blog search label for the city guide directory')
        markup = markup.replace(FILTER, directory + '\n' + FILTER)
    archive.write_text(markup)
    print(f'Linked {sum(map(len, cities.values()))} registered city guides across {len(cities)} cities')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
