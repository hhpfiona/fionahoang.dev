# fionahoang.dev

Source for my personal site at [fionahoang.dev](https://fionahoang.dev). It's set up like a dictionary entry, with a sense for each part of my life.

The page is static: plain HTML, CSS and JavaScript, with no frameworks. GitHub Pages serves it straight from `main`. The one dynamic part, the guestbook, runs on a small Cloudflare Worker.

## What's on it

- **Thumb index.** Letter tabs on the right edge, like the notches in a printed dictionary. Each one flips to its section with a page turn.
- **Look up.** A search bar that maps a typed word to the right section. Unknown words get a "did you mean" suggestion.
- **Attestations.** A guestbook. Each signature becomes a tiny dictionary entry, and its first letter walks around a floor at the bottom of the section.

## Layout

```
src/
  content.py     all the copy, plus the look-up word list
  build.py       page layout, styles and scripts; writes index.html
  extras.py      thumb index, look-up and guestbook styles and scripts
worker/
  src/index.js     guestbook API (Cloudflare Worker + KV)
  src/validate.js  name and sentence checks, including the profanity filter
  test/            unit tests for the checks
index.html       generated; don't edit by hand
img/ audio/ video/
resume.pdf
```

## Editing the page

To change a word, edit `src/content.py`. To change how something looks or behaves, edit `src/build.py` or `src/extras.py`. Then rebuild:

```
python3 src/build.py
```

The build needs Python 3.8 or later and only the standard library. Commit the regenerated `index.html` along with the source, and Pages deploys it on push.

## Guestbook worker

The API lives at `api.fionahoang.dev`:

- `GET /entries` returns the newest signatures.
- `POST /entries` adds one.

A signature only goes through if:

- the name is letters only, up to 24 characters, and passes the profanity filter;
- the optional sentence is up to 90 characters, with no links;
- that visitor hasn't signed in the last ten minutes;
- the guestbook is under its daily cap.

IP addresses are hashed before they touch storage.

First-time setup, run from `worker/`:

```
npm install
npx wrangler login
npx wrangler kv namespace create GUESTBOOK   # paste the printed id into wrangler.toml
npx wrangler secret put ADMIN_TOKEN          # any long random string, used for removing entries
npx wrangler secret put SALT                 # another random string, used when hashing IPs
npx wrangler deploy
```

Deploying also sets up `api.fionahoang.dev`, since the domain is already on Cloudflare.

To remove a signature, copy its `id` from `GET /entries` and run:

```
curl -X DELETE -H "Authorization: Bearer $ADMIN_TOKEN" https://api.fionahoang.dev/entries/<id>
```

To run it locally: `npm run dev` starts the worker on port 8787, and `npm test` runs the checks.

## Notes

- Photos are resized and have their EXIF data stripped before they go in `img/`.
- The video is compressed with no audio track.
- Motion respects `prefers-reduced-motion`, and the custom cursor only appears on mouse and trackpad.
- Both colour palettes were checked against WCAG contrast.
