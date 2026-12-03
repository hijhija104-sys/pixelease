# PixelEase — Free Online Image Tools

A complete static website. All image processing runs in the visitor's browser (Canvas API) — images are never uploaded to a server. There are no tracking scripts and no external dependencies.

## What is in this package
- One HTML page per tool (homepage `index.html`, tools at the root, guides in `blog/`)
- `assets/style.css` and `assets/common.js`
- `sitemap.xml`, `robots.txt`, `favicon.svg`
- `reports/` — competitor research, keyword research (CSV), SEO/growth plan, monetization checklist, QA test report
- `build.py` — the page generator used to build this site (see "Regenerating the site" below). The site itself needs **no build step** to run or deploy: the HTML files are final.

## Deploy FREE on Cloudflare Pages (the owner does these clicks — it needs your own free accounts)
1. Go to github.com, sign in (create a free account if needed), create a new repository named `pixelease`, and upload all files from this folder (use "uploading an existing file" and drag the folder contents in).
2. Go to dash.cloudflare.com, sign up free, choose **Workers & Pages → Create → Pages → Connect to Git**, and pick the `pixelease` repository.
3. Framework preset: **None**. **Build command:** leave it blank (Cloudflare's official Static HTML guide recommends entering `exit 0` if a command is required — both work for this site because there is nothing to build). **Build output directory:** `/` — this site's HTML files live in the repository root, and Cloudflare's documentation says the output directory is simply the folder where your site's content lives. Click Deploy. (Verified against Cloudflare's official Pages documentation, 2 December 2026: developers.cloudflare.com/pages/framework-guides/deploy-anything/ and developers.cloudflare.com/pages/configuration/build-configuration/)
4. Cloudflare will assign your site a `*.pages.dev` address. **That address is not confirmed until this step is done** — do not assume any specific subdomain (including `pixelease.pages.dev`) is available before Cloudflare assigns it. Open the assigned address and test one tool on your phone.
5. Then update the production URL (next section) so canonical tags and the sitemap point at your real address.

Why Cloudflare Pages: on the free plan, static bandwidth is unlimited and commercial use is allowed. Vercel's free Hobby plan is non-commercial only, and Netlify's free plan is limited to 300 credits/month — see `reports/seo-and-growth-plan.md` research notes (checked December 2026).

## Updating the production URL
All pages currently use the provisional base `https://pixelease.pages.dev` in canonical tags, Open Graph URLs and the sitemap. That address is **not** confirmed as available — Cloudflare assigns your real address during deployment. After deployment, update it like this:

1. Open `build.py` in any text editor and find the line near the top that starts with `BASE=`.
2. Replace `https://pixelease.pages.dev` between the quotes with your real confirmed URL (no trailing slash). Save the file.
3. Run the generator (see "Regenerating the site" below). It rewrites the HTML pages, `sitemap.xml` and `robots.txt` with the new address — in the same folder as `build.py`, wherever that folder is on your computer.
4. Upload the changed files to GitHub (on your repository page: **Add file → Upload files**, drag in the updated files, commit). Cloudflare Pages redeploys automatically after the upload.

*Without the script:* find-and-replace `https://pixelease.pages.dev` in every `*.html` file, in `blog/*.html`, in `sitemap.xml`, and in `robots.txt`.

## Regenerating the site
`build.py` is an optional helper that rewrites all HTML pages, `sitemap.xml`, `robots.txt`, the stylesheet and the shared script from the templates inside it.

- **Windows:** open the project folder, type `cmd` in the folder's address bar, then run `py build.py` (or `python build.py`).
- **macOS / Linux:** open a terminal in the project folder and run `python3 build.py`.
- You can also run it from anywhere by giving the full path to the file — the script **always writes into its own project folder** (the folder containing `build.py`), never into your current folder or any fixed location.
- The generator only rewrites the website files it created. It never touches `README.md` or the `reports/` folder.
- For small one-off text fixes you can also edit an HTML file directly — but that edit will be overwritten if you later re-run `build.py`, so bigger changes are best made in `build.py` itself.

## Google Search Console (after deploy)
1. Go to search.google.com/search-console and sign in with your Google account.
2. Add property → URL prefix → paste your real live URL.
3. Verify ownership with the HTML tag method: copy the meta tag Google gives you and add it to the `<head>` of `index.html` (or ask Muse to add it), redeploy, then click Verify.
4. Go to Sitemaps, enter `sitemap.xml`, and Submit.
5. Check weekly: Pages (indexing) and Performance (queries and clicks). Submitting a sitemap does **not** guarantee indexing or ranking.

## Before applying for advertising (AdSense etc.)
- Add your real contact email on the Contact page (`contact.html`) — it currently shows a clearly marked placeholder notice; no fake email has been invented.
- Follow `reports/monetization-checklist.md`. Passing technical tests does **not** mean the site is approved or ready for AdSense.

## Owner must still provide / configure
1. A free GitHub account and a free Cloudflare account (deployment steps above).
2. The real confirmed `*.pages.dev` URL → update the production URL as described.
3. A real contact email for the Contact page.
4. Optional, later and only by your own decision: a custom domain (not required to launch, not purchased by Muse).
