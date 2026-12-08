# jeffluipe

Personal resume website: AI engineer based in Torrance, California.

- Zero frameworks: one `index.html` with inline CSS and JavaScript, a self-hosted font and AVIF/WebP images.
- `cv.html` is the source of the one-page CV. `assets/Jeff-Pereira-CV.pdf` is printed from it with headless Chrome.

## Edit and rebuild

`index.html` is built from `src/index.tpl.html`. `src/build.py` injects the Location map, generated from `src/geo.json`:

```bash
python3 src/build.py src/geo.json src/index.tpl.html index.html
```

## Preview locally

```bash
python3 -m http.server 8000
```

## Hosting

`vercel.json` sets cache and security headers on Vercel. `_headers` does the same on Netlify or Cloudflare Pages.
