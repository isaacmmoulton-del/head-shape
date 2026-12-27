// One plain line for each cut, so a client who doesn't know the name still gets it.
// The sketches live in the cuts folder: <name>-<f or m>-<f front or s side>.webp. To replace one, save a new picture under the same name.
const WHAT = {
  "Textured crop": "Short and choppy, pushed forward over the forehead.",
  "French crop": "Very short, with a straight blunt fringe.",
  "Classic side part": "Neat and combed over from a line on one side.",
  "Pompadour fade": "Big swept-up volume at the front, tight at the sides.",
  "Short quiff": "Short sides, front flicked up and slightly messy.",
  "Crew cut": "Short and tidy all over, a touch longer at the front.",
  "Buzz cut": "Clippered to one very short length all over.",
  "Ivy League": "A crew cut with just enough length to comb to the side.",
  "Mid-length layers": "Longer hair in loose layers, over the ears.",
  "Curtain fringe": "Parted in the middle, falling to each side like curtains.",
  "Textured fringe, low taper": "Messy fringe to the eyebrows, soft natural sides.",
  "Curly top, mid fade": "Curls kept on top, sides faded short.",
  "Curly top, low taper": "Full natural curls, only the edges cleaned up.",
  "High top fade": "Tall and shaped on top, sides taken right down.",
  "Waves, low taper": "Very short, brushed into ripples, with a crisp hairline.",
  "Rounded afro, tapered": "Full rounded natural shape, tidy at the edges.",
  "Faux hawk": "Short sides, with the middle pushed up into a soft ridge.",
  "Long layers": "Shoulder length, worn loose with soft layers.",
  "Slick back undercut": "Long on top combed straight back, sides shaved short.",
  "Bixie": "Between a pixie and a bob. Short, choppy and soft.",
  "Chin-length bob": "A clean bob that ends at the chin.",
  "French bob with fringe": "Short bob above the jaw, with a full fringe.",
  "Rounded curly bob": "Full round curls, ending around the jaw.",
  "Lob": "A long bob that sits on the collarbone.",
  "Shag": "Choppy layers all over with a broken fringe.",
  "Butterfly layers": "Long hair with short, bouncy layers around the face.",
  "Curtain bangs, long hair": "Keep the length, add a fringe that splits in the middle.",
  "Full fringe, long hair": "Keep the length, add a full fringe at the brow.",
  "Side-swept long waves": "Long waves with a deep side part.",
  "Long, one length": "Long and sleek, one clean line, no layers.",
  "Long layered curls": "Long natural curls with layers for lift.",
  "Pixie cut": "Short and soft, longer on top, swept to one side.",
  "Undercut pixie": "Clippered underneath, long and swept across on top.",
  "Tapered natural": "Short natural coils, fuller on top, tapered at the sides.",
  "Modern mullet": "Short at the sides, longer and loose at the back.",
  "Burst fade mohawk": "A tall strip down the middle, faded around the ears.",
  "Comb over fade": "Combed across from a side part, sides faded to skin.",
  "Edgar": "Straight blunt fringe, with a high fade all round.",
  "Two block": "Long and loose on top, falling over short sides.",
  "Flat top": "Stands straight up and cut level, like a box.",
  "Swept-back flow": "Medium length, pushed back off the face.",
  "Skin fade buzz": "Very short on top, faded down to bare skin."
};
const slug = name => name.toLowerCase().replace(/[^a-z]+/g, '-').replace(/^-|-$/g, '');
const ONLY_F = ['bixie', 'butterfly-layers', 'chin-length-bob', 'curtain-bangs-long-hair', 'french-bob-with-fringe', 'full-fringe-long-hair', 'lob', 'long-layered-curls', 'long-one-length', 'pixie-cut', 'rounded-curly-bob', 'side-swept-long-waves', 'undercut-pixie'];
const src = key => self.PICS?.[key] || `cuts/${key}.webp`;
function picture(name, who, lazy) {                         // lazy: only load the picture when it is nearly on screen
  const n = slug(name), w = ONLY_F.includes(n) ? 'f' : who || 'm', l = lazy ? 'loading="lazy" ' : '';
  return `<div class="pic"><img ${l}src="${src(`${n}-${w}-f`)}" width="600" height="733" alt="Pencil sketch of the ${name.toLowerCase()}, front"><img ${l}src="${src(`${n}-${w}-s`)}" width="600" height="733" alt="Pencil sketch of the ${name.toLowerCase()}, side"><div><button aria-pressed="true">Front</button><button aria-pressed="false">Side</button></div></div>`;
}

// ---- The client's photo as a pencil sketch ----  (the drawing itself is done in sketch.js)
function pencil(canvas, cx, cy, rx, ry) {                    // the oval that stays; outside it the pencil trails off to bare paper
  const w = canvas.width, h = canvas.height, g = canvas.getContext('2d'), img = g.getImageData(0, 0, w, h), px = img.data, n = w * h, grey = new Float32Array(n);
  for (let i = 0; i < n; i++) grey[i] = (px[i * 4] * .35 + px[i * 4 + 1] * .55 + px[i * 4 + 2] * .1) / 255;
  const local = []; for (let y = Math.max(0, cy - ry * .6) | 0; y < Math.min(h, cy + ry * .6); y += 6) for (let x = Math.max(0, cx - rx * .6) | 0; x < Math.min(w, cx + rx * .6); x += 6) local.push(grey[y * w + x]);
  local.sort((a, b) => a - b); const lo = local[local.length * .02 | 0], hi = Math.max(lo + .12, local[local.length * .95 | 0]);
  for (let i = 0; i < n; i++) grey[i] = Math.max(0, Math.min(1, (grey[i] - lo) / (hi - lo)));   // even out dark or bright photos
  const ink = sketch(grey, w, h, { line: 1, shade: .95, from: .66 });
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, wob = Math.sin((x * .8 + y) * .11) * .03 + Math.sin((x - y * .6) * .37) * .02, d = Math.hypot((x - cx) / rx, (y - cy) / ry) + wob, keep = Math.max(0, Math.min(1, (1.03 - d) / .16)), k = ink[i] * keep;
    px[i * 4] = 251 - 217 * k; px[i * 4 + 1] = 249 - 217 * k; px[i * 4 + 2] = 245 - 207 * k; px[i * 4 + 3] = 255;
  }
  g.putImageData(img, 0, 0);
}
