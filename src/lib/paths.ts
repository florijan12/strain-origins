const rawBase = import.meta.env.BASE_URL ?? '/';
const base = rawBase === '/' ? '' : rawBase.replace(/\/+$/, '');

/** Prefix an internal path with the configured base ("/strain-origins"). */
export const url = (path = '/'): string => {
  if (!path.startsWith('/')) path = `/${path}`;
  return `${base}${path}`;
};

/** Absolute URL for canonicals, og:url and JSON-LD. */
export const absoluteUrl = (path: string, site?: URL | string): string => {
  const origin = site ?? import.meta.env.SITE ?? 'http://localhost:4321';
  return new URL(url(path), origin).href;
};

/** Normalise a pathname that already contains the base into a trailing-slash URL. */
export const canonicalFrom = (pathname: string, site?: URL | string): string => {
  const origin = site ?? import.meta.env.SITE ?? 'http://localhost:4321';
  const withSlash = pathname.endsWith('/') ? pathname : `${pathname}/`;
  return new URL(withSlash, origin).href;
};
