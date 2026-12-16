"""Promote category guides; retain shared-protocol workbooks as usable worksheets."""
from pathlib import Path
from html import escape, unescape
import json
import re
import sys
import xml.etree.ElementTree as ET
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from content.design_reference.topics import CATEGORIES, TOPICS
from content.design_reference.stages import STAGES

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else 'dist').resolve()
ORIGIN = 'https://www.mybnbdesign.com'
EDITORIAL = {
 'arrival': ('Design the arrival around a tired guest', 'Walk the route from parking to the door while carrying a bag. Decide where keys, shoes and luggage go before choosing a console or decorative objects. An entry bench is useful only if its location leaves room for the door and for another guest to pass.', 'Compare the entry in daylight and after dark. Photograph the actual arrival sequence and label the approved storage locations in the turnover record. Keep decorative styling subordinate to a legible route and clear guest instructions.'),
 'sleep': ('Specify a complete sleep setup', 'Treat the bed, mattress, linens, storage and turnover routine as one purchase. Confirm the room configuration and exact product instructions before ordering. Count the pieces needed for a normal reset and decide where the spare set can be stored.', 'Ask the person who will reset the room to review the proposed setup. Test access around the installed arrangement and the actual linen workflow. A photograph of a neatly made bed does not explain replacement availability or how the room will be maintained.'),
 'seating': ('Choose a seating arrangement before a sofa', 'Draw the gathering arrangement around the intended group, nearby doors and the room’s activities. Check side tables and lamps with the chairs occupied. Compare cleaning access and the route used to move the furniture into the property before accepting a final selection.', 'Review the room from a guest’s position, rather than only from the listing-photo angle. Record the accepted arrangement so the turnover team can restore it. If a substituted piece changes access, comfort or the number of usable places, reopen the room plan.'),
 'dining': ('Match meal service to the actual layout', 'Stage the intended meal setting with plates, chairs and serving items. An advertised seating count should describe a configuration the property can actually support. Where a table extends, include the process for moving chairs and storing the extra parts in the operating plan.', 'Check the path between the kitchen and table during a simulated meal and cleanup. Compare the everyday arrangement with the full-group arrangement. Record which configuration guests should find on arrival and which equipment is available on request.'),
 'kitchen': ('Build the kitchen around guest tasks', 'List the meals the kitchen is intended to support, then map preparation, cooking, serving and cleanup. Buy inventory for those tasks rather than for a generic photo checklist. Confirm the exact appliance instructions and identify where frequently replaced pieces will be sourced.', 'Run a simple arrival-to-breakfast exercise with the installed inventory. Can someone find the items, use the available workspace and return everything to its labeled location? Resolve missing pieces and crowded storage before calling the kitchen ready.'),
 'bathroom': ('Plan the bathroom reset with the storage', 'Coordinate towels, hooks, dispensers, bins and replacement stock as a single operating setup. Review where wet and dry items will sit and how the cleaner will reach the surfaces. Keep exact product care instructions with the approved inventory.', 'Have the reset team walk the finished room and identify the steps that depend on a spare, a refill or access behind an object. Test the actual storage arrangement and record what a complete guest-ready setup includes. Revisit the plan when a product changes.'),
 'lighting': ('Design a usable lighting sequence', 'Map arrival, reading, food preparation and bedtime separately. Record the installed fixture and control relationships, then ask the appropriate professional to resolve technical compatibility or installation questions. A matching appearance is insufficient evidence that a replacement will work.', 'Walk the property after dark using the controls as a first-time guest would. Check whether the intended task can be understood without a long explanation. Photograph the accepted setup, label the relevant controls and preserve exact replacement identifiers.'),
 'windows': ('Balance daylight, privacy and room operation', 'Review each window from inside and outside at the times the room is used. Decide which concerns the treatment should address: visibility, glare, sleep or operating access. Use actual opening measurements and product requirements rather than copying dimensions from a similar room.', 'Test the accepted treatment through its normal operating sequence. Record how it is reset and cleaned, where replacement parts are kept and which configuration appears in listing photos. Recheck the surrounding furniture if a treatment changes reach or access.'),
 'storage': ('Separate guest storage from owner stock', 'Map what guests bring, what the property supplies and what the turnover team needs to replenish. Give each category an actual location. A generous inventory is difficult to maintain when spare items displace usable guest storage or cannot be found during a reset.', 'Walk a normal turnover with the installed labels and quantities. Trace one replacement from delivery to its room, then identify who updates the inventory. Keep owner-only stock and the instructions for obtaining it clear to the responsible team.'),
 'surfaces': ('Choose finishes with the care workflow in mind', 'Compare the proposed finish, rug or upholstery with the property’s actual cleaning and removal process. Review exact care labels, compatibility requirements and replacement options. A description such as washable does not establish that the local team has suitable equipment or space.', 'Ask the reset team to review the accepted arrangement before final styling. Record the products and care instructions used, along with the arrangement that should be restored. Keep photographs and replacement details connected to the same room inventory.'),
 'outdoors': ('Plan outdoor spaces for changing conditions', 'Define the intended season and guest activities before buying furniture, shade or storage. Document the actual site and product requirements and assign technical questions to qualified providers. Include storage, inspections and the process for taking items out of service.', 'Walk the route from the indoor space to the outdoor setup, then plan a normal reset and an off-season changeover. Identify who handles weather-related changes and where components will be stored. Listing photos should reflect the arrangement and season guests can actually expect.'),
 'amenities': ('Select an amenity with a support plan', 'For a workspace, entertainment setup or guest device, define the ordinary task it should support. List the controls, accessories and service requirements needed to complete that task. Consider whether the property team can support the exact model when a guest has a question.', 'Ask someone unfamiliar with the setup to follow the approved instructions. Keep account access and private owner information outside guest-facing records. Document the accepted inventory, replacement process and person responsible for updates before promoting the amenity.'),
 'operations': ('Connect purchasing to installed evidence', 'Use one revision-controlled record to connect orders, deliveries, substitutions and what is actually installed. Give each unresolved item an owner and next action. The original shopping board should not become the final inventory without checking changes and credits.', 'At handoff, reconcile a room to invoices, accepted quantities and completion records. Distinguish delivery from installation and from guest readiness. Give the operating team the current instructions and open punch list so that a payment or attractive photograph is not mistaken for completed work.'),
 'identity': ('Make the property story accurate and maintainable', 'Choose a small set of visual and written cues that the property can carry consistently. Verify local claims, reproduction rights and product descriptions before publishing them. Connect guest information to the actual installed features rather than a generic destination narrative.', 'Review the finished listing and room information beside current photographs and inventory. Assign responsibility for updating changes, removing obsolete instructions and preserving permissions. A coherent identity depends on accurate details across the guest journey, not simply a repeated logo or color.'),
}

excluded = set()
for file in (OUT / 'learn/reference').rglob('index.html'):
    route = '/' + file.relative_to(OUT).as_posix()[:-10]
    # /learn/reference/{category}/{element}/{decision}/ only. Category owners stay indexable.
    if len(route.strip('/').split('/')) == 5:
        text = file.read_text()
        pattern = r'<meta\b(?=[^>]*\bname=[\"\x27]robots[\"\x27])[^>]*>'
        tag = '<meta name="robots" content="noindex, follow">'
        text = re.sub(pattern, tag, text, flags=re.I) if re.search(pattern, text, re.I) else text.replace('</head>', tag + '</head>', 1)
        file.write_text(text)
        excluded.add(ORIGIN + route)

if len(excluded) != len(TOPICS) * len(STAGES):
    raise ValueError('Reference inventory does not match the reviewed component/stage model')

for key, c in CATEGORIES.items():
    file = OUT / 'learn/reference' / key / 'index.html'
    text = file.read_text()
    text = text.replace(c['title'] + ': STR design workbooks', c['title'] + ': STR design guide')
    text = text.replace('STR DESIGN REFERENCE · COMPONENT WORKBOOK', 'STR DESIGN REFERENCE · DESIGN GUIDE')
    original_description = 'Study ' + str(c['expected']) + ' design elements across nineteen practical decisions, with specific evidence cards and editable property records.'
    description = 'Plan ' + c['title'].lower() + ' for a short-term rental. Compare fit, purchasing, installation and care with a practical component checklist.'
    text = text.replace(original_description, description)
    text = re.sub(r'<!-- category-editorial:start -->.*?<!-- category-editorial:end -->', '', text, flags=re.S)
    heading, first, second = EDITORIAL[key]
    panel = '<!-- category-editorial:start --><section class="guide-content"><h2>' + escape(heading) + '</h2><p>' + escape(first) + '</p><p>' + escape(second) + '</p>'
    panel += '<p>Guide updated October 19, 2026.</p><h3>Choose the evidence before the product</h3><ul>'
    for topic in [t for t in TOPICS if t['category'] == key]:
        panel += '<li><strong>' + escape(topic['name']) + ':</strong> ' + escape(topic['selection']) + '</li>'
    panel += '</ul><p>Use the component worksheets below when a specific task remains unresolved. For the whole project, follow the <a href="/design-roadmap/">design roadmap</a>, review <a href="/portfolio.html">the portfolio</a>, or discuss the <a href="/services.html">design service scope</a>.</p></section><!-- category-editorial:end -->'
    text = text.replace('<section class="reference-elements">', panel + '<section class="reference-elements">', 1)
    text = re.sub(r'("dateModified"\s*:\s*")[^"]+', r'\g<1>2026-10-19', text)
    file.write_text(text)

NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'
ET.register_namespace('', NS)
reviewed_dates = {ORIGIN + '/learn/reference/' + key + '/': '2026-10-19' for key in EDITORIAL}
reviewed_dates[ORIGIN + '/blog/best-lighting-for-airbnb/'] = '2026-12-15'
reviewed_dates.update({ORIGIN + path: '2026-11-28' for path in (
    '/markets/big-bear-ca.html',
    '/markets/breckenridge-co.html',
    '/markets/charleston-sc.html',
    '/markets/destin-fl.html',
    '/markets/florida-keys.html',
    '/markets/hawaii-big-island.html',
    '/markets/joshua-tree-ca.html',
    '/markets/lake-george-ny.html',
    '/markets/lake-tahoe-ca.html',
    '/markets/napa-valley-ca.html',
    '/markets/park-city-ut.html',
    '/markets/poconos-pa.html',
    '/markets/savannah-ga.html',
    '/markets/sedona-az.html',
    '/markets/whitefish-mt.html',
    '/blog/airbnb-guests-pay-more-design-than-hotels/',
    '/blog/airbnb-listing-photos-design-guide/',
    '/blog/airbnb-vs-hotel-design-what-guests-expect/',
    '/blog/color-psychology-airbnb-drive-bookings/',
    '/blog/creating-boutique-hotel-vibes-airbnb/',
    '/blog/design-mistakes-costing-bookings/',
    '/blog/design-upgrades-pay-themselves-90-days/',
    '/blog/free-low-cost-design-tools-airbnb-hosts/',
    '/blog/guest-experience-design-beyond-furniture/',
    '/blog/hotel-amenities-every-airbnb-should-copy/',
    '/blog/increase-airbnb-revenue-interior-design/',
    '/blog/price-airbnb-higher-better-design/',
    '/blog/professional-airbnb-design-worth-investment/',
    '/blog/roi-professional-airbnb-design/',
    '/blog/seasonal-design-updates-bookings-year-round/',
    '/blog/staging-airbnb-increases-bookings/',
    '/blog/what-hotels-get-wrong-airbnbs-get-right/',
    '/markets/nashville-tn.html',
    '/markets/scottsdale-az.html',
    '/services.html',
    '/blog/how-to-refresh-airbnb-without-full-redesign/',
    '/contact.html',
    '/faq/property-types/',
    '/faq/working-remotely/',
    '/blog/how-to-design-lake-house-for-airbnb.html',
    '/blog/lake-house-airbnb-interior-design.html',
    '/best-airbnb-design-companies/',
    '/faq/pricing/',
    '/tools/design-budget-calculator/',
    '/best-vacation-rental-furnishing/',
    '/design-roadmap/landed-budget-and-reserves/',
    '/faq-pricing.html',
    '/airbnb-furnishing-quotes-comparison-checklist.html',
    '/resources/guides/landed-furnishing-cost/',
    '/blog/airbnb-guest-bedroom-ideas-2026/',
    '/bedroom-photography-angles.html',
    '/blog/airbnb-balcony-ideas-2026/',
    '/alternatives/showplace-alternative/',
    '/compare/',
    '/compare/full-service-vs-design-only/',
    '/compare/companies/mybnbdesign-vs-showplace/',
    '/compare/companies/str-cribs-vs-moxie-and-co/',
    '/compare/companies/str-cribs-vs-toile-oak-interiors/',
    '/reviews/strcribs-reviews/',
)})
reviewed_dates[ORIGIN + '/compare/theme-room-vs-flexible-guest-room/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/case-studies/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-bedroom-setup-checklist/'] = '2026-11-29'
reviewed_dates.update({ORIGIN + path: '2026-11-29' for path in (
    '/blog/a-frame-airbnb-interior-design.html',
    '/blog/beach-house-airbnb-interior-design.html',
    '/blog/lake-house-airbnb-interior-design.html',
    '/blog/best-couch-for-airbnb-2026.html',
    '/compare/companies/belo-home-styling-vs-euphoria-interiors/',
    '/compare/companies/euphoria-interiors-vs-design-vision-studio/',
    '/compare/companies/magic-interiors-vs-rankin-design/',
    '/compare/companies/the-design-bar-interiors-vs-extra-nest/',
    '/markets/west-palm-beach-fl.html',
)})
reviewed_dates[ORIGIN + '/compare/bnbready-rooms-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-erica-ooh-designs/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-str-design-lab/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-colormybnb/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-pineapple-coast/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-built-by-niki/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-chill-hut-design/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-designed-by-ash/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-design-vision-studio/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/design-vision-studio-vs-doorstep-furnishing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/design-vision-studio-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/colormybnb-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/built-by-niki-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/acm-interiors-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/designed-by-ash-vs-doorstep-furnishing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/built-by-niki-vs-doorstep-furnishing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-pineapple-coast/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/resources/guides/keep-repair-replace-audit/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-drift-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-moxie-and-co/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-fl-vacation-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/blue-beetle-interiors-vs-bnbready-rooms/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/blue-beetle-interiors-vs-doorstep-furnishing/'] = '2026-12-11'
new_canonical_paths = (
    '/compare/companies/becky-jones-vs-doorstep-furnishing/',
    '/compare/companies/becky-jones-vs-bnbready-rooms/',
    '/compare/companies/bnbready-rooms-vs-rankin-design/',
    '/compare/companies/bnbready-rooms-vs-str-refresh/',
    '/compare/companies/doorstep-furnishing-vs-rankin-design/',
    '/compare/companies/doorstep-furnishing-vs-str-refresh/',
    '/compare/companies/bnbready-rooms-vs-gio-design-company/',
    '/compare/companies/bnbready-rooms-vs-str-launch/',
    '/compare/companies/bnbready-rooms-vs-hostgpo/',
    '/compare/companies/bnbready-rooms-vs-erica-ooh-designs/',
    '/compare/companies/bnbready-rooms-vs-str-design-lab/',
    '/compare/companies/bnbready-rooms-vs-colormybnb/',
    '/compare/companies/bnbready-rooms-vs-pineapple-coast/',
    '/compare/companies/bnbready-rooms-vs-built-by-niki/',
    '/compare/companies/bnbready-rooms-vs-chill-hut-design/',
    '/compare/companies/bnbready-rooms-vs-designed-by-ash/',
    '/compare/companies/bnbready-rooms-vs-design-vision-studio/',
    '/compare/companies/design-vision-studio-vs-doorstep-furnishing/',
    '/compare/companies/designed-by-ash-vs-doorstep-furnishing/',
    '/compare/companies/built-by-niki-vs-doorstep-furnishing/',
    '/compare/companies/doorstep-furnishing-vs-pineapple-coast/',
    '/compare/companies/bnbready-rooms-vs-drift-interiors/',
    '/compare/companies/bnbready-rooms-vs-moxie-and-co/',
    '/compare/companies/bnbready-rooms-vs-fl-vacation-interiors/',
    '/compare/companies/blue-beetle-interiors-vs-bnbready-rooms/',
    '/compare/companies/blue-beetle-interiors-vs-doorstep-furnishing/',
    '/compare/companies/bnbready-rooms-vs-the-design-bar-interiors/',
    '/compare/companies/doorstep-furnishing-vs-str-launch/',
    '/compare/companies/doorstep-furnishing-vs-gio-design-company/',
    '/compare/companies/quill-decor-vs-designed-by-ash/',
    '/compare/companies/doorstep-furnishing-vs-toile-oak-interiors/',
    '/compare/companies/doorstep-furnishing-vs-erica-ooh-designs/',
    '/compare/companies/doorstep-furnishing-vs-moxie-and-co/',
    '/compare/companies/doorstep-furnishing-vs-hostgpo/',
    '/compare/companies/amenistays-vs-doorstep-furnishing/',
    '/compare/companies/mybnbdesign-vs-doorstep-furnishing/',
    '/compare/companies/mybnbdesign-vs-bnbready-rooms/',
    '/compare/doorstep-furnishing-pricing/',
    '/alternatives/doorstep-furnishing-alternative/',
    '/compare/bnbready-rooms-pricing/',
    '/alternatives/bnbready-rooms-alternative/',
    '/compare/mayker-interiors-pricing/',
    '/alternatives/mayker-interiors-alternative/',
    '/compare/companies/mybnbdesign-vs-mayker-interiors/',
    '/markets/jupiter-fl.html',
    '/blog/airbnb-bedroom-setup-checklist/',
    '/compare/furlow-stays-pricing/',
    '/compare/chill-hut-design-pricing/',
    '/compare/rank-one-stays-pricing/',
    '/compare/schieck-spaces-pricing/',
    '/compare/greylyn-wayne-pricing/',
    '/compare/spruced-design-studio-pricing/',
    '/compare/jennifer-faris-interiors-pricing/',
    '/compare/anna-le-pley-taylor-pricing/',
    '/compare/blue-olive-property-pricing/',
    '/compare/hayes-and-co-interiors-pricing/',
    '/compare/keeper-design-studio-pricing/',
    '/compare/blue-beetle-interiors-pricing/',
    '/compare/built-by-niki-pricing/',
    '/compare/tnt-staging-pricing/',
    '/compare/str-launch-pricing/',
    '/compare/lush-living-designs-pricing/',
    '/compare/drift-interiors-pricing/',
    '/compare/bell-jar-designs-pricing/',
    '/compare/paper-and-onyx-pricing/',
    '/compare/toscano-interiors-pricing/',
    '/compare/studio-host-pricing/',
    '/markets/salt-lake-city-ut.html',
    '/markets/moreno-valley-ca.html',
    '/markets/worcester-ma.html',
    '/markets/sioux-falls-sd.html',
    '/markets/yonkers-ny.html',
    '/markets/des-moines-ia.html',
    '/markets/grand-prairie-tx.html',
    '/markets/fayetteville-nc.html',
    '/markets/little-rock-ar.html',
    '/markets/rochester-ny.html',
    '/markets/amarillo-tx.html',
    '/markets/tallahassee-fl.html',
    '/markets/overland-park-ks.html',
    '/markets/columbus-ga.html',
    '/markets/knoxville-tn.html',
    '/markets/augusta-ga.html',
    '/markets/grand-rapids-mi.html',
    '/markets/peoria-az.html',
    '/markets/mobile-al.html',
    '/markets/vancouver-wa.html',
    '/markets/oxnard-ca.html',
    '/markets/birmingham-al.html',
    '/markets/providence-ri.html',
    '/markets/montgomery-al.html',
    '/markets/chattanooga-tn.html',
    '/markets/brownsville-tx.html',
    '/markets/huntington-beach-ca.html',
    '/markets/tempe-az.html',
    '/markets/akron-oh.html',
    '/markets/clarksville-tn.html',
    '/markets/fort-lauderdale-fl.html',
    '/markets/glendale-ca.html',
    '/markets/ontario-ca.html',
    '/markets/elk-grove-ca.html',
    '/markets/cary-nc.html',
    '/markets/newport-news-va.html',
    '/markets/salem-or.html',
    '/markets/aurora-il.html',
    '/markets/santa-rosa-ca.html',
    '/markets/eugene-or.html',
    '/markets/santa-clarita-ca.html',
    '/markets/fremont-ca.html',
    '/markets/baton-rouge-la.html',
    '/markets/san-bernardino-ca.html',
    '/markets/fontana-ca.html',
    '/markets/modesto-ca.html',
    '/markets/norfolk-va.html',
    '/markets/hialeah-fl.html',
    '/markets/spokane-wa.html',
    '/markets/tacoma-wa.html',
    '/resources/guides/five-bedroom-airbnb-furnishing-package/',
    '/resources/guides/six-bedroom-airbnb-furnishing-package/',
    '/markets/bradenton-fl.html',
    '/markets/anna-maria-island-fl.html',
    '/markets/davenport-fl.html',
    '/compare/azure-design-studio-pricing/',
    '/compare/designs-by-lren-pricing/',
    '/compare/furnish4stay-pricing/',
    '/compare/interiors-by-studio-a-pricing/',
    '/compare/studio-melencion-pricing/',
    '/compare/sensible-redesign-pricing/',
    '/markets/south-florida.html',
    '/resources/guides/studio-airbnb-furnishing-package/',
    '/resources/guides/four-bedroom-airbnb-furnishing-package/',
    '/resources/guides/two-bedroom-airbnb-furnishing-package/',
    '/resources/guides/three-bedroom-airbnb-furnishing-package/',
    '/resources/guides/one-bedroom-airbnb-furnishing-package/',
    '/compare/tiffanys-design-co-pricing/',
    '/compare/on-design-interiors-pricing/',
    '/compare/rankin-design-pricing/',
    '/compare/bella-palazzo-pricing/',
    '/compare/milan-premier-realty-pricing/',
    '/compare/the-design-bar-interiors-pricing/',
    '/compare/mg-interiors-pricing/',
    '/compare/design-vision-studio-pricing/',
    '/compare/plan-it-ink-style-pricing/',
    '/compare/michael-interieurs-pricing/',
    '/compare/maukaa-interior-design-studio-pricing/',
    '/compare/navilize-pricing/',
    '/compare/foundhomeco-pricing/',
    '/compare/yellowwood-atelier-pricing/',
    '/compare/selah-collective-pricing/',
    '/compare/upliving-design-pricing/',
    '/compare/sol-vibe-design-pricing/',
    '/compare/madisyn-b-interior-design-pricing/',
    '/compare/fl-vacation-interiors-pricing/',
    '/compare/euphoria-interiors-pricing/',
    '/compare/erica-ooh-designs-pricing/',
    '/compare/envision-staging-design-pricing/',
    '/compare/enchanted-home-studio-pricing/',
    '/compare/chady-property-management-pricing/',
    '/compare/designs-to-amaze-pricing/',
    '/compare/pineapple-coast-pricing/',
    '/compare/well-hosted-design-pricing/',
    '/compare/becky-jones-pricing/',
    '/compare/acm-interiors-pricing/',
    '/compare/staystyled-pricing/',
    '/compare/turnkey-bnb-design-pricing/',
    '/compare/rae-rockwell-studio-pricing/',
    '/compare/the-nested-company-pricing/',
    '/compare/curated-designs-studio-pricing/',
    '/compare/j-squared-home-designs-pricing/',
    '/compare/colormybnb-pricing/',
    '/compare/gio-design-company-pricing/',
    '/compare/laurie-mattson-interiors-pricing/',
    '/compare/moxie-and-co-pricing/',
    '/compare/extra-nest-pricing/',
    '/compare/toile-oak-interiors-pricing/',
    '/markets/winston-salem-nc.html',
    '/markets/irving-tx.html',
    '/markets/chesapeake-va.html',
    '/markets/garland-tx.html',
    '/markets/boise-id.html',
    '/markets/richmond-va.html',
    '/markets/frisco-tx.html',
    '/markets/cape-coral-fl.html',
    '/markets/mckinney-tx.html',
    '/markets/huntsville-al.html',
    '/markets/fort-wayne-in.html',
    '/markets/buffalo-ny.html',
    '/markets/lubbock-tx.html',
    '/markets/laredo-tx.html',
    '/markets/port-st-lucie-fl.html',
    '/markets/st-petersburg-fl.html',
    '/markets/toledo-oh.html',
    '/markets/glendale-az.html',
    '/markets/plano-tx.html',
    '/markets/gilbert-az.html',
    '/markets/anchorage-ak.html',
    '/markets/madison-wi.html',
    '/markets/reno-nv.html',
    '/markets/chandler-az.html',
    '/markets/st-louis-mo.html',
    '/markets/chula-vista-ca.html',
    '/markets/santa-ana-ca.html',
    '/markets/cincinnati-oh.html',
    '/markets/greensboro-nc.html',
    '/markets/st-paul-mn.html',
    '/markets/durham-nc.html',
    '/markets/jersey-city-nj.html',
    '/markets/lincoln-ne.html',
    '/markets/north-las-vegas-nv.html',
    '/markets/honolulu-hi.html',
    '/markets/anaheim-ca.html',
    '/markets/lexington-ky.html',
    '/markets/stockton-ca.html',
    '/markets/newark-nj.html',
    '/markets/riverside-ca.html',
    '/markets/irvine-ca.html',
    '/markets/corpus-christi-tx.html',
    '/markets/bakersfield-ca.html',
    '/markets/tulsa-ok.html',
    '/markets/tampa-fl.html',
    '/markets/aurora-co.html',
    '/markets/arlington-tx.html',
    '/markets/wichita-ks.html',
    '/markets/cleveland-oh.html',
    '/markets/henderson-nv.html',
    '/markets/lake-worth-beach-fl.html',
    '/markets/mesa-az.html',
    '/markets/raleigh-nc.html',
    '/markets/colorado-springs-co.html',
    '/markets/omaha-ne.html',
    '/markets/virginia-beach-va.html',
    '/markets/long-beach-ca.html',
    '/markets/oakland-ca.html',
    '/markets/minneapolis-mn.html',
    '/markets/baltimore-md.html',
    '/markets/milwaukee-wi.html',
    '/markets/albuquerque-nm.html',
    '/markets/fresno-ca.html',
    '/markets/tucson-az.html',
    '/markets/sacramento-ca.html',
    '/markets/atlanta-ga.html',
    '/markets/kansas-city-mo.html',
    '/compare/belo-home-styling-pricing/',
    '/compare/designed-by-ash-pricing/',
    '/compare/joseph-ellen-designs-pricing/',
    '/compare/amenistays-pricing/',
    '/compare/str-refresh-pricing/',
    '/compare/happy-place-interiors-pricing/',
    '/compare/fulhaus-pricing/',
    '/compare/hostgpo-pricing/',
    '/compare/minoan-pricing/',
    '/compare/magic-interiors-pricing/',
    '/compare/vacay-rental-design-pricing/',
    '/markets/el-paso-tx.html',
    '/markets/las-vegas-nv.html',
    '/markets/boston-ma.html',
    '/markets/detroit-mi.html',
    '/markets/louisville-ky.html',
    '/markets/portland-or.html',
    '/markets/memphis-tn.html',
    '/markets/san-jose-ca.html',
    '/markets/charlotte-nc.html',
    '/markets/columbus-oh.html',
    '/markets/indianapolis-in.html',
    '/markets/san-francisco-ca.html',
    '/markets/oklahoma-city-ok.html',
    '/markets/washington-dc.html',
)
reviewed_dates.update({ORIGIN + path: '2026-11-29' for path in (
    '/markets/',
    '/markets/austin-tx.html',
    '/markets/big-bear-ca.html',
    '/markets/charleston-sc.html',
    '/markets/destin-fl.html',
    '/markets/florida-keys.html',
    '/markets/hawaii-big-island.html',
    '/markets/joshua-tree-ca.html',
    '/markets/lake-george-ny.html',
    '/markets/napa-valley-ca.html',
    '/markets/park-city-ut.html',
    '/markets/poconos-pa.html',
    '/markets/savannah-ga.html',
    '/markets/sedona-az.html',
    '/markets/worcester-ma.html',
    '/markets/sioux-falls-sd.html',
    '/markets/des-moines-ia.html',
    '/markets/grand-prairie-tx.html',
    '/markets/fayetteville-nc.html',
    '/markets/little-rock-ar.html',
    '/markets/rochester-ny.html',
    '/markets/amarillo-tx.html',
    '/markets/tallahassee-fl.html',
    '/markets/overland-park-ks.html',
    '/markets/columbus-ga.html',
    '/markets/knoxville-tn.html',
    '/markets/augusta-ga.html',
    '/markets/grand-rapids-mi.html',
    '/markets/peoria-az.html',
    '/markets/mobile-al.html',
    '/markets/vancouver-wa.html',
    '/markets/oxnard-ca.html',
    '/markets/birmingham-al.html',
    '/markets/providence-ri.html',
    '/markets/montgomery-al.html',
    '/markets/chattanooga-tn.html',
    '/markets/brownsville-tx.html',
    '/markets/huntington-beach-ca.html',
    '/markets/tempe-az.html',
    '/markets/buckeye-az.html',
    '/markets/goodyear-az.html',
    '/markets/broken-arrow-ok.html',
    '/markets/simi-valley-ca.html',
    '/markets/rochester-mn.html',
    '/markets/lafayette-la.html',
    '/markets/vallejo-ca.html',
    '/markets/concord-ca.html',
    '/markets/arvada-co.html',
    '/markets/odessa-tx.html',
    '/markets/cambridge-ma.html',
    '/markets/new-braunfels-tx.html',
    '/markets/fairfield-ca.html',
    '/markets/ann-arbor-mi.html',
    '/markets/thousand-oaks-ca.html',
    '/markets/hartford-ct.html',
    '/markets/scottsdale-az.html',
    '/markets/fort-lauderdale-fl.html',
    '/markets/lake-worth-beach-fl.html',
    '/markets/south-florida.html',
    '/compare/',
    '/faq/pricing/',
    '/services.html',
    '/compare/mybnbdesign-vs-amazon-furnishing.html',
    '/compare/mybnbdesign-vs-diy-design.html',
    '/compare/mybnbdesign-vs-ikea-airbnb.html',
    '/compare/mybnbdesign-vs-local-interior-designer.html',
    '/compare/mybnbdesign-vs-pottery-barn-str.html',
    '/compare/mybnbdesign-vs-professional-stager.html',
    '/compare/mybnbdesign-vs-target-budget-design.html',
    '/compare/mybnbdesign-vs-wayfair-furniture-package.html',
    '/resources/guides/landed-furnishing-cost/',
    '/resources/guides/studio-airbnb-furnishing-package/',
    '/resources/guides/three-bedroom-airbnb-furnishing-package/',
    '/resources/guides/one-bedroom-airbnb-furnishing-package/',
    '/resources/guides/two-bedroom-airbnb-furnishing-package/',
    '/resources/guides/four-bedroom-airbnb-furnishing-package/',
    '/resources/guides/five-bedroom-airbnb-furnishing-package/',
    '/resources/guides/six-bedroom-airbnb-furnishing-package/',
    '/best-airbnb-design-companies/',
    '/blog/diy-airbnb-design-vs-professional-complete-guide/',
    '/resources/guides/quote-scope-comparison/',
    '/resources/ultimate-guide-str-design/',
)})
new_canonical_paths += ('/markets/delray-beach-fl.html', '/markets/west-palm-beach-fl.html', '/markets/boca-raton-fl.html', '/markets/pompano-beach-fl.html', '/markets/round-rock-tx.html', '/markets/jackson-ms.html', '/markets/stamford-ct.html', '/markets/lewisville-tx.html', '/markets/coral-springs-fl.html', '/markets/new-haven-ct.html', '/markets/fullerton-ca.html', '/markets/orange-ca.html', '/markets/torrance-ca.html', '/markets/cedar-rapids-ia.html', '/markets/west-valley-city-ut.html', '/markets/hampton-va.html', '/markets/dayton-oh.html')
reviewed_dates[ORIGIN + '/markets/delray-beach-fl.html'] = '2026-11-29'
new_canonical_paths += ('/markets/palm-beach-gardens-fl.html',)
reviewed_dates[ORIGIN + '/markets/palm-beach-gardens-fl.html'] = '2026-11-29'
new_canonical_paths += ('/markets/fargo-nd.html',)
new_canonical_paths += ('/markets/warren-mi.html', '/markets/pasadena-ca.html')
new_canonical_paths += ('/markets/kent-wa.html', '/markets/carrollton-tx.html')
new_canonical_paths += ('/markets/sterling-heights-mi.html', '/markets/santa-clara-ca.html')
new_canonical_paths += ('/markets/abilene-tx.html', '/markets/norman-ok.html')
new_canonical_paths += ('/markets/columbia-mo.html', '/markets/pearland-tx.html')
new_canonical_paths += ('/markets/clovis-ca.html', '/markets/north-charleston-sc.html')
new_canonical_paths += ('/markets/athens-ga.html', '/markets/college-station-tx.html')
new_canonical_paths += ('/markets/wilmington-nc.html', '/markets/allentown-pa.html')
new_canonical_paths += ('/markets/topeka-ks.html', '/markets/lakeland-fl.html')
new_canonical_paths += ('/markets/buckeye-az.html', '/markets/goodyear-az.html')
new_canonical_paths += ('/markets/broken-arrow-ok.html', '/markets/simi-valley-ca.html', '/markets/rochester-mn.html', '/markets/lafayette-la.html')
new_canonical_paths += ('/markets/vallejo-ca.html', '/markets/concord-ca.html', '/markets/arvada-co.html', '/markets/odessa-tx.html')
new_canonical_paths += ('/markets/cambridge-ma.html', '/markets/new-braunfels-tx.html')
new_canonical_paths += ('/markets/fairfield-ca.html', '/markets/ann-arbor-mi.html', '/markets/thousand-oaks-ca.html', '/markets/hartford-ct.html')
new_canonical_paths += ('/markets/berkeley-ca.html', '/markets/billings-mt.html')
new_canonical_paths += ('/markets/independence-mo.html', '/markets/high-point-nc.html')
new_canonical_paths += ('/markets/nampa-id.html', '/markets/lowell-ma.html')
new_canonical_paths += ('/markets/league-city-tx.html', '/markets/conroe-tx.html')
new_canonical_paths += ('/markets/antioch-ca.html', '/markets/menifee-ca.html')
new_canonical_paths += ('/markets/richardson-tx.html', '/markets/las-cruces-nm.html', '/markets/manchester-nh.html')
new_canonical_paths += ('/markets/west-jordan-ut.html', '/markets/westminster-co.html', '/markets/evansville-in.html')
new_canonical_paths += ('/markets/waterbury-ct.html', '/markets/elgin-il.html', '/markets/greeley-co.html')
new_canonical_paths += ('/markets/temecula-ca.html', '/markets/richmond-ca.html')
new_canonical_paths += ('/markets/concord-nc.html', '/markets/provo-ut.html', '/markets/rio-rancho-nm.html')
new_canonical_paths += ('/markets/tuscaloosa-al.html', '/markets/murrieta-ca.html', '/markets/lansing-mi.html')
new_canonical_paths += ('/markets/tyler-tx.html', '/markets/miami-gardens-fl.html', '/markets/everett-wa.html')
new_canonical_paths += ('/markets/allen-tx.html', '/markets/springfield-il.html', '/markets/beaumont-tx.html')
new_canonical_paths += ('/markets/south-fulton-ga.html', '/markets/carlsbad-ca.html', '/markets/sparks-nv.html', '/markets/gresham-or.html')
new_canonical_paths += ('/markets/santa-maria-ca.html', '/markets/hillsboro-or.html', '/markets/peoria-il.html', '/markets/davie-fl.html')
new_canonical_paths += ('/markets/edinburg-tx.html', '/markets/pueblo-co.html', '/markets/ventura-ca.html', '/markets/palm-coast-fl.html')
new_canonical_paths += ('/markets/costa-mesa-ca.html', '/markets/st-george-ut.html', '/markets/centennial-co.html', '/markets/downey-ca.html')
reviewed_dates.update({ORIGIN + path: '2026-11-29' for path in (
    '/markets/miami-fl.html',
    '/markets/denver-co.html',
    '/markets/tyler-tx.html',
    '/markets/miami-gardens-fl.html',
    '/markets/everett-wa.html',
    '/markets/allen-tx.html',
    '/markets/springfield-il.html',
    '/markets/beaumont-tx.html',
    '/markets/south-fulton-ga.html',
    '/markets/carlsbad-ca.html',
    '/markets/sparks-nv.html',
    '/markets/gresham-or.html',
    '/markets/santa-maria-ca.html',
    '/markets/hillsboro-or.html',
    '/markets/peoria-il.html',
    '/markets/davie-fl.html',
    '/markets/edinburg-tx.html',
    '/markets/pueblo-co.html',
    '/markets/ventura-ca.html',
    '/markets/palm-coast-fl.html',
    '/markets/costa-mesa-ca.html',
    '/markets/st-george-ut.html',
    '/markets/centennial-co.html',
    '/markets/downey-ca.html',
)})
# Provider guides revised to link to related shortlist comparisons.
reviewed_dates.update({ORIGIN + path: '2026-11-29' for path in (
    '/compare/companies/mybnbdesign-vs-belo-home-styling/',
    '/compare/belo-home-styling-pricing/',
    '/compare/companies/mybnbdesign-vs-design-vision-studio/',
    '/compare/design-vision-studio-pricing/',
    '/compare/companies/mybnbdesign-vs-euphoria-interiors/',
    '/compare/euphoria-interiors-pricing/',
    '/compare/companies/mybnbdesign-vs-extra-nest/',
    '/compare/extra-nest-pricing/',
    '/compare/companies/mybnbdesign-vs-magic-interiors/',
    '/compare/magic-interiors-pricing/',
    '/compare/companies/mybnbdesign-vs-rankin-design/',
    '/compare/rankin-design-pricing/',
    '/compare/companies/mybnbdesign-vs-the-design-bar-interiors/',
    '/compare/the-design-bar-interiors-pricing/',
)})

# Furnishing budget and provider guides revised with property inventory links.
reviewed_dates.update({ORIGIN + path: '2026-11-29' for path in (
    '/best-vacation-rental-furnishing/',
    '/blog/airbnb-furniture-budget-5k.html',
    '/blog/airbnb-furniture-budget-10k.html',
    '/blog/airbnb-furniture-budget-25k.html',
    '/blog/airbnb-furniture-budget-50k.html',
    '/blog/airbnb-furniture-budget-100k.html',
)})

# Keep the reviewed provider pages' machine-readable dates aligned with
# the substantial editorial revisions shown on each page.
for route, section_id in {
    '/alternatives/toile-oak-interiors-alternative/': 'toile-oak-alternatives-by-handoff',
    '/compare/companies/bee-setups-vs-milan-premier-realty/': 'bee-milan-installed-vs-managed',
    '/compare/companies/turnkey-bnb-design-vs-rankin-design/': 'turnkey-rankin-launch-calendar',
}.items():
    page_file = OUT / route.lstrip('/') / 'index.html'
    markup = page_file.read_text(encoding='utf-8')
    if f'id="{section_id}"' not in markup:
        raise ValueError(f'Missing reviewed provider section on {route}')
    updated = '2026-12-10'
    revised, count = re.subn(r'("dateModified"\s*:\s*")[^"]+', lambda match: match[1] + updated, markup)
    if count != 1:
        raise ValueError(f'Expected one structured-data revision date on {route}')
    page_file.write_text(revised, encoding='utf-8')
    reviewed_dates[ORIGIN + route] = updated

reviewed_dates[ORIGIN + '/compare/companies/becky-jones-vs-doorstep-furnishing/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/becky-jones-vs-bnbready-rooms/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-rankin-design/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-str-refresh/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-rankin-design/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-str-refresh/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-gio-design-company/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-str-launch/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-hostgpo/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/gio-design-company-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-the-design-bar-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-str-launch/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-gio-design-company/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/quill-decor-vs-designed-by-ash/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-toile-oak-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-erica-ooh-designs/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/str-launch-pricing/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/hostgpo-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/erica-ooh-designs-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/designed-by-ash-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/toile-oak-interiors-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/doorstep-furnishing-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-hostgpo/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-moxie-and-co/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/amenistays-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-doorstep-furnishing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/on-design-interiors-vs-toile-oak-interiors/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/joseph-ellen-designs-vs-enchanted-home-studio/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/bee-setups-vs-the-nested-company/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-the-design-bar-interiors/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/gio-design-company-vs-bella-palazzo/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-gio-design-company/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/portfolio.html'] = '2026-12-10'
reviewed_dates[ORIGIN + '/resources/guides/guest-towel-drying-plan/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/resources/furniture-damage-claim-workflow/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/airbnb-photography-tips.html'] = '2026-12-10'
reviewed_dates[ORIGIN + '/blog/design-airbnb-like-pro-without-hiring/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/blog/increase-airbnb-revenue-interior-design/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/furniture-package-vs-custom-plan/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/matching-bedroom-sets-vs-mixed-furniture/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/virtual-interior-designer/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bella-palazzo-vs-designed-by-ash/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-moxie-and-co/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/slipcovered-vs-fixed-upholstery-sofa/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-awning/'] = '2026-12-10'
reviewed_dates[ORIGIN + '/blog/professional-airbnb-design-worth-investment/'] = '2026-12-10'

new_canonical_paths += ('/resources/guides/osceola-multi-property-vacation-rental-furnishing/',)
reviewed_dates[ORIGIN + '/resources/guides/osceola-multi-property-vacation-rental-furnishing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/kissimmee-fl.html'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/nyc-longer-stay-apartment-furnishing/',)
reviewed_dates[ORIGIN + '/resources/guides/nyc-longer-stay-apartment-furnishing/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/boston-medical-academic-furnished-housing/',)
reviewed_dates[ORIGIN + '/resources/guides/boston-medical-academic-furnished-housing/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/denver-corporate-apartment-furnishing/',)
reviewed_dates[ORIGIN + '/resources/guides/denver-corporate-apartment-furnishing/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/philadelphia-furnished-apartment-move-in/',)
reviewed_dates[ORIGIN + '/resources/guides/philadelphia-furnished-apartment-move-in/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/austin-project-team-furnished-housing/',)
reviewed_dates[ORIGIN + '/resources/guides/austin-project-team-furnished-housing/'] = '2026-12-11'
new_canonical_paths += (
    '/resources/guides/atlanta-film-crew-housing-furnishing/',
    '/resources/guides/boston-september-apartment-furnishing-delivery/',
    '/resources/guides/roaring-fork-valley-seasonal-employee-housing-furnishing/',
)
reviewed_dates[ORIGIN + '/resources/guides/atlanta-film-crew-housing-furnishing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/resources/guides/boston-september-apartment-furnishing-delivery/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/resources/guides/roaring-fork-valley-seasonal-employee-housing-furnishing/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/furniture-receiving-warehouse-vs-direct-delivery/',)
reviewed_dates[ORIGIN + '/resources/guides/furniture-receiving-warehouse-vs-direct-delivery/'] = '2026-12-11'
new_canonical_paths += (
    '/resources/guides/hotel-liquidation-furniture-vacation-rental/',
    '/resources/guides/condominium-furniture-delivery-coi/',
    '/resources/guides/nantucket-cottage-furniture-ferry-delivery/',
)
reviewed_dates[ORIGIN + '/resources/guides/hotel-liquidation-furniture-vacation-rental/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/resources/guides/condominium-furniture-delivery-coi/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/resources/guides/nantucket-cottage-furniture-ferry-delivery/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/vacation-rental-furniture-installation-cost/',)
reviewed_dates[ORIGIN + '/resources/guides/vacation-rental-furniture-installation-cost/'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/vacation-rental-furniture-removal-and-replacement/',)
reviewed_dates[ORIGIN + '/resources/guides/vacation-rental-furniture-removal-and-replacement/'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/urgent-vacation-rental-furniture-replacement/',)
reviewed_dates[ORIGIN + '/resources/guides/urgent-vacation-rental-furniture-replacement/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-fl-vacation-interiors/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/airbnb-design-consultation-vs-audit/',)
reviewed_dates[ORIGIN + '/resources/guides/airbnb-design-consultation-vs-audit/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/buy-vs-rent-furniture-for-vacation-rental/',)
reviewed_dates[ORIGIN + '/resources/guides/buy-vs-rent-furniture-for-vacation-rental/'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/apartment-model-unit-furnishing/', '/compare/companies/doorstep-furnishing-vs-fl-vacation-interiors/')
reviewed_dates[ORIGIN + '/resources/guides/apartment-model-unit-furnishing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-fl-vacation-interiors/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/vacation-rental-furniture-warranty/',)
reviewed_dates[ORIGIN + '/resources/guides/vacation-rental-furniture-warranty/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/duplex-short-term-rental-furnishing/',)
reviewed_dates[ORIGIN + '/resources/guides/duplex-short-term-rental-furnishing/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/airbnb-game-room-furnishing-cost/',)
reviewed_dates[ORIGIN + '/resources/guides/airbnb-game-room-furnishing-cost/'] = '2026-12-11'

new_canonical_paths += ('/resources/guides/vacation-rental-patio-furnishing-cost/',)
reviewed_dates[ORIGIN + '/resources/guides/vacation-rental-patio-furnishing-cost/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/acm-interiors-vs-bnbready-rooms/',)
reviewed_dates[ORIGIN + '/compare/companies/acm-interiors-vs-bnbready-rooms/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/acm-interiors-vs-doorstep-furnishing/',)
reviewed_dates[ORIGIN + '/compare/companies/acm-interiors-vs-doorstep-furnishing/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-well-hosted-design/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-well-hosted-design/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/sterling-heights-mi.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-jennifer-faris-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-jennifer-faris-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/santa-clara-ca.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-staystyled/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-staystyled/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/abilene-tx.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-str-design-lab/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-str-design-lab/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/norman-ok.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/awning-vs-bee-setups/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/awning-vs-showplace/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/columbia-mo.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bell-jar-designs-vs-doorstep-furnishing/',)
reviewed_dates[ORIGIN + '/compare/companies/bell-jar-designs-vs-doorstep-furnishing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/pearland-tx.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/bell-jar-designs-pricing/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-paper-and-onyx/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-paper-and-onyx/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/clovis-ca.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-furlow-stays/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-furlow-stays/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/north-charleston-sc.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-magic-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-magic-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/athens-ga.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-turnkey-bnb-design/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-turnkey-bnb-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/colormybnb-vs-doorstep-furnishing/',)
reviewed_dates[ORIGIN + '/compare/companies/colormybnb-vs-doorstep-furnishing/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bella-palazzo-vs-bnbready-rooms/',)
new_canonical_paths += ('/compare/companies/bella-palazzo-vs-doorstep-furnishing/',)
reviewed_dates[ORIGIN + '/compare/companies/bella-palazzo-vs-bnbready-rooms/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bella-palazzo-vs-doorstep-furnishing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/allentown-pa.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/topeka-ks.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/best-paint-colors-for-airbnb-bedrooms.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/lakeland-fl.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/buckeye-az.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/goodyear-az.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/broken-arrow-ok.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/simi-valley-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/rochester-mn.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/lafayette-la.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/vallejo-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/concord-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/arvada-co.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/odessa-tx.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/cambridge-ma.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/new-braunfels-tx.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/fairfield-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/ann-arbor-mi.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/thousand-oaks-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/hartford-ct.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/berkeley-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/independence-mo.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/billings-mt.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/high-point-nc.html'] = '2026-12-11'
new_canonical_paths += ('/compare/elm-tree-home-pricing/',)
reviewed_dates[ORIGIN + '/compare/elm-tree-home-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/lowell-ma.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/nampa-id.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/league-city-tx.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/conroe-tx.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/antioch-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/menifee-ca.html'] = '2026-12-11'
new_canonical_paths += ('/compare/soaring-phoenix-creative-pricing/',)
reviewed_dates[ORIGIN + '/compare/soaring-phoenix-creative-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/richardson-tx.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/pompano-beach-fl.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/las-cruces-nm.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/manchester-nh.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/furnishr-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/west-jordan-ut.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/westminster-co.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/furnishr-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/evansville-in.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/waterbury-ct.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/elgin-il.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/greeley-co.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/temecula-ca.html'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/temecula-wine-country-vacation-rental-furnishing/',)
reviewed_dates[ORIGIN + '/resources/guides/temecula-wine-country-vacation-rental-furnishing/'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/berkeley-visiting-scholar-housing-furnishing/',)
reviewed_dates[ORIGIN + '/resources/guides/berkeley-visiting-scholar-housing-furnishing/'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/oakland-retrofit-temporary-unit-furnishing/', '/resources/guides/bay-area-insurance-relocation-furniture-rental/')
reviewed_dates[ORIGIN + '/resources/guides/oakland-retrofit-temporary-unit-furnishing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/resources/guides/bay-area-insurance-relocation-furniture-rental/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/oakland-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/concord-nc.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/provo-ut.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/rio-rancho-nm.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/richmond-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/euphoria-interiors-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-furnishr/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/soaring-phoenix-creative-alternative/',)
reviewed_dates[ORIGIN + '/alternatives/soaring-phoenix-creative-alternative/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-soaring-phoenix-creative/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-soaring-phoenix-creative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/elm-tree-home-alternative/',)
reviewed_dates[ORIGIN + '/alternatives/elm-tree-home-alternative/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-elm-tree-home/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-elm-tree-home/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-azure-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-azure-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/azure-design-studio-vs-zava-designs/',)
reviewed_dates[ORIGIN + '/compare/companies/azure-design-studio-vs-zava-designs/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/azure-design-studio-pricing/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/azure-design-studio-alternative/',)
reviewed_dates[ORIGIN + '/alternatives/azure-design-studio-alternative/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/azure-design-studio-vs-bnbready-rooms/',)
reviewed_dates[ORIGIN + '/compare/companies/azure-design-studio-vs-bnbready-rooms/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-furniture-durability-guide.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-on-design-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-on-design-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-extra-nest/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-extra-nest/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/gio-design-company-vs-enchanted-home-studio/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/pineapple-coast-vs-gio-design-company/'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/pilot-unit-furnishing-before-portfolio-rollout/', '/compare/companies/bnbready-rooms-vs-sol-vibe-design/')
reviewed_dates[ORIGIN + '/resources/guides/pilot-unit-furnishing-before-portfolio-rollout/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-sol-vibe-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-keeper-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-keeper-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-enchanted-home-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-enchanted-home-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-envision-staging-design/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-envision-staging-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-tnt-staging/', '/resources/guides/accessible-rental-bedroom-furniture-replacement/')
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-tnt-staging/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-surge/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-surge/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-michael-interieurs/', '/resources/guides/buy-vacation-rental-seller-furniture-inventory/')
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-michael-interieurs/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-turnkey-bnb-design/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-turnkey-bnb-design/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/curated-designs-studio-vs-on-design-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/navilize-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/turnkey-bnb-design-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/the-nested-company-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/resources/guides/buy-vacation-rental-seller-furniture-inventory/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/surge-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/staystyled-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/resources/guides/accessible-rental-bedroom-furniture-replacement/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/tnt-staging-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/vacay-rental-design-vs-gio-design-company/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/happy-place-interiors-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/enchanted-home-studio-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/on-design-interiors-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/michael-interieurs-pricing/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-sol-vibe-design/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-sol-vibe-design/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/doorstep-furnishing-alternative/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/alternatives/sol-vibe-design-alternative/'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/furnished-room-turnover-with-roommates/', '/compare/companies/bnbready-rooms-vs-extra-nest/')
reviewed_dates[ORIGIN + '/resources/guides/furnished-room-turnover-with-roommates/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-extra-nest/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/extra-nest-alternative/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-rank-one-stays/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-rank-one-stays/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-rank-one-stays/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-rank-one-stays/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/beaumont-tx.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/south-fulton-ga.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/carlsbad-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/san-diego-ca.html'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/mission-beach-seasonal-vacation-rental-furnishing/',)
reviewed_dates[ORIGIN + '/resources/guides/mission-beach-seasonal-vacation-rental-furnishing/'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/seattle-primary-residence-and-secondary-rental-furnishing/',)
reviewed_dates[ORIGIN + '/resources/guides/seattle-primary-residence-and-secondary-rental-furnishing/'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/jacksonville-medical-stay-furnishing/',)
reviewed_dates[ORIGIN + '/resources/guides/jacksonville-medical-stay-furnishing/'] = '2026-12-11'
new_canonical_paths += ('/resources/guides/lakeland-spring-training-furnished-housing/',)
reviewed_dates[ORIGIN + '/resources/guides/lakeland-spring-training-furnished-housing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/davie-fl.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/edinburg-tx.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/santa-maria-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/hillsboro-or.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/peoria-il.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/sparks-nv.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/gresham-or.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/tyler-tx.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/miami-gardens-fl.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/everett-wa.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/allen-tx.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/springfield-il.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/rank-one-stays-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/extra-nest-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-extra-nest/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/tuscaloosa-al.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/murrieta-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/lansing-mi.html'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/azure-design-studio-vs-doorstep-furnishing/',)
reviewed_dates[ORIGIN + '/compare/companies/azure-design-studio-vs-doorstep-furnishing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/coastal-airbnb-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-on-design-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-on-design-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-design-for-church-conversion-properties/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-foundhomeco/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-foundhomeco/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-design-for-penthouse-properties/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-foundhomeco/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-foundhomeco/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-design-roi-analysis.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/roi-of-professional-str-design.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-j-squared-home-designs/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-j-squared-home-designs/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/how-to-get-5-star-reviews-through-design.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-j-squared-home-designs/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-j-squared-home-designs/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-design-for-barn-conversion-properties/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-laurie-mattson-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-laurie-mattson-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-laurie-mattson-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-laurie-mattson-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/why-your-airbnb-gets-4-stars-instead-of-5.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-mg-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-mg-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/sol-vibe-design-vs-madisyn-b-interior-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-mg-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-mg-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/mg-interiors-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/colormybnb-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/college-station-tx.html'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-bell-jar-designs/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-bell-jar-designs/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/wilmington-nc.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/magic-interiors-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-acm-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-amenistays/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/airbnb-furnishing-quotes-comparison-checklist.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/philadelphia-pa.html'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/blue-beetle-interiors-pricing/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/moxie-and-co-pricing/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/fl-vacation-interiors-pricing/'] = '2026-12-11'

new_canonical_paths += ('/alternatives/blue-beetle-interiors-alternative/',)
new_canonical_paths += ('/alternatives/built-by-niki-alternative/',)
reviewed_dates[ORIGIN + '/alternatives/blue-beetle-interiors-alternative/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/alternatives/fl-vacation-interiors-alternative/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/drift-interiors-pricing/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/vacay-rental-design-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/turnkey-bnb-design-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/str-design-lab-pricing/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-designs-to-amaze/',)
reviewed_dates[ORIGIN + '/compare/designs-by-lren-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-designs-to-amaze/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/envision-staging-design-pricing/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-studio-melencion/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-studio-melencion/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/belo-home-styling-vs-doorstep-furnishing/',)
reviewed_dates[ORIGIN + '/compare/yellowwood-atelier-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/belo-home-styling-vs-doorstep-furnishing/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/full-service-vs-design-only/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/companies/virtual-design/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-the-nested-company/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-the-nested-company/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-spruced-design-studio/',)
reviewed_dates[ORIGIN + '/compare/j-squared-home-designs-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-spruced-design-studio/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/spruced-design-studio-pricing/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-drift-interiors/',)
reviewed_dates[ORIGIN + '/compare/schieck-spaces-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/furlow-stays-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-drift-interiors/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-enchanted-home-studio/',)
reviewed_dates[ORIGIN + '/compare/studio-melencion-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/jennifer-faris-interiors-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-enchanted-home-studio/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/lush-living-designs-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/keeper-design-studio-pricing/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-michael-interieurs/',)
reviewed_dates[ORIGIN + '/compare/interiors-by-studio-a-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/paper-and-onyx-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-michael-interieurs/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/blue-olive-property-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/hayes-and-co-interiors-pricing/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-studio-host/',)
reviewed_dates[ORIGIN + '/compare/parklin-interiors-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/madisyn-b-interior-design-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/toscano-interiors-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-studio-host/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-keeper-design-studio/',)
reviewed_dates[ORIGIN + '/compare/greylyn-wayne-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-keeper-design-studio/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/design-vision-studio-pricing/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/mybnbdesign-vs-built-by-niki/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-built-by-niki/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-jennifer-faris-interiors/','/compare/companies/str-launch-vs-built-by-niki/')
reviewed_dates[ORIGIN + '/compare/chill-hut-design-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-jennifer-faris-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/str-launch-vs-built-by-niki/'] = '2026-12-11'

new_canonical_paths += ('/compare/companies/showplace-vs-built-by-niki/',)
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-built-by-niki/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/compare/selah-collective-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-paper-and-onyx/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-paper-and-onyx/', '/compare/companies/furnishr-vs-built-by-niki/')

reviewed_dates[ORIGIN + '/compare/pineapple-coast-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-staystyled/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-staystyled/', '/compare/companies/somerled-designs-vs-built-by-niki/')

reviewed_dates[ORIGIN + '/compare/sol-vibe-design-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-the-design-bar-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/awning-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-the-design-bar-interiors/', '/compare/companies/awning-vs-built-by-niki/')

reviewed_dates[ORIGIN + '/compare/sensible-redesign-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-madisyn-b-interior-design/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-madisyn-b-interior-design/', '/compare/companies/str-cribs-vs-built-by-niki/')

reviewed_dates[ORIGIN + '/compare/plan-it-ink-style-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-happy-place-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-happy-place-interiors/', '/compare/companies/hostgpo-vs-built-by-niki/')

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-parklin-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-selah-collective/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/michael-interieurs-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-selah-collective/', '/compare/companies/michael-interieurs-vs-built-by-niki/')

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-str-design-lab/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-parklin-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-parklin-interiors/', '/compare/companies/minoan-vs-built-by-niki/')

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-surge/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-lush-living-designs/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bell-jar-designs-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-lush-living-designs/', '/compare/companies/bell-jar-designs-vs-built-by-niki/')

reviewed_dates[ORIGIN + '/compare/studio-host-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-envision-staging-design/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/paper-and-onyx-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-envision-staging-design/', '/compare/companies/paper-and-onyx-vs-built-by-niki/')

reviewed_dates[ORIGIN + '/compare/rae-rockwell-studio-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-hayes-and-co-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/built-by-niki-vs-tnt-staging/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-hayes-and-co-interiors/', '/compare/companies/built-by-niki-vs-tnt-staging/')

reviewed_dates[ORIGIN + '/compare/the-design-bar-interiors-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-rae-rockwell-studio/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/lush-living-designs-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-rae-rockwell-studio/', '/compare/companies/lush-living-designs-vs-built-by-niki/')

reviewed_dates[ORIGIN + '/compare/belo-home-styling-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-upliving-design/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/built-by-niki-vs-hayes-and-co-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-upliving-design/', '/compare/companies/built-by-niki-vs-hayes-and-co-interiors/')

reviewed_dates[ORIGIN + '/compare/tiffanys-design-co-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-ellas-design-studio/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/erica-ooh-designs-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-ellas-design-studio/', '/compare/companies/erica-ooh-designs-vs-built-by-niki/')

reviewed_dates[ORIGIN + '/alternatives/navilize-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-the-rentals-design-desk/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/built-by-niki-vs-furlow-stays/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-the-rentals-design-desk/', '/compare/companies/built-by-niki-vs-furlow-stays/')

reviewed_dates[ORIGIN + '/compare/companies/rankin-design-vs-furlow-stays/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/rankin-design-vs-furlow-stays/',)

reviewed_dates[ORIGIN + '/alternatives/bell-jar-designs-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/navilize-vs-tnt-staging/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bell-jar-designs-vs-bnbready-rooms/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/bell-jar-designs-alternative/', '/compare/companies/navilize-vs-tnt-staging/', '/compare/companies/bell-jar-designs-vs-bnbready-rooms/')

reviewed_dates[ORIGIN + '/compare/anna-le-pley-taylor-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/fulhaus-vs-awning/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/blue-olive-property-vs-bnbready-rooms/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/fulhaus-vs-awning/', '/compare/companies/blue-olive-property-vs-bnbready-rooms/')

reviewed_dates[ORIGIN + '/compare/maukaa-interior-design-studio-pricing/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/envision-staging-design-vs-designed-by-ash/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-furlow-stays/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-furlow-stays/',)

reviewed_dates[ORIGIN + '/alternatives/foundhomeco-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/staystyled-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-hayes-and-co-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-hayes-and-co-interiors/',)

reviewed_dates[ORIGIN + '/alternatives/pineapple-coast-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/maukaa-interior-design-studio-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-lush-living-designs/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-lush-living-designs/',)

reviewed_dates[ORIGIN + '/alternatives/mg-interiors-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/yellowwood-atelier-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-studio-host/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-studio-host/',)

reviewed_dates[ORIGIN + '/alternatives/magic-interiors-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/belo-home-styling-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-spruced-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-spruced-design-studio/',)

reviewed_dates[ORIGIN + '/alternatives/plan-it-ink-style-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/designs-to-amaze-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-tnt-staging/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-tnt-staging/',)

reviewed_dates[ORIGIN + '/alternatives/chady-property-management-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/rae-rockwell-studio-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-yellowwood-atelier/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-yellowwood-atelier/',)

reviewed_dates[ORIGIN + '/alternatives/erica-ooh-designs-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/happy-place-interiors-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-chady-property-management/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-chady-property-management/',)

reviewed_dates[ORIGIN + '/alternatives/j-squared-home-designs-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/moxie-and-co-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/designs-to-amaze-vs-doorstep-furnishing/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/designs-to-amaze-vs-doorstep-furnishing/',)

reviewed_dates[ORIGIN + '/alternatives/sensible-redesign-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/studio-melencion-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-designs-by-lren/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/sensible-redesign-alternative/', '/alternatives/studio-melencion-alternative/', '/compare/companies/bnbready-rooms-vs-designs-by-lren/')

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-sensible-redesign/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/alternatives/schieck-spaces-alternative/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-plan-it-ink-style/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-sensible-redesign/', '/alternatives/schieck-spaces-alternative/', '/compare/companies/bnbready-rooms-vs-plan-it-ink-style/')

reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-euphoria-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-euphoria-interiors/',)

reviewed_dates[ORIGIN + '/alternatives/paper-and-onyx-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/paper-and-onyx-alternative/',)

reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-selah-collective/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-selah-collective/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-studio-melencion/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-studio-melencion/',)

reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-curated-designs-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-curated-designs-studio/',)

reviewed_dates[ORIGIN + '/compare/best-airbnb-furniture-packages/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/design-vision-studio-vs-extra-nest/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/laurie-mattson-interiors-vs-gio-design-company/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-colormybnb/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/vacay-rental-design-vs-turnkey-bnb-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/navilize-vs-joseph-ellen-designs/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/on-design-interiors-vs-laurie-mattson-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/the-nested-company-vs-toile-oak-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/the-nested-company-vs-laurie-mattson-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-designed-by-ash/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-acm-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/moxie-and-co-vs-enchanted-home-studio/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/sol-vibe-design-vs-laurie-mattson-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/colormybnb-vs-selah-collective/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/colormybnb-vs-chady-property-management/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-rankin-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/gio-design-company-vs-rankin-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/gio-design-company-vs-designs-to-amaze/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-gio-design-company/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-happy-place-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-moxie-and-co/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-staystyled/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/the-design-bar-interiors-vs-selah-collective/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/on-design-interiors-vs-rae-rockwell-studio/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-acm-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/happy-place-interiors-vs-moxie-and-co/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/envision-staging-design-vs-design-vision-studio/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/foundhomeco-vs-fl-vacation-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/resources/guides/five-bedroom-airbnb-furnishing-package/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/resources/guides/six-bedroom-airbnb-furnishing-package/'] = '2026-12-12'
new_canonical_paths += ('/compare/best-airbnb-furniture-packages/',)

reviewed_dates[ORIGIN + '/faq/pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/guides/landed-furnishing-cost/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/markets/jupiter-fl.html'] = '2026-12-11'

reviewed_dates[ORIGIN + '/alternatives/studio-host-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/studio-host-alternative/',)
reviewed_dates[ORIGIN + '/compare/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/alternatives/greylyn-wayne-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/greylyn-wayne-alternative/',)

reviewed_dates[ORIGIN + '/resources/guides/two-bedroom-airbnb-furnishing-package/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/alternatives/toscano-interiors-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/toscano-interiors-alternative/',)

reviewed_dates[ORIGIN + '/alternatives/tnt-staging-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/tnt-staging-alternative/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-furnish4stay/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-furnish4stay/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-spruced-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-spruced-design-studio/',)

reviewed_dates[ORIGIN + '/blog/airbnb-guest-bedroom-ideas-2026/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-balcony-ideas-2026/'] = '2026-12-11'

reviewed_dates[ORIGIN + '/alternatives/str-launch-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/str-launch-alternative/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-designs-by-lren/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-designs-by-lren/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-rank-one-stays/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-rank-one-stays/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-toscano-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-toscano-interiors/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-schieck-spaces/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-schieck-spaces/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-interiors-by-studio-a/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-interiors-by-studio-a/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-happy-place-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-happy-place-interiors/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-paper-and-onyx/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-paper-and-onyx/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-toscano-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-toscano-interiors/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-greylyn-wayne/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-greylyn-wayne/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-studio-host/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-studio-host/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-chill-hut-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-chill-hut-design/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-anna-le-pley-taylor/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-anna-le-pley-taylor/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-jennifer-faris-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-jennifer-faris-interiors/',)
reviewed_dates[ORIGIN + '/alternatives/furlow-stays-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/furlow-stays-alternative/',)

reviewed_dates[ORIGIN + '/alternatives/spruced-design-studio-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/spruced-design-studio-alternative/',)
reviewed_dates[ORIGIN + '/alternatives/designs-by-lren-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/designs-by-lren-alternative/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-tnt-staging/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-tnt-staging/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-str-launch/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-str-launch/',)

reviewed_dates[ORIGIN + '/alternatives/rank-one-stays-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/rank-one-stays-alternative/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-hayes-and-co-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-hayes-and-co-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-drift-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-drift-interiors/',)

reviewed_dates[ORIGIN + '/markets/bradenton-fl.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/davenport-fl.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-blue-olive-property/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-blue-olive-property/',)
reviewed_dates[ORIGIN + '/markets/branson-mo.html'] = '2026-12-11'

reviewed_dates[ORIGIN + '/markets/breckenridge-co.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/fredericksburg-tx.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/hilton-head-sc.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-keeper-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-keeper-design-studio/',)

reviewed_dates[ORIGIN + '/markets/florida-keys.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/key-west-fl.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-blue-beetle-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-blue-beetle-interiors/',)
reviewed_dates[ORIGIN + '/markets/mammoth-lakes-ca.html'] = '2026-12-11'

reviewed_dates[ORIGIN + '/markets/marthas-vineyard-ma.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/moab-ut.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/napa-valley-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/outer-banks-nc.html'] = '2026-12-11'

reviewed_dates[ORIGIN + '/markets/panama-city-beach-fl.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/pigeon-forge-tn.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/poconos-pa.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/smoky-mountains-tn.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/wisconsin-dells-wi.html'] = '2026-12-11'

reviewed_dates[ORIGIN + '/markets/bar-harbor-me.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/lake-tahoe-ca.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/steamboat-springs-co.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/whitefish-mt.html'] = '2026-12-11'

reviewed_dates[ORIGIN + '/alternatives/jennifer-faris-interiors-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/jennifer-faris-interiors-alternative/',)
reviewed_dates[ORIGIN + '/alternatives/chill-hut-design-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/chill-hut-design-alternative/',)
reviewed_dates[ORIGIN + '/alternatives/drift-interiors-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/drift-interiors-alternative/',)

reviewed_dates[ORIGIN + '/alternatives/design-intervention-alternative/'] = '2026-12-12'
new_canonical_paths += ('/alternatives/design-intervention-alternative/',)

reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-madisyn-b-interior-design/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-madisyn-b-interior-design/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-surge/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-surge/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-the-nested-company/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-the-nested-company/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-navilize/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-navilize/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-toile-oak-interiors/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-toile-oak-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-schieck-spaces/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-schieck-spaces/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-greylyn-wayne/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-greylyn-wayne/',)
reviewed_dates[ORIGIN + '/compare/companies/belo-home-styling-vs-bnbready-rooms/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/belo-home-styling-vs-bnbready-rooms/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-interiors-by-studio-a/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-interiors-by-studio-a/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-joseph-ellen-designs/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-joseph-ellen-designs/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-parklin-interiors/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-parklin-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-toscano-interiors/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-toscano-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-well-hosted-design/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-well-hosted-design/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-yellowwood-atelier/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-yellowwood-atelier/',)
reviewed_dates[ORIGIN + '/alternatives/bnbready-rooms-alternative/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bee-setups-vs-hostgpo/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-hostgpo/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/acm-interiors-vs-fulhaus/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/the-nested-company-vs-gio-design-company/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/the-design-bar-interiors-vs-designed-by-ash/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-toile-oak-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/reviews/str-design-solutions-reviews/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-gio-design-company/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/the-nested-company-vs-extra-nest/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-fulhaus/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/laurie-mattson-interiors-vs-designed-by-ash/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/happy-place-interiors-vs-upliving-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-navilize/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bella-palazzo-vs-milan-premier-realty/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bee-setups-vs-madisyn-b-interior-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/vacay-rental-design-vs-fl-vacation-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/michael-interieurs-vs-gio-design-company/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/gio-design-company-vs-milan-premier-realty/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/turnkey-bnb-design-vs-fl-vacation-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/on-design-interiors-vs-the-design-bar-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/joseph-ellen-designs-vs-chady-property-management/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/gio-design-company-vs-moxie-and-co/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bella-palazzo-vs-chady-property-management/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-designed-by-ash/'] = '2026-12-12'


reviewed_dates[ORIGIN + '/compare/companies/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/alternatives/str-design-companies/'] = '2026-12-15'

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-lush-living-designs/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-lush-living-designs/',)

reviewed_dates[ORIGIN + '/alternatives/keeper-design-studio-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/keeper-design-studio-alternative/',)
reviewed_dates[ORIGIN + '/alternatives/hayes-and-co-interiors-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/hayes-and-co-interiors-alternative/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-furlow-stays/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-furlow-stays/',)
reviewed_dates[ORIGIN + '/alternatives/lush-living-designs-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/lush-living-designs-alternative/',)

reviewed_dates[ORIGIN + '/alternatives/interiors-by-studio-a-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/interiors-by-studio-a-alternative/',)
reviewed_dates[ORIGIN + '/alternatives/anna-le-pley-taylor-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/anna-le-pley-taylor-alternative/',)
reviewed_dates[ORIGIN + '/alternatives/blue-olive-property-alternative/'] = '2026-12-11'
new_canonical_paths += ('/alternatives/blue-olive-property-alternative/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-navilize/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-navilize/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-vacay-rental-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-vacay-rental-design/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-upliving-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-upliving-design/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-staystyled/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-staystyled/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-bella-palazzo/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-bella-palazzo/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-curated-designs-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-curated-designs-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-turnkey-bnb-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-turnkey-bnb-design/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-colormybnb/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-colormybnb/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-tiffanys-design-co/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-tiffanys-design-co/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-enchanted-home-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-enchanted-home-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-envision-staging-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-envision-staging-design/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-plan-it-ink-style/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-plan-it-ink-style/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-michael-interieurs/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-michael-interieurs/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-mg-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-mg-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-rae-rockwell-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-rae-rockwell-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-pineapple-coast/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-pineapple-coast/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-happy-place-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-happy-place-interiors/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-rankin-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-rankin-design/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-belo-home-styling/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-belo-home-styling/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-design-vision-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-design-vision-studio/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-designed-by-ash/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-designed-by-ash/',)

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-euphoria-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-euphoria-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-laurie-mattson-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-laurie-mattson-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-madisyn-b-interior-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-madisyn-b-interior-design/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-the-design-bar-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-the-design-bar-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-the-nested-company/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-the-nested-company/',)

reviewed_dates[ORIGIN + '/compare/companies/becky-jones-vs-on-design-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/becky-jones-vs-on-design-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/moxie-and-co-vs-parklin-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/moxie-and-co-vs-parklin-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/vacay-rental-design-vs-envision-staging-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/vacay-rental-design-vs-envision-staging-design/',)
reviewed_dates[ORIGIN + '/compare/companies/vacay-rental-design-vs-str-launch/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/vacay-rental-design-vs-str-launch/',)

reviewed_dates[ORIGIN + '/compare/companies/magic-interiors-vs-greylyn-wayne/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/magic-interiors-vs-greylyn-wayne/',)
reviewed_dates[ORIGIN + '/compare/companies/rankin-design-vs-selah-collective/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/rankin-design-vs-selah-collective/',)
reviewed_dates[ORIGIN + '/compare/companies/belo-home-styling-vs-well-hosted-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/belo-home-styling-vs-well-hosted-design/',)
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-foundhomeco/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/showplace-vs-foundhomeco/',)

reviewed_dates[ORIGIN + '/compare/companies/well-hosted-design-vs-mg-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/well-hosted-design-vs-mg-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/madisyn-b-interior-design-vs-studio-melencion/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/madisyn-b-interior-design-vs-studio-melencion/',)
reviewed_dates[ORIGIN + '/compare/companies/well-hosted-design-vs-furnishr/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/well-hosted-design-vs-furnishr/',)
reviewed_dates[ORIGIN + '/compare/companies/michael-interieurs-vs-bella-palazzo/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/michael-interieurs-vs-bella-palazzo/',)

reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-belo-home-styling/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/showplace-vs-belo-home-styling/',)
reviewed_dates[ORIGIN + '/compare/companies/colormybnb-vs-hayes-and-co-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/colormybnb-vs-hayes-and-co-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/turnkey-bnb-design-vs-fulhaus/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/turnkey-bnb-design-vs-fulhaus/',)
reviewed_dates[ORIGIN + '/compare/companies/upliving-design-vs-mayker-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/upliving-design-vs-mayker-interiors/',)

reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-mayker-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/str-refresh-vs-mayker-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/happy-place-interiors-vs-str-design-lab/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/happy-place-interiors-vs-str-design-lab/',)
reviewed_dates[ORIGIN + '/compare/companies/laurie-mattson-interiors-vs-furnish4stay/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/laurie-mattson-interiors-vs-furnish4stay/',)
reviewed_dates[ORIGIN + '/compare/companies/acm-interiors-vs-moxie-and-co/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/acm-interiors-vs-moxie-and-co/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-anna-le-pley-taylor/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-anna-le-pley-taylor/',)
reviewed_dates[ORIGIN + '/compare/companies/curated-designs-studio-vs-navilize/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/curated-designs-studio-vs-navilize/',)
reviewed_dates[ORIGIN + '/compare/companies/turnkey-bnb-design-vs-moxie-and-co/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/turnkey-bnb-design-vs-moxie-and-co/',)
reviewed_dates[ORIGIN + '/compare/companies/happy-place-interiors-vs-enchanted-home-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/happy-place-interiors-vs-enchanted-home-studio/',)

reviewed_dates[ORIGIN + '/compare/companies/acm-interiors-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/acm-interiors-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/amenistays-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/bee-setups-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/bee-setups-vs-maukaa-interior-design-studio/',)

reviewed_dates[ORIGIN + '/compare/companies/becky-jones-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/becky-jones-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/belo-home-styling-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/belo-home-styling-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/curated-designs-studio-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/curated-designs-studio-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/erica-ooh-designs-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/erica-ooh-designs-vs-maukaa-interior-design-studio/',)

reviewed_dates[ORIGIN + '/compare/companies/foundhomeco-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/foundhomeco-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/furnishr-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/hostgpo-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/j-squared-home-designs-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/j-squared-home-designs-vs-maukaa-interior-design-studio/',)

reviewed_dates[ORIGIN + '/compare/companies/laurie-mattson-interiors-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/laurie-mattson-interiors-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/madisyn-b-interior-design-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/madisyn-b-interior-design-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/magic-interiors-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/magic-interiors-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-awning/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-awning/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-azure-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-azure-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-bell-jar-designs/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-bell-jar-designs/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-bella-palazzo/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-bella-palazzo/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-blue-beetle-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-blue-beetle-interiors/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-blue-olive-property/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-blue-olive-property/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-built-by-niki/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-built-by-niki/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-chady-property-management/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-chady-property-management/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-chill-hut-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-chill-hut-design/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-colormybnb/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-colormybnb/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-design-vision-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-design-vision-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-designed-by-ash/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-designed-by-ash/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-designs-by-lren/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-designs-by-lren/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-designs-to-amaze/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-designs-to-amaze/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-drift-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-drift-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-enchanted-home-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-enchanted-home-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-envision-staging-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-envision-staging-design/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-euphoria-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-euphoria-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-extra-nest/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-extra-nest/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-fl-vacation-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-fl-vacation-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-fulhaus/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-fulhaus/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-furlow-stays/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-furlow-stays/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-furnish4stay/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-furnish4stay/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-gio-design-company/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-gio-design-company/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-greylyn-wayne/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-greylyn-wayne/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-happy-place-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-happy-place-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-hayes-and-co-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-hayes-and-co-interiors/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-interiors-by-studio-a/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-interiors-by-studio-a/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-jennifer-faris-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-jennifer-faris-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-joseph-ellen-designs/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-joseph-ellen-designs/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-keeper-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-keeper-design-studio/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-lush-living-designs/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-lush-living-designs/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-mayker-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-mayker-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-mg-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-mg-interiors/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-milan-premier-realty/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-milan-premier-realty/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-navilize/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-navilize/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-paper-and-onyx/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-paper-and-onyx/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-parklin-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-parklin-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-pineapple-coast/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-pineapple-coast/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-plan-it-ink-style/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-plan-it-ink-style/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-rae-rockwell-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-rae-rockwell-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-rank-one-stays/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-rank-one-stays/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-rankin-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-rankin-design/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-schieck-spaces/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-schieck-spaces/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-selah-collective/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-selah-collective/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-sensible-redesign/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-sensible-redesign/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-spruced-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-spruced-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-staystyled/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-staystyled/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-str-design-lab/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-str-design-lab/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-str-launch/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-str-launch/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-studio-host/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-studio-host/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-studio-melencion/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-studio-melencion/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-surge/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-surge/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-the-design-bar-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-the-design-bar-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/the-nested-company-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/the-nested-company-vs-maukaa-interior-design-studio/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-tnt-staging/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-tnt-staging/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-toscano-interiors/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-toscano-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-upliving-design/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-upliving-design/',)

reviewed_dates[ORIGIN + '/compare/companies/maukaa-interior-design-studio-vs-yellowwood-atelier/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/maukaa-interior-design-studio-vs-yellowwood-atelier/',)
reviewed_dates[ORIGIN + '/compare/companies/michael-interieurs-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/michael-interieurs-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/minoan-vs-maukaa-interior-design-studio/',)

reviewed_dates[ORIGIN + '/compare/companies/on-design-interiors-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/on-design-interiors-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/showplace-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/sol-vibe-design-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/sol-vibe-design-vs-maukaa-interior-design-studio/',)

reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/somerled-designs-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/str-cribs-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/str-refresh-vs-maukaa-interior-design-studio/',)

reviewed_dates[ORIGIN + '/compare/companies/tiffanys-design-co-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/tiffanys-design-co-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/toile-oak-interiors-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/toile-oak-interiors-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/turnkey-bnb-design-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/turnkey-bnb-design-vs-maukaa-interior-design-studio/',)

reviewed_dates[ORIGIN + '/compare/companies/vacay-rental-design-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/vacay-rental-design-vs-maukaa-interior-design-studio/',)
reviewed_dates[ORIGIN + '/compare/companies/well-hosted-design-vs-maukaa-interior-design-studio/'] = '2026-12-11'
new_canonical_paths += ('/compare/companies/well-hosted-design-vs-maukaa-interior-design-studio/',)

reviewed_dates[ORIGIN + '/blog/airbnb-furniture-assembly-installation.html'] = '2026-12-11'
new_canonical_paths += ('/blog/airbnb-furniture-assembly-installation.html',)

reviewed_dates[ORIGIN + '/resources/rental-furnishing-quote-normalization/'] = '2026-12-11'
new_canonical_paths += ('/resources/rental-furnishing-quote-normalization/',)

reviewed_dates[ORIGIN + '/blog/airbnb-guest-bedroom-design.html'] = '2026-12-11'
new_canonical_paths += ('/blog/airbnb-guest-bedroom-design.html',)

reviewed_dates[ORIGIN + '/compare/mybnbdesign-vs-wayfair-furniture-package.html'] = '2026-12-11'
new_canonical_paths += ('/compare/mybnbdesign-vs-wayfair-furniture-package.html',)

reviewed_dates[ORIGIN + '/compare/mybnbdesign-vs-ikea-airbnb.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-furnishing-gatlinburg/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-furnishing-service-wisconsin-dells/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-design-service-poconos/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-designer-nashville/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-designer-savannah/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-staging-company-hilton-head/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-design-service-miami/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-furnishing-company-big-bear/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-furnishing-service-mammoth-lakes/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-furnishing-company-lake-george/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-staging-orlando/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-design-company-phoenix/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-interior-design-san-diego/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-furnishing-company-denver/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-designer-san-antonio/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-design-studio-new-orleans/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-staging-service-moab/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-staging-cape-cod/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-interior-design-sedona/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-designer-lake-tahoe/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-furnishing-company-panama-city-beach/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-design-charleston/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-furnishing-service-park-city/'] = '2026-12-11'
new_canonical_paths += (
    '/compare/companies/str-refresh-vs-hayes-and-co-interiors/',
    '/compare/companies/magic-interiors-vs-schieck-spaces/',
)
new_canonical_paths += ('/compare/companies/acm-interiors-vs-furlow-stays/', '/compare/companies/staystyled-vs-navilize/', '/compare/companies/milan-premier-realty-vs-interiors-by-studio-a/')
new_canonical_paths += ('/compare/companies/erica-ooh-designs-vs-toscano-interiors/', '/compare/companies/madisyn-b-interior-design-vs-chill-hut-design/', '/compare/companies/surge-vs-spruced-design-studio/')
new_canonical_paths += ('/compare/companies/yellowwood-atelier-vs-blue-beetle-interiors/', '/compare/companies/staystyled-vs-enchanted-home-studio/', '/compare/companies/enchanted-home-studio-vs-extra-nest/')
reviewed_dates[ORIGIN + '/compare/companies/yellowwood-atelier-vs-blue-beetle-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/staystyled-vs-enchanted-home-studio/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/enchanted-home-studio-vs-extra-nest/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/erica-ooh-designs-vs-toscano-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/madisyn-b-interior-design-vs-chill-hut-design/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/surge-vs-spruced-design-studio/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/acm-interiors-vs-furlow-stays/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/staystyled-vs-navilize/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/milan-premier-realty-vs-interiors-by-studio-a/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-hayes-and-co-interiors/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/magic-interiors-vs-schieck-spaces/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/resources/rental-furniture-substitution-approval/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/resources/guides/substitution-approval-gates/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-rankin-design/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-staging-service-whitefish/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-staging-service-hawaii-big-island/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-design-service-smoky-mountains/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-designer-martha-s-vineyard/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-staging-company-clearwater/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-design-company-maui/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-furnishing-pigeon-forge/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-design-studio-napa-valley/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-designer-steamboat-springs/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-staging-key-west/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-interior-designer-gulf-shores/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-design-studio-kissimmee/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-design-scottsdale/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-staging-service-asheville/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-design-branson/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/vacation-rental-furnishing-bend/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-interior-designer-outer-banks/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-designer-joshua-tree/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-design-company-myrtle-beach/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/str-design-studio-fredericksburg/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-design-service-breckenridge/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-interior-design-service-bar-harbor/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-design-company-destin/'] = '2026-12-11'
reviewed_dates[ORIGIN + '/blog/airbnb-cabin-designer-broken-bow/'] = '2026-12-11'
new_canonical_paths += ('/compare/mybnbdesign-vs-ikea-airbnb.html',)

new_canonical_paths += ('/markets/orange-beach-al.html', '/markets/palm-springs-ca.html')
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/orange-beach-al.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/palm-springs-ca.html'] = '2026-12-12'

new_canonical_paths += ('/markets/indio-ca.html', '/markets/palm-desert-ca.html')
reviewed_dates[ORIGIN + '/markets/indio-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/palm-desert-ca.html'] = '2026-12-12'

new_canonical_paths += ('/markets/heber-city-ut.html', '/markets/truckee-ca.html')
reviewed_dates[ORIGIN + '/markets/heber-city-ut.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/truckee-ca.html'] = '2026-12-12'

new_canonical_paths += ('/markets/fountain-hills-az.html', '/markets/flagstaff-az.html')
reviewed_dates[ORIGIN + '/markets/fountain-hills-az.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/flagstaff-az.html'] = '2026-12-12'

new_canonical_paths += ('/markets/lake-harmony-pa.html', '/markets/jim-thorpe-pa.html')
reviewed_dates[ORIGIN + '/markets/lake-harmony-pa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/jim-thorpe-pa.html'] = '2026-12-12'

new_canonical_paths += ('/markets/canyon-lake-tx.html', '/markets/wimberley-tx.html')
reviewed_dates[ORIGIN + '/markets/canyon-lake-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/wimberley-tx.html'] = '2026-12-12'

new_canonical_paths += ('/markets/tybee-island-ga.html', '/markets/st-simons-island-ga.html')
reviewed_dates[ORIGIN + '/markets/tybee-island-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/st-simons-island-ga.html'] = '2026-12-12'

new_canonical_paths += ('/markets/village-of-oak-creek-az.html', '/markets/cottonwood-az.html')
reviewed_dates[ORIGIN + '/markets/village-of-oak-creek-az.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/cottonwood-az.html'] = '2026-12-12'

new_canonical_paths += ('/markets/sevierville-tn.html', '/markets/townsend-tn.html')
reviewed_dates[ORIGIN + '/markets/sevierville-tn.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/townsend-tn.html'] = '2026-12-12'

new_canonical_paths += ('/markets/st-augustine-fl.html', '/markets/st-augustine-beach-fl.html')
reviewed_dates[ORIGIN + '/markets/st-augustine-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/st-augustine-beach-fl.html'] = '2026-12-12'

new_canonical_paths += ('/markets/indian-rocks-beach-fl.html', '/markets/treasure-island-fl.html')
reviewed_dates[ORIGIN + '/markets/indian-rocks-beach-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/treasure-island-fl.html'] = '2026-12-12'

new_canonical_paths += ('/markets/wrightsville-beach-nc.html', '/markets/carolina-beach-nc.html')
reviewed_dates[ORIGIN + '/markets/wrightsville-beach-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/carolina-beach-nc.html'] = '2026-12-12'

new_canonical_paths += ('/compare/design-intervention-pricing/', '/compare/companies/mybnbdesign-vs-design-intervention/')
reviewed_dates[ORIGIN + '/compare/design-intervention-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-design-intervention/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/designs-by-lren-vs-doorstep-furnishing/', '/compare/companies/bnbready-rooms-vs-schieck-spaces/', '/compare/companies/chady-property-management-vs-doorstep-furnishing/')
reviewed_dates[ORIGIN + '/compare/companies/designs-by-lren-vs-doorstep-furnishing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-schieck-spaces/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/chady-property-management-vs-doorstep-furnishing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-rae-rockwell-studio/', '/compare/companies/bnbready-rooms-vs-tiffanys-design-co/', '/compare/companies/curated-designs-studio-vs-doorstep-furnishing/')
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-rae-rockwell-studio/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-tiffanys-design-co/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/curated-designs-studio-vs-doorstep-furnishing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-navilize/', '/compare/companies/doorstep-furnishing-vs-tiffanys-design-co/', '/compare/companies/blue-olive-property-vs-doorstep-furnishing/')
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-navilize/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-tiffanys-design-co/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/blue-olive-property-vs-doorstep-furnishing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-upliving-design/', '/compare/companies/doorstep-furnishing-vs-greylyn-wayne/', '/compare/companies/doorstep-furnishing-vs-joseph-ellen-designs/')
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-upliving-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-greylyn-wayne/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-joseph-ellen-designs/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/bnbready-rooms-vs-sensible-redesign/', '/compare/companies/bnbready-rooms-vs-milan-premier-realty/', '/compare/companies/chill-hut-design-vs-doorstep-furnishing/')
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-milan-premier-realty/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/chill-hut-design-vs-doorstep-furnishing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-interiors-by-studio-a/', '/compare/companies/doorstep-furnishing-vs-plan-it-ink-style/', '/compare/companies/doorstep-furnishing-vs-euphoria-interiors/')
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-interiors-by-studio-a/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-plan-it-ink-style/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-euphoria-interiors/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-magic-interiors/', '/compare/companies/doorstep-furnishing-vs-milan-premier-realty/', '/compare/companies/doorstep-furnishing-vs-studio-melencion/')
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-magic-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-milan-premier-realty/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-studio-melencion/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-sensible-redesign/', '/compare/companies/bnbready-rooms-vs-maukaa-interior-design-studio/', '/compare/companies/doorstep-furnishing-vs-maukaa-interior-design-studio/')
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-maukaa-interior-design-studio/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-maukaa-interior-design-studio/'] = '2026-12-12'

new_canonical_paths += ('/markets/kure-beach-nc.html', '/markets/surf-city-nc.html', '/markets/oak-island-nc.html')
reviewed_dates[ORIGIN + '/markets/kure-beach-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/surf-city-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/oak-island-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/topsail-beach-nc.html', '/markets/holden-beach-nc.html', '/markets/ocean-isle-beach-nc.html')
reviewed_dates[ORIGIN + '/markets/topsail-beach-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/holden-beach-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/ocean-isle-beach-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/north-topsail-beach-nc.html', '/markets/sunset-beach-nc.html', '/markets/southport-nc.html')
reviewed_dates[ORIGIN + '/markets/north-topsail-beach-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/sunset-beach-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/southport-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/bald-head-island-nc.html', '/markets/emerald-isle-nc.html', '/markets/atlantic-beach-nc.html')
reviewed_dates[ORIGIN + '/markets/bald-head-island-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/emerald-isle-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/atlantic-beach-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/caswell-beach-nc.html', '/markets/beaufort-nc.html', '/markets/morehead-city-nc.html')
reviewed_dates[ORIGIN + '/markets/caswell-beach-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/beaufort-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/morehead-city-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/pine-knoll-shores-nc.html', '/markets/new-bern-nc.html', '/markets/swansboro-nc.html')
reviewed_dates[ORIGIN + '/markets/pine-knoll-shores-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/new-bern-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/swansboro-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/ocracoke-nc.html', '/markets/nags-head-nc.html', '/markets/duck-nc.html')
reviewed_dates[ORIGIN + '/markets/ocracoke-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/nags-head-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/duck-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/manteo-nc.html', '/markets/kitty-hawk-nc.html', '/markets/harkers-island-nc.html')
reviewed_dates[ORIGIN + '/markets/manteo-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/kitty-hawk-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/harkers-island-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/corolla-nc.html', '/markets/kill-devil-hills-nc.html', '/markets/southern-shores-nc.html')
reviewed_dates[ORIGIN + '/markets/corolla-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/kill-devil-hills-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/southern-shores-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/rodanthe-nc.html', '/markets/avon-nc.html', '/markets/buxton-nc.html')
reviewed_dates[ORIGIN + '/markets/rodanthe-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/avon-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/buxton-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/hatteras-nc.html', '/markets/frisco-nc.html', '/markets/salvo-nc.html')
reviewed_dates[ORIGIN + '/markets/hatteras-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/frisco-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/salvo-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/carova-nc.html', '/markets/edenton-nc.html', '/markets/elizabeth-city-nc.html')
reviewed_dates[ORIGIN + '/markets/carova-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/edenton-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/elizabeth-city-nc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/folly-beach-sc.html', '/markets/kiawah-island-sc.html', '/markets/bluffton-sc.html')
reviewed_dates[ORIGIN + '/markets/folly-beach-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/kiawah-island-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/bluffton-sc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/isle-of-palms-sc.html', '/markets/surfside-beach-sc.html', '/markets/murrells-inlet-sc.html')
reviewed_dates[ORIGIN + '/markets/isle-of-palms-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/surfside-beach-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/murrells-inlet-sc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/beaufort-sc.html', '/markets/mount-pleasant-sc.html', '/markets/edisto-beach-sc.html')
reviewed_dates[ORIGIN + '/markets/beaufort-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/mount-pleasant-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/edisto-beach-sc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/greenville-sc.html', '/markets/pawleys-island-sc.html', '/markets/summerville-sc.html')
reviewed_dates[ORIGIN + '/markets/greenville-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/pawleys-island-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/summerville-sc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/spartanburg-sc.html', '/markets/rock-hill-sc.html', '/markets/north-myrtle-beach-sc.html')
reviewed_dates[ORIGIN + '/markets/spartanburg-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/rock-hill-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/north-myrtle-beach-sc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/georgetown-sc.html', '/markets/north-augusta-sc.html', '/markets/aiken-sc.html')
reviewed_dates[ORIGIN + '/markets/georgetown-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/north-augusta-sc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/aiken-sc.html'] = '2026-12-12'

new_canonical_paths += ('/markets/jekyll-island-ga.html', '/markets/brunswick-ga.html', '/markets/st-marys-ga.html')
reviewed_dates[ORIGIN + '/markets/jekyll-island-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/brunswick-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/st-marys-ga.html'] = '2026-12-12'

new_canonical_paths += ('/markets/blue-ridge-ga.html', '/markets/marietta-ga.html', '/markets/gainesville-ga.html')
reviewed_dates[ORIGIN + '/markets/blue-ridge-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/marietta-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/gainesville-ga.html'] = '2026-12-12'

new_canonical_paths += ('/markets/ellijay-ga.html', '/markets/dahlonega-ga.html', '/markets/helen-ga.html')
reviewed_dates[ORIGIN + '/markets/ellijay-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/dahlonega-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/helen-ga.html'] = '2026-12-12'

reviewed_dates[ORIGIN + '/resources/guides/studio-airbnb-furnishing-package/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/resources/guides/one-bedroom-airbnb-furnishing-package/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/resources/guides/three-bedroom-airbnb-furnishing-package/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/resources/guides/four-bedroom-airbnb-furnishing-package/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-anna-le-pley-taylor/'] = '2026-12-12'
new_canonical_paths += ('/markets/roswell-ga.html', '/markets/peachtree-city-ga.html', '/markets/carrollton-ga.html')
reviewed_dates[ORIGIN + '/markets/roswell-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/peachtree-city-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/carrollton-ga.html'] = '2026-12-12'

new_canonical_paths += ('/markets/alpharetta-ga.html', '/markets/duluth-ga.html', '/markets/newnan-ga.html')
reviewed_dates[ORIGIN + '/markets/alpharetta-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/duluth-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/newnan-ga.html'] = '2026-12-12'

new_canonical_paths += ('/markets/suwanee-ga.html', '/markets/covington-ga.html', '/markets/griffin-ga.html')
reviewed_dates[ORIGIN + '/markets/suwanee-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/covington-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/griffin-ga.html'] = '2026-12-12'

new_canonical_paths += ('/markets/acworth-ga.html', '/markets/woodstock-ga.html', '/markets/canton-ga.html')
reviewed_dates[ORIGIN + '/markets/acworth-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/woodstock-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/canton-ga.html'] = '2026-12-12'

new_canonical_paths += ('/markets/kennesaw-ga.html', '/markets/rome-ga.html', '/markets/cartersville-ga.html')
reviewed_dates[ORIGIN + '/markets/kennesaw-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/rome-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/cartersville-ga.html'] = '2026-12-12'

new_canonical_paths += ('/compare/mrmvr-pricing/', '/alternatives/mrmvr-alternative/', '/compare/companies/mybnbdesign-vs-mrmvr/')
reviewed_dates[ORIGIN + '/compare/mrmvr-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/alternatives/mrmvr-alternative/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-mrmvr/'] = '2026-12-12'

new_canonical_paths += ('/compare/supreme-interior-design-pricing/', '/alternatives/supreme-interior-design-alternative/', '/compare/companies/mybnbdesign-vs-supreme-interior-design/')
reviewed_dates[ORIGIN + '/compare/supreme-interior-design-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/alternatives/supreme-interior-design-alternative/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-supreme-interior-design/'] = '2026-12-12'

new_canonical_paths += ('/compare/bizae-pricing/', '/alternatives/bizae-alternative/', '/compare/companies/mybnbdesign-vs-bizae/')
reviewed_dates[ORIGIN + '/compare/bizae-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/alternatives/bizae-alternative/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-bizae/'] = '2026-12-12'

new_canonical_paths += ('/markets/dalton-ga.html', '/markets/douglasville-ga.html', '/markets/lithia-springs-ga.html')
reviewed_dates[ORIGIN + '/markets/dalton-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/douglasville-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/lithia-springs-ga.html'] = '2026-12-12'

new_canonical_paths += ('/compare/just-assemble-services-pricing/', '/alternatives/just-assemble-services-alternative/', '/compare/companies/mybnbdesign-vs-just-assemble-services/')
reviewed_dates[ORIGIN + '/compare/just-assemble-services-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/alternatives/just-assemble-services-alternative/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-just-assemble-services/'] = '2026-12-12'

new_canonical_paths += ('/markets/sanford-fl.html', '/markets/winter-garden-fl.html', '/markets/apopka-fl.html')
reviewed_dates[ORIGIN + '/markets/sanford-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/winter-garden-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/apopka-fl.html'] = '2026-12-12'

new_canonical_paths += ('/markets/clermont-fl.html', '/markets/reunion-fl.html', '/markets/retreat-at-championsgate-fl.html')
reviewed_dates[ORIGIN + '/markets/clermont-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/reunion-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/retreat-at-championsgate-fl.html'] = '2026-12-12'

new_canonical_paths += ('/markets/st-cloud-fl.html', '/markets/poinciana-fl.html', '/markets/haines-city-fl.html')
reviewed_dates[ORIGIN + '/markets/st-cloud-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/poinciana-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/haines-city-fl.html'] = '2026-12-12'

new_canonical_paths += ('/markets/ocoee-fl.html', '/markets/altamonte-springs-fl.html', '/markets/lake-mary-fl.html')
reviewed_dates[ORIGIN + '/markets/ocoee-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/altamonte-springs-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/lake-mary-fl.html'] = '2026-12-12'

new_canonical_paths += ('/markets/wesley-chapel-fl.html', '/markets/zephyrhills-fl.html', '/markets/new-port-richey-fl.html')
reviewed_dates[ORIGIN + '/markets/wesley-chapel-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/zephyrhills-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/new-port-richey-fl.html'] = '2026-12-12'

new_canonical_paths += ('/markets/plant-city-fl.html', '/markets/riverview-fl.html', '/markets/brandon-fl.html')
reviewed_dates[ORIGIN + '/markets/plant-city-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/riverview-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/brandon-fl.html'] = '2026-12-12'

new_canonical_paths += ('/markets/daytona-beach-fl.html', '/markets/new-smyrna-beach-fl.html', '/markets/port-orange-fl.html')
reviewed_dates[ORIGIN + '/markets/daytona-beach-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/new-smyrna-beach-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/port-orange-fl.html'] = '2026-12-12'

new_canonical_paths += ('/markets/indian-harbour-beach-fl.html', '/markets/cocoa-fl.html', '/markets/merritt-island-fl.html')
reviewed_dates[ORIGIN + '/markets/indian-harbour-beach-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/cocoa-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/merritt-island-fl.html'] = '2026-12-12'

new_canonical_paths += ('/markets/daytona-beach-shores-fl.html', '/markets/satellite-beach-fl.html', '/markets/fort-myers-beach-fl.html')
reviewed_dates[ORIGIN + '/markets/daytona-beach-shores-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/satellite-beach-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/fort-myers-beach-fl.html'] = '2026-12-12'

new_canonical_paths += ('/markets/bonita-springs-fl.html', '/markets/pine-island-fl.html', '/markets/estero-fl.html')
reviewed_dates[ORIGIN + '/markets/bonita-springs-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/pine-island-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/estero-fl.html'] = '2026-12-12'

reviewed_dates[ORIGIN + '/blog/design-upgrades-pay-themselves-90-days/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/airbnb-full-redesign-vs-targeted-refresh.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/creating-boutique-hotel-vibes-airbnb/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/blog/how-to-choose-furniture-for-vacation-rental/'] = '2026-12-12'

new_canonical_paths += ('/markets/waves-nc.html',)
reviewed_dates[ORIGIN + '/markets/waves-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/general-contractor-furnishing/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/diy-installation-vs-professional-installation/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/design-roadmap/installation-photography-and-launch/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/design-roadmap/procurement-receiving-and-claims/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/design-roadmap/scope-and-provider-selection/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/design-roadmap/landed-budget-and-reserves/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/design-roadmap/measured-layout-and-delivery-access/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/design-roadmap/guest-and-property-brief/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/mybnbdesign-vs-diy-design.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/repairable-vs-lowest-price-furniture/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/refinish-vs-replace-rental-furniture/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-bad-design-costs-you-10k-per-year.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/faq-pricing.html'] = '2026-12-12'

reviewed_dates[ORIGIN + '/resources/guides/replacement-reserve-worksheet/'] = '2026-12-12'

new_canonical_paths += ('/compare/elevated-escapes-design-co-pricing/',)
reviewed_dates[ORIGIN + '/compare/elevated-escapes-design-co-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-12'

new_canonical_paths += ('/alternatives/quill-decor-alternative/',)
reviewed_dates[ORIGIN + '/alternatives/quill-decor-alternative/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/quill-decor-vs-designed-by-ash/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/blog/airbnb-laundry-room-ideas-2026/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-convert-basement-into-an-airbnb/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-convert-attic-into-an-airbnb/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-convert-triplex-into-an-airbnb/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-mountain-cabin-for-airbnb.html'] = '2026-12-12'

new_canonical_paths += ('/alternatives/elevated-escapes-design-co-alternative/', '/alternatives/str-design-haus-alternative/')
reviewed_dates[ORIGIN + '/alternatives/elevated-escapes-design-co-alternative/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/alternatives/str-design-haus-alternative/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/elevated-escapes-design-co-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/virtual-interior-designer/'] = '2026-12-12'

new_canonical_paths += ('/resources/guides/seven-eight-bedroom-airbnb-furnishing-package/',)
reviewed_dates[ORIGIN + '/resources/guides/seven-eight-bedroom-airbnb-furnishing-package/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/resources/guides/six-bedroom-airbnb-furnishing-package/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/airbnb-design-for-duplex-properties/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/airbnb-design-competitive-analysis.html'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/doorstep-furnishing-vs-riley-james-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-riley-james-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/doorstep-furnishing-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/airbnb-design-for-townhouse-properties/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/reviews/bnb-turnkey-reviews/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-farmhouse-for-airbnb.html'] = '2026-12-12'

reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-for-remote-workers/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/blog/how-to-design-urban-loft-for-airbnb.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-for-accessibility/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-cape-cod/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-a-frame-for-airbnb.html'] = '2026-12-12'

reviewed_dates[ORIGIN + '/blog/how-to-design-tiny-home-for-airbnb.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-for-families/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-joshua-tree/'] = '2026-12-12'

new_canonical_paths += ('/markets/green-bay-wi.html', '/markets/fayetteville-ar.html', '/markets/fort-myers-fl.html')
reviewed_dates[ORIGIN + '/markets/green-bay-wi.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/fayetteville-ar.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/fort-myers-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/blog/how-to-design-historic-home-for-airbnb.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-entryway/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-living-room/'] = '2026-12-12'

new_canonical_paths += ('/markets/ogden-ut.html',)
reviewed_dates[ORIGIN + '/markets/ogden-ut.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-themed-airbnb/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-kitchen/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-small-airbnb/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-for-winter-guests/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-outdoor-space-for-rental/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-for-large-groups/'] = '2026-12-12'

new_canonical_paths += ('/markets/sugar-land-tx.html', '/markets/santa-fe-nm.html', '/markets/boulder-co.html')
reviewed_dates[ORIGIN + '/markets/sugar-land-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/santa-fe-nm.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/boulder-co.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/full-refresh-vs-room-by-room-upgrade/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/remote-vs-local-designer/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/individual-vs-bulk-furniture-delivery/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/performance-fabric-vs-leather/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/modular-vs-one-piece-sofa/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/sleeper-sofa-vs-dedicated-bed/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/reviews/winland-designs-reviews/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/reviews/furnishr-reviews/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/reviews/showplace-reviews/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/companies/the-nested-company-vs-michael-interieurs/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-the-design-bar-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-designed-by-ash/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-sol-vibe-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/enchanted-home-studio-vs-designed-by-ash/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/mybnbdesign-vs-pottery-barn-str.html'] = '2026-12-12'

reviewed_dates[ORIGIN + '/reviews/laurie-mattson-interiors-reviews/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-designed-by-ash/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/vacay-rental-design-vs-on-design-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/mybnbdesign-vs-professional-stager.html'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/companies/belo-home-styling-vs-euphoria-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bella-palazzo-vs-plan-it-ink-style/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/laurie-mattson-interiors-vs-envision-staging-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/magic-interiors-vs-turnkey-bnb-design/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/companies/laurie-mattson-interiors-vs-upliving-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/madisyn-b-interior-design-vs-gio-design-company/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/mybnbdesign-vs-local-interior-designer.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/mybnbdesign-vs-target-budget-design.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/mybnbdesign-vs-amazon-furnishing.html'] = '2026-12-12'

reviewed_dates[ORIGIN + '/reviews/surge-reviews/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/reviews/vacay-rental-design-reviews/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/reviews/coveted-haus-reviews/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/reviews/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/reviews/bee-setups-reviews/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/reviews/somerled-designs-reviews/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/reviews/strcribs-reviews/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/alternatives/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-12'

new_canonical_paths += (
    '/compare/companies/colormybnb-vs-awning/',
    '/compare/companies/gio-design-company-vs-parklin-interiors/',
    '/compare/companies/amenistays-vs-furnish4stay/',
)
reviewed_dates[ORIGIN + '/compare/companies/colormybnb-vs-awning/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/gio-design-company-vs-parklin-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-furnish4stay/'] = '2026-12-12'

new_canonical_paths += (
    '/compare/companies/navilize-vs-sensible-redesign/',
    '/compare/companies/showplace-vs-azure-design-studio/',
    '/compare/companies/colormybnb-vs-sensible-redesign/',
)
reviewed_dates[ORIGIN + '/compare/companies/navilize-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-azure-design-studio/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/colormybnb-vs-sensible-redesign/'] = '2026-12-12'

new_canonical_paths += (
    '/compare/companies/staystyled-vs-fulhaus/',
    '/compare/companies/minoan-vs-surge/',
    '/compare/companies/sensible-redesign-vs-furnish4stay/',
)
reviewed_dates[ORIGIN + '/compare/companies/staystyled-vs-fulhaus/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-surge/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/sensible-redesign-vs-furnish4stay/'] = '2026-12-12'

new_canonical_paths += (
    '/compare/companies/hostgpo-vs-joseph-ellen-designs/',
    '/compare/companies/turnkey-bnb-design-vs-surge/',
    '/compare/companies/bee-setups-vs-azure-design-studio/',
)
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-joseph-ellen-designs/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/turnkey-bnb-design-vs-surge/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bee-setups-vs-azure-design-studio/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/companies/azure-design-studio-vs-doorstep-furnishing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bella-palazzo-vs-doorstep-furnishing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-foundhomeco/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-greylyn-wayne/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-happy-place-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-interiors-by-studio-a/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-j-squared-home-designs/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-laurie-mattson-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-madisyn-b-interior-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-maukaa-interior-design-studio/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-on-design-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-rank-one-stays/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-selah-collective/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-the-nested-company/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-toile-oak-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-toscano-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-foundhomeco/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-j-squared-home-designs/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-laurie-mattson-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-on-design-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/doorstep-furnishing-vs-riley-james-interiors/'] = '2026-12-12'

new_canonical_paths += ('/markets/spokane-valley-wa.html', '/markets/lees-summit-mo.html', '/markets/georgetown-tx.html')
reviewed_dates[ORIGIN + '/markets/spokane-valley-wa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/lees-summit-mo.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/georgetown-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/jurupa-valley-ca.html', '/markets/rialto-ca.html', '/markets/brockton-ma.html')
reviewed_dates[ORIGIN + '/markets/jurupa-valley-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/rialto-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/brockton-ma.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/riverside-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/san-bernardino-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/boston-ma.html'] = '2026-12-12'

new_canonical_paths += ('/markets/carmel-in.html', '/markets/dearborn-mi.html', '/markets/west-covina-ca.html', '/markets/yuma-az.html')
reviewed_dates[ORIGIN + '/markets/carmel-in.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/dearborn-mi.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/west-covina-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/yuma-az.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/chico-ca.html', '/markets/el-monte-ca.html', '/markets/sandy-springs-ga.html')
reviewed_dates[ORIGIN + '/markets/chico-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/el-monte-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/sandy-springs-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/renton-wa.html', '/markets/fishers-in.html', '/markets/suffolk-va.html')
reviewed_dates[ORIGIN + '/markets/renton-wa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/fishers-in.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/suffolk-va.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/seattle-wa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/indianapolis-in.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/chesapeake-va.html'] = '2026-12-12'

new_canonical_paths += ('/markets/lynn-ma.html', '/compare/designed-to-book-pricing/')
reviewed_dates[ORIGIN + '/markets/lynn-ma.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/designed-to-book-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-12'

new_canonical_paths += ('/markets/vacaville-ca.html', '/markets/san-mateo-ca.html')
reviewed_dates[ORIGIN + '/markets/vacaville-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/san-mateo-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/south-bend-in.html', '/markets/quincy-ma.html')
reviewed_dates[ORIGIN + '/markets/south-bend-in.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/quincy-ma.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/hesperia-ca.html', '/markets/burbank-ca.html')
reviewed_dates[ORIGIN + '/markets/hesperia-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/burbank-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/wichita-falls-tx.html', '/markets/tracy-ca.html')
reviewed_dates[ORIGIN + '/markets/wichita-falls-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/tracy-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/new-bedford-ma.html', '/markets/el-cajon-ca.html')
reviewed_dates[ORIGIN + '/markets/new-bedford-ma.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/el-cajon-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/albany-ny.html', '/markets/inglewood-ca.html')
reviewed_dates[ORIGIN + '/markets/albany-ny.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/inglewood-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/daly-city-ca.html', '/markets/avondale-az.html')
reviewed_dates[ORIGIN + '/markets/daly-city-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/avondale-az.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/san-angelo-tx.html', '/markets/edmond-ok.html')
reviewed_dates[ORIGIN + '/markets/san-angelo-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/edmond-ok.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/davenport-ia.html', '/markets/deltona-fl.html')
reviewed_dates[ORIGIN + '/markets/davenport-ia.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/deltona-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/longmont-co.html', '/markets/federal-way-wa.html')
reviewed_dates[ORIGIN + '/markets/longmont-co.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/federal-way-wa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/merced-ca.html', '/markets/kenosha-wi.html')
reviewed_dates[ORIGIN + '/markets/merced-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/kenosha-wi.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/plantation-fl.html',)
reviewed_dates[ORIGIN + '/markets/plantation-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/roanoke-va.html', '/markets/sunrise-fl.html')
reviewed_dates[ORIGIN + '/markets/roanoke-va.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/sunrise-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/designed-to-book-vs-hostgpo/', '/compare/companies/designed-to-book-vs-showplace/')
reviewed_dates[ORIGIN + '/compare/companies/designed-to-book-vs-hostgpo/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/designed-to-book-vs-showplace/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-12'

new_canonical_paths += ('/reviews/designed-to-book/', '/alternatives/designed-to-book-alternative/')
reviewed_dates[ORIGIN + '/reviews/designed-to-book/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/alternatives/designed-to-book-alternative/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-12'

new_canonical_paths += ('/markets/temple-tx.html', '/markets/vista-ca.html')
reviewed_dates[ORIGIN + '/markets/temple-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/vista-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/beaverton-or.html', '/markets/yakima-wa.html', '/markets/kirkland-wa.html', '/markets/portsmouth-va.html')
reviewed_dates[ORIGIN + '/markets/beaverton-or.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/yakima-wa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/kirkland-wa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/portsmouth-va.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/manteca-ca.html', '/markets/north-port-fl.html', '/markets/greenville-nc.html', '/markets/bellingham-wa.html')
reviewed_dates[ORIGIN + '/markets/manteca-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/north-port-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/greenville-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/bellingham-wa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/lawrence-ks.html', '/markets/ofallon-mo.html', '/markets/reading-pa.html', '/markets/lehi-ut.html')
reviewed_dates[ORIGIN + '/markets/lawrence-ks.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/ofallon-mo.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/reading-pa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/lehi-ut.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/fall-river-ma.html', '/markets/orem-ut.html', '/markets/san-marcos-ca.html', '/markets/norwalk-ct.html')
reviewed_dates[ORIGIN + '/markets/fall-river-ma.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/orem-ut.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/san-marcos-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/norwalk-ct.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/redding-ca.html', '/markets/hemet-ca.html', '/markets/hoover-al.html', '/markets/livonia-mi.html')
reviewed_dates[ORIGIN + '/markets/redding-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/hemet-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/hoover-al.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/livonia-mi.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/nashua-nh.html', '/markets/sandy-ut.html', '/markets/frederick-md.html', '/markets/bryan-tx.html')
reviewed_dates[ORIGIN + '/markets/nashua-nh.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/sandy-ut.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/frederick-md.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/bryan-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/folsom-ca.html', '/markets/erie-pa.html', '/markets/trenton-nj.html', '/markets/champaign-il.html')
reviewed_dates[ORIGIN + '/markets/folsom-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/erie-pa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/trenton-nj.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/champaign-il.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/leander-tx.html', '/markets/clifton-nj.html', '/markets/fort-smith-ar.html', '/markets/carson-ca.html')
reviewed_dates[ORIGIN + '/markets/leander-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/clifton-nj.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/fort-smith-ar.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/carson-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-hostgpo/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-somerled-designs/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-str-launch/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-awning/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/minoan-vs-str-launch/', '/compare/companies/hostgpo-vs-awning/')

new_canonical_paths += ('/compare/companies/showplace-vs-mayker-interiors/', '/compare/companies/hostgpo-vs-str-design-lab/', '/compare/companies/minoan-vs-toscano-interiors/')
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-mayker-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-str-design-lab/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-toscano-interiors/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/str-cribs-vs-str-launch/', '/compare/companies/hostgpo-vs-studio-host/', '/compare/companies/somerled-designs-vs-designs-by-lren/')
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-str-launch/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-studio-host/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-designs-by-lren/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/showplace-vs-hayes-and-co-interiors/', '/compare/companies/designed-by-ash-vs-awning/', '/compare/companies/awning-vs-str-launch/')
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-hayes-and-co-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/designed-by-ash-vs-awning/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/awning-vs-str-launch/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/somerled-designs-vs-sensible-redesign/', '/compare/companies/furnishr-vs-schieck-spaces/', '/compare/companies/madisyn-b-interior-design-vs-awning/')
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-schieck-spaces/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/madisyn-b-interior-design-vs-awning/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/somerled-designs-vs-hayes-and-co-interiors/', '/compare/companies/sol-vibe-design-vs-str-launch/', '/compare/companies/hostgpo-vs-rank-one-stays/')
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-hayes-and-co-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/sol-vibe-design-vs-str-launch/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-rank-one-stays/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/joseph-ellen-designs-vs-str-launch/', '/compare/companies/gio-design-company-vs-str-launch/', '/compare/companies/hostgpo-vs-hayes-and-co-interiors/')
reviewed_dates[ORIGIN + '/compare/companies/joseph-ellen-designs-vs-str-launch/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/gio-design-company-vs-str-launch/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-hayes-and-co-interiors/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/str-launch-vs-greylyn-wayne/', '/compare/companies/minoan-vs-furlow-stays/', '/compare/companies/showplace-vs-navilize/')
reviewed_dates[ORIGIN + '/compare/companies/str-launch-vs-greylyn-wayne/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-furlow-stays/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-navilize/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/showplace-vs-becky-jones/', '/compare/companies/showplace-vs-staystyled/', '/compare/companies/str-cribs-vs-str-refresh/')
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-becky-jones/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-staystyled/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-str-refresh/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/somerled-designs-vs-curated-designs-studio/', '/compare/companies/amenistays-vs-minoan/', '/compare/companies/str-cribs-vs-bella-palazzo/')
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-curated-designs-studio/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-minoan/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-bella-palazzo/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/michael-interieurs-vs-furnishr/', '/compare/companies/str-cribs-vs-rae-rockwell-studio/', '/compare/companies/minoan-vs-staystyled/')
reviewed_dates[ORIGIN + '/compare/companies/michael-interieurs-vs-furnishr/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-rae-rockwell-studio/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-staystyled/'] = '2026-12-12'

reviewed_dates['https://www.mybnbdesign.com/compare/amenistays-pricing/'] = '2026-12-12'
reviewed_dates['https://www.mybnbdesign.com/compare/bella-palazzo-pricing/'] = '2026-12-12'
reviewed_dates['https://www.mybnbdesign.com/compare/curated-designs-studio-pricing/'] = '2026-12-12'
reviewed_dates['https://www.mybnbdesign.com/compare/furnishr-pricing/'] = '2026-12-12'
reviewed_dates['https://www.mybnbdesign.com/compare/michael-interieurs-pricing/'] = '2026-12-12'
reviewed_dates['https://www.mybnbdesign.com/compare/minoan-pricing/'] = '2026-12-14'
reviewed_dates['https://www.mybnbdesign.com/compare/rae-rockwell-studio-pricing/'] = '2026-12-12'
reviewed_dates['https://www.mybnbdesign.com/compare/somerled-pricing/'] = '2026-12-12'
reviewed_dates['https://www.mybnbdesign.com/compare/staystyled-pricing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/str-cribs-vs-minoan/', '/compare/companies/furnishr-vs-toile-oak-interiors/')
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-minoan/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-toile-oak-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/strcribs-pricing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/somerled-designs-vs-madisyn-b-interior-design/', '/compare/companies/hostgpo-vs-rankin-design/', '/compare/companies/minoan-vs-tiffanys-design-co/')
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-madisyn-b-interior-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-rankin-design/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-tiffanys-design-co/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/erica-ooh-designs-vs-hostgpo/', '/compare/companies/the-nested-company-vs-hostgpo/', '/compare/companies/minoan-vs-laurie-mattson-interiors/', '/markets/franklin-tn.html')
reviewed_dates[ORIGIN + '/compare/companies/erica-ooh-designs-vs-hostgpo/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/the-nested-company-vs-hostgpo/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-laurie-mattson-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/franklin-tn.html'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/showplace-vs-sensible-redesign/', '/compare/companies/amenistays-vs-sensible-redesign/', '/compare/companies/str-refresh-vs-sensible-redesign/')
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/nashville-tn.html'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/showplace-vs-parklin-interiors/', '/compare/companies/amenistays-vs-parklin-interiors/', '/compare/companies/vacay-rental-design-vs-sensible-redesign/')
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-parklin-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-parklin-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/vacay-rental-design-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/parklin-interiors-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/sensible-redesign-pricing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/upliving-design-vs-sensible-redesign/', '/compare/companies/str-cribs-vs-sensible-redesign/', '/compare/companies/becky-jones-vs-sensible-redesign/')
reviewed_dates[ORIGIN + '/compare/companies/upliving-design-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/becky-jones-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/upliving-design-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/strcribs-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/becky-jones-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/sensible-redesign-pricing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/staystyled-vs-sensible-redesign/', '/compare/companies/str-refresh-vs-parklin-interiors/', '/compare/companies/acm-interiors-vs-sensible-redesign/')
reviewed_dates[ORIGIN + '/compare/companies/staystyled-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-parklin-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/acm-interiors-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/staystyled-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/sensible-redesign-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/str-refresh-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/parklin-interiors-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/acm-interiors-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/alternatives/bella-palazzo-alternative/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/furnishr-vs-sensible-redesign/', '/compare/companies/parklin-interiors-vs-sensible-redesign/', '/compare/companies/showplace-vs-studio-melencion/')
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/parklin-interiors-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-studio-melencion/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/sol-vibe-design-vs-sensible-redesign/', '/compare/companies/bella-palazzo-vs-sensible-redesign/', '/compare/companies/amenistays-vs-awning/')
reviewed_dates[ORIGIN + '/compare/companies/sol-vibe-design-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/bella-palazzo-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-awning/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/amenistays-vs-studio-melencion/', '/compare/companies/turnkey-bnb-design-vs-sensible-redesign/', '/compare/companies/foundhomeco-vs-sensible-redesign/')
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-studio-melencion/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/turnkey-bnb-design-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/foundhomeco-vs-sensible-redesign/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/rankin-design-vs-sensible-redesign/', '/compare/companies/belo-home-styling-vs-sensible-redesign/', '/compare/companies/somerled-designs-vs-parklin-interiors/')
reviewed_dates[ORIGIN + '/compare/companies/rankin-design-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/belo-home-styling-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-parklin-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/rankin-design-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/sensible-redesign-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/belo-home-styling-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/somerled-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/parklin-interiors-pricing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/navilize-vs-parklin-interiors/', '/compare/companies/curated-designs-studio-vs-sensible-redesign/', '/compare/companies/extra-nest-vs-sensible-redesign/')
reviewed_dates[ORIGIN + '/compare/companies/navilize-vs-parklin-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/curated-designs-studio-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/extra-nest-vs-sensible-redesign/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/michael-interieurs-vs-sensible-redesign/', '/compare/companies/designs-to-amaze-vs-sensible-redesign/', '/compare/companies/envision-staging-design-vs-sensible-redesign/')
reviewed_dates[ORIGIN + '/compare/companies/michael-interieurs-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/designs-to-amaze-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/envision-staging-design-vs-sensible-redesign/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/joseph-ellen-designs-vs-sensible-redesign/', '/compare/companies/plan-it-ink-style-vs-sensible-redesign/', '/compare/companies/vacay-rental-design-vs-parklin-interiors/', '/markets/queen-creek-az.html')
reviewed_dates[ORIGIN + '/compare/companies/joseph-ellen-designs-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/plan-it-ink-style-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/vacay-rental-design-vs-parklin-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/queen-creek-az.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/well-hosted-design-vs-sensible-redesign/', '/compare/companies/euphoria-interiors-vs-sensible-redesign/', '/compare/companies/magic-interiors-vs-sensible-redesign/')
reviewed_dates[ORIGIN + '/compare/companies/well-hosted-design-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/euphoria-interiors-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/magic-interiors-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/well-hosted-design-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/euphoria-interiors-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/magic-interiors-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/sensible-redesign-pricing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/mg-interiors-vs-sensible-redesign/', '/compare/companies/selah-collective-vs-sensible-redesign/', '/compare/companies/str-refresh-vs-awning/')
reviewed_dates[ORIGIN + '/compare/companies/mg-interiors-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/selah-collective-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-awning/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/str-refresh-vs-studio-melencion/', '/compare/companies/tiffanys-design-co-vs-sensible-redesign/', '/compare/companies/awning-vs-sensible-redesign/')
reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-studio-melencion/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/tiffanys-design-co-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/awning-vs-sensible-redesign/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/on-design-interiors-vs-sensible-redesign/', '/compare/companies/studio-melencion-vs-sensible-redesign/', '/compare/companies/chady-property-management-vs-sensible-redesign/')
reviewed_dates[ORIGIN + '/compare/companies/on-design-interiors-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/studio-melencion-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/chady-property-management-vs-sensible-redesign/'] = '2026-12-12'

reviewed_dates[ORIGIN + '/compare/best-airbnb-furniture-packages/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-12'
new_canonical_paths += ('/compare/companies/enchanted-home-studio-vs-sensible-redesign/', '/compare/companies/rae-rockwell-studio-vs-sensible-redesign/', '/compare/companies/upliving-design-vs-parklin-interiors/')
reviewed_dates[ORIGIN + '/compare/companies/enchanted-home-studio-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/rae-rockwell-studio-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/upliving-design-vs-parklin-interiors/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/showplace-vs-furnish4stay/', '/compare/companies/str-cribs-vs-parklin-interiors/', '/compare/companies/becky-jones-vs-parklin-interiors/')
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-furnish4stay/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-parklin-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/becky-jones-vs-parklin-interiors/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/fl-vacation-interiors-vs-sensible-redesign/', '/compare/companies/milan-premier-realty-vs-sensible-redesign/', '/compare/companies/staystyled-vs-parklin-interiors/')
reviewed_dates[ORIGIN + '/compare/companies/fl-vacation-interiors-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/milan-premier-realty-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/staystyled-vs-parklin-interiors/'] = '2026-12-12'

new_canonical_paths += ('/markets/norwalk-ca.html', '/markets/chino-ca.html', '/markets/newton-ma.html')
reviewed_dates[ORIGIN + '/markets/norwalk-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/chino-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/newton-ma.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/springdale-ar.html', '/markets/lawton-ok.html', '/markets/compton-ca.html')
reviewed_dates[ORIGIN + '/markets/springdale-ar.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/lawton-ok.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/compton-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/mission-viejo-ca.html', '/markets/santa-monica-ca.html', '/markets/south-gate-ca.html')
reviewed_dates[ORIGIN + '/markets/mission-viejo-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/santa-monica-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/south-gate-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/deerfield-beach-fl.html', '/markets/lawrence-ma.html', '/markets/bloomington-mn.html')
reviewed_dates[ORIGIN + '/markets/deerfield-beach-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/lawrence-ma.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/bloomington-mn.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/danbury-ct.html', '/markets/mission-tx.html', '/markets/westminster-ca.html')
reviewed_dates[ORIGIN + '/markets/danbury-ct.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/mission-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/westminster-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/troy-mi.html', '/markets/kennewick-wa.html', '/markets/duluth-mn.html')
reviewed_dates[ORIGIN + '/markets/troy-mi.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/kennewick-wa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/duluth-mn.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/waukegan-il.html', '/markets/warner-robins-ga.html', '/markets/south-jordan-ut.html')
reviewed_dates[ORIGIN + '/markets/waukegan-il.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/warner-robins-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/south-jordan-ut.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/rancho-cordova-ca.html', '/markets/melbourne-fl.html', '/markets/gastonia-nc.html')
reviewed_dates[ORIGIN + '/markets/rancho-cordova-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/melbourne-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/gastonia-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/baytown-tx.html', '/markets/medford-or.html', '/markets/santa-barbara-ca.html')
reviewed_dates[ORIGIN + '/markets/baytown-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/medford-or.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/santa-barbara-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/sioux-city-ia.html', '/markets/citrus-heights-ca.html', '/markets/lake-forest-ca.html')
reviewed_dates[ORIGIN + '/markets/sioux-city-ia.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/citrus-heights-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/lake-forest-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/airbnb-guest-bedroom-ideas-2026/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/blog/airbnb-balcony-ideas-2026/'] = '2026-12-12'

new_canonical_paths += ('/markets/auburn-wa.html', '/markets/homestead-fl.html', '/markets/san-ramon-ca.html')
reviewed_dates[ORIGIN + '/markets/auburn-wa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/homestead-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/san-ramon-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/new-rochelle-ny.html', '/markets/whittier-ca.html', '/markets/mountain-view-ca.html')
reviewed_dates[ORIGIN + '/markets/new-rochelle-ny.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/whittier-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/mountain-view-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/acm-interiors-vs-parklin-interiors/', '/compare/companies/design-vision-studio-vs-sensible-redesign/', '/compare/companies/furnishr-vs-parklin-interiors/')
reviewed_dates[ORIGIN + '/compare/companies/acm-interiors-vs-parklin-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/design-vision-studio-vs-sensible-redesign/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-parklin-interiors/'] = '2026-12-12'

new_canonical_paths += ('/markets/san-leandro-ca.html', '/markets/layton-ut.html', '/markets/auburn-al.html')
reviewed_dates[ORIGIN + '/markets/san-leandro-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/layton-ut.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/auburn-al.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/cranston-ri.html', '/markets/mansfield-tx.html', '/markets/somerville-ma.html')
reviewed_dates[ORIGIN + '/markets/cranston-ri.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/mansfield-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/somerville-ma.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/warwick-ri.html', '/markets/castle-rock-co.html', '/markets/brooklyn-park-mn.html')
reviewed_dates[ORIGIN + '/markets/warwick-ri.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/castle-rock-co.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/brooklyn-park-mn.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/livermore-ca.html', '/markets/bloomington-in.html', '/markets/jonesboro-ar.html')
reviewed_dates[ORIGIN + '/markets/livermore-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/bloomington-in.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/jonesboro-ar.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/farmington-hills-mi.html', '/markets/perris-ca.html', '/markets/longview-tx.html')
reviewed_dates[ORIGIN + '/markets/farmington-hills-mi.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/perris-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/longview-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/pasco-wa.html', '/markets/hawthorne-ca.html', '/markets/lake-charles-la.html', '/compare/companies/mybnbdesign-vs-designed-to-book/')
reviewed_dates[ORIGIN + '/markets/pasco-wa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/hawthorne-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/lake-charles-la.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-designed-to-book/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/designed-to-book-pricing/'] = '2026-12-12'

new_canonical_paths += ('/markets/redmond-wa.html', '/markets/boynton-beach-fl.html', '/markets/westland-mi.html', '/compare/havenly-pricing/')
reviewed_dates[ORIGIN + '/markets/redmond-wa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/boynton-beach-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/westland-mi.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/havenly-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-12'

new_canonical_paths += ('/markets/redwood-city-ca.html', '/markets/newport-beach-ca.html', '/markets/cicero-il.html')
reviewed_dates[ORIGIN + '/markets/redwood-city-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/newport-beach-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/cicero-il.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'

new_canonical_paths += ('/markets/buena-park-ca.html', '/markets/doral-fl.html', '/markets/miami-beach-fl.html', '/compare/bohemian-bungalow-design-pricing/')
reviewed_dates[ORIGIN + '/markets/buena-park-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/doral-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/miami-beach-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/bohemian-bungalow-design-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-12'

new_canonical_paths += ('/markets/woodbury-mn.html', '/markets/loveland-co.html', '/markets/lynchburg-va.html', '/compare/decorilla-pricing/')
reviewed_dates[ORIGIN + '/markets/woodbury-mn.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/loveland-co.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/lynchburg-va.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/decorilla-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-12'

new_canonical_paths += ('/markets/pharr-tx.html', '/markets/largo-fl.html', '/markets/rapid-city-sd.html', '/compare/funkit-interiors-pricing/')
reviewed_dates[ORIGIN + '/markets/pharr-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/largo-fl.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/rapid-city-sd.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/funkit-interiors-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-12'

new_canonical_paths += ('/markets/apex-nc.html', '/markets/johns-creek-ga.html', '/markets/alhambra-ca.html', '/compare/chroma-home-designs-pricing/')
reviewed_dates[ORIGIN + '/markets/apex-nc.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/johns-creek-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/alhambra-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/chroma-home-designs-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-12'

new_canonical_paths += ('/markets/bethlehem-pa.html', '/markets/flower-mound-tx.html', '/markets/upland-ca.html', '/compare/companies/funkit-interiors-vs-chroma-home-designs/')
reviewed_dates[ORIGIN + '/markets/bethlehem-pa.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/flower-mound-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/upland-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/funkit-interiors-vs-chroma-home-designs/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/chroma-home-designs-pricing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/amenistays-vs-furnishr/', '/compare/companies/furnishr-vs-awning/', '/compare/companies/furnishr-vs-bell-jar-designs/')
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-furnishr/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-awning/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-bell-jar-designs/'] = '2026-12-12'

new_canonical_paths += ('/markets/flint-mi.html', '/markets/lakeville-mn.html', '/markets/broomfield-co.html', '/compare/companies/havenly-vs-decorilla/')
reviewed_dates[ORIGIN + '/markets/flint-mi.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/lakeville-mn.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/broomfield-co.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/havenly-vs-decorilla/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/decorilla-pricing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/str-refresh-vs-furnishr/', '/compare/companies/magic-interiors-vs-furnishr/', '/compare/companies/furnishr-vs-str-design-lab/')
reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-furnishr/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/magic-interiors-vs-furnishr/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-str-design-lab/'] = '2026-12-12'

new_canonical_paths += ('/markets/cedar-park-tx.html', '/markets/plymouth-mn.html', '/markets/missoula-mt.html', '/compare/somerled-design-light/')
reviewed_dates[ORIGIN + '/markets/cedar-park-tx.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/plymouth-mn.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/missoula-mt.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/somerled-design-light/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/somerled-pricing/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/showplace-vs-amenistays/', '/compare/companies/showplace-vs-magic-interiors/', '/compare/companies/showplace-vs-str-refresh/')
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-amenistays/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-magic-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-str-refresh/'] = '2026-12-12'

new_canonical_paths += ('/markets/mableton-ga.html', '/markets/bloomington-il.html', '/markets/milpitas-ca.html', '/compare/companies/somerled-design-light-vs-str-refresh/')
reviewed_dates[ORIGIN + '/markets/mableton-ga.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/bloomington-il.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/milpitas-ca.html'] = '2026-12-12'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/somerled-design-light-vs-str-refresh/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/somerled-design-light/'] = '2026-12-12'

new_canonical_paths += ('/compare/companies/somerled-designs-vs-amenistays/', '/compare/companies/somerled-designs-vs-magic-interiors/', '/compare/companies/somerled-designs-vs-awning/')
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-amenistays/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-magic-interiors/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-awning/'] = '2026-12-12'

new_canonical_paths += ('/markets/wyoming-mi.html', '/markets/parma-oh.html', '/markets/st-george-la.html', '/compare/companies/mybnbdesign-vs-havenly/')
reviewed_dates[ORIGIN + '/markets/wyoming-mi.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/parma-oh.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/st-george-la.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-havenly/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/havenly-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/companies/somerled-designs-vs-fulhaus/', '/compare/companies/somerled-designs-vs-str-design-lab/', '/compare/companies/somerled-designs-vs-str-refresh/')
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-fulhaus/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-str-design-lab/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-str-refresh/'] = '2026-12-13'

new_canonical_paths += ('/markets/bowling-green-ky.html', '/markets/maricopa-az.html', '/markets/lakewood-ca.html', '/compare/companies/mybnbdesign-vs-funkit-interiors/')
reviewed_dates[ORIGIN + '/markets/bowling-green-ky.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/maricopa-az.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/lakewood-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-funkit-interiors/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/funkit-interiors-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/companies/showplace-vs-studio-host/', '/compare/companies/furnishr-vs-studio-host/', '/compare/companies/somerled-designs-vs-studio-host/')
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-studio-host/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-studio-host/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-studio-host/'] = '2026-12-13'

new_canonical_paths += ('/markets/bismarck-nd.html', '/markets/racine-wi.html', '/markets/tustin-ca.html', '/compare/brianna-michele-interiors-pricing/')
reviewed_dates[ORIGIN + '/markets/bismarck-nd.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/racine-wi.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/tustin-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/brianna-michele-interiors-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/companies/showplace-vs-fulhaus/', '/compare/companies/furnishr-vs-fulhaus/', '/compare/companies/str-cribs-vs-fulhaus/')
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-fulhaus/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-fulhaus/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-fulhaus/'] = '2026-12-13'

new_canonical_paths += ('/markets/ankeny-ia.html', '/markets/san-marcos-tx.html', '/markets/marysville-wa.html')
reviewed_dates[ORIGIN + '/markets/ankeny-ia.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/san-marcos-tx.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/marysville-wa.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/guides/five-bedroom-airbnb-furnishing-package/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/guides/six-bedroom-airbnb-furnishing-package/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/guides/seven-eight-bedroom-airbnb-furnishing-package/'] = '2026-12-13'

new_canonical_paths += ('/markets/pittsburg-ca.html', '/markets/rochester-hills-mi.html', '/markets/chino-hills-ca.html')
reviewed_dates[ORIGIN + '/markets/pittsburg-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/rochester-hills-mi.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/chino-hills-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/compare/inside-voices-interiors-pricing/', '/compare/interiors-by-amanda-pricing/')
reviewed_dates[ORIGIN + '/compare/inside-voices-interiors-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/interiors-by-amanda-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/denori-designs-pricing/',)
reviewed_dates[ORIGIN + '/compare/denori-designs-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/markets/missouri-city-tx.html', '/markets/schaumburg-il.html', '/markets/pawtucket-ri.html')
reviewed_dates[ORIGIN + '/markets/missouri-city-tx.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/schaumburg-il.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/pawtucket-ri.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/rogers-ar.html', '/markets/alameda-ca.html', '/markets/rocklin-ca.html')
reviewed_dates[ORIGIN + '/markets/rogers-ar.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/alameda-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/rocklin-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/caldwell-id.html', '/markets/blaine-mn.html', '/markets/napa-ca.html')
reviewed_dates[ORIGIN + '/markets/caldwell-id.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/blaine-mn.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/napa-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/gulfport-ms.html', '/markets/evanston-il.html', '/markets/new-britain-ct.html')
reviewed_dates[ORIGIN + '/markets/gulfport-ms.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/evanston-il.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/new-britain-ct.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/iowa-city-ia.html', '/markets/arlington-heights-il.html', '/markets/noblesville-in.html')
reviewed_dates[ORIGIN + '/markets/iowa-city-ia.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/arlington-heights-il.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/noblesville-in.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/southfield-mi.html', '/markets/hammond-in.html', '/markets/lauderhill-fl.html')
reviewed_dates[ORIGIN + '/markets/southfield-mi.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/hammond-in.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/lauderhill-fl.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/scranton-pa.html', '/markets/appleton-wi.html', '/markets/apple-valley-ca.html')
reviewed_dates[ORIGIN + '/markets/scranton-pa.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/appleton-wi.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/apple-valley-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/lake-elsinore-ca.html', '/markets/johnson-city-tn.html', '/markets/bolingbrook-il.html')
reviewed_dates[ORIGIN + '/markets/lake-elsinore-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/johnson-city-tn.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/bolingbrook-il.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/bayonne-nj.html', '/markets/bellflower-ca.html', '/markets/pleasanton-ca.html')
reviewed_dates[ORIGIN + '/markets/bayonne-nj.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/bellflower-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/pleasanton-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/west-des-moines-ia.html', '/markets/tamarac-fl.html', '/markets/redlands-ca.html')
reviewed_dates[ORIGIN + '/markets/west-des-moines-ia.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/tamarac-fl.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/redlands-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/tulare-ca.html', '/markets/maple-grove-mn.html', '/markets/wilmington-de.html')
reviewed_dates[ORIGIN + '/markets/tulare-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/maple-grove-mn.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/wilmington-de.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/framingham-ma.html', '/markets/turlock-ca.html', '/markets/jacksonville-nc.html')
reviewed_dates[ORIGIN + '/markets/framingham-ma.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/turlock-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/jacksonville-nc.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/kalamazoo-mi.html', '/markets/st-cloud-mn.html', '/markets/st-charles-mo.html')
reviewed_dates[ORIGIN + '/markets/kalamazoo-mi.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/st-cloud-mn.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/st-charles-mo.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/harlingen-tx.html', '/markets/eau-claire-wi.html', '/markets/commerce-city-co.html')
reviewed_dates[ORIGIN + '/markets/harlingen-tx.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/eau-claire-wi.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/commerce-city-co.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/conway-ar.html', '/markets/mount-vernon-ny.html', '/markets/east-orange-nj.html')
reviewed_dates[ORIGIN + '/markets/conway-ar.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/mount-vernon-ny.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/east-orange-nj.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/dothan-al.html', '/markets/grand-junction-co.html', '/markets/idaho-falls-id.html')
reviewed_dates[ORIGIN + '/markets/dothan-al.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/grand-junction-co.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/idaho-falls-id.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/ocala-fl.html', '/markets/dublin-ca.html', '/markets/camden-nj.html')
reviewed_dates[ORIGIN + '/markets/ocala-fl.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/dublin-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/camden-nj.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/passaic-nj.html', '/markets/lafayette-in.html', '/markets/gaithersburg-md.html')
reviewed_dates[ORIGIN + '/markets/passaic-nj.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/lafayette-in.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/gaithersburg-md.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/st-joseph-mo.html', '/markets/waukesha-wi.html', '/markets/north-richland-hills-tx.html')
reviewed_dates[ORIGIN + '/markets/st-joseph-mo.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/waukesha-wi.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/north-richland-hills-tx.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/eastvale-ca.html', '/markets/walnut-creek-ca.html', '/markets/kyle-tx.html')
reviewed_dates[ORIGIN + '/markets/eastvale-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/walnut-creek-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/kyle-tx.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/portland-me.html', '/markets/shawnee-ks.html', '/markets/casa-grande-az.html')
reviewed_dates[ORIGIN + '/markets/portland-me.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/shawnee-ks.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/casa-grande-az.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/reviews/designaholic-reviews/'] = '2026-12-13'

new_canonical_paths += ('/markets/weston-fl.html', '/markets/yuba-city-ca.html', '/markets/schenectady-ny.html')
reviewed_dates[ORIGIN + '/markets/weston-fl.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/yuba-city-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/schenectady-ny.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/greenwood-in.html', '/markets/jackson-tn.html', '/markets/lodi-ca.html')
reviewed_dates[ORIGIN + '/markets/greenwood-in.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/jackson-tn.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/lodi-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/madera-ca.html', '/markets/canton-oh.html', '/markets/baldwin-park-ca.html')
reviewed_dates[ORIGIN + '/markets/madera-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/canton-oh.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/baldwin-park-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/camarillo-ca.html', '/markets/huntersville-nc.html', '/markets/haverhill-ma.html')
reviewed_dates[ORIGIN + '/markets/camarillo-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/huntersville-nc.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/haverhill-ma.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-furnishr/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-minoan/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-hostgpo/'] = '2026-12-13'

new_canonical_paths += ('/markets/pflugerville-tx.html', '/markets/ames-ia.html', '/markets/madison-al.html')
reviewed_dates[ORIGIN + '/markets/pflugerville-tx.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/ames-ia.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/madison-al.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-furnishr/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-showplace/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-bee-setups/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-bee-setups/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/bee-setups-vs-colormybnb/'] = '2026-12-13'

new_canonical_paths += ('/markets/rowlett-tx.html', '/markets/decatur-il.html', '/markets/palo-alto-ca.html')
reviewed_dates[ORIGIN + '/markets/rowlett-tx.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/decatur-il.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/palo-alto-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/rockville-md.html', '/markets/oshkosh-wi.html', '/markets/novi-mi.html')
reviewed_dates[ORIGIN + '/markets/rockville-md.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/oshkosh-wi.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/novi-mi.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-furnishr/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-colormybnb/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-minoan/'] = '2026-12-13'

new_canonical_paths += ('/markets/gary-in.html', '/markets/redondo-beach-ca.html', '/markets/eagan-mn.html')
reviewed_dates[ORIGIN + '/markets/gary-in.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/redondo-beach-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/eagan-mn.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/janesville-wi.html', '/markets/waterloo-ia.html', '/markets/albany-ga.html')
reviewed_dates[ORIGIN + '/markets/janesville-wi.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/waterloo-ia.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/albany-ga.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/union-city-nj.html', '/markets/brentwood-ca.html', '/markets/eagle-mountain-ut.html')
reviewed_dates[ORIGIN + '/markets/union-city-nj.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/brentwood-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/eagle-mountain-ut.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

new_canonical_paths += ('/markets/skokie-il.html', '/markets/shoreline-wa.html', '/markets/cheyenne-wy.html')
reviewed_dates[ORIGIN + '/markets/skokie-il.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/shoreline-wa.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/cheyenne-wy.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/brentwood-ca.html'] = '2026-12-13'

new_canonical_paths += ('/markets/victoria-tx.html', '/markets/malden-ma.html', '/markets/westfield-in.html', '/markets/davis-ca.html')
reviewed_dates[ORIGIN + '/markets/victoria-tx.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/malden-ma.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/westfield-in.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/davis-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/companies/bee-setups-vs-minoan/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/bee-setups-vs-fulhaus/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/bee-setups-vs-bella-palazzo/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/bee-setups-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/furniture-packages-usa-pricing/', '/compare/florida-furniture-packages-pricing/', '/alternatives/furniture-packages-usa-alternative/')
reviewed_dates[ORIGIN + '/compare/furniture-packages-usa-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/florida-furniture-packages-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/alternatives/furniture-packages-usa-alternative/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/companies/mybnbdesign-vs-furniture-packages-usa/', '/compare/companies/furniture-packages-usa-vs-florida-furniture-packages/')
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-furniture-packages-usa/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/furniture-packages-usa-vs-florida-furniture-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furniture-packages-usa-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/florida-furniture-packages-pricing/'] = '2026-12-13'

new_canonical_paths += ('/resources/guides/nine-ten-bedroom-airbnb-furnishing-package/',)
reviewed_dates[ORIGIN + '/resources/guides/nine-ten-bedroom-airbnb-furnishing-package/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/guides/seven-eight-bedroom-airbnb-furnishing-package/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/best-airbnb-furniture-packages/'] = '2026-12-13'

new_canonical_paths += ('/compare/rowhome-design-pricing/', '/compare/companies/furnishr-vs-cort/')
reviewed_dates[ORIGIN + '/compare/rowhome-design-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-cort/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishr-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/vacation-rental-in-a-box-pricing/', '/compare/companies/showplace-vs-afr/')
reviewed_dates[ORIGIN + '/compare/vacation-rental-in-a-box-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-afr/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/showplace-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/thfo-commercial-pricing/', '/compare/companies/showplace-vs-decorilla/')
reviewed_dates[ORIGIN + '/compare/thfo-commercial-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-decorilla/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/showplace-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-bee-setups/'] = '2026-12-13'

new_canonical_paths += ('/compare/la-chiq-staging-interiors-pricing/', '/compare/companies/str-cribs-vs-havenly/')
new_canonical_paths += ('/compare/dream-vacation-interiors-pricing/', '/compare/sarah-nowak-interiors-pricing/', '/compare/restage-pricing/')
reviewed_dates[ORIGIN + '/compare/dream-vacation-interiors-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/sarah-nowak-interiors-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/restage-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/ai-design-tools/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/orlando-fl.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/full-service-vs-design-only/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/resources/guides/one-bedroom-airbnb-furnishing-package/'] = '2026-12-13'

new_canonical_paths += ('/compare/companies/dream-vacation-interiors-vs-fl-vacation-interiors/',)
reviewed_dates[ORIGIN + '/compare/companies/dream-vacation-interiors-vs-fl-vacation-interiors/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/dream-vacation-interiors-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/fl-vacation-interiors-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/companies/dream-vacation-interiors-vs-sarah-nowak-interiors/', '/compare/restage-vs-reimaginehome/')
reviewed_dates[ORIGIN + '/compare/companies/dream-vacation-interiors-vs-sarah-nowak-interiors/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/restage-vs-reimaginehome/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/dream-vacation-interiors-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/sarah-nowak-interiors-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/restage-pricing/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/real-cost-of-not-hiring-a-designer.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/guides/one-bedroom-airbnb-furnishing-package/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/hidden-cost-of-bad-airbnb-design.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/case-studies/scottsdale-desert-modern.html'] = '2026-12-13'

reviewed_dates[ORIGIN + '/field-guides/installation-access-window-plan/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/case-studies/scottsdale-desert-modern.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/hidden-cost-of-bad-airbnb-design.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/how-bad-design-costs-you-10k-per-year.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/best-airbnb-design-scottsdale.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/turnkey-vr-design/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/airbnb-guest-bedroom-ideas-2026/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/airbnb-balcony-ideas-2026/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/best-airbnb-design-charleston.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/rental-design-project-handover/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/turnkey-vr-design/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/best-airbnb-design-savannah.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/savannah-ga.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/best-airbnb-design-joshua-tree.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/joshua-tree-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/best-airbnb-design-destin.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/destin-fl.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/best-airbnb-design-asheville.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/asheville-nc.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/best-airbnb-design-big-bear.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/big-bear-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/best-airbnb-design-park-city.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/park-city-ut.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/best-airbnb-design-nashville.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/nashville-tn.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/best-airbnb-design-sedona.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/sedona-az.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'

new_canonical_paths += ('/compare/ornate-home-airbnb-package-pricing/',)
reviewed_dates[ORIGIN + '/compare/ornate-home-airbnb-package-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/best-airbnb-furniture-packages/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/resources/guides/nine-ten-bedroom-airbnb-furnishing-package/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/guides/seven-eight-bedroom-airbnb-furnishing-package/'] = '2026-12-13'

new_canonical_paths += ('/compare/helping-hands-household-solutions-pricing/',)
reviewed_dates[ORIGIN + '/compare/helping-hands-household-solutions-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/comfy-designs-pricing/',)
reviewed_dates[ORIGIN + '/compare/comfy-designs-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/phoenix-az.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/airbnb-design-company-phoenix/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-scottsdale/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/mesa-az.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/scottsdale-az.html'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-sedona/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/sedona-az.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'

new_canonical_paths += ('/blog/flagstaff-airbnb-winter-entry-design/',)
reviewed_dates[ORIGIN + '/blog/flagstaff-airbnb-winter-entry-design/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/flagstaff-az.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'

new_canonical_paths += ('/blog/tucson-historic-airbnb-furnishing/',)
reviewed_dates[ORIGIN + '/blog/tucson-historic-airbnb-furnishing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/tucson-az.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'

new_canonical_paths += ('/blog/chandler-airbnb-workspace-furnishing/', '/blog/gilbert-family-stay-furnishing-quote/')
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/design-questions/how-much-does-an-airbnb-interior-designer-cost/'] = '2026-12-15'
reviewed_dates[ORIGIN + '/resources/guides/vacation-rental-furniture-installation-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/guides/landed-furnishing-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/guides/quote-scope-comparison/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/chandler-airbnb-workspace-furnishing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/chandler-az.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/gilbert-family-stay-furnishing-quote/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/gilbert-az.html'] = '2026-12-13'

new_canonical_paths += ('/blog/palm-springs-airbnb-window-treatment-quote/',)
reviewed_dates[ORIGIN + '/blog/palm-springs-airbnb-window-treatment-quote/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/palm-springs-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/markets/joshua-tree-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-joshua-tree/'] = '2026-12-13'

new_canonical_paths += ('/blog/estes-park-airbnb-furnishing-quote/',)
reviewed_dates[ORIGIN + '/blog/estes-park-airbnb-furnishing-quote/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/guides/four-bedroom-airbnb-furnishing-package/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-13'

new_canonical_paths += ('/compare/upstaged-denver-pricing/',)
reviewed_dates[ORIGIN + '/compare/upstaged-denver-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/companies/upstaged-denver-vs-bee-setups/',)
reviewed_dates[ORIGIN + '/compare/companies/upstaged-denver-vs-bee-setups/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/upstaged-denver-pricing/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/vacation-rental-design-on-5-000-budget/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/vacation-rental-design-on-10-000-budget/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/vacation-rental-design-on-25-000-budget/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/resources/guides/landed-furnishing-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/faq/pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/best-airbnb-furniture-packages/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/vacation-rental-design-on-1-000-budget/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/vacation-rental-design-on-3-000-budget/'] = '2026-12-13'

new_canonical_paths += ('/blog/phoenix-casita-furnishing-quote/', '/compare/booked-visual-staging-pricing/')
reviewed_dates[ORIGIN + '/blog/phoenix-casita-furnishing-quote/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/booked-visual-staging-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/airbnb-design-company-phoenix/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/boone-airbnb-interior-design-cost/', '/blog/boone-cabin-furnishing-packages/', '/compare/boone-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/boone-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/boone-cabin-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/boone-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-gatlinburg/'] = '2026-12-13'

new_canonical_paths += ('/compare/gatlinburg-airbnb-furnishing-provider-alternatives/',)
reviewed_dates[ORIGIN + '/compare/gatlinburg-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/str-furnishing-gatlinburg/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-gatlinburg/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/pigeon-forge-airbnb-interior-design-cost/',)
reviewed_dates[ORIGIN + '/blog/pigeon-forge-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/airbnb-furnishing-pigeon-forge/'] = '2026-12-13'

new_canonical_paths += ('/blog/pigeon-forge-cabin-furnishing-packages/', '/compare/pigeon-forge-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/pigeon-forge-cabin-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/pigeon-forge-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/pigeon-forge-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/sevierville-airbnb-interior-design-cost/',)
reviewed_dates[ORIGIN + '/blog/sevierville-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/sevierville-tn.html'] = '2026-12-13'

new_canonical_paths += ('/blog/sevierville-cabin-furnishing-packages/', '/compare/sevierville-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/sevierville-cabin-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/sevierville-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/sevierville-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/blue-ridge-airbnb-interior-design-cost/',)
reviewed_dates[ORIGIN + '/blog/blue-ridge-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/blue-ridge-ga.html'] = '2026-12-13'

new_canonical_paths += ('/blog/blue-ridge-cabin-furnishing-packages/', '/compare/blue-ridge-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/blue-ridge-cabin-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/blue-ridge-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/blue-ridge-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/branson-airbnb-interior-design-cost/',)
reviewed_dates[ORIGIN + '/blog/branson-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/branson-mo.html'] = '2026-12-13'

new_canonical_paths += ('/blog/branson-cabin-furnishing-packages/', '/compare/branson-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/branson-cabin-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/branson-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/branson-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/broken-bow-airbnb-interior-design-cost/',)
reviewed_dates[ORIGIN + '/blog/broken-bow-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/airbnb-cabin-designer-broken-bow/'] = '2026-12-13'

new_canonical_paths += ('/blog/broken-bow-cabin-furnishing-packages/', '/compare/broken-bow-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/broken-bow-cabin-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/broken-bow-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/broken-bow-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/big-bear-airbnb-interior-design-cost/',)
reviewed_dates[ORIGIN + '/blog/big-bear-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/big-bear-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-big-bear/'] = '2026-12-13'

new_canonical_paths += ('/blog/big-bear-cabin-furnishing-packages/', '/compare/big-bear-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/big-bear-cabin-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/big-bear-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/big-bear-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/nashville-airbnb-interior-design-cost/',)
reviewed_dates[ORIGIN + '/blog/nashville-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/nashville-tn.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-nashville/'] = '2026-12-13'

new_canonical_paths += ('/blog/nashville-airbnb-furnishing-packages/', '/compare/nashville-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/nashville-airbnb-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/nashville-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/nashville-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/orlando-airbnb-interior-design-cost/',)
reviewed_dates[ORIGIN + '/blog/orlando-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/orlando-fl.html'] = '2026-12-13'

new_canonical_paths += ('/blog/orlando-airbnb-furnishing-packages/', '/compare/orlando-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/orlando-airbnb-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/orlando-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/orlando-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/park-city-airbnb-interior-design-cost/',)
reviewed_dates[ORIGIN + '/blog/park-city-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/park-city-ut.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-park-city/'] = '2026-12-13'

new_canonical_paths += ('/blog/park-city-airbnb-furnishing-packages/', '/compare/park-city-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/park-city-airbnb-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/park-city-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/park-city-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/scottsdale-airbnb-interior-design-cost/', '/blog/scottsdale-airbnb-furnishing-packages/', '/compare/scottsdale-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/scottsdale-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/scottsdale-airbnb-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/scottsdale-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/scottsdale-az.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-scottsdale/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/lbh-design-pricing/', '/alternatives/lbh-design-alternative/', '/compare/companies/mybnbdesign-vs-lbh-design/')
reviewed_dates[ORIGIN + '/compare/lbh-design-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/alternatives/lbh-design-alternative/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-lbh-design/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/scottsdale-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/austin-airbnb-interior-design-cost/', '/blog/austin-airbnb-furnishing-packages/', '/compare/austin-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/austin-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/austin-airbnb-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/austin-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/austin-tx.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/str-interior-design-austin/'] = '2026-12-13'

new_canonical_paths += ('/blog/san-diego-airbnb-interior-design-cost/', '/blog/san-diego-airbnb-furnishing-packages/', '/compare/san-diego-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/san-diego-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/san-diego-airbnb-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/san-diego-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/san-diego-ca.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/airbnb-interior-design-san-diego/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/miami-airbnb-interior-design-cost/', '/blog/miami-airbnb-furnishing-packages/', '/compare/miami-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/miami-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/miami-airbnb-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/miami-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/miami-fl.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/str-design-service-miami/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/brickell-line-pricing/', '/alternatives/brickell-line-alternative/', '/compare/jt-miami-design-pricing/')
reviewed_dates[ORIGIN + '/compare/brickell-line-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/alternatives/brickell-line-alternative/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/jt-miami-design-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/miami-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/tampa-airbnb-interior-design-cost/', '/blog/tampa-airbnb-furnishing-packages/', '/compare/tampa-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/tampa-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/tampa-airbnb-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/tampa-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/tampa-fl.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/lumina-furnishing-pricing/', '/alternatives/lumina-furnishing-alternative/', '/compare/companies/mybnbdesign-vs-lumina/')
reviewed_dates[ORIGIN + '/compare/lumina-furnishing-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/alternatives/lumina-furnishing-alternative/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-lumina/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/tampa-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/las-vegas-airbnb-interior-design-cost/', '/blog/las-vegas-airbnb-furnishing-packages/', '/compare/las-vegas-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/las-vegas-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/las-vegas-airbnb-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/las-vegas-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/las-vegas-nv.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/casamana-construction-furnishing-pricing/', '/alternatives/casamana-construction-alternative/', '/compare/companies/mybnbdesign-vs-casamana-construction/', '/compare/cort-las-vegas-furniture-rental-pricing/', '/compare/quorum-and-co-furnishing-pricing/')
reviewed_dates[ORIGIN + '/compare/casamana-construction-furnishing-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/alternatives/casamana-construction-alternative/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-casamana-construction/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/cort-las-vegas-furniture-rental-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/quorum-and-co-furnishing-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/las-vegas-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/fort-lauderdale-airbnb-interior-design-cost/', '/blog/fort-lauderdale-airbnb-furnishing-packages/', '/compare/fort-lauderdale-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/fort-lauderdale-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/fort-lauderdale-airbnb-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/fort-lauderdale-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/fort-lauderdale-fl.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/compare/ftl-vacay-home-furnishing-pricing/', '/alternatives/ftl-vacay-home-alternative/', '/compare/companies/mybnbdesign-vs-ftl-vacay-home/', '/compare/elite-anywhere-fort-lauderdale-delivery-pricing/', '/compare/fins-furniture-fort-lauderdale-delivery-pricing/')
reviewed_dates[ORIGIN + '/compare/ftl-vacay-home-furnishing-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/alternatives/ftl-vacay-home-alternative/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-ftl-vacay-home/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/elite-anywhere-fort-lauderdale-delivery-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/fins-furniture-fort-lauderdale-delivery-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/fort-lauderdale-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/destin-airbnb-interior-design-cost/', '/blog/destin-airbnb-furnishing-packages/', '/compare/destin-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/destin-airbnb-interior-design-cost/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/destin-airbnb-furnishing-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/destin-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/destin-fl.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-destin/'] = '2026-12-13'

new_canonical_paths += ('/compare/kings-furniture-destin-furnishing-pricing/', '/alternatives/kings-furniture-destin-alternative/', '/compare/companies/mybnbdesign-vs-kings-furniture-destin/', '/compare/sugar-beach-interiors-pricing/', '/compare/destin-moving-and-storage-delivery-pricing/')
reviewed_dates[ORIGIN + '/compare/kings-furniture-destin-furnishing-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/alternatives/kings-furniture-destin-alternative/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-kings-furniture-destin/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/sugar-beach-interiors-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/destin-moving-and-storage-delivery-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/destin-airbnb-furnishing-provider-alternatives/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-13'

new_canonical_paths += ('/blog/charleston-airbnb-interior-design-cost/', '/blog/charleston-airbnb-furnishing-packages/', '/compare/charleston-airbnb-furnishing-provider-alternatives/')
reviewed_dates[ORIGIN + '/blog/charleston-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/charleston-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/charleston-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/charleston-sc.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-charleston/'] = '2026-12-14'

new_canonical_paths += ('/compare/linden-creek-charleston-pricing/', '/alternatives/linden-creek-charleston-alternative/', '/compare/companies/mybnbdesign-vs-linden-creek-charleston/', '/compare/hai-home-charleston-furnishing-pricing/', '/compare/first-and-final-charleston-receiving-pricing/')
reviewed_dates[ORIGIN + '/compare/linden-creek-charleston-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/linden-creek-charleston-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-linden-creek-charleston/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/hai-home-charleston-furnishing-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/first-and-final-charleston-receiving-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/charleston-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/furnishing-provider-pricing/'] = '2026-12-14'

new_canonical_paths += ('/compare/companies/showplace-vs-surge/', '/compare/companies/furnishr-vs-surge/', '/compare/companies/hostgpo-vs-surge/')
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-surge/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/furnishr-vs-surge/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-surge/'] = '2026-12-14'

new_canonical_paths += ('/blog/houston-airbnb-interior-design-cost/', '/blog/jacksonville-airbnb-interior-design-cost/', '/blog/columbus-ohio-airbnb-interior-design-cost/')
reviewed_dates[ORIGIN + '/blog/houston-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/houston-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/jacksonville-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/columbus-ohio-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/columbus-oh.html'] = '2026-12-14'

new_canonical_paths += ('/blog/houston-airbnb-furnishing-packages/', '/blog/jacksonville-airbnb-furnishing-packages/', '/blog/columbus-ohio-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/houston-airbnb-furnishing-provider-alternatives/', '/compare/jacksonville-airbnb-furnishing-provider-alternatives/', '/compare/columbus-ohio-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/san-antonio-airbnb-interior-design-cost/', '/blog/philadelphia-airbnb-interior-design-cost/', '/blog/indianapolis-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/san-antonio-airbnb-furnishing-packages/', '/blog/philadelphia-airbnb-furnishing-packages/', '/blog/indianapolis-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/san-antonio-airbnb-furnishing-provider-alternatives/', '/compare/philadelphia-airbnb-furnishing-provider-alternatives/', '/compare/indianapolis-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/oklahoma-city-airbnb-interior-design-cost/', '/blog/kansas-city-airbnb-interior-design-cost/', '/blog/sacramento-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/oklahoma-city-airbnb-furnishing-packages/', '/blog/kansas-city-airbnb-furnishing-packages/', '/blog/sacramento-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/oklahoma-city-airbnb-furnishing-provider-alternatives/', '/compare/kansas-city-airbnb-furnishing-provider-alternatives/', '/compare/sacramento-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/richmond-airbnb-interior-design-cost/', '/blog/tulsa-airbnb-interior-design-cost/', '/blog/minneapolis-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/richmond-airbnb-furnishing-packages/', '/blog/tulsa-airbnb-furnishing-packages/', '/blog/minneapolis-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/richmond-airbnb-furnishing-provider-alternatives/', '/compare/tulsa-airbnb-furnishing-provider-alternatives/', '/compare/minneapolis-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/detroit-airbnb-interior-design-cost/', '/blog/cleveland-airbnb-interior-design-cost/', '/blog/albuquerque-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/detroit-airbnb-furnishing-packages/', '/blog/cleveland-airbnb-furnishing-packages/', '/blog/albuquerque-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/detroit-airbnb-furnishing-provider-alternatives/', '/compare/cleveland-airbnb-furnishing-provider-alternatives/', '/compare/albuquerque-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/milwaukee-airbnb-interior-design-cost/', '/blog/baltimore-airbnb-interior-design-cost/', '/blog/pittsburgh-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/milwaukee-airbnb-furnishing-packages/', '/blog/baltimore-airbnb-furnishing-packages/', '/blog/pittsburgh-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/milwaukee-airbnb-furnishing-provider-alternatives/', '/compare/baltimore-airbnb-furnishing-provider-alternatives/', '/compare/pittsburgh-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/buffalo-airbnb-interior-design-cost/', '/blog/fresno-airbnb-interior-design-cost/', '/blog/reno-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/buffalo-airbnb-furnishing-packages/', '/blog/fresno-airbnb-furnishing-packages/', '/blog/reno-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/buffalo-airbnb-furnishing-provider-alternatives/', '/compare/fresno-airbnb-furnishing-provider-alternatives/', '/compare/reno-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/birmingham-airbnb-interior-design-cost/', '/blog/louisville-airbnb-interior-design-cost/', '/blog/memphis-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/birmingham-airbnb-furnishing-packages/', '/blog/louisville-airbnb-furnishing-packages/', '/blog/memphis-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/birmingham-airbnb-furnishing-provider-alternatives/', '/compare/louisville-airbnb-furnishing-provider-alternatives/', '/compare/memphis-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/new-orleans-airbnb-interior-design-cost/', '/blog/boise-airbnb-interior-design-cost/', '/blog/tucson-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/new-orleans-airbnb-furnishing-packages/', '/blog/boise-airbnb-furnishing-packages/', '/blog/tucson-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/new-orleans-airbnb-furnishing-provider-alternatives/', '/compare/boise-airbnb-furnishing-provider-alternatives/', '/compare/tucson-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/st-louis-airbnb-interior-design-cost/', '/blog/cincinnati-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/st-louis-airbnb-furnishing-packages/', '/blog/cincinnati-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/st-louis-airbnb-furnishing-provider-alternatives/', '/compare/cincinnati-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/anaheim-airbnb-interior-design-cost/', '/blog/atlanta-airbnb-interior-design-cost/', '/blog/charlotte-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/anaheim-airbnb-furnishing-packages/', '/blog/atlanta-airbnb-furnishing-packages/', '/blog/charlotte-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/anaheim-airbnb-furnishing-provider-alternatives/', '/compare/atlanta-airbnb-furnishing-provider-alternatives/', '/compare/charlotte-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/chicago-airbnb-interior-design-cost/', '/blog/dallas-airbnb-interior-design-cost/', '/blog/denver-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/chicago-airbnb-furnishing-packages/', '/blog/dallas-airbnb-furnishing-packages/', '/blog/denver-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/chicago-airbnb-furnishing-provider-alternatives/', '/compare/dallas-airbnb-furnishing-provider-alternatives/', '/compare/denver-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/los-angeles-airbnb-interior-design-cost/', '/blog/portland-airbnb-interior-design-cost/', '/blog/raleigh-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/los-angeles-airbnb-furnishing-packages/', '/blog/portland-airbnb-furnishing-packages/', '/blog/raleigh-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/los-angeles-airbnb-furnishing-provider-alternatives/', '/compare/portland-airbnb-furnishing-provider-alternatives/', '/compare/raleigh-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/salt-lake-city-airbnb-interior-design-cost/', '/blog/seattle-airbnb-interior-design-cost/', '/blog/virginia-beach-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/salt-lake-city-airbnb-furnishing-packages/', '/blog/seattle-airbnb-furnishing-packages/', '/blog/virginia-beach-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/salt-lake-city-airbnb-furnishing-provider-alternatives/', '/compare/seattle-airbnb-furnishing-provider-alternatives/', '/compare/virginia-beach-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/refreshed-design-and-interiors-pricing/', '/compare/ep-design-studio-pricing/', '/compare/bluebelle-vintage-pricing/')
new_canonical_paths += ('/alternatives/stayvanah-alternative/', '/alternatives/nilmira-living-alternative/', '/alternatives/eye-for-design-alternative/')
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-stayvanah/', '/compare/companies/mybnbdesign-vs-nilmira-living/', '/compare/companies/mybnbdesign-vs-eye-for-design/')
new_canonical_paths += ('/compare/stayvanah-pricing/', '/compare/nilmira-living-pricing/', '/compare/eye-for-design-pricing/')
new_canonical_paths += ('/compare/haven-home-staging-pricing/', '/compare/vacay-in-tucson-pricing/', '/compare/kb-design-757-pricing/')
new_canonical_paths += ('/alternatives/haven-home-staging-alternative/', '/alternatives/vacay-in-tucson-alternative/', '/alternatives/kb-design-757-alternative/')
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-haven-home-staging/', '/compare/companies/mybnbdesign-vs-vacay-in-tucson/', '/compare/companies/mybnbdesign-vs-kb-design-757/')
new_canonical_paths += ('/compare/the-cozy-palette-pricing/', '/compare/nobo-interiors-pricing/', '/compare/short-stay-studio-pricing/')
new_canonical_paths += ('/alternatives/the-cozy-palette-alternative/', '/alternatives/nobo-interiors-alternative/', '/alternatives/short-stay-studio-alternative/')
new_canonical_paths += ('/compare/companies/mybnbdesign-vs-the-cozy-palette/', '/compare/companies/mybnbdesign-vs-nobo-interiors/', '/compare/companies/mybnbdesign-vs-short-stay-studio/')
new_canonical_paths += ('/blog/norfolk-airbnb-interior-design-cost/', '/blog/norfolk-airbnb-furnishing-packages/')
for norfolk_path in ('/blog/norfolk-airbnb-interior-design-cost/', '/blog/norfolk-airbnb-furnishing-packages/', '/markets/norfolk-va.html'):
    reviewed_dates[ORIGIN + norfolk_path] = '2026-12-14'
new_canonical_paths += ('/blog/spokane-airbnb-interior-design-cost/', '/blog/spokane-airbnb-furnishing-packages/', '/compare/spokane-airbnb-furnishing-provider-alternatives/')
for spokane_path in ('/blog/spokane-airbnb-interior-design-cost/', '/blog/spokane-airbnb-furnishing-packages/', '/compare/spokane-airbnb-furnishing-provider-alternatives/', '/markets/spokane-wa.html'):
    reviewed_dates[ORIGIN + spokane_path] = '2026-12-14'
new_canonical_paths += ('/blog/tacoma-airbnb-interior-design-cost/', '/blog/tacoma-airbnb-furnishing-packages/')
for tacoma_path in ('/blog/tacoma-airbnb-interior-design-cost/', '/blog/tacoma-airbnb-furnishing-packages/', '/markets/tacoma-wa.html'):
    reviewed_dates[ORIGIN + tacoma_path] = '2026-12-14'
new_canonical_paths += ('/blog/baton-rouge-airbnb-interior-design-cost/', '/blog/baton-rouge-airbnb-furnishing-packages/')
for baton_rouge_path in ('/blog/baton-rouge-airbnb-interior-design-cost/', '/blog/baton-rouge-airbnb-furnishing-packages/', '/markets/baton-rouge-la.html'):
    reviewed_dates[ORIGIN + baton_rouge_path] = '2026-12-14'
new_canonical_paths += ('/blog/hialeah-airbnb-interior-design-cost/', '/blog/hialeah-airbnb-furnishing-packages/')
for hialeah_path in ('/blog/hialeah-airbnb-interior-design-cost/', '/blog/hialeah-airbnb-furnishing-packages/', '/markets/hialeah-fl.html'):
    reviewed_dates[ORIGIN + hialeah_path] = '2026-12-14'
new_canonical_paths += ('/blog/sarasota-airbnb-interior-design-cost/', '/blog/sarasota-airbnb-furnishing-packages/')
for sarasota_path in ('/blog/sarasota-airbnb-interior-design-cost/', '/blog/sarasota-airbnb-furnishing-packages/', '/markets/sarasota-fl.html'):
    reviewed_dates[ORIGIN + sarasota_path] = '2026-12-14'
new_canonical_paths += ('/blog/santa-clarita-airbnb-interior-design-cost/', '/blog/santa-clarita-airbnb-furnishing-packages/')
for santa_clarita_path in ('/blog/santa-clarita-airbnb-interior-design-cost/', '/blog/santa-clarita-airbnb-furnishing-packages/', '/markets/santa-clarita-ca.html'):
    reviewed_dates[ORIGIN + santa_clarita_path] = '2026-12-14'
new_canonical_paths += ('/compare/sarasota-airbnb-furnishing-provider-alternatives/',)
for sarasota_path in ('/compare/sarasota-airbnb-furnishing-provider-alternatives/', '/blog/sarasota-airbnb-interior-design-cost/', '/blog/sarasota-airbnb-furnishing-packages/', '/blog/vacation-rental-interior-designer-sarasota/', '/markets/sarasota-fl.html'):
    reviewed_dates[ORIGIN + sarasota_path] = '2026-12-14'
new_canonical_paths += ('/blog/fremont-airbnb-interior-design-cost/', '/blog/fremont-airbnb-furnishing-packages/', '/compare/fremont-airbnb-furnishing-provider-alternatives/')
for fremont_path in ('/blog/fremont-airbnb-interior-design-cost/', '/blog/fremont-airbnb-furnishing-packages/', '/compare/fremont-airbnb-furnishing-provider-alternatives/', '/markets/fremont-ca.html'):
    reviewed_dates[ORIGIN + fremont_path] = '2026-12-14'
new_canonical_paths += ('/blog/modesto-airbnb-interior-design-cost/', '/blog/modesto-airbnb-furnishing-packages/', '/compare/modesto-airbnb-furnishing-provider-alternatives/')
for modesto_path in ('/blog/modesto-airbnb-interior-design-cost/', '/blog/modesto-airbnb-furnishing-packages/', '/compare/modesto-airbnb-furnishing-provider-alternatives/', '/markets/modesto-ca.html'):
    reviewed_dates[ORIGIN + modesto_path] = '2026-12-14'
new_canonical_paths += ('/blog/sioux-falls-airbnb-interior-design-cost/', '/blog/sioux-falls-airbnb-furnishing-packages/', '/compare/sioux-falls-airbnb-furnishing-provider-alternatives/')
for sioux_falls_path in ('/blog/sioux-falls-airbnb-interior-design-cost/', '/blog/sioux-falls-airbnb-furnishing-packages/', '/compare/sioux-falls-airbnb-furnishing-provider-alternatives/', '/markets/sioux-falls-sd.html'):
    reviewed_dates[ORIGIN + sioux_falls_path] = '2026-12-14'
new_canonical_paths += ('/blog/worcester-airbnb-interior-design-cost/', '/blog/worcester-airbnb-furnishing-packages/', '/compare/worcester-airbnb-furnishing-provider-alternatives/')
for worcester_path in ('/blog/worcester-airbnb-interior-design-cost/', '/blog/worcester-airbnb-furnishing-packages/', '/compare/worcester-airbnb-furnishing-provider-alternatives/', '/markets/worcester-ma.html'):
    reviewed_dates[ORIGIN + worcester_path] = '2026-12-14'
new_canonical_paths += ('/blog/savannah-airbnb-interior-design-cost/', '/blog/savannah-airbnb-furnishing-packages/', '/compare/savannah-airbnb-furnishing-provider-alternatives/')
for savannah_path in ('/blog/savannah-airbnb-interior-design-cost/', '/blog/savannah-airbnb-furnishing-packages/', '/compare/savannah-airbnb-furnishing-provider-alternatives/', '/markets/savannah-ga.html'):
    reviewed_dates[ORIGIN + savannah_path] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-savannah/'] = '2026-12-14'
new_canonical_paths += ('/blog/moreno-valley-airbnb-interior-design-cost/', '/blog/moreno-valley-airbnb-furnishing-packages/', '/compare/moreno-valley-airbnb-furnishing-provider-alternatives/')
for moreno_valley_path in ('/blog/moreno-valley-airbnb-interior-design-cost/', '/blog/moreno-valley-airbnb-furnishing-packages/', '/compare/moreno-valley-airbnb-furnishing-provider-alternatives/', '/markets/moreno-valley-ca.html'):
    reviewed_dates[ORIGIN + moreno_valley_path] = '2026-12-14'
new_canonical_paths += ('/blog/providence-airbnb-interior-design-cost/', '/blog/providence-airbnb-furnishing-packages/', '/compare/providence-airbnb-furnishing-provider-alternatives/')
for providence_path in ('/blog/providence-airbnb-interior-design-cost/', '/blog/providence-airbnb-furnishing-packages/', '/compare/providence-airbnb-furnishing-provider-alternatives/', '/markets/providence-ri.html'):
    reviewed_dates[ORIGIN + providence_path] = '2026-12-14'
new_canonical_paths += ('/blog/san-bernardino-airbnb-interior-design-cost/', '/blog/san-bernardino-airbnb-furnishing-packages/', '/compare/san-bernardino-airbnb-furnishing-provider-alternatives/')
for san_bernardino_path in ('/blog/san-bernardino-airbnb-interior-design-cost/', '/blog/san-bernardino-airbnb-furnishing-packages/', '/compare/san-bernardino-airbnb-furnishing-provider-alternatives/', '/markets/san-bernardino-ca.html'):
    reviewed_dates[ORIGIN + san_bernardino_path] = '2026-12-14'
new_canonical_paths += ('/blog/west-palm-beach-airbnb-interior-design-cost/', '/blog/west-palm-beach-airbnb-furnishing-packages/', '/compare/west-palm-beach-airbnb-furnishing-provider-alternatives/')
for west_palm_beach_path in ('/blog/west-palm-beach-airbnb-interior-design-cost/', '/blog/west-palm-beach-airbnb-furnishing-packages/', '/compare/west-palm-beach-airbnb-furnishing-provider-alternatives/', '/markets/west-palm-beach-fl.html', '/'):
    reviewed_dates[ORIGIN + west_palm_beach_path] = '2026-12-14'
new_canonical_paths += ('/blog/delray-beach-airbnb-interior-design-cost/', '/blog/delray-beach-airbnb-furnishing-packages/', '/compare/delray-beach-airbnb-furnishing-provider-alternatives/')
for delray_beach_path in ('/blog/delray-beach-airbnb-interior-design-cost/', '/blog/delray-beach-airbnb-furnishing-packages/', '/compare/delray-beach-airbnb-furnishing-provider-alternatives/', '/markets/delray-beach-fl.html'):
    reviewed_dates[ORIGIN + delray_beach_path] = '2026-12-14'
new_canonical_paths += ('/blog/palm-beach-gardens-airbnb-interior-design-cost/', '/blog/palm-beach-gardens-airbnb-furnishing-packages/', '/compare/palm-beach-gardens-airbnb-furnishing-provider-alternatives/')
for palm_beach_gardens_path in ('/blog/palm-beach-gardens-airbnb-interior-design-cost/', '/blog/palm-beach-gardens-airbnb-furnishing-packages/', '/compare/palm-beach-gardens-airbnb-furnishing-provider-alternatives/', '/markets/palm-beach-gardens-fl.html', '/'):
    reviewed_dates[ORIGIN + palm_beach_gardens_path] = '2026-12-14'
new_canonical_paths += ('/blog/jupiter-airbnb-interior-design-cost/', '/blog/jupiter-airbnb-furnishing-packages/', '/compare/jupiter-airbnb-furnishing-provider-alternatives/')
for jupiter_path in ('/blog/jupiter-airbnb-interior-design-cost/', '/blog/jupiter-airbnb-furnishing-packages/', '/compare/jupiter-airbnb-furnishing-provider-alternatives/', '/markets/jupiter-fl.html', '/'):
    reviewed_dates[ORIGIN + jupiter_path] = '2026-12-14'
new_canonical_paths += ('/compare/lake-worth-beach-airbnb-furnishing-provider-alternatives/',)
for lake_worth_path in ('/compare/lake-worth-beach-airbnb-furnishing-provider-alternatives/', '/markets/lake-worth-beach-fl.html', '/blog/lake-worth-beach-airbnb-interior-design-cost/', '/blog/lake-worth-beach-airbnb-furnishing-packages/', '/markets/delray-beach-fl.html', '/markets/south-florida.html'):
    reviewed_dates[ORIGIN + lake_worth_path] = '2026-12-14'
new_canonical_paths += ('/blog/boca-raton-airbnb-interior-design-cost/', '/blog/boca-raton-airbnb-furnishing-packages/', '/compare/boca-raton-airbnb-furnishing-provider-alternatives/')
for boca_raton_path in ('/blog/boca-raton-airbnb-interior-design-cost/', '/blog/boca-raton-airbnb-furnishing-packages/', '/compare/boca-raton-airbnb-furnishing-provider-alternatives/', '/markets/boca-raton-fl.html', '/'):
    reviewed_dates[ORIGIN + boca_raton_path] = '2026-12-14'
for service_intent_path in ('/', '/services.html', '/blog/best-airbnb-furniture-sources.html', '/blog/airbnb-furniture-assembly-installation.html'):
    reviewed_dates[ORIGIN + service_intent_path] = '2026-12-14'
new_canonical_paths += ('/blog/pompano-beach-airbnb-interior-design-cost/', '/blog/pompano-beach-airbnb-furnishing-packages/', '/compare/pompano-beach-airbnb-furnishing-provider-alternatives/')
for pompano_beach_path in ('/blog/pompano-beach-airbnb-interior-design-cost/', '/blog/pompano-beach-airbnb-furnishing-packages/', '/compare/pompano-beach-airbnb-furnishing-provider-alternatives/', '/markets/pompano-beach-fl.html'):
    reviewed_dates[ORIGIN + pompano_beach_path] = '2026-12-14'
for hostgpo_buyer_path in ('/compare/companies/hostgpo-vs-designs-to-amaze/', '/compare/companies/hostgpo-vs-navilize/'):
    reviewed_dates[ORIGIN + hostgpo_buyer_path] = '2026-12-14'
new_canonical_paths += ('/blog/fontana-airbnb-interior-design-cost/', '/blog/fontana-airbnb-furnishing-packages/', '/compare/fontana-airbnb-furnishing-provider-alternatives/')
for fontana_path in ('/blog/fontana-airbnb-interior-design-cost/', '/blog/fontana-airbnb-furnishing-packages/', '/compare/fontana-airbnb-furnishing-provider-alternatives/', '/markets/fontana-ca.html'):
    reviewed_dates[ORIGIN + fontana_path] = '2026-12-14'
new_canonical_paths += ('/blog/yonkers-airbnb-interior-design-cost/', '/blog/yonkers-airbnb-furnishing-packages/', '/compare/yonkers-airbnb-furnishing-provider-alternatives/')
for yonkers_path in ('/blog/yonkers-airbnb-interior-design-cost/', '/blog/yonkers-airbnb-furnishing-packages/', '/compare/yonkers-airbnb-furnishing-provider-alternatives/', '/markets/yonkers-ny.html'):
    reviewed_dates[ORIGIN + yonkers_path] = '2026-12-14'
new_canonical_paths += ('/blog/des-moines-airbnb-interior-design-cost/', '/blog/des-moines-airbnb-furnishing-packages/', '/compare/des-moines-airbnb-furnishing-provider-alternatives/')
for des_moines_path in ('/blog/des-moines-airbnb-interior-design-cost/', '/blog/des-moines-airbnb-furnishing-packages/', '/compare/des-moines-airbnb-furnishing-provider-alternatives/', '/markets/des-moines-ia.html'):
    reviewed_dates[ORIGIN + des_moines_path] = '2026-12-14'
new_canonical_paths += ('/blog/grand-prairie-airbnb-interior-design-cost/', '/blog/grand-prairie-airbnb-furnishing-packages/', '/compare/grand-prairie-airbnb-furnishing-provider-alternatives/')
for grand_prairie_path in ('/blog/grand-prairie-airbnb-interior-design-cost/', '/blog/grand-prairie-airbnb-furnishing-packages/', '/compare/grand-prairie-airbnb-furnishing-provider-alternatives/', '/markets/grand-prairie-tx.html'):
    reviewed_dates[ORIGIN + grand_prairie_path] = '2026-12-14'
new_canonical_paths += ('/blog/fayetteville-airbnb-interior-design-cost/', '/blog/fayetteville-airbnb-furnishing-packages/', '/compare/fayetteville-airbnb-furnishing-provider-alternatives/')
for fayetteville_path in ('/blog/fayetteville-airbnb-interior-design-cost/', '/blog/fayetteville-airbnb-furnishing-packages/', '/compare/fayetteville-airbnb-furnishing-provider-alternatives/', '/markets/fayetteville-nc.html'):
    reviewed_dates[ORIGIN + fayetteville_path] = '2026-12-14'
new_canonical_paths += ('/blog/little-rock-airbnb-interior-design-cost/', '/blog/little-rock-airbnb-furnishing-packages/', '/compare/little-rock-airbnb-furnishing-provider-alternatives/')
for little_rock_path in ('/blog/little-rock-airbnb-interior-design-cost/', '/blog/little-rock-airbnb-furnishing-packages/', '/compare/little-rock-airbnb-furnishing-provider-alternatives/', '/markets/little-rock-ar.html'):
    reviewed_dates[ORIGIN + little_rock_path] = '2026-12-14'
new_canonical_paths += ('/blog/rochester-airbnb-interior-design-cost/', '/blog/rochester-airbnb-furnishing-packages/', '/compare/rochester-airbnb-furnishing-provider-alternatives/')
for rochester_path in ('/blog/rochester-airbnb-interior-design-cost/', '/blog/rochester-airbnb-furnishing-packages/', '/compare/rochester-airbnb-furnishing-provider-alternatives/', '/markets/rochester-ny.html'):
    reviewed_dates[ORIGIN + rochester_path] = '2026-12-14'
new_canonical_paths += ('/blog/amarillo-airbnb-interior-design-cost/', '/blog/amarillo-airbnb-furnishing-packages/', '/compare/amarillo-airbnb-furnishing-provider-alternatives/')
for amarillo_path in ('/blog/amarillo-airbnb-interior-design-cost/', '/blog/amarillo-airbnb-furnishing-packages/', '/compare/amarillo-airbnb-furnishing-provider-alternatives/', '/markets/amarillo-tx.html'):
    reviewed_dates[ORIGIN + amarillo_path] = '2026-12-14'
new_canonical_paths += ('/blog/tallahassee-airbnb-interior-design-cost/', '/blog/tallahassee-airbnb-furnishing-packages/', '/compare/tallahassee-airbnb-furnishing-provider-alternatives/')
for tallahassee_path in ('/blog/tallahassee-airbnb-interior-design-cost/', '/blog/tallahassee-airbnb-furnishing-packages/', '/compare/tallahassee-airbnb-furnishing-provider-alternatives/', '/markets/tallahassee-fl.html'):
    reviewed_dates[ORIGIN + tallahassee_path] = '2026-12-14'
new_canonical_paths += ('/blog/overland-park-airbnb-interior-design-cost/', '/blog/overland-park-airbnb-furnishing-packages/', '/compare/overland-park-airbnb-furnishing-provider-alternatives/')
for overland_park_path in ('/blog/overland-park-airbnb-interior-design-cost/', '/blog/overland-park-airbnb-furnishing-packages/', '/compare/overland-park-airbnb-furnishing-provider-alternatives/', '/markets/overland-park-ks.html'):
    reviewed_dates[ORIGIN + overland_park_path] = '2026-12-14'
new_canonical_paths += ('/blog/columbus-georgia-airbnb-interior-design-cost/', '/blog/columbus-georgia-airbnb-furnishing-packages/', '/compare/columbus-georgia-airbnb-furnishing-provider-alternatives/')
for columbus_ga_path in ('/blog/columbus-georgia-airbnb-interior-design-cost/', '/blog/columbus-georgia-airbnb-furnishing-packages/', '/compare/columbus-georgia-airbnb-furnishing-provider-alternatives/', '/markets/columbus-ga.html'):
    reviewed_dates[ORIGIN + columbus_ga_path] = '2026-12-14'
new_canonical_paths += ('/blog/knoxville-airbnb-interior-design-cost/', '/blog/knoxville-airbnb-furnishing-packages/', '/compare/knoxville-airbnb-furnishing-provider-alternatives/')
for knoxville_path in ('/blog/knoxville-airbnb-interior-design-cost/', '/blog/knoxville-airbnb-furnishing-packages/', '/compare/knoxville-airbnb-furnishing-provider-alternatives/', '/markets/knoxville-tn.html'):
    reviewed_dates[ORIGIN + knoxville_path] = '2026-12-14'
new_canonical_paths += ('/blog/augusta-airbnb-interior-design-cost/', '/blog/augusta-airbnb-furnishing-packages/', '/compare/augusta-airbnb-furnishing-provider-alternatives/')
for augusta_path in ('/blog/augusta-airbnb-interior-design-cost/', '/blog/augusta-airbnb-furnishing-packages/', '/compare/augusta-airbnb-furnishing-provider-alternatives/', '/markets/augusta-ga.html'):
    reviewed_dates[ORIGIN + augusta_path] = '2026-12-14'
new_canonical_paths += ('/blog/grand-rapids-airbnb-interior-design-cost/', '/blog/grand-rapids-airbnb-furnishing-packages/', '/compare/grand-rapids-airbnb-furnishing-provider-alternatives/')
for grand_rapids_path in ('/blog/grand-rapids-airbnb-interior-design-cost/', '/blog/grand-rapids-airbnb-furnishing-packages/', '/compare/grand-rapids-airbnb-furnishing-provider-alternatives/', '/markets/grand-rapids-mi.html'):
    reviewed_dates[ORIGIN + grand_rapids_path] = '2026-12-14'
new_canonical_paths += ('/blog/peoria-arizona-airbnb-interior-design-cost/', '/blog/peoria-arizona-airbnb-furnishing-packages/', '/compare/peoria-arizona-airbnb-furnishing-provider-alternatives/')
for peoria_path in ('/blog/peoria-arizona-airbnb-interior-design-cost/', '/blog/peoria-arizona-airbnb-furnishing-packages/', '/compare/peoria-arizona-airbnb-furnishing-provider-alternatives/', '/markets/peoria-az.html'):
    reviewed_dates[ORIGIN + peoria_path] = '2026-12-14'
new_canonical_paths += ('/blog/mobile-alabama-airbnb-interior-design-cost/', '/blog/mobile-alabama-airbnb-furnishing-packages/', '/compare/mobile-alabama-airbnb-furnishing-provider-alternatives/')
for mobile_path in ('/blog/mobile-alabama-airbnb-interior-design-cost/', '/blog/mobile-alabama-airbnb-furnishing-packages/', '/compare/mobile-alabama-airbnb-furnishing-provider-alternatives/', '/markets/mobile-al.html'):
    reviewed_dates[ORIGIN + mobile_path] = '2026-12-14'
new_canonical_paths += ('/blog/vancouver-washington-airbnb-interior-design-cost/', '/blog/vancouver-washington-airbnb-furnishing-packages/', '/compare/vancouver-washington-airbnb-furnishing-provider-alternatives/')
for vancouver_path in ('/blog/vancouver-washington-airbnb-interior-design-cost/', '/blog/vancouver-washington-airbnb-furnishing-packages/', '/compare/vancouver-washington-airbnb-furnishing-provider-alternatives/', '/markets/vancouver-wa.html'):
    reviewed_dates[ORIGIN + vancouver_path] = '2026-12-14'
new_canonical_paths += ('/blog/oxnard-airbnb-interior-design-cost/', '/blog/oxnard-airbnb-furnishing-packages/', '/compare/oxnard-airbnb-furnishing-provider-alternatives/')
for oxnard_path in ('/blog/oxnard-airbnb-interior-design-cost/', '/blog/oxnard-airbnb-furnishing-packages/', '/compare/oxnard-airbnb-furnishing-provider-alternatives/', '/markets/oxnard-ca.html'):
    reviewed_dates[ORIGIN + oxnard_path] = '2026-12-14'
new_canonical_paths += ('/blog/montgomery-airbnb-interior-design-cost/', '/blog/montgomery-airbnb-furnishing-packages/', '/compare/montgomery-airbnb-furnishing-provider-alternatives/')
for montgomery_path in ('/blog/montgomery-airbnb-interior-design-cost/', '/blog/montgomery-airbnb-furnishing-packages/', '/compare/montgomery-airbnb-furnishing-provider-alternatives/', '/markets/montgomery-al.html'):
    reviewed_dates[ORIGIN + montgomery_path] = '2026-12-14'
new_canonical_paths += ('/blog/chattanooga-airbnb-interior-design-cost/', '/blog/chattanooga-airbnb-furnishing-packages/', '/compare/chattanooga-airbnb-furnishing-provider-alternatives/')
for chattanooga_path in ('/blog/chattanooga-airbnb-interior-design-cost/', '/blog/chattanooga-airbnb-furnishing-packages/', '/compare/chattanooga-airbnb-furnishing-provider-alternatives/', '/markets/chattanooga-tn.html'):
    reviewed_dates[ORIGIN + chattanooga_path] = '2026-12-14'
new_canonical_paths += ('/blog/brownsville-airbnb-interior-design-cost/', '/blog/brownsville-airbnb-furnishing-packages/', '/compare/brownsville-airbnb-furnishing-provider-alternatives/')
for brownsville_path in ('/blog/brownsville-airbnb-interior-design-cost/', '/blog/brownsville-airbnb-furnishing-packages/', '/compare/brownsville-airbnb-furnishing-provider-alternatives/', '/markets/brownsville-tx.html'):
    reviewed_dates[ORIGIN + brownsville_path] = '2026-12-14'
new_canonical_paths += ('/blog/huntington-beach-airbnb-interior-design-cost/', '/blog/huntington-beach-airbnb-furnishing-packages/', '/compare/huntington-beach-airbnb-furnishing-provider-alternatives/')
for huntington_beach_path in ('/blog/huntington-beach-airbnb-interior-design-cost/', '/blog/huntington-beach-airbnb-furnishing-packages/', '/compare/huntington-beach-airbnb-furnishing-provider-alternatives/', '/markets/huntington-beach-ca.html'):
    reviewed_dates[ORIGIN + huntington_beach_path] = '2026-12-14'
new_canonical_paths += ('/blog/tempe-airbnb-interior-design-cost/', '/blog/tempe-airbnb-furnishing-packages/', '/compare/tempe-airbnb-furnishing-provider-alternatives/')
for tempe_path in ('/blog/tempe-airbnb-interior-design-cost/', '/blog/tempe-airbnb-furnishing-packages/', '/compare/tempe-airbnb-furnishing-provider-alternatives/', '/markets/tempe-az.html'):
    reviewed_dates[ORIGIN + tempe_path] = '2026-12-14'
new_canonical_paths += ('/blog/akron-airbnb-interior-design-cost/', '/blog/akron-airbnb-furnishing-packages/', '/compare/akron-airbnb-furnishing-provider-alternatives/')
for akron_path in ('/blog/akron-airbnb-interior-design-cost/', '/blog/akron-airbnb-furnishing-packages/', '/compare/akron-airbnb-furnishing-provider-alternatives/', '/markets/akron-oh.html'):
    reviewed_dates[ORIGIN + akron_path] = '2026-12-14'
new_canonical_paths += ('/blog/clarksville-airbnb-interior-design-cost/', '/blog/clarksville-airbnb-furnishing-packages/', '/compare/clarksville-airbnb-furnishing-provider-alternatives/')
for clarksville_path in ('/blog/clarksville-airbnb-interior-design-cost/', '/blog/clarksville-airbnb-furnishing-packages/', '/compare/clarksville-airbnb-furnishing-provider-alternatives/', '/markets/clarksville-tn.html'):
    reviewed_dates[ORIGIN + clarksville_path] = '2026-12-14'
new_canonical_paths += ('/blog/ontario-california-airbnb-interior-design-cost/', '/blog/ontario-california-airbnb-furnishing-packages/', '/compare/ontario-california-airbnb-furnishing-provider-alternatives/')
for ontario_path in ('/blog/ontario-california-airbnb-interior-design-cost/', '/blog/ontario-california-airbnb-furnishing-packages/', '/compare/ontario-california-airbnb-furnishing-provider-alternatives/', '/markets/ontario-ca.html'):
    reviewed_dates[ORIGIN + ontario_path] = '2026-12-14'
new_canonical_paths += ('/blog/elk-grove-airbnb-interior-design-cost/', '/blog/elk-grove-airbnb-furnishing-packages/', '/compare/elk-grove-airbnb-furnishing-provider-alternatives/')
for elk_grove_path in ('/blog/elk-grove-airbnb-interior-design-cost/', '/blog/elk-grove-airbnb-furnishing-packages/', '/compare/elk-grove-airbnb-furnishing-provider-alternatives/', '/markets/elk-grove-ca.html'):
    reviewed_dates[ORIGIN + elk_grove_path] = '2026-12-14'
new_canonical_paths += ('/blog/cary-airbnb-interior-design-cost/', '/blog/cary-airbnb-furnishing-packages/', '/compare/cary-airbnb-furnishing-provider-alternatives/')
for cary_path in ('/blog/cary-airbnb-interior-design-cost/', '/blog/cary-airbnb-furnishing-packages/', '/compare/cary-airbnb-furnishing-provider-alternatives/', '/markets/cary-nc.html'):
    reviewed_dates[ORIGIN + cary_path] = '2026-12-14'
new_canonical_paths += ('/blog/newport-news-airbnb-interior-design-cost/', '/blog/newport-news-airbnb-furnishing-packages/', '/compare/newport-news-airbnb-furnishing-provider-alternatives/')
for newport_news_path in ('/blog/newport-news-airbnb-interior-design-cost/', '/blog/newport-news-airbnb-furnishing-packages/', '/compare/newport-news-airbnb-furnishing-provider-alternatives/', '/markets/newport-news-va.html'):
    reviewed_dates[ORIGIN + newport_news_path] = '2026-12-14'
new_canonical_paths += ('/blog/salem-oregon-airbnb-interior-design-cost/', '/blog/salem-oregon-airbnb-furnishing-packages/', '/compare/salem-oregon-airbnb-furnishing-provider-alternatives/')
for salem_path in ('/blog/salem-oregon-airbnb-interior-design-cost/', '/blog/salem-oregon-airbnb-furnishing-packages/', '/compare/salem-oregon-airbnb-furnishing-provider-alternatives/', '/markets/salem-or.html'):
    reviewed_dates[ORIGIN + salem_path] = '2026-12-14'
new_canonical_paths += ('/blog/santa-rosa-airbnb-interior-design-cost/', '/blog/santa-rosa-airbnb-furnishing-packages/', '/compare/santa-rosa-airbnb-furnishing-provider-alternatives/')
for santa_rosa_path in ('/blog/santa-rosa-airbnb-interior-design-cost/', '/blog/santa-rosa-airbnb-furnishing-packages/', '/compare/santa-rosa-airbnb-furnishing-provider-alternatives/', '/markets/santa-rosa-ca.html'):
    reviewed_dates[ORIGIN + santa_rosa_path] = '2026-12-14'
new_canonical_paths += ('/blog/eugene-airbnb-interior-design-cost/', '/blog/eugene-airbnb-furnishing-packages/', '/compare/eugene-airbnb-furnishing-provider-alternatives/')
for eugene_path in ('/blog/eugene-airbnb-interior-design-cost/', '/blog/eugene-airbnb-furnishing-packages/', '/compare/eugene-airbnb-furnishing-provider-alternatives/', '/markets/eugene-or.html'):
    reviewed_dates[ORIGIN + eugene_path] = '2026-12-14'
new_canonical_paths += ('/blog/rancho-cucamonga-airbnb-interior-design-cost/', '/blog/rancho-cucamonga-airbnb-furnishing-packages/', '/compare/rancho-cucamonga-airbnb-furnishing-provider-alternatives/')
for rancho_cucamonga_path in ('/blog/rancho-cucamonga-airbnb-interior-design-cost/', '/blog/rancho-cucamonga-airbnb-furnishing-packages/', '/compare/rancho-cucamonga-airbnb-furnishing-provider-alternatives/', '/markets/rancho-cucamonga-ca.html'):
    reviewed_dates[ORIGIN + rancho_cucamonga_path] = '2026-12-14'
new_canonical_paths += ('/blog/pembroke-pines-airbnb-interior-design-cost/', '/blog/pembroke-pines-airbnb-furnishing-packages/', '/compare/pembroke-pines-airbnb-furnishing-provider-alternatives/')
for pembroke_pines_path in ('/blog/pembroke-pines-airbnb-interior-design-cost/', '/blog/pembroke-pines-airbnb-furnishing-packages/', '/compare/pembroke-pines-airbnb-furnishing-provider-alternatives/', '/markets/pembroke-pines-fl.html'):
    reviewed_dates[ORIGIN + pembroke_pines_path] = '2026-12-14'
new_canonical_paths += ('/blog/shreveport-airbnb-interior-design-cost/', '/blog/shreveport-airbnb-furnishing-packages/', '/compare/shreveport-airbnb-furnishing-provider-alternatives/')
for shreveport_path in ('/blog/shreveport-airbnb-interior-design-cost/', '/blog/shreveport-airbnb-furnishing-packages/', '/compare/shreveport-airbnb-furnishing-provider-alternatives/', '/markets/shreveport-la.html'):
    reviewed_dates[ORIGIN + shreveport_path] = '2026-12-14'
new_canonical_paths += ('/blog/surprise-airbnb-interior-design-cost/', '/blog/surprise-airbnb-furnishing-packages/', '/compare/surprise-airbnb-furnishing-provider-alternatives/')
for surprise_path in ('/blog/surprise-airbnb-interior-design-cost/', '/blog/surprise-airbnb-furnishing-packages/', '/compare/surprise-airbnb-furnishing-provider-alternatives/', '/markets/surprise-az.html'):
    reviewed_dates[ORIGIN + surprise_path] = '2026-12-14'
new_canonical_paths += ('/blog/fort-collins-airbnb-interior-design-cost/', '/blog/fort-collins-airbnb-furnishing-packages/', '/compare/fort-collins-airbnb-furnishing-provider-alternatives/')
for fort_collins_path in ('/blog/fort-collins-airbnb-interior-design-cost/', '/blog/fort-collins-airbnb-furnishing-packages/', '/compare/fort-collins-airbnb-furnishing-provider-alternatives/', '/markets/fort-collins-co.html'):
    reviewed_dates[ORIGIN + fort_collins_path] = '2026-12-14'
new_canonical_paths += ('/blog/murfreesboro-airbnb-interior-design-cost/', '/blog/murfreesboro-airbnb-furnishing-packages/', '/compare/murfreesboro-airbnb-furnishing-provider-alternatives/')
for murfreesboro_path in ('/blog/murfreesboro-airbnb-interior-design-cost/', '/blog/murfreesboro-airbnb-furnishing-packages/', '/compare/murfreesboro-airbnb-furnishing-provider-alternatives/', '/markets/murfreesboro-tn.html'):
    reviewed_dates[ORIGIN + murfreesboro_path] = '2026-12-14'
new_canonical_paths += ('/blog/oceanside-airbnb-interior-design-cost/', '/blog/oceanside-airbnb-furnishing-packages/', '/compare/oceanside-airbnb-furnishing-provider-alternatives/')
for oceanside_path in ('/blog/oceanside-airbnb-interior-design-cost/', '/blog/oceanside-airbnb-furnishing-packages/', '/compare/oceanside-airbnb-furnishing-provider-alternatives/', '/markets/oceanside-ca.html'):
    reviewed_dates[ORIGIN + oceanside_path] = '2026-12-14'
new_canonical_paths += ('/blog/garden-grove-airbnb-interior-design-cost/', '/blog/garden-grove-airbnb-furnishing-packages/', '/compare/garden-grove-airbnb-furnishing-provider-alternatives/')
for garden_grove_path in ('/blog/garden-grove-airbnb-interior-design-cost/', '/blog/garden-grove-airbnb-furnishing-packages/', '/compare/garden-grove-airbnb-furnishing-provider-alternatives/', '/markets/garden-grove-ca.html'):
    reviewed_dates[ORIGIN + garden_grove_path] = '2026-12-14'
new_canonical_paths += ('/blog/lancaster-california-airbnb-interior-design-cost/', '/blog/lancaster-california-airbnb-furnishing-packages/', '/compare/lancaster-california-airbnb-furnishing-provider-alternatives/')
for lancaster_path in ('/blog/lancaster-california-airbnb-interior-design-cost/', '/blog/lancaster-california-airbnb-furnishing-packages/', '/compare/lancaster-california-airbnb-furnishing-provider-alternatives/', '/markets/lancaster-ca.html'):
    reviewed_dates[ORIGIN + lancaster_path] = '2026-12-14'
new_canonical_paths += ('/blog/springfield-missouri-airbnb-interior-design-cost/', '/blog/springfield-missouri-airbnb-furnishing-packages/', '/compare/springfield-missouri-airbnb-furnishing-provider-alternatives/')
for springfield_path in ('/blog/springfield-missouri-airbnb-interior-design-cost/', '/blog/springfield-missouri-airbnb-furnishing-packages/', '/compare/springfield-missouri-airbnb-furnishing-provider-alternatives/', '/markets/springfield-mo.html'):
    reviewed_dates[ORIGIN + springfield_path] = '2026-12-14'
new_canonical_paths += ('/blog/denton-airbnb-interior-design-cost/', '/blog/denton-airbnb-furnishing-packages/', '/compare/denton-airbnb-furnishing-provider-alternatives/')
for denton_path in ('/blog/denton-airbnb-interior-design-cost/', '/blog/denton-airbnb-furnishing-packages/', '/compare/denton-airbnb-furnishing-provider-alternatives/', '/markets/denton-tx.html'):
    reviewed_dates[ORIGIN + denton_path] = '2026-12-14'
new_canonical_paths += ('/blog/roseville-airbnb-interior-design-cost/', '/blog/roseville-airbnb-furnishing-packages/', '/compare/roseville-airbnb-furnishing-provider-alternatives/')
for roseville_path in ('/blog/roseville-airbnb-interior-design-cost/', '/blog/roseville-airbnb-furnishing-packages/', '/compare/roseville-airbnb-furnishing-provider-alternatives/', '/markets/roseville-ca.html'):
    reviewed_dates[ORIGIN + roseville_path] = '2026-12-14'
new_canonical_paths += ('/blog/killeen-airbnb-interior-design-cost/', '/blog/killeen-airbnb-furnishing-packages/', '/compare/killeen-airbnb-furnishing-provider-alternatives/')
for killeen_path in ('/blog/killeen-airbnb-interior-design-cost/', '/blog/killeen-airbnb-furnishing-packages/', '/compare/killeen-airbnb-furnishing-provider-alternatives/', '/markets/killeen-tx.html'):
    reviewed_dates[ORIGIN + killeen_path] = '2026-12-14'
new_canonical_paths += ('/blog/palmdale-airbnb-interior-design-cost/', '/blog/palmdale-airbnb-furnishing-packages/', '/compare/palmdale-airbnb-furnishing-provider-alternatives/')
for palmdale_path in ('/blog/palmdale-airbnb-interior-design-cost/', '/blog/palmdale-airbnb-furnishing-packages/', '/compare/palmdale-airbnb-furnishing-provider-alternatives/', '/markets/palmdale-ca.html'):
    reviewed_dates[ORIGIN + palmdale_path] = '2026-12-14'
new_canonical_paths += ('/blog/paterson-airbnb-interior-design-cost/', '/blog/paterson-airbnb-furnishing-packages/', '/compare/paterson-airbnb-furnishing-provider-alternatives/')
for paterson_path in ('/blog/paterson-airbnb-interior-design-cost/', '/blog/paterson-airbnb-furnishing-packages/', '/compare/paterson-airbnb-furnishing-provider-alternatives/', '/markets/paterson-nj.html'):
    reviewed_dates[ORIGIN + paterson_path] = '2026-12-14'
new_canonical_paths += ('/blog/corona-airbnb-interior-design-cost/', '/blog/corona-airbnb-furnishing-packages/', '/compare/corona-airbnb-furnishing-provider-alternatives/')
for corona_path in ('/blog/corona-airbnb-interior-design-cost/', '/blog/corona-airbnb-furnishing-packages/', '/compare/corona-airbnb-furnishing-provider-alternatives/', '/markets/corona-ca.html'):
    reviewed_dates[ORIGIN + corona_path] = '2026-12-14'
new_canonical_paths += ('/blog/alexandria-airbnb-interior-design-cost/', '/blog/alexandria-airbnb-furnishing-packages/', '/compare/alexandria-airbnb-furnishing-provider-alternatives/')
for alexandria_path in ('/blog/alexandria-airbnb-interior-design-cost/', '/blog/alexandria-airbnb-furnishing-packages/', '/compare/alexandria-airbnb-furnishing-provider-alternatives/', '/markets/alexandria-va.html'):
    reviewed_dates[ORIGIN + alexandria_path] = '2026-12-14'
new_canonical_paths += ('/blog/salinas-airbnb-interior-design-cost/', '/blog/salinas-airbnb-furnishing-packages/', '/compare/salinas-airbnb-furnishing-provider-alternatives/')
for salinas_path in ('/blog/salinas-airbnb-interior-design-cost/', '/blog/salinas-airbnb-furnishing-packages/', '/compare/salinas-airbnb-furnishing-provider-alternatives/', '/markets/salinas-ca.html'):
    reviewed_dates[ORIGIN + salinas_path] = '2026-12-14'
new_canonical_paths += ('/blog/macon-airbnb-interior-design-cost/', '/blog/macon-airbnb-furnishing-packages/', '/compare/macon-airbnb-furnishing-provider-alternatives/')
for macon_path in ('/blog/macon-airbnb-interior-design-cost/', '/blog/macon-airbnb-furnishing-packages/', '/compare/macon-airbnb-furnishing-provider-alternatives/', '/markets/macon-ga.html'):
    reviewed_dates[ORIGIN + macon_path] = '2026-12-14'
new_canonical_paths += ('/blog/hayward-airbnb-interior-design-cost/', '/blog/hayward-airbnb-furnishing-packages/', '/compare/hayward-airbnb-furnishing-provider-alternatives/')
for hayward_path in ('/blog/hayward-airbnb-interior-design-cost/', '/blog/hayward-airbnb-furnishing-packages/', '/compare/hayward-airbnb-furnishing-provider-alternatives/', '/markets/hayward-ca.html'):
    reviewed_dates[ORIGIN + hayward_path] = '2026-12-14'
new_canonical_paths += ('/blog/hollywood-airbnb-interior-design-cost/', '/blog/hollywood-airbnb-furnishing-packages/', '/compare/hollywood-airbnb-furnishing-provider-alternatives/')
for hollywood_path in ('/blog/hollywood-airbnb-interior-design-cost/', '/blog/hollywood-airbnb-furnishing-packages/', '/compare/hollywood-airbnb-furnishing-provider-alternatives/', '/markets/hollywood-fl.html'):
    reviewed_dates[ORIGIN + hollywood_path] = '2026-12-14'
new_canonical_paths += ('/blog/lakewood-airbnb-interior-design-cost/', '/blog/lakewood-airbnb-furnishing-packages/', '/compare/lakewood-airbnb-furnishing-provider-alternatives/')
for lakewood_path in ('/blog/lakewood-airbnb-interior-design-cost/', '/blog/lakewood-airbnb-furnishing-packages/', '/compare/lakewood-airbnb-furnishing-provider-alternatives/', '/markets/lakewood-co.html'):
    reviewed_dates[ORIGIN + lakewood_path] = '2026-12-14'
new_canonical_paths += ('/blog/sunnyvale-airbnb-interior-design-cost/', '/blog/sunnyvale-airbnb-furnishing-packages/', '/compare/sunnyvale-airbnb-furnishing-provider-alternatives/')
for sunnyvale_path in ('/blog/sunnyvale-airbnb-interior-design-cost/', '/blog/sunnyvale-airbnb-furnishing-packages/', '/compare/sunnyvale-airbnb-furnishing-provider-alternatives/', '/markets/sunnyvale-ca.html'):
    reviewed_dates[ORIGIN + sunnyvale_path] = '2026-12-14'
new_canonical_paths += ('/blog/springfield-ma-airbnb-interior-design-cost/', '/blog/springfield-ma-airbnb-furnishing-packages/', '/compare/springfield-ma-airbnb-furnishing-provider-alternatives/')
for springfield_ma_path in ('/blog/springfield-ma-airbnb-interior-design-cost/', '/blog/springfield-ma-airbnb-furnishing-packages/', '/compare/springfield-ma-airbnb-furnishing-provider-alternatives/', '/markets/springfield-ma.html'):
    reviewed_dates[ORIGIN + springfield_ma_path] = '2026-12-14'
new_canonical_paths += ('/blog/bellevue-airbnb-interior-design-cost/', '/blog/bellevue-airbnb-furnishing-packages/', '/compare/bellevue-airbnb-furnishing-provider-alternatives/')
for bellevue_path in ('/blog/bellevue-airbnb-interior-design-cost/', '/blog/bellevue-airbnb-furnishing-packages/', '/compare/bellevue-airbnb-furnishing-provider-alternatives/', '/markets/bellevue-wa.html'):
    reviewed_dates[ORIGIN + bellevue_path] = '2026-12-14'
new_canonical_paths += ('/blog/naperville-airbnb-interior-design-cost/', '/blog/naperville-airbnb-furnishing-packages/', '/compare/naperville-airbnb-furnishing-provider-alternatives/')
for naperville_path in ('/blog/naperville-airbnb-interior-design-cost/', '/blog/naperville-airbnb-furnishing-packages/', '/compare/naperville-airbnb-furnishing-provider-alternatives/', '/markets/naperville-il.html'):
    reviewed_dates[ORIGIN + naperville_path] = '2026-12-14'
new_canonical_paths += ('/blog/bridgeport-airbnb-interior-design-cost/', '/blog/bridgeport-airbnb-furnishing-packages/', '/compare/bridgeport-airbnb-furnishing-provider-alternatives/')
for bridgeport_path in ('/blog/bridgeport-airbnb-interior-design-cost/', '/blog/bridgeport-airbnb-furnishing-packages/', '/compare/bridgeport-airbnb-furnishing-provider-alternatives/', '/markets/bridgeport-ct.html'):
    reviewed_dates[ORIGIN + bridgeport_path] = '2026-12-14'
new_canonical_paths += ('/blog/joliet-airbnb-interior-design-cost/', '/blog/joliet-airbnb-furnishing-packages/', '/compare/joliet-airbnb-furnishing-provider-alternatives/')
for joliet_path in ('/blog/joliet-airbnb-interior-design-cost/', '/blog/joliet-airbnb-furnishing-packages/', '/compare/joliet-airbnb-furnishing-provider-alternatives/', '/markets/joliet-il.html'):
    reviewed_dates[ORIGIN + joliet_path] = '2026-12-14'
new_canonical_paths += ('/blog/mesquite-airbnb-interior-design-cost/', '/blog/mesquite-airbnb-furnishing-packages/', '/compare/mesquite-airbnb-furnishing-provider-alternatives/')
for mesquite_path in ('/blog/mesquite-airbnb-interior-design-cost/', '/blog/mesquite-airbnb-furnishing-packages/', '/compare/mesquite-airbnb-furnishing-provider-alternatives/', '/markets/mesquite-tx.html'):
    reviewed_dates[ORIGIN + mesquite_path] = '2026-12-14'
new_canonical_paths += ('/blog/mcallen-airbnb-interior-design-cost/', '/blog/mcallen-airbnb-furnishing-packages/', '/compare/mcallen-airbnb-furnishing-provider-alternatives/')
for mcallen_path in ('/blog/mcallen-airbnb-interior-design-cost/', '/blog/mcallen-airbnb-furnishing-packages/', '/compare/mcallen-airbnb-furnishing-provider-alternatives/', '/markets/mcallen-tx.html'):
    reviewed_dates[ORIGIN + mcallen_path] = '2026-12-14'
new_canonical_paths += ('/blog/olathe-airbnb-interior-design-cost/', '/blog/olathe-airbnb-furnishing-packages/', '/compare/olathe-airbnb-furnishing-provider-alternatives/')
for olathe_path in ('/blog/olathe-airbnb-interior-design-cost/', '/blog/olathe-airbnb-furnishing-packages/', '/compare/olathe-airbnb-furnishing-provider-alternatives/', '/markets/olathe-ks.html'):
    reviewed_dates[ORIGIN + olathe_path] = '2026-12-14'
new_canonical_paths += ('/blog/gainesville-airbnb-interior-design-cost/', '/blog/gainesville-airbnb-furnishing-packages/', '/compare/gainesville-airbnb-furnishing-provider-alternatives/')
for gainesville_path in ('/blog/gainesville-airbnb-interior-design-cost/', '/blog/gainesville-airbnb-furnishing-packages/', '/compare/gainesville-airbnb-furnishing-provider-alternatives/', '/markets/gainesville-fl.html'):
    reviewed_dates[ORIGIN + gainesville_path] = '2026-12-14'
new_canonical_paths += ('/blog/pasadena-airbnb-interior-design-cost/', '/blog/pasadena-airbnb-furnishing-packages/', '/compare/pasadena-airbnb-furnishing-provider-alternatives/')
for pasadena_path in ('/blog/pasadena-airbnb-interior-design-cost/', '/blog/pasadena-airbnb-furnishing-packages/', '/compare/pasadena-airbnb-furnishing-provider-alternatives/', '/markets/pasadena-tx.html'):
    reviewed_dates[ORIGIN + pasadena_path] = '2026-12-14'
new_canonical_paths += ('/blog/palm-bay-airbnb-interior-design-cost/', '/blog/palm-bay-airbnb-furnishing-packages/', '/compare/palm-bay-airbnb-furnishing-provider-alternatives/')
for palm_bay_path in ('/blog/palm-bay-airbnb-interior-design-cost/', '/blog/palm-bay-airbnb-furnishing-packages/', '/compare/palm-bay-airbnb-furnishing-provider-alternatives/', '/markets/palm-bay-fl.html'):
    reviewed_dates[ORIGIN + palm_bay_path] = '2026-12-14'
new_canonical_paths += ('/blog/pomona-airbnb-interior-design-cost/', '/blog/pomona-airbnb-furnishing-packages/', '/compare/pomona-airbnb-furnishing-provider-alternatives/')
for pomona_path in ('/blog/pomona-airbnb-interior-design-cost/', '/blog/pomona-airbnb-furnishing-packages/', '/compare/pomona-airbnb-furnishing-provider-alternatives/', '/markets/pomona-ca.html'):
    reviewed_dates[ORIGIN + pomona_path] = '2026-12-14'
new_canonical_paths += ('/blog/waco-airbnb-interior-design-cost/', '/blog/waco-airbnb-furnishing-packages/', '/compare/waco-airbnb-furnishing-provider-alternatives/')
for waco_path in ('/blog/waco-airbnb-interior-design-cost/', '/blog/waco-airbnb-furnishing-packages/', '/compare/waco-airbnb-furnishing-provider-alternatives/', '/markets/waco-tx.html'):
    reviewed_dates[ORIGIN + waco_path] = '2026-12-14'
new_canonical_paths += ('/blog/thornton-airbnb-interior-design-cost/', '/blog/thornton-airbnb-furnishing-packages/', '/compare/thornton-airbnb-furnishing-provider-alternatives/')
for thornton_path in ('/blog/thornton-airbnb-interior-design-cost/', '/blog/thornton-airbnb-furnishing-packages/', '/compare/thornton-airbnb-furnishing-provider-alternatives/', '/markets/thornton-co.html'):
    reviewed_dates[ORIGIN + thornton_path] = '2026-12-14'
new_canonical_paths += ('/blog/midland-airbnb-interior-design-cost/', '/blog/midland-airbnb-furnishing-packages/', '/compare/midland-airbnb-furnishing-provider-alternatives/')
for midland_path in ('/blog/midland-airbnb-interior-design-cost/', '/blog/midland-airbnb-furnishing-packages/', '/compare/midland-airbnb-furnishing-provider-alternatives/', '/markets/midland-tx.html'):
    reviewed_dates[ORIGIN + midland_path] = '2026-12-14'
new_canonical_paths += ('/blog/rockford-airbnb-interior-design-cost/', '/blog/rockford-airbnb-furnishing-packages/', '/compare/rockford-airbnb-furnishing-provider-alternatives/')
for rockford_path in ('/blog/rockford-airbnb-interior-design-cost/', '/blog/rockford-airbnb-furnishing-packages/', '/compare/rockford-airbnb-furnishing-provider-alternatives/', '/markets/rockford-il.html'):
    reviewed_dates[ORIGIN + rockford_path] = '2026-12-14'
new_canonical_paths += ('/blog/columbia-airbnb-interior-design-cost/', '/blog/columbia-airbnb-furnishing-packages/', '/compare/columbia-airbnb-furnishing-provider-alternatives/')
for columbia_path in ('/blog/columbia-airbnb-interior-design-cost/', '/blog/columbia-airbnb-furnishing-packages/', '/compare/columbia-airbnb-furnishing-provider-alternatives/', '/markets/columbia-sc.html'):
    reviewed_dates[ORIGIN + columbia_path] = '2026-12-15'
new_canonical_paths += ('/blog/visalia-airbnb-interior-design-cost/', '/blog/visalia-airbnb-furnishing-packages/', '/compare/visalia-airbnb-furnishing-provider-alternatives/')
for visalia_path in ('/blog/visalia-airbnb-interior-design-cost/', '/blog/visalia-airbnb-furnishing-packages/', '/compare/visalia-airbnb-furnishing-provider-alternatives/', '/markets/visalia-ca.html'):
    reviewed_dates[ORIGIN + visalia_path] = '2026-12-15'
new_canonical_paths += ('/blog/escondido-airbnb-interior-design-cost/', '/blog/escondido-airbnb-furnishing-packages/', '/compare/escondido-airbnb-furnishing-provider-alternatives/')
for escondido_path in ('/blog/escondido-airbnb-interior-design-cost/', '/blog/escondido-airbnb-furnishing-packages/', '/compare/escondido-airbnb-furnishing-provider-alternatives/', '/markets/escondido-ca.html'):
    reviewed_dates[ORIGIN + escondido_path] = '2026-12-15'
new_canonical_paths += ('/blog/syracuse-airbnb-interior-design-cost/', '/blog/syracuse-airbnb-furnishing-packages/', '/compare/syracuse-airbnb-furnishing-provider-alternatives/')
for syracuse_path in ('/blog/syracuse-airbnb-interior-design-cost/', '/blog/syracuse-airbnb-furnishing-packages/', '/compare/syracuse-airbnb-furnishing-provider-alternatives/', '/markets/syracuse-ny.html'):
    reviewed_dates[ORIGIN + syracuse_path] = '2026-12-15'
new_canonical_paths += ('/blog/meridian-airbnb-interior-design-cost/', '/blog/meridian-airbnb-furnishing-packages/', '/compare/meridian-airbnb-furnishing-provider-alternatives/')
for meridian_path in ('/blog/meridian-airbnb-interior-design-cost/', '/blog/meridian-airbnb-furnishing-packages/', '/compare/meridian-airbnb-furnishing-provider-alternatives/', '/markets/meridian-id.html'):
    reviewed_dates[ORIGIN + meridian_path] = '2026-12-15'
new_canonical_paths += ('/blog/miramar-airbnb-interior-design-cost/', '/blog/miramar-airbnb-furnishing-packages/', '/compare/miramar-airbnb-furnishing-provider-alternatives/')
for miramar_path in ('/blog/miramar-airbnb-interior-design-cost/', '/blog/miramar-airbnb-furnishing-packages/', '/compare/miramar-airbnb-furnishing-provider-alternatives/', '/markets/miramar-fl.html'):
    reviewed_dates[ORIGIN + miramar_path] = '2026-12-15'
new_canonical_paths += ('/blog/elizabeth-airbnb-interior-design-cost/', '/blog/elizabeth-airbnb-furnishing-packages/', '/compare/elizabeth-airbnb-furnishing-provider-alternatives/')
for elizabeth_path in ('/blog/elizabeth-airbnb-interior-design-cost/', '/blog/elizabeth-airbnb-furnishing-packages/', '/compare/elizabeth-airbnb-furnishing-provider-alternatives/', '/markets/elizabeth-nj.html'):
    reviewed_dates[ORIGIN + elizabeth_path] = '2026-12-15'
new_canonical_paths += ('/blog/victorville-airbnb-interior-design-cost/', '/blog/victorville-airbnb-furnishing-packages/', '/compare/victorville-airbnb-furnishing-provider-alternatives/')
for victorville_path in ('/blog/victorville-airbnb-interior-design-cost/', '/blog/victorville-airbnb-furnishing-packages/', '/compare/victorville-airbnb-furnishing-provider-alternatives/', '/markets/victorville-ca.html'):
    reviewed_dates[ORIGIN + victorville_path] = '2026-12-15'
new_canonical_paths += ('/compare/norfolk-airbnb-furnishing-provider-alternatives/', '/compare/hialeah-airbnb-furnishing-provider-alternatives/', '/compare/tacoma-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/santa-clarita-airbnb-furnishing-provider-alternatives/', '/compare/baton-rouge-airbnb-furnishing-provider-alternatives/', '/compare/glendale-airbnb-furnishing-provider-alternatives/', '/compare/aurora-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/glendale-ca-airbnb-interior-design-cost/', '/blog/glendale-ca-airbnb-furnishing-packages/', '/blog/aurora-il-airbnb-interior-design-cost/', '/blog/aurora-il-airbnb-furnishing-packages/', '/blog/kansas-city-ks-airbnb-interior-design-cost/', '/blog/kansas-city-ks-airbnb-furnishing-packages/', '/compare/kansas-city-ks-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/new-york-airbnb-furnishing-provider-alternatives/', '/compare/phoenix-airbnb-furnishing-provider-alternatives/', '/compare/fort-worth-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/san-jose-airbnb-furnishing-provider-alternatives/', '/compare/san-francisco-airbnb-furnishing-provider-alternatives/', '/compare/washington-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/el-paso-airbnb-furnishing-provider-alternatives/', '/compare/boston-airbnb-furnishing-provider-alternatives/', '/compare/mesa-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/colorado-springs-airbnb-furnishing-provider-alternatives/', '/compare/omaha-airbnb-furnishing-provider-alternatives/', '/compare/long-beach-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/oakland-airbnb-furnishing-provider-alternatives/', '/compare/bakersfield-airbnb-furnishing-provider-alternatives/', '/compare/aurora-co-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/arlington-airbnb-furnishing-provider-alternatives/', '/compare/wichita-airbnb-furnishing-provider-alternatives/', '/compare/henderson-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/honolulu-airbnb-furnishing-provider-alternatives/', '/compare/lexington-airbnb-furnishing-provider-alternatives/', '/compare/stockton-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/newark-airbnb-furnishing-provider-alternatives/', '/compare/riverside-airbnb-furnishing-provider-alternatives/', '/compare/irvine-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/corpus-christi-airbnb-furnishing-provider-alternatives/', '/compare/santa-ana-airbnb-furnishing-provider-alternatives/', '/compare/greensboro-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/st-paul-airbnb-furnishing-provider-alternatives/', '/compare/jersey-city-airbnb-furnishing-provider-alternatives/', '/compare/lincoln-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/north-las-vegas-airbnb-furnishing-provider-alternatives/', '/compare/plano-airbnb-furnishing-provider-alternatives/', '/compare/gilbert-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/anchorage-airbnb-furnishing-provider-alternatives/', '/compare/madison-airbnb-furnishing-provider-alternatives/', '/compare/chandler-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/chula-vista-airbnb-furnishing-provider-alternatives/', '/compare/fort-wayne-airbnb-furnishing-provider-alternatives/', '/compare/lubbock-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/laredo-airbnb-furnishing-provider-alternatives/', '/compare/port-st-lucie-airbnb-furnishing-provider-alternatives/', '/compare/st-petersburg-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/toledo-airbnb-furnishing-provider-alternatives/', '/compare/glendale-az-airbnb-furnishing-provider-alternatives/', '/compare/winston-salem-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/irving-airbnb-furnishing-provider-alternatives/', '/compare/chesapeake-airbnb-furnishing-provider-alternatives/', '/compare/garland-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/companies/str-cribs-vs-anna-le-pley-taylor/',)
new_canonical_paths += ('/compare/frisco-airbnb-furnishing-provider-alternatives/', '/compare/cape-coral-airbnb-furnishing-provider-alternatives/', '/compare/mckinney-airbnb-furnishing-provider-alternatives/', '/compare/huntsville-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/reviews/colormybnb-reviews/',)
new_canonical_paths += ('/reviews/euphoria-interiors-reviews/',)
new_canonical_paths += ('/reviews/hostgpo-reviews/',)
new_canonical_paths += ('/blog/round-rock-tx-airbnb-interior-design-cost/', '/blog/round-rock-tx-airbnb-furnishing-packages/', '/compare/round-rock-tx-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/jackson-ms-airbnb-interior-design-cost/', '/blog/jackson-ms-airbnb-furnishing-packages/', '/compare/jackson-ms-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/pasadena-ca-airbnb-interior-design-cost/', '/blog/pasadena-ca-airbnb-furnishing-packages/', '/compare/pasadena-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/richmond-ca-airbnb-interior-design-cost/', '/blog/richmond-ca-airbnb-furnishing-packages/', '/compare/richmond-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/columbia-mo-airbnb-interior-design-cost/', '/blog/columbia-mo-airbnb-furnishing-packages/', '/compare/columbia-mo-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/rochester-mn-airbnb-interior-design-cost/', '/blog/rochester-mn-airbnb-furnishing-packages/', '/compare/rochester-mn-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/springfield-il-airbnb-interior-design-cost/', '/blog/springfield-il-airbnb-furnishing-packages/', '/compare/springfield-il-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/peoria-il-airbnb-interior-design-cost/', '/blog/peoria-il-airbnb-furnishing-packages/', '/compare/peoria-il-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/stamford-ct-airbnb-interior-design-cost/', '/blog/stamford-ct-airbnb-furnishing-packages/', '/compare/stamford-ct-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/lewisville-tx-airbnb-interior-design-cost/', '/blog/lewisville-tx-airbnb-furnishing-packages/', '/compare/lewisville-tx-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/coral-springs-fl-airbnb-interior-design-cost/', '/blog/coral-springs-fl-airbnb-furnishing-packages/', '/compare/coral-springs-fl-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/new-haven-ct-airbnb-interior-design-cost/', '/blog/new-haven-ct-airbnb-furnishing-packages/', '/compare/new-haven-ct-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/fullerton-ca-airbnb-interior-design-cost/', '/blog/fullerton-ca-airbnb-furnishing-packages/', '/compare/fullerton-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/torrance-ca-airbnb-interior-design-cost/', '/blog/torrance-ca-airbnb-furnishing-packages/', '/compare/torrance-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/orange-ca-airbnb-interior-design-cost/', '/blog/orange-ca-airbnb-furnishing-packages/', '/compare/orange-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/cedar-rapids-ia-airbnb-interior-design-cost/', '/blog/cedar-rapids-ia-airbnb-furnishing-packages/', '/compare/cedar-rapids-ia-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/west-valley-city-ut-airbnb-interior-design-cost/', '/blog/west-valley-city-ut-airbnb-furnishing-packages/', '/compare/west-valley-city-ut-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/hampton-va-airbnb-interior-design-cost/', '/blog/hampton-va-airbnb-furnishing-packages/', '/compare/hampton-va-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/warren-mi-airbnb-interior-design-cost/', '/blog/warren-mi-airbnb-furnishing-packages/', '/compare/warren-mi-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/dayton-oh-airbnb-interior-design-cost/', '/blog/dayton-oh-airbnb-furnishing-packages/', '/compare/dayton-oh-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/fargo-nd-airbnb-interior-design-cost/', '/blog/fargo-nd-airbnb-furnishing-packages/', '/compare/fargo-nd-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/kent-wa-airbnb-interior-design-cost/', '/blog/kent-wa-airbnb-furnishing-packages/', '/compare/kent-wa-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/carrollton-tx-airbnb-interior-design-cost/', '/blog/carrollton-tx-airbnb-furnishing-packages/', '/compare/carrollton-tx-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/sterling-heights-mi-airbnb-interior-design-cost/', '/blog/sterling-heights-mi-airbnb-furnishing-packages/', '/compare/sterling-heights-mi-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/santa-clara-ca-airbnb-interior-design-cost/', '/blog/santa-clara-ca-airbnb-furnishing-packages/', '/compare/santa-clara-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/abilene-tx-airbnb-interior-design-cost/', '/blog/abilene-tx-airbnb-furnishing-packages/', '/compare/abilene-tx-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/norman-ok-airbnb-interior-design-cost/', '/blog/norman-ok-airbnb-furnishing-packages/', '/compare/norman-ok-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/pearland-tx-airbnb-interior-design-cost/', '/blog/pearland-tx-airbnb-furnishing-packages/', '/compare/pearland-tx-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/clovis-ca-airbnb-interior-design-cost/', '/blog/clovis-ca-airbnb-furnishing-packages/', '/compare/clovis-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/north-charleston-sc-airbnb-interior-design-cost/', '/blog/north-charleston-sc-airbnb-furnishing-packages/', '/compare/north-charleston-sc-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/athens-ga-airbnb-interior-design-cost/', '/blog/athens-ga-airbnb-furnishing-packages/', '/compare/athens-ga-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/college-station-tx-airbnb-interior-design-cost/', '/blog/college-station-tx-airbnb-furnishing-packages/', '/compare/college-station-tx-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/wilmington-nc-airbnb-interior-design-cost/', '/blog/wilmington-nc-airbnb-furnishing-packages/', '/compare/wilmington-nc-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/allentown-pa-airbnb-interior-design-cost/', '/blog/allentown-pa-airbnb-furnishing-packages/', '/compare/allentown-pa-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/topeka-ks-airbnb-interior-design-cost/', '/blog/topeka-ks-airbnb-furnishing-packages/', '/compare/topeka-ks-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/lakeland-fl-airbnb-interior-design-cost/', '/blog/lakeland-fl-airbnb-furnishing-packages/', '/compare/lakeland-fl-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/buckeye-az-airbnb-interior-design-cost/', '/blog/buckeye-az-airbnb-furnishing-packages/', '/compare/buckeye-az-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/goodyear-az-airbnb-interior-design-cost/', '/blog/goodyear-az-airbnb-furnishing-packages/', '/compare/goodyear-az-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/broken-arrow-ok-airbnb-interior-design-cost/', '/blog/broken-arrow-ok-airbnb-furnishing-packages/', '/compare/broken-arrow-ok-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/simi-valley-ca-airbnb-interior-design-cost/', '/blog/simi-valley-ca-airbnb-furnishing-packages/', '/compare/simi-valley-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/lafayette-la-airbnb-interior-design-cost/', '/blog/lafayette-la-airbnb-furnishing-packages/', '/compare/lafayette-la-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/vallejo-ca-airbnb-interior-design-cost/', '/blog/vallejo-ca-airbnb-furnishing-packages/', '/compare/vallejo-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/concord-ca-furnished-rental-interior-design-cost/', '/blog/concord-ca-furnished-rental-furnishing-packages/', '/compare/concord-ca-furnished-rental-provider-alternatives/', '/blog/arvada-co-airbnb-interior-design-cost/', '/blog/arvada-co-airbnb-furnishing-packages/', '/compare/arvada-co-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/odessa-tx-airbnb-interior-design-cost/', '/blog/odessa-tx-airbnb-furnishing-packages/', '/compare/odessa-tx-airbnb-furnishing-provider-alternatives/', '/blog/cambridge-ma-airbnb-interior-design-cost/', '/blog/cambridge-ma-airbnb-furnishing-packages/', '/compare/cambridge-ma-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/new-braunfels-tx-airbnb-interior-design-cost/', '/blog/new-braunfels-tx-airbnb-furnishing-packages/', '/compare/new-braunfels-tx-airbnb-furnishing-provider-alternatives/', '/blog/fairfield-ca-furnished-rental-interior-design-cost/', '/blog/fairfield-ca-furnished-rental-furnishing-packages/', '/compare/fairfield-ca-furnished-rental-provider-alternatives/')
new_canonical_paths += ('/blog/ann-arbor-mi-airbnb-interior-design-cost/', '/blog/ann-arbor-mi-airbnb-furnishing-packages/', '/compare/ann-arbor-mi-airbnb-furnishing-provider-alternatives/', '/blog/thousand-oaks-ca-furnished-rental-interior-design-cost/', '/blog/thousand-oaks-ca-furnished-rental-furnishing-packages/', '/compare/thousand-oaks-ca-furnished-rental-provider-alternatives/')
new_canonical_paths += ('/blog/hartford-ct-airbnb-interior-design-cost/', '/blog/hartford-ct-airbnb-furnishing-packages/', '/compare/hartford-ct-airbnb-furnishing-provider-alternatives/', '/blog/berkeley-ca-airbnb-interior-design-cost/', '/blog/berkeley-ca-airbnb-furnishing-packages/', '/compare/berkeley-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/independence-mo-airbnb-interior-design-cost/', '/blog/independence-mo-airbnb-furnishing-packages/', '/compare/independence-mo-airbnb-furnishing-provider-alternatives/', '/blog/billings-mt-airbnb-interior-design-cost/', '/blog/billings-mt-airbnb-furnishing-packages/', '/compare/billings-mt-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/high-point-nc-airbnb-interior-design-cost/', '/blog/high-point-nc-airbnb-furnishing-packages/', '/compare/high-point-nc-airbnb-furnishing-provider-alternatives/', '/blog/nampa-id-airbnb-interior-design-cost/', '/blog/nampa-id-airbnb-furnishing-packages/', '/compare/nampa-id-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/lowell-ma-furnished-rental-interior-design-cost/', '/blog/lowell-ma-furnished-rental-furnishing-packages/', '/compare/lowell-ma-furnished-rental-provider-alternatives/', '/blog/league-city-tx-airbnb-interior-design-cost/', '/blog/league-city-tx-airbnb-furnishing-packages/', '/compare/league-city-tx-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/conroe-tx-airbnb-interior-design-cost/', '/blog/conroe-tx-airbnb-furnishing-packages/', '/compare/conroe-tx-airbnb-furnishing-provider-alternatives/', '/blog/antioch-ca-furnished-rental-interior-design-cost/', '/blog/antioch-ca-furnished-rental-furnishing-packages/', '/compare/antioch-ca-furnished-rental-provider-alternatives/')
new_canonical_paths += ('/blog/menifee-ca-furnished-rental-interior-design-cost/', '/blog/menifee-ca-furnished-rental-furnishing-packages/', '/compare/menifee-ca-furnished-rental-provider-alternatives/', '/blog/richardson-tx-airbnb-interior-design-cost/', '/blog/richardson-tx-airbnb-furnishing-packages/', '/compare/richardson-tx-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/las-cruces-nm-airbnb-interior-design-cost/', '/blog/las-cruces-nm-airbnb-furnishing-packages/', '/compare/las-cruces-nm-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/manchester-nh-airbnb-interior-design-cost/', '/blog/manchester-nh-airbnb-furnishing-packages/', '/compare/manchester-nh-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/west-jordan-ut-airbnb-interior-design-cost/', '/blog/west-jordan-ut-airbnb-furnishing-packages/', '/compare/west-jordan-ut-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/westminster-co-airbnb-interior-design-cost/', '/blog/westminster-co-airbnb-furnishing-packages/', '/compare/westminster-co-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/evansville-in-airbnb-interior-design-cost/', '/blog/evansville-in-airbnb-furnishing-packages/', '/compare/evansville-in-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/waterbury-ct-airbnb-interior-design-cost/', '/blog/waterbury-ct-airbnb-furnishing-packages/', '/compare/waterbury-ct-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/elgin-il-airbnb-interior-design-cost/', '/blog/elgin-il-airbnb-furnishing-packages/', '/compare/elgin-il-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/greeley-co-airbnb-interior-design-cost/', '/blog/greeley-co-airbnb-furnishing-packages/', '/compare/greeley-co-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/temecula-ca-furnished-rental-interior-design-cost/', '/blog/temecula-ca-furnished-rental-furnishing-packages/', '/compare/temecula-ca-furnished-rental-provider-alternatives/')
new_canonical_paths += ('/blog/concord-nc-airbnb-interior-design-cost/', '/blog/concord-nc-airbnb-furnishing-packages/', '/compare/concord-nc-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/provo-ut-airbnb-interior-design-cost/', '/blog/provo-ut-airbnb-furnishing-packages/', '/compare/provo-ut-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/rio-rancho-nm-airbnb-interior-design-cost/', '/blog/rio-rancho-nm-airbnb-furnishing-packages/', '/compare/rio-rancho-nm-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/clearwater-fl-furnished-rental-interior-design-cost/', '/blog/clearwater-fl-furnished-rental-furnishing-packages/', '/compare/clearwater-fl-furnished-rental-provider-alternatives/')
new_canonical_paths += ('/blog/tuscaloosa-al-airbnb-interior-design-cost/', '/blog/tuscaloosa-al-airbnb-furnishing-packages/', '/compare/tuscaloosa-al-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/murrieta-ca-airbnb-interior-design-cost/', '/blog/murrieta-ca-airbnb-furnishing-packages/', '/compare/murrieta-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/lansing-mi-airbnb-interior-design-cost/', '/blog/lansing-mi-airbnb-furnishing-packages/', '/compare/lansing-mi-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/tyler-tx-airbnb-interior-design-cost/', '/blog/tyler-tx-airbnb-furnishing-packages/', '/compare/tyler-tx-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/miami-gardens-fl-airbnb-interior-design-cost/', '/blog/miami-gardens-fl-airbnb-furnishing-packages/', '/compare/miami-gardens-fl-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/everett-wa-airbnb-interior-design-cost/', '/blog/everett-wa-airbnb-furnishing-packages/', '/compare/everett-wa-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/allen-tx-airbnb-interior-design-cost/', '/blog/allen-tx-airbnb-furnishing-packages/', '/compare/allen-tx-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/beaumont-tx-airbnb-interior-design-cost/', '/blog/beaumont-tx-airbnb-furnishing-packages/', '/compare/beaumont-tx-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/south-fulton-ga-airbnb-interior-design-cost/', '/blog/south-fulton-ga-airbnb-furnishing-packages/', '/compare/south-fulton-ga-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/carlsbad-ca-airbnb-interior-design-cost/', '/blog/carlsbad-ca-airbnb-furnishing-packages/', '/compare/carlsbad-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/sparks-nv-airbnb-interior-design-cost/', '/blog/sparks-nv-airbnb-furnishing-packages/', '/compare/sparks-nv-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/gresham-or-airbnb-interior-design-cost/', '/blog/gresham-or-airbnb-furnishing-packages/', '/compare/gresham-or-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/santa-maria-ca-airbnb-interior-design-cost/', '/blog/santa-maria-ca-airbnb-furnishing-packages/', '/compare/santa-maria-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/hillsboro-or-airbnb-interior-design-cost/', '/blog/hillsboro-or-airbnb-furnishing-packages/', '/compare/hillsboro-or-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/davie-fl-airbnb-interior-design-cost/', '/blog/davie-fl-airbnb-furnishing-packages/', '/compare/davie-fl-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/edinburg-tx-airbnb-interior-design-cost/', '/blog/edinburg-tx-airbnb-furnishing-packages/', '/compare/edinburg-tx-airbnb-furnishing-provider-alternatives/', '/blog/pueblo-co-airbnb-interior-design-cost/', '/blog/pueblo-co-airbnb-furnishing-packages/', '/compare/pueblo-co-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/ventura-ca-airbnb-interior-design-cost/', '/blog/ventura-ca-airbnb-furnishing-packages/', '/compare/ventura-ca-airbnb-furnishing-provider-alternatives/', '/blog/palm-coast-fl-airbnb-interior-design-cost/', '/blog/palm-coast-fl-airbnb-furnishing-packages/', '/compare/palm-coast-fl-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/costa-mesa-ca-furnished-rental-interior-design-cost/', '/blog/costa-mesa-ca-furnished-rental-furnishing-packages/', '/compare/costa-mesa-ca-furnished-rental-provider-alternatives/', '/blog/st-george-ut-airbnb-interior-design-cost/', '/blog/st-george-ut-airbnb-furnishing-packages/', '/compare/st-george-ut-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/centennial-co-airbnb-interior-design-cost/', '/blog/centennial-co-airbnb-furnishing-packages/', '/compare/centennial-co-airbnb-furnishing-provider-alternatives/', '/blog/downey-ca-furnished-rental-interior-design-cost/', '/blog/downey-ca-furnished-rental-furnishing-packages/', '/compare/downey-ca-furnished-rental-provider-alternatives/')
new_canonical_paths += ('/blog/spokane-valley-wa-airbnb-furnishing-packages/', '/blog/sugar-land-tx-airbnb-interior-design-cost/')
new_canonical_paths += ('/compare/lees-summit-mo-airbnb-furnishing-provider-alternatives/', '/blog/spokane-valley-wa-airbnb-interior-design-cost/')
new_canonical_paths += ('/blog/sugar-land-tx-airbnb-furnishing-packages/', '/blog/lees-summit-mo-airbnb-interior-design-cost/', '/blog/fayetteville-ar-airbnb-interior-design-cost/')
new_canonical_paths += ('/compare/sugar-land-tx-airbnb-furnishing-provider-alternatives/', '/compare/spokane-valley-wa-airbnb-furnishing-provider-alternatives/', '/blog/fayetteville-ar-airbnb-furnishing-packages/')
new_canonical_paths += ('/compare/fayetteville-ar-airbnb-furnishing-provider-alternatives/', '/blog/lees-summit-mo-airbnb-furnishing-packages/', '/blog/lakewood-ca-furnished-rental-interior-design-cost/')
new_canonical_paths += ('/blog/vista-ca-airbnb-interior-design-cost/', '/blog/boynton-beach-fl-airbnb-interior-design-cost/', '/blog/lakewood-ca-furnished-rental-furnishing-packages/')
new_canonical_paths += ('/blog/vista-ca-airbnb-furnishing-packages/', '/blog/boynton-beach-fl-airbnb-furnishing-packages/', '/compare/lakewood-ca-furnished-rental-provider-alternatives/')
new_canonical_paths += ('/compare/vista-ca-airbnb-furnishing-provider-alternatives/', '/compare/boynton-beach-fl-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/compare/companies/colormybnb-vs-schieck-spaces/',)
new_canonical_paths += ('/blog/rogers-ar-airbnb-interior-design-cost/', '/blog/rogers-ar-airbnb-furnishing-packages/', '/blog/ofallon-mo-furnished-rental-interior-design-cost/')
new_canonical_paths += ('/compare/rogers-ar-airbnb-furnishing-provider-alternatives/', '/blog/ofallon-mo-furnished-rental-furnishing-packages/')
new_canonical_paths += ('/compare/ofallon-mo-furnished-rental-provider-alternatives/',)
new_canonical_paths += ('/blog/palm-springs-ca-airbnb-interior-design-cost/',)
new_canonical_paths += ('/blog/palm-springs-ca-airbnb-furnishing-packages/', '/compare/palm-springs-ca-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/key-west-fl-airbnb-interior-design-cost/',)
new_canonical_paths += ('/blog/key-west-fl-airbnb-furnishing-packages/', '/compare/key-west-fl-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/panama-city-beach-fl-airbnb-interior-design-cost/',)
new_canonical_paths += ('/blog/panama-city-beach-fl-airbnb-furnishing-packages/', '/compare/panama-city-beach-fl-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/breckenridge-co-airbnb-interior-design-cost/',)
new_canonical_paths += ('/blog/breckenridge-co-airbnb-furnishing-packages/', '/compare/breckenridge-co-airbnb-furnishing-provider-alternatives/')
new_canonical_paths += ('/blog/st-augustine-fl-airbnb-interior-design-cost/',)
new_canonical_paths += ('/blog/st-augustine-fl-airbnb-furnishing-packages/', '/compare/st-augustine-fl-airbnb-furnishing-provider-alternatives/')
primary_sitemap = OUT / 'sitemap.xml'
tree = ET.parse(primary_sitemap)
existing_urls = {row.findtext('{*}loc') for row in tree.getroot()}
for path in new_canonical_paths:
    page_file = OUT / path.lstrip('/')
    if path.endswith('/'):
        page_file /= 'index.html'
    assert page_file.is_file(), f'Missing canonical page: {path}'
    if ORIGIN + path not in existing_urls:
        row = ET.SubElement(tree.getroot(), f'{{{NS}}}url')
        ET.SubElement(row, f'{{{NS}}}loc').text = ORIGIN + path
        ET.SubElement(row, f'{{{NS}}}lastmod').text = reviewed_dates.get(ORIGIN + path, '2026-11-28')
ET.indent(tree)
tree.write(primary_sitemap, encoding='utf-8', xml_declaration=True)

quote_checklist = '/airbnb-furnishing-quotes-comparison-checklist.html'

quote_checklist_path = OUT / quote_checklist.lstrip('/')
quote_checklist_html = quote_checklist_path.read_text(encoding='utf-8')
quote_decision_heading = '<h2>Work through the decision</h2>'
assert quote_checklist_html.count(quote_decision_heading) == 1
quote_shortlist = '<p id="shortlist-suppliers-before-comparing-quotes">If you still need bidders, compare <a href="/compare/best-airbnb-furniture-packages/">Airbnb furniture package suppliers by installation and handoff</a>. Send the room inventory below only to suppliers that can reach your address and name who will accept deliveries.</p>'
if 'id="shortlist-suppliers-before-comparing-quotes"' not in quote_checklist_html:
    quote_checklist_path.write_text(
        quote_checklist_html.replace(quote_decision_heading, quote_shortlist + '\n' + quote_decision_heading),
        encoding='utf-8',
    )

quote_paths = {
    quote_checklist,
    '/resources/guides/quote-scope-comparison/',
    '/resources/rental-furnishing-quote-normalization/',
}
assert (OUT / quote_checklist.lstrip('/')).is_file()
quote_section = (
    '<section aria-label="Compare furnishing bids" style="max-width:800px;margin:40px auto;padding:0 20px;">'
    '<h2>Compare furnishing bids before you hire</h2>'
    '<p>Give each provider the same room list, retained furniture inventory and target install date. '
    'Use the <a href="' + quote_checklist + '">furnishing quote checklist</a> to compare what each bid '
    'includes for furniture, delivery, assembly and removal of packaging.</p></section>'
)
for url in sorted(existing_urls | {ORIGIN + path for path in new_canonical_paths}):
    if not re.fullmatch(re.escape(ORIGIN) + r'/markets/[^/]+\.html', url or ''):
        continue
    path = OUT / url.removeprefix(ORIGIN + '/')
    page = path.read_text(encoding='utf-8')
    links = re.findall(r"""\bhref\s*=\s*["']([^"']+)["']""", page)
    targets = {urlsplit(urljoin(url, href)).path for href in links}
    if targets & quote_paths or any(href.startswith('/decision-worksheets/furnishing-quote-') for href in targets):
        continue
    page, count = re.subn(r'</main>|<footer\b', lambda match: quote_section + match.group(), page, count=1)
    assert count, f'No insertion point for city guide: {url}'
    path.write_text(page, encoding='utf-8')
    reviewed_dates[url] = max(reviewed_dates.get(url, ''), '2026-11-29')

for route, section_id in {
    '/markets/little-rock-ar.html': 'little-rock-furnishing-plan',
    '/markets/rochester-ny.html': 'rochester-winter-furnishing-plan',
    '/markets/amarillo-tx.html': 'amarillo-panhandle-furnishing-plan',
    '/markets/tallahassee-fl.html': 'tallahassee-capital-campus-furnishing',
    '/markets/overland-park-ks.html': 'overland-park-guest-routine-furnishing',
    '/markets/columbus-ga.html': 'columbus-georgia-furnishing-plan',
    '/markets/knoxville-tn.html': 'knoxville-guest-routine-furnishing',
    '/markets/ontario-ca.html': 'ontario-guest-arrival-furnishing',
    '/markets/augusta-ga.html': 'augusta-address-arrival-furnishing',
    '/markets/grand-rapids-mi.html': 'grand-rapids-winter-and-downtown-furnishing',
    '/markets/mobile-al.html': 'mobile-arrival-and-installation-furnishing',
    '/markets/peoria-az.html': 'peoria-lake-sports-furnishing',
    '/markets/vancouver-wa.html': 'vancouver-wa-address-arrival-furnishing',
    '/markets/oxnard-ca.html': 'oxnard-harbor-arrival-and-furnishing',
    '/markets/bellevue-wa.html': 'bellevue-entry-seating-and-access',
    '/markets/hollywood-fl.html': 'hollywood-florida-elevator-and-beach-reset',
    '/markets/sunnyvale-ca.html': 'sunnyvale-hosted-suite-and-workspace',
    '/markets/macon-ga.html': 'macon-bibb-permit-porch-and-upholstery',
    '/markets/salinas-ca.html': 'salinas-lawful-furnished-residence',
    '/markets/corona-ca.html': 'corona-permitted-residential-furnishing',
    '/markets/killeen-tx.html': 'killeen-inspection-bedroom-inventory',
    '/markets/denton-tx.html': 'denton-registration-transit-and-dining',
    '/markets/lancaster-ca.html': 'lancaster-ca-desert-entry-and-patio',
    '/markets/murfreesboro-tn.html': 'murfreesboro-campus-greenway-furnishing',
    '/markets/fort-collins-co.html': 'fort-collins-zoning-bike-winter-furnishing',
    '/markets/shreveport-la.html': 'shreveport-permit-arrival-and-freight',
    '/markets/rancho-cucamonga-ca.html': 'rancho-cucamonga-hosted-arrival-and-patio',
    '/markets/aurora-il.html': 'aurora-il-fox-river-stair-fit',
    '/markets/newport-news-va.html': 'newport-news-hosted-porch-furnishing',
    '/markets/elk-grove-ca.html': 'elk-grove-license-dining-and-furnishing',
    '/markets/clarksville-tn.html': 'clarksville-riverwalk-relocation-furnishing',
    '/markets/tempe-az.html': 'tempe-unit-daylight-and-furnishing',
    '/markets/chattanooga-tn.html': 'chattanooga-certificate-arrival-furnishing',
    '/markets/brownsville-tx.html': 'brownsville-resaca-shade-furnishing',
    '/markets/birmingham-al.html': 'birmingham-2027-rental-furnishing',
    '/markets/providence-ri.html': 'providence-parcel-stair-and-furnishing',
    '/markets/montgomery-al.html': 'montgomery-licensing-and-furnishing',
    '/markets/huntington-beach-ca.html': 'huntington-hosted-beach-furnishing',
    '/markets/akron-oh.html': 'akron-towpath-entry-and-furnishing',
    '/markets/glendale-ca.html': 'glendale-ca-hosted-layout-and-furnishing',
    '/markets/cary-nc.html': 'cary-visit-length-and-furnishing',
    '/markets/salem-or.html': 'salem-or-license-riverfront-and-furnishing',
    '/markets/santa-rosa-ca.html': 'santa-rosa-city-permit-and-furnishing',
    '/markets/eugene-or.html': 'eugene-city-registration-and-furnishing',
    '/markets/pembroke-pines-fl.html': 'pembroke-pines-address-and-patio-furnishing',
    '/markets/surprise-az.html': 'surprise-az-license-and-shade-furnishing',
    '/markets/oceanside-ca.html': 'oceanside-ca-coastal-permits-and-furnishing',
    '/markets/garden-grove-ca.html': 'garden-grove-zoning-and-furnished-tenancy',
    '/markets/springfield-mo.html': 'springfield-mo-permit-and-furnishing',
    '/markets/roseville-ca.html': 'roseville-ca-primary-residence-furnishing',
    '/markets/palmdale-ca.html': 'palmdale-ca-parcel-and-workstay-furnishing',
    '/markets/paterson-nj.html': 'paterson-nj-eastside-walkup-furnishing',
    '/markets/alexandria-va.html': 'alexandria-va-permit-and-rail-arrival',
    '/markets/kansas-city-ks.html': 'kansas-city-ks-duplex-and-permit-furnishing',
    '/markets/hayward-ca.html': 'hayward-ca-adu-and-tenant-storage',
    '/markets/lakewood-co.html': 'lakewood-co-primary-residence-and-artline',
    '/markets/springfield-ma.html': 'springfield-ma-owner-adjacent-family-furnishing',
    '/markets/naperville-il.html': 'naperville-il-lease-and-commuter-storage',
    '/markets/joliet-il.html': 'joliet-il-registration-and-gear-route',
    '/markets/mesquite-tx.html': 'mesquite-tx-license-and-evening-furnishing',
    '/markets/mcallen-tx.html': 'mcallen-tx-registration-and-visitor-gear',
    '/markets/olathe-ks.html': 'olathe-ks-wet-gear-furnishing-plan',
    '/markets/gainesville-fl.html': 'gainesville-fl-appointment-stay-furnishings',
    '/markets/pasadena-tx.html': 'pasadena-tx-crew-and-bike-storage',
    '/markets/palm-bay-fl.html': 'palm-bay-fl-moisture-and-lanai-furnishing',
    '/markets/pomona-ca.html': 'pomona-ca-hosted-room-furnishing-plan',
    '/markets/waco-tx.html': 'waco-tx-license-and-family-arrival',
    '/markets/thornton-co.html': 'thornton-co-split-level-and-rail-arrival',
    '/markets/midland-tx.html': 'midland-tx-project-housing-and-shift-change',
    '/markets/rockford-il.html': 'rockford-il-registration-and-tournament-turnover',
    '/markets/columbia-sc.html': 'columbia-sc-frontage-and-porch-furnishing',
    '/markets/visalia-ca.html': 'visalia-ca-sequoia-day-trip-furnishing',
    '/markets/escondido-ca.html': 'escondido-ca-eligibility-and-slope-furnishing',
    '/markets/syracuse-ny.html': 'syracuse-ny-winter-handoff-and-duplex-furnishing',
    '/markets/meridian-id.html': 'meridian-id-family-entry-and-dining-plan',
    '/markets/miramar-fl.html': 'miramar-fl-registered-layout-and-patio-bid',
    '/markets/elizabeth-nj.html': 'elizabeth-nj-owner-occupied-and-rail-arrival',
    '/markets/victorville-ca.html': 'victorville-ca-shift-stay-and-installed-bid',
    '/markets/round-rock-tx.html': 'round-rock-tx-tournament-turnover-and-bids',
    '/markets/jackson-ms.html': 'jackson-ms-hospital-visit-and-livability-bids',
    '/markets/stamford-ct.html': 'stamford-ct-rail-workstay-and-installation',
    '/markets/lewisville-tx.html': 'lewisville-tx-lake-gear-reset-and-installed-bids',
    '/markets/coral-springs-fl.html': 'coral-springs-fl-inspection-and-swim-gear-bids',
    '/markets/new-haven-ct.html': 'new-haven-ct-campus-arrivals-and-walk-up-bids',
    '/markets/fullerton-ca.html': 'fullerton-ca-campus-arrival-and-permit-first-bids',
    '/markets/torrance-ca.html': 'torrance-hosted-layout-and-installed-bids',
    '/markets/orange-ca.html': 'orange-ca-old-towne-retention-and-approval',
    '/markets/cedar-rapids-ia.html': 'cedar-rapids-district-arrival-and-retained-bids',
    '/markets/west-valley-city-ut.html': 'west-valley-city-arrival-and-floor-by-floor-bids',
    '/markets/hampton-va.html': 'hampton-va-approved-layout-and-arrival-bids',
    '/markets/warren-mi.html': 'warren-mi-inspected-layout-and-work-arrival-bids',
    '/markets/dayton-oh.html': 'dayton-museum-arrival-and-stairway-bids',
    '/markets/fargo-nd.html': 'fargo-winter-arrival-and-staged-bids',
    '/markets/pasadena-ca.html': 'pasadena-ca-primary-residence-and-delivery-bids',
    '/markets/kent-wa.html': 'kent-wa-station-arrivals-and-dry-receiving',
    '/markets/carrollton-tx.html': 'carrollton-approved-use-and-two-route-bids',
    '/markets/bridgeport-ct.html': 'bridgeport-ct-zoning-and-rail-arrival',
}.items():
    page_file = OUT / route.lstrip('/')
    if f'id="{section_id}"' in page_file.read_text(encoding='utf-8'):
        reviewed_dates[ORIGIN + route] = '2026-12-11' if route in {
            '/markets/midland-tx.html',
            '/markets/rockford-il.html',
            '/markets/columbia-sc.html',
            '/markets/visalia-ca.html',
            '/markets/escondido-ca.html',
            '/markets/syracuse-ny.html',
            '/markets/meridian-id.html',
            '/markets/miramar-fl.html',
            '/markets/elizabeth-nj.html',
            '/markets/victorville-ca.html',
            '/markets/round-rock-tx.html',
            '/markets/jackson-ms.html',
            '/markets/stamford-ct.html',
            '/markets/lewisville-tx.html',
            '/markets/coral-springs-fl.html',
            '/markets/new-haven-ct.html',
            '/markets/fullerton-ca.html',
            '/markets/torrance-ca.html',
            '/markets/orange-ca.html',
            '/markets/cedar-rapids-ia.html',
            '/markets/west-valley-city-ut.html',
            '/markets/hampton-va.html',
            '/markets/warren-mi.html',
            '/markets/dayton-oh.html',
            '/markets/fargo-nd.html',
            '/markets/pasadena-ca.html',
            '/markets/kent-wa.html',
            '/markets/carrollton-tx.html',
        } else '2026-12-10'

reviewed_dates[ORIGIN + '/markets/rancho-cucamonga-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/salinas-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/macon-ga.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/hayward-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/hollywood-fl.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/lakewood-co.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/sunnyvale-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/springfield-ma.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/bellevue-wa.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/naperville-il.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/bridgeport-ct.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/joliet-il.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/mesquite-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/mcallen-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/olathe-ks.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/gainesville-fl.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/pasadena-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/palm-bay-fl.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/pomona-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/waco-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/thornton-co.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/midland-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/rockford-il.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/columbia-sc.html'] = '2026-12-15'
reviewed_dates[ORIGIN + '/markets/visalia-ca.html'] = '2026-12-15'
reviewed_dates[ORIGIN + '/markets/escondido-ca.html'] = '2026-12-15'
reviewed_dates[ORIGIN + '/markets/syracuse-ny.html'] = '2026-12-15'
reviewed_dates[ORIGIN + '/markets/meridian-id.html'] = '2026-12-15'
reviewed_dates[ORIGIN + '/markets/miramar-fl.html'] = '2026-12-15'
reviewed_dates[ORIGIN + '/markets/elizabeth-nj.html'] = '2026-12-15'
reviewed_dates[ORIGIN + '/markets/victorville-ca.html'] = '2026-12-15'
for provider_comparison_path in ('/compare/norfolk-airbnb-furnishing-provider-alternatives/', '/markets/norfolk-va.html', '/blog/norfolk-airbnb-interior-design-cost/', '/blog/norfolk-airbnb-furnishing-packages/', '/compare/hialeah-airbnb-furnishing-provider-alternatives/', '/markets/hialeah-fl.html', '/blog/hialeah-airbnb-interior-design-cost/', '/blog/hialeah-airbnb-furnishing-packages/', '/compare/tacoma-airbnb-furnishing-provider-alternatives/', '/markets/tacoma-wa.html', '/blog/tacoma-airbnb-interior-design-cost/', '/blog/tacoma-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + provider_comparison_path] = '2026-12-15'
for final_provider_comparison_path in ('/compare/santa-clarita-airbnb-furnishing-provider-alternatives/', '/markets/santa-clarita-ca.html', '/blog/santa-clarita-airbnb-interior-design-cost/', '/blog/santa-clarita-airbnb-furnishing-packages/', '/compare/baton-rouge-airbnb-furnishing-provider-alternatives/', '/markets/baton-rouge-la.html', '/blog/baton-rouge-airbnb-interior-design-cost/', '/blog/baton-rouge-airbnb-furnishing-packages/', '/compare/glendale-airbnb-furnishing-provider-alternatives/', '/markets/glendale-ca.html', '/blog/glendale-airbnb-interior-design-cost/', '/blog/glendale-airbnb-furnishing-packages/', '/compare/aurora-airbnb-furnishing-provider-alternatives/', '/markets/aurora-il.html', '/blog/aurora-airbnb-interior-design-cost/', '/blog/aurora-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + final_provider_comparison_path] = '2026-12-15'
reviewed_dates[ORIGIN + '/markets/alexandria-va.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/corona-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/paterson-nj.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/palmdale-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/killeen-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/roseville-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/denton-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/springfield-mo.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/lancaster-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/garden-grove-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/oceanside-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/murfreesboro-tn.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/fort-collins-co.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/surprise-az.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/shreveport-la.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/pembroke-pines-fl.html'] = '2026-12-14'

reviewed_dates[ORIGIN + '/markets/new-york-ny.html'] = '2026-12-11'

reviewed_dates[ORIGIN + '/markets/boston-ma.html'] = '2026-12-11'
reviewed_dates[ORIGIN + '/markets/austin-tx.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/atlanta-ga.html'] = '2026-12-11'

reviewed_dates[ORIGIN + '/markets/denver-co.html'] = '2026-12-11'

reviewed_dates.update({ORIGIN + '/markets/' + city + '.html': '2026-12-11'
                       for city in ('pueblo-co', 'ventura-ca', 'palm-coast-fl', 'jacksonville-fl')})
reviewed_dates.update({ORIGIN + '/markets/' + city + '.html': '2026-12-11'
                       for city in ('costa-mesa-ca', 'st-george-ut', 'centennial-co', 'downey-ca', 'lakeland-fl')})

reviewed_dates[ORIGIN + '/compare/acm-interiors-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/parklin-interiors-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/design-vision-studio-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/sensible-redesign-pricing/'] = '2026-12-12'
reviewed_dates[ORIGIN + '/compare/furnishr-pricing/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/markets/phoenix-az.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/philadelphia-pa.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/atlanta-ga.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/orlando-fl.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/resources/guides/nine-ten-bedroom-airbnb-furnishing-package/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/best-airbnb-furniture-packages/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/best-vacation-rental-furnishing/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/la-chiq-staging-interiors-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-havenly/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/strcribs-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/markets/dallas-tx.html'] = '2026-12-13'

reviewed_dates[ORIGIN + '/blog/airbnb-guest-bedroom-ideas-2026/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/airbnb-balcony-ideas-2026/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/colormybnb-pricing/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/alternatives/colormybnb-alternative/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/best-airbnb-furniture-packages/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/markets/jupiter-fl.html'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/on-design-interiors-pricing/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/full-service-vs-design-only/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/compare/companies/bnbready-rooms-vs-foundhomeco/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/acm-interiors-vs-awning/'] = '2026-12-13'
reviewed_dates[ORIGIN + '/blog/beach-house-airbnb-interior-design.html'] = '2026-12-13'
reviewed_dates[ORIGIN + '/compare/companies/acm-interiors-vs-colormybnb/'] = '2026-12-13'

reviewed_dates[ORIGIN + '/markets/austin-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/miami-fl.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/portland-or.html'] = '2026-12-14'

reviewed_dates[ORIGIN + '/alternatives/awning-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/parklin-interiors-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/str-design-lab-alternative/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/alternatives/amenistays-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/euphoria-interiors-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/madisyn-b-interior-design-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/milan-premier-realty-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/toile-oak-interiors-alternative/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/markets/washington-dc.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/miami-beach-fl.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/salem-or.html'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-awning/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-azure-design-studio/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-anna-le-pley-taylor/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-showplace/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-furnishr/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-str-refresh/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-somerled-designs/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-foundhomeco/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-euphoria-interiors/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-madisyn-b-interior-design/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-fl-vacation-interiors/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-bee-setups/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-jennifer-faris-interiors/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-str-launch/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-well-hosted-design/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-yellowwood-atelier/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-chady-property-management/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-magic-interiors/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-belo-home-styling/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-erica-ooh-designs/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-toile-oak-interiors/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-milan-premier-realty/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-selah-collective/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-moxie-and-co/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-becky-jones/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-designed-by-ash/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-designs-to-amaze/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-extra-nest/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-gio-design-company/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-j-squared-home-designs/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-joseph-ellen-designs/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-laurie-mattson-interiors/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-maukaa-interior-design-studio/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-on-design-interiors/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-sol-vibe-design/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-the-design-bar-interiors/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-the-nested-company/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/markets/alhambra-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/cicero-il.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/doral-fl.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/erie-pa.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/fall-river-ma.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/fort-smith-ar.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/frederick-md.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/lake-charles-la.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/milpitas-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/quincy-ma.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/rapid-city-sd.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/reading-pa.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/redding-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/rochester-mn.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/san-angelo-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/san-marcos-ca.html'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-furnishr/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-minoan/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-showplace/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/minoan-vs-furnishr/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-minoan/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/showplace-vs-minoan/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-furnishr/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-furnishr/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-hostgpo/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-furnishr/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-fulhaus/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/companies/somerled-designs-vs-hostgpo/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-fulhaus/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-hostgpo/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/str-refresh-vs-minoan/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/blog/airbnb-guest-bedroom-design-ideas.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/airbnb-guest-bedroom-design.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/airbnb-master-bedroom-design-ideas.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/airbnb-primary-bedroom-design.html'] = '2026-12-14'

reviewed_dates[ORIGIN + '/services.html'] = '2026-12-15'

reviewed_dates[ORIGIN + '/tools/design-budget-calculator/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/tools/amenity-checklist/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/tools/color-palette-guide/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/tools/furniture-shopping-list/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/tools/roi-calculator/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/tools/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/faq/pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/faq-pricing.html'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/best-airbnb-furniture-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/airbnb-furnishing-quotes-comparison-checklist.html'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/surge-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/surge-alternative/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/showplace-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/furnishr-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/hostgpo-pricing/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/tools/design-budget-calculator/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/resources/guides/quote-scope-comparison/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/best-airbnb-furniture-packages/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/learn/pet-friendly-furnishing-system/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/tools/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/tools/design-budget-calculator/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/best-airbnb-furniture-packages/'] = '2026-12-14'

reviewed_dates[ORIGIN + '/compare/companies/awning-vs-furnish4stay/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/awning-vs-str-design-lab/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/awning-vs-tnt-staging/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/jacksonville-fl.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/houston-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/jacksonville-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/columbus-ohio-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/houston-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/jacksonville-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/columbus-ohio-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/san-antonio-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/san-antonio-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/philadelphia-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/philadelphia-pa.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/indianapolis-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/indianapolis-in.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/san-antonio-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/philadelphia-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/indianapolis-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/san-antonio-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/philadelphia-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/indianapolis-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/oklahoma-city-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/oklahoma-city-ok.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/kansas-city-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/kansas-city-mo.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/sacramento-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/sacramento-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/oklahoma-city-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/kansas-city-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/sacramento-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/oklahoma-city-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/kansas-city-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/sacramento-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/richmond-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/richmond-va.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/tulsa-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/tulsa-ok.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/minneapolis-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/minneapolis-mn.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/richmond-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/tulsa-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/minneapolis-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/richmond-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/tulsa-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/minneapolis-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/detroit-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/detroit-mi.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/cleveland-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/cleveland-oh.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/albuquerque-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/albuquerque-nm.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/detroit-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/cleveland-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/albuquerque-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/detroit-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/cleveland-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/albuquerque-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/milwaukee-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/milwaukee-wi.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/baltimore-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/baltimore-md.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/pittsburgh-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/pittsburgh-pa.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/milwaukee-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/baltimore-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/pittsburgh-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/milwaukee-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/baltimore-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/pittsburgh-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/buffalo-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/buffalo-ny.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/fresno-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/fresno-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/reno-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/reno-nv.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/buffalo-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/fresno-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/reno-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/buffalo-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/fresno-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/reno-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/birmingham-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/birmingham-al.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/louisville-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/louisville-ky.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/memphis-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/memphis-tn.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/birmingham-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/louisville-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/memphis-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/birmingham-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/louisville-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/memphis-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/new-orleans-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/new-orleans-la.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/boise-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/boise-id.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/tucson-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/tucson-az.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/new-orleans-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/boise-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/tucson-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/new-orleans-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/boise-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/tucson-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/st-louis-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/st-louis-mo.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/cincinnati-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/cincinnati-oh.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/st-louis-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/cincinnati-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/st-louis-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/cincinnati-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/anaheim-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/anaheim-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/atlanta-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/atlanta-ga.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/charlotte-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/charlotte-nc.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/anaheim-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/atlanta-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/charlotte-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/anaheim-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/atlanta-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/charlotte-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/chicago-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/chicago-il.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/dallas-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/dallas-tx.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/denver-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/denver-co.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/chicago-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/dallas-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/denver-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/chicago-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/dallas-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/denver-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/los-angeles-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/los-angeles-ca.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/portland-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/portland-or.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/raleigh-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/raleigh-nc.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/los-angeles-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/portland-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/raleigh-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/los-angeles-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/portland-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/raleigh-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/salt-lake-city-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/salt-lake-city-ut.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/seattle-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/seattle-wa.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/virginia-beach-airbnb-interior-design-cost/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/markets/virginia-beach-va.html'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/salt-lake-city-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/seattle-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/blog/virginia-beach-airbnb-furnishing-packages/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/salt-lake-city-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/seattle-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/virginia-beach-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/refreshed-design-and-interiors-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/cleveland-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/ep-design-studio-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/fresno-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/bluebelle-vintage-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/baltimore-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/stayvanah-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/charlotte-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/nilmira-living-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/new-orleans-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/eye-for-design-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/cincinnati-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-stayvanah/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/stayvanah-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-nilmira-living/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/nilmira-living-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-eye-for-design/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/eye-for-design-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/stayvanah-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-stayvanah/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/nilmira-living-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-nilmira-living/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/eye-for-design-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-eye-for-design/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/haven-home-staging-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/chicago-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/vacay-in-tucson-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/tucson-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/kb-design-757-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/virginia-beach-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/haven-home-staging-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/chicago-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/vacay-in-tucson-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/tucson-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/kb-design-757-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/virginia-beach-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-haven-home-staging/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/haven-home-staging-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-vacay-in-tucson/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/vacay-in-tucson-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-kb-design-757/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/kb-design-757-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/the-cozy-palette-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/los-angeles-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/nobo-interiors-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/portland-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/short-stay-studio-pricing/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/seattle-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/the-cozy-palette-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/los-angeles-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/nobo-interiors-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/portland-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/short-stay-studio-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/seattle-airbnb-furnishing-provider-alternatives/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-the-cozy-palette/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/the-cozy-palette-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-nobo-interiors/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/nobo-interiors-alternative/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/compare/companies/mybnbdesign-vs-short-stay-studio/'] = '2026-12-14'
reviewed_dates[ORIGIN + '/alternatives/short-stay-studio-alternative/'] = '2026-12-14'
# Connect reviewed city service pages with their matched buyer guides.
city_package_guides = (
    ('/markets/los-angeles-ca.html', '/blog/los-angeles-airbnb-interior-design-cost/', '/blog/los-angeles-airbnb-furnishing-packages/', 'Los Angeles'),
    ('/markets/chicago-il.html', '/blog/chicago-airbnb-interior-design-cost/', '/blog/chicago-airbnb-furnishing-packages/', 'Chicago'),
    ('/markets/houston-tx.html', '/blog/houston-airbnb-interior-design-cost/', '/blog/houston-airbnb-furnishing-packages/', 'Houston'),
    ('/markets/philadelphia-pa.html', '/blog/philadelphia-airbnb-interior-design-cost/', '/blog/philadelphia-airbnb-furnishing-packages/', 'Philadelphia'),
    ('/markets/san-antonio-tx.html', '/blog/san-antonio-airbnb-interior-design-cost/', '/blog/san-antonio-airbnb-furnishing-packages/', 'San Antonio'),
    ('/markets/dallas-tx.html', '/blog/dallas-airbnb-interior-design-cost/', '/blog/dallas-airbnb-furnishing-packages/', 'Dallas'),
    ('/markets/jacksonville-fl.html', '/blog/jacksonville-airbnb-interior-design-cost/', '/blog/jacksonville-airbnb-furnishing-packages/', 'Jacksonville'),
    ('/markets/charlotte-nc.html', '/blog/charlotte-airbnb-interior-design-cost/', '/blog/charlotte-airbnb-furnishing-packages/', 'Charlotte'),
    ('/markets/columbus-oh.html', '/blog/columbus-ohio-airbnb-interior-design-cost/', '/blog/columbus-ohio-airbnb-furnishing-packages/', 'Columbus'),
    ('/markets/indianapolis-in.html', '/blog/indianapolis-airbnb-interior-design-cost/', '/blog/indianapolis-airbnb-furnishing-packages/', 'Indianapolis'),
    ('/markets/seattle-wa.html', '/blog/seattle-airbnb-interior-design-cost/', '/blog/seattle-airbnb-furnishing-packages/', 'Seattle'),
    ('/markets/denver-co.html', '/blog/denver-airbnb-interior-design-cost/', '/blog/denver-airbnb-furnishing-packages/', 'Denver'),
    ('/markets/nashville-tn.html', '/blog/nashville-airbnb-interior-design-cost/', '/blog/nashville-airbnb-furnishing-packages/', 'Nashville'),
    ('/markets/oklahoma-city-ok.html', '/blog/oklahoma-city-airbnb-interior-design-cost/', '/blog/oklahoma-city-airbnb-furnishing-packages/', 'Oklahoma City'),
    ('/markets/detroit-mi.html', '/blog/detroit-airbnb-interior-design-cost/', '/blog/detroit-airbnb-furnishing-packages/', 'Detroit'),
    ('/markets/louisville-ky.html', '/blog/louisville-airbnb-interior-design-cost/', '/blog/louisville-airbnb-furnishing-packages/', 'Louisville'),
    ('/markets/portland-or.html', '/blog/portland-airbnb-interior-design-cost/', '/blog/portland-airbnb-furnishing-packages/', 'Portland'),
    ('/markets/memphis-tn.html', '/blog/memphis-airbnb-interior-design-cost/', '/blog/memphis-airbnb-furnishing-packages/', 'Memphis'),
    ('/markets/baltimore-md.html', '/blog/baltimore-airbnb-interior-design-cost/', '/blog/baltimore-airbnb-furnishing-packages/', 'Baltimore'),
    ('/markets/milwaukee-wi.html', '/blog/milwaukee-airbnb-interior-design-cost/', '/blog/milwaukee-airbnb-furnishing-packages/', 'Milwaukee'),
    ('/markets/albuquerque-nm.html', '/blog/albuquerque-airbnb-interior-design-cost/', '/blog/albuquerque-airbnb-furnishing-packages/', 'Albuquerque'),
    ('/markets/fresno-ca.html', '/blog/fresno-airbnb-interior-design-cost/', '/blog/fresno-airbnb-furnishing-packages/', 'Fresno'),
    ('/markets/tucson-az.html', '/blog/tucson-airbnb-interior-design-cost/', '/blog/tucson-airbnb-furnishing-packages/', 'Tucson'),
    ('/markets/sacramento-ca.html', '/blog/sacramento-airbnb-interior-design-cost/', '/blog/sacramento-airbnb-furnishing-packages/', 'Sacramento'),
    ('/markets/atlanta-ga.html', '/blog/atlanta-airbnb-interior-design-cost/', '/blog/atlanta-airbnb-furnishing-packages/', 'Atlanta'),
    ('/markets/kansas-city-mo.html', '/blog/kansas-city-airbnb-interior-design-cost/', '/blog/kansas-city-airbnb-furnishing-packages/', 'Kansas City'),
    ('/markets/raleigh-nc.html', '/blog/raleigh-airbnb-interior-design-cost/', '/blog/raleigh-airbnb-furnishing-packages/', 'Raleigh'),
    ('/markets/virginia-beach-va.html', '/blog/virginia-beach-airbnb-interior-design-cost/', '/blog/virginia-beach-airbnb-furnishing-packages/', 'Virginia Beach'),
    ('/markets/minneapolis-mn.html', '/blog/minneapolis-airbnb-interior-design-cost/', '/blog/minneapolis-airbnb-furnishing-packages/', 'Minneapolis'),
    ('/markets/tulsa-ok.html', '/blog/tulsa-airbnb-interior-design-cost/', '/blog/tulsa-airbnb-furnishing-packages/', 'Tulsa'),
    ('/markets/cleveland-oh.html', '/blog/cleveland-airbnb-interior-design-cost/', '/blog/cleveland-airbnb-furnishing-packages/', 'Cleveland'),
    ('/markets/new-orleans-la.html', '/blog/new-orleans-airbnb-interior-design-cost/', '/blog/new-orleans-airbnb-furnishing-packages/', 'New Orleans'),
    ('/markets/anaheim-ca.html', '/blog/anaheim-airbnb-interior-design-cost/', '/blog/anaheim-airbnb-furnishing-packages/', 'Anaheim'),
    ('/markets/orlando-fl.html', '/blog/orlando-airbnb-interior-design-cost/', '/blog/orlando-airbnb-furnishing-packages/', 'Orlando'),
    ('/markets/cincinnati-oh.html', '/blog/cincinnati-airbnb-interior-design-cost/', '/blog/cincinnati-airbnb-furnishing-packages/', 'Cincinnati'),
    ('/markets/pittsburgh-pa.html', '/blog/pittsburgh-airbnb-interior-design-cost/', '/blog/pittsburgh-airbnb-furnishing-packages/', 'Pittsburgh'),
    ('/markets/reno-nv.html', '/blog/reno-airbnb-interior-design-cost/', '/blog/reno-airbnb-furnishing-packages/', 'Reno'),
    ('/markets/st-louis-mo.html', '/blog/st-louis-airbnb-interior-design-cost/', '/blog/st-louis-airbnb-furnishing-packages/', 'St. Louis'),
    ('/markets/buffalo-ny.html', '/blog/buffalo-airbnb-interior-design-cost/', '/blog/buffalo-airbnb-furnishing-packages/', 'Buffalo'),
    ('/markets/boise-id.html', '/blog/boise-airbnb-interior-design-cost/', '/blog/boise-airbnb-furnishing-packages/', 'Boise'),
    ('/markets/richmond-va.html', '/blog/richmond-airbnb-interior-design-cost/', '/blog/richmond-airbnb-furnishing-packages/', 'Richmond'),
)
city_service_backlinks = (
    ('/blog/san-diego-airbnb-interior-design-cost/', '/markets/san-diego-ca.html', 'San Diego'),
    ('/blog/san-diego-airbnb-furnishing-packages/', '/markets/san-diego-ca.html', 'San Diego'),
    ('/blog/jacksonville-airbnb-furnishing-packages/', '/markets/jacksonville-fl.html', 'Jacksonville'),
    ('/blog/austin-airbnb-interior-design-cost/', '/markets/austin-tx.html', 'Austin'),
    ('/blog/austin-airbnb-furnishing-packages/', '/markets/austin-tx.html', 'Austin'),
    ('/blog/las-vegas-airbnb-interior-design-cost/', '/markets/las-vegas-nv.html', 'Las Vegas'),
    ('/blog/las-vegas-airbnb-furnishing-packages/', '/markets/las-vegas-nv.html', 'Las Vegas'),
    ('/blog/miami-airbnb-interior-design-cost/', '/markets/miami-fl.html', 'Miami'),
    ('/blog/miami-airbnb-furnishing-packages/', '/markets/miami-fl.html', 'Miami'),
    ('/blog/tampa-airbnb-interior-design-cost/', '/markets/tampa-fl.html', 'Tampa'),
    ('/blog/tampa-airbnb-furnishing-packages/', '/markets/tampa-fl.html', 'Tampa'),
    ('/blog/scottsdale-airbnb-interior-design-cost/', '/markets/scottsdale-az.html', 'Scottsdale'),
)

def add_city_buyer_link(source_path, destination, paragraph, related_path=None):
    source_file = OUT / source_path.lstrip('/')
    if source_path.endswith('/'):
        source_file /= 'index.html'
    destination_file = OUT / destination.lstrip('/')
    if destination.endswith('/'):
        destination_file /= 'index.html'
    assert destination_file.is_file(), f'Missing city link destination: {destination}'
    page = source_file.read_text(encoding='utf-8')
    paths = {
        urlsplit(urljoin(ORIGIN + source_path, href)).path
        for href in re.findall(r"""<a\b[^>]*\bhref\s*=\s*["']([^"']+)["']""", page, re.I)
    }
    if destination in paths:
        return
    # Keep package selection beside the existing installed-budget guidance when possible.
    anchor = None
    if related_path:
        for match in re.finditer(r'<p\b[^>]*>.*?</p>', page, re.S | re.I):
            if related_path in match.group():
                anchor = match.end()
                break
    if anchor is None:
        tail = re.search(r'</main>|<footer\b', page, re.I)
        assert tail, f'No editorial insertion point for {source_path}'
        anchor = tail.start()
    source_file.write_text(page[:anchor] + '\n' + paragraph + '\n' + page[anchor:], encoding='utf-8')
    reviewed_dates[ORIGIN + source_path] = max(reviewed_dates.get(ORIGIN + source_path, ''), '2026-12-14')

for hub, cost_guide, package_guide, city in city_package_guides:
    add_city_buyer_link(
        hub, package_guide,
        f'<p>Compare room inventory, installation and handoff in the '
        f'<a href="{package_guide}">{escape(city)} Airbnb furnishing package guide</a>.</p>',
        cost_guide,
    )

for guide, hub, city in city_service_backlinks:
    add_city_buyer_link(
        guide, hub,
        f'<p>For help planning an installation at your property, see our '
        f'<a href="{hub}">{escape(city)} vacation rental design service</a>.</p>',
    )

for city_link_repair_path in ('/markets/salt-lake-city-ut.html', '/blog/salt-lake-city-airbnb-interior-design-cost/', '/markets/birmingham-al.html', '/blog/birmingham-airbnb-interior-design-cost/', '/markets/fort-lauderdale-fl.html', '/blog/fort-lauderdale-airbnb-interior-design-cost/', '/blog/fort-lauderdale-airbnb-furnishing-packages/', '/compare/fort-lauderdale-airbnb-furnishing-provider-alternatives/', '/markets/charleston-sc.html', '/blog/charleston-airbnb-interior-design-cost/', '/blog/charleston-airbnb-furnishing-packages/', '/compare/charleston-airbnb-furnishing-provider-alternatives/', '/blog/glendale-airbnb-interior-design-cost/', '/blog/glendale-airbnb-furnishing-packages/', '/compare/glendale-airbnb-furnishing-provider-alternatives/', '/blog/aurora-airbnb-interior-design-cost/', '/blog/aurora-airbnb-furnishing-packages/', '/compare/aurora-airbnb-furnishing-provider-alternatives/'):
    reviewed_dates[ORIGIN + city_link_repair_path] = '2026-12-15'

for state_specific_guide_path in ('/compare/glendale-airbnb-furnishing-provider-alternatives/', '/markets/glendale-ca.html', '/blog/glendale-ca-airbnb-interior-design-cost/', '/blog/glendale-ca-airbnb-furnishing-packages/', '/compare/aurora-airbnb-furnishing-provider-alternatives/', '/markets/aurora-il.html', '/blog/aurora-il-airbnb-interior-design-cost/', '/blog/aurora-il-airbnb-furnishing-packages/', '/compare/kansas-city-ks-airbnb-furnishing-provider-alternatives/', '/markets/kansas-city-ks.html', '/blog/kansas-city-ks-airbnb-interior-design-cost/', '/blog/kansas-city-ks-airbnb-furnishing-packages/', '/blog/glendale-airbnb-interior-design-cost/', '/blog/glendale-airbnb-furnishing-packages/', '/blog/aurora-airbnb-interior-design-cost/', '/blog/aurora-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + state_specific_guide_path] = '2026-12-15'
for high_priority_provider_path in ('/compare/new-york-airbnb-furnishing-provider-alternatives/', '/markets/new-york-ny.html', '/blog/new-york-airbnb-interior-design-cost/', '/blog/new-york-airbnb-furnishing-packages/', '/compare/phoenix-airbnb-furnishing-provider-alternatives/', '/markets/phoenix-az.html', '/blog/phoenix-airbnb-interior-design-cost/', '/blog/phoenix-airbnb-furnishing-packages/', '/compare/fort-worth-airbnb-furnishing-provider-alternatives/', '/markets/fort-worth-tx.html', '/blog/fort-worth-airbnb-interior-design-cost/', '/blog/fort-worth-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + high_priority_provider_path] = '2026-12-15'
for second_priority_provider_path in ('/compare/san-jose-airbnb-furnishing-provider-alternatives/', '/markets/san-jose-ca.html', '/blog/san-jose-airbnb-interior-design-cost/', '/blog/san-jose-airbnb-furnishing-packages/', '/compare/san-francisco-airbnb-furnishing-provider-alternatives/', '/markets/san-francisco-ca.html', '/blog/san-francisco-airbnb-interior-design-cost/', '/blog/san-francisco-airbnb-furnishing-packages/', '/compare/washington-airbnb-furnishing-provider-alternatives/', '/markets/washington-dc.html', '/blog/washington-airbnb-interior-design-cost/', '/blog/washington-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + second_priority_provider_path] = '2026-12-15'
for third_priority_provider_path in ('/compare/el-paso-airbnb-furnishing-provider-alternatives/', '/markets/el-paso-tx.html', '/blog/el-paso-airbnb-interior-design-cost/', '/blog/el-paso-airbnb-furnishing-packages/', '/compare/boston-airbnb-furnishing-provider-alternatives/', '/markets/boston-ma.html', '/blog/boston-airbnb-interior-design-cost/', '/blog/boston-airbnb-furnishing-packages/', '/compare/mesa-airbnb-furnishing-provider-alternatives/', '/markets/mesa-az.html', '/blog/mesa-airbnb-interior-design-cost/', '/blog/mesa-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + third_priority_provider_path] = '2026-12-15'
for fourth_priority_provider_path in ('/compare/colorado-springs-airbnb-furnishing-provider-alternatives/', '/markets/colorado-springs-co.html', '/blog/colorado-springs-airbnb-interior-design-cost/', '/blog/colorado-springs-airbnb-furnishing-packages/', '/compare/omaha-airbnb-furnishing-provider-alternatives/', '/markets/omaha-ne.html', '/blog/omaha-airbnb-interior-design-cost/', '/blog/omaha-airbnb-furnishing-packages/', '/compare/long-beach-airbnb-furnishing-provider-alternatives/', '/markets/long-beach-ca.html', '/blog/long-beach-airbnb-interior-design-cost/', '/blog/long-beach-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + fourth_priority_provider_path] = '2026-12-15'
for fifth_priority_provider_path in ('/compare/oakland-airbnb-furnishing-provider-alternatives/', '/markets/oakland-ca.html', '/blog/oakland-airbnb-interior-design-cost/', '/blog/oakland-airbnb-furnishing-packages/', '/compare/bakersfield-airbnb-furnishing-provider-alternatives/', '/markets/bakersfield-ca.html', '/blog/bakersfield-airbnb-interior-design-cost/', '/blog/bakersfield-airbnb-furnishing-packages/', '/compare/aurora-co-airbnb-furnishing-provider-alternatives/', '/markets/aurora-co.html', '/blog/aurora-airbnb-interior-design-cost/', '/blog/aurora-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + fifth_priority_provider_path] = '2026-12-15'
for sixth_priority_provider_path in ('/compare/arlington-airbnb-furnishing-provider-alternatives/', '/markets/arlington-tx.html', '/blog/arlington-airbnb-interior-design-cost/', '/blog/arlington-airbnb-furnishing-packages/', '/compare/wichita-airbnb-furnishing-provider-alternatives/', '/markets/wichita-ks.html', '/blog/wichita-airbnb-interior-design-cost/', '/blog/wichita-airbnb-furnishing-packages/', '/compare/henderson-airbnb-furnishing-provider-alternatives/', '/markets/henderson-nv.html', '/blog/henderson-airbnb-interior-design-cost/', '/blog/henderson-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + sixth_priority_provider_path] = '2026-12-15'
for seventh_priority_provider_path in ('/compare/honolulu-airbnb-furnishing-provider-alternatives/', '/markets/honolulu-hi.html', '/blog/honolulu-airbnb-interior-design-cost/', '/blog/honolulu-airbnb-furnishing-packages/', '/compare/lexington-airbnb-furnishing-provider-alternatives/', '/markets/lexington-ky.html', '/blog/lexington-airbnb-interior-design-cost/', '/blog/lexington-airbnb-furnishing-packages/', '/compare/stockton-airbnb-furnishing-provider-alternatives/', '/markets/stockton-ca.html', '/blog/stockton-airbnb-interior-design-cost/', '/blog/stockton-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + seventh_priority_provider_path] = '2026-12-15'
for eighth_priority_provider_path in ('/compare/newark-airbnb-furnishing-provider-alternatives/', '/markets/newark-nj.html', '/blog/newark-airbnb-interior-design-cost/', '/blog/newark-airbnb-furnishing-packages/', '/compare/riverside-airbnb-furnishing-provider-alternatives/', '/markets/riverside-ca.html', '/blog/riverside-airbnb-interior-design-cost/', '/blog/riverside-airbnb-furnishing-packages/', '/compare/irvine-airbnb-furnishing-provider-alternatives/', '/markets/irvine-ca.html', '/blog/irvine-airbnb-interior-design-cost/', '/blog/irvine-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + eighth_priority_provider_path] = '2026-12-15'
for ninth_priority_provider_path in ('/compare/corpus-christi-airbnb-furnishing-provider-alternatives/', '/markets/corpus-christi-tx.html', '/blog/corpus-christi-airbnb-interior-design-cost/', '/blog/corpus-christi-airbnb-furnishing-packages/', '/compare/santa-ana-airbnb-furnishing-provider-alternatives/', '/markets/santa-ana-ca.html', '/blog/santa-ana-airbnb-interior-design-cost/', '/blog/santa-ana-airbnb-furnishing-packages/', '/compare/greensboro-airbnb-furnishing-provider-alternatives/', '/markets/greensboro-nc.html', '/blog/greensboro-airbnb-interior-design-cost/', '/blog/greensboro-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + ninth_priority_provider_path] = '2026-12-15'
for tenth_priority_provider_path in ('/compare/st-paul-airbnb-furnishing-provider-alternatives/', '/markets/st-paul-mn.html', '/blog/st-paul-airbnb-interior-design-cost/', '/blog/st-paul-airbnb-furnishing-packages/', '/compare/jersey-city-airbnb-furnishing-provider-alternatives/', '/markets/jersey-city-nj.html', '/blog/jersey-city-airbnb-interior-design-cost/', '/blog/jersey-city-airbnb-furnishing-packages/', '/compare/lincoln-airbnb-furnishing-provider-alternatives/', '/markets/lincoln-ne.html', '/blog/lincoln-airbnb-interior-design-cost/', '/blog/lincoln-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + tenth_priority_provider_path] = '2026-12-15'
for eleventh_priority_provider_path in ('/compare/north-las-vegas-airbnb-furnishing-provider-alternatives/', '/markets/north-las-vegas-nv.html', '/blog/north-las-vegas-airbnb-interior-design-cost/', '/blog/north-las-vegas-airbnb-furnishing-packages/', '/compare/plano-airbnb-furnishing-provider-alternatives/', '/markets/plano-tx.html', '/blog/plano-airbnb-interior-design-cost/', '/blog/plano-airbnb-furnishing-packages/', '/compare/gilbert-airbnb-furnishing-provider-alternatives/', '/markets/gilbert-az.html', '/blog/gilbert-airbnb-interior-design-cost/', '/blog/gilbert-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + eleventh_priority_provider_path] = '2026-12-15'
for twelfth_priority_provider_path in ('/compare/anchorage-airbnb-furnishing-provider-alternatives/', '/markets/anchorage-ak.html', '/blog/anchorage-airbnb-interior-design-cost/', '/blog/anchorage-airbnb-furnishing-packages/', '/compare/madison-airbnb-furnishing-provider-alternatives/', '/markets/madison-wi.html', '/blog/madison-airbnb-interior-design-cost/', '/blog/madison-airbnb-furnishing-packages/', '/compare/chandler-airbnb-furnishing-provider-alternatives/', '/markets/chandler-az.html', '/blog/chandler-airbnb-interior-design-cost/', '/blog/chandler-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + twelfth_priority_provider_path] = '2026-12-15'
for thirteenth_priority_provider_path in ('/compare/chula-vista-airbnb-furnishing-provider-alternatives/', '/markets/chula-vista-ca.html', '/blog/chula-vista-airbnb-interior-design-cost/', '/blog/chula-vista-airbnb-furnishing-packages/', '/compare/fort-wayne-airbnb-furnishing-provider-alternatives/', '/markets/fort-wayne-in.html', '/blog/fort-wayne-airbnb-interior-design-cost/', '/blog/fort-wayne-airbnb-furnishing-packages/', '/compare/lubbock-airbnb-furnishing-provider-alternatives/', '/markets/lubbock-tx.html', '/blog/lubbock-airbnb-interior-design-cost/', '/blog/lubbock-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + thirteenth_priority_provider_path] = '2026-12-15'
for fourteenth_priority_provider_path in ('/compare/laredo-airbnb-furnishing-provider-alternatives/', '/markets/laredo-tx.html', '/blog/laredo-airbnb-interior-design-cost/', '/blog/laredo-airbnb-furnishing-packages/', '/compare/port-st-lucie-airbnb-furnishing-provider-alternatives/', '/markets/port-st-lucie-fl.html', '/blog/port-st-lucie-airbnb-interior-design-cost/', '/blog/port-st-lucie-airbnb-furnishing-packages/', '/compare/st-petersburg-airbnb-furnishing-provider-alternatives/', '/markets/st-petersburg-fl.html', '/blog/st-petersburg-airbnb-interior-design-cost/', '/blog/st-petersburg-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + fourteenth_priority_provider_path] = '2026-12-15'
for fifteenth_priority_provider_path in ('/compare/toledo-airbnb-furnishing-provider-alternatives/', '/markets/toledo-oh.html', '/blog/toledo-airbnb-interior-design-cost/', '/blog/toledo-airbnb-furnishing-packages/', '/compare/glendale-az-airbnb-furnishing-provider-alternatives/', '/markets/glendale-az.html', '/blog/glendale-airbnb-interior-design-cost/', '/blog/glendale-airbnb-furnishing-packages/', '/compare/winston-salem-airbnb-furnishing-provider-alternatives/', '/markets/winston-salem-nc.html', '/blog/winston-salem-airbnb-interior-design-cost/', '/blog/winston-salem-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + fifteenth_priority_provider_path] = '2026-12-15'
for sixteenth_priority_provider_path in ('/compare/irving-airbnb-furnishing-provider-alternatives/', '/markets/irving-tx.html', '/blog/irving-airbnb-interior-design-cost/', '/blog/irving-airbnb-furnishing-packages/', '/compare/chesapeake-airbnb-furnishing-provider-alternatives/', '/markets/chesapeake-va.html', '/blog/chesapeake-airbnb-interior-design-cost/', '/blog/chesapeake-airbnb-furnishing-packages/', '/compare/garland-airbnb-furnishing-provider-alternatives/', '/markets/garland-tx.html', '/blog/garland-airbnb-interior-design-cost/', '/blog/garland-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + sixteenth_priority_provider_path] = '2026-12-15'
for seventeenth_priority_provider_path in ('/compare/frisco-airbnb-furnishing-provider-alternatives/', '/markets/frisco-tx.html', '/blog/frisco-airbnb-interior-design-cost/', '/blog/frisco-airbnb-furnishing-packages/', '/compare/cape-coral-airbnb-furnishing-provider-alternatives/', '/markets/cape-coral-fl.html', '/blog/cape-coral-airbnb-interior-design-cost/', '/blog/cape-coral-airbnb-furnishing-packages/', '/compare/mckinney-airbnb-furnishing-provider-alternatives/', '/markets/mckinney-tx.html', '/blog/mckinney-airbnb-interior-design-cost/', '/blog/mckinney-airbnb-furnishing-packages/', '/compare/huntsville-airbnb-furnishing-provider-alternatives/', '/markets/huntsville-al.html', '/blog/huntsville-airbnb-interior-design-cost/', '/blog/huntsville-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + seventeenth_priority_provider_path] = '2026-12-15'

reviewed_dates[ORIGIN + '/compare/'] = '2026-12-15'
reviewed_dates[ORIGIN + '/compare/companies/str-cribs-vs-anna-le-pley-taylor/'] = '2026-12-15'
reviewed_dates[ORIGIN + '/compare/companies/amenistays-vs-colormybnb/'] = '2026-12-15'
reviewed_dates[ORIGIN + '/markets/lake-worth-beach-fl.html'] = '2026-12-15'

for colormybnb_review_path in ('/reviews/colormybnb-reviews/', '/reviews/', '/compare/colormybnb-pricing/', '/alternatives/colormybnb-alternative/'):
    reviewed_dates[ORIGIN + colormybnb_review_path] = '2026-12-15'

for euphoria_review_path in ('/reviews/euphoria-interiors-reviews/', '/reviews/', '/compare/euphoria-interiors-pricing/', '/alternatives/euphoria-interiors-alternative/'):
    reviewed_dates[ORIGIN + euphoria_review_path] = '2026-12-15'

for hostgpo_review_path in ('/reviews/hostgpo-reviews/', '/reviews/', '/compare/hostgpo-pricing/', '/alternatives/hostgpo-alternative/'):
    reviewed_dates[ORIGIN + hostgpo_review_path] = '2026-12-15'

for round_rock_buyer_path in ('/blog/round-rock-tx-airbnb-interior-design-cost/', '/blog/round-rock-tx-airbnb-furnishing-packages/', '/compare/round-rock-tx-airbnb-furnishing-provider-alternatives/', '/markets/round-rock-tx.html', '/compare/'):
    reviewed_dates[ORIGIN + round_rock_buyer_path] = '2026-12-15'

for jackson_buyer_path in ('/blog/jackson-ms-airbnb-interior-design-cost/', '/blog/jackson-ms-airbnb-furnishing-packages/', '/compare/jackson-ms-airbnb-furnishing-provider-alternatives/', '/markets/jackson-ms.html', '/compare/'):
    reviewed_dates[ORIGIN + jackson_buyer_path] = '2026-12-15'

for pasadena_buyer_path in ('/blog/pasadena-ca-airbnb-interior-design-cost/', '/blog/pasadena-ca-airbnb-furnishing-packages/', '/compare/pasadena-ca-airbnb-furnishing-provider-alternatives/', '/markets/pasadena-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + pasadena_buyer_path] = '2026-12-15'

for richmond_buyer_path in ('/blog/richmond-ca-airbnb-interior-design-cost/', '/blog/richmond-ca-airbnb-furnishing-packages/', '/compare/richmond-ca-airbnb-furnishing-provider-alternatives/', '/markets/richmond-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + richmond_buyer_path] = '2026-12-15'

for columbia_buyer_path in ('/blog/columbia-mo-airbnb-interior-design-cost/', '/blog/columbia-mo-airbnb-furnishing-packages/', '/compare/columbia-mo-airbnb-furnishing-provider-alternatives/', '/markets/columbia-mo.html', '/compare/'):
    reviewed_dates[ORIGIN + columbia_buyer_path] = '2026-12-15'

for rochester_buyer_path in ('/blog/rochester-mn-airbnb-interior-design-cost/', '/blog/rochester-mn-airbnb-furnishing-packages/', '/compare/rochester-mn-airbnb-furnishing-provider-alternatives/', '/markets/rochester-mn.html', '/compare/'):
    reviewed_dates[ORIGIN + rochester_buyer_path] = '2026-12-15'

for springfield_buyer_path in ('/blog/springfield-il-airbnb-interior-design-cost/', '/blog/springfield-il-airbnb-furnishing-packages/', '/compare/springfield-il-airbnb-furnishing-provider-alternatives/', '/markets/springfield-il.html', '/compare/'):
    reviewed_dates[ORIGIN + springfield_buyer_path] = '2026-12-15'

for peoria_buyer_path in ('/blog/peoria-il-airbnb-interior-design-cost/', '/blog/peoria-il-airbnb-furnishing-packages/', '/compare/peoria-il-airbnb-furnishing-provider-alternatives/', '/markets/peoria-il.html', '/compare/'):
    reviewed_dates[ORIGIN + peoria_buyer_path] = '2026-12-15'

for stamford_buyer_path in ('/blog/stamford-ct-airbnb-interior-design-cost/', '/blog/stamford-ct-airbnb-furnishing-packages/', '/compare/stamford-ct-airbnb-furnishing-provider-alternatives/', '/markets/stamford-ct.html', '/compare/'):
    reviewed_dates[ORIGIN + stamford_buyer_path] = '2026-12-15'

for lewisville_buyer_path in ('/blog/lewisville-tx-airbnb-interior-design-cost/', '/blog/lewisville-tx-airbnb-furnishing-packages/', '/compare/lewisville-tx-airbnb-furnishing-provider-alternatives/', '/markets/lewisville-tx.html', '/compare/'):
    reviewed_dates[ORIGIN + lewisville_buyer_path] = '2026-12-15'

for coral_springs_buyer_path in ('/blog/coral-springs-fl-airbnb-interior-design-cost/', '/blog/coral-springs-fl-airbnb-furnishing-packages/', '/compare/coral-springs-fl-airbnb-furnishing-provider-alternatives/', '/markets/coral-springs-fl.html', '/compare/'):
    reviewed_dates[ORIGIN + coral_springs_buyer_path] = '2026-12-15'

for new_haven_buyer_path in ('/blog/new-haven-ct-airbnb-interior-design-cost/', '/blog/new-haven-ct-airbnb-furnishing-packages/', '/compare/new-haven-ct-airbnb-furnishing-provider-alternatives/', '/markets/new-haven-ct.html', '/compare/'):
    reviewed_dates[ORIGIN + new_haven_buyer_path] = '2026-12-15'

for fullerton_buyer_path in ('/blog/fullerton-ca-airbnb-interior-design-cost/', '/blog/fullerton-ca-airbnb-furnishing-packages/', '/compare/fullerton-ca-airbnb-furnishing-provider-alternatives/', '/markets/fullerton-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + fullerton_buyer_path] = '2026-12-15'

for torrance_buyer_path in ('/blog/torrance-ca-airbnb-interior-design-cost/', '/blog/torrance-ca-airbnb-furnishing-packages/', '/compare/torrance-ca-airbnb-furnishing-provider-alternatives/', '/markets/torrance-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + torrance_buyer_path] = '2026-12-15'

for orange_buyer_path in ('/blog/orange-ca-airbnb-interior-design-cost/', '/blog/orange-ca-airbnb-furnishing-packages/', '/compare/orange-ca-airbnb-furnishing-provider-alternatives/', '/markets/orange-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + orange_buyer_path] = '2026-12-15'

for cedar_rapids_buyer_path in ('/blog/cedar-rapids-ia-airbnb-interior-design-cost/', '/blog/cedar-rapids-ia-airbnb-furnishing-packages/', '/compare/cedar-rapids-ia-airbnb-furnishing-provider-alternatives/', '/markets/cedar-rapids-ia.html', '/compare/'):
    reviewed_dates[ORIGIN + cedar_rapids_buyer_path] = '2026-12-15'

reviewed_dates[ORIGIN + '/blog/airbnb-guest-bedroom-ideas-2026/'] = '2026-12-15'
reviewed_dates[ORIGIN + '/blog/airbnb-guest-bedroom-design-ideas.html'] = '2026-12-15'

for west_valley_city_buyer_path in ('/blog/west-valley-city-ut-airbnb-interior-design-cost/', '/blog/west-valley-city-ut-airbnb-furnishing-packages/', '/compare/west-valley-city-ut-airbnb-furnishing-provider-alternatives/', '/markets/west-valley-city-ut.html', '/compare/'):
    reviewed_dates[ORIGIN + west_valley_city_buyer_path] = '2026-12-15'

for hampton_buyer_path in ('/blog/hampton-va-airbnb-interior-design-cost/', '/blog/hampton-va-airbnb-furnishing-packages/', '/compare/hampton-va-airbnb-furnishing-provider-alternatives/', '/markets/hampton-va.html', '/compare/'):
    reviewed_dates[ORIGIN + hampton_buyer_path] = '2026-12-15'

reviewed_dates[ORIGIN + '/resources/guides/small-balcony-functional-plan/'] = '2026-12-15'

for warren_buyer_path in ('/blog/warren-mi-airbnb-interior-design-cost/', '/blog/warren-mi-airbnb-furnishing-packages/', '/compare/warren-mi-airbnb-furnishing-provider-alternatives/', '/markets/warren-mi.html', '/compare/'):
    reviewed_dates[ORIGIN + warren_buyer_path] = '2026-12-15'

for dayton_buyer_path in ('/blog/dayton-oh-airbnb-interior-design-cost/', '/blog/dayton-oh-airbnb-furnishing-packages/', '/compare/dayton-oh-airbnb-furnishing-provider-alternatives/', '/markets/dayton-oh.html', '/compare/'):
    reviewed_dates[ORIGIN + dayton_buyer_path] = '2026-12-15'

for fargo_buyer_path in ('/blog/fargo-nd-airbnb-interior-design-cost/', '/blog/fargo-nd-airbnb-furnishing-packages/', '/compare/fargo-nd-airbnb-furnishing-provider-alternatives/', '/markets/fargo-nd.html', '/compare/'):
    reviewed_dates[ORIGIN + fargo_buyer_path] = '2026-12-15'

for kent_buyer_path in ('/blog/kent-wa-airbnb-interior-design-cost/', '/blog/kent-wa-airbnb-furnishing-packages/', '/compare/kent-wa-airbnb-furnishing-provider-alternatives/', '/markets/kent-wa.html', '/compare/'):
    reviewed_dates[ORIGIN + kent_buyer_path] = '2026-12-15'

for carrollton_buyer_path in ('/blog/carrollton-tx-airbnb-interior-design-cost/', '/blog/carrollton-tx-airbnb-furnishing-packages/', '/compare/carrollton-tx-airbnb-furnishing-provider-alternatives/', '/markets/carrollton-tx.html', '/compare/'):
    reviewed_dates[ORIGIN + carrollton_buyer_path] = '2026-12-15'

for sterling_heights_buyer_path in ('/blog/sterling-heights-mi-airbnb-interior-design-cost/', '/blog/sterling-heights-mi-airbnb-furnishing-packages/', '/compare/sterling-heights-mi-airbnb-furnishing-provider-alternatives/', '/markets/sterling-heights-mi.html', '/compare/'):
    reviewed_dates[ORIGIN + sterling_heights_buyer_path] = '2026-12-15'

for santa_clara_buyer_path in ('/blog/santa-clara-ca-airbnb-interior-design-cost/', '/blog/santa-clara-ca-airbnb-furnishing-packages/', '/compare/santa-clara-ca-airbnb-furnishing-provider-alternatives/', '/markets/santa-clara-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + santa_clara_buyer_path] = '2026-12-15'

for abilene_buyer_path in ('/blog/abilene-tx-airbnb-interior-design-cost/', '/blog/abilene-tx-airbnb-furnishing-packages/', '/compare/abilene-tx-airbnb-furnishing-provider-alternatives/', '/markets/abilene-tx.html', '/compare/'):
    reviewed_dates[ORIGIN + abilene_buyer_path] = '2026-12-15'

for norman_buyer_path in ('/blog/norman-ok-airbnb-interior-design-cost/', '/blog/norman-ok-airbnb-furnishing-packages/', '/compare/norman-ok-airbnb-furnishing-provider-alternatives/', '/markets/norman-ok.html', '/compare/'):
    reviewed_dates[ORIGIN + norman_buyer_path] = '2026-12-15'

for pearland_buyer_path in ('/blog/pearland-tx-airbnb-interior-design-cost/', '/blog/pearland-tx-airbnb-furnishing-packages/', '/compare/pearland-tx-airbnb-furnishing-provider-alternatives/', '/markets/pearland-tx.html', '/compare/'):
    reviewed_dates[ORIGIN + pearland_buyer_path] = '2026-12-15'

for clovis_buyer_path in ('/blog/clovis-ca-airbnb-interior-design-cost/', '/blog/clovis-ca-airbnb-furnishing-packages/', '/compare/clovis-ca-airbnb-furnishing-provider-alternatives/', '/markets/clovis-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + clovis_buyer_path] = '2026-12-15'

for north_charleston_buyer_path in ('/blog/north-charleston-sc-airbnb-interior-design-cost/', '/blog/north-charleston-sc-airbnb-furnishing-packages/', '/compare/north-charleston-sc-airbnb-furnishing-provider-alternatives/', '/markets/north-charleston-sc.html', '/compare/'):
    reviewed_dates[ORIGIN + north_charleston_buyer_path] = '2026-12-15'

for athens_buyer_path in ('/blog/athens-ga-airbnb-interior-design-cost/', '/blog/athens-ga-airbnb-furnishing-packages/', '/compare/athens-ga-airbnb-furnishing-provider-alternatives/', '/markets/athens-ga.html', '/compare/'):
    reviewed_dates[ORIGIN + athens_buyer_path] = '2026-12-15'

for college_station_buyer_path in ('/blog/college-station-tx-airbnb-interior-design-cost/', '/blog/college-station-tx-airbnb-furnishing-packages/', '/compare/college-station-tx-airbnb-furnishing-provider-alternatives/', '/markets/college-station-tx.html', '/compare/'):
    reviewed_dates[ORIGIN + college_station_buyer_path] = '2026-12-15'

for wilmington_buyer_path in ('/blog/wilmington-nc-airbnb-interior-design-cost/', '/blog/wilmington-nc-airbnb-furnishing-packages/', '/compare/wilmington-nc-airbnb-furnishing-provider-alternatives/', '/markets/wilmington-nc.html', '/compare/'):
    reviewed_dates[ORIGIN + wilmington_buyer_path] = '2026-12-15'

for allentown_buyer_path in ('/blog/allentown-pa-airbnb-interior-design-cost/', '/blog/allentown-pa-airbnb-furnishing-packages/', '/compare/allentown-pa-airbnb-furnishing-provider-alternatives/', '/markets/allentown-pa.html', '/compare/'):
    reviewed_dates[ORIGIN + allentown_buyer_path] = '2026-12-15'

for topeka_buyer_path in ('/blog/topeka-ks-airbnb-interior-design-cost/', '/blog/topeka-ks-airbnb-furnishing-packages/', '/compare/topeka-ks-airbnb-furnishing-provider-alternatives/', '/markets/topeka-ks.html', '/compare/'):
    reviewed_dates[ORIGIN + topeka_buyer_path] = '2026-12-15'

for lakeland_buyer_path in ('/blog/lakeland-fl-airbnb-interior-design-cost/', '/blog/lakeland-fl-airbnb-furnishing-packages/', '/compare/lakeland-fl-airbnb-furnishing-provider-alternatives/', '/markets/lakeland-fl.html', '/compare/'):
    reviewed_dates[ORIGIN + lakeland_buyer_path] = '2026-12-15'

reviewed_dates[ORIGIN + '/compare/best-airbnb-furniture-packages/'] = '2026-12-15'
reviewed_dates[ORIGIN + '/blog/airbnb-furniture-budget-50k.html'] = '2026-12-15'
reviewed_dates[ORIGIN + '/blog/airbnb-furniture-budget-100k.html'] = '2026-12-15'

for buckeye_buyer_path in ('/blog/buckeye-az-airbnb-interior-design-cost/', '/blog/buckeye-az-airbnb-furnishing-packages/', '/compare/buckeye-az-airbnb-furnishing-provider-alternatives/', '/markets/buckeye-az.html', '/compare/'):
    reviewed_dates[ORIGIN + buckeye_buyer_path] = '2026-12-15'

for goodyear_buyer_path in ('/blog/goodyear-az-airbnb-interior-design-cost/', '/blog/goodyear-az-airbnb-furnishing-packages/', '/compare/goodyear-az-airbnb-furnishing-provider-alternatives/', '/markets/goodyear-az.html', '/compare/'):
    reviewed_dates[ORIGIN + goodyear_buyer_path] = '2026-12-15'

for broken_arrow_buyer_path in ('/blog/broken-arrow-ok-airbnb-interior-design-cost/', '/blog/broken-arrow-ok-airbnb-furnishing-packages/', '/compare/broken-arrow-ok-airbnb-furnishing-provider-alternatives/', '/markets/broken-arrow-ok.html', '/compare/'):
    reviewed_dates[ORIGIN + broken_arrow_buyer_path] = '2026-12-15'

for simi_valley_buyer_path in ('/blog/simi-valley-ca-airbnb-interior-design-cost/', '/blog/simi-valley-ca-airbnb-furnishing-packages/', '/compare/simi-valley-ca-airbnb-furnishing-provider-alternatives/', '/markets/simi-valley-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + simi_valley_buyer_path] = '2026-12-15'

for lafayette_buyer_path in ('/blog/lafayette-la-airbnb-interior-design-cost/', '/blog/lafayette-la-airbnb-furnishing-packages/', '/compare/lafayette-la-airbnb-furnishing-provider-alternatives/', '/markets/lafayette-la.html', '/compare/'):
    reviewed_dates[ORIGIN + lafayette_buyer_path] = '2026-12-15'

for vallejo_buyer_path in ('/blog/vallejo-ca-airbnb-interior-design-cost/', '/blog/vallejo-ca-airbnb-furnishing-packages/', '/compare/vallejo-ca-airbnb-furnishing-provider-alternatives/', '/markets/vallejo-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + vallejo_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/concord-ca-furnished-rental-interior-design-cost/', '/blog/concord-ca-furnished-rental-furnishing-packages/', '/compare/concord-ca-furnished-rental-provider-alternatives/', '/blog/arvada-co-airbnb-interior-design-cost/', '/blog/arvada-co-airbnb-furnishing-packages/', '/compare/arvada-co-airbnb-furnishing-provider-alternatives/', '/markets/concord-ca.html', '/markets/arvada-co.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/odessa-tx-airbnb-interior-design-cost/', '/blog/odessa-tx-airbnb-furnishing-packages/', '/compare/odessa-tx-airbnb-furnishing-provider-alternatives/', '/blog/cambridge-ma-airbnb-interior-design-cost/', '/blog/cambridge-ma-airbnb-furnishing-packages/', '/compare/cambridge-ma-airbnb-furnishing-provider-alternatives/', '/markets/odessa-tx.html', '/markets/cambridge-ma.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/new-braunfels-tx-airbnb-interior-design-cost/', '/blog/new-braunfels-tx-airbnb-furnishing-packages/', '/compare/new-braunfels-tx-airbnb-furnishing-provider-alternatives/', '/blog/fairfield-ca-furnished-rental-interior-design-cost/', '/blog/fairfield-ca-furnished-rental-furnishing-packages/', '/compare/fairfield-ca-furnished-rental-provider-alternatives/', '/markets/new-braunfels-tx.html', '/markets/fairfield-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/ann-arbor-mi-airbnb-interior-design-cost/', '/blog/ann-arbor-mi-airbnb-furnishing-packages/', '/compare/ann-arbor-mi-airbnb-furnishing-provider-alternatives/', '/blog/thousand-oaks-ca-furnished-rental-interior-design-cost/', '/blog/thousand-oaks-ca-furnished-rental-furnishing-packages/', '/compare/thousand-oaks-ca-furnished-rental-provider-alternatives/', '/markets/ann-arbor-mi.html', '/markets/thousand-oaks-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/hartford-ct-airbnb-interior-design-cost/', '/blog/hartford-ct-airbnb-furnishing-packages/', '/compare/hartford-ct-airbnb-furnishing-provider-alternatives/', '/blog/berkeley-ca-airbnb-interior-design-cost/', '/blog/berkeley-ca-airbnb-furnishing-packages/', '/compare/berkeley-ca-airbnb-furnishing-provider-alternatives/', '/markets/hartford-ct.html', '/markets/berkeley-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/independence-mo-airbnb-interior-design-cost/', '/blog/independence-mo-airbnb-furnishing-packages/', '/compare/independence-mo-airbnb-furnishing-provider-alternatives/', '/blog/billings-mt-airbnb-interior-design-cost/', '/blog/billings-mt-airbnb-furnishing-packages/', '/compare/billings-mt-airbnb-furnishing-provider-alternatives/', '/markets/independence-mo.html', '/markets/billings-mt.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/high-point-nc-airbnb-interior-design-cost/', '/blog/high-point-nc-airbnb-furnishing-packages/', '/compare/high-point-nc-airbnb-furnishing-provider-alternatives/', '/blog/nampa-id-airbnb-interior-design-cost/', '/blog/nampa-id-airbnb-furnishing-packages/', '/compare/nampa-id-airbnb-furnishing-provider-alternatives/', '/markets/high-point-nc.html', '/markets/nampa-id.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/lowell-ma-furnished-rental-interior-design-cost/', '/blog/lowell-ma-furnished-rental-furnishing-packages/', '/compare/lowell-ma-furnished-rental-provider-alternatives/', '/blog/league-city-tx-airbnb-interior-design-cost/', '/blog/league-city-tx-airbnb-furnishing-packages/', '/compare/league-city-tx-airbnb-furnishing-provider-alternatives/', '/markets/lowell-ma.html', '/markets/league-city-tx.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/conroe-tx-airbnb-interior-design-cost/', '/blog/conroe-tx-airbnb-furnishing-packages/', '/compare/conroe-tx-airbnb-furnishing-provider-alternatives/', '/blog/antioch-ca-furnished-rental-interior-design-cost/', '/blog/antioch-ca-furnished-rental-furnishing-packages/', '/compare/antioch-ca-furnished-rental-provider-alternatives/', '/markets/conroe-tx.html', '/markets/antioch-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/menifee-ca-furnished-rental-interior-design-cost/', '/blog/menifee-ca-furnished-rental-furnishing-packages/', '/compare/menifee-ca-furnished-rental-provider-alternatives/', '/blog/richardson-tx-airbnb-interior-design-cost/', '/blog/richardson-tx-airbnb-furnishing-packages/', '/compare/richardson-tx-airbnb-furnishing-provider-alternatives/', '/markets/menifee-ca.html', '/markets/richardson-tx.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/las-cruces-nm-airbnb-interior-design-cost/', '/blog/las-cruces-nm-airbnb-furnishing-packages/', '/compare/las-cruces-nm-airbnb-furnishing-provider-alternatives/', '/markets/las-cruces-nm.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/manchester-nh-airbnb-interior-design-cost/', '/blog/manchester-nh-airbnb-furnishing-packages/', '/compare/manchester-nh-airbnb-furnishing-provider-alternatives/', '/markets/manchester-nh.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/west-jordan-ut-airbnb-interior-design-cost/', '/blog/west-jordan-ut-airbnb-furnishing-packages/', '/compare/west-jordan-ut-airbnb-furnishing-provider-alternatives/', '/markets/west-jordan-ut.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/westminster-co-airbnb-interior-design-cost/', '/blog/westminster-co-airbnb-furnishing-packages/', '/compare/westminster-co-airbnb-furnishing-provider-alternatives/', '/markets/westminster-co.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/evansville-in-airbnb-interior-design-cost/', '/blog/evansville-in-airbnb-furnishing-packages/', '/compare/evansville-in-airbnb-furnishing-provider-alternatives/', '/markets/evansville-in.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/waterbury-ct-airbnb-interior-design-cost/', '/blog/waterbury-ct-airbnb-furnishing-packages/', '/compare/waterbury-ct-airbnb-furnishing-provider-alternatives/', '/markets/waterbury-ct.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/elgin-il-airbnb-interior-design-cost/', '/blog/elgin-il-airbnb-furnishing-packages/', '/compare/elgin-il-airbnb-furnishing-provider-alternatives/', '/markets/elgin-il.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/greeley-co-airbnb-interior-design-cost/', '/blog/greeley-co-airbnb-furnishing-packages/', '/compare/greeley-co-airbnb-furnishing-provider-alternatives/', '/markets/greeley-co.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/temecula-ca-furnished-rental-interior-design-cost/', '/blog/temecula-ca-furnished-rental-furnishing-packages/', '/compare/temecula-ca-furnished-rental-provider-alternatives/', '/markets/temecula-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/concord-nc-airbnb-interior-design-cost/', '/blog/concord-nc-airbnb-furnishing-packages/', '/compare/concord-nc-airbnb-furnishing-provider-alternatives/', '/markets/concord-nc.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/provo-ut-airbnb-interior-design-cost/', '/blog/provo-ut-airbnb-furnishing-packages/', '/compare/provo-ut-airbnb-furnishing-provider-alternatives/', '/markets/provo-ut.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/rio-rancho-nm-airbnb-interior-design-cost/', '/blog/rio-rancho-nm-airbnb-furnishing-packages/', '/compare/rio-rancho-nm-airbnb-furnishing-provider-alternatives/', '/markets/rio-rancho-nm.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/clearwater-fl-furnished-rental-interior-design-cost/', '/blog/clearwater-fl-furnished-rental-furnishing-packages/', '/compare/clearwater-fl-furnished-rental-provider-alternatives/', '/markets/clearwater-fl.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/tuscaloosa-al-airbnb-interior-design-cost/', '/blog/tuscaloosa-al-airbnb-furnishing-packages/', '/compare/tuscaloosa-al-airbnb-furnishing-provider-alternatives/', '/markets/tuscaloosa-al.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/murrieta-ca-airbnb-interior-design-cost/', '/blog/murrieta-ca-airbnb-furnishing-packages/', '/compare/murrieta-ca-airbnb-furnishing-provider-alternatives/', '/markets/murrieta-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/lansing-mi-airbnb-interior-design-cost/', '/blog/lansing-mi-airbnb-furnishing-packages/', '/compare/lansing-mi-airbnb-furnishing-provider-alternatives/', '/markets/lansing-mi.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/tyler-tx-airbnb-interior-design-cost/', '/blog/tyler-tx-airbnb-furnishing-packages/', '/compare/tyler-tx-airbnb-furnishing-provider-alternatives/', '/markets/tyler-tx.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/miami-gardens-fl-airbnb-interior-design-cost/', '/blog/miami-gardens-fl-airbnb-furnishing-packages/', '/compare/miami-gardens-fl-airbnb-furnishing-provider-alternatives/', '/markets/miami-gardens-fl.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/everett-wa-airbnb-interior-design-cost/', '/blog/everett-wa-airbnb-furnishing-packages/', '/compare/everett-wa-airbnb-furnishing-provider-alternatives/', '/markets/everett-wa.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/allen-tx-airbnb-interior-design-cost/', '/blog/allen-tx-airbnb-furnishing-packages/', '/compare/allen-tx-airbnb-furnishing-provider-alternatives/', '/markets/allen-tx.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/beaumont-tx-airbnb-interior-design-cost/', '/blog/beaumont-tx-airbnb-furnishing-packages/', '/compare/beaumont-tx-airbnb-furnishing-provider-alternatives/', '/markets/beaumont-tx.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/south-fulton-ga-airbnb-interior-design-cost/', '/blog/south-fulton-ga-airbnb-furnishing-packages/', '/compare/south-fulton-ga-airbnb-furnishing-provider-alternatives/', '/markets/south-fulton-ga.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/carlsbad-ca-airbnb-interior-design-cost/', '/blog/carlsbad-ca-airbnb-furnishing-packages/', '/compare/carlsbad-ca-airbnb-furnishing-provider-alternatives/', '/markets/carlsbad-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/sparks-nv-airbnb-interior-design-cost/', '/blog/sparks-nv-airbnb-furnishing-packages/', '/compare/sparks-nv-airbnb-furnishing-provider-alternatives/', '/markets/sparks-nv.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/gresham-or-airbnb-interior-design-cost/', '/blog/gresham-or-airbnb-furnishing-packages/', '/compare/gresham-or-airbnb-furnishing-provider-alternatives/', '/markets/gresham-or.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/santa-maria-ca-airbnb-interior-design-cost/', '/blog/santa-maria-ca-airbnb-furnishing-packages/', '/compare/santa-maria-ca-airbnb-furnishing-provider-alternatives/', '/markets/santa-maria-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/hillsboro-or-airbnb-interior-design-cost/', '/blog/hillsboro-or-airbnb-furnishing-packages/', '/compare/hillsboro-or-airbnb-furnishing-provider-alternatives/', '/markets/hillsboro-or.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/davie-fl-airbnb-interior-design-cost/', '/blog/davie-fl-airbnb-furnishing-packages/', '/compare/davie-fl-airbnb-furnishing-provider-alternatives/', '/markets/davie-fl.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/edinburg-tx-airbnb-interior-design-cost/', '/blog/edinburg-tx-airbnb-furnishing-packages/', '/compare/edinburg-tx-airbnb-furnishing-provider-alternatives/', '/blog/pueblo-co-airbnb-interior-design-cost/', '/blog/pueblo-co-airbnb-furnishing-packages/', '/compare/pueblo-co-airbnb-furnishing-provider-alternatives/', '/markets/edinburg-tx.html', '/markets/pueblo-co.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/ventura-ca-airbnb-interior-design-cost/', '/blog/ventura-ca-airbnb-furnishing-packages/', '/compare/ventura-ca-airbnb-furnishing-provider-alternatives/', '/blog/palm-coast-fl-airbnb-interior-design-cost/', '/blog/palm-coast-fl-airbnb-furnishing-packages/', '/compare/palm-coast-fl-airbnb-furnishing-provider-alternatives/', '/markets/ventura-ca.html', '/markets/palm-coast-fl.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/costa-mesa-ca-furnished-rental-interior-design-cost/', '/blog/costa-mesa-ca-furnished-rental-furnishing-packages/', '/compare/costa-mesa-ca-furnished-rental-provider-alternatives/', '/blog/st-george-ut-airbnb-interior-design-cost/', '/blog/st-george-ut-airbnb-furnishing-packages/', '/compare/st-george-ut-airbnb-furnishing-provider-alternatives/', '/markets/costa-mesa-ca.html', '/markets/st-george-ut.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/centennial-co-airbnb-interior-design-cost/', '/blog/centennial-co-airbnb-furnishing-packages/', '/compare/centennial-co-airbnb-furnishing-provider-alternatives/', '/blog/downey-ca-furnished-rental-interior-design-cost/', '/blog/downey-ca-furnished-rental-furnishing-packages/', '/compare/downey-ca-furnished-rental-provider-alternatives/', '/markets/centennial-co.html', '/markets/downey-ca.html', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/spokane-valley-wa-airbnb-furnishing-packages/', '/blog/sugar-land-tx-airbnb-interior-design-cost/', '/markets/spokane-valley-wa.html', '/markets/sugar-land-tx.html'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/compare/lees-summit-mo-airbnb-furnishing-provider-alternatives/', '/blog/spokane-valley-wa-airbnb-interior-design-cost/', '/markets/lees-summit-mo.html', '/markets/spokane-valley-wa.html', '/blog/spokane-valley-wa-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

reviewed_dates[ORIGIN + '/compare/companies/hostgpo-vs-enchanted-home-studio/'] = '2026-12-15'

reviewed_dates[ORIGIN + '/compare/companies/foundhomeco-vs-colormybnb/'] = '2026-12-15'

for comparison_path in ('/compare/companies/minoan-vs-navilize/', '/compare/companies/navilize-vs-fulhaus/', '/compare/companies/turnkey-bnb-design-vs-colormybnb/'):
    reviewed_dates[ORIGIN + comparison_path] = '2026-12-15'

for city_buyer_path in ('/blog/sugar-land-tx-airbnb-furnishing-packages/', '/blog/lees-summit-mo-airbnb-interior-design-cost/', '/blog/fayetteville-ar-airbnb-interior-design-cost/', '/markets/sugar-land-tx.html', '/markets/lees-summit-mo.html', '/markets/fayetteville-ar.html', '/blog/sugar-land-tx-airbnb-interior-design-cost/', '/compare/lees-summit-mo-airbnb-furnishing-provider-alternatives/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/compare/sugar-land-tx-airbnb-furnishing-provider-alternatives/', '/compare/spokane-valley-wa-airbnb-furnishing-provider-alternatives/', '/blog/fayetteville-ar-airbnb-furnishing-packages/', '/markets/sugar-land-tx.html', '/markets/spokane-valley-wa.html', '/markets/fayetteville-ar.html', '/blog/sugar-land-tx-airbnb-interior-design-cost/', '/blog/sugar-land-tx-airbnb-furnishing-packages/', '/blog/spokane-valley-wa-airbnb-interior-design-cost/', '/blog/spokane-valley-wa-airbnb-furnishing-packages/', '/blog/fayetteville-ar-airbnb-interior-design-cost/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/compare/fayetteville-ar-airbnb-furnishing-provider-alternatives/', '/blog/lees-summit-mo-airbnb-furnishing-packages/', '/blog/lakewood-ca-furnished-rental-interior-design-cost/', '/markets/fayetteville-ar.html', '/markets/lees-summit-mo.html', '/markets/lakewood-ca.html', '/blog/fayetteville-ar-airbnb-interior-design-cost/', '/blog/fayetteville-ar-airbnb-furnishing-packages/', '/blog/lees-summit-mo-airbnb-interior-design-cost/', '/compare/lees-summit-mo-airbnb-furnishing-provider-alternatives/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/vista-ca-airbnb-interior-design-cost/', '/blog/boynton-beach-fl-airbnb-interior-design-cost/', '/blog/lakewood-ca-furnished-rental-furnishing-packages/', '/markets/vista-ca.html', '/markets/boynton-beach-fl.html', '/markets/lakewood-ca.html', '/blog/lakewood-ca-furnished-rental-interior-design-cost/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/blog/vista-ca-airbnb-furnishing-packages/', '/blog/boynton-beach-fl-airbnb-furnishing-packages/', '/compare/lakewood-ca-furnished-rental-provider-alternatives/', '/markets/vista-ca.html', '/markets/boynton-beach-fl.html', '/markets/lakewood-ca.html', '/blog/vista-ca-airbnb-interior-design-cost/', '/blog/boynton-beach-fl-airbnb-interior-design-cost/', '/blog/lakewood-ca-furnished-rental-interior-design-cost/', '/blog/lakewood-ca-furnished-rental-furnishing-packages/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for comparison_path in ('/compare/companies/pineapple-coast-vs-colormybnb/', '/compare/companies/belo-home-styling-vs-colormybnb/'):
    reviewed_dates[ORIGIN + comparison_path] = '2026-12-15'

for city_buyer_path in ('/compare/vista-ca-airbnb-furnishing-provider-alternatives/', '/compare/boynton-beach-fl-airbnb-furnishing-provider-alternatives/', '/markets/vista-ca.html', '/markets/boynton-beach-fl.html', '/blog/vista-ca-airbnb-interior-design-cost/', '/blog/vista-ca-airbnb-furnishing-packages/', '/blog/boynton-beach-fl-airbnb-interior-design-cost/', '/blog/boynton-beach-fl-airbnb-furnishing-packages/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

reviewed_dates[ORIGIN + '/compare/companies/colormybnb-vs-schieck-spaces/'] = '2026-12-15'

for city_buyer_path in ('/blog/rogers-ar-airbnb-interior-design-cost/', '/blog/rogers-ar-airbnb-furnishing-packages/', '/blog/ofallon-mo-furnished-rental-interior-design-cost/', '/markets/rogers-ar.html', '/markets/ofallon-mo.html'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/compare/rogers-ar-airbnb-furnishing-provider-alternatives/', '/blog/ofallon-mo-furnished-rental-furnishing-packages/', '/markets/rogers-ar.html', '/markets/ofallon-mo.html', '/blog/rogers-ar-airbnb-interior-design-cost/', '/blog/rogers-ar-airbnb-furnishing-packages/', '/blog/ofallon-mo-furnished-rental-interior-design-cost/', '/blog/', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

for city_buyer_path in ('/compare/ofallon-mo-furnished-rental-provider-alternatives/', '/markets/ofallon-mo.html', '/blog/ofallon-mo-furnished-rental-interior-design-cost/', '/blog/ofallon-mo-furnished-rental-furnishing-packages/', '/compare/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

reviewed_dates[ORIGIN + '/blog/problem-with-generic-amazon-furnishing-packages.html'] = '2026-12-15'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-15'

reviewed_dates[ORIGIN + '/blog/when-to-hire-professional-str-designer.html'] = '2026-12-15'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-15'

for city_buyer_path in ('/blog/palm-springs-ca-airbnb-interior-design-cost/', '/markets/palm-springs-ca.html', '/blog/palm-springs-airbnb-window-treatment-quote/', '/blog/'):
    reviewed_dates[ORIGIN + city_buyer_path] = '2026-12-15'

reviewed_dates[ORIGIN + '/best-airbnb-design-companies/'] = '2026-12-15'

for palm_buyer_path in ('/blog/palm-springs-ca-airbnb-furnishing-packages/', '/compare/palm-springs-ca-airbnb-furnishing-provider-alternatives/', '/markets/palm-springs-ca.html', '/blog/palm-springs-ca-airbnb-interior-design-cost/', '/blog/', '/compare/'):
    reviewed_dates[ORIGIN + palm_buyer_path] = '2026-12-15'

for outdoor_purchase_path in ('/blog/best-outdoor-furniture-for-airbnb/', '/blog/'):
    reviewed_dates[ORIGIN + outdoor_purchase_path] = '2026-12-15'

for rental_purchase_path in ('/blog/key-west-fl-airbnb-interior-design-cost/', '/markets/key-west-fl.html', '/compare/professional-stager/', '/blog/', '/compare/'):
    reviewed_dates[ORIGIN + rental_purchase_path] = '2026-12-15'

reviewed_dates[ORIGIN + '/blog/how-to-design-airbnb-in-key-west/'] = '2026-12-15'
reviewed_dates[ORIGIN + '/blog/'] = '2026-12-15'

for key_west_buyer_path in ('/blog/key-west-fl-airbnb-furnishing-packages/', '/compare/key-west-fl-airbnb-furnishing-provider-alternatives/', '/markets/key-west-fl.html', '/blog/key-west-fl-airbnb-interior-design-cost/', '/blog/', '/compare/'):
    reviewed_dates[ORIGIN + key_west_buyer_path] = '2026-12-15'

for install_purchase_path in ('/blog/panama-city-beach-fl-airbnb-interior-design-cost/', '/markets/panama-city-beach-fl.html', '/blog/vacation-rental-furnishing-company-panama-city-beach/', '/compare/facebook-marketplace-furnishing/', '/blog/', '/compare/'):
    reviewed_dates[ORIGIN + install_purchase_path] = '2026-12-15'

for pcb_buyer_path in ('/blog/panama-city-beach-fl-airbnb-furnishing-packages/', '/compare/panama-city-beach-fl-airbnb-furnishing-provider-alternatives/', '/markets/panama-city-beach-fl.html', '/blog/panama-city-beach-fl-airbnb-interior-design-cost/', '/blog/', '/compare/'):
    reviewed_dates[ORIGIN + pcb_buyer_path] = '2026-12-15'

for install_purchase_path in ('/blog/breckenridge-co-airbnb-interior-design-cost/', '/markets/breckenridge-co.html', '/blog/airbnb-design-service-breckenridge/', '/blog/how-to-decorate-airbnb-on-a-budget/', '/blog/'):
    reviewed_dates[ORIGIN + install_purchase_path] = '2026-12-15'

for breck_buyer_path in ('/blog/breckenridge-co-airbnb-furnishing-packages/', '/compare/breckenridge-co-airbnb-furnishing-provider-alternatives/', '/markets/breckenridge-co.html', '/blog/breckenridge-co-airbnb-interior-design-cost/', '/blog/', '/compare/'):
    reviewed_dates[ORIGIN + breck_buyer_path] = '2026-12-15'

for rental_purchase_path in ('/blog/st-augustine-fl-airbnb-interior-design-cost/', '/markets/st-augustine-fl.html', '/compare/str-design-studio/', '/blog/', '/compare/'):
    reviewed_dates[ORIGIN + rental_purchase_path] = '2026-12-15'

for augustine_buyer_path in ('/blog/st-augustine-fl-airbnb-furnishing-packages/', '/compare/st-augustine-fl-airbnb-furnishing-provider-alternatives/', '/markets/st-augustine-fl.html', '/blog/st-augustine-fl-airbnb-interior-design-cost/', '/blog/', '/compare/'):
    reviewed_dates[ORIGIN + augustine_buyer_path] = '2026-12-15'

reviewed_dates[ORIGIN + '/blog/how-to-design-lake-house-for-airbnb.html'] = '2026-12-15'

reviewed_dates[ORIGIN + '/blog/a-frame-airbnb-interior-design.html'] = '2026-12-15'

reviewed_dates[ORIGIN + '/blog/keypad-vs-smart-lock-comparison.html'] = '2026-12-15'

reviewed_dates[ORIGIN + '/blog/modern-design-for-short-term-rentals.html'] = '2026-12-15'

reviewed_dates[ORIGIN + '/blog/airbnb-design-for-studio-properties/'] = '2026-12-15'

retired_blog_urls = {
    ORIGIN + '/blog/best-lighting-for-airbnb-2026.html',
    ORIGIN + '/blog/best-outdoor-furniture-for-airbnb-2026.html',
}
reviewed_dates[ORIGIN + '/blog/best-patio-furniture-for-vacation-rental/'] = '2026-12-15'
blog_directory = OUT / 'blog/index.html'
blog_markup = blog_directory.read_text(encoding='utf-8')
replacement = blog_markup
for retired_url in sorted(retired_blog_urls):
    retired_card = re.compile(
        r'<article class="card">(?:(?!</article>).)*href="' + re.escape(retired_url)
        + r'"(?:(?!</article>).)*</article>', re.S
    )
    replacement = retired_card.sub('', replacement)
if replacement != blog_markup:
    blog_directory.write_text(replacement, encoding='utf-8')

for file in OUT.glob('sitemap*.xml'):
    tree = ET.parse(file)
    changed = False
    for row in list(tree.getroot()):
        loc = row.find('{*}loc')
        if loc is not None and loc.text in reviewed_dates:
            lastmod = row.find('{*}lastmod')
            if lastmod is None:
                lastmod = ET.SubElement(row, '{'+NS+'}lastmod')
            lastmod.text = max(lastmod.text or '', reviewed_dates[loc.text])
            changed = True
        if loc is not None and (loc.text in excluded or loc.text in retired_blog_urls):
            tree.getroot().remove(row)
            changed = True
    if changed:
        tree.write(file, encoding='utf-8', xml_declaration=True)

comparison_hub = OUT / 'compare/index.html'
if comparison_hub.is_file():
    hub_html = comparison_hub.read_text(encoding='utf-8')
    directory_start = '<!-- city-provider-directory:start -->'
    directory_end = '<!-- city-provider-directory:end -->'
    city_suffix = r'-(?:airbnb-furnishing|furnished-rental)-provider-alternatives/'
    city_links = []
    for loc in ET.parse(primary_sitemap).getroot().findall('./{*}url/{*}loc'):
        path = loc.text.removeprefix(ORIGIN)
        if not re.fullmatch(r'/compare/[a-z0-9-]+' + city_suffix, path):
            continue
        article = (OUT / path.strip('/') / 'index.html').read_text(encoding='utf-8')
        heading = re.search(r'<h1\b[^>]*>(.*?)</h1>', article, re.S)
        label = unescape(re.sub(r'<[^>]+>', '', heading.group(1))).strip()
        label = re.sub(r'^(?:Compare Airbnb Furnishing Providers|Airbnb Furnishing Companies and Alternatives) in ', '', label, flags=re.I)
        label = re.split(r' (?:Airbnb|furnished rental) ', label, maxsplit=1, flags=re.I)[0]
        city_links.append((label, path))

    items = '\n'.join(
        f'<li><a href="{escape(path)}">{escape(label)}</a></li>'
        for label, path in sorted(city_links, key=lambda link: link[0].casefold())
    )
    directory = (
        '<section aria-labelledby="city-provider-comparisons">'
        '<h2 id="city-provider-comparisons">Compare furnishing companies by city</h2>'
        '<p>Choose the city where the property is located. Each guide compares options for sourcing, receiving and installation, with local questions to ask before requesting a quote.</p>'
        f'<details><summary>Browse {len(city_links)} city comparisons</summary>'
        f'<ul style="columns:14rem">{items}</ul></details></section>'
    )
    replaced_hub, count = re.subn(
        re.escape(directory_start) + r'.*?' + re.escape(directory_end),
        lambda _: f'{directory_start}\n{directory}\n{directory_end}',
        hub_html,
        flags=re.S,
    )
    assert count == 1 and city_links, 'City comparison directory could not be built'
    comparison_hub.write_text(replaced_hub, encoding='utf-8')

submitted = {loc.text for sitemap in OUT.glob('sitemap*.xml') for loc in ET.parse(sitemap).getroot().findall('.//{*}loc')}
assert not excluded & submitted, 'Utility workbook leaked into a sitemap'
assert not retired_blog_urls & submitted, 'Retired blog URLs leaked into a sitemap'
assert all(ORIGIN + '/learn/reference/' + key + '/' in submitted for key in EDITORIAL), 'Guide missing from sitemap'
assert all((OUT / url[len(ORIGIN):].strip('/') / 'worksheet.csv').is_file() for url in excluded), 'Worksheet download missing'
print(json.dumps(dict(utility_workbooks_preserved_noindex=len(excluded), category_guides_strengthened=len(EDITORIAL))))
