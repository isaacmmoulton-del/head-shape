// Turns a grey picture into a pencil drawing made of actual strokes.
// 1. Work out which way every edge and lock of hair runs.  2. Draw clean lines along those directions.
// 3. Shade with separate pencil strokes that follow the form. No grey photo is left underneath.
function boxBlur(src, w, h, r, passes = 3) {
  let a = Float32Array.from(src), b = new Float32Array(a.length);
  for (let pass = 0; pass < passes; pass++) for (const across of [true, false]) {
    const len = across ? w : h, rows = across ? h : w, step = across ? 1 : w, next = across ? w : 1, k = 1 / (2 * r + 1);
    for (let q = 0; q < rows; q++) {
      const o = q * next, last = o + (len - 1) * step; let sum = a[o] * r;
      for (let i = 0; i <= r; i++) sum += a[Math.min(last, o + i * step)];
      for (let i = 0; i < len; i++) {
        b[o + i * step] = sum * k;
        sum += a[i + r + 1 < len ? o + (i + r + 1) * step : last] - a[i - r > 0 ? o + (i - r) * step : o];
      }
    }
    [a, b] = [b, a];
  }
  return a;
}
// grey: 0 black to 1 white. o: { line, shade, dark } strengths. Returns ink: 0 bare paper to 1 full pencil.
function sketch(grey, w, h, o = {}) {
  const n = w * h, { line = 1, shade = 1, from = .72, mask = null } = o, at = (a, x, y) => a[(y < 0 ? 0 : y >= h ? h - 1 : y) * w + (x < 0 ? 0 : x >= w ? w - 1 : x)];
  const g = boxBlur(grey, w, h, 1, 1), xx = new Float32Array(n), yy = new Float32Array(n), xy = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const gx = at(g, x + 1, y - 1) + 2 * at(g, x + 1, y) + at(g, x + 1, y + 1) - at(g, x - 1, y - 1) - 2 * at(g, x - 1, y) - at(g, x - 1, y + 1);
    const gy = at(g, x - 1, y + 1) + 2 * at(g, x, y + 1) + at(g, x + 1, y + 1) - at(g, x - 1, y - 1) - 2 * at(g, x, y - 1) - at(g, x + 1, y - 1), i = y * w + x;
    xx[i] = gx * gx; yy[i] = gy * gy; xy[i] = gx * gy;
  }
  const A = boxBlur(xx, w, h, 3, 2), B = boxBlur(yy, w, h, 3, 2), C = boxBlur(xy, w, h, 3, 2), dx = new Float32Array(n), dy = new Float32Array(n), hx = new Float32Array(n), hy = new Float32Array(n), form = new Float32Array(n);
  const slantX = Math.cos(-.95), slantY = Math.sin(-.95);     // the hand's natural hatching angle, used where there is no form to follow
  for (let i = 0; i < n; i++) {
    const t = .5 * Math.atan2(2 * C[i], A[i] - B[i]) + Math.PI / 2, d = Math.hypot(A[i] - B[i], 2 * C[i]), s = A[i] + B[i];
    dx[i] = Math.cos(t); dy[i] = Math.sin(t);
    const f = form[i] = Math.min(1, (d / (s + 1e-5)) * Math.min(1, s * 12)), k = dx[i] * slantX + dy[i] * slantY < 0 ? -1 : 1;
    const m = Math.max(0, Math.min(1, (f - .1) * 4)); let X = slantX * (1 - m) + dx[i] * k * m, Y = slantY * (1 - m) + dy[i] * k * m; const l = Math.hypot(X, Y) || 1;
    hx[i] = X / l; hy[i] = Y / l;
  }
  // follow a direction field both ways from each pixel, averaging a picture along the way
  const along = (src, vx, vy, reach, ox = 1, oy = 0) => {
    const out = new Float32Array(n);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      let sum = src[y * w + x], c = 1;
      for (const sg of [1, -1]) { let px = x, py = y, lx = 0, ly = 0;
        for (let s = 0; s < reach; s++) {
          const i = (py | 0) * w + (px | 0); let ux = vx[i] * ox - vy[i] * oy, uy = vx[i] * oy + vy[i] * ox;
          if (s ? ux * lx + uy * ly < 0 : sg < 0) { ux = -ux; uy = -uy; }
          px += ux; py += uy; lx = ux; ly = uy;
          if (px < 0 || py < 0 || px >= w || py >= h) break;
          sum += src[(py | 0) * w + (px | 0)]; c++;
        } }
      out[y * w + x] = sum / c;
    }
    return out;
  };
  const fine = boxBlur(g, w, h, 1, 2), wide = boxBlur(g, w, h, 3, 2), big = boxBlur(g, w, h, 7, 2), dog = new Float32Array(n), dog2 = new Float32Array(n);
  for (let i = 0; i < n; i++) { dog[i] = fine[i] - wide[i]; dog2[i] = wide[i] - big[i]; }
  const L1 = along(dog, dx, dy, 7), L2 = along(dog2, dx, dy, 9), tone = boxBlur(g, w, h, 2, 2);
  let seed = 9; const rand = () => (seed = seed * 16807 % 2147483647) / 2147483647, noise = () => { const a = new Float32Array(n); for (let i = 0; i < n; i++) a[i] = rand(); return a; };
  const spread = a => { let m = 0, v = 0; for (const x of a) m += x; m /= n; for (const x of a) v += (x - m) ** 2; v = Math.sqrt(v / n); for (let i = 0; i < n; i++) a[i] = (a[i] - m) / v; return a; };
  const S1 = spread(along(boxBlur(noise(), w, h, 1, 1), hx, hy, 16)), S2 = spread(along(boxBlur(noise(), w, h, 1, 1), hx, hy, 12, Math.cos(.5), Math.sin(.5))), grain = noise(), ink = new Float32Array(n);
  const soft = (v, a, b) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
  for (let i = 0; i < n; i++) {
    const lines = Math.min(1, soft(-L1[i], .006, .045) * .9 + soft(-L2[i], .014, .08) * .32) * line;
    const d = Math.max(0, (from - tone[i]) / from), lit = soft(L1[i], .008, .05);                                 // d: how dark it should get
    const c1 = -2.2 + Math.min(d, .62) * 4.7, c2 = -3.2 + Math.min(d, .75) * 3.7;                                                                  // darker means more strokes, then crossing strokes
    let s = soft(c1 - S1[i], -.35, .55) * (d > .02 ? .26 + d * .42 : 0) + soft(c2 - S2[i], -.35, .55) * d * .4;
    s *= shade * (1 - lit * .75);
    let v = 1 - (1 - lines * .92) * (1 - Math.min(.92, s)); v *= .95 + grain[i] * .1; ink[i] = Math.max(0, Math.min(1, v)) * (mask ? mask[i] : 1);
  }
  return ink;
}
if (typeof module !== 'undefined') module.exports = { sketch, boxBlur };
