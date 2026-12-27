const $ = id => document.getElementById(id);
const VIEWS = { front: 'Front', side: 'Side', back: 'Back' };
const fresh = () => ({ who: null, style: 'barber', keep: 'no', shape: null, read: null, hair: 'straight', len: 2, upkeep: 'any', flags: new Set(), views: {}, open: false, all: false });
let S = fresh(), engine, job = 0;

// Draws a head outline from widths, so every shape comes from the same few numbers.
const OUTLINE = { oval: [31, 35, 30, 17, 102], round: [34, 40, 36, 22, 90], square: [37, 38, 37, 26, 92], oblong: [30, 32, 30, 19, 114],
  heart: [38, 37, 27, 12, 99], diamond: [27, 38, 29, 14, 101], triangle: [28, 34, 37, 25, 95] };
function head(shape, who) {
  const o = OUTLINE[shape], fine = who === 'f' ? 1 : 0, [f, c, j, ch, h] = [o[0], o[1], o[2] - 3 * fine, o[3] - 4 * fine, o[4]], t = 60 - h / 2, y = k => t + h * k, x = v => 50 + v;
  const side = s => [[f * s, .24], [c * s, .48], [j * s, .76], [ch * s, .95]].map(([a, k]) => [x(a), y(k)]);
  const pts = [[50, t], [x(f * .72), y(.07)], ...side(1), [50, y(1)], ...side(-1).reverse(), [x(-f * .72), y(.07)]], n = pts.length;
  let d = `M${pts[0]}`;
  pts.forEach((p, i) => {                                   // smooth closed curve through the points
    const a = pts[(i - 1 + n) % n], b = pts[(i + 1) % n], c2 = pts[(i + 2) % n];
    d += `C${p[0] + (b[0] - a[0]) / 6},${p[1] + (b[1] - a[1]) / 6} ${b[0] - (c2[0] - p[0]) / 6},${b[1] - (c2[1] - p[1]) / 6} ${b}`;
  });
  return d + 'Z';
}
function chips(id, options, isOn, tap) {
  $(id).innerHTML = Object.entries(options).map(([k, v]) =>
    `<button data-k="${k}" aria-pressed="${isOn(k)}">${id === 'shapes' ? `<svg viewBox="5 0 90 120"><path d="${head(k)}"/></svg>` : ''}${v.name || v}</button>`).join('');
  $(id).onclick = e => { const b = e.target.closest('button'); if (b) { tap(b.dataset.k); render(); $(id).querySelector(`[data-k="${b.dataset.k}"]`)?.focus({ preventScroll: true }); } };
}
const cap = s => s[0].toUpperCase() + s.slice(1), say = t => $('status').textContent = t;
let shown = '';
const canvasOf = v => $('shot-' + v);

// Picking who is in the chair sets sensible starting points. All of them can be changed afterwards.
function setWho(k) {
  if (S.who === k) return;
  S.who = k;
  Object.assign(S, k === 'f' ? { style: 'salon', keep: 'yes', len: 5 } : { style: 'barber', keep: 'no', len: 2 });
}

function render() {
  $('start').hidden = S.open; $('result').hidden = !S.open; $('again').hidden = !S.who;
  // The two posters on the first screen are the choice itself.
  $('who').innerHTML = Object.entries({ f: 'butterfly-layers-f-f', m: 'slick-back-undercut-m-f' }).map(([k, p]) =>
    `<button data-k="${k}" aria-pressed="${S.who === k}"><img src="${src(p)}" alt="" width="600" height="733"><span>${WHO[k]}</span></button>`).join('');
  $('who').onclick = e => { const b = e.target.closest('button'); if (b) { setWho(b.dataset.k); render(); $('ask').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } };
  $('who').classList.toggle('picked', !!S.who); $('ask').hidden = !S.who;
  (S.open ? $('shots-result') : $('shots-start')).append($('shots'));
  for (const v in VIEWS) { const on = !!S.views[v] || (v === 'front' && !!S.read); canvasOf(v).hidden = !on; $('tile-' + v).classList.toggle('done', on); $('note-' + v).textContent = on ? 'Retake' : v === 'front' ? 'Add photo' : 'Optional'; }
  $('go').textContent = S.read || S.shape ? 'See the cuts' : 'No photo, pick by eye'; $('go').className = S.read ? 'btn solid' : 'btn';
  if (!S.open) return;
  const pc = $('portrait'), fc = canvasOf('front');
  pc.hidden = !S.read; if (S.read && fc.width) { pc.width = fc.width; pc.height = fc.height; pc.getContext('2d').drawImage(fc, 0, 0); }
  const sh = SHAPES[S.shape], r = S.read;
  $('shapeName').textContent = sh.name; $('goal').textContent = (S.style === 'salon' && SALON_GOAL[S.shape]) || sh.goal;
  $('kind').textContent = !r ? 'Picked by eye' : S.shape !== r.shape ? `Changed by you (photo read ${SHAPES[r.shape].name.toLowerCase()})`
    : r.close ? `Close call with ${SHAPES[r.next].name.toLowerCase()}` : 'Face shape';
  const bad = r && (r.turn > 12 ? 'Head is turned.' : r.nod > 20 ? 'Chin is too high or low.' : r.cheek < 110 ? 'Face is small in the photo.' : '');
  $('warn').hidden = !bad; $('warn').textContent = bad ? bad + ' Retake the front photo for a better read.' : '';
  chips('who2', WHO, k => k === S.who, setWho);
  chips('style', STYLE, k => k === S.style, k => { S.style = k; if (k === 'barber') S.keep = 'no'; });
  chips('shapes', SHAPES, k => k === S.shape, k => S.shape = k);
  chips('hair', HAIR, k => k === S.hair, k => S.hair = k);
  chips('len', LENGTH, k => +k === S.len, k => S.len = +k);
  $('keepBox').hidden = S.style === 'barber';
  chips('keep', KEEP, k => k === S.keep, k => S.keep = k);
  chips('upkeep', UPKEEP, k => k === S.upkeep, k => S.upkeep = k);
  for (const w of ['side', 'back']) {
    chips('flags-' + w, Object.fromEntries(Object.entries(FLAGS).filter(e => e[1].where === w)), k => S.flags.has(k), k => S.flags.has(k) ? S.flags.delete(k) : S.flags.add(k));
    const m = S.views[w];
    $('found-' + w).textContent = !m ? '' : !m.seen.length ? 'Photo added, not measured. Tick what you see.'
      : (m.found.length ? 'Measured from the photo: ' + m.found.map(k => FLAGS[k].name.toLowerCase()).join(', ') + '.' : 'Measured from the photo: nothing unusual.') + ' Change it if you disagree.';
  }
  // Best six first. "See all" adds the rest: the ones that suit this client, then the ones that don't, marked with why.
  const all = scoreCuts(S), every = scoreCuts(S, true), best = all.slice(0, 6), names = new Set(best.map(c => c.name));
  const more = every.filter(c => !names.has(c.name)), top = S.all ? [...best, ...more.filter(c => !c.miss), ...more.filter(c => c.miss)] : best;
  $('count').textContent = S.all ? `All ${top.length} cuts, best first` : `Best ${best.length} of ${every.length} cuts`;
  $('all').textContent = S.all ? 'Best only' : 'See all cuts'; $('all').setAttribute('aria-pressed', S.all);
  const low = all.slice(6).filter(c => c.score < 0 && c.bad).slice(-2);
  const key = top.map(c => c.name).join() + S.who + S.shape + S.hair + S.len + S.all;
  if (key !== shown) {
    shown = key;
    $('cuts').innerHTML = top.map((c, i) => `<article class="cut"><p class="rank">${i || !best.length ? `${i + 1} of ${top.length}` : 'Best match'}<span>${{ salon: 'Salon', barber: 'Barber', both: 'Salon or barber' }[c.style]}</span></p>
      ${picture(c.name, S.who, i > 5)}
      ${c.miss ? `<p class="miss">${c.miss}</p>` : ''}
      <h3>${c.name}</h3>
      <p class="what">${WHAT[c.name] || ''}</p>
      <p><b>Why it works:</b> ${c.good.length ? c.good.join(', and ') + '.' : 'a safe, neutral option.'}</p>
      <dl><dt>Sides</dt><dd>${c.sides}</dd><dt>Top</dt><dd>${c.top}</dd><dt>Finish</dt><dd>${c.finish}</dd><dt>Back in</dt><dd>${c.weeks} weeks</dd></dl>
      ${c.stars.length ? `<p class="seen"><b>Seen on</b></p><ul>${c.stars.map(([who, how, sh]) => `<li>${who}: ${how}${sh === S.shape ? ' <mark>same face shape</mark>' : ''}</li>`).join('')}</ul>` : ''}</article>`).join('')
      || '<article class="cut"><h3>No match</h3><p>No cuts fit those answers. In Adjust, try "Both" or a longer length.</p></article>';
    $('cuts').scrollLeft = 0;
  }
  $('tips').textContent = [...S.flags].map(k => FLAGS[k].tip).join('\n');
  requestAnimationFrame(ends);
  $('avoid').textContent = low.length ? 'Go easy on: ' + low.map(c => `${c.name.toLowerCase()} (${c.bad})`).join(', ') + '.' : '';
}

async function usePhoto(view, file) {
  if (!file) return;
  const mine = ++job, url = URL.createObjectURL(file);
  try {
    say(view === 'front' ? 'Reading the face…' : 'Drawing the photo…');
    if (view === 'front') await engine;
    const img = new Image(); img.src = url; await img.decode();
    if (mine !== job) return;
    const k = Math.min(1, 1400 / Math.max(img.naturalWidth, img.naturalHeight)), full = document.createElement('canvas');
    full.width = img.naturalWidth * k; full.height = img.naturalHeight * k;
    full.getContext('2d').drawImage(img, 0, 0, full.width, full.height);
    if (view !== 'front') { drawView(view, full); full.width = full.height = 0; say(readyText); return askTaps(view); }
    const faces = await findFaces(full);
    if (mine !== job) return;
    if (!faces.length) return fail('No face found. Get closer, in good light, facing the camera.');
    const size = f => Math.abs(f[454].x - f[234].x), f = faces.sort((a, b) => size(b) - size(a))[0], read = await readFace(full, f);
    if (mine !== job) return;
    S.read = read; S.shape = read.shape;
    drawFace(full, f); full.width = full.height = 0;
    say('Front done: ' + SHAPES[read.shape].name.toLowerCase() + ' face. Add the side and back, or see the cuts.'); render();
  } catch (e) { console.error(e); if (mine === job) fail(failed && view === 'front' ? 'Photo reading is not available on this phone. You can still pick the shape by eye.' : 'Could not open that photo. Try another one.'); }
  finally { URL.revokeObjectURL(url); $('in-' + view).value = ''; }
}
function fail(t) { say(t); if (S.open) { $('warn').hidden = false; $('warn').textContent = t; } }

function drawFace(src, f) {                                 // crop to the head and turn it into a pencil portrait
  const W = src.width, H = src.height, xs = f.map(p => p.x * W), ys = f.map(p => p.y * H);
  const l = Math.min(...xs), t = Math.min(...ys), w = Math.max(...xs) - l, h = Math.max(...ys) - t;
  const x0 = l - w * .4, y0 = t - h * .5, cw = w * 1.8, chh = h * 1.8, c = canvasOf('front'), k = 660 / cw;
  c.width = 660; c.height = chh * k;
  const g = c.getContext('2d', { willReadFrequently: true }); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
  g.imageSmoothingQuality = 'high'; g.drawImage(src, -x0 * k, -y0 * k, W * k, H * k);
  pencil(c, 330, c.height * .5, 325, c.height * .5);
}
function drawView(view, src) {                              // side and back: the middle of the photo, as a pencil drawing
  const c = canvasOf(view), W = src.width, H = src.height, cw = Math.min(W, H * .8), ch = cw * 1.25;
  c.width = 660; c.height = 825;
  const g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high';
  g.drawImage(src, (W - cw) / 2, (H - ch) / 2, cw, ch, 0, 0, 660, 825);
  pencil(c, 330, 412, 430, 530);
}

// ---- Tapping the spots on a side or back photo ----
let T = null;
function askTaps(view) { T = { view, at: 0, p: {} }; S.views[view] = { found: [], seen: [] }; render(); $('taps').showModal(); showTap(); }
function showTap() {
  const list = TAPS[T.view], done = T.at >= list.length, c = $('tapPic'), src = canvasOf(T.view), g = c.getContext('2d');
  c.width = src.width; c.height = src.height; g.drawImage(src, 0, 0);
  list.forEach(([k], i) => { const p = T.p[k]; if (!p) return; g.fillStyle = '#fff'; g.beginPath(); g.arc(...p, 17, 0, 7); g.fill(); g.fillStyle = '#2340ff'; g.beginPath(); g.arc(...p, 12, 0, 7); g.fill(); });
  const m = measureView(T.view, T.p);
  $('tapAsk').textContent = done ? (m.found.length ? 'Found: ' + m.found.map(k => FLAGS[k].name.toLowerCase()).join(', ') + '.' : m.seen.length ? 'Nothing unusual found.' : 'Not enough spots to measure. You can still tick what you see.') : 'Tap ' + list[T.at][1] + '.';
  $('tapCount').textContent = done ? 'All done' : `${VIEWS[T.view]} photo, spot ${T.at + 1} of ${list.length}`;
  $('tapUndo').disabled = !T.at; $('tapSkip').hidden = done; $('tapOk').hidden = !done;
}
function putTap(p) { const list = TAPS[T.view]; if (T.at < list.length) { T.p[list[T.at][0]] = p; T.at++; showTap(); } }
$('tapPic').onclick = e => { const b = e.target.getBoundingClientRect(); putTap([(e.clientX - b.left) / b.width * e.target.width, (e.clientY - b.top) / b.height * e.target.height]); };
$('tapSkip').onclick = () => putTap(null);
$('tapUndo').onclick = () => { T.at--; delete T.p[TAPS[T.view][T.at][0]]; showTap(); };
$('tapOk').onclick = () => $('taps').close();
$('taps').onclose = () => {                                 // also runs if it is closed early: whatever was tapped still counts
  if (!T) return;
  const m = measureView(T.view, T.p); S.views[T.view] = m;
  for (const k of m.seen) m.found.includes(k) ? S.flags.add(k) : S.flags.delete(k);
  say(VIEWS[T.view] + ' done.'); T = null; render();
};

function reset() {
  job++; T = null; S = fresh(); for (const d of ['taps', 'sheet']) if ($(d).open) $(d).close(); shown = '';
  for (const id of ['portrait', 'shot-front', 'shot-side', 'shot-back', 'tapPic']) $(id).width = $(id).height = 0;
  say(readyText); render(); scrollTo(0, 0);
}
for (const v in VIEWS) $('in-' + v).onchange = e => usePhoto(v, e.target.files[0]);
$('go').onclick = () => { job++; S.shape = S.shape || 'oval'; S.open = true; render(); scrollTo(0, 0); $('shapeName').focus({ preventScroll: true }); };
$('again').onclick = reset;
// Swiping, arrows and keys all move the same row of posters.
const calm = matchMedia('(prefers-reduced-motion: reduce)');
// Quick taps add up: each one counts from where the last one was heading.
let goal = null, goalTimer;
const move = d => {
  const c = $('cuts'), cards = [...c.children]; if (!cards.length) return;
  const x = i => Math.min(cards[i].offsetLeft - cards[0].offsetLeft, c.scrollWidth - c.clientWidth);
  const here = goal ?? cards.reduce((b, _, i) => Math.abs(x(i) - c.scrollLeft) < Math.abs(x(b) - c.scrollLeft) ? i : b, 0);
  goal = Math.max(0, Math.min(cards.length - 1, here + d));
  clearTimeout(goalTimer); goalTimer = setTimeout(() => goal = null, 600);
  c.scrollTo({ left: x(goal), behavior: calm.matches ? 'auto' : 'smooth' });
};
const ends = () => { const c = $('cuts'); $('prev').disabled = c.scrollLeft < 8; $('next').disabled = c.scrollLeft + c.clientWidth > c.scrollWidth - 8; };
$('prev').onclick = () => move(-1); $('next').onclick = () => move(1); $('cuts').onscroll = ends;
$('cuts').onkeydown = e => { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); move(e.key === 'ArrowLeft' ? -1 : 1); } };
$('cuts').onclick = e => { const p = e.target.closest('.pic'); if (p) { const side = p.classList.toggle('side'); p.querySelectorAll('button').forEach((b, i) => b.setAttribute('aria-pressed', side === !!i)); } };
$('all').onclick = () => { const c = $('cuts'), x = c.scrollLeft; S.all = !S.all; render(); if (S.all) c.scrollLeft = x; };   // opening the full list keeps your place
$('tune').onclick = () => { $('sheet').showModal(); $('sheet').scrollTop = 0; };
$('sheetOk').onclick = () => $('sheet').close();
$('sheet').onclick = e => { if (e.target === $('sheet')) $('sheet').close(); };
$('sheet').onclose = () => scrollTo({ top: 0 });

let readyText = 'Loading…', failed = false;
const show = t => { if ($('status').textContent === readyText) $('status').textContent = t; readyText = t; };
engine = loadEngine();
const saved = 'serviceWorker' in navigator && self === top
  ? navigator.serviceWorker.register('sw.js').then(() => navigator.serviceWorker.ready).then(() => true, () => false) : Promise.resolve(false);
engine.then(async () => { show('Ready.'); if (await saved) show('Ready. Saved on this phone, works with no internet.'); },
  e => { console.error(e); failed = true; show('Photo reading could not start. You can still pick the shape by eye.'); });
$('install').hidden = !(self === top && /iPhone|iPad/.test(navigator.userAgent) && !navigator.standalone);
window.claude?.hot?.snapshot?.(() => ({ ...S, views: {}, read: null, flags: [...S.flags] }));
window.claude?.hot?.ready?.(d => { if (d?.who) { S = { ...S, ...d, flags: new Set(d.flags) }; render(); } });
render();

// iPhones ignore the page's own no-zoom setting in Safari, so pinches are stopped here too.
for (const e of ['gesturestart', 'gesturechange']) document.addEventListener(e, x => x.preventDefault(), { passive: false });
