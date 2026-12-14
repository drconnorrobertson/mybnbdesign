"""Render researched STR provider comparisons and rebuild their discovery.
Provider facts are centralized in content/str_design_companies.py.
"""
from pathlib import Path
from itertools import combinations
from html import escape as h
import json,re,sys,xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from content.str_design_companies import COMPANIES,MYBNB,RECENT_PROVIDERS
BASE='https://www.mybnbdesign.com';DATE='2026-10-13';ROUTES=[];MANIFEST=[]
PAIR_EDITORIAL_REVISIONS={'/compare/companies/awning-vs-furnish4stay/': 'awning-furnish4stay.fragment', '/compare/companies/awning-vs-str-design-lab/': 'awning-str-design-lab.fragment', '/compare/companies/awning-vs-tnt-staging/': 'awning-tnt-staging.fragment'}
ALT_EXISTING={'str-cribs':'strcribs-alternative','showplace':'showplace-alternative','somerled-designs':'somerled-alternative','bee-setups':'bee-setups-alternative','vacay-rental-design':'vacay-rental-design-alternative'}
def alt(c):return '/alternatives/'+ALT_EXISTING.get(c['slug'],c['slug']+'-alternative')+'/'
def route(a,b):
 if a['slug']=='mybnbdesign' and b['slug'] in ('hostgpo','minoan','fulhaus'):return '/compare/mybnbdesign-vs-'+b['slug']+'.html'
 return '/compare/companies/'+a['slug']+'-vs-'+b['slug']+'/'
def link(u,t):return '<a href="'+h(u,quote=True)+'">'+h(t)+'</a>'
def page(title,desc,url,body,crumbs):
 schema=[{'@context':'https://schema.org','@type':'WebPage','name':title,'description':desc,'url':BASE+url,'dateModified':DATE,'publisher':{'@type':'Organization','name':'MyBnBDesign','url':BASE+'/'}},{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':BASE+u} for i,(n,u) in enumerate(crumbs)]}]
 return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+h(title)+'</title><meta name="description" content="'+h(desc,quote=True)+'"><link rel="canonical" href="'+BASE+url+'"><meta property="og:title" content="'+h(title,quote=True)+'"><meta property="og:description" content="'+h(desc,quote=True)+'"><meta property="og:url" content="'+BASE+url+'"><meta property="og:type" content="website"><meta name="twitter:card" content="summary"><link rel="stylesheet" href="/assets/str-company-library.css"><script type="application/ld+json">'+json.dumps(schema)+'</script><script defer src="/assets/str-company-library.js"></script></head><body><header>'+link('/','MyBnBDesign')+'<nav aria-label="Main">'+link('/services.html','Services')+' · '+link('/compare/companies/','Company comparisons')+' · '+link('/alternatives/str-design-companies/','STR designers')+'</nav></header><main><nav aria-label="Breadcrumb">'+' / '.join(link(u,n) for n,u in crumbs[:-1])+'</nav>'+body+'</main><footer>Published by MyBnBDesign, a service provider in this category. Facts summarize provider-authored pages; each provider source below identifies its review date. This is a commercial directory published by a competing service provider. Confirm current offers directly. '+link('/contact.html','Contact us')+'.</footer></body></html>\n'
def write(url,text,kind,keyword,priority='candidate',evidence='Provider verified; individual query demand unmeasured'):
 f=ROOT/url.lstrip('/')
 if url.endswith('/'):f=f/'index.html'
 f.parent.mkdir(parents=True,exist_ok=True);f.write_text(text);ROUTES.append(url)
 MANIFEST.append(dict(route=url,type=kind,primary_keyword=keyword,priority=priority,evidence=evidence,search_volume='unavailable',keyword_difficulty='unavailable',current_rank='unavailable'))
def source(c):return link(c['source'],c['name']+' official service information')+' (reviewed '+h(c['checked'])+')'
def facts(c):
 return '<dl>'+''.join('<dt>'+label+'</dt><dd>'+h(c[key])+'</dd>' for key,label in [('kind','Service model'),('design','Design deliverables'),('execution','Execution'),('coverage','Location and eligibility'),('pricing','Cost and proposal')])+'</dl><p>'+source(c)+'</p>'
def worksheet(a,b):
 out='<section class="worksheet" aria-labelledby="worksheet-title"><h2 id="worksheet-title">Compare the complete proposals</h2><p>Enter quoted amounts in the same currency. Include tax in an appropriate field if it applies. Blank fields count as zero; totals cover only the entered costs. An unquoted item is an open question, not evidence that a provider is cheaper. Entries remain only until this page is reloaded.</p><div class="quote-grid">'
 for key,c in [('a',a),('b',b)]:
  out+='<fieldset><legend>'+h(c['name'])+'</legend>'
  for field,label in [('design','Design and service fee'),('goods','Furniture and essentials'),('delivery','Shipping, receiving and storage'),('install','Installation, travel and other costs')]:
   ident=key+'-'+field;out+='<label for="'+ident+'">'+label+'</label><input id="'+ident+'" data-quote="'+key+'" type="number" min="0" step="0.01" inputmode="decimal" placeholder="0">'
  out+='<p><strong>Entered total: <output id="total-'+key+'">0.00</output></strong></p><label for="notes-'+key+'">Proposal link, exclusions and unresolved items</label><textarea id="notes-'+key+'" rows="3"></textarea></fieldset>'
 return out+'</div><p id="cost-result" role="status" aria-live="polite">Enter complete quoted costs to compare.</p><button type="button" id="print-comparison">Print comparison and notes</button></section>'
PROVIDERS=[MYBNB]+COMPANIES;PAIRS=list(combinations(PROVIDERS,2))
INCREMENTAL = '--missing-pairs' in sys.argv
RECENT_SLUGS = {provider[0] for provider in RECENT_PROVIDERS}

def existing_pair(a,b):
 for url in (route(a,b),route(b,a)):
  file = ROOT / url.lstrip('/')
  if (file / 'index.html' if url.endswith('/') else file).is_file():
   return url
 return None

def pair_url(a,b):
 if INCREMENTAL:
  return existing_pair(a,b) or route(a,b)
 return route(a,b)

if INCREMENTAL:
 DATE='2026-11-28'

for a,b in PAIRS:
 if INCREMENTAL and (not {a['slug'],b['slug']} & RECENT_SLUGS or existing_pair(a,b)):
  continue
 url=route(a,b);name=a['name']+' vs '+b['name'];title=name+' | STR design comparison'
 description='Compare '+a['name']+' and '+b['name']+': published STR services, execution, coverage, costs and questions for your proposals.'
 rows=''.join('<tr><th scope="row">'+lab+'</th><td>'+h(a[key])+'</td><td>'+h(b[key])+'</td></tr>' for key,lab in [('kind','Service model'),('design','Design'),('execution','Procurement and setup'),('coverage','Coverage to confirm'),('pricing','Cost information')])
 distinction='Compare the exact contracted package rather than choosing from the company name. The published service models are '+a['kind'].lower()+' and '+b['kind'].lower()+'.'
 if a['slug'] in ('hostgpo','minoan','fulhaus') or b['slug'] in ('hostgpo','minoan','fulhaus'):
  distinction+=' A purchasing platform or partner program can be used alongside an independent designer; it is not automatically a replacement for a design-and-installation contract.'
 body='<p class="label">STR design companies · Source review dates below</p><h1>'+h(name)+'</h1><p>Choosing between '+h(a['name'])+' and '+h(b['name'])+' for an Airbnb or vacation rental? '+h(distinction)+'</p><p>This comparison is published by MyBnBDesign. It reports advertised services, not independently tested performance or a universal winner.</p><h2>Published services at a glance</h2><div class="table-wrap" role="region" aria-label="Company comparison" tabindex="0"><table><caption>'+h(name)+' service scope</caption><thead><tr><th scope="col">Question</th><th scope="col">'+h(a['name'])+'</th><th scope="col">'+h(b['name'])+'</th></tr></thead><tbody>'+rows+'</tbody></table></div><p>Sources: '+source(a)+' · '+source(b)+'. Starting fees are snapshots of the cited offers, not complete furnishing budgets. An unspecified item is unconfirmed, not unavailable.</p>'
 body+='<h2>Resolve the questions that change this comparison</h2><h3>Ask '+h(a['name'])+'</h3><p>'+h(a['question'])+'</p><h3>Ask '+h(b['name'])+'</h3><p>'+h(b['question'])+'</p><p>Send the same property brief to both: address, floor plan, room list, intended guest capacity, existing furniture to retain and your desired completion window. Ask each team to identify what they need from your local contact before quoting. This makes differences in service scope visible before a design fee is compared with a complete installation budget.</p>'
 body+='<h2>What these two service scopes mean for your project</h2>'
 for c in (a,b):
  body+='<h3>Build the '+h(c['name'])+' brief</h3><p>'+h(c['design'])+' Translate that advertised offering into a written deliverable: which rooms are covered, what drawings or selections will arrive, how revisions are approved, and which decisions need verified site measurements.</p><p>'+h(c['execution'])+' Before paying a deposit, put ordering, inspection, damaged-goods claims, assembly, installation and packaging removal on a responsibility sheet. A task that is not explicitly assigned should remain an open proposal question.</p><p>'+h(c['coverage'])+' Send the address and delivery route before assuming an advertised service can be performed at your property. '+h(c['pricing'])+'</p>'
 if not INCREMENTAL:
  body+='<h2>Use a realistic property scenario</h2><p>Illustrative example: an owner is furnishing a three-bedroom rental remotely while retaining the dining table. One proposal may be a remote plan and another may include local setup. The owner sends both teams the same retained-item dimensions, room photos, access measurements and inventory of linens and kitchen essentials. A complete comparison then adds receiving, assembly and a local completion check to any offer that leaves those tasks with the owner. This example describes a method; it is not a claim about either provider’s quoted costs or delivery speed.</p><p>For '+h(a['name'])+', begin with this unresolved question: '+h(a['question'])+' For '+h(b['name'])+', resolve: '+h(b['question'])+' Record answers in the worksheet rather than interpreting silence as an exclusion or an included service.</p>'
 pricing_links=[]
 for provider in (a,b):
  pricing_url='/compare/'+provider['slug']+'-pricing/'
  if (ROOT / pricing_url.lstrip('/') / 'index.html').is_file():
   pricing_links.append(link(pricing_url,provider['name']+' pricing and quote scope'))
 if pricing_links:
  body+='<p>'+' · '.join(pricing_links)+'</p>'
 body+=worksheet(a,b)
 if not INCREMENTAL:
  body+='<h2>Keep the financial and operating handoff usable</h2><p>A furnishing budget should separate service fees from products, freight, installation, trade work and household stock. Retain itemized invoices, approvals, refunds and installed inventory. Do not treat a bundled design fee as evidence that every purchase receives the same tax treatment. The owner’s tax preparer makes that determination from the records and applicable rules.</p><p>For the broader tax planning discussion, visit '+link('https://www.aetaxadvisors.com/','AE Tax Advisors')+'. For property-component records and study preparation, use '+link('https://www.stratumcostsegregation.com/str-cost-segregation-resources/','Stratum’s STR cost segregation resources')+'. These are related business resources; MyBnBDesign publishes this directory and recommends them. Confirm separate scopes and fees directly. A design project does not establish eligibility for a particular deduction.</p><p>Use the '+link('/design-roadmap/','complete STR design roadmap')+' to carry the shortlist into a guest brief, measured layout, purchasing plan, installation and post-launch review. The roadmap’s output is a property plan and documented decisions, not a promised revenue increase.</p>'

 body+='<h2>Decide from the written deliverables</h2><ol><li>Confirm property eligibility and whether the proposal is remote design, furnishing procurement or on-site delivery and setup.</li><li>Check the design handoff: scaled layouts, item specifications, revisions and approval steps. A shopping list and installed room are different deliverables.</li><li>Assign ordering, receiving, damage claims, substitutions, assembly and cleanup to a named person. Record travel, storage and additional visit costs.</li><li>Get a dated completion plan and a final punch-list process. Treat advertised timelines as estimates until the property scope and inventory are confirmed.</li></ol><p>Use '+link('/resources/guides/quote-scope-comparison/','the furnishing quote scope worksheet')+' for the shared brief and '+link('/compare/full-service-vs-design-only/','the full-service versus design-only guide')+' to clarify how much execution you want to manage.</p>'
 related=[(x,y) for x,y in PAIRS if (x==a or y==a or x==b or y==b) and (x,y)!=(a,b)][:4]
 body+='<h2>Related company comparisons</h2><ul>'+''.join('<li>'+link(pair_url(x,y),x['name']+' vs '+y['name'])+'</li>' for x,y in related)+'</ul><p>'+link(alt(a),'Alternatives to '+a['name'])+' · '+link(alt(b),'Alternatives to '+b['name'])+'</p>' if a!=MYBNB else '<h2>Continue your shortlist</h2><p>'+link(alt(b),b['name']+' alternatives and service questions')+' · '+link('/compare/companies/','All STR company comparisons')+'</p>'
 body+='<h2>Include MyBnBDesign in your shortlist</h2><p>Review '+link('/services.html','our published service scope')+' and '+link('/portfolio.html','portfolio')+', then request an itemized proposal for the same property brief. Ask us the same coverage, cost and execution questions. Provider outcome claims and testimonials do not establish what your property will earn.</p><p><a class="cta" href="/book/">Discuss your STR design project</a></p>'
 previous_date=DATE
 if url in PAIR_EDITORIAL_REVISIONS:
  DATE='2026-12-14'
  editorial=(ROOT/'content'/PAIR_EDITORIAL_REVISIONS[url]).read_text()
  body=body.replace('<section class="worksheet"',editorial+'<section class="worksheet"',1)
 if url == '/compare/companies/acm-interiors-vs-awning/':
  DATE='2026-12-13'
  editorial=(ROOT/'content/acm-awning-installation-test.fragment').read_text()
  body=body.replace('<section class="worksheet"',editorial+'<section class="worksheet"',1)
 if url == '/compare/companies/furnishr-vs-furnish4stay/':
  DATE='2026-12-13'
  body=body.replace('STR design companies · Source review dates below','STR design companies · Updated December 13, 2026 · Source review dates below',1)
  editorial=(ROOT/'content/furnishr-furnish4stay-two-unit-install.fragment').read_text()
  body=body.replace('<section class="worksheet"',editorial+'<section class="worksheet"',1)
 primary=a==MYBNB or {a['slug'],b['slug']}=={'showplace','somerled-designs'}
 evidence='Provider service scopes verified; pair-specific demand unmeasured' if INCREMENTAL else 'Direct brand comparison; commercial intent inferred; demand unmeasured'
 if {a['slug'],b['slug']}=={'showplace','somerled-designs'}:evidence='Provider-published comparison observed in public search; volume and ranking unmeasured'
 write(url,page(title,description,url,body,[('Home','/'),('Company comparisons','/compare/companies/'),(name,url)]),'company comparison',name.lower(), 'first wave' if primary else 'candidate',evidence)
 DATE=previous_date
for c in COMPANIES:
 if INCREMENTAL and (c['slug'] not in RECENT_SLUGS or (ROOT / alt(c).lstrip('/') / 'index.html').is_file()):
  continue
 url=alt(c);name=c['name']+' alternatives for STR design'
 # Deliberately shortlist a few distinct service models, rather than repeating all providers.
 recommendations=[MYBNB]+[x for x in COMPANIES if x!=c and x['slug'] in ('showplace','somerled-designs','str-cribs','amenistays')][:3]
 body='<p class="label">Researched provider directory</p><h1>'+h(name)+'</h1><p>Build an alternative shortlist around the work you want to hand off. '+h(c['name'])+' describes its offering as a '+h(c['kind'].lower())+'. Review its published deliverables before comparing it with a remote plan, procurement program or complete installation engagement.</p><h2>What '+h(c['name'])+' publishes</h2>'+facts(c)+'<h2>The question to clarify first</h2><p>'+h(c['question'])+'</p><p>Give each candidate the same room inventory, measurements, retained items and desired launch window. A provider may be appropriate for one service tier and a poor match for another, so obtain the exact package and location eligibility before making a decision.</p><h2>Alternatives to include in your shortlist</h2><div class="cards">'+''.join('<article><h3>'+h(x['name'])+'</h3><p>'+h(x['kind'])+'. '+h(x['design'])+'</p><p>'+link(route(MYBNB,c) if x==MYBNB else pair_url(*next((a,b) for a,b in PAIRS if {a['slug'],b['slug']}=={c['slug'],x['slug']})),x['name']+' vs '+c['name'])+'</p></article>' for x in recommendations)+'</div><h2>Compare a complete proposal</h2><ul><li>Separate design fees, furnishing purchases, freight, receiving, installation and travel.</li><li>Ask who approves substitutions and what happens when an item is damaged or delayed.</li><li>Clarify how design revisions, site visits, photo staging and handoff are billed.</li><li>Confirm whether the offered scope includes your property type and market.</li></ul><p>Published starting fees are useful for an initial conversation but are not a complete property budget. Compare written deliverables rather than expecting all providers to price the same scope. Use '+link('/resources/guides/quote-scope-comparison/','the quote scope worksheet')+' to keep responsibilities and exclusions visible.</p><h2>Explore all comparisons involving '+h(c['name'])+'</h2><ul>'+''.join('<li>'+link(pair_url(a,b),a['name']+' vs '+b['name'])+'</li>' for a,b in PAIRS if c in (a,b))+'</ul><h2>How we selected these alternatives</h2><p>The listed services have public STR or furnishing offerings reviewed for this directory. This is a service-scope shortlist, not a rating, independent review or assertion that one company is best. MyBnBDesign publishes the directory and is included as a candidate. Provider offers and coverage can change; confirm current terms directly.</p><p>'+link('/alternatives/str-design-companies/','Browse researched STR design companies')+' · '+link('/book/','Request a MyBnBDesign proposal')+'</p>'
 pricing_url='/compare/'+c['slug']+'-pricing/'
 if (ROOT / pricing_url.lstrip('/') / 'index.html').is_file():
  body+='<p>'+link(pricing_url,c['name']+' pricing and quote scope')+'</p>'
 write(url,page(name+' | MyBnBDesign','Compare '+c['name']+' alternatives using official service information, execution responsibilities and proposal questions for rental owners.',url,body,[('Home','/'),('STR design companies','/alternatives/str-design-companies/'),(c['name']+' alternatives',url)]),'alternatives',c['name'].lower()+' alternatives','first wave')
if INCREMENTAL:
 if ROUTES:
  ns='http://www.sitemaps.org/schemas/sitemap/0.9'
  E.register_namespace('',ns)
  sitemap=ROOT/'sitemap.xml'
  tree=E.parse(sitemap)
  known={row.findtext('{'+ns+'}loc') for row in tree.getroot()}
  for url in ROUTES:
   if BASE+url not in known:
    row=E.SubElement(tree.getroot(),'{'+ns+'}url')
    E.SubElement(row,'{'+ns+'}loc').text=BASE+url
    E.SubElement(row,'{'+ns+'}lastmod').text='2026-12-13' if url == '/compare/companies/furnishr-vs-furnish4stay/' else DATE
  E.indent(tree)
  tree.write(sitemap,encoding='utf-8',xml_declaration=True)
  manifest=ROOT/'content/str_company_manifest.json'
  entries={entry['route']:entry for entry in json.loads(manifest.read_text())}
  entries.update({entry['route']:entry for entry in MANIFEST})
  manifest.write_text(json.dumps(list(entries.values()),indent=2)+'\n')
  hub=ROOT/'compare/companies/index.html'
  page_html=hub.read_text()
  pair_names={route(a,b):a['name']+' vs '+b['name'] for a,b in PAIRS}
  cards=''.join('<article data-comparison><h3>'+link(entry['route'],pair_names[entry['route']])+'</h3></article>' for entry in MANIFEST if entry['type']=='company comparison')
  page_html=page_html.replace('id="comparison-results" class="cards">','id="comparison-results" class="cards">'+cards,1)
  count=page_html.count(' data-comparison>')
  page_html=re.sub(r'(id="search-count"[^>]*>)\d[\d,]* comparisons',lambda match:match[1]+f'{count:,} comparisons',page_html,count=1)
  page_html=re.sub(r'Compare [\d,]+ pairs involving MyBnBDesign and \d+ researched providers',f'Compare {count:,} pairs involving MyBnBDesign and {len(COMPANIES)} researched providers',page_html,count=1)
  hub.write_text(page_html)
 print('Added',len(ROUTES),'missing competitor comparisons')
 sys.exit(0)

# Directory and intent hubs provide clean discovery and keep platforms distinguished.
company_cards=''.join('<article data-company><h2>'+link(alt(c),c['name'])+'</h2><p>'+h(c['kind'])+'</p><p>'+h(c['design'])+'</p><p>'+link(route(MYBNB,c),'Compare with MyBnBDesign')+' · '+source(c)+'</p></article>' for c in COMPANIES)
url='/alternatives/str-design-companies/'
body='<p class="label">Research-backed service directory</p><h1>STR design companies and furnishing services</h1><p>Explore 57 design, furnishing and adjacent procurement offerings. This is a researched shortlist, not an exhaustive census of every STR business. Use the service model and written scope to shortlist companies for your property. Inclusion is based on official published services, not paid placement or a performance ranking.</p><section aria-labelledby="hire-str-designer"><h2 id="hire-str-designer">What to ask an STR designer before you hire</h2><p>Send each provider the same floor plan, room photos, guest capacity, budget and target opening date. Ask for a proposal that spells out who measures the rooms, orders replacements, receives shipments, installs furniture and signs off on the finished property. If you already have an installer, ask for a design and sourcing scope you can hand over to that team.</p><p>See <a href="/services.html">MyBnBDesign’s short-term rental design and furnishing services</a> for an example of how a project can be scoped before you compare quotes.</p></section><label for="company-search">Find a company or service model</label><input id="company-search" type="search" placeholder="Try Showplace, virtual or turnkey"><p id="company-count" role="status" aria-live="polite">57 providers</p><div id="company-results" class="cards">'+company_cards+'</div><p id="no-companies" hidden>No providers match. Try another company name or service term.</p><h2>Start with the scope you need</h2><p>'+link('/compare/companies/virtual-design/','Virtual design candidates')+' · '+link('/compare/companies/turnkey-design/','Turnkey design candidates')+' · '+link('/compare/companies/','Company comparison library')+'</p><p>HostGPO is a purchasing membership with a partner design program. Minoan is a procurement platform serving designers. Both may support a furnishing project alongside a contracted design team.</p>'
write(url,page('STR design companies: 57 researched providers | MyBnBDesign','Find short-term-rental design companies, turnkey furnishing services and virtual designers. Compare official services and request matching proposals.',url,body,[('Home','/'),('STR design companies',url)]),'directory','str design companies','first wave','Broad category and provider comparison results observed; demand unmeasured')
for key,title,slugs,intro in [
 ('virtual-design','Virtual STR design companies',['somerled-designs','str-refresh','magic-interiors','becky-jones','the-nested-company','amenistays','michael-interieurs','erica-ooh-designs','on-design-interiors'],'These providers publish remote design or owner-implemented plans. Confirm exactly what is delivered and who handles local measurements, buying, receiving and installation.'),
 ('turnkey-design','Turnkey STR design and furnishing companies',['showplace','somerled-designs','str-refresh','magic-interiors','belo-home-styling','bee-setups','becky-jones','the-nested-company','vacay-rental-design','sol-vibe-design','amenistays','michael-interieurs','erica-ooh-designs','turnkey-bnb-design','j-squared-home-designs','furnishr','acm-interiors'],'These providers describe installation, setup or managed furnishing options. Turnkey is a scope label: confirm the room inventory, coverage, subcontractors and exclusions in the actual proposal.')]:
 url='/compare/companies/'+key+'/';candidates=[c for c in COMPANIES if c['slug'] in slugs]
 body='<p class="label">Shortlist by scope</p><h1>'+h(title)+'</h1><p>'+h(intro)+'</p><div class="cards">'+''.join('<article><h2>'+link(alt(c),c['name'])+'</h2><p>'+h(c['design'] if key=='virtual-design' else c['execution'])+'</p><p>'+source(c)+' · '+link(route(MYBNB,c),'Compare with MyBnBDesign')+'</p></article>' for c in candidates)+'</div><h2>Request matching proposals</h2><p>Send a common floor plan and inventory to each candidate. Separate service fees, furnishings, delivery, receiving, installation and travel. Record who owns final measurements, substitution approvals and the punch list.</p><p>'+link('/compare/full-service-vs-design-only/','Compare plan-only and managed execution')+' · '+link('/alternatives/str-design-companies/','All researched providers')+'</p>'
 write(url,page(title+' | MyBnBDesign',intro,url,body,[('Home','/'),('Company comparisons','/compare/companies/'),(title,url)]),'service shortlist',title.lower(),'first wave')
url='/compare/companies/'
body='<p class="label">STR provider decision library</p><h1>Compare STR design companies</h1><p>Compare 1,653 pairs involving MyBnBDesign and 57 researched providers. Each comparison cites official service information and includes property-specific questions and a worksheet for the actual proposals. Search demand has not been measured for every pair; this library helps you evaluate a shortlist.</p><p>'+link('/alternatives/str-design-companies/','Browse all researched companies')+' · '+link('/compare/companies/virtual-design/','Virtual design')+' · '+link('/compare/companies/turnkey-design/','Turnkey design')+'</p><h2>Compare MyBnBDesign with your shortlisted provider</h2><div class="cards">'+''.join('<article><h3>'+link(route(MYBNB,c),'MyBnBDesign vs '+c['name'])+'</h3><p>'+h(c['kind'])+'</p></article>' for c in COMPANIES)+'</div><h2>Search all company comparisons</h2><label for="comparison-search">Company names</label><input id="comparison-search" type="search" placeholder="Try Showplace Somerled"><p id="search-count" role="status" aria-live="polite">1,653 comparisons</p><div id="comparison-results" class="cards">'+''.join('<article data-comparison><h3>'+link(route(a,b),a['name']+' vs '+b['name'])+'</h3><p>'+h(a['kind'])+' / '+h(b['kind'])+'</p></article>' for a,b in PAIRS)+'</div><p id="no-comparisons" hidden>No comparisons match. Try one company name.</p>'
write(url,page('STR design company comparisons | MyBnBDesign','Compare MyBnBDesign, Showplace, STR Cribs, Somerled, Bee Setups and other rental design services using cited scope, costs and execution details.',url,body,[('Home','/'),('Company comparisons',url)]),'comparison hub','str design company comparisons','first wave')
# Stable insertion blocks keep regeneration deterministic and preserve unrelated content.
for path in ['compare/index.html','alternatives/index.html']:
 f=ROOT/path;s=f.read_text();start='<!-- STR_COMPANY_LIBRARY:start -->';end='<!-- STR_COMPANY_LIBRARY:end -->'
 block=start+'<section><h2>'+link('/alternatives/str-design-companies/','Research real STR design companies')+'</h2><p>Browse 57 researched provider offerings, including Showplace, STR Cribs, Somerled Designs, Bee Setups, Magic Interiors and specialist studios. Compare complete service scopes and ask for current proposals.</p><p>'+link('/compare/companies/','Explore company comparisons')+' · '+link('/compare/companies/virtual-design/','Virtual design providers')+' · '+link('/compare/companies/turnkey-design/','Turnkey furnishing providers')+'</p></section>'+end
 if start in s:s=s[:s.index(start)]+block+s[s.index(end)+len(end):]
 else:s=s.replace('</main>',block+'</main>')
 f.write_text(s)
ns='http://www.sitemaps.org/schemas/sitemap/0.9';E.register_namespace('',ns);tree=E.parse(ROOT/'sitemap.xml');root=tree.getroot();known={r.find('{'+ns+'}loc').text:r for r in root}
for url in ROUTES+['/compare/','/alternatives/']:
 full=BASE+url;row=known.get(full)
 if row is None:row=E.SubElement(root,'{'+ns+'}url');E.SubElement(row,'{'+ns+'}loc').text=full
 mod=row.find('{'+ns+'}lastmod')
 if mod is None:mod=E.SubElement(row,'{'+ns+'}lastmod')
 mod.text=DATE
E.indent(tree);tree.write(ROOT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
(ROOT/'content/str_company_manifest.json').write_text(json.dumps(MANIFEST,indent=2)+'\n')
print('Rendered',len(PAIRS),'company comparisons,',len(COMPANIES),'alternatives pages, and 4 directories/hubs:',len(ROUTES),'routes')
