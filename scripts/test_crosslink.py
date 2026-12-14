import unittest

from crosslink import add_crosslinks


class CrossLinkBodyTests(unittest.TestCase):
    def test_links_visible_body_without_touching_metadata_or_raw_text(self):
        head = (
            '<head><title>Bedroom Design Ideas</title>'
            '<script>const example = "<body>bedroom design</body>";</script>'
            '<meta name="description" content="Bedroom Design"></head>'
        )
        preserved = '<!-- <body>bedroom design</body> --><textarea>Bedroom Design</textarea>'
        original = f'<html>{head}<BODY class="preview">{preserved}<p>Bedroom Design</p></BODY></html>'
        result, count = add_crosslinks(original, '/test.html')
        destination = 'https://www.mybnbdesign.com/blog/airbnb-bedroom-design-guide.html'
        expected = original.replace(
            '<p>Bedroom Design</p>', f'<p><a href="{destination}">Bedroom Design</a></p>'
        )
        self.assertEqual(count, 1)
        self.assertEqual(result, expected)

    def test_ignores_fragments_without_a_body(self):
        fragment = '<title>Bedroom Design Ideas</title><p>Bedroom Design</p>'
        self.assertEqual(add_crosslinks(fragment, '/test.html'), (fragment, 0))


if __name__ == '__main__':
    unittest.main()
