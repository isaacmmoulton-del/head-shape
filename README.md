# Head Shape

A phone tool for barbers. Pick man or woman, add a front photo (side and back are optional), and it suggests salon or barber cuts for that face shape. It works offline and the photo never leaves the phone.

## Where it lives

- On the desktop: `E:\GitHub\head-shape`
- On GitHub: https://github.com/isaacmmoulton-del/head-shape
- The app itself: https://isaacmmoulton-del.github.io/head-shape/ (needs **Settings > Pages** set to **Deploy from a branch**, **main**, **/ (root)**)

To change something: edit the files on the desktop, then in GitHub Desktop write a short summary, press **Commit to main**, then **Push origin**. The app updates a minute or two later.

Never put client photos in this folder. Everything in it is public.

## Put it on an iPhone

1. Open the address in **Safari** while on wifi.
2. Tap **Share**, then **Add to Home Screen**.
3. Open it from the home screen and wait for "works with no internet". Then try it in aeroplane mode.

## What to change

| File | What it does |
|---|---|
| `cuts.js` | The haircuts, who they are for, the advice and the celebrity examples. Start here. |
| `cuts` folder | The pencil sketches of each cut, front and side |
| `draw.js` | The one-line description of each cut |
| `sketch.js` | The pencil filter for client photos |
| `analyse.js` | How the photos become a face shape, and the limits for the side and back measurements |
| `style.css` | Colours and layout |
| `index.html`, `app.js` | The screen and buttons |
| `sw.js` | Offline saving. Change the version number every time you change anything. |

Face reading uses Google's MediaPipe Face Mesh (Apache 2.0 licence), in `vendor`. Haircut sketches were drawn from MakeHuman 3D heads (CC0, public domain). The Archivo font is under the SIL Open Font License.
