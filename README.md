# HIMANTA.CV V13.2 — Production Hardening

A static multi-page TypeScript personal website, based on V10, itself built from the original V9 archive. No server or runtime framework is required. English and Hindi remain separate, crawlable documents. This edition preserves the V9 cinematic visual identity, project illustrations, biography (with corrected hometown), journey, eight draft journal articles and shared footer.

## Run locally (Windows / macOS / Linux)

Install Node.js 22 or later. Extract the archive, enter `himanta-cv`, and run `npm run preview`. The prebuilt `dist/` is included and needs no package installation. Open http://localhost:4173.

For editing: `npm ci`, then `npm run dev`. The lockfile pins TypeScript 5.8.3 with its official registry integrity. No runtime dependency. `npm run build` regenerates the static site. The preview server binds to localhost; set PORT if necessary.

## Cultural shelf artwork (important)

Three owner-supplied cover images are stored locally. The four remaining V9 assets are real external-source URLs, not AI-generated substitutes: Christopher Nolan and Michael Jackson photographs, GTA cover compilation and Assassin's Creed anniversary book artwork. The environment blocked network downloads, so the four originals could not be bundled. Available source and rights credits appear on About. V11 removes the individual Breaking Bad and Better Call Saul credit rows at the owner’s request; the locally supplied covers are unchanged and remain subject to the general rights notice. Real photograph sources were rechecked on Wikimedia Commons; the GTA publisher page was not accessible during this build. Downloading on your network may still fail.

Run `npm run fetch:culture`, then `npm run build` to cache successfully downloaded images locally. No credentials are needed. Failed sources are retained and the shelf displays a readable title instead of broken images. You can manually save appropriately licensed files under `public/assets/culture/` and update `src/culture.ts` if a source changes. Respect copyright and applicable Creative Commons attribution/share-alike requirements; secure rights for the commercial cover images before publishing.

## V13.2 production hardening

- Five browser security headers are configured in `vercel.json`; Vercel retains its existing HSTS. CSP restricts executable inline scripts to exact SHA-256 hashes, permits the existing local assets and three external image hosts, and blocks framing and unused browser APIs. Inline styles remain permitted for the existing cultural layout and offline fallback. Re-run the regression test when an inline script changes.
- Project text retains full opacity during the scroll reveal; art motion and the original once-per-session portrait flight are unchanged. Project links have contextual accessible names. Initial reveal measurements are batched before DOM writes; scroll geometry is read inside animation frames.
- Responsive 320w portrait derived from the original, with the original 661w WebP retained for high-density displays. Motion trails use the smaller blurred variant; no portrait replacement or aspect-ratio change.
- Run `python tests/v13_2-hardening.py` after `npm run build` (install BeautifulSoup and Playwright Chromium first). `--offline` checks CSP script hashes and browser behavior in a local document using an additional test-only hash for the inlined module; it is not a replacement for real response-header testing.
- **Canonical domain:** the source deliberately retains `https://himanta.cv`. In Vercel Domains, first configure the apex as Production, then configure `www.himanta.cv` to redirect permanently to the apex. Do not add a conflicting repository redirect while Vercel redirects the apex to www. Verify that the apex returns 200, www returns 308 to the apex, and the sitemap has the same canonical host. This dashboard change is not made by the build.
- After deployment, repeat SSL Labs, Security Headers, PageSpeed (both devices), and Schema Validator. Do not treat old audit scores as new results. No analytics or additional runtime dependencies introduced.

## V13.1 legal and privacy update

- English and Hindi Privacy Policy and Terms of Use, linked from every main footer, with artwork credits anchor. Legal pages are outside the seven-page primary navigation. Sitemap and language alternates include the legal routes.
- Restores `sessionStorage` key `hc-intro-seen` for the original V8/V13 entrance, once per tab session. Fresh sessions animate; reloads and ordinary return visits in the same tab skip the entrance. Reduced-motion settings are respected. Storage failures leave the site usable. No cookie banner, analytics, advertising or tracking added.
- Notice describes actual local storage, offline cache, potential hosting request logs, third-party artwork and voluntary contact. Review both languages and actual hosting configuration before publishing; no legal compliance certification is implied. Vercel notice: https://vercel.com/legal/privacy-notice.
- `npm run test:legal:offline` passed at 1440, 390 and 320px using the compiled pages and simulated session storage. `npm run test:legal` passed its static checks but its real browser navigation was blocked by the sandbox; run it locally to verify actual origin storage and refresh behavior. The historical V13 replay test is superseded by the new tests.

## V13 motion restoration (historical)

- V12 photographs and final layout preserved. Restores V8’s 1.25 s portrait flight, 1 s name reveal, 1.4 s trails/light and original easing. Removes the session-based suppression. Direct visits and refreshes play the entrance; incoming internal Home navigation plays it after the route animation settles. Reduced-motion remains supported.
- No change to cultural artwork, résumé, contact information, page content or project illustrations.

## V11 final corrections

- Hometown: Kaziranga, Assam, India. Education: JDSG College, Bokakhat. Updated both localized pages, profile metadata and downloadable résumé header.
- Removed the two requested individual cover credit rows, retaining the artwork and general rights notice. No new artwork provenance is claimed.
- The V10 visual system, animations and interactive components are unchanged.

## Inherited V10 features

- Repeatable staged name/portrait/copy entrance, blue projected light attached to portrait, scroll-responsive trail. Native directional cross-document view transitions with WAAPI fallback and reduced mobile motion. No artificial delays or client-side router.
- Seven posters with focus/hover/pointer perspective, illuminated shelf and native dialogs containing the owner's approved reflections. Escape closes, focus returns to trigger, and native details provide a non-JS fallback.
- Eleven owner-story case studies, each separating personal experiences and goals from documented technical status. Unchanged V9 project SVGs; artwork lightbox is labeled as a concept illustration, never a genuine screenshot. Existing journal/biography/journey remain as in V9. Draft articles remain noindex.
- Active section navigator, animated two-line mobile menu, reading progress, preserved previous/next footer, theme-aware browser color, subtle magnetic feedback, image lightbox, copy email, native browser scroll restoration, reduced motion and offline navigation fallback.
- Public résumé includes accounting-oriented career direction. Removed age from public HTML/JS to avoid exposing the full birthday. The one-page English PDF is retained with the corrected hometown; it omits DOB. No fabricated achievements, new personal details or quantitative adoption claims. Personal notes are edited for public clarity; privacy-sensitive claims about other people and unverified signup figures were omitted. RelayX ambitions are not presented as available features. Daymark's owner-reported historical Go/Render experiments are distinguished from the existing documentation of the Node.js companion backend. Review Hindi translations before publishing.

## Structure

`src/pages.ts` — HTML templates; `src/content.ts` — profile & selected projects; `src/personal-notes.ts` — approved notes and case-study recollections; `src/editorial.ts` — prior case and journal content; `src/culture.ts` — genuine artwork sources; `src/main.ts` — browser interactions; `public/assets/style.css` — visual system; `scripts/build.mjs` — generator; `dist/` — deployable site. No previous version is overwritten.

## Verification & deployment

- `npm run typecheck` and `npm run build`: passed with TypeScript 5.8.3 installed in the environment.
- `python tests/v10-static.py`: validates 60 HTML documents (58 localized content/error routes + 2 offline pages), 40 indexable URLs, all local links, canonical/hreflang, 22 case study variants and absence of DOB in browser JS.
- `python tests/v10-browser.py`: offline Chromium rendering and interaction tests, both languages at 1440, 390 and 320px. All 7 dialog actions and keyboard focus restoration, active section navigator, menu, theme, filtering and artwork lightbox. Run `pip install playwright beautifulsoup4` and set `CHROMIUM` to Chrome/Chromium executable. This suite inlines compiled assets because browser HTTP navigation is blocked in the sandbox.
- `python tests/v10-routes.py`: actual HTTP cross-document test; attempted here and blocked by administrator browser networking policy. Run on a normal local machine. Browser-engine compatibility beyond Chromium, actual device FPS, service worker offline behavior, Lighthouse performance and full accessibility audits still require testing. Registry installation also was not tested due to unavailable network. No live domain deployment or search indexing was performed.

To deploy to Vercel: import a Git repository containing the source, select Other framework, use `npm ci` and `npm run build`, output `dist`, configure himanta.cv. The included `vercel.json` supplies the build and output settings. Before enabling public access, resolve artwork permissions/local caching, review the copy and translations, run actual route tests and Lighthouse against the deployment, and inspect it on a real phone. Submit `/sitemap.xml` to Search Console after deployment. Search indexing is not guaranteed.
