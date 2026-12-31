// Opens effects in a real browser, saves a picture of each, and says what went wrong. 0 when nothing did.
//   node try.mjs OUT [--three FOLDER] [--size 480x300] [--wait 3000] [PAGE ...]
// A PAGE is a path below this skill, and after a | the button to press first: "labs/water/|Lava". Without any: all.
// --three: a folder with three's npm package, for a machine that cannot reach jsDelivr. Wants Playwright.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), args = process.argv.slice(2), set = {size: '480x300', wait: '3000'}, given = [];
while (args.length) { const a = args.shift(); if (a.startsWith('--')) set[a.slice(2)] = args.shift(); else given.push(a); }
const [out, ...asked] = given;
if (!out) { console.log('node try.mjs OUT [--three FOLDER] [--size 480x300] [--wait 3000] [PAGE ...]'); process.exit(2); }
const hits = {blast: .35, shield: 1, slash: .22, lightning: .2, portal: 1.2, target: .7};
const pages = asked.length ? asked : ['labs/fireworks/?quality=phone', 'labs/snow/?quality=phone', 'labs/water/', ...Object.entries(hits).map(([name, t]) => `hits/demo.html?still=${name},${t}`)];
const kinds = {'.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.webp': 'image/webp', '.gltf': 'model/gltf+json'};
const server = http.createServer((ask, answer) => {
  const file = path.join(root, path.normalize(decodeURIComponent(ask.url.split('?')[0])).replace(/\/$/, '/index.html'));
  fs.readFile(file, (error, data) => { answer.writeHead(error ? 404 : 200, {'content-type': kinds[path.extname(file)] ?? 'application/octet-stream'}); answer.end(data); });
});
await new Promise(go => server.listen(0, '127.0.0.1', go));
const {chromium} = createRequire(import.meta.url)('playwright');
const browser = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']});
const [width, height] = set.size.split('x').map(Number);
let bad = 0;
fs.mkdirSync(out, {recursive: true});

async function visit(asked) {
  const [url, button] = asked.split('|'), name = asked.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, ''), said = [];
  const page = await browser.newPage({viewport: {width, height}});
  if (set.three) await page.route(/\/npm\/three@[^/]+\//, route => {
    const file = path.join(set.three, route.request().url().replace(/.*\/three@[^/]+\//, ''));
    return fs.existsSync(file) ? route.fulfill({contentType: 'text/javascript', body: fs.readFileSync(file), headers: {'access-control-allow-origin': '*'}}) : route.fulfill({status: 404});
  });
  page.on('pageerror', error => said.push(error.message));
  page.on('console', line => { if (['error', 'warning'].includes(line.type()) && !/GPU stall|swiftshader/i.test(line.text())) said.push(line.text()); });
  page.on('response', got => { if (got.status() > 399) said.push(`${got.status()} ${got.url()}`); });
  try {
    await page.goto(`http://127.0.0.1:${server.address().port}/${url}`);
    await page.waitForFunction(() => window.ready || document.querySelector('main')?.classList.contains('ready'), null, {timeout: 80000});
    if (button) await page.evaluate(text => {   // not a real press: drawing without a graphics card leaves no time for one
      const found = [...document.querySelectorAll('button')].find(b => b.textContent.trim() === text);
      if (!found) throw new Error('no button ' + text);
      found.click();
    }, button);
    await page.waitForTimeout(+set.wait * (url.includes('still=') ? .1 : 1));
    await page.addStyleTag({content: 'body *:not(main):not(canvas):not(:has(canvas)){visibility:hidden!important}'});
    await page.screenshot({path: path.join(out, name + '.png'), timeout: 60000});
  } catch (error) { said.push(error.message.split('\n')[0]); }
  await page.close();
  for (const line of said) console.log(`${asked}: ${line.slice(0, 300)}`);
  bad += said.length > 0;
}
const waiting = [...pages];
await Promise.all([1, 2, 3].map(async () => { while (waiting.length) await visit(waiting.shift()); }));
await browser.close();
server.close();
console.log(`${pages.length - bad} of ${pages.length} pages without a fault`);
process.exit(bad ? 1 : 0);
