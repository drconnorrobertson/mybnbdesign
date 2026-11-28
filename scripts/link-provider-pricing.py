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
