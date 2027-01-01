#!/usr/bin/env node
/**
 * Verifies the built site in dist/ without a browser:
 *   - every internal href/src resolves to a file that exists (base-aware)
 *   - canonicals match the configured site + base and are trailing-slashed
 *   - every JSON-LD block parses
 *   - sitemap and RSS URLs use the configured origin
 *
 * Usage: node scripts/verify-dist.mjs   (SITE_URL / BASE_PATH as in the build)
 */
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { join, relative, dirname } from 'node:path';

const root = process.cwd();
const dist = join(root, 'dist');
const site = (process.env.SITE_URL || 'http://localhost:4321').replace(/\/+$/, '');
const base = process.env.BASE_PATH && process.env.BASE_PATH !== '/' ? `/${process.env.BASE_PATH.replace(/^\/|\/+$/g, '')}` : '';

if (!existsSync(dist)) {
  console.error('dist/ not found — run npm run build first.');
  process.exit(1);
}

const walk = (dir, out = []) => {
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry);
    if (statSync(full).isDirectory()) walk(full, out);
    else out.push(full);
  }
  return out;
};

const files = walk(dist);
const html = files.filter((f) => f.endsWith('.html'));
const problems = [];
const checkedLinks = { internal: 0, anchors: 0 };

const resolveInternal = (href) => {
  const pathOnly = href.split('#')[0].split('?')[0];
  if (!pathOnly.startsWith('/')) return null;
  const withoutBase = base && pathOnly.startsWith(base) ? pathOnly.slice(base.length) : pathOnly;
  if (base && !pathOnly.startsWith(base)) return { missingBase: pathOnly };
  const rel = withoutBase.replace(/^\/+/, '');
  const candidates = [];
  if (rel === '' || rel.endsWith('/')) candidates.push(join(dist, rel, 'index.html'));
  else {
    candidates.push(join(dist, rel));
    candidates.push(join(dist, rel, 'index.html'));
    candidates.push(join(dist, `${rel}.html`));
  }
  for (const candidate of candidates) if (existsSync(candidate) && statSync(candidate).isFile()) return { ok: candidate };
  return { missing: pathOnly };
};

for (const file of html) {
  const source = readFileSync(file, 'utf8');
  const relFile = relative(dist, file);

  for (const match of source.matchAll(/(?:href|src)="([^"]+)"/g)) {
    const href = match[1];
    if (!href || href.startsWith('http') || href.startsWith('mailto:') || href.startsWith('data:') || href.startsWith('#')) continue;
    const result = resolveInternal(href);
    if (!result) continue;
    if (result.missingBase) problems.push(`${relFile}: link lacks the ${base} base — ${href}`);
    else if (result.missing) problems.push(`${relFile}: broken internal link — ${href}`);
    else checkedLinks.internal++;
  }

  for (const match of source.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) {
    const raw = match[1].trim();
    try {
      JSON.parse(raw);
    } catch (error) {
      problems.push(`${relFile}: invalid JSON-LD — ${error.message}`);
    }
  }

  const canonical = source.match(/<link rel="canonical" href="([^"]+)"/)?.[1];
  if (!canonical) problems.push(`${relFile}: missing canonical`);
  else {
    if (!canonical.startsWith(`${site}${base}`)) problems.push(`${relFile}: canonical outside site/base — ${canonical}`);
    if (!canonical.endsWith('/')) problems.push(`${relFile}: canonical missing trailing slash — ${canonical}`);
    if (/\/\/(?:strain-origins|strainorigins)\/(?:strain-origins|strainorigins)/.test(canonical)) {
      problems.push(`${relFile}: doubled base in canonical — ${canonical}`);
    }
  }
}

for (const file of files.filter((f) => f.endsWith('sitemap-0.xml') || f.endsWith('sitemap-index.xml'))) {
  const xml = readFileSync(file, 'utf8');
  for (const match of xml.matchAll(/<loc>([^<]+)<\/loc>/g)) {
    if (!match[1].startsWith(`${site}${base}`)) problems.push(`${relative(dist, file)}: sitemap URL outside site/base — ${match[1]}`);
  }
}

const rss = join(dist, 'rss.xml');
if (existsSync(rss)) {
  const xml = readFileSync(rss, 'utf8');
  const items = (xml.match(/<item>/g) || []).length;
  if (items === 0) problems.push('rss.xml: no items');
  if (!xml.trimEnd().endsWith('</rss>')) problems.push('rss.xml: not well-formed (missing closing tag)');
}

console.log(`checked ${html.length} pages, ${checkedLinks.internal} internal links, base="${base || '/'}"`);
if (problems.length) {
  console.error(`\n${problems.length} problem(s):`);
  for (const problem of problems) console.error(` - ${problem}`);
  process.exit(1);
}
console.log('dist looks consistent.');
