// Builds the demo: the application without a backend, answering from fictitious data.
//
//   npm run build:demo                              served from the root of a host
//   BASE_HREF=/shotokai-connect/ npm run build:demo   served from a GitHub Pages project site
//
// The result is in dist/demo/browser and can be put on any static host.
import { execFileSync } from 'node:child_process';
import { copyFileSync } from 'node:fs';

const baseHref = process.env.BASE_HREF ?? '/';
const output = 'dist/demo/browser';

execFileSync('npx', ['ng', 'build', '--configuration', 'demo', '--base-href', baseHref], {
  stdio: 'inherit',
});

// GitHub Pages serves 404.html for addresses it has no file for. Giving it the
// application makes links into the demo (…/kalender) work on reload.
copyFileSync(`${output}/index.html`, `${output}/404.html`);
console.log(`Demo built for ${baseHref} in ${output}`);
