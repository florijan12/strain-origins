// Build (and verify) for a GitHub Pages project site: https://OWNER.github.io/REPO/
// Usage: node scripts/build-pages.mjs [owner] [repo]
import { spawnSync } from 'node:child_process';

const owner = process.argv[2] ?? 'florijan12';
const repo = process.argv[3] ?? 'strain-origins';

const env = { ...process.env, SITE_URL: `https://${owner}.github.io`, BASE_PATH: `/${repo}` };

const build = spawnSync('npx', ['astro', 'build'], { stdio: 'inherit', shell: true, env });
if ((build.status ?? 1) !== 0) process.exit(build.status ?? 1);

const verify = spawnSync('node', ['scripts/verify-dist.mjs'], { stdio: 'inherit', shell: true, env });
process.exit(verify.status ?? 1);
