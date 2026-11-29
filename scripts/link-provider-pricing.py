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
checklist_route = "/airbnb-furnishing-quotes-comparison-checklist.html"
comparison_root = dist / "compare"
direct_comparisons = sorted(
    list(comparison_root.glob("companies/mybnbdesign-vs-*/index.html"))
    + list(comparison_root.glob("mybnbdesign-vs-*.html"))
)
for page in direct_comparisons:
    html = page.read_text(encoding="utf-8")
    paragraphs = []
    if f'href="{checklist_route}"' not in html:
        paragraphs.append(
            f'<p>Ready to request proposals? Use the <a href="{checklist_route}">'
            'furnishing quote comparison checklist</a> to ask both teams to price the same room '
            'inventory, delivery and installation scope.</p>'
        )
    if not any(f'href="{prefix}{route}' in html
               for prefix in ("", "https://www.mybnbdesign.com")
               for route in ("/contact.html", "/book/")):
        paragraphs.append(f'<p><a href="{quote_route}">Discuss your furnishing scope with My BNB Design</a>.</p>')
    if not paragraphs:
        continue
    before, end, after = html.partition("</main>")
    if not end:
        raise ValueError(f"No comparison content boundary in {page}")
    page.write_text(before + "".join(paragraphs) + end + after, encoding="utf-8")

provider_shortlists = {
    "minoan-pricing": ("minoan", "Minoan"),
    "hostgpo-pricing": ("hostgpo", "HostGPO"),
    "fulhaus-pricing": ("fulhaus", "Fülhaus"),
}
for page in sorted((dist / "compare").glob("*-pricing/index.html")):
    if page.parent.name == "furnishing-provider-pricing":
        continue
    original = page.read_text(encoding="utf-8")
    html = original
    paragraphs = []
    shortlist = provider_shortlists.get(page.parent.name)
    if shortlist:
        slug, name = shortlist
        route = f"/alternatives/{slug}-alternative/"
        anchor = f"{route}#{slug}-alternatives-by-need"
        if f'href="{anchor}"' not in html:
            paragraphs.append(
                f'<p><a href="{anchor}">Compare {name} alternatives by project scope</a> '
                'when your quote assigns design, sourcing or installation to different teams.</p>'
            )
    directory_route = "/compare/furnishing-provider-pricing/"
    if f'href="{directory_route}"' not in html:
        paragraphs.append(f'<p><a href="{directory_route}">Browse furnishing provider pricing guides</a>.</p>')
    if f'href="{checklist_route}"' not in html:
        paragraphs.append(
            f'<p>Use the <a href="{checklist_route}">furnishing quote comparison checklist</a> '
            'to give each provider the same room inventory and track what they include.</p>'
        )
    if f'href="{quote_route}"' not in html and 'href="/contact.html"' not in html:
        paragraphs.append(
            f'<p><a href="{quote_route}">Discuss a furnishing quote with My BNB Design</a></p>'
        )
    for label in ("Request a MyBnBDesign quote", "Request a MyBnBDesign proposal"):
        html = html.replace(f'href="/contact.html">{label}</a>', f'href="{quote_route}">{label}</a>')
    if not paragraphs:
        if html != original:
            page.write_text(html, encoding="utf-8")
        continue
    before, end, after = html.partition("</main>")
    if not end:
        raise ValueError(f"No pricing content boundary in {page}")
    section = '<section><h2>Compare furnishing quotes</h2>' + "".join(paragraphs) + '</section>'
    page.write_text(before + section + end + after, encoding="utf-8")
