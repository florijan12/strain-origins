import type { CollectionEntry } from 'astro:content';
import type { SubgraphEntry } from './types';

export type StrainEntry = CollectionEntry<'strains'>;
export type StrainMap = Map<string, StrainEntry>;

export function treeProps(subgraph: Record<string, SubgraphEntry>) {
  const entries = Object.values(subgraph);
  const ids = new Set(entries.map((e) => e.id));
  return {
    nodes: entries.map((e) => ({
      id: e.id,
      name: e.name,
      type: e.type,
      era: e.era,
      breederName: e.breederName,
      status: e.lineageStatus,
      summary: e.summary,
      regionLabel: e.originRegion?.label,
      country: e.originRegion?.country,
    })),
    edges: entries.flatMap((e) =>
      (e.parents ?? []).filter((p) => ids.has(p)).map((p) => ({ from: p, to: e.id })),
    ),
  };
}

export function strainMapOf(strains: StrainEntry[]): StrainMap {
  return new Map(strains.map((entry) => [entry.id, entry]));
}

/**
 * Walk parent references and return only the ancestry this strain needs.
 * Missing parents are dropped (and reported by the caller), never invented.
 */
export function collectAncestors(
  strainId: string,
  map: StrainMap,
  acc: Map<string, SubgraphEntry> = new Map(),
): Map<string, SubgraphEntry> {
  const entry = map.get(strainId);
  if (!entry || acc.has(strainId)) return acc;

  acc.set(strainId, {
    id: entry.id,
    name: entry.data.name,
    type: entry.data.type,
    era: entry.data.era,
    breederName: entry.data.breederName,
    lineageStatus: entry.data.lineageStatus,
    summary: entry.data.summary,
    terpeneNote: entry.data.terpeneNote,
    originRegion: entry.data.originRegion
      ? {
          label: entry.data.originRegion.label,
          country: entry.data.originRegion.country,
          lat: entry.data.originRegion.lat,
          lon: entry.data.originRegion.lon,
        }
      : undefined,
    terpenes: entry.data.terpenes.map((t) => ({
      name: t.name,
      pct: t.pct,
      aromaNote: t.aromaNote,
      role: t.role,
    })),
    parents: entry.data.parents.map((p) => p.id).filter((id) => map.has(id)),
  });

  for (const parent of entry.data.parents) collectAncestors(parent.id, map, acc);
  return acc;
}

/** Merge several strains' ancestry into one subgraph (used by origin articles). */
export function subgraphFor(ids: string[], map: StrainMap): Record<string, SubgraphEntry> {
  const merged = new Map<string, SubgraphEntry>();
  for (const id of ids) collectAncestors(id, map, merged);
  return Object.fromEntries(merged);
}
