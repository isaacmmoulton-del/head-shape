// Saves the whole app on the phone so it opens with no internet.
// When you change any file, change this number, or phones will keep the old version.
const VERSION = 'headshape-11';
const V = 'vendor/', M = V + 'face_mesh';
const FILES = ['./', 'index.html', 'style.css', 'concrete.webp', 'fonts/archivo.woff2', 'cuts.js', 'analyse.js', 'draw.js', 'sketch.js', 'app.js', 'manifest.webmanifest',
  'icon-180.png', 'icon-512.png', M + '.js', M + '.binarypb', M + '_solution_packed_assets.data',
  M + '_solution_packed_assets_loader.js', M + '_solution_simd_wasm_bin.js', M + '_solution_simd_wasm_bin.wasm'];
// The haircut sketches, listed in cuts-list.js.
importScripts('cuts-list.js');
FILES.push('cuts-list.js', ...PICTURES.map(p => 'cuts/' + p + '.webp'));
self.addEventListener('install', e => e.waitUntil(
  caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('headshape-') && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(VERSION).then(async c => {
    const hit = await c.match(e.request, { ignoreSearch: true });
    if (hit) return hit;
    const r = await fetch(e.request);
    if (r.ok) c.put(e.request, r.clone());
    return r;
  }));
});
