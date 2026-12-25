"""Build crawlable related-reading links from the final public sitemap inventory."""
import argparse
from collections import Counter, defaultdict, deque
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
import json
from urllib.parse import urljoin, urlsplit, unquote
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

BLOCK = re.compile(r'<!-- auto-related:start -->.*?<!-- auto-related:end -->\s*', re.S)
WORDS = re.compile(r'[a-z0-9]{2,}')
STOP = set('the and for from with your you how what when why where which that this into about can are does should will best guide page html index www com'.split())
LIMIT = 8

class Page(HTMLParser):
    def __init__(self, url, file):
        super().__init__(convert_charrefs=True)
        self.url, self.file = url, file
        self.source = file.read_text(encoding='utf-8')
        self.html = BLOCK.sub('', self.source)
        self.canonical = None
        self.noindex = False
        self.links = set()
        self.title = []
        self.heading = []
        self.capture = None
        self.feed(self.html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'link' and 'canonical' in (attrs.get('rel') or '').lower().split():
            self.canonical = attrs.get('href')
        if tag == 'meta' and (attrs.get('name') or '').lower() in ('robots', 'googlebot'):
            self.noindex |= bool(re.search(r'\b(?:noindex|none)\b', attrs.get('content') or '', re.I))
        if tag == 'a' and attrs.get('href') and 'nofollow' not in (attrs.get('rel') or '').lower().split():
            self.links.add(urljoin(self.url, attrs['href']).split('#')[0])
        if tag in ('title', 'h1'):
            self.capture = tag

    def handle_endtag(self, tag):
        if tag == self.capture:
            self.capture = None

    def handle_data(self, data):
        if self.capture == 'title':
            self.title.append(data)
        elif self.capture == 'h1':
            self.heading.append(data)

    @property
    def label(self):
        return ' '.join((' '.join(self.heading) or ' '.join(self.title)).split())

def inventory(root, domain):
    urls = set()
    seen = set()
    robots = (root / 'robots.txt').read_text(encoding='utf-8')
    queue = deque(root / urlsplit(line.split(':', 1)[1].strip()).path.lstrip('/')
                  for line in robots.splitlines() if line.lower().startswith('sitemap:'))
    queue = deque(file for file in queue if file.is_file())
    config = json.loads((Path(__file__).resolve().parent.parent / 'vercel.json').read_text())
    excluded = {rule['source'].rstrip('/') for rule in config.get('redirects', [])}
    excluded.update(rule['source'].rstrip('/') for rule in config.get('headers', [])
                    if any(header['key'].lower() == 'x-robots-tag' and 'noindex' in header['value'].lower()
                           for header in rule['headers']))
    while queue:
        file = queue.popleft()
        if file in seen:
            continue
        seen.add(file)
        document = ET.parse(file).getroot()
        for child in document:
            loc = child.find('{*}loc')
            if loc is None or not loc.text:
                continue
            url = loc.text.strip()
            parts = urlsplit(url)
            if parts.scheme != 'https' or parts.netloc != domain or parts.query or parts.fragment:
                continue
            if child.tag.endswith('sitemap'):
                target = root / parts.path.lstrip('/')
                if target.is_file():
                    queue.append(target)
            elif child.tag.endswith('url'):
                urls.add(url)
    pages = {}
    for url in sorted(urls):
        if urlsplit(url).path.rstrip('/') in excluded:
            continue
        path = unquote(urlsplit(url).path).lstrip('/')
        file = root / path
        candidates = [file / 'index.html', file, root / (path + '.html')]
        file = next((p for p in candidates if p.is_file() and p.suffix == '.html'), None)
        if file is None:
            continue
        page = Page(url, file)
        if page.noindex or page.canonical != url or not page.label:
            continue
        if not re.search(r'</(?:main|body)\s*>', page.html, re.I):
            continue
        pages[url] = page
    return pages

def group(url):
    path = urlsplit(url).path.strip('/').split('/')
    if path[0].startswith('cost-segregation-') and len(path) == 1:
        return 'cost-segregation-locations'
    return path[0] if len(path) > 1 else 'core'

def words(page):
    path = urlsplit(page.url).path
    terms = set(WORDS.findall((path.replace('/', ' ') + ' ' + page.label).lower())) - STOP
    # Distinguish receiving and installation from unrelated uses of "order" and "checklist".
    if terms & {'furniture', 'furnishing', 'furnishings', 'cartons'} and terms & {
            'procurement', 'receiving', 'delivery', 'order', 'installation', 'assembly',
            'cartons', 'packaging', 'substitution', 'backorder', 'freight'}:
        terms.add('furniture-handoff')
    return terms

def generate(pages):
    postings = defaultdict(list)
    groups = defaultdict(list)
    tokens = {}
    for url, page in pages.items():
        tokens[url] = words(page)
        groups[group(url)].append(url)
        for word in tokens[url]:
            postings[word].append(url)
    weights = {word: 1 / len(urls) ** .5 for word, urls in postings.items()}
    existing = {url: page.links & pages.keys() - {url} for url, page in pages.items()}
    incoming = Counter(dest for links in existing.values() for dest in links)
    added = defaultdict(set)

    def candidates(url):
        pool = set()
        for word in sorted(tokens[url], key=lambda w: (len(postings[w]), w))[:12]:
            if len(postings[word]) <= 500:
                pool.update(postings[word])
        pool.discard(url)
        if 'furniture-handoff' in tokens[url]:
            peers = set(postings['furniture-handoff']) - {url}
            if len(peers - existing[url]) >= 5:
                pool = peers
        return sorted(pool, key=lambda other: (
            -round(sum(weights[w] for w in sorted(tokens[url] & tokens[other])), 10)
            - (0.25 if group(url) == group(other) else 0), other))

    # Give underserved destinations priority, then add relevant outgoing reading.
    for _ in range(2):
        for target in sorted(pages, key=lambda url: (incoming[url], url)):
            if incoming[target] >= 2:
                continue
            for source in candidates(target):
                if 'furniture-handoff' in tokens[source] and 'furniture-handoff' not in tokens[target]:
                    continue
                if len(added[source]) < LIMIT and target not in existing[source] | added[source]:
                    added[source].add(target)
                    incoming[target] += 1
                    break
    for source in pages:
        for target in candidates(source):
            if len(added[source]) >= 5:
                break
            if target not in existing[source] | added[source]:
                added[source].add(target)
                incoming[target] += 1

    # Connect any remaining unreachable sitemap pages to the navigable graph.
    home = next((url for url in pages if urlsplit(url).path == '/'), None)
    if home is None:
        raise ValueError('No canonical homepage in public sitemap inventory')
    reached = set()
    def visit(start):
        queue = deque([start])
        while queue:
            url = queue.popleft()
            if url in reached:
                continue
            reached.add(url)
            queue.extend((existing[url] | added[url]) - reached)
    visit(home)
    for target in pages:
        if target in reached:
            continue
        preferred = candidates(target) + groups[group(target)]
        source = next((url for url in preferred if url in reached and len(added[url]) < LIMIT), None)
        if source is None:
            source = next((url for url in sorted(reached) if len(added[url]) < LIMIT), None)
        if source is None:
            raise ValueError('Unable to connect sitemap page: ' + target)
        added[source].add(target)
        incoming[target] += 1
        visit(target)
    return added, incoming, reached

def render(page, targets, pages):
    if not targets:
        return page.html
    items = ''.join('<li><a href="' + escape(urlsplit(url).path, quote=True) + '">' +
                    escape(pages[url].label) + '</a></li>' for url in sorted(targets))
    block = ('<!-- auto-related:start -->\n<section aria-label="Related resources" '
             'style="max-width:70rem;margin:2rem auto;padding:1rem 1.5rem">'
             '<h2>Related resources</h2><ul>' + items + '</ul></section>\n'
             '<!-- auto-related:end -->\n')
    ends = list(re.finditer(r'</main\s*>', page.html, re.I))
    if not ends:
        ends = list(re.finditer(r'</body\s*>', page.html, re.I))
    at = ends[-1].start()
    return page.html[:at] + block + page.html[at:]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    parser.add_argument('domain')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--live-check', action='store_true')
    args = parser.parse_args()
    pages = inventory(args.root, args.domain)
    if not pages:
        raise ValueError('No eligible sitemap pages')
    added, incoming, reached = generate(pages)
    changed = 0
    for url, page in pages.items():
        output = render(page, added[url], pages)
        if output != page.source:
            changed += 1
            if not args.check:
                page.file.write_text(output, encoding='utf-8')
    print(f'Internal links: {len(pages)} canonical pages, {sum(map(len, added.values()))} generated links, '
          f'{len(reached)} reachable, {sum(incoming[url] < 2 for url in pages)} with fewer than two incoming links, '
          f'{changed} changed files.')
    if args.check and changed:
        raise SystemExit('Generated internal links are out of date')
    if args.live_check:
        # Choose deterministic samples from different parts of the inventory.
        samples = [url for url in pages if added[url]]
        for index in sorted({0, len(samples) // 4, len(samples) // 2, 3 * len(samples) // 4, len(samples) - 1}):
            url = samples[index]
            with urlopen(Request(url, headers={'User-Agent': 'Site-link-verification/1.0'}), timeout=30) as response:
                live = response.read().decode('utf-8')
            expected = BLOCK.search(render(pages[url], added[url], pages))
            actual = BLOCK.search(live)
            if not actual or actual.group().strip() != expected.group().strip():
                raise SystemExit('Published internal links differ from build: ' + url)
        print('Published link samples match the current build.')

if __name__ == '__main__':
    main()
