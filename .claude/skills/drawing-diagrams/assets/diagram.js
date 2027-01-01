// Boxes and lines out of a list. Nobody writes a coordinate: a box grows with its words, and a line looks for its own way
// through the gaps between the boxes, with few bends, never through a box and never on top of another line.
// Arabic starts at the right by itself. Needs nothing from the internet. Our own code.
(() => {
  const spec = JSON.parse(document.getElementById('spec').textContent);
  const stage = document.getElementById('stage');
  const words = JSON.stringify([spec.title, spec.boxes, spec.lanes]);
  const rtl = (spec.dir || (/[\u0600-\u06ff]/.test(words) ? 'rtl' : 'ltr')) === 'rtl';
  const make = (tag, cls, text, into) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    into.append(e);
    return e;
  };
  document.documentElement.dir = rtl ? 'rtl' : 'ltr';
  document.documentElement.lang = spec.lang || (rtl ? 'ar' : 'en');
  document.title = spec.title || '';
  document.getElementById('title').textContent = spec.title || '';
  document.getElementById('note').textContent = spec.note || '';

  const NEAR = 6, STUB = 13, TRACK = 11, LONG = .3, BEND = 60, CROSS = 70, SHARE = 900, TAKEN = 500;
  const names = Object.keys(spec.boxes);
  const lines = (spec.lines || []).map(([from, to, say, kind]) => ({ from, to, say: say || '', kind: kind || '' }));
  if (spec.lanes) stage.classList.add('lanes');
  const laneEls = (spec.lanes || []).map(t => { const e = make('div', 'lane', undefined, stage); make('b', '', t, e); return e; });
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('aria-hidden', 'true');
  stage.append(svg);
  const els = {};
  for (const n of names) {
    const b = spec.boxes[n], e = make('div', `box ${b.is || 'step'}${b.key ? ' key' : ''}`, undefined, stage);
    e.dataset.name = n;
    if (b.when) make('span', 'when', b.when, e);
    make('strong', '', b.say, e);
    if (b.more) make('small', '', b.more, e);
    els[n] = e;
  }
  for (const l of lines) if (l.say) { l.el = make('span', `label ${l.kind}`, l.say, stage); l.el.dataset.line = `${l.from}>${l.to}`; }

  const tracks = (a, b) => {
    const mid = (a + b) / 2, out = [mid], most = Math.floor(((b - a) / 2 - NEAR - 1) / TRACK);
    for (let k = 1; k <= most; k++) out.push(mid - k * TRACK, mid + k * TRACK);
    return out;
  };
  const meets = (p, q, pad) => p.x < q.x + q.w + pad && q.x < p.x + p.w + pad && p.y < q.y + q.h + pad && q.y < p.y + p.h + pad;

  // ---- where the boxes stand
  function place(wide, room) {
    const at = n => (wide < 600 && spec.phone && spec.phone[n]) || spec.boxes[n].at;
    const cols = Math.max(...names.map(n => at(n)[1])) + 1, rows = Math.max(...names.map(n => at(n)[0])) + 1;
    const margin = wide < 600 ? 18 : 30, head = laneEls.length ? 40 : 0, side = [margin + (room.start || 0), margin + (room.end || 0)];
    const gaps = Array.from({ length: cols - 1 }, (_, c) => (wide < 600 ? 26 : 48) + (room['x' + c] || 0)), between = gaps.reduce((a, b) => a + b, 0) + side[0] + side[1];
    const width = Math.min(230, Math.max(84, (wide - between) / cols)), full = width * cols + between;
    const colX = [];
    for (let c = 0, x = side[0]; c < cols; x += width + (gaps[c] || 0), c++) colX.push(rtl ? full - x - width : x);
    const tall = Array(rows).fill(0), boxes = {};
    for (const n of names) { els[n].style.width = width + 'px'; els[n].style.height = ''; }
    for (const n of names) tall[at(n)[0]] = Math.max(tall[at(n)[0]], els[n].offsetHeight);
    const rowY = [];
    const top = head + margin + (room.top || 0);
    for (let r = 0, y = top; r < rows; y += tall[r] + 44 + (room['y' + r] || 0), r++) rowY.push(y);
    for (const n of names) {
      const [r, c] = at(n), h = els[n].offsetHeight;
      boxes[n] = { x: colX[c], y: rowY[r] + (tall[r] - h) / 2, w: width, h };
    }
    const bottom = rowY[rows - 1] + tall[rows - 1], high = bottom + margin + (room.bottom || 0);
    // every gap by its name in `room`, with the tracks that lines may take in it
    const up = [['start', rtl ? full - side[0] : 0, rtl ? full : side[0]], ['end', rtl ? 0 : full - side[1], rtl ? side[1] : full]], across = [['top', head, top], ['bottom', bottom, high]];
    for (let c = 0; c + 1 < cols; c++) up.push(['x' + c, Math.min(colX[c], colX[c + 1]) + width, Math.max(colX[c], colX[c + 1])]);
    for (let r = 0; r + 1 < rows; r++) across.push(['y' + r, rowY[r] + tall[r], rowY[r + 1]]);
    return { boxes, up, across, xs: up.flatMap(g => tracks(g[1], g[2])), ys: across.flatMap(g => tracks(g[1], g[2])), full, high, width, colX, cols, rows, at, lane: Math.min(...gaps, 2 * margin) / 2 - 1 };
  }

  // ---- the way of each line: the cheapest one through the gaps (Dijkstra)
  function ways(p) {
    const ports = {}, tight = new Set();
    const xs = new Set(p.xs), ys = new Set(p.ys);
    for (const n of names) {
      const b = p.boxes[n], list = [];
      for (const [f, dear] of [[.5, 0], [.24, 9], [.76, 9]]) {
        const x = b.x + b.w * f, y = b.y + b.h * f;
        list.push({ x, y: b.y, sx: x, sy: b.y - STUB, v: 1, dear }, { x, y: b.y + b.h, sx: x, sy: b.y + b.h + STUB, v: 1, dear });
        if (b.h > 56 || f === .5) list.push({ x: b.x, y, sx: b.x - STUB, sy: y, v: 0, dear }, { x: b.x + b.w, y, sx: b.x + b.w + STUB, sy: y, v: 0, dear });
      }
      for (const q of list) { xs.add(q.sx); ys.add(q.sy); q.used = 0; }
      ports[n] = list;
    }
    const X = [...xs].sort((a, b) => a - b), Y = [...ys].sort((a, b) => a - b), nx = X.length, ny = Y.length;
    const iX = new Map(X.map((v, i) => [v, i])), iY = new Map(Y.map((v, i) => [v, i]));
    const H = new Float64Array(nx * ny), V = new Float64Array(nx * ny), onH = new Uint8Array(nx * ny), onV = new Uint8Array(nx * ny);
    const shut = (x1, y1, x2, y2) => names.some(n => { const b = p.boxes[n]; return x1 < b.x + b.w + NEAR && x2 > b.x - NEAR && y1 < b.y + b.h + NEAR && y2 > b.y - NEAR; });
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {                 // lengths; what a line has taken costs more for the next
      if (i + 1 < nx) H[j * nx + i] = shut(X[i], Y[j], X[i + 1], Y[j]) ? Infinity : X[i + 1] - X[i];
      if (j + 1 < ny) V[j * nx + i] = shut(X[i], Y[j], X[i], Y[j + 1]) ? Infinity : Y[j + 1] - Y[j];
    }
    const H0 = H.slice(), V0 = V.slice(), named = (gaps, v) => (gaps.find(g => v >= g[1] && v <= g[2]) || [])[0];
    const far = l => Math.abs(p.at(l.from)[0] - p.at(l.to)[0]) + Math.abs(p.at(l.from)[1] - p.at(l.to)[1]);
    const order = lines.slice().sort((a, b) => (b.kind === 'main') - (a.kind === 'main') || far(a) - far(b));
    for (const l of order) {
      const cost = new Float64Array(nx * ny * 2).fill(Infinity), back = new Int32Array(nx * ny * 2).fill(-1), from = new Map(), heap = [];
      const push = (c, s) => { let i = heap.push([c, s]) - 1; while (i && heap[(i - 1) >> 1][0] > c) { heap[i] = heap[(i - 1) >> 1]; i = (i - 1) >> 1; } heap[i] = [c, s]; };
      const pop = () => {
        const top = heap[0], last = heap.pop();
        if (heap.length) {
          let i = 0;
          for (;;) { let k = 2 * i + 1; if (k >= heap.length) break; if (k + 1 < heap.length && heap[k + 1][0] < heap[k][0]) k++; if (heap[k][0] >= last[0]) break; heap[i] = heap[k]; i = k; }
          heap[i] = last;
        }
        return top;
      };
      const spot = q => iY.get(q.sy) * nx + iX.get(q.sx);
      const dear = q => q.dear + q.used * TAKEN + (l.wide && !q.v ? 400 : 0);              // wide words: leave by the top or the bottom, there is room
      for (const q of ports[l.from]) { const s = spot(q) * 2 + q.v, c = dear(q); if (c < cost[s]) { cost[s] = c; from.set(s, q); push(c, s); } }
      const goals = new Map();
      for (const q of ports[l.to]) goals.set(spot(q), q);
      let best = Infinity, end = -1, door = null;
      while (heap.length) {
        const [c, s] = pop();
        if (c > cost[s]) continue;
        if (c >= best) break;
        const k = s >> 1, v = s & 1, i = k % nx, j = (k - i) / nx, q = goals.get(k);
        if (q) { const all = c + dear(q) + (v === q.v ? 0 : BEND); if (all < best) { best = all; end = s; door = q; } }
        const step = (k2, v2, d) => {
          if (d === Infinity) return;
          const c2 = c + d * LONG + (v2 === v ? 0 : BEND) + ((v2 ? onH : onV)[k2] ? CROSS : 0), s2 = k2 * 2 + v2;
          if (c2 < cost[s2]) { cost[s2] = c2; back[s2] = s; push(c2, s2); }
        };
        if (i + 1 < nx) step(k + 1, 0, H[k]);
        if (i) step(k - 1, 0, H[k - 1]);
        if (j + 1 < ny) step(k + nx, 1, V[k]);
        if (j) step(k - nx, 1, V[k - nx]);
      }
      if (end < 0) { l.points = null; continue; }
      const path = [];
      let s = end;
      for (; s >= 0; s = back[s]) { path.unshift(s >> 1); if (back[s] < 0) break; }
      const start = from.get(s);
      start.used++; door.used++;
      for (let a = 0; a + 1 < path.length; a++) {
        const k = Math.min(path[a], path[a + 1]), flat = Math.abs(path[a] - path[a + 1]) === 1, i = k % nx, j = (k - i) / nx;
        if (flat ? H[k] > H0[k] : V[k] > V0[k]) tight.add(flat ? named(p.across, Y[j]) : named(p.up, X[i]));
        if (flat) { for (let t = 0; t < ny; t++) if (Math.abs(Y[t] - Y[j]) < TRACK - 1) H[t * nx + i] += SHARE; onH[path[a]] = onH[path[a + 1]] = 1; }
        else { for (let t = 0; t < nx; t++) if (Math.abs(X[t] - X[i]) < TRACK - 1) V[j * nx + t] += SHARE; onV[path[a]] = onV[path[a + 1]] = 1; }
      }
      const raw = [[start.x, start.y], ...path.map(k => [X[k % nx], Y[(k - k % nx) / nx]]), [door.x, door.y]];
      l.points = raw.filter((q, i) => !i || i === raw.length - 1 || !((raw[i - 1][0] === q[0] && q[0] === raw[i + 1][0]) || (raw[i - 1][1] === q[1] && q[1] === raw[i + 1][1])));
    }
    tight.delete(undefined);
    return tight;
  }

  // ---- the words on the lines: on a free piece or beside it. Returns the gaps that are too narrow for them
  function label(p, wide) {
    const put = [], tight = {};
    const pieces = l => l.points.slice(1).map((b, i) => { const a = l.points[i]; return { x: Math.min(a[0], b[0]), y: Math.min(a[1], b[1]), w: Math.abs(a[0] - b[0]), h: Math.abs(a[1] - b[1]) }; });
    for (const l of lines) {
      if (!l.say || !l.points) continue;
      const w = l.el.offsetWidth, h = l.el.offsetHeight;
      let best = null;
      for (const s of pieces(l)) {
        const along = s.w > s.h, room = (along ? s.w - w : s.h - h) - 24;                // its arrow head needs 8 of them
        for (const f of [.5, .38, .62, .27, .73, .17, .83]) for (const side of room < 0 ? [-1, 1] : [0, -1, 1]) {
          const r = { x: s.x + s.w * (along ? f : .5) - w / 2 + (along ? 0 : side * (w / 2 + 6)), y: s.y + s.h * (along ? .5 : f) - h / 2 + (along ? side * (h / 2 + 6) : 0), w, h };
          let bad = side ? 24 : 0;
          for (const n of names) if (meets(r, p.boxes[n], 2)) bad += 400;
          for (const q of put) if (meets(r, q, 3)) bad += 300;
          for (const o of lines) if (o !== l && o.points) for (const t of pieces(o)) if (meets(r, t, 1)) bad += 120;
          if (r.x < 2 || r.x + w > p.full - 2) bad += 400;
          bad += Math.abs(f - .5) * 4 - Math.min(room, 60) / 20;
          if (!best || bad < best.bad) best = { ...r, bad };
        }
      }
      l.at = best; put.push(best);
      if (best.bad > 50) {
        const [r1, c1] = p.at(l.from), [r2, c2] = p.at(l.to), c = Math.min(c1, c2);
        if (r1 === r2 && Math.abs(c1 - c2) === 1 && !l.wide && (wide >= 600 || p.width - (w - 12) / p.cols > 104)) tight['x' + c] = w - 20;
        else if (!l.wide && r1 === r2) l.wide = true;
        for (let r = Math.max(0, Math.min(r1, r2) - (l.wide ? 1 : 0)); r <= Math.max(r1, r2); r++) if (r + 1 < p.rows) tight['y' + r] = 14;
        if (l.wide) tight.again = 1;
      }
    }
    return tight;
  }

  function draw(p) {
    stage.style.width = p.full + 'px'; stage.style.height = p.high + 'px';
    for (const id of ['title', 'note']) document.getElementById(id).style.maxWidth = Math.max(p.full, 560) + 'px';      // title and drawing begin at one edge
    svg.setAttribute('width', p.full); svg.setAttribute('height', p.high);
    svg.replaceChildren();
    laneEls.forEach((e, c) => { if (c < p.cols) Object.assign(e.style, { left: p.colX[c] - p.lane + 'px', width: p.width + 2 * p.lane + 'px', top: 0, height: p.high + 'px' }); });
    for (const n of names) Object.assign(els[n].style, { left: p.boxes[n].x + 'px', top: p.boxes[n].y + 'px', width: p.boxes[n].w + 'px' });
    for (const l of lines) {
      if (!l.points) continue;
      const q = l.points.map(a => a.slice()), e = q[q.length - 1], b = q[q.length - 2], dx = Math.sign(e[0] - b[0]), dy = Math.sign(e[1] - b[1]);
      const tip = [e[0] - dx, e[1] - dy];
      e[0] -= dx * 8; e[1] -= dy * 8;
      let d = `M${q[0]}`;
      for (let i = 1; i < q.length - 1; i++) {
        const [a, m, z] = [q[i - 1], q[i], q[i + 1]], r = Math.min(8, Math.hypot(a[0] - m[0], a[1] - m[1]) / 2, Math.hypot(z[0] - m[0], z[1] - m[1]) / 2);
        const on = t => [m[0] + Math.sign(t[0] - m[0]) * r, m[1] + Math.sign(t[1] - m[1]) * r];
        d += `L${on(a)}Q${m} ${on(z)}`;
      }
      d += `L${e}`;
      const g = document.createElementNS(svg.namespaceURI, 'g'), path = document.createElementNS(svg.namespaceURI, 'path'), head = document.createElementNS(svg.namespaceURI, 'path');
      g.setAttribute('class', `line ${l.kind}`);
      path.setAttribute('d', d); path.dataset.line = `${l.from}>${l.to}`;
      head.setAttribute('class', 'tip'); head.setAttribute('d', `M${tip}L${tip[0] - dx * 9 - dy * 5},${tip[1] - dy * 9 - dx * 5}L${tip[0] - dx * 9 + dy * 5},${tip[1] - dy * 9 + dx * 5}Z`);
      g.append(path, head); svg.append(g);
      if (l.el && l.at) Object.assign(l.el.style, { left: l.at.x + 'px', top: l.at.y + 'px' });
    }
  }

  function all() {
    const wide = stage.parentElement.clientWidth, room = {}, most = { x: 130, y: 90, s: 60, e: 60, t: 60, b: 60 };
    const attempt = room => {
      const p = place(wide, room), sides = ways(p), need = label(p, wide);
      const faults = sides.size * 2 + lines.filter(l => !l.points).length * 9 + lines.filter(l => l.say && l.points && l.at.bad > 50).length * 2;
      return { faults, p, sides, need, room: { ...room }, lines: lines.map(l => [l.points, l.at]) };
    };
    let best = null;
    for (const l of lines) l.wide = false;
    for (let turn = 0; turn < 9; turn++) {                       // draw, see where it is too tight, give room there, draw again; the best one stays
      const now = attempt(room), { sides, need } = now, before = JSON.stringify(room);
      if (!best || now.faults < best.faults) best = now;
      if (!now.faults) break;
      for (const g of sides) if (!/^x/.test(g) || wide >= 600 || now.p.width > 96) need[g] = Math.max(need[g] || 0, TRACK + 1);
      for (const g in need) if (g !== 'again') room[g] = Math.min((room[g] || 0) + need[g], most[g[0]]);
      if (JSON.stringify(room) === before && (!need.again || turn > 5)) break;
    }
    for (const g in best.room) {                                 // room that was given and is not needed after all
      const { [g]: gone, ...less } = best.room, now = attempt(less);
      if (now.faults <= best.faults) best = now;
    }
    const p = best.p;
    lines.forEach((l, i) => { [l.points, l.at] = best.lines[i]; });
    draw(p);
    document.documentElement.dataset.drawn = wide;
  }
  let timer;
  addEventListener('resize', () => { clearTimeout(timer); timer = setTimeout(all, 60); });
  document.fonts.ready.then(all);
})();
