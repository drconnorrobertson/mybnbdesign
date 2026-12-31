// Keep the Vercel command short while preserving the ordered publication gates.
const {execFileSync} = require('node:child_process');
const {resolve} = require('node:path');
const root = resolve(__dirname,'..');
const stages = [
  ['python3',['scripts/refresh_smart_lock_handbook.py']],
  ['python3',['scripts/refresh_reviewed_buying_guides.py']],
  ['python3',['scripts/refresh-owner-use-guides.py']],
  [process.execPath,['scripts/decision-guides.cjs']],
  ['python3',['scripts/build_str_company_library.py','--missing-pairs']],
  [process.execPath,['scripts/prepare-static.mjs']],
  ['python3',['scripts/build_design_questions.py','dist']],
  ['python3',['scripts/commercial-comparisons.py','dist']],
  ['python3',['scripts/link-provider-pricing.py','dist']],
  [process.execPath,['scripts/instrument-conversions.mjs','dist']],
  ['python3',['scripts/curate-indexing.py','dist']],
  ['python3',['scripts/test-repair-breadcrumb-schema.py']],
  ['python3',['scripts/repair_breadcrumb_schema.py','dist']],
  [process.execPath,['scripts/studio-redesign.cjs']],
  ['python3',['scripts/build-decision-worksheets.py','dist']],
  ['python3',['scripts/sync-company-comparison-directory.py','dist']],
  ['python3',['scripts/link-city-buying-guides.py','dist']],
  ['python3', ['scripts/apply-verified-sitemap-dates.py', 'dist']],
  ['python3',['scripts/auto-internal-links.py','dist','www.mybnbdesign.com']],
  [process.execPath,['scripts/check-indexability.mjs','dist']],
  ['python3',['scripts/complete-pricing-schema.py','dist']],
  [process.execPath,['scripts/check-structured-data.mjs','dist']],
  ['python3',['scripts/check-recent-editorial.py','dist']],
  [process.execPath,['scripts/test-design-roi.cjs','dist']],
  [process.execPath,['scripts/brand-check.mjs','dist']],
  [process.execPath,['scripts/optimize-media.mjs','dist']],
];
for (const [command,args] of stages) execFileSync(command,args,{cwd:root,stdio:'inherit'});
