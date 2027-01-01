// <section data-look="A" data-name="قائمة طويلة">…</section>, one for each look. Goes out with the looks that lost.
(() => {
  const looks = [...document.querySelectorAll('[data-look]')], rtl = getComputedStyle(document.documentElement).direction === 'rtl';
  const make = (tag, text, into) => { const e = document.createElement(tag); e.textContent = text; into.append(e); return e; };
  const host = make('div', '', document.body), bar = host.attachShadow({ mode: 'open' });       // a shadow: the page's styles do not touch it
  host.style.cssText = 'position:fixed;inset:auto 0 max(12px,env(safe-area-inset-bottom));z-index:2147483647;display:grid;justify-content:center;pointer-events:none';
  make('style', `div{display:flex;align-items:center;gap:4px;background:#111;color:#fff;border-radius:99px;padding:4px;font:600 15px system-ui,sans-serif;pointer-events:auto;box-shadow:0 2px 12px #0006}
    button{all:unset;min-width:44px;height:44px;text-align:center;font-size:24px;cursor:pointer}button:focus-visible{outline:2px solid #fff;border-radius:99px}span{padding:0 6px}`, bar);
  make('style', '[data-look][hidden]{display:none!important}', document.head);
  const box = make('div', '', bar), back = make('button', '‹', box), name = make('span', '', box), next = make('button', '›', box);
  back.ariaLabel = 'previous'; next.ariaLabel = 'next';
  let now = 0;
  const show = i => {
    now = (i + looks.length) % looks.length;
    looks.forEach((e, k) => { e.hidden = k !== now; });
    name.textContent = `${looks[now].dataset.look}: ${looks[now].dataset.name}`;
    try { const u = new URL(location.href); u.searchParams.set('look', looks[now].dataset.look); history.replaceState(null, '', u); } catch {}
  };
  back.onclick = () => show(now - 1); next.onclick = () => show(now + 1);
  addEventListener('keydown', e => {
    if (!/^Arrow(Left|Right)$/.test(e.key) || e.target.closest?.('input,textarea,select,[contenteditable]')) return;
    show(now + ((e.key === 'ArrowRight') !== rtl ? 1 : -1));
  });
  show(Math.max(0, looks.findIndex(e => e.dataset.look === new URLSearchParams(location.search).get('look'))));
})();
