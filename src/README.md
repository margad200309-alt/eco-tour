# ECU Tour website: source

The public site (everything one level up) is generated from the files in this folder.
Do not edit the `.html` files by hand: edit the source and rebuild.

## Files

| File | What it holds |
|---|---|
| `build.py` | Page templates, all Mongolian/English text and the **site config** (`CFG`) |
| `tours.json` | Tours, prices, itineraries and fixed departures |
| `mkdata.js` | Turns `tours.json` into `js/data.js` (adds season, stay, region, transport) |
| `images.py` | Makes WebP copies of `img/*.jpg` and the favicons |
| `../css/site.css`, `../js/site.js` | Shared styles and behaviour (edited directly) |

## Rebuild

```
node src/mkdata.js
python3 src/images.py      # needs Pillow; only when photos change
python3 src/build.py
```

## Going live checklist

All business details live in `CFG` at the top of `build.py`.

1. Replace the sample `phone_display`, `phone_tel`, `whatsapp` and `email`.
2. Replace sample prices and departure dates in `tours.json`.
3. Connect the booking form (below).
4. Fill every "To be added" item (reviews, guides, licence, deposit, cancellation, difficulty).
5. Set `"live": True`. This removes the demo notices, allows search engines to index the
   site (`noindex` is set while `live` is False) and adds prices to the structured data.
6. If the site moves to its own domain, change `base` (canonical URLs, sitemap, 404 page).

## Booking form

GitHub Pages cannot run server code, so the form needs an external form service
(Formspree, Web3Forms, Getform, Basin…) or the company's own API.

* Put the service's endpoint URL in `CFG["form_endpoint"]`. A form ID is public by
  design; never place a secret key or password in this repository.
* The form sends a JSON `POST` with `Accept: application/json`:
  `name, email, phone, tour, tour_name, departure, start_date, month, travellers,
  interests[], message, lang, source`.
* A success message is shown **only** when the endpoint answers with a 2xx status.
  Any other answer, a network error or a 15-second timeout shows an error and the
  email/WhatsApp fallback.
* A hidden `_gotcha` field catches spam bots; if it is filled, nothing is sent.
* While `form_endpoint` is empty, the form prepares the request and the traveller sends
  it from their own email or WhatsApp. The page says so; no fake confirmation is shown.

## Visual system and motion (Nomadic Luxury)

* `css/site.css`: tokens and shared components. Dark (obsidian) is the default context;
  `.stone` and the main column of inner pages switch the same tokens to parchment.
* `css/fonts.css`: Cormorant Garamond (headings) and Inter (body), self-hosted variable fonts
  with Mongolian Cyrillic (Ө, Ү).
* `js/motion.js`: Lenis inertial scroll, GSAP ScrollTrigger reveals, hero headline stagger,
  magnetic buttons, card tilt. Skipped entirely with `prefers-reduced-motion`.
* `js/vendor/`: GSAP 3.15 (gsap.min.js, ScrollTrigger.min.js) and Lenis 1.3, self-hosted so
  the strict Content-Security-Policy (`script-src 'self'`) keeps working and nothing depends on a CDN.
* `src/js/terrain.src.js` → `js/terrain.js`: the Three.js terrain on the home page. Rebuild after editing:

```
npm i three esbuild
npx esbuild src/js/terrain.src.js --bundle --minify --format=esm --target=es2019 --outfile=js/terrain.js
```

  It loads after the page, caps pixel ratio, uses fewer vertices and particles on small or
  low-core devices, pauses when the tab is hidden, draws one still frame for reduced motion,
  and falls back to the hero photo if WebGL is unavailable.
