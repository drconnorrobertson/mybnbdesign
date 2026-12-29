"""Repair reversed breadcrumbs and exact legacy .html article identities in public JSON-LD."""
from pathlib import Path
import json
import re
import sys

ORIGIN = 'https://www.mybnbdesign.com'
BLOCK = re.compile(r'(<script\b[^>]*type=["\x27]application/ld\+json["\x27][^>]*>)(.*?)(</script>)', re.S | re.I)
CANONICAL = re.compile(r'<link\b[^>]*rel=["\x27]canonical["\x27][^>]*href=["\x27]([^"\x27]+)', re.I)
ARTICLE_TYPES = {'Article', 'BlogPosting', 'NewsArticle'}


def repair_markup(text, route):
    canonical_links = CANONICAL.findall(text)
    canonical = ORIGIN + route
    # Restrict identity correction to a self-canonical local .html page and the
    # same slug without its extension. Do not rewrite genuinely different entities.
    eligible = route.endswith('.html') and canonical_links == [canonical]
    legacy = {canonical[:-5], canonical[:-5] + '/'} if eligible else set()
    counts = {'breadcrumb': 0, 'article_identity': 0}

    def repair(match):
        data = json.loads(match[2])
        before = counts.copy()

        def visit(value):
            if isinstance(value, list):
                for item in value:
                    visit(item)
            elif isinstance(value, dict):
                types = value.get('@type', [])
                types = [types] if isinstance(types, str) else types
                if 'BreadcrumbList' in types:
                    for crumb in value.get('itemListElement', []):
                        name, item = crumb.get('name'), crumb.get('item')
                        if (isinstance(name, str) and name.startswith('/') and isinstance(item, str)
                                and item.startswith(ORIGIN) and not item[len(ORIGIN):].startswith(('/', '?', '#'))):
                            crumb['name'] = item[len(ORIGIN):]
                            crumb['item'] = ORIGIN + name
                            counts['breadcrumb'] += 1
                if ARTICLE_TYPES.intersection(types):
                    entity = value.get('mainEntityOfPage')
                    if isinstance(entity, str) and entity in legacy:
                        value['mainEntityOfPage'] = canonical
                        counts['article_identity'] += 1
                    elif isinstance(entity, dict):
                        for key in ('@id', 'url'):
                            if isinstance(entity.get(key), str) and entity[key] in legacy:
                                entity[key] = canonical
                                counts['article_identity'] += 1
                for item in value.values():
                    visit(item)

        visit(data)
        if counts == before:
            return match[0]
        return match[1] + json.dumps(data, ensure_ascii=False).replace('<', '\\u003c') + match[3]

    return BLOCK.sub(repair, text), counts


def run(root):
    totals = {'breadcrumb_pages_repaired': 0, 'article_identity_pages_repaired': 0}
    for file in root.rglob('*.html'):
        route = '/' + file.relative_to(root).as_posix()
        if route.endswith('/index.html'):
            route = route[:-10]
        source = file.read_text(encoding='utf-8')
        updated, counts = repair_markup(source, route)
        if updated != source:
            file.write_text(updated, encoding='utf-8')
        totals['breadcrumb_pages_repaired'] += bool(counts['breadcrumb'])
        totals['article_identity_pages_repaired'] += bool(counts['article_identity'])
    print(json.dumps(totals))


if __name__ == '__main__':
    run(Path(sys.argv[1] if len(sys.argv) > 1 else 'dist'))
