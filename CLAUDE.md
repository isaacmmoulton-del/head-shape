# Head Shape: handover for Claude

A free phone web app for barbers. Pick woman or man, add a front photo (side and back optional), and it suggests cuts for that face shape, with pencil sketches to show the client.

The owner is not a programmer. Use plain, short words, do the steps for them where you can, and say exactly what to click when you can't.

## Rules that stay fixed

- **Everything in this folder is public.** Never add client photos, names, or anything private.
- **Photos never leave the phone.** No uploads, no analytics, no outside scripts. The security line at the top of `index.html` blocks them; keep it.
- **It must work with no internet,** on iPhone (Safari, added to the home screen) and Android.
- **Free only.** Plain HTML, CSS and JavaScript, no build step, hosted on GitHub Pages from `main`.
- **Look:** raw concrete, black, white paper cards, one cobalt blue, wide bold lettering. Edgy and Melbourne. **No Japanese references.**
- **Drawings:** like an artist's pencil portrait, with defined facial lines. The three women and the man are invented. Never draw a real person's face; celebrities appear as words only ("Seen on").
- Women's hair needs movement and a trimmed shape, not a filled block.
- Every cut is marked woman, man or either, and barber, salon or both.
- Fast taps must not zoom the page.

## Every time something changes

1. Put the number up by one in `VERSION` in `sw.js`, or phones keep the old version.
2. Commit to `main` and push. The site updates in a minute or two: https://isaacmmoulton-del.github.io/head-shape/
3. On a phone: open the app on wifi, wait, close it fully, open it again.

New pictures also need their names in `cuts-list.js`. `README.md` says what each file does.

## Where things are up to

- 42 cuts, 126 pictures (front and side), all with the new faces. Women are offered 34, men 41. For 12 of the men's the picture is still a woman.
- The notes for the 8 newest men's cuts (end of the list in `cuts.js`) are a best guess. A barber has not checked them.
- **The face sketches are not final.** Barber feedback on the shape of each cut is the next input.
- Not yet tested properly: front, side and back photos on a real iPhone, and adding the app through Chrome on an iPhone.
- Idea waiting: match the colours to photos of a real shop.

## Redrawing a haircut (`tools/drawing`)

The pictures are 3D heads with strand hair, drawn with a pencil filter (`sketch.js` in the main folder).

- Needs Python 3.13 with `pip install bpy numpy scipy pillow cairocffi opencv-python`, and Node.
- Head data (free, CC0): `git clone --depth 1 https://github.com/makehumancommunity/makehuman tools/drawing/makehuman`, or set `MAKEHUMAN_DATA` to its `makehuman/data` folder.
- Run from `tools/drawing`: `python real7.py mei "Chin-length bob" out`. First word: `ada`, `mei`, `zuri` or `male`. `all7.py` lists who wears which cut and redraws everything (about an hour).
- **Run one at a time.** Each run uses about 3 GB of memory.
- `faces.py`: the three women. `wom.py`: long and mid-length cuts. `cuts3.py`: short cuts. `real7.py`: pencil lines and shading. `mens.py`: 8 more men's cuts, run as `mens.py "Edgar" out`; `fade=` there thins hair into skin.
- To put a picture in the app: greyscale, 600 x 733, brightness x 255/247 so the paper turns white, WebP quality 58, saved as `cuts/<cut-name>-<f or m>-<f or s>.webp` (last letter: front or side).
- **Windows:** works (tried with `mei`, "Chin-length bob", front and side, about a minute). Also `pip install pycairo`, because `cairocffi` has no cairo library there. On the owner's computer it is all in `tools/drawing/.venv` (Git ignores it), so from `tools/drawing` run `.venv\Scripts\python.exe real7.py mei "Chin-length bob" out`.

## Tests (`tools/tests`)

Need Node, `npm i playwright --no-save --no-package-lock` and Google Chrome. Run from `tools/tests`.

- `node zoom.mjs`: taps, pinches, swipes and arrows.
- `node all.mjs`: the "See all cuts" button, for a woman and a man. If a cut is added or removed, change the totals at the top of its loop.
- `node full.mjs`: the whole app with the internet off. Needs a face photo you have permission to use, saved as `photo.jpg` (Git ignores it).
