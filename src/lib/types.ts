/** Shared prop contracts for the atlas components and the pages that feed them. */

export interface TreeNode {
  id: string;
  name: string;
  type: string;
  era?: string;
  breederName?: string;
  status?: string;
  summary?: string;
  regionLabel?: string;
  country?: string;
  href?: string;
}

export interface TreeEdge {
  from: string;
  to: string;
}

export interface MapMarker {
  id: string;
  name: string;
  lat: number;
  lon: number;
  regionLabel?: string;
  country?: string;
}

export interface TerpeneRow {
  name: string;
  pct: number;
  aromaNote?: string;
  role?: string;
}

export interface TerpeneProfile {
  id: string;
  name: string;
  terpenes: TerpeneRow[];
  note?: string;
}

/** The shape a page hands to StrainAtlas: one node's full data plus its parent ids. */
export interface SubgraphEntry {
  id: string;
  name: string;
  type: string;
  era?: string;
  breederName?: string;
  lineageStatus?: string;
  summary?: string;
  parents: string[];
  terpeneNote?: string;
  originRegion?: { label?: string; country?: string; lat: number; lon: number };
  terpenes?: TerpeneRow[];
}
