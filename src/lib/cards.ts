import type { CollectionEntry } from 'astro:content';
import { url } from './paths';

/** The flat shape the explorer cards need — no ContentEntry objects in the card markup. */
export interface ExplorerItem {
  id: string;
  name: string;
  type: string;
  regionLabel: string;
  era: string;
  summary: string;
  terpenes: string[];
  parents: string[];
  lineageStatus: string;
  href: string;
  search: string;
}

export function explorerItem(strain: CollectionEntry<'strains'>): ExplorerItem {
  const { data, id } = strain;
  return {
    id,
    name: data.name,
    type: data.type,
    regionLabel: data.originRegion.label,
    era: data.era,
    summary: data.summary,
    terpenes: data.terpenes.slice(0, 3).map((t) => t.name),
    parents: data.parents.map((p) => p.id),
    lineageStatus: data.lineageStatus,
    href: url(`/strains/${id}/`),
    search: [
      data.name,
      ...data.aliases,
      data.type,
      data.originRegion.label,
      data.originRegion.country,
      data.breederName,
      ...data.terpenes.map((t) => t.name),
      ...data.flavors,
      ...data.effects,
    ]
      .join(' ')
      .toLowerCase(),
  };
}
