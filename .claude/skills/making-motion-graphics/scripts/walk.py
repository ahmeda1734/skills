#!/usr/bin/env python3
"""Film somebody using a page: a dot that glides, taps, typing, scrolling. No sound.

    walk.py URL out.mp4 "tap:#start" "type:Ahmed" "tap:text=Send" "tap:@180,500" "scroll:600" "wait:2"

tap:@x,y is a place on the screen in CSS pixels, for a game drawn on a canvas.

A step that finds nothing ends with exit 1 and names what can be seen instead: run once with
--check (fast, no video) before filming. Needs Playwright for Python and ffmpeg, both free.
The idea and the pauses are from the `ui-demo` skill of affaan-m/ECC (MIT); the code is ours.
"""
import argparse, pathlib, subprocess, sys, tempfile, time

from playwright.sync_api import sync_playwright

DOT = """
addEventListener('DOMContentLoaded', () => {
  const c = document.createElement('div');
  c.style.cssText = 'position:fixed;left:-99px;top:-99px;width:24px;height:24px;margin:-12px 0 0 -12px;'
    + 'border-radius:50%;background:rgba(255,90,0,.55);border:2px solid #fff;box-shadow:0 1px 4px #0006;'
    + 'z-index:2147483647;pointer-events:none;transition:transform .12s';
  document.documentElement.append(c);
  const go = e => { if (e.clientX || e.clientY) { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; } };
  addEventListener('pointermove', go, true);
  addEventListener('pointerdown', e => { go(e); c.style.transform = 'scale(.65)'; }, true);
  for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => c.style.transform = '', true);
});
"""

SEEN = """() => [...document.querySelectorAll('button,a,input,select,textarea,[role=button],[onclick],canvas')]
  .filter(e => e.getClientRects().length)
  .slice(0, 30)
  .map(e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + ' ' +
            (e.innerText || e.placeholder || '').trim().slice(0, 30))"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('url')
    ap.add_argument('out')
    ap.add_argument('steps', nargs='+', help='tap:SELECTOR  tap:@X,Y  type:TEXT  scroll:PIXELS  wait:SECONDS')
    ap.add_argument('--size', default='360x640', help='page size in CSS pixels (default: a phone, 9:16)')
    ap.add_argument('--dpr', type=float, default=3, help='sharpness: 360x640 at 3 gives 1080x1920')
    ap.add_argument('--check', action='store_true', help='only try the steps, quickly, and write no video')
    a = ap.parse_args()
    w, h = (int(n) for n in a.size.split('x'))
    pace = 0.15 if a.check else 1.0
    bad = [s for s in a.steps if s.split(':', 1)[0] not in ('tap', 'type', 'scroll', 'wait') or ':' not in s]
    if bad:
        sys.exit(f'unknown step: {bad[0]}')

    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        # Sharpness needs the scale on the browser too: with device_scale_factor on the context alone
        # the video stays at CSS size, and a larger record_video_size only adds grey around the page.
        browser = p.chromium.launch(args=[f'--force-device-scale-factor={a.dpr}'])
        opts = dict(viewport={'width': w, 'height': h}, device_scale_factor=a.dpr, has_touch=w < 500)
        if not a.check:
            # Without record_video_size Playwright shrinks the video to fit 800x800.
            opts.update(record_video_dir=tmp,
                        record_video_size={'width': round(w * a.dpr), 'height': round(h * a.dpr)})
        ctx = browser.new_context(**opts)
        ctx.add_init_script(DOT)  # comes back by itself on every new page
        page = ctx.new_page()
        born = time.monotonic()

        def wait(seconds):
            page.wait_for_timeout(seconds * 1000 * pace)

        page.goto(a.url, wait_until='load')
        page.wait_for_timeout(300)
        blank = time.monotonic() - born  # cut off the white start
        wait(1.5)
        for n, step in enumerate(a.steps, 1):
            kind, value = step.split(':', 1)
            try:
                if kind == 'tap':
                    if value.startswith('@'):
                        x, y = (float(v) for v in value[1:].split(','))
                    else:
                        el = page.locator(value).first
                        el.scroll_into_view_if_needed(timeout=5000)
                        box = el.bounding_box()
                        x, y = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
                    page.mouse.move(x, y, steps=max(2, int(25 * pace)))
                    wait(0.4)
                    if opts['has_touch']:
                        page.touchscreen.tap(x, y)  # a phone game may listen to touch only
                    else:
                        page.mouse.click(x, y, delay=120)
                    wait(1.5)
                elif kind == 'type':
                    page.keyboard.type(value, delay=50 * pace)
                    wait(0.8)
                elif kind == 'scroll':
                    for _ in range(30):
                        page.mouse.wheel(0, float(value) / 30)
                        page.wait_for_timeout(30 * pace)
                    wait(1.2)
                else:
                    wait(float(value))
            except Exception as e:
                seen = '\n  '.join(page.evaluate(SEEN))
                ctx.close()
                browser.close()
                sys.exit(f'step {n} "{step}": {str(e).splitlines()[0]}\nseen on the page:\n  {seen}')
            print(f'ok {n} {step}')
        wait(2)
        video = page.video
        ctx.close()
        if video:
            raw = pathlib.Path(tmp) / 'raw.webm'
            video.save_as(str(raw))
            # MP4 because an iPhone's photos do not take WebM.
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{blank:.2f}', '-i', str(raw),
                            '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', '-c:v', 'libx264', '-crf', '20',
                            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out], check=True)
            print(f'wrote {a.out}')
        browser.close()


if __name__ == '__main__':
    main()
