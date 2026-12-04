# customsnepal.com — Project Documentation

Maintainer & architecture guide for **Customs Nepal** (customsnepal.com).
Brand: the site is "Customs Nepal"; "Nepal HS Code Finder" is the descriptive alternate name / the HS-search
feature, and the GitHub repository keeps its original `nepal-hs-code-finder` name for continuity.
Last updated: 2026-11-05.

---

## 1. What this is

A mobile-first web app for Nepal import/export:

- **Search** the full Nepal Customs Tariff 2026/27 by HS code, product name, material or family (6,340 lines).
- **Ask AI** — describe a product in plain English/Nepali and get the likely Nepal HS code(s) with reasoning (DeepSeek).
- **Trade data** — 7–8 years of Department of Customs foreign-trade statistics: totals, chapters, products, countries (with per-country product drill-down), customs points, duty bands, monthly trends.
- **Browse** — sections, chapters, notes, rules of interpretation, export duty schedule, customs offices, About Nepal Customs.
- **Calculator** — single-product landed-cost estimate (CIF → duty → VAT → landed cost).
- **Invoice generator** — build a Proforma / Commercial Invoice + Customs & Landed Cost estimate from typed items or an **uploaded invoice** (Excel/CSV/PDF/photo) that AI reads (parties, bank, shipment, line items). Downloads a multi-sheet **master Excel** + a PDF.

### Live URLs
- Production: **https://customsnepal.com** (apex 308-redirects to https://www.customsnepal.com)
- Vercel URL: https://nepal-hs-code-finder-tzco.vercel.app
- GitHub: **https://github.com/sabinevolve-hue/nepal-hs-code-finder**

### Tech stack
- **Frontend:** one self-contained `src.html` (vanilla JS, no framework). Data is inlined at build time. Charts: Apache ECharts 5.5.1 (CDN). Excel: ExcelJS (CDN, lazy). Spreadsheet/PDF/OCR readers: SheetJS / pdf.js / Tesseract.js (CDN, lazy).
- **Backend:** one Vercel serverless function `api/classify.js` — a locked-down proxy to DeepSeek (or Anthropic) for the AI features. No database.
- **Data build:** Python scripts (`scripts/*.py`) turn the source PDF/Excel into compact JSON.
- **Hosting:** Vercel (static `public/` + the one serverless function). Auto-deploys on push to `main`.
- **Fonts:** Apple San Francisco system stack (real SF Pro on Apple devices, system fonts elsewhere — like apple.com). No web-font download.

---

## 2. Repository layout

```
nepal-hs-code-finder/
├── src.html                 # THE app — all HTML/CSS/JS. Edit this, then run the build.
├── public/
│   └── index.html           # GENERATED (src.html + inlined data + <head> + analytics). Served by Vercel. Do not hand-edit.
├── api/
│   └── classify.js          # Serverless AI proxy (DeepSeek/Anthropic), locked to Nepal-customs tasks.
├── vercel.json              # Vercel config (output dir = public).
├── package.json             # npm scripts (build:data, build, refresh, dev).
├── data/
│   ├── tariff.json          # Compact tariff (inlined as /*DATA*/). Built by build.py.
│   ├── stats.json           # Compact trade statistics (inlined as /*STATS*/). Built by stats.py.
│   ├── offices.json         # Customs offices + department info (inlined as /*OFFICES*/). Hand-maintained.
│   ├── gri.json             # General Rules of Interpretation + abbreviations text.
│   ├── parsed.json          # Intermediate parse output (parse.py → build.py).
│   ├── customs-tariff-2026-27.txt   # Source: extracted text of the tariff PDF.
│   ├── fts/<fy>/*.xlsx       # Source: Dept. of Customs FTS workbooks per fiscal year (git-ignored, large).
│   └── sources/             # Catalogue of downloaded customs.gov.np files.
└── scripts/
    ├── parse.py             # tariff PDF text  → data/parsed.json
    ├── aliases.py           # everyday/Nepali product names → HS prefixes (used by build.py)
    ├── build.py             # parsed.json (+ gri, aliases) → data/tariff.json
    ├── stats.py             # data/fts/**/*.xlsx → data/stats.json (multi-year)
    ├── assemble.py          # src.html + data JSON → public/index.html   (THE build step)
    ├── refresh.py           # crawl customs.gov.np, download new FTS files, rebuild stats + page
    ├── gen-proforma.js      # Node/ExcelJS reference generator for the invoice workbook (portable to browser)
    ├── customs-site/        # crawler used to catalogue/download customs.gov.np documents
    └── _pi_fixture.json     # a real shipment used to validate gen-proforma.js (git-ignored — business data)
```

Placeholders `assemble.py` fills in `src.html`: `/*DATA*/` (tariff), `/*STATS*/` (stats), `/*OFFICES*/` (offices).

---

## 3. Build & run

Requires Python 3 and Node ≥ 18.

```bash
# 1) (only when source data changes) rebuild the data JSON
npm run build:data          # parse.py + build.py + stats.py

# 2) assemble the page (ALWAYS run after editing src.html or the data)
npm run build               # assemble.py → public/index.html

# 3) preview locally
npm run dev                 # serves public/ at http://localhost:8080
```

`npm run build` ends with `scripts/check_pages.py`, which **fails the build** if any `/import-duty` page's country rows add
up to more than its total (or the total disagrees with `stats.json`), if a sitemap URL has no page of its own or a wrong
canonical, or if an internal link would 404. `product_pages.py` also refuses to build when `statsfields.validate_import_rows`
finds contradictory data (partners > total, product > its chapter, mismatch with the multi-year history).

**Routing (vercel.json):** real files win (cleanUrls); only the app routes listed in the rewrite go to `/`; old
world-SPA root paths (`/hs…`, `/nepal…`, `/trade`, `/trade/<iso3>`, `/trade/product/…`) redirect to `/world/…`;
every other unknown path returns `public/404.html` with a real 404 status. Add a new SPA route to both `src.html`
`PATHS` and the vercel.json rewrite (check_pages flags a mismatch).

**Golden rule:** never hand-edit `public/index.html`. Edit `src.html` (or the data), then run `npm run build`. Commit both `src.html` and the regenerated `public/index.html`.

---

## 4. Deployment (Vercel)

- The repo is linked to the Vercel project **`nepal-hs-code-finder-tzco`** (team `sabinevolve-hue`).
- **Push to `main` → Vercel auto-builds and deploys.** `vercel.json` sets the output directory to `public`, and `api/classify.js` is deployed as a serverless function.
- No build command runs on Vercel — the committed `public/index.html` is served as-is. So you must run `npm run build` locally and commit the result.
- To roll back: Vercel dashboard → Deployments → promote a previous deployment.

### Environment variables (Vercel → Project → Settings → Environment Variables)
| Name | Purpose |
|---|---|
| `DEEPSEEK_API_KEY` | DeepSeek API key — powers the AI (Ask AI, Suggest HS, invoice extraction). **Set.** |
| `ANTHROPIC_API_KEY` | Optional fallback provider (Claude). |
| `AI_PROVIDER` | Optional: force `deepseek` or `anthropic`. Defaults to DeepSeek if its key is present. |
| `DEEPSEEK_MODEL` / `ANTHROPIC_MODEL` | Optional model override. |

**Important:** after adding/changing an env var, **redeploy** (push any commit, or Vercel → Redeploy) — existing deployments do not pick up new env vars. Check status at `https://customsnepal.com/api/classify` (should return `{"configured":true,"provider":"deepseek","scope":"nepal-customs",...}`).

---

## 5. Domain & DNS

- Domain **customsnepal.com** registered at **Nest Nepal** (myaccount.nestwebhost.com).
- **Nameservers = Vercel:** `ns1.vercel-dns.com`, `ns2.vercel-dns.com` (set at Nest Nepal). Vercel manages DNS + issues the free SSL automatically.
- In Vercel the domain is in the `sabinevolve-hue` account and attached to the project; apex `customsnepal.com` **308-redirects to `www.customsnepal.com`**.
- Registrar lock is **ON** at Nest Nepal.
- If you ever need email or other DNS records, add them in **Vercel → Domains → customsnepal.com → DNS** (not at Nest Nepal, since Vercel is authoritative).

---

## 6. The AI (api/classify.js) — how it works & how it's secured

The browser never sends a free-form prompt. It sends `{ task, messages }`; the **server owns the prompts** and only runs three allowed tasks, all scoped to the Nepal-customs domain:

| task | used by | what it does |
|---|---|---|
| `assistant` | Ask AI tab | HS classification + Nepal customs Q&A, with two tariff tools (`search_tariff`, `lines_under_heading`), multi-round. |
| `classify` | Invoice → "Suggest HS codes" | one-shot: product list → Nepal HS codes + notes. |
| `extract` | Invoice upload | invoice text → structured {seller, buyer, bank, shipment, items}. |

Security layers (all in `api/classify.js`):
- **Task allow-list** — any other `task` → HTTP 400. The endpoint cannot be used as a general chatbot.
- **Server-owned, domain-scoped prompts** — each refuses anything not about Nepal customs.
- **Origin allow-list** — requests from other sites → HTTP 403 (`ALLOW` set).
- **Tool allow-list** — only `search_tariff` / `lines_under_heading` are relayed.
- **Caps** — per-task output-token limits + inbound size limit.

**Cost backstop:** set a monthly spending limit on the DeepSeek account (platform.deepseek.com → billing). Optional next layer: per-IP rate limiting via Vercel KV/Upstash.

To change provider or model, set the env vars above and redeploy. To broaden/narrow what the AI will answer, edit the `SCOPE` / `SYS` strings in `api/classify.js`.

---

## 7. Updating the trade statistics (new FY data)

Source: Department of Customs Foreign Trade Statistics (FTS) Excel workbooks, published at customs.gov.np. Each annual workbook has the same 10-sheet layout; `stats.py` reads them.

1. Put new workbook(s) in `data/fts/<fiscal-year>/` (e.g. `data/fts/2083-84/FTS_....xlsx`). Fiscal-year folder names look like `2082-83`.
2. Rebuild: `python3 scripts/stats.py` then `python3 scripts/assemble.py` (or `npm run build:data && npm run build`).
3. Commit `data/stats.json` and `public/index.html`, push → deploys.

`scripts/refresh.py` automates crawl+download+rebuild, but the manual path above is the reliable one. Values in the workbooks are in **Rs. thousand**; the page multiplies by 1,000 and shows **Arab / Crore** (1 Arab = 100 Crore = NPR 1 billion), with a Billion/Million toggle.

`stats.json` stores per-code rows positionally: `imports[c] = [desc, unit, quantity, value, revenue, partners, n_partners]`.
Index 2 is the **quantity**, index 3 the **value** — use the names in `scripts/statsfields.py`. The FTS commodity sheets can
list one code on several rows (one per declared unit); `stats.py` sums them (and merges duplicate partner-country rows).

Per-country product drill-down data (`country_prod` in stats.json, latest full year, top-20 products/country/direction) is produced inside `stats.py`'s `read()`.

---

## 8. Updating the tariff (new tariff year)

1. Replace the source text `data/customs-tariff-2026-27.txt` with the new tariff's extracted text.
2. Run `python3 scripts/parse.py` (PDF text → parsed.json), then `python3 scripts/build.py` (→ tariff.json). Adjust `scripts/aliases.py` for new everyday-name → HS mappings. Look every code up in `data/parsed.json` first (never guess). In the browser an alias term matches a longer query only on word boundaries, and an exact local name beats prefix guesses — so short names like `til` (sesame) do not fire inside `textile`/`tiles`.
3. `python3 scripts/assemble.py`, commit, push.

Known limitation: the Nepali integrated-tariff PDF uses a non-Unicode font, so per-line VAT/excise couldn't be extracted. The site uses the printed **customs duty** rate; VAT is applied at the flat 13% and excise is a user input in the calculator.

---

## 9. Customs offices / About pages

Hand-maintained in `data/offices.json` (department contact, hours, vision, NECAS text, role abbreviations, and ~40 offices with location, province, border type, phone/email, chief, and a `stat` key that links to the trade-data customs points). Edit the JSON, run `npm run build`, commit. Office heads change on transfer — re-verify periodically from customs.gov.np.

---

## 10. Analytics

Two trackers, injected by `assemble.py` **only on the live domain** (customsnepal.com / *.vercel.app) — the artifact/preview copy loads no trackers.

- **Vercel Web Analytics** — cookieless, privacy-friendly visitor & page-view counts. View: Vercel dashboard → project → **Analytics** tab.
- **Google Analytics 4** — property "Customs Nepal", Measurement ID **`G-T1FQWWL2VV`**. Deeper marketing view (real-time, acquisition, geography, devices). View: analytics.google.com → Customs Nepal.

To change the GA ID, edit `G-T1FQWWL2VV` in `scripts/assemble.py` and rebuild. The footer discloses the analytics cookies.

### GA4 custom events (src.html `track()`)
| Event | Params | Notes |
|---|---|---|
| `hs_search` | `search_term` (≤80 chars), `results` (number of codes the result list shows — same `search()` + duty/chapter filters as the UI), `zero_results` (bool), `search_lang` (`ne` if the query has Devanagari, else `en`) | Sent by `remember()` on Enter / suggestion click. Register `results` as a custom metric and the others as custom dimensions in GA4 to report zero-result searches (→ new aliases). |
| `ask_ai` | `ai_topic` (`duty_rate`, `calculation`, `classification`, `documents`, `vat`, `export`, `shipping`, `other`), `ai_turn` (`first`/`follow_up`), `search_lang`, `hs_chapter` (2-digit, only when the question names a code/chapter) | Topic comes from local keyword rules (`AI_TOPICS` / `aiTopic()`); a plain product description counts as `classification`. **The question text is never sent.** |
| `ai_answer` | `ai_topic`, `ai_result` (`codes`/`questions`/`none`), `hs_chapter` (chapter of the top suggested code that exists in the tariff, else the question's) | Sent after a successful assistant reply. No answer text. |

world.customsnepal.com search (`world-src/app.js runSearch`) sends no search event; only view events (`view_hs_code`, `view_country`, …).

---

## 11. Privacy & data handling

- The site is **static** — there is **no server database**. Everything a user types stays in their **own browser**.
- The **invoice generator** keeps its draft in `sessionStorage` (cleared when the tab/browser closes), so a new visitor — or the next person on a shared computer — starts from a blank form. Any legacy `localStorage` draft is wiped on load. A "New / clear" button wipes it on demand.
- Calculator/saved-codes preferences use `localStorage` (non-sensitive).
- The only data that leaves the browser: (a) analytics pings (Vercel/GA: page views, search terms typed into HS search, and for Ask AI only a coarse topic + 2-digit chapter — never the question text; see §10), and (b) when a user uses the AI reader or "Suggest HS codes", the **invoice/product text** is sent to the DeepSeek API to process that request (not stored by the site).

---

## 12. Front-end structure (src.html)

One file. Key anchors (search for these):
- `const D`, `const ST`, `const OF` — parsed inlined data (tariff, stats, offices).
- Tabs handled by `go(tab)`; sections are `#v-search / #v-ai / #v-stats / #v-browse / #v-calc / #v-invoice / #v-saved`.
- `renderResults()` (search), `askAI()` / `AI_RULES` / `AI_TOOLS` (Ask AI), `renderStats()` + `stView` (trade), `renderBrowse()` (browse), `calc()` (calculator).
- Invoice: `initInvoice()`, `invItems`, `renderInvRows()`, `buildInvoiceWorkbook()` (ExcelJS), `importInvoiceFile()` → `extractFileText()` + `aiExtractInvoice()` + `applyExtracted()`, `suggestHS()`, `clearInvoice()`.
- Units/format: `rs()` (Arab/Crore/Billion), `npr()`, `K = 1000` (stats are Rs. thousand).
- To add a tab: add a `<section id="v-x">`, a nav button (desktop `.nav-desk` + mobile `.tabbar`), add `'x'` to the `go()` section list + hash routing, and a render function.

### Testing
Playwright scripts were used per feature (route ECharts/ExcelJS/SheetJS from local `node_modules` copies since the build container's proxy blocks some CDNs). Real browsers on the live site load them from CDN normally.

---

## 13. Common issues / troubleshooting

- **AI says "not switched on":** `DEEPSEEK_API_KEY` missing or a redeploy hasn't happened since it was added. Check `/api/classify` GET.
- **AI returns "unsupported_task" / "forbidden_origin":** expected — the endpoint is locked; only the site's own three tasks from the site's origin work.
- **New env var not taking effect:** redeploy (Vercel only reads env vars at build/deploy time).
- **Charts blank:** ECharts CDN blocked/失败; check the `<script src=echarts>` loads. On the live site it loads from jsDelivr.
- **Trade values look wrong:** remember source is Rs. thousand → page ×1000; 1 Arab = NPR 1 billion.
- **SSL/"No SSL" warning at Nest Nepal:** ignore — SSL is issued by Vercel (nameservers point to Vercel). Never buy SSL at Nest Nepal.

## 14. world.customsnepal.com (prerendered SPA)

Separate Vercel project `customsnepal-world` (Root Directory `world`, Framework **Other**, **no build step** —
it serves the committed files as-is). Every public URL is a **prerendered static page**; the SPA boots on top.

```
world-src/app.js     SPA source (edit here — NOT world/index.html, which is generated)
world-src/app.css    SPA styles
world-src/meta.json  shared data: official sources, product groups, export guides (EXGUIDES)
world/data/*.json    hs / trade / prod / nepal / nepduty (from world_data.py, world_trade.py, world_products.py, world_nepduty.py)

python3 scripts/world_prerender.py     # ALWAYS run after editing world-src/* or refreshing world/data/*, then commit world/
```

What it writes (all committed):
- `world/index.html` + `world/<route>.html` for all 5,961 routes (`/hs`, `/hs/chapter/NN`, `/hs/code/NNNNNN`, `/trade`,
  `/trade/<iso3>`, `/trade/product/<group>`, `/nepal`, `/nepal/exports[/<iso3>|/guide/<slug>]`). `cleanUrls` serves
  them extension-less. Each has its own `<title>`, description, self-canonical, OG, JSON-LD (WebPage + BreadcrumbList +
  DefinedTerm / Dataset / Article) and the full server-rendered content with plain `<a href>` links.
- `world/404.html` — unknown URLs get a real **404** (no SPA catch-all rewrite any more).
- `world/assets/world.<hash>.css|js` — shared, immutable-cached; pages stay ~15 KB each.
- `world/sitemap.xml` = sitemap **index** → `sitemap-{hubs,product-groups,hs-chapters,countries,nepal-exports,hs-codes}.xml`.
  `<lastmod>` is honest: `scripts/world_lastmod.json` stores each URL's content hash and the date it last changed.
- `world/vercel.json` (generated): cleanUrls, no trailing slash, redirects for codes the data links to that HS 2022 lacks.

HS code page titles and descriptions use `textfit.hs_name` (mirrored as `hsName` in app.js): WCO texts put a generic
noun before the first ';' ("Machinery; for working rubber…"), so the next clause is joined on and the name is cut in
whole words; titles stay within 65 characters and descriptions within 160, so neither ends in '…'.

Rules: page titles exist twice (`PT` in app.js and `T` in world_prerender.py) and view markup is mirrored in Python —
change both. On first load the SPA keeps the server-rendered `<head>` (`<meta name="cn-route">`) and waits for the
per-product JSON before rendering, so there is no flash or layout shift. World pages must not target "hs code nepal"
(the main site owns it) — Nepal-specific facts link to customsnepal.com.

**`customsnepal.com/world` mount** (`scripts/mount_world.py`, part of `npm run build`): a single SPA shell with CSS/JS
inlined and **no static canonical** — the SPA sets the canonical to the matching `world.customsnepal.com` URL, so the
mount never competes with the subdomain.

- `world/llms.txt` and `world/robots.txt` are **hand-maintained** static files (not generated); `world/vercel.json` serves both
  as `text/plain`. robots.txt keeps search and AI crawlers allowed — never add disallows.

**Site network ("Our other sites").** customsnepal.com, world.customsnepal.com and nepalpublicdata.com form one cluster
(Nepal data). Every page footer links the two siblings with plain followed links whose anchor is the site's role:
main site → `OTHER_SITES` in `scripts/nav.py` (static generators) + the footer in `src.html` (SPA/app pages);
world → `OTHER_SITES` in `scripts/world_prerender.py`. Both llms.txt files end with a "Related sites" section
(main: generated in `scripts/assemble.py`). Do not link the LED/AV business sites from here. `check_pages.py` fails the
build if a generated page with a footer lacks the block, or if a link to `https://world.customsnepal.com/...` has no
prerendered page in `world/`. The main site links world pages on the subdomain directly (nav "World ↗", export guides →
`/nepal/exports/...`); the `/world` mount stays for old links.

Local check: serve `world/` with any static server that maps `/x` → `x.html` and falls back to `404.html`.


---

## 15. IndexNow (Bing / Yandex instant indexing)

Both hosts carry an IndexNow ownership key: `public/<key>.txt` (www.customsnepal.com) and `world/<key>.txt`
(world.customsnepal.com) — the same random 32-hex key, the file content is the key itself. These are hand-placed static
files: the build does not generate or delete them. `vercel.json` (main) and the generated `world/vercel.json`
(`write_vercel_json()` in `scripts/world_prerender.py`) serve `/<32 hex>.txt` as `text/plain`; real files win over
rewrites, so they never 404. To rotate the key: delete both files, add a new `<new key>.txt` to both roots, deploy.

`scripts/indexnow_submit.py` submits the sitemap URLs whose built page changed since the last run:

```bash
# after the deploy is live (both Vercel projects)
python3 scripts/indexnow_submit.py --dry-run     # what would be sent
python3 scripts/indexnow_submit.py               # submit both hosts → https://api.indexnow.org/indexnow
python3 scripts/indexnow_submit.py --site world  # one host (www | world)
git add scripts/indexnow_state.json && git commit -m "chore: IndexNow state"
```

- Change detection: each sitemap URL is mapped to its file in `public/` or `world/` and hashed (ISO dates blanked, so a
  rebuild that only bumps "updated" stamps is not a change); new URLs count as changed; state lives in
  `scripts/indexnow_state.json` (created on the first run — the first run therefore submits every URL once).
- Batches of ≤10,000 URLs per POST; a host's state is saved only when all its batches return 200/202.
- `--mark-only` records a baseline without submitting. Google does not use IndexNow (keep using Search Console sitemaps).

---

## 16. Roadmap / possible next steps

- Per-IP rate limiting on `/api/classify` (Vercel KV/Upstash) + DeepSeek spend cap.
- Optional cookie-consent banner for international visitors.
- Accounts (save invoices/estimates) — would need a backend/auth (e.g. Supabase); currently everything is client-side.
- Packing List sheet in the invoice master file.
- Earlier trade years (2072/73–2075/76); revenue-by-office; country × product deeper drill-down.
- Deeper design pass (8-pt spacing audit, WCAG AA contrast/focus sweep).

---

*Prepared for Evolve Tech / Audio Visual Solutions Pvt. Ltd. Duty and trade data © Department of Customs, Government of Nepal.*

## AdSense ("low value content", Dec 2026)

Google AdSense (publisher `pub-2178461169570588`, account sabin.evolve@gmail.com) turned customsnepal.com down on
26 Nov 2026 for **low value content**. About 88% of the sitemap is generated product pages, and the site had no
standalone About, Contact or Terms page. Its privacy policy also had no advertising disclosure. Changes made in response:

- **Standalone trust pages** (`scripts/trust_pages.py`): `/about` (publisher Evolve Tech Pvt. Ltd., sources, how pages
  are built and checked, update schedule, corrections, FAQ), `/contact`, `/terms`, `/privacy` (with the AdSense
  third-party cookie disclosure and opt-out links). `/about` and `/privacy` used to be copies of the app shell with every
  tool screen hidden in them; the app's About/Privacy screens were removed from `src.html`.
- **`/invoice`** now has its own static page (`scripts/app_pages.py`) instead of the homepage HTML.
- **Guides** (`scripts/guides_pages.py`): `/guides` and six written guides (import steps, documents, classification,
  valuation, clearance, taxes). Figures come from `data/tariff.json` / `data/integrated.json`. Rules are quoted with
  sources and a review date (`REVIEWED`). Re-read them when the Finance Act, Customs Act 2082 or Customs Regulation 2083
  changes, and update `REVIEWED`.
- **Product names** (`scripts/namefix.py`): more source misspellings are repaired, and abbreviations are spelled out
  (excl → excluding, nes → n.e.s., nprs → not put up for retail sale…). This changes the display only; URLs are unchanged.
- **Product titles** (`product_pages.clip_name`): a title no longer ends on a half phrase cut before a number.
- **Not changed:** the import-duty pages stay indexed. They earned 638 clicks and 35.3K impressions in the 3 months to
  4 Dec 2026, and over 1,000 of them got impressions.

Next: once Google has re-crawled (2–3 weeks after deploy), request a review in AdSense → Sites → customsnepal.com.

## Cloudflare hosting (moving from Vercel, Nov 2026)

Vercel's free plan allows 1M requests a month and the Vercel sites passed 2M a month (Nov 2026). Both sites in this
repo can run as Cloudflare Workers static assets, where requests for static files are free and unlimited.

- `wrangler.jsonc` (customsnepal.com, Worker `customsnepal`): assets `public/`, `html_handling: drop-trailing-slash`
  (= Vercel cleanUrls + trailingSlash false), script `cf/worker.js`.
- `world/wrangler.jsonc` (world.customsnepal.com, Worker `customsnepal-world`, Workers Builds root directory
  `world`): assets `world/` minus `world/.assetsignore`, script `world/_cf/worker.js`.
- `scripts/cf_config.py` writes `public/_redirects`, `public/_headers`, `cf/routes.js`, `world/_redirects`,
  `world/_headers` and `world/_cf/routes.js` from the two `vercel.json` files, which stay the source of truth. It runs
  in `npm run build` and at the end of `world_prerender.py`. Plain and `:path*` redirects go to `_redirects`;
  redirects with a regular expression (the old three-letter country addresses) go to `routes.js`; rewrites become
  `200` rules only for routes without their own page (Cloudflare applies `_redirects` before files, Vercel after).
- The Worker scripts run only for requests that matched no file, so normal traffic never invokes them. The main one
  serves `/api/classify` and `/api/track` through a small Vercel-style adapter (`cf/lib.js`), so `api/*.js` is
  unchanged; their keys (`DEEPSEEK_API_KEY`, `ANTHROPIC_API_KEY`, `MAERSK_CONSUMER_KEY`, `AI_PROVIDER`, …) are Worker
  secrets set in the Cloudflare dashboard. `/_vercel/*` (Vercel's analytics script) answers 204.
- Differences from Vercel: `/page.html` and `/page/` redirect with 307 instead of 308.
- Local test: `npx wrangler dev` (repo root) and `cd world && npx wrangler dev --port 8788`.
- Build settings (Cloudflare > Workers & Pages > import repo): build command empty, deploy command
  `npx wrangler deploy`; root directory `/` for customsnepal, `world` for world.
- Domains: customsnepal.com's DNS moves to Cloudflare first (copy the mail records: MX `mail.customsnepal.com`
  and the cPanel mail/webmail records stay DNS-only), then add the custom domains to the Workers, then remove them
  from Vercel.
