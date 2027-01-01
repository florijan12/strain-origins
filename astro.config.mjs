// @ts-check
import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';

// SITE_URL / BASE_PATH let the same build target localhost or a GitHub Pages
// project site (https://owner.github.io/strain-origins/) without code changes.
const site = process.env.SITE_URL || 'http://localhost:4321';
const base = process.env.BASE_PATH || '/';

export default defineConfig({
  site,
  base,
  integrations: [mdx(), sitemap()],
  build: { format: 'directory' },
  markdown: { shikiConfig: { theme: 'github-dark' } },
});
