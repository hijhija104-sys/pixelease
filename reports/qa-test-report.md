# PixelEase QA Report — v2 Audit & Fixes, 2 December 2026

## Issues found in the v1 package and what was changed
| # | Issue | Fix | Files changed |
|---|---|---|---|
| 1 | README referenced `build.py`, but the ZIP excluded it | `build.py` is now **included in the ZIP** and verified working (`python3 build.py` regenerates the whole site). README now explains both the generator and that the site needs no build step to deploy | README.md, ZIP contents |
| 2 | Spelling split: repo `pixeleease` vs URL/folder `pixelease` | Single slug **`pixelease`** everywhere; grep audit confirms zero occurrences of the wrong spelling in any file | README.md |
| 3 | Canonical URLs had no `.html` while the sitemap listed `.html` URLs | Standardised: every non-homepage page now uses its `.html` URL in canonical, `og:url` and sitemap; homepage stays `/`. Automated audit of all 28 pages: canonical == og:url == sitemap entry, no exceptions | build.py (generator), all HTML pages, sitemap.xml |
| 4 | Resizer aspect lock only worked width→height | Bidirectional lock (width↔height), re-checking the lock re-applies the original ratio, unlocked mode is fully independent, validation added (whole numbers ≥1, max 12000 px/side with a clear error). Exact-size tools (YouTube Thumbnail, Social) now default the lock OFF with honest on-page wording: exact output vs. stretch risk and "crop first" advice | build.py, image-resizer.html, youtube-thumbnail-resizer.html, social-media-resizer.html, image-cropper n/a |
| 5 | YouTube Banner Resizer claimed a safe-area check it did not provide | Real feature added: centre safe-area overlay on a true 16:9 preview frame (toggleable), cover-crop resizing to exactly 2560×1440 (never stretched), clean download (overlay is an HTML element, physically not in the downloaded file). Sizes verified against official YouTube Help (checked 2 Dec 2026): recommended 2560×1440, minimum 2048×1152, safe area 1235×338 at minimum size — the overlay is that area scaled proportionally, and the page says so with the source link | build.py, youtube-banner-resizer.html |
| 6 | Blog guides were one short paragraph each | All 5 guides rewritten with introduction, numbered steps, practical examples, common mistakes, limitations and FAQs, each linking to its tool. No guaranteed-result claims | blog/*.html (via build.py) |
| 7 | Upload areas were mouse-only | Drop zones are now keyboard-operable (Tab focus, Enter/Space opens the file picker), with role="button" and an aria-label | assets/common.js (via build.py) |

## Tests performed in this audit
### A. Static code checks (all PASS)
- Every inline script on all 28 pages passes `node --check`; shared `common.js` passes.
- Internal-link and asset crawler: no broken links, no missing assets, exactly one H1 per page, no duplicate titles, no `noindex` anywhere.
- Sitemap ↔ files ↔ canonical ↔ og:url four-way consistency audit: PASS on all 28 pages.
- Privacy code audit: searched all pages/scripts for `fetch`, `XMLHttpRequest`, `sendBeacon`, WebSocket and external form actions — **none exist**. No external resources are loaded (no CDN scripts/fonts). The privacy claim "images are processed in your browser and not uploaded" is accurate for the site's own code. The only outbound link is a cited YouTube Help page.

### B. Actual browser testing (Chromium via Puppeteer, real file uploads — all PASS, zero page errors)
- Dimensions Checker, Compressor, Converter, PNG→JPG transparency warning, Resizer, Cropper, Aspect Calculator, Favicon Generator (6 sizes), Base64, Background Changer, Metadata Viewer: correct outputs as in v1 report.
- **Resizer lock:** width 800 → height auto 800 (1:1 test image); height 400 → width auto 400; lock off → dimensions independent. Invalid (0/negative) → "Enter a valid width and height…"; 99999 px → clear too-large error.
- **Banner:** overlay visible and toggleable off; Create produces a real **2560×1440** output (verified natural size) with a clean download (no overlay in file).
- **Empty input:** Compressor, Converter, Resizer, Cropper and Banner all show "Choose an image first" (or crop-area) errors — no dead buttons.
- **Invalid file:** a text file renamed as an upload is rejected with "Please choose an image file (JPG, PNG, WebP)."
- **Large image:** a generated 3000×2000 PNG processed successfully by the Compressor (42.3 KB output, 99% smaller — and, per the honesty rule, the compressor reports the true percentage; on a tiny test file in v1 it correctly reported "0% smaller" instead of claiming a saving).
- **Compressor honesty check:** savings text is computed from actual byte sizes in both directions.

### C. Mobile / tablet testing (emulated viewports in Chromium)
- 375 px (phone): homepage and compressor — no horizontal overflow; drop zone focusable.
- 768 px (tablet): no horizontal overflow.
- Cropper pointer-drag tested with mouse events; touch uses the same Pointer Events code path.
- **Not performed:** testing on a physical iPhone/Android device, and Lighthouse (not run in this environment — no scores are claimed).

## Remaining limitations / owner actions
1. Site is **not deployed** (deployment needs the owner's own GitHub/Cloudflare accounts — see README). Canonical/sitemap base URL is the provisional `https://pixelease.pages.dev`, clearly documented in README with exact replacement instructions; it has NOT been confirmed as available.
2. Contact page still needs the owner's real email (placeholder notice, no invented address).
3. Legal pages are accurate drafts for the current implementation; professional legal review is recommended before activating advertising.
4. Nothing in this report implies AdSense readiness or approval.

---
## v2.1 Addendum — Portable build script (2 December 2026)
**Issue:** `build.py` used a hardcoded `ROOT=os.path.expanduser("~/workspace/pixelease")`, so regeneration on any other computer (or folder) would write files to the wrong place.
**Fix:** `ROOT = Path(__file__).resolve().parent` (pathlib); the write helper now uses `ROOT / path`. No hardcoded or home-relative paths remain in the script. Works on Windows, macOS and Linux.
**Tests (run on a copy of the project extracted to a different location, /tmp/owner-test/pixelease):**
- Test A (run inside the folder): PASS — 23 root pages + 5 blog pages, assets, sitemap.xml, robots.txt and favicon regenerated in that folder.
- Test B (run by full path from `/tmp` and from `/`): PASS — output landed in the script's folder; nothing was written into the foreign working directory.
- Test C (BASE changed to a test domain): PASS — canonical, og:url, all 28 sitemap entries and robots.txt updated; no stale old URL remained. Provisional BASE restored and re-verified afterwards.
- Test D (preserve project files): PASS — md5 checksums of README.md and all reports/ files identical before and after regeneration.
**Cloudflare instructions re-verified** against official Cloudflare Pages documentation (Static HTML guide + Build configuration, accessed 2 Dec 2026): no-framework sites use a blank build command (or `exit 0`), and the build output directory is the folder containing the site content — `/` (repository root) for PixelEase. README updated to state this with sources.
**Full static audit re-run after the fix:** 28/28 canonical == og:url == sitemap, no broken links, no missing assets, no duplicate titles, all 16 tool pages present. Browser tool tests from the v2 audit remain valid — no tool code changed in v2.1 (only the generator's output path, README and this report).

---
## LIVE WEBSITE AUDIT — 2 Dec 2026 (published site, browser-tested)
Live URL audited: https://pixelease-1hw.pages.dev — full browser audit with a real sample image (800×600 PNG, 94.9 KB), ~22:13–22:23 PST.
- **All 28 pages: PASS** — load live with styling and correct titles; no 404, blank page or Cloudflare error anywhere. Nav and footer links clicked live and correct.
- **Tools live: 14 PASS, 2 PARTIAL.** PASS: Compressor (94.9 KB → 13.2 KB, "86% smaller"; empty-input error shown), Converter, JPG→PNG, PNG→JPG, WebP Converter, Cropper (real drag-crop 721×213 output), Dimensions Checker (exact: 800×600, 94.9 KB, 4:3), Aspect Calculator (16:9), Metadata Viewer, Base64, Favicon Generator (6 sizes), Social Resizer (1080×1080 exact), YouTube Thumbnail (1280×720 exact), YouTube Banner (overlay visible; output verified 2560×1440).
- **Defects found live and FIXED in source (v2.3), retested locally in Chromium:**
  1. Sitemap/robots/canonicals used the provisional `pixelease.pages.dev` → BASE changed to the confirmed `https://pixelease-1hw.pages.dev`, all files regenerated and re-audited (28/28 consistent).
  2. Resizer preset 1280×720 produced 1280×960 (aspect lock silently overrode the preset at resize time) → presets/percentages now visibly switch the lock OFF and produce the exact chosen size; retest: exactly 1280×720. Typing with the lock ON still syncs both directions.
  3. Background Color Changer: colour control rendered as an unusable grey bar and gave no confirmation → proper 48px colour picker, result text with colour/size, explicit Download button; retest with a transparent image: corner pixel measured exactly #0044ff as chosen.
  4. Cosmetic: empty preview boxes showed broken-image icons → previews hidden until an image is loaded; banner SAFE AREA label/caption overlap → stacked layout with spacing; hero H1 line-height added.
- **Responsive:** live browser session could not set exact viewport widths; observed at ~1919px and ~810px with no horizontal overflow and usable controls. Emulated 375px/768px checks were done in the v2 local audit. Physical-device testing: NOT performed.
- **Privacy:** no network inspector was available in the live browser session (packet-level check NOT performed). Consistent observations: instant processing with no upload delay, no third-party/analytics/ad scripts in any page, and the code audit (v2) found no network-send code at all. The published Privacy Policy matches the implementation.
- **Still open:** Contact page has no email yet (owner to provide — placeholder is honest, not a defect of code). The domain fix must be pushed to GitHub for Cloudflare to redeploy; until then the LIVE sitemap/canonicals still show the old provisional domain.
