// Screenshot one of The Homey Nest's OWN public pages (the Airbnb listing, its reviews,
// an official info page used as a fact source is NOT allowed: own pages only) with
// private details painted over before the picture is taken.
//
//   node tools/screenshot.mjs <url> <out.png> [--el "<css of the part to capture>"] [--redact "<css>,<css>"]
//
// --redact covers every matching element with a solid rice-white block (real pixel removal,
// not a blur): reviewer names, avatars, review dates, guests' home towns, host photo, the map,
// prices, and anything that names the street or house.
// After capture the page text is checked: if it still shows a house number, street/landmark
// name or a phone number in the captured part, the picture is deleted (exit 4).
// The host must be allowed for the workspace shell (claude.ai > Settings > Capabilities).
// Airbnb may block headless browsers; on a bot check (exit 2) use the library instead,
// or ask Hritik for a built-in-browser capture saved to assets/library/screens/.
import puppeteer from 'puppeteer-core';
import fs from 'fs';

const [url, out, ...rest] = process.argv.slice(2);
if (!url || !out) { console.log('usage: node screenshot.mjs <url> <out.png> [--el css] [--redact css,css]'); process.exit(1); }
const opt = (k) => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : ''; };
const el = opt('--el'), redact = opt('--redact');
const FORBID = /house\s*no|h\.\s*no|bailpokhra|chauraha|\+91|\b\d{10}\b|₹\s*\d/i;

const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox'] });
const pg = await b.newPage();
await pg.setViewport({ width: 1080, height: 1350, deviceScaleFactor: 2 });
await pg.setUserAgent('Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Mobile Safari/537.36');
await pg.goto(url, { waitUntil: 'networkidle2', timeout: 60000 });
const body = (await pg.evaluate(() => document.body.innerText || '')).toLowerCase();
if (/captcha|are you a robot|unusual traffic|access denied|verify you are human/.test(body)) {
  console.log('BLOCKED: bot check on this page; use the library or a built-in-browser capture');
  await b.close(); process.exit(2);
}
if (redact) {
  const n = await pg.evaluate((sels) => {
    let n = 0;
    for (const s of sels.split(',').map(x => x.trim()).filter(Boolean)) {
      for (const e of document.querySelectorAll(s)) {
        const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
        e.setAttribute('data-thn-redacted', '1');
        const d = document.createElement('div');
        Object.assign(d.style, { position: 'absolute', left: (r.left + scrollX - 2) + 'px', top: (r.top + scrollY - 2) + 'px',
          width: (r.width + 4) + 'px', height: (r.height + 4) + 'px', background: '#F4EAD8', zIndex: 2147483647, borderRadius: '4px' });
        document.body.appendChild(d); n++;
      }
    }
    return n;
  }, redact);
  console.log('redacted', n, 'elements');
}
// Text that will be visible in the capture, minus redacted elements.
const shown = await pg.evaluate((sel) => {
  const root = sel ? document.querySelector(sel) : document.body;
  if (!root) return '';
  const c = root.cloneNode(true);
  c.querySelectorAll('[data-thn-redacted]').forEach(x => x.remove());
  return c.innerText || '';
}, el);
if (el) {
  const h = await pg.$(el);
  if (!h) { console.log('element not found:', el); await b.close(); process.exit(3); }
  await h.screenshot({ path: out });
} else {
  await pg.screenshot({ path: out });
}
await b.close();
if (FORBID.test(shown)) {
  fs.rmSync(out, { force: true });
  console.log('REFUSED: the capture still shows an address, phone number or price; add it to --redact');
  process.exit(4);
}
console.log('saved', out);
