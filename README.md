# Duckies Daycare website

Hand-built static site for Duckies Daycare & Nursery, Barnstaple (duckiespre-school.co.uk).
Built by Gone Rogue Web Design. Hosted on Cloudflare Pages: no build step, output directory is the repo root.

## Structure
- `index.html` – homepage (single page with section anchors)
- `css/styles.css` – all styles (colours from the logo's paint splats; fonts: Playpen Sans + Nunito)
- `js/main.js` – mobile menu, scrolling top banner, sticky header shadow
- `js/forms.js` – Web3Forms "Book a visit" form
- `thank-you/` – no-JS form fallback page (noindex)
- `_headers` – Cloudflare security headers and caching (CSP allows api.web3forms.com)

## Versions
- `/` – version 1 (paint-splat design) – live preview: https://duckies-site.pages.dev/
- `/v2/` – version 2 (softer, parent-focused design, noindex) – live preview: https://duckies-site.pages.dev/v2/

## Forms
- Receiving inbox: duckiespreschool@gmail.com
- Web3Forms access key: **to add** – replace `YOUR_ACCESS_KEY_HERE` in `js/forms.js` and `index.html` (both versions). Until then the form shows a friendly 'switched on at launch' message instead of sending.

## To do
- Web3Forms access key
- Parent reviews section (removed for launch – add back with real reviews)
- Term dates, Policies, Privacy and Cookies: footer links currently point at the pages on the existing Squarespace site – rebuild these before moving the domain
- Staff photos (optional – team circles show initials)
- Point duckiespre-school.co.uk at Cloudflare Pages once approved (currently on Squarespace)
