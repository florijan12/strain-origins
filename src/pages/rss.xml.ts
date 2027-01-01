import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { absoluteUrl } from '../lib/paths';

const esc = (value: string) =>
  value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');

export const GET: APIRoute = async ({ site }) => {
  const origins = await getCollection('origins');
  const sorted = [...origins].sort((a, b) => (a.data.publishedAt < b.data.publishedAt ? 1 : -1));
  const home = absoluteUrl('/', site);

  const items = sorted
    .map((entry) => {
      const link = absoluteUrl(`/origins/${entry.id}/`, site);
      return [
        '<item>',
        `<title>${esc(entry.data.title)}</title>`,
        `<link>${link}</link>`,
        `<guid isPermaLink="true">${link}</guid>`,
        `<pubDate>${new Date(`${entry.data.publishedAt}T00:00:00Z`).toUTCString()}</pubDate>`,
        `<description>${esc(entry.data.description)}</description>`,
        '</item>',
      ].join('');
    })
    .join('');

  const xml = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
    '<channel>',
    '<title>Strain Origins — origin files</title>',
    `<link>${home}</link>`,
    '<description>Sourced cannabis lineage research: genetic graphs, origin maps and cited provenance.</description>',
    '<language>en</language>',
    `<atom:link href="${absoluteUrl('/rss.xml', site)}" rel="self" type="application/rss+xml" />`,
    items,
    '</channel>',
    '</rss>',
  ].join('');

  return new Response(xml, {
    headers: { 'Content-Type': 'application/xml; charset=utf-8' },
  });
};
