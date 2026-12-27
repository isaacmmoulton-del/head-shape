// Turns 468 face points into four proportions, then picks the nearest face shape.
// Everything runs on the phone. There is no upload code anywhere in this app.

const LINES = { length: [10, 152], forehead: [21, 251], cheek: [234, 454], jaw: [172, 397], chin: [150, 379] };

// "Average" face and how much people vary. STARTING GUESSES: tune these on real clients.
const MID  = { length: 1.153, forehead: .925, jaw: .775, chin: .531 };
const VARY = { length: .07,   forehead: .025, jaw: .035, chin: .035 };
// Each shape, in steps away from average.
const TYPICAL = {
  oval:     { length: .5,  forehead: 0,    jaw: -.3,  chin: -.2 },
  round:    { length: -1,  forehead: .2,   jaw: 0,    chin: .2 },
  square:   { length: -.6, forehead: .4,   jaw: 1.3,  chin: 1 },
  oblong:   { length: 2,   forehead: 0,    jaw: .3,   chin: .2 },
  heart:    { length: .2,  forehead: 1,    jaw: -1.1, chin: -1.1 },
  diamond:  { length: .5,  forehead: -1.1, jaw: -1,   chin: -1 },
  triangle: { length: 0,   forehead: -1.1, jaw: 1.1,  chin: .8 },
};

let mesh, onMesh;
function loadEngine() {
  mesh = new FaceMesh({ locateFile: f => 'vendor/' + f });
  mesh.setOptions({ maxNumFaces: 2, refineLandmarks: false, minDetectionConfidence: .5 });
  mesh.onResults(r => onMesh && onMesh(r.multiFaceLandmarks || []));
  const c = document.createElement('canvas'); c.width = c.height = 128;
  c.getContext('2d').fillRect(0, 0, 128, 128);
  return mesh.initialize().then(() => findFaces(c));      // warm up, so the first client is quick
}
async function findFaces(canvas) {
  mesh.reset();            // forget the last picture, or the last client's face leaks into this one
  let out = []; onMesh = f => out = f;
  await mesh.send({ image: canvas });
  return out;
}

function nearest(ratio) {
  const dist = Object.entries(TYPICAL).map(([k, v]) => [k,
    Math.hypot(...Object.keys(v).map(m => (ratio[m] - MID[m]) / VARY[m] - v[m]))]).sort((x, y) => x[1] - y[1]);
  return { shape: dist[0][0], next: dist[1][0], close: dist[1][1] - dist[0][1] < .5 };
}

function measure(points, w, h) {
  const p = points.map(q => [q.x * w, q.y * h, q.z * w]);
  const d = ([a, b]) => Math.hypot(...p[a].map((v, i) => v - p[b][i]));
  const cheek = d(LINES.cheek), ratio = {};
  for (const k in MID) ratio[k] = d(LINES[k]) / cheek;
  const deg = 180 / Math.PI, a = p[234], b = p[454], t = p[10], c = p[152];
  const turn = Math.abs(Math.atan2(b[2] - a[2], Math.hypot(b[0] - a[0], b[1] - a[1])) * deg);
  const nod = Math.abs(Math.atan2(c[2] - t[2], Math.hypot(c[0] - t[0], c[1] - t[1])) * deg);
  return { ratio, turn, nod, cheek, ...nearest(ratio) };
}

// A tilted head throws the numbers out. So: level the picture, read it, read its mirror
// image too, and average the two.
async function readFace(src, f) {
  const W = src.width, H = src.height, [a, b, m] = [f[234], f[454], f[1]];
  const roll = Math.atan2((b.y - a.y) * H, (b.x - a.x) * W), size = Math.hypot((b.x - a.x) * W, (b.y - a.y) * H) * 2.6;
  const c = document.createElement('canvas'); c.width = c.height = 640;
  const reads = [];
  for (const flip of [1, -1]) {
    const g = c.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#888'; g.fillRect(0, 0, 640, 640);
    g.translate(320, 320); g.scale(flip * 640 / size, 640 / size); g.rotate(-roll); g.translate(-m.x * W, -m.y * H);
    g.drawImage(src, 0, 0);
    const [r] = await findFaces(c);
    if (r) reads.push(measure(r, 640, 640));
  }
  c.width = c.height = 0;
  if (!reads.length) return measure(f, W, H);
  const avg = k => reads.reduce((t, r) => t + k(r), 0) / reads.length, ratio = {};
  for (const k in MID) ratio[k] = avg(r => r.ratio[k]);
  return { ratio, turn: avg(r => r.turn), nod: avg(r => r.nod), cheek: size / 2.6, ...nearest(ratio) };
}

// ---- Side and back photos ----
// The face reader only knows faces from the front, so the barber taps a few spots and we measure those.
// Points are [x, y] on the picture, or null for "can't see it". LIMITS ARE STARTING GUESSES: tune on real clients.
const TAPS = {
  side: [['hairline', 'where the hair starts on the forehead'], ['brow', 'the brow, front-most point'], ['chin', 'the tip of the chin'],
    ['ear', 'the ear hole'], ['back', 'the back of the head, furthest point (feel through the hair)']],
  back: [['left', 'left side of the head, widest point above the ear'], ['right', 'right side of the head, widest point above the ear'],
    ['earL', 'outer edge of the left ear'], ['earR', 'outer edge of the right ear'], ['nape', 'middle of the neck, at the hairline']],
};
const LIMITS = { flatback: .82, slope: 24, chin: .24, ears: .15, uneven: 1.18 };
function measureView(view, p) {
  const found = [], seen = [];
  const test = (need, flag, value) => { if (need.every(k => p[k])) { seen.push(flag); if (value()) found.push(flag); } };
  if (view === 'side') {
    const face = p.brow && p.ear ? p.brow[0] - p.ear[0] : 0, dir = Math.sign(face) || 1;                       // works facing left or right
    test(['brow', 'ear', 'back'], 'flatback', () => (p.ear[0] - p.back[0]) * dir / Math.abs(face) < LIMITS.flatback);
    test(['brow', 'ear', 'hairline'], 'slope', () => Math.atan2((p.brow[0] - p.hairline[0]) * dir, p.brow[1] - p.hairline[1]) * 180 / Math.PI > LIMITS.slope);
    test(['brow', 'ear', 'chin'], 'chin', () => (p.brow[0] - p.chin[0]) * dir / Math.abs(face) > LIMITS.chin);
  } else {
    test(['left', 'right', 'earL', 'earR'], 'ears', () => ((p.earR[0] - p.earL[0]) - (p.right[0] - p.left[0])) / 2 / (p.right[0] - p.left[0]) > LIMITS.ears);
    test(['left', 'right', 'nape'], 'uneven', () => { const a = Math.abs(p.nape[0] - p.left[0]), b = Math.abs(p.right[0] - p.nape[0]); return Math.max(a, b) / Math.max(1, Math.min(a, b)) > LIMITS.uneven; });
  }
  return { found, seen };
}
