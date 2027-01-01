#!/usr/bin/env python3
"""Turns a list of boxes and lines into one page that needs nothing else, and measures it in a real browser.

    draw.py SPEC.json OUT.html [--png OUT.png] [--png-width 430]
    draw.py --check PAGE.html

Measured at 390 (phone) and 1280 (computer): words cut off, boxes that touch, lines through boxes or on top of each other,
words of a line on something else, letters too small or too pale, a page wider than the screen.
  fix    wrong, exit 1     think   probably too much or unclear, exit 0
Needs Playwright for Python with Chromium or Chrome, free. Without it the page is written and the checks are named as not done.
"""
import argparse, base64, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS, FONTS = HERE.parent / 'assets', HERE.parents[1] / 'writing-iraqi-comedy/fonts'
LOOKS = {'step', 'start', 'ask', 'wait', 'store', 'outside', 'good', 'bad'}
KINDS = {'', 'main', 'no', 'later'}


def read(spec):
    """What can be seen without drawing: (things to fix, things to think about)."""
    fix, think = [], []
    boxes, lines = spec.get('boxes') or {}, spec.get('lines') or []
    if not spec.get('title'): fix.append('no title: what question does the drawing answer?')
    if not boxes: return ['no boxes'], think
    for part, known in ((spec, {'title', 'note', 'lanes', 'boxes', 'lines', 'phone', 'dir', 'lang'}), *((b, {'at', 'say', 'more', 'is', 'key', 'when'}) for b in boxes.values())):
        for k in set(part) - known: fix.append(f'unknown word «{k}», known are: {", ".join(sorted(known))}')
    for where, ats in (('', {n: b.get('at') for n, b in boxes.items()}), ('phone: ', {**{n: b.get('at') for n, b in boxes.items()}, **(spec.get('phone') or {})})):
        seen = {}
        for n, at in ats.items():
            if not (isinstance(at, list) and len(at) == 2 and all(isinstance(v, int) and v >= 0 for v in at)): fix.append(f'{where}{n}: "at" is [row, column], counted from 0'); continue
            if tuple(at) in seen: fix.append(f'{where}{n} and {seen[tuple(at)]} stand on the same place {at}')
            seen[tuple(at)] = n
        if fix: break
        cols, lanes = max(c for _, c in seen) + 1, len(spec.get('lanes') or [])
        if lanes and lanes != cols: fix.append(f'{where}{lanes} lanes and {cols} columns: one lane for each column')
    for n in set(spec.get('phone') or {}) - set(boxes): fix.append(f'"phone" names «{n}», and there is no such box')
    out, touched = {n: [] for n in boxes}, set()
    for l in lines:
        if not (isinstance(l, list) and 2 <= len(l) <= 4): fix.append(f'a line is [from, to, words, kind]: {l}'); continue
        a, b, say, kind = (l + ['', ''])[:4]
        for n in (a, b):
            if n not in boxes: fix.append(f'a line names «{n}», and there is no such box')
        if a == b: fix.append(f'a line from {a} to itself: say it in the box, or add the step in between')
        if (kind or '') not in KINDS: fix.append(f'kind of line «{kind}», known are main, no, later')
        if a in out: out[a].append(say or '')
        touched |= {a, b}
        if len(say or '') > 16: think.append(f'the words on {a} > {b} are long ({len(say)} letters): 16 at most, the rest belongs into a box')
    for n, b in boxes.items():
        if not b.get('say'): fix.append(f'{n}: a box without words')
        if '>' in n: fix.append(f'{n}: no «>» in the name of a box')
        if b.get('is', 'step') not in LOOKS: fix.append(f'{n}: «{b["is"]}» is no look, known are {", ".join(sorted(LOOKS))}')
        if b.get('is') == 'ask' and len(out[n]) < 2: fix.append(f'{n}: a question needs two ways out at least, what happens otherwise?')
        if b.get('is') == 'ask' and not all(out[n]): fix.append(f'{n}: each way out of a question carries its answer')
        if b.get('is') in ('good', 'bad') and out[n]: think.append(f'{n} looks like an end, and a line leaves it')
        if lines and n not in touched: think.append(f'{n} stands alone: no line touches it')
        if len(b.get('say', '')) > 34: think.append(f'{n}: {len(b["say"])} letters are a sentence, a box wants a name (34)')
    if len(boxes) > 9: think.append(f'{len(boxes)} boxes: from ten on two drawings are easier, the whole and a part of it')
    if len(lines) > 12: think.append(f'{len(lines)} lines: more than 12 are hard to follow')
    if sum(bool(b.get('key')) for b in boxes.values()) > 2: think.append('more than two boxes stand out, so none does')
    return fix, think


def font():
    css = ''                                  # Tajawal sits 0.1em too high in its line (measured): the two overrides put it in the middle
    for file, weight, letters in (('tajawal-iraqi-500', 400, 'U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF'), ('tajawal-latin-500', 400, 'U+0000-024F,U+2000-206F'),
                                  ('tajawal-iraqi-700', 700, 'U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF'), ('tajawal-latin-700', 700, 'U+0000-024F,U+2000-206F')):
        f = FONTS / f'{file}.woff2'
        if f.exists(): css += f"@font-face{{font-family:Tajawal;font-weight:{weight};ascent-override:76%;descent-override:24%;src:url(data:font/woff2;base64,{base64.b64encode(f.read_bytes()).decode()}) format('woff2');unicode-range:{letters}}}\n"
    return css


def build(spec):
    page = (ASSETS / 'page.html').read_text('utf8')
    data = json.dumps(spec, ensure_ascii=False, indent=1).replace('<', '\\u003c')     # words of the drawing can never end the script
    for mark, text in (('/*FONT*/', font()), ('/*SCRIPT*/', (ASSETS / 'diagram.js').read_text('utf8')), ('/*SPEC*/', data)): page = page.replace(mark, text, 1)
    return page


MEASURE = r"""() => {
  const fix = [], think = [], R = e => e.getBoundingClientRect(), $ = s => [...document.querySelectorAll(s)];
  const spec = JSON.parse(document.getElementById('spec').textContent), stage = R(document.getElementById('stage'));
  const boxes = $('.box'), labels = $('.label'), paths = $('path[data-line]');
  const say = e => '«' + (e.querySelector('strong') || e).textContent.trim().slice(0, 30) + '»';
  const of = n => boxes.find(b => b.dataset.name === n), called = l => l.split('>').map(n => of(n) ? say(of(n)) : n).join(' → ');
  const over = (a, b, pad = 0) => a.left < b.right + pad && b.left < a.right + pad && a.top < b.bottom + pad && b.top < a.bottom + pad;
  const inside = (p, r, inset = 0) => p.x > r.left + inset && p.x < r.right - inset && p.y > r.top + inset && p.y < r.bottom - inset;
  if (document.documentElement.scrollWidth > innerWidth + 1) fix.push(`the page is ${document.documentElement.scrollWidth - innerWidth}px wider than the screen: fewer columns, or places of its own for the phone ("phone")`);
  for (const b of boxes) {
    const r = R(b);
    if (b.scrollWidth > b.clientWidth + 1 || [...b.children].some(c => R(c).left < r.left - 1 || R(c).right > r.right + 1 || R(c).bottom > r.bottom + 1)) fix.push(`words stick out of ${say(b)}`);
    if (b.querySelector('strong').getClientRects().length && R(b.querySelector('strong')).height > 4.5 * 20) think.push(`${say(b)} needs more than four lines: shorter words or fewer columns`);
  }
  boxes.forEach((a, i) => boxes.slice(i + 1).forEach(b => { if (over(R(a), R(b), 8)) fix.push(`${say(a)} and ${say(b)} touch`); }));
  const walk = p => { const n = p.getTotalLength(), m = p.getScreenCTM(), out = []; for (let t = 0; t <= n; t += 2) { const q = p.getPointAtLength(t); out.push({ x: q.x * m.a + m.e, y: q.y * m.d + m.f }); } return out; };
  const ways = paths.map(p => ({ id: p.dataset.line, at: walk(p), bends: (p.getAttribute('d').match(/Q/g) || []).length }));
  const drawn = ways.map(w => w.id);
  for (const [a, b] of spec.lines || []) { const k = drawn.indexOf(`${a}>${b}`); if (k < 0) fix.push(`no way found for ${called(a + '>' + b)}: give the boxes other places`); else drawn[k] = ''; }
  for (const w of ways) {
    const [a, b] = w.id.split('>').map(of), first = w.at[0], last = w.at[w.at.length - 1];
    for (const x of boxes) if (w.at.some(p => inside(p, R(x), 2))) fix.push(`the line ${called(w.id)} runs through ${say(x)}`);
    const off = (p, r) => Math.hypot(Math.max(r.left - p.x, 0, p.x - r.right), Math.max(r.top - p.y, 0, p.y - r.bottom));
    if (off(first, R(a)) > 2 || off(last, R(b)) > 11) fix.push(`the line ${called(w.id)} does not reach its box`);
    if (w.at.some(p => p.x < stage.left - 1 || p.x > stage.right + 1 || p.y < stage.top - 1 || p.y > stage.bottom + 1)) fix.push(`the line ${called(w.id)} leaves the drawing`);
    if (w.bends > 4) think.push(`the line ${called(w.id)} bends ${w.bends} times: move one of its boxes`);
  }
  let crossings = 0;
  ways.forEach((a, i) => ways.slice(i + 1).forEach(b => {
    let run = 0, most = 0, met = 0;
    for (const p of a.at) { const close = b.at.some(q => Math.abs(p.x - q.x) < 4 && Math.abs(p.y - q.y) < 4); if (close && !run) met++; run = close ? run + 2 : 0; most = Math.max(most, run); }
    if (most > 16) fix.push(`the lines ${called(a.id)} and ${called(b.id)} lie on each other for ${most}px`); else crossings += met;
  }));
  if (crossings > 2) think.push(`lines cross ${crossings} times: change the places of two boxes`);
  for (const l of labels) {
    const r = R(l), own = ways.find(w => w.id === l.dataset.line), what = `the words «${l.textContent}» on ${called(l.dataset.line)}`;
    for (const b of boxes) if (over(r, R(b))) fix.push(`${what} lie on ${say(b)}`);
    for (const o of labels) if (o !== l && labels.indexOf(o) > labels.indexOf(l) && over(r, R(o))) fix.push(`${what} lie on «${o.textContent}»`);
    for (const w of ways) if (w.id !== l.dataset.line && w.at.some(p => inside(p, r, 1))) fix.push(`${what} lie on the line ${called(w.id)}`);
    if (own && !ways.filter(w => w.id === own.id).some(w => w.at.some(p => inside(p, r, -9)))) fix.push(`${what} are away from their line`);
    if (own && own.at.filter(p => !inside(p, r)).length * 2 < 14) fix.push(`${what} hide their whole line`);
    if (r.left < 0 || r.right > innerWidth) fix.push(`${what} are cut off at the edge`);
  }
  const rgb = c => (c.match(/[\d.]+/g) || []).map(Number), bright = c => { const [r, g, b] = c.map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; };
  const ground = e => { for (; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor); if (c.length === 3 || c[3] > .95) return c.slice(0, 3); } return [255, 255, 255]; };
  for (const e of $('h1, #note, .lane b, .box strong, .box small, .box .when, .label')) {
    if (!e.textContent.trim()) continue;
    const s = getComputedStyle(e), a = bright(rgb(s.color).slice(0, 3)), b = bright(ground(e)), ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
    if (parseFloat(s.fontSize) < 12) fix.push(`«${e.textContent.slice(0, 20)}» has letters of ${s.fontSize}: 12px at least`);
    if (ratio < 4.5) fix.push(`«${e.textContent.slice(0, 20)}» is too pale on its ground (${ratio.toFixed(1)}, 4.5 at least)`);
  }
  return [[...new Set(fix)], [...new Set(think)]];
}"""


def measure(page_file, png=None, png_width=430):
    """(fix, think) at both widths, light and dark; None when there is no browser."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError: return None
    fix, think = [], []
    with sync_playwright() as p:
        browser = None
        for how in ({}, {'channel': 'chrome'}):
            try: browser = p.chromium.launch(**how); break
            except Exception: pass
        if not browser: return None
        for width, theme in ((390, 'light'), (1280, 'light'), (1280, 'dark')):
            page = browser.new_page(viewport={'width': width, 'height': 900}, color_scheme=theme)
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(Path(page_file).resolve().as_uri())
            try: page.wait_for_function('document.documentElement.dataset.drawn', timeout=8000)
            except Exception: errors.append('nothing was drawn')
            if errors: fix += [f'the page fails: {e}' for e in errors]; page.close(); break
            a, b = page.evaluate(MEASURE)
            fix += [f'{width}{" dark" if theme == "dark" else ""}: {x}' for x in a]; think += [f'{width}: {x}' for x in b if theme == 'light']
            page.close()
        if png and not any('page fails' in f for f in fix):
            page = browser.new_page(viewport={'width': png_width, 'height': 900}, device_scale_factor=3 if png_width < 600 else 2, color_scheme='light')
            page.goto(Path(page_file).resolve().as_uri()); page.wait_for_function('document.documentElement.dataset.drawn')
            page.locator('main').screenshot(path=str(png))
        browser.close()
    return fix, think


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='*'); ap.add_argument('--check'); ap.add_argument('--png'); ap.add_argument('--png-width', type=int, default=430)
    a = ap.parse_args()
    fix, think = [], []
    if a.check: page = Path(a.check)
    elif len(a.files) == 2:
        try: spec = json.loads(Path(a.files[0]).read_text('utf8'))
        except ValueError as e: sys.exit(f'fix    {a.files[0]} is no JSON: {e}')
        fix, think = read(spec)
        if fix: print('\n'.join(f'fix    {x}' for x in fix)); return 1
        page = Path(a.files[1]); page.write_text(build(spec), 'utf8')
    else: ap.error('SPEC.json OUT.html, or --check PAGE.html')
    got = measure(page, a.png, a.png_width)
    if got: fix += got[0]; think += got[1]
    for word, rows in (('fix', fix), ('think', think)):
        for x in rows: print(f'{word:7}{x}')
    print(f'{page}: ' + ('not measured, no browser here: look at it yourself' if got is None else 'wrong in places' if fix else 'measured at 390 and 1280, nothing lies on anything') + (f', picture {a.png}' if a.png and got else ''))
    return 1 if fix else 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf8')
    sys.exit(main())
