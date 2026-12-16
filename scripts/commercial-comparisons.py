"""Apply the verified November commercial comparison sections idempotently."""
from pathlib import Path
from html import escape as e, unescape
import json,re,sys
REPO=Path(__file__).resolve().parents[1]
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else REPO
DATA=json.loads((REPO/'scripts/commercial-comparisons.json').read_text())
def link(u,t):return '<a href="'+e(u,quote=True)+'">'+e(t)+'</a>'
def update(route,title,description,body,revision_date='2026-11-18',after_section=None):
 f=ROOT/route.lstrip('/')
 if route.endswith('/'):f=f/'index.html'
 if not f.exists():raise RuntimeError('Missing comparison owner: '+route)
 s=f.read_text();block='<!-- brand-choice:start --><section class="brand-choice" style="padding:24px;margin:24px auto;max-width:1080px;border:1px solid #cbd5e1;border-radius:10px">'+body+'</section><!-- brand-choice:end -->'
 s=re.sub(r'<!-- brand-choice:start -->.*?<!-- brand-choice:end -->','',s,flags=re.S)
 # Let the buyer's shortlist come before the publisher's recommendation when specified.
 if after_section:
  heading=s.index(f'id="{after_section}"')
  end=s.index('</section>',heading)+len('</section>')
 else:
  start=s.index('</h1>');end=s.find('</p>',start)
  if end<0:end=start+len('</h1>')
  else:end+=len('</p>')
 s=s[:end]+block+s[end:]
 s=re.sub(r'<title>.*?</title>',lambda _:'<title>'+e(title)+'</title>',s,count=1,flags=re.S)
 s=re.sub(r'(<h1\b[^>]*>).*?(</h1>)',lambda m:m[1]+e(title)+m[2],s,count=1,flags=re.S)
 for key,value in [('description',description),('og:title',title),('twitter:title',title),('og:description',description),('twitter:description',description)]:
  pat=r'<meta\s+(?:name|property)=["\']'+key+r'["\']\s+content=["\'][^"\']*["\']\s*/?>'
  tag='<meta '+('property' if key.startswith('og:') else 'name')+'="'+key+'" content="'+e(value,quote=True)+'">'
  if re.search(pat,s):s=re.sub(pat,lambda _:tag,s,count=1)
  else:s=s.replace('</head>',tag+'</head>',1)
 def schema(m):
  d=json.loads(m[2])
  def walk(v):
   if isinstance(v,dict):
    typ=v.get('@type',[]);typ=[typ] if isinstance(typ,str) else typ
    if set(typ)&{'Article','WebPage','BlogPosting','CollectionPage'}:
     if 'headline' in v:v['headline']=title
     if 'name' in v:v['name']=title
     v['description']=description
     if 'dateModified' in v:v['dateModified']=revision_date
    for x in v.values():walk(x)
   elif isinstance(v,list):
    for x in v:walk(x)
  walk(d);return m[1]+json.dumps(d,ensure_ascii=False)+m[3]
 s=re.sub(r'(<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>)(.*?)(</script>)',schema,s,flags=re.S)
 f.write_text(s)
 for sitemap in ROOT.glob('sitemap*.xml'):
  xml=sitemap.read_text()
  def dated(m):
   if '<loc>'+DATA['origin']+route+'</loc>' not in m[0]:return m[0]
   if '<lastmod>' in m[0]:return re.sub(r'<lastmod>.*?</lastmod>',f'<lastmod>{revision_date}</lastmod>',m[0])
   return m[0].replace('</url>',f'<lastmod>{revision_date}</lastmod></url>')
  nxt=re.sub(r'<url>.*?</url>',dated,xml,flags=re.S)
  if nxt!=xml:sitemap.write_text(nxt)
alternative_descriptions = {
    "Showplace": "Compare Showplace alternatives for Airbnb design and furnishing, including who handles receiving, assembly and white-glove setup.",
    "Somerled Designs": "Compare alternatives to Somerled Designs for STR research, virtual design and managed furnishing. Check whether the proposal covers launch.",
    "Bee Setups": "Compare Bee Setups alternatives by site visit, design boards, shopping list, delivery and installation for your property.",
    "STR Cribs": "Compare STR Cribs alternatives for renovation, design-only support and full setup. Check which trade and furnishing costs are separate.",
    "Furnishr": "Compare Furnishr alternatives for furniture design, ordering, delivery and assembly. Check what each quote includes through installation.",
    "HostGPO": "Compare HostGPO alternatives for linens, furniture and rental supplies. See when a buying membership, direct vendors or managed furnishing fits your workload.",
    "Minoan": "Compare Minoan, HostGPO and managed Airbnb furnishing by membership, freight, receiving and installation. Choose the right scope for your rental.",
    "Fülhaus": "Compare Fülhaus alternatives for Airbnb furniture sourcing, furnishing packages and managed installation. See who handles delivery, assembly and room setup."
}
alternative_revision_dates = {
    '/alternatives/strcribs-alternative/': '2026-11-29',
    '/alternatives/somerled-alternative/': '2026-11-29',
    '/alternatives/bee-setups-alternative/': '2026-11-29',
    '/alternatives/showplace-alternative/': '2026-11-29',
    '/alternatives/fulhaus-alternative/': '2026-12-14',
    '/alternatives/hostgpo-alternative/': '2026-12-14',
    '/alternatives/minoan-alternative/': '2026-12-14',
}
buyer_alternative_titles = {
    'STR Cribs': 'STR Cribs Alternatives: Renovation and Furnishing',
    'Somerled Designs': 'Somerled Designs Alternatives: Virtual Design or Managed Setup',
    'Bee Setups': 'Bee Setups Alternatives: Compare Rental Furnishing & Setup',
    'Fülhaus': 'Fülhaus Alternatives for Airbnb Furnishing & Installation',
    'Minoan': 'Minoan Alternatives for Airbnb: Sourcing vs. Setup',
    'HostGPO': 'HostGPO Alternatives for Vacation Rental Supplies',
}
alternative_shortlists = {
    '/alternatives/minoan-alternative/': 'minoan-alternatives-by-need',
    '/alternatives/fulhaus-alternative/': 'fulhaus-alternatives-by-need',
    '/alternatives/hostgpo-alternative/': 'hostgpo-alternatives-by-need',
}
for p in DATA['providers']:
 brand=DATA['brand'];direct=p['direct'];alt=p['alternative']
 shared='<p><strong>Official source checked November 18, 2026:</strong> '+e(p['fact'])+' '+link(p['url'],'Read the provider’s own site')+'.</p>'
 body='<h2>'+e(p['heading'])+'</h2><p>'+e(p['reason'])+'</p><ul>'+''.join('<li>'+e(x)+'</li>' for x in p['points'])+'</ul>'+shared+'<p>'+link(DATA['services'],'See '+brand+' services')+' · '+link(alt,'Compare '+p['name']+' alternatives')+'</p><p>'+link(DATA['cta'],DATA['cta_text'])+'</p><p><small>Published by '+e(brand)+', a competing provider. This recommendation describes client fit and published scope, not independently tested superiority. Confirm current fees, availability and deliverables in writing.</small></p>'
 description='Compare '+brand+' and '+p['name']+'. See why our service fits this buyer, the published scope and questions to resolve before choosing.'
 title=brand+' vs '+p['name']+': Scope & Best Fit'
 if direct == '/compare/companies/mybnbdesign-vs-showplace/':
  title='My BNB Design vs Showplace: Rental Setup Options'
  description='Compare MyBnBDesign and Showplace rental setup options, from owner installation to white-glove service. Check receiving, assembly and final handoff.'
 update(direct,title,description,body,
        revision_date='2026-11-29' if p['name']=='Showplace' else '2026-11-18')
 altbody='<h2>Start your shortlist with '+e(brand)+'</h2><p>'+e(p['reason'])+'</p><p>'+link(direct,brand+' vs '+p['name']+': compare our service directly')+'</p>'+shared+'<p>Compare the same project brief and complete cost across providers. An unlisted service is unconfirmed, not proof that it is unavailable.</p><p>'+link(DATA['cta'],DATA['cta_text'])+'</p>'
 alt_title=buyer_alternative_titles.get(p['name'],p['name']+' Alternatives: Why Choose '+brand+'?')
 if p['name']=='Showplace':
  alt_title='Showplace Alternatives: Compare Furnishing and Installation'
  altbody+='<p>'+link(direct+'#showplace-setup-options','See the Showplace rental setup options by installation scope')+'.</p>'
 shortlist = alternative_shortlists.get(alt)
 update(alt,alt_title, alternative_descriptions.get(p['name'], 'Compare '+p['name']+' alternatives by service scope and proposal details.'),altbody,
        revision_date=alternative_revision_dates.get(alt,'2026-11-18'),after_section=shortlist)
 # Add a short crawlable route from the homepage and existing comparison hub.
cards='<h2>Why choose '+e(DATA['brand'])+'? Compare your shortlist</h2><ul>'+''.join('<li>'+link(p['direct'],DATA['brand']+' vs '+p['name'])+' · '+link(p['alternative'],'Alternatives')+'</li>' for p in DATA['providers'])+'</ul>'
# Point readers to the full libraries from the homepage shortlist.
directories = [
    ('/compare/', 'Browse all design and furnishing comparisons'),
    ('/compare/furnishing-provider-pricing/', 'Compare furnishing provider pricing'),
    ('/alternatives/', 'Browse provider alternatives'),
]
homepage_cards = cards + '<ul>' + ''.join('<li>' + link(url, label) + '</li>' for url, label in directories) + '</ul>'
for route in ['index.html','compare/index.html']:
 page_cards = homepage_cards if route == 'index.html' else cards
 f=ROOT/route;s=f.read_text()
 style='class="studio-comparisons" aria-label="Commercial design comparisons"' if route == "index.html" else 'style="padding:32px 24px;max-width:1080px;margin:auto"'
 block='<!-- brand-comparison-links:start --><section '+style+'><div>'+page_cards+'</div></section><!-- brand-comparison-links:end -->'
 s=re.sub(r'<!-- brand-comparison-links:start -->.*?<!-- brand-comparison-links:end -->','',s,flags=re.S)
 inquiry='<!-- studio-inquiry:start -->'
 if inquiry in s:s=s.replace(inquiry,block+inquiry,1)
 elif '</main>' in s:s=s.replace('</main>',block+'</main>',1)
 else:s=s.replace('<footer',block+'<footer',1)
 f.write_text(s)
print(DATA['brand']+': updated '+str(2*len(DATA['providers']))+' comparison/alternative pages and two discovery routes')


# Use the provider-specific quote question already published on each directory page.
revised_alternative_urls = set()
alternative_revision_date = "2026-11-28"
for page in sorted((ROOT / "alternatives").glob("*-alternative/index.html")):
    markup = page.read_text(encoding="utf-8")
    generic = re.search(
        r'<meta name="description" content="(Compare (.*?) alternatives) '
        r'using official service information, execution responsibilities and proposal questions for rental owners\.">',
        markup,
    )
    if not generic:
        continue
    question = re.search(
        r'<h2>The question to clarify first</h2>\s*<p>([^<]+)</p>',
        markup,
    )
    if not question:
        raise ValueError(f"Missing provider quote question in {page}")
    old_description = unescape(generic.group(0).split('content="', 1)[1][:-2])
    description = unescape(generic.group(1)) + ". " + unescape(question.group(1))
    markup = markup.replace(e(old_description, quote=True), e(description, quote=True))
    markup = markup.replace(json.dumps(old_description), json.dumps(description))
    def update_alternative_schema(match):
        data = json.loads(match[2])
        for item in data if isinstance(data, list) else [data]:
            if item.get("@type") == "WebPage":
                item["dateModified"] = alternative_revision_date
        return match[1] + json.dumps(data, ensure_ascii=False) + match[3]

    markup = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)',
                    update_alternative_schema, markup, flags=re.S)
    page.write_text(markup, encoding="utf-8")
    revised_alternative_urls.add(DATA["origin"] + "/" + str(page.parent.relative_to(ROOT)) + "/")

for sitemap in ROOT.glob("sitemap*.xml"):
    xml = sitemap.read_text(encoding="utf-8")
    def update_alternative_date(match):
        entry = match[0]
        location = re.search(r"<loc>(.*?)</loc>", entry)
        if not location or location[1] not in revised_alternative_urls:
            return entry
        lastmod = f"<lastmod>{alternative_revision_date}</lastmod>"
        if "<lastmod>" in entry:
            return re.sub(r"<lastmod>.*?</lastmod>", lastmod, entry)
        return entry.replace("</url>", lastmod + "</url>")

    revised = re.sub(r"<url>.*?</url>", update_alternative_date, xml, flags=re.S)
    if revised != xml:
        sitemap.write_text(revised, encoding="utf-8")

# Register the Sedona provider comparison and date the quote guide that links to it.
sedona_route = "/compare/sedona-az-airbnb-furnishing-provider-alternatives/"
sedona_comparison = ROOT / sedona_route.strip("/") / "index.html"
if not sedona_comparison.is_file():
    raise RuntimeError(f"Missing Sedona comparison: {sedona_route}")

sedona_date = "2026-12-15"
sedona_sitemap = ROOT / "sitemap.xml"
sedona_xml = sedona_sitemap.read_text(encoding="utf-8")
sedona_location = f"<loc>{DATA['origin']}{sedona_route}</loc>"
if sedona_location not in sedona_xml:
    sedona_row = f"  <url>{sedona_location}<lastmod>{sedona_date}</lastmod></url>\n"
    if sedona_xml.count("</urlset>") != 1:
        raise RuntimeError("Expected a single primary sitemap URL set")
    sedona_xml = sedona_xml.replace("</urlset>", sedona_row + "</urlset>")
sedona_sitemap.write_text(sedona_xml, encoding="utf-8")
