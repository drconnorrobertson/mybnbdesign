"""Link published provider comparisons to available pricing guides."""
from html import escape
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from content.str_design_companies import COMPANIES

dist = Path(sys.argv[1])
providers = {provider["slug"]: provider["name"] for provider in COMPANIES}
pricing_aliases = {"somerled-designs": "somerled", "str-cribs": "strcribs"}
pricing = {}
for slug in providers:
    pricing_slug = pricing_aliases.get(slug, slug)
    if (dist / "compare" / f"{pricing_slug}-pricing" / "index.html").is_file():
        pricing[slug] = f"/compare/{pricing_slug}-pricing/"
updated = 0
for page in sorted((dist / "compare" / "companies").glob("*-vs-*/index.html")):
    slugs = page.parent.name.split("-vs-", 1)
    html = page.read_text(encoding="utf-8")
    missing = [
        f'<a href="{pricing[slug]}">{escape(providers[slug])} pricing and quote scope</a>'
        for slug in slugs
        if slug in pricing and f'href="{pricing[slug]}"' not in html
    ]
    if not missing:
        continue
    position = html.find('<section class="worksheet"')
    if position < 0:
        position = html.find("</main>")
    if position < 0:
        raise ValueError(f"No comparison content boundary in {page}")
    links = "<p>" + " · ".join(missing) + "</p>\n"
    page.write_text(html[:position] + links + html[position:], encoding="utf-8")
    updated += 1
print(f"Added pricing links to {updated} provider comparisons.")

quote_route = "/contact.html#furnishing-quote-before-closing"
quote_section = (
    '<section aria-label="Compare a furnishing quote"><h2>Get a comparable furnishing quote</h2>'
    '<p>Use the same room inventory and scope when you request estimates. Ask each provider '
    'to itemize design, furnishings, freight and installation so you can compare the total.</p>'
    f'<p><a href="{quote_route}">Discuss a furnishing quote with My BNB Design</a></p></section>'
)
for page in sorted((dist / "compare").glob("*-pricing/index.html")):
    if page.parent.name == "furnishing-provider-pricing":
        continue
    html = page.read_text(encoding="utf-8")
    if f'href="{quote_route}"' in html or 'href="/contact.html"' in html:
        continue
    before, end, after = html.partition("</main>")
    if not end:
        raise ValueError(f"No pricing content boundary in {page}")
    page.write_text(before + quote_section + end + after, encoding="utf-8")
