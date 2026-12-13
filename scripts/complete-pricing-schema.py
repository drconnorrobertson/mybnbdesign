"""Add page identity markup to canonical pricing guides that lack it."""

from html import unescape
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ORIGIN = 'https://www.mybnbdesign.com'
PRICING_ROUTE = re.compile(r'/compare/[a-z0-9-]+-pricing/')
PAGE_TYPES = {'WebPage', 'Article', 'BlogPosting', 'NewsArticle'}


def has_page_schema(markup, canonical):
    for block in re.findall(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', markup, re.I | re.S):
        value = json.loads(block)
        nodes = value if isinstance(value, list) else value.get('@graph', [value])
        for node in nodes:
            types = node.get('@type', [])
            if isinstance(types, str):
                types = [types]
            entity = node.get('mainEntityOfPage')
            if isinstance(entity, dict):
                entity = entity.get('@id') or entity.get('url')
            if PAGE_TYPES.intersection(types) and canonical in (node.get('url'), entity, node.get('@id')):
                return True
    return False


def add_pricing_schema(output):
    sitemap = ET.parse(output / 'sitemap.xml')
    updated = []
    for entry in sitemap.getroot().findall('{*}url'):
        canonical = entry.findtext('{*}loc', '')
        route = urlsplit(canonical).path
        revision = entry.findtext('{*}lastmod', '')
        if canonical != ORIGIN + route or not PRICING_ROUTE.fullmatch(route) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', revision):
            continue
        page = output / route.strip('/') / 'index.html'
        markup = page.read_text(encoding='utf-8')
        if f'href="{canonical}"' not in markup or has_page_schema(markup, canonical):
            continue
        title = re.search(r'<title[^>]*>(.*?)</title>', markup, re.I | re.S)
        summary = re.search(r'<meta\s+name=["\']description["\']\s+content=(["\'])(.*?)\1', markup, re.I | re.S)
        if not title or not summary or '</head>' not in markup:
            continue
        schema = {
            '@context': 'https://schema.org',
            '@type': 'WebPage',
            'name': unescape(title[1]).strip(),
            'description': unescape(summary[2]).strip(),
            'url': canonical,
            'dateModified': revision,
        }
        block = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
        markup = markup.replace('</head>', f'<script type="application/ld+json">{block}</script>\n</head>', 1)
        page.write_text(markup, encoding='utf-8')
        updated.append(canonical)
    return updated


if __name__ == '__main__':
    routes = add_pricing_schema(Path(sys.argv[1]))
    print(json.dumps({'pricing_guides_with_schema_added': len(routes), 'updated_pricing_guides': routes}))
