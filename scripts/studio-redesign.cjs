const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve('dist');
const styles = [
  ['/assets/studio.css', '20261121'],
  ['/assets/premium.css', '20261129'],
  ['/assets/editorial-consistency.css', '20270101'],
];
const categories = {
  blog: 'Design journal',
  learn: 'Design lessons',
  markets: 'Market guides',
  resources: 'Planning resources',
  'field-guides': 'Field guides',
  'design-roadmap': 'Project roadmap',
  tools: 'Planning tools',
  compare: 'Comparisons',
  reviews: 'Provider reviews',
  glossary: 'Design glossary',
  faq: 'Questions & answers',
  alternatives: 'Provider alternatives',
};

const index = [];
let pages = 0;

function addStudioStyles(html) {
  for (const [href, version] of styles) {
    if (html.includes(href)) continue;
    const link = '<link rel="stylesheet" href="' + href + '?v=' + version + '">';
    // Source pages can already link the premium layer for local previews.
    const next = href === '/assets/studio.css' && html.includes('/assets/premium.css')
      ? /<link[^>]+href=["']\/assets\/premium\.css/
      : /<\/head>/i;
    html = html.replace(next, link + '$&');
  }
  return html;
}

// Older comparison pages use a plain header. Preserve their navigation and
// make the existing consultation route visible without introducing menu JS.
function normalizeComparisonHeader(html) {
  if (!html.includes('/assets/comparison-guides.css')) return html;
  return html.replace(/<header><a href="\/">MyBnBDesign<\/a><nav aria-label="Main">([\s\S]*?)<\/nav><\/header>/,
    (_, links) => '<header class="editorial-comparison-header"><a class="editorial-wordmark" href="/">MyBnB<em>Design</em></a><nav aria-label="Main">' +
      links.replace(/<\/a>\s*·\s*<a/g, '</a><a') +
      (links.includes('href="/book/"') ? '' : '<a class="editorial-booking" href="/book/">Book a design consultation</a>') + '</nav></header>');
}

function clean(text) {
  return text.replace(/<[^>]*>/g, ' ')
    .replace(/&amp;/g, '&')
    .replace(/&quot;/g, '"')
    .replace(/&#39;|&rsquo;/g, "'")
    .replace(/&[a-z]+;/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function walk(dir) {
  for (const entry of fs.readdirSync(dir, {withFileTypes: true})) {
    const file = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walk(file);
      continue;
    }
    if (!entry.name.endsWith('.html')) continue;

    const source = fs.readFileSync(file, 'utf8');
    const html = normalizeComparisonHeader(addStudioStyles(source));
    if (html !== source) fs.writeFileSync(file, html);
    pages++;

    const url = '/' + path.relative(root, file).replaceAll(path.sep, '/').replace(/index\.html$/, '');
    const title = html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/i)?.[1];
    if (!title || ['/', '/library/', '/404.html'].includes(url)) continue;

    const description = html.match(/<meta\s+name=["']description["']\s+content=["']([^"']*)/i)?.[1] || '';
    const category = categories[url.split('/')[1]] || 'Design resources';
    index.push({url, title: clean(title), description: clean(description), category});
  }
}

walk(root);
fs.writeFileSync(path.join(root, 'assets/library-index.json'), JSON.stringify(index));

const sitemap = path.join(root, 'sitemap.xml');
const xml = fs.readFileSync(sitemap, 'utf8');
const library = 'https://www.mybnbdesign.com/library/';
if (!xml.includes(library)) {
  fs.writeFileSync(sitemap, xml.replace('</urlset>', '<url><loc>' + library + '</loc></url></urlset>'));
}
console.log('Studio redesign: ' + pages + ' HTML pages; ' + index.length + ' searchable resources.');
