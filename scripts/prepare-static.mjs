import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const repo = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const out = path.join(repo,'dist');
const extensions = new Set(['.html','.css','.js','.json','.svg','.txt','.xml','.png','.jpg','.jpeg','.webp','.avif','.gif','.ico','.woff2','.woff','.ttf','.eot','.mp3','.mp4','.webm','.vtt','.webmanifest','.pdf','.csv']);
const skip = new Set(['.git','.vercel','node_modules','dist','scripts','tests','work','app','src','lib','components','api','_gen','__pycache__','brand-link-policy.json','brand-check-policy.json','package.json','package-lock.json','tsconfig.json','vercel.json']);
fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const excludedPaths=new Set(JSON.parse(fs.readFileSync(path.join(repo,'scripts/publish-exclusions.json'),'utf8')).paths);
function copy(dir,dest) {
 for(const entry of fs.readdirSync(dir,{withFileTypes:true})) {
  if(skip.has(entry.name) || (entry.name.startsWith('.') && entry.name!=='.well-known')) continue;
  const from=path.join(dir,entry.name),to=path.join(dest,entry.name);
  if(excludedPaths.has(path.relative(repo,from).split(path.sep).join('/'))) continue;
  if(entry.isDirectory()) {fs.mkdirSync(to,{recursive:true});copy(from,to);}
  else if (path.extname(entry.name) === '.html') {
   const html = fs.readFileSync(from, 'utf8');
   const nestedMain = /(<main id="main" class="library">)\s*<main id="main" class="host-library reviewed-design">([\s\S]*?)<\/main>/;
   const normalized = html.replace(nestedMain, '$1<div class="host-library reviewed-design">$2</div>');
   const isLegacyBlogArticle = path.dirname(from) === path.join(repo, 'blog') && entry.name !== 'index.html';
   const linked = isLegacyBlogArticle ? normalized.replaceAll('href="../#blog"', 'href="/blog/"') : normalized;
   fs.writeFileSync(to, linked);
  } else if (extensions.has(path.extname(entry.name))) fs.copyFileSync(from, to);
 }
}
copy(repo,out);
if(!fs.existsSync(path.join(out,'index.html'))) throw new Error('Static publish directory is missing index.html');
console.log('Prepared static publish directory without build sources or brand policy files.');

const {execFileSync}=await import('node:child_process');
execFileSync(process.execPath,[path.join(repo,'scripts/search-intent.mjs'),'--write','--dist'],{cwd:repo,stdio:'inherit'});


const markets = path.join(out, 'markets');
const furnishingResource = /href="[^"]*\/(?:faq\/pricing\/|faq-pricing\.html|[^"]*furnishing-package\/|[^"]*landed-furnishing-cost\/|[^"]*furnishing-quotes[^"]*|[^"]*pricing\/)/i;
for (const entry of fs.readdirSync(markets)) {
 if (entry === 'index.html' || !entry.endsWith('.html')) continue;
 const file = path.join(markets, entry);
 const html = fs.readFileSync(file, 'utf8');
 const links = [];
 if (!furnishingResource.test(html)) {
  links.push('<p>Planning a furnishing budget? Use the <a href="/resources/guides/landed-furnishing-cost/">installed furnishing cost guide</a> to compare design, products, delivery and setup on the same scope.</p>');
 }
 const marketDirectory = /href="(?:https:\/\/www\.mybnbdesign\.com)?\/markets\/?"/i;
 if (!marketDirectory.test(html)) {
  links.push('<p>Comparing locations? <a href="/markets/">Browse all vacation rental design markets</a>.</p>');
 }
 const quoteRoute = '/contact.html#furnishing-quote-before-closing';
 if (!html.includes('#furnishing-quote-before-closing')) {
  links.push('<p>Have a room list and target setup date? <a href="' + quoteRoute + '">Request an itemized furnishing quote</a> for delivery, assembly and installation.</p>');
 }
 if (!links.length) continue;
 const mainEnd = html.lastIndexOf('</main>');
 const end = mainEnd < 0 ? html.indexOf('<footer') : mainEnd;
 if (end < 0) continue;
 const block = '<div class="container">' + links.join('') + '</div>\n';
 fs.writeFileSync(file, html.slice(0, end) + block + html.slice(end));
}

for(const file of excludedPaths){if(!fs.existsSync(path.join(repo,file)))throw new Error('Excluded source missing: '+file);if(fs.existsSync(path.join(out,file)))throw new Error('Test stub leaked into output: '+file);}
console.log('Publication boundary: '+excludedPaths.size+' test stubs retained in source and excluded from output.');
