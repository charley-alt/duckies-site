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

## Forms
- Receiving inbox: duckiespreschool@gmail.com
- Web3Forms access key: **to add** – replace `YOUR_ACCESS_KEY_HERE` in `js/forms.js` and `index.html`

## To do
- Web3Forms access key
- Parent reviews section (removed for launch – add back with real reviews)
- Term dates, Policies, Privacy and Cookies pages (footer links point at /term-dates/, /policies/, /privacy/, /cookies/)
- Staff photos (optional – team circles show initials)
- Point duckiespre-school.co.uk at Cloudflare Pages once approved (currently on Squarespace)
