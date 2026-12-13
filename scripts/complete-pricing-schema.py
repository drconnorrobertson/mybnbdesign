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
ALTERNATIVE_ROUTE = re.compile(r'/alternatives/[a-z0-9-]+-alternative/')
REVIEW_ROUTE = re.compile(r'/reviews/[a-z0-9-]+/')
MARKET_ROUTE = re.compile(r'/markets/[a-z0-9-]+\.html')
CORE_COST_ROUTE = re.compile(
    r'/(?:airbnb-furnishing-quotes-comparison-checklist\.html|faq/pricing/|'
    r'compare/best-airbnb-furniture-packages/|resources/guides/(?:landed-furnishing-cost|'
    r'(?:studio|one-bedroom|two-bedroom|three-bedroom|four-bedroom|five-bedroom|six-bedroom)-airbnb-furnishing-package)/)'
)

SCHEMA_BLOCK = re.compile(r'(<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>)(.*?)(</script>)', re.I | re.S)



def page_identity_matches(node, canonical):
    types = node.get('@type', [])
    if isinstance(types, str):
        types = [types]
    entity = node.get('mainEntityOfPage')
    if isinstance(entity, dict):
        entity = entity.get('@id') or entity.get('url')
    return PAGE_TYPES.intersection(types) and canonical in (node.get('url'), entity, node.get('@id'))


def has_page_schema(markup, canonical):
    for block in SCHEMA_BLOCK.finditer(markup):
        nodes = schema_nodes(json.loads(block[2]))
        if any(page_identity_matches(node, canonical) for node in nodes):
            return True
    return False


def schema_nodes(value):
    return value if isinstance(value, list) else value.get('@graph', [value])


def add_webpage_schema(markup, canonical, revision):
    title = re.search(r'<title[^>]*>(.*?)</title>', markup, re.I | re.S)
    summary = re.search(r'<meta\s+name=["\']description["\']\s+content=(["\'])(.*?)\1', markup, re.I | re.S)
    if not title or not summary or '</head>' not in markup:
        return markup
    schema = {
        '@context': 'https://schema.org',
        '@type': 'WebPage',
        'name': unescape(title[1]).strip(),
        'description': unescape(summary[2]).strip(),
        'url': canonical,
    }
    if revision:
        schema['dateModified'] = revision
    block = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
    return markup.replace('</head>', f'<script type="application/ld+json">{block}</script>\n</head>', 1)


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
        revised = add_webpage_schema(markup, canonical, revision)
        if revised == markup:
            continue
        page.write_text(revised, encoding='utf-8')
        updated.append(canonical)
    return updated


def sync_guide_schema(output, guide_route, *, allow_undated=False):
    sitemap = ET.parse(output / 'sitemap.xml')
    updated = []
    for entry in sitemap.getroot().findall('{*}url'):
        canonical = entry.findtext('{*}loc', '')
        route = urlsplit(canonical).path
        revision = entry.findtext('{*}lastmod', '')
        if canonical != ORIGIN + route or not guide_route.fullmatch(route):
            continue
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', revision) and not (allow_undated and not revision):
            continue
        page = output / route.strip('/')
        if route.endswith('/'):
            page /= 'index.html'
        markup = page.read_text(encoding='utf-8')
        if markup.count(f'href="{canonical}"') == 0:
            continue
        matching = []
        for block in SCHEMA_BLOCK.finditer(markup):
            value = json.loads(block[2])
            for node in schema_nodes(value):
                if page_identity_matches(node, canonical):
                    matching.append((block, value, node))

        if matching:
            if len(matching) != 1:
                continue
            block, value, node = matching[0]
            if not revision or node.get('dateModified') == revision:
                continue
            node['dateModified'] = revision
            revised_block = json.dumps(value, ensure_ascii=False).replace('<', '\\u003c')
            revised = markup[:block.start(2)] + revised_block + markup[block.end(2):]
        else:
            revised = add_webpage_schema(markup, canonical, revision)
        if revised != markup:
            page.write_text(revised, encoding='utf-8')
            updated.append(canonical)
    return updated


if __name__ == '__main__':
    output = Path(sys.argv[1])
    pricing = add_pricing_schema(output)
    alternatives = sync_guide_schema(output, ALTERNATIVE_ROUTE)
    reviews = sync_guide_schema(output, REVIEW_ROUTE)
    cost_guides = sync_guide_schema(output, CORE_COST_ROUTE)
    markets = sync_guide_schema(output, MARKET_ROUTE, allow_undated=True)
    print(json.dumps({
        'pricing_guides_with_schema_added': len(pricing),
        'updated_pricing_guides': pricing,
        'alternative_guides_with_schema_updated': len(alternatives),
        'updated_alternative_guides': alternatives,
        'review_guides_with_schema_updated': len(reviews),
        'updated_review_guides': reviews,
        'cost_guides_with_schema_updated': len(cost_guides),
        'updated_cost_guides': cost_guides,
        'market_guides_with_schema_updated': len(markets),
        'updated_market_guides': markets,
    }))
