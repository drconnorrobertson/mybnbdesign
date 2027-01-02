"""Keep sitemap dates aligned with verified editorial revisions."""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SITEMAP = "http://www.sitemaps.org/schemas/sitemap/0.9"
VERIFIED_REVISIONS = {
    "https://www.mybnbdesign.com/resources/guides/delivery-route-fit-survey/": "2027-01-02",
    "https://www.mybnbdesign.com/airbnb-full-redesign-vs-targeted-refresh.html": "2027-01-01",
    "https://www.mybnbdesign.com/field-guides/furniture-replacement-component-map/": "2026-12-31",
    "https://www.mybnbdesign.com/faq/budget/": "2026-12-30",
    "https://www.mybnbdesign.com/resources/rental-furnishing-quote-normalization/": "2026-12-30",
    "https://www.mybnbdesign.com/blog/airbnb-before-after-design.html": "2026-12-30",
    "https://www.mybnbdesign.com/resources/rental-room-photo-readiness-checklist/": "2026-12-30",
    "https://www.mybnbdesign.com/compare/somerled-pricing/": "2026-12-29",
    "https://www.mybnbdesign.com/blog/airbnb-bed-backorder-opening-plan/": "2026-12-29",
    # Existing primary sitemap date; align the overlapping design-guides sitemap.
    "https://www.mybnbdesign.com/blog/best-wifi-setup-for-str.html": "2026-11-29",
    "https://www.mybnbdesign.com/compare/str-design-lab-pricing/": "2026-12-28",
    "https://www.mybnbdesign.com/compare/companies/mybnbdesign-vs-str-design-lab/": "2026-12-28",
    "https://www.mybnbdesign.com/resources/guides/receiving-damage-log/": "2026-12-28",
    "https://www.mybnbdesign.com/blog/airbnb-furniture-delivery-damage-checklist/": "2026-12-28",
    "https://www.mybnbdesign.com/resources/guides/quote-scope-comparison/": "2027-01-01",
    # Dec 14 contextual setup-options link added in 1cdf40db6dda; do not imply a new provider review.
    "https://www.mybnbdesign.com/reviews/showplace-reviews/": "2026-12-14",
    "https://www.mybnbdesign.com/compare/furnishing-provider-pricing/": "2026-12-29",
    "https://www.mybnbdesign.com/blog/how-to-measure-and-plan-your-rental-layout.html": "2026-12-27",
    "https://www.mybnbdesign.com/services.html": "2026-12-25",
    "https://www.mybnbdesign.com/portfolio.html": "2026-12-25",
    "https://www.mybnbdesign.com/faq/pricing/": "2026-12-27",
    "https://www.mybnbdesign.com/compare/showplace-pricing/": "2026-12-25",
    "https://www.mybnbdesign.com/compare/strcribs-pricing/": "2026-12-25",
    "https://www.mybnbdesign.com/tools/design-budget-calculator/": "2026-12-24",
    "https://www.mybnbdesign.com/blog/airbnb-furniture-installation-walkthrough-checklist/": "2026-12-24",
    "https://www.mybnbdesign.com/compare/assembly-only-vs-room-setup-airbnb/": "2026-12-24",
    "https://www.mybnbdesign.com/services/vacation-rental-furniture-procurement-installation/": "2026-12-31",
    "https://www.mybnbdesign.com/blog/best-airbnb-design-sedona.html": "2026-12-15",
    "https://www.mybnbdesign.com/compare/mybnbdesign-vs-hostgpo.html": "2026-12-15",
    "https://www.mybnbdesign.com/about.html": "2026-12-15",
    "https://www.mybnbdesign.com/alternatives/strcribs-alternative/": "2026-12-15",
    "https://www.mybnbdesign.com/blog/airbnb-furniture-budget-5k.html": "2026-12-15",
    "https://www.mybnbdesign.com/blog/airbnb-outdoor-space-design.html": "2026-12-15",
    "https://www.mybnbdesign.com/compare/companies/": "2026-12-15",
    "https://www.mybnbdesign.com/compare/companies/showplace-vs-vacay-rental-design/": "2026-12-15",
    "https://www.mybnbdesign.com/reviews/fulhaus-reviews/": "2026-12-15",
    "https://www.mybnbdesign.com/reviews/strcribs-reviews/": "2026-12-15",
}


def update_sitemaps(output):
    ET.register_namespace("", SITEMAP)
    ET.register_namespace("image", "http://www.google.com/schemas/sitemap-image/1.1")
    ET.register_namespace("video", "http://www.google.com/schemas/sitemap-video/1.1")
    seen = set()
    pending = []
    for path in sorted(output.glob("sitemap*.xml")):
        tree = ET.parse(path)
        changed = False
        for row in tree.getroot().findall(f"{{{SITEMAP}}}url"):
            url = row.findtext(f"{{{SITEMAP}}}loc")
            revision = VERIFIED_REVISIONS.get(url)
            if revision is None:
                continue
            seen.add(url)
            stamp = row.find(f"{{{SITEMAP}}}lastmod")
            if stamp is None:
                stamp = ET.SubElement(row, f"{{{SITEMAP}}}lastmod")
            if (stamp.text or "") < revision:
                stamp.text = revision
                changed = True
        if changed:
            pending.append((path, tree))
    if missing := VERIFIED_REVISIONS.keys() - seen:
        raise ValueError(f"Verified revision URLs missing from generated sitemaps: {sorted(missing)}")
    for path, tree in pending:
        tree.write(path, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    update_sitemaps(Path(sys.argv[1]))
