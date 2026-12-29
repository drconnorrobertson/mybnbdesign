"""Regression fixtures for legacy article identity and breadcrumb repair."""
import importlib.util
import json
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('repair_schema', Path(__file__).with_name('repair_breadcrumb_schema.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
ORIGIN = module.ORIGIN
ROUTE = '/blog/guest-wifi.html'
URL = ORIGIN + ROUTE


def markup(entity, canonical=URL, kind='BlogPosting'):
    doc = {'@context': 'https://schema.org', '@type': kind, 'mainEntityOfPage': entity,
           'datePublished': '2026-10-02', 'dateModified': '2026-10-02'}
    return '<head><link rel="canonical" href="' + canonical + '"><script type="application/ld+json">' + json.dumps(doc) + '</script></head>'


class IdentityTest(unittest.TestCase):
    def test_same_slug_variants_and_idempotence(self):
        for entity in [URL[:-5], URL[:-5] + '/', {'@type': 'WebPage', '@id': URL[:-5] + '/'}]:
            with self.subTest(entity=entity):
                text, counts = module.repair_markup(markup(entity), ROUTE)
                self.assertEqual(counts['article_identity'], 1)
                doc = json.loads(module.BLOCK.search(text)[2])
                self.assertEqual(doc['datePublished'], '2026-10-02')
                self.assertEqual(doc['dateModified'], '2026-10-02')
                result = doc['mainEntityOfPage']
                self.assertEqual(result.get('@id') if isinstance(result, dict) else result, URL)
                self.assertEqual(module.repair_markup(text, ROUTE)[0], text)

    def test_preserve_other_entities_and_nonowners(self):
        for text in [markup(ORIGIN + '/different/'), markup('https://example.com/blog/guest-wifi/'),
                     markup(URL[:-5] + '/', canonical=ORIGIN + '/other/'), markup(URL[:-5] + '/', kind='Product')]:
            self.assertEqual(module.repair_markup(text, ROUTE)[0], text)

    def test_existing_breadcrumb_rule(self):
        doc = {'@type': 'BreadcrumbList', 'itemListElement': [{'name': '/blog/', 'item': ORIGIN + 'Blog'}]}
        text = '<script type="application/ld+json">' + json.dumps(doc) + '</script>'
        updated, counts = module.repair_markup(text, '/blog/')
        self.assertEqual(counts['breadcrumb'], 1)
        crumb = json.loads(module.BLOCK.search(updated)[2])['itemListElement'][0]
        self.assertEqual(crumb, {'name': 'Blog', 'item': ORIGIN + '/blog/'})


if __name__ == '__main__':
    unittest.main()
