"""Render reviewed rental design answers and connect them to their guide owners."""

import argparse
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

import build_host_library as ui

HUB = "/resources/design-questions/"
DATE = "2026-11-29"
MARKER = "design-question-library"
EDITORIAL_UPDATES = {
    "what-to-check-before-ordering-airbnb-furniture-from-wayfair": ("2026-12-13", "what-to-check-before-ordering-airbnb-furniture-from-wayfair-decision-depth.fragment"),
    "what-to-buy-from-ikea-for-a-vacation-rental": ("2026-12-13", "what-to-buy-from-ikea-for-a-vacation-rental-decision-depth.fragment"),
    "what-to-buy-from-costco-for-a-vacation-rental": ("2026-12-13", "what-to-buy-from-costco-for-a-vacation-rental-decision-depth.fragment"),
    "what-to-check-before-ordering-airbnb-furniture-from-ikea": ("2026-12-13", "what-to-check-before-ordering-airbnb-furniture-from-ikea-decision-depth.fragment"),
    "plan-costco-pickup-or-delivery-for-a-vacation-rental": ("2026-12-13", "plan-costco-pickup-or-delivery-for-a-vacation-rental-decision-depth.fragment"),
    "outdoor-sofa-budget-airbnb": ("2026-12-13", "outdoor-sofa-budget-airbnb-decision-depth.fragment"),
    "tradeoffs-of-costco-furniture-for-an-airbnb": ("2026-12-13", "tradeoffs-of-costco-furniture-for-an-airbnb-decision-depth.fragment"),
    "compare-wayfair-with-other-rental-furniture-sources": ("2026-12-13", "compare-wayfair-with-other-rental-furniture-sources-decision-depth.fragment"),
    "patio-dining-set-budget-airbnb": ("2026-12-13", "patio-dining-set-budget-airbnb-decision-depth.fragment"),
    "sleeper-sofa-bedding-short-term-rental": ("2026-12-13", "sleeper-sofa-bedding-buyer-depth.fragment"),
    "repair-minor-solid-wood-wear-in-a-furnished-airbnb": ("2026-12-13", "solid-wood-repair-rental-decision.fragment"),
    "repair-minor-leather-wear-in-a-furnished-airbnb": ("2026-12-13", "leather-repair-rental-decision.fragment"),
    "repair-minor-stainless-steel-wear-in-a-furnished-airbnb": ("2026-12-13", "stainless-repair-rental-decision.fragment"),
    "repair-minor-porcelain-tile-wear-in-a-furnished-airbnb": ("2026-12-13", "porcelain-repair-rental-decision.fragment"),
    "repair-minor-laminate-wear-in-a-furnished-airbnb": ("2026-12-13", "laminate-repair-rental-decision.fragment"),
    "repair-minor-quartz-wear-in-a-furnished-airbnb": ("2026-12-13", "quartz-repair-rental-decision.fragment"),
    "compare-costco-with-other-rental-furnishing-sources": ("2026-12-13", "costco-rental-furnishing-purchase-test.fragment"),
    'cost-to-furnish-a-one-bedroom-rental-apartment': ("2026-12-13", 'cost-to-furnish-a-one-bedroom-rental-apartment-depth.fragment'),
    'cost-to-furnish-a-large-group-rental': ("2026-12-13", 'cost-to-furnish-a-large-group-rental-depth.fragment'),
    'cost-to-furnish-a-luxury-vacation-home': ("2026-12-13", 'cost-to-furnish-a-luxury-vacation-home-depth.fragment'),
    'cost-to-furnish-a-two-bedroom-condo-for-short-term-stays': ("2026-12-13", 'cost-to-furnish-a-two-bedroom-condo-for-short-term-stays-depth.fragment'),
    "replacement-mattress-airbnb-sleeper-sofa": (
        "2026-12-12", "str-sleeper-mattress-replacement-depth.fragment"
    ),
    "plan-ikea-pickup-or-delivery-for-a-vacation-rental": (
        "2026-12-11", "ikea-pickup-delivery-readiness.fragment"
    ),
}
TOPICS = {
    "Budget and sourcing": "/resources/planning/",
    "Rooms and furnishings": "/resources/comfort/",
    "Design and staging": "/resources/layouts/",
}


def write_page(root, route, markup):
    path = ui.target(root, route)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(markup, encoding="utf-8")


def add_section(root, route, kind, section):
    path = ui.target(root, route)
    markup = path.read_text(encoding="utf-8")
    marker = f"<!-- {MARKER}-{kind} -->"
    if marker in markup:
        raise ValueError(f"Duplicate design question section in {route}")
    end = markup.rfind("</main>")
    if end < 0:
        end = markup.rfind("<footer")
    if end < 0:
        raise ValueError(f"No content insertion point in {route}")
    write_page(root, route, markup[:end] + marker + section + "\n" + markup[end:])


def render_answer(entry):
    summary = ui.paragraphs(entry["answer"])
    if examples := entry.get("budget_examples"):
        labels = ("Property", "Merchandise", "Freight and placement", "Taxes and fees", "Design", "Reserve", "Total")
        headings = "".join(f'<th scope="col">{label}</th>' for label in labels)
        rows = []
        for property_type, *amounts in examples:
            values = "".join(f"<td>${amount:,}</td>" for amount in [*amounts, sum(amounts)])
            rows.append(f'<tr><th scope="row">{ui.esc(property_type)}</th>{values}</tr>')
        summary += (
            '<div class="artifact-table-wrap" role="region" aria-label="Illustrative furnishing budgets" tabindex="0">'
            '<table class="artifact-table"><caption>Hypothetical U.S. furnishing budgets. Project scopes differ.</caption>'
            f'<thead><tr>{headings}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
        )
    figure = entry.get("figure")
    if figure:
        summary += (
            '<figure class="guide-figure">'
            f'<img src="{ui.esc(figure["src"])}" alt="{ui.esc(figure["alt"])}" '
            f'width="{figure["width"]}" height="{figure["height"]}" loading="lazy" decoding="async">'
            f'<figcaption>{ui.esc(figure["caption"])}</figcaption></figure>'
        )
    sections = list(enumerate(entry["sections"], 1))
    if entry.get("long_form"):
        summary += (
            '<nav class="guide-contents" aria-label="On this page"><h2>On this page</h2>'
            + links_markup((f"#section-{index}", heading) for index, (heading, _) in sections)
            + '</nav>'
        )
        section_links = entry.get("section_links", {})
        section_fragments = entry.get("section_fragments", {})
        body = "".join(
            f'<section aria-labelledby="section-{index}"><h2 id="section-{index}">{ui.esc(heading)}</h2>'
            f'{ui.paragraphs(prose)}'
            + (f'<p>{ui.link(*section_links[heading])}.</p>' if heading in section_links else "")
            + section_fragments.get(heading, "")
            + '</section>'
            for index, (heading, prose) in sections
        )
    else:
        body = "".join(
            f"<section><h2>{ui.esc(heading)}</h2>{ui.paragraphs(prose)}</section>"
            for _, (heading, prose) in sections
        )
    sources = entry.get("sources", [])
    if sources:
        for url, label in sources:
            address = urlsplit(url)
            if address.scheme != "https" or not address.hostname or not label.strip():
                raise ValueError(f"Invalid source for {entry['slug']}")
        body += f'<section class="guide-sources"><h2>Sources</h2>{links_markup(sources)}</section>'
    return summary + body


def links_markup(links):
    return "<ul>" + "".join(f"<li>{ui.link(route, label)}</li>" for route, label in links) + "</ul>"


def update_sitemap(root, dates):
    sitemap = root / "sitemap.xml"
    tree = ET.parse(sitemap)
    tag = lambda name: f"{{{ui.NS}}}{name}"
    entries = {row.findtext(tag("loc")): row for row in tree.getroot()}
    for route, date in sorted(dates.items()):
        url = ui.ORIGIN + route
        row = entries.get(url)
        if row is None:
            row = ET.SubElement(tree.getroot(), tag("url"))
            ET.SubElement(row, tag("loc")).text = url
            entries[url] = row
        lastmod = row.find(tag("lastmod"))
        if lastmod is None:
            lastmod = ET.SubElement(row, tag("lastmod"))
        if lastmod.text is None or lastmod.text < date:
            lastmod.text = date
    blog_sitemap = root / "sitemap-blog.xml"
    if blog_sitemap.is_file():
        blog_tree = ET.parse(blog_sitemap)
        blog_entries = {row.findtext(tag("loc")): row for row in blog_tree.getroot()}
        for route in dates:
            url = ui.ORIGIN + route
            blog_row = blog_entries.get(url)
            if blog_row is None:
                continue
            primary_date = entries[url].find(tag("lastmod"))
            blog_date = blog_row.find(tag("lastmod"))
            if blog_date is None:
                blog_date = ET.SubElement(blog_row, tag("lastmod"))
            latest_date = max(primary_date.text or "", blog_date.text or "")
            blog_date.text = primary_date.text = latest_date
        ET.indent(blog_tree)
        blog_tree.write(blog_sitemap, encoding="utf-8", xml_declaration=True)
    ET.indent(tree)
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)


def build(root, entries):
    for entry in entries:
        if entry["slug"] == "how-much-does-an-airbnb-interior-designer-cost":
            entry["modified"] = "2026-12-15"
            example = Path(__file__).resolve().parent.parent / "content" / "designer-billable-room-quote-example.fragment"
            entry["section_fragments"] = {
                "Set a rule for purchasing changes and returns": example.with_name("designer-fee-correction.fragment").read_text(encoding="utf-8"),
                "Put each fee on the correct line": example.with_name("designer-measurement-credit-example.fragment").read_text(encoding="utf-8"),
                "Compare hourly and fixed fees with the same assignments": example.read_text(encoding="utf-8"),
            }
            entry["section_links"] = {
                "Identify the work you are paying a designer to do": (
                    "/resources/design-questions/cost-to-furnish-airbnb-estimate-from-itemized-quotes/",
                    "Build the whole furnishing estimate after you price the designer’s work",
                ),
                "Compare a design-only plan with a genuinely managed setup": (
                    "/compare/furniture-package-vs-custom-plan/",
                    "Compare a furniture package and a custom plan on the same installed scope",
                ),
                "Understand which installed work belongs to the proposal": (
                    "/compare/best-airbnb-furniture-packages/",
                    "Compare which furnishing packages include receiving and installation",
                ),
            }
        if entry["slug"] == "cost-to-furnish-airbnb-estimate-from-itemized-quotes":
            entry["modified"] = "2026-12-15"
            entry.setdefault("section_links", {})["Distinguish a vendor’s invoice from the whole project cost"] = (
                "/resources/design-questions/how-much-does-an-airbnb-interior-designer-cost/",
                "Compare the designer’s fee and purchasing terms before adding them to your furnishing budget",
            )
            entry["section_links"]["Check if a fixed proposal includes each outside job"] = (
                "/compare/best-airbnb-furniture-packages/",
                "Compare furnishing package suppliers by delivery, installation, and handoff",
            )
        if entry["slug"] == "when-to-hire-an-interior-designer-for-a-short-term-rental":
            entry["modified"] = "2026-12-13"
            entry.setdefault("section_links", {})["Use design help before an expensive commitment"] = (
                "/blog/real-cost-of-not-hiring-a-designer.html",
                "Compare the extra design fee with time, rework and delayed bookings",
            )
    by_topic = defaultdict(list)
    root_links = defaultdict(list)
    dates = {}
    for entry in entries:
        slug = entry["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"Invalid question slug: {slug}")
        sections = entry["sections"]
        if len(sections) < 3 or any(not heading.strip() or not prose.strip() for heading, prose in sections):
            raise ValueError(f"Question needs actionable sections: {slug}")
        words = len(entry["answer"].split()) + sum(len(prose.split()) for _, prose in sections)
        if words < (2001 if entry.get("long_form") else 150):
            raise ValueError(f"Question needs a developed answer: {slug}")
        if figure := entry.get("figure"):
            path = figure["src"]
            if not (
                re.fullmatch(r"/assets/images/(?:[a-z0-9-]+/)*[a-z0-9-]+\.(?:avif|webp|png|jpe?g)", path)
                and (root / path.lstrip("/")).is_file()
                and figure["alt"].strip()
                and figure["caption"].strip()
                and all(type(figure[axis]) is int and figure[axis] > 0 for axis in ("width", "height"))
            ):
                raise ValueError(f"Question has an invalid figure: {slug}")
        entry["route"] = entry.get("owner", HUB + slug + "/")
        dates[entry["route"]] = entry.get("published", DATE)
        by_topic[entry["topic"]].append(entry)

    questions = Counter(entry["question"].casefold() for entry in entries)
    routes = Counter(entry["route"] for entry in entries)
    slugs = {entry["slug"]: entry for entry in entries}
    if not entries or len(questions) != len(entries) or len(routes) != len(entries) or len(slugs) != len(entries):
        raise ValueError("Each published question needs a unique question and route")

    cards = []
    hub_crumbs = [("/", "Home"), ("/resources/", "Resources"), (HUB, "Design questions")]
    for topic, topic_entries in by_topic.items():
        topic_slug = topic.lower().replace(" ", "-")
        cards.append(f'<section class="guide-content"><h2 id="{topic_slug}">{ui.esc(topic)}</h2>')
        groups = defaultdict(list)
        for item in topic_entries:
            groups[item.get("workbook_topic")].append((item["route"], item["question"]))
        for group, questions_in_group in groups.items():
            if group:
                cards.append(f'<h3>{ui.esc(group)}</h3>')
            cards.append(links_markup(questions_in_group))
        cards.append("</section>")
        root_links[TOPICS[topic]].append((HUB + "#" + topic_slug, topic + " questions"))
        for entry in topic_entries:
            route = entry["route"]
            ui.DATE = dates[route]
            title = entry["question"]
            authored = render_answer(entry)
            revision = EDITORIAL_UPDATES.get(entry["slug"])
            for target, _ in entry.get("section_links", {}).values():
                if target == route or (target not in routes and not ui.target(root, target).is_file()):
                    raise ValueError(f"Invalid section link: {route} → {target}")
            if revision:
                _, filename = revision
                fragment = Path(__file__).resolve().parent.parent / "content" / filename
                authored = fragment.read_text(encoding="utf-8")
            related = [tuple(pair) for pair in entry["related"]]
            outbound = [tuple(pair) for pair in entry.get("outbound_links", [])]
            for target, _ in related + outbound:
                if not ui.target(root, target).is_file() or target == route:
                    raise ValueError(f"Invalid related route: {route} → {target}")
            for target, _ in related:
                root_links[target].append((route, title))
                dates[target] = max(dates.get(target, DATE), ui.DATE)
            more_answers = [
                (slugs[slug]["route"], slugs[slug]["question"])
                for slug in entry.get("related_questions", [])
            ]
            extra = links_markup(list(dict(outbound + related + more_answers).items()) + [(HUB, "Browse rental design questions")])
            if "owner" in entry:
                add_section(root, route, "answer", f'<section class="container guide-content"><h2>{ui.esc(title)}</h2>{authored}<h2>Related design guidance</h2>{extra}</section>')
                continue
            crumbs = hub_crumbs + [(route, title)]
            description = entry["description"]
            main = (
                f'<header class="library-header">{ui.breadcrumbs(crumbs)}<h1>{ui.esc(title)}</h1></header>'
                f'<article class="guide-content">{authored}'
                f'<section class="guide-related"><h2>Related design guidance</h2>{extra}</section></article>'
            )
            published = dates[route]
            if revision:
                ui.DATE, _ = revision
            else:
                ui.DATE = entry.get("modified", published)
            write_page(root, route, ui.shell(
                title, description, route, main, crumbs, article=True, published=published,
            ))

    title = "Short-term rental design and furnishing questions"
    summary = "Practical answers for planning, furnishing, styling and photographing a short-term rental."
    ui.DATE = max(dates.values())
    dates[HUB] = ui.DATE
    intro = f'<header class="library-header">{ui.breadcrumbs(hub_crumbs)}<h1>{title}</h1><p class="lead">{summary}</p></header>'
    navigation = '<nav class="library-topic-nav" aria-label="Question topics">' + "".join(
        ui.link("#" + topic.lower().replace(" ", "-"), topic) for topic in by_topic
    ) + '</nav>'
    write_page(root, HUB, ui.shell(title, summary, HUB, intro + navigation + "".join(cards), hub_crumbs))
    for parent in ("/resources/", "/faq/"):
        root_links[parent].append((HUB, title))
    for target, links in root_links.items():
        dates.setdefault(target, ui.DATE)
        add_section(root, target, "links", '<section class="library-resource-panel" aria-label="Related rental design answers"><h2>Related rental design answers</h2>' + links_markup(links) + '</section>')

    for slug, (modified, _) in EDITORIAL_UPDATES.items():
        dates[slugs[slug]["route"]] = modified
    for entry in entries:
        if modified := entry.get("modified"):
            dates[entry["route"]] = max(dates[entry["route"]], modified)
    update_sitemap(root, dates)
    return len(entries), sum("owner" not in item for item in entries), len(root_links)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = Path(__file__).parent
    files = [source / "design-questions.json", *sorted((source / "design-question-batches").glob("*.json"))]
    entries = [entry for file in files for entry in json.loads(file.read_text(encoding="utf-8"))]
    source_links = json.loads((source / "design-question-sources.json").read_text(encoding="utf-8"))
    unknown = source_links.keys() - {entry["slug"] for entry in entries}
    if unknown:
        raise ValueError(f"Source references unknown answers: {sorted(unknown)}")
    for entry in entries:
        if entry["slug"] == "cost-to-furnish-a-studio-for-short-term-stays":
            entry.setdefault("section_links", {})["Treat apartment access as part of the budget"] = [
                "/resources/guides/studio-airbnb-furnishing-package/",
                "Use the studio furnishing package checklist to compare fixed and convertible layouts before requesting quotes",
            ]
            entry["modified"] = "2026-12-13"
        if entry["slug"] in source_links:
            entry["sources"] = entry.get("sources", []) + source_links[entry["slug"]]
    answers, new, parents = build(args.output, entries)
    print(f"Published {answers} reviewed rental design answers ({new} new routes) with links from {parents} existing pages.")
