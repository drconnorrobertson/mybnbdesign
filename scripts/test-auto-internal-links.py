"""Regression test for linking new content and preserving exclusion rules."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name('auto-internal-links.py')
DOMAIN = 'www.example.com'
BASE = 'https://' + DOMAIN

class InternalLinkTest(unittest.TestCase):
    def test_new_page_and_stable_rebuild(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'robots.txt').write_text('Sitemap: ' + BASE + '/sitemap.xml\n')
            urls = []

            def page(path, title, noindex=False):
                url = BASE + path
                urls.append(url)
                file = root / path.strip('/') / 'index.html'
                file.parent.mkdir(parents=True, exist_ok=True)
                robots = '<meta name="robots" content="noindex">' if noindex else ''
                file.write_text(f'<html><head><title>{title}</title><link rel="canonical" href="{url}">'
                                f'{robots}</head><body><main><h1>{title}</h1><p>Original body</p></main></body></html>')
                return file

            def sitemap():
                (root / 'sitemap.xml').write_text('<urlset>' + ''.join(
                    '<url><loc>' + url + '</loc></url>' for url in urls) + '</urlset>')

            def link(*flags):
                subprocess.run([sys.executable, str(SCRIPT), str(root), DOMAIN, *flags], check=True)

            home = page('/', 'Rental finance')
            old = page('/rental-finance/', 'Rental finance planning')
            excluded = page('/private/', 'Rental finance files', noindex=True)
            sitemap()
            link()
            new = page('/rental-finance-loan/', 'Rental finance loan')
            order = page('/furniture-order/', 'Furniture order checklist')
            for topic in ['receiving', 'delivery', 'installation', 'assembly', 'packaging']:
                page('/furniture-' + topic + '/', 'Furniture ' + topic)
            page('/photo-order/', 'Photo order checklist')
            home.write_text(home.read_text().replace('</main>', '<a href="/photo-order/">Photo order</a>'
                                                     '<a href="/furniture-order/">Furniture order</a></main>'))
            sitemap()
            link()
            link('--check')
            self.assertIn('href="/furniture-delivery/"', order.read_text())
            self.assertNotIn('href="/photo-order/"', order.read_text())
            self.assertIn('/rental-finance-loan/', home.read_text() + old.read_text())
            self.assertIn('Original body', new.read_text())
            self.assertNotIn('auto-related:start', excluded.read_text())
            self.assertNotIn('href="/private/"', home.read_text() + old.read_text() + new.read_text())

if __name__ == '__main__':
    unittest.main()
