"""Phase 3 SEO: generate real, crawlable static content pages from the tariff data.

Emits (into public/, served statically by Vercel with cleanUrls):
  /seo.css                      shared, on-brand stylesheet (cached across pages)
  /tariff        (tariff.html)  index of all sections -> chapters
  /tariff/<NN>   (tariff/NN.html) one page per chapter: every HS line + duty, chapter notes
and rewrites public/sitemap.xml to include the homepage + /tariff + every chapter.

These pages are lightweight (they do NOT load the 2.9 MB app bundle); each HS code links
into the app's detail view (/#hs-<code>) so users can go interactive. Design mirrors the
app (navy, system font stack, light/dark) but is self-contained. No change to the app itself.

Run after assemble.py:  python3 scripts/seo_pages.py
"""
import pathlib, json, re, datetime, html
from nav import render_nav, OTHER_SITES, NAV_CSS
import links

root = pathlib.Path(__file__).resolve().parents[1]
D = json.loads((root / 'data' / 'tariff.json').read_text(encoding='utf-8'))
FAQ = json.loads((root / 'data' / 'faq.json').read_text(encoding='utf-8'))['faqs']
pub = root / 'public'
(pub / 'tariff').mkdir(parents=True, exist_ok=True)

SITE = 'https://www.customsnepal.com'
TODAY = datetime.date.today().isoformat()
YEAR = '2026/27'      # as printed on the Department of Customs tariff ("Customs Tariff 2026/2027")
FY_BS = '2083/84'     # the same tariff year in Nepal's Bikram Sambat fiscal year

def esc(s):
    return html.escape(str(s if s is not None else ''), quote=True)

# ---- rate formatting (mirrors the app's num()/pct()) ----
def num(v):
    if v is None or v == '':
        return None
    if str(v).strip().lower() == 'free':
        return 0.0
    try:
        return float(v)
    except ValueError:
        return None

def pct(v):
    n = num(v)
    if n is None:
        return esc(v) if v else 'Not stated'
    if n == 0:
        return 'Free'
    return (str(int(n)) if n == int(n) else str(n)) + '%'

def duty_cls(v):
    n = num(v)
    if n is None:
        return 'd-spec'
    return 'd-free' if n == 0 else 'd-low' if n <= 10 else 'd-mid' if n <= 20 else 'd-hi'

def label(desc, path):
    if not path or not re.match(r'^other\b', desc or '', re.I):
        return desc
    for p in reversed(path):
        if p and not re.match(r'^other$', p, re.I):
            return p + ' — ' + desc
    return desc

# ---- build chapter -> rows, grouped by heading ----
chapters = D['chapters']          # {'1': {t,s,n,pg}, ...}
heads = D['heads']                # {'01.01': [title, ch], ...}
sections = D['sections']          # [{n,t,f,notes}, ...]
strs = D['strs']

by_ch = {}
for r in D['rows']:
    code, desc, pids, unit, saarc, gen = r[0], r[1], r[2], r[3], r[4], r[5]
    ch = int(code[:2])
    h = code[:2] + '.' + code[2:4]
    path = [strs[p] for p in pids]
    by_ch.setdefault(ch, []).append({'code': code, 'desc': desc, 'path': path,
                                     'unit': unit, 's': saarc, 'g': gen, 'h': h})

def section_of(ch):
    s = None
    for x in sections:
        if x['f'] <= ch:
            s = x
    return s

CHAPTERS = sorted(by_ch.keys())

# ---- shared stylesheet ----
CSS = """
:root{--bg:#F8FAFC;--card:#fff;--fg:#0B1220;--fg2:#334155;--muted:#5B6878;--border:#E2E8F0;
--navy:#1B2A45;--accent:#4A66BF;--accent-bg:#E8EDFA;--free:#15803D;--free-bg:#DCFCE7;--low:#0369A1;--low-bg:#E0F0FA;
--mid:#A15C07;--mid-bg:#FEF3C7;--hi:#B91C1C;--hi-bg:#FEE2E2;--spec:#475569;--spec-bg:#EEF2F6;
--f:-apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",Roboto,system-ui,sans-serif;
--mono:ui-monospace,"SF Mono",SFMono-Regular,Menlo,Consolas,monospace}
@media(prefers-color-scheme:dark){:root{--bg:#0B1120;--card:#131C2E;--fg:#F1F5F9;--fg2:#CBD5E1;--muted:#94A3B8;--border:#243047;
--navy:#E2E8F0;--accent:#7A93E6;--accent-bg:#1C2743;--free:#4ADE80;--free-bg:#0F2E1C;--low:#38BDF8;--low-bg:#0C2A40;
--mid:#FBBF24;--mid-bg:#33260A;--hi:#F87171;--hi-bg:#3A1414;--spec:#94A3B8;--spec-bg:#1A2436;color-scheme:dark}}
*{box-sizing:border-box}
html,body{overflow-x:hidden;overflow-x:clip}
body{margin:0;background:var(--bg);color:var(--fg);font-family:var(--f);line-height:1.5;-webkit-font-smoothing:antialiased}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
p a:not([class]),.fineprint a,.note a{text-decoration:underline;text-underline-offset:2px;text-decoration-thickness:1px}
.wrap{max-width:760px;margin:0 auto;padding:0 16px}
header.top{background:var(--navy);color:#fff;position:sticky;top:0;z-index:40}
@media(prefers-color-scheme:dark){header.top{background:#0B1428}}
header.top .wrap{display:flex;align-items:center;gap:10px;min-height:56px;max-width:1060px}
header.top .wrap.topbar{gap:14px}
.topnav{display:flex;gap:2px;margin-left:auto;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.topnav::-webkit-scrollbar{display:none}
.topnav a{color:rgba(255,255,255,.72);font-size:.9rem;font-weight:700;padding:8px 12px;border-radius:10px;white-space:nowrap}
.topnav a:hover{background:rgba(255,255,255,.1);color:#fff;text-decoration:none}
.topnav a.cur{background:var(--accent);color:#fff}
.logo{display:inline-flex;align-items:center;gap:10px;color:#fff;font-weight:700;font-size:1.02rem;letter-spacing:-.01em;white-space:nowrap;text-decoration:none}
.logo:hover{text-decoration:none}
.logo .mark{width:32px;height:32px;border-radius:9px;background:var(--accent);color:#fff;display:grid;place-items:center;font:700 .72rem var(--mono)}
.logo .lt{display:flex;flex-direction:column;line-height:1.12}
.logo small{display:block;font-weight:400;font-size:.72rem;color:rgba(255,255,255,.65);letter-spacing:0}
@media(prefers-color-scheme:dark){header.top .logo{color:#F1F5F9}}
.crumb{font-size:.82rem;color:var(--muted);padding:12px 0 0}
.crumb a{color:var(--muted)}
h1{font-size:1.6rem;letter-spacing:-.02em;margin:.4em 0 .2em}
h2.sec{font-size:1.15rem;letter-spacing:-.01em;margin:1.6em 0 .4em;padding-bottom:.3em;border-bottom:1px solid var(--border)}
h3.head{font-size:.95rem;color:var(--fg2);margin:1.4em 0 .5em;font-family:var(--mono)}
.lede{color:var(--fg2);font-size:1.02rem;max-width:70ch}
.tools{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0}
.btn{display:inline-block;background:var(--accent);color:#fff;padding:9px 14px;border-radius:9px;font-weight:600;font-size:.9rem}
.btn.ghost{background:var(--accent-bg);color:var(--accent)}
.tscroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:.3em 0 1em}
.tbl{width:100%;border-collapse:collapse;font-size:.9rem;min-width:540px}
.tbl th,.tbl td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--border);vertical-align:top}
.tbl th{font-size:.72rem;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);font-weight:600}
.tbl td.code{font-family:var(--mono);white-space:nowrap;font-size:.85rem}
.tbl td.unit{color:var(--muted);white-space:nowrap}
.duty{display:inline-block;font-weight:700;font-size:.8rem;padding:2px 7px;border-radius:6px;white-space:nowrap}
.d-free{background:var(--free-bg);color:var(--free)}.d-low{background:var(--low-bg);color:var(--low)}
.d-mid{background:var(--mid-bg);color:var(--mid)}.d-hi{background:var(--hi-bg);color:var(--hi)}.d-spec{background:var(--spec-bg);color:var(--spec)}
.note{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:14px 16px;margin:1em 0;font-size:.9rem;color:var(--fg2);white-space:pre-wrap}
.note summary{cursor:pointer;font-weight:600;color:var(--fg)}
.chgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;margin:.6em 0 1.4em}
.chcard{display:block;background:var(--card);border:1px solid var(--border);border-radius:12px;padding:12px 14px;color:var(--fg)}
.chcard:hover{border-color:var(--accent);text-decoration:none}
.chcard .n{font-family:var(--mono);font-size:.75rem;color:var(--muted)}
.chcard .t{font-weight:600;display:block;margin-top:2px}
.chcard .c{font-size:.78rem;color:var(--muted)}
.pager{display:flex;justify-content:space-between;gap:10px;margin:1.6em 0;font-size:.9rem}
footer{border-top:1px solid var(--border);margin-top:2em;padding:20px 0 40px;color:var(--muted);font-size:.82rem}
footer a{color:var(--muted)}
"""

# ---- guarded analytics (same as assemble.py: live domain only) ----
ANALYTICS = ("<meta name=\"google-adsense-account\" content=\"ca-pub-2178461169570588\"><script>(function(){var h=location.hostname;"
             "if(h.indexOf('customsnepal.com')<0&&h.indexOf('vercel.app')<0)return;if(navigator.webdriver||/HeadlessChrome|Lighthouse|PhantomJS/.test(navigator.userAgent))return;"
             "if(/(^|\\.)customsnepal\\.com$/.test(h)&&h.indexOf('world.')!==0){var a=document.createElement('script');a.async=true;a.crossOrigin='anonymous';a.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2178461169570588';document.head.appendChild(a);}"
             "var g=document.createElement('script');g.async=true;g.src='https://www.googletagmanager.com/gtag/js?id=G-T1FQWWL2VV';document.head.appendChild(g);"
             "window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('js',new Date());gtag('config','G-T1FQWWL2VV',{content_group:location.pathname.split('/')[1]||'home'});"
             "})();</script>")

FAVICON = ("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E"
           "%3Crect width=%2732%27 height=%2732%27 rx=%277%27 fill=%27%230F172A%27/%3E"
           "%3Ctext x=%2716%27 y=%2721%27 font-family=%27monospace%27 font-size=%2713%27 font-weight=%27700%27 "
           "fill=%27white%27 text-anchor=%27middle%27%3EHS%3C/text%3E%3C/svg%3E")

def page_head(title, desc, path, breadcrumb):
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": b[0],
                               **({"item": SITE + b[1]} if b[1] else {})}
                              for i, b in enumerate(breadcrumb)]}
    ldj = json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
    nav = render_nav(path, esc)
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<meta name="theme-color" content="#0F172A">'
        '<title>' + esc(title) + '</title>'
        '<meta name="description" content="' + esc(desc) + '">'
        '<link rel="canonical" href="' + SITE + path + '">'
        '<meta name="robots" content="index,follow,max-image-preview:large">'
        '<meta property="og:type" content="website"><meta property="og:site_name" content="Customs Nepal">'
        '<meta property="og:title" content="' + esc(title) + '">'
        '<meta property="og:description" content="' + esc(desc) + '">'
        '<meta property="og:url" content="' + SITE + path + '">'
        '<meta property="og:image" content="' + SITE + '/og.png">'
        '<meta name="twitter:card" content="summary_large_image">'
        '<link rel="icon" href="' + FAVICON + '"><link rel="apple-touch-icon" href="/icon-180.png">'
        '<link rel="stylesheet" href="/seo.css">'
        '<script type="application/ld+json">' + ldj + '</script>'
        + ANALYTICS +
        '</head><body>'
        '<header class="top"><div class="wrap topbar">'
        '<a class="logo" href="/" aria-label="Customs Nepal — home"><span class="mark">HS</span><span class="lt">Customs Nepal<small>HS codes, duty &amp; trade</small></span></a>'
        '<nav class="topnav">' + nav + '</nav></div></header>'
        '<div class="wrap">'
    )

def crumb_html(breadcrumb):
    parts = []
    for name, p in breadcrumb:
        if p:
            parts.append('<a href="' + p + '">' + esc(name) + '</a>')
        else:
            parts.append(esc(name))
    return '<nav class="crumb">' + ' › '.join(parts) + '</nav>'

FOOT = ('<footer><div class="wrap">'
        '<p><b>Official sources:</b> Government of Nepal, '
        '<a href="https://www.customs.gov.np" target="_blank" rel="noopener noreferrer">Department of Customs (customs.gov.np)</a> '
        '— Customs Tariff ' + YEAR + ' (HS 2022 nomenclature) — and the '
        '<a href="https://www.mof.gov.np" target="_blank" rel="noopener noreferrer">Ministry of Finance (mof.gov.np)</a>. '
        'Duty rates are shown as printed. This is a search aid and estimate, not an official classification or '
        'customs assessment — confirm the final HS code and taxes with the customs office or your clearing agent.</p>'
        '<p><b>Not a government website.</b> Customs Nepal is an independent, privately operated reference tool. '
        'It is not affiliated with, endorsed by, or representing the Government of Nepal.</p>'
        '<p><a href="/">Home</a> · <a href="/tariff">All chapters</a> · <a href="/tariff/2083-84-changes">What changed in 2083/84</a> · <a href="/import-duty">Import duty by product</a> · <a href="/faq">FAQ</a> · '
        '<a href="/#calc">Duty calculator</a> · <a href="/#ai">Ask AI</a> · <a href="/about">About</a> · '
        '© customsnepal.com</p>' + OTHER_SITES + '</div></footer>'
        '</body></html>')

# ---- chapter pages ----
for idx, ch in enumerate(CHAPTERS):
    rows = by_ch[ch]
    meta = chapters.get(str(ch), {})
    ctitle = meta.get('t', 'Chapter %d' % ch)
    notes = meta.get('n', '')
    sec = section_of(ch)
    nn = '%02d' % ch
    path = '/tariff/' + nn
    title = 'Chapter %s: %s — HS Codes & Customs Duty | Nepal Tariff %s' % (nn, ctitle, YEAR)
    if len(title) > 68:
        title = 'Ch %s %s — HS Codes & Duty | Customs Nepal' % (nn, ctitle)
    desc = ('Nepal customs import duty and HS codes for %s (Chapter %s, Customs Tariff %s). %d tariff lines '
            'with general and SAARC duty rates and units.' % (ctitle, nn, YEAR, len(rows)))
    bc = [('Home', '/'), ('Tariff ' + YEAR, '/tariff')]
    if sec:
        bc.append(('Section ' + sec['n'], '/tariff'))
    bc.append(('Chapter ' + nn, ''))

    out = [page_head(title, desc, path, bc), crumb_html(bc)]
    out.append('<h1>Chapter %s — %s</h1>' % (nn, esc(ctitle)))
    out.append('<p class="lede">Nepal Customs Tariff %s import duty rates and %d HS code lines for '
               '<b>%s</b>%s. Each code shows the general and SAARC customs duty; tap a code to open the '
               'full breakdown and landed-cost estimate.</p>'
               % (YEAR, len(rows), esc(ctitle), (' (Section %s — %s)' % (sec['n'], esc(sec['t'])) if sec else '')))
    out.append('<div class="tools"><a class="btn" href="/">Search all HS codes</a>'
               '<a class="btn ghost" href="/#calc">Import duty calculator</a></div>')
    _al = links.aliases_in_chapter(nn, 10)
    if _al:
        out.append('<p class="xlink"><b>Duty by product name in this chapter:</b> ' +
                   ' · '.join('<a href="%s">%s</a>' % (h, esc(n)) for h, n in _al) + '</p>')

    # group by heading
    seen = []
    groups = {}
    for r in rows:
        if r['h'] not in groups:
            groups[r['h']] = []
            seen.append(r['h'])
        groups[r['h']].append(r)
    for h in seen:
        htitle = heads.get(h, ['', 0])[0]
        out.append('<h3 class="head">%s — %s</h3>' % (esc(h), esc(htitle)))
        out.append('<div class="tscroll"><table class="tbl"><thead><tr><th>HS code</th><th>Description</th><th>Unit</th>'
                   '<th>General duty</th><th>SAARC duty</th></tr></thead><tbody>')
        for r in groups[h]:
            lab = label(r['desc'], r['path'])
            out.append('<tr><td class="code"><a href="/#hs-%s">%s</a></td><td>%s</td><td class="unit">%s</td>'
                       '<td><span class="duty %s">%s</span></td><td><span class="duty %s">%s</span></td></tr>'
                       % (esc(r['code']), esc(r['code']), esc(lab), esc(r['unit'] or '—'),
                          duty_cls(r['g']), pct(r['g']), duty_cls(r['s']), pct(r['s'])))
        out.append('</tbody></table></div>')

    if notes:
        out.append('<details class="note"><summary>Chapter %s legal notes</summary>\n%s</details>' % (nn, esc(notes)))

    # pager
    prev_ch = CHAPTERS[idx - 1] if idx > 0 else None
    next_ch = CHAPTERS[idx + 1] if idx < len(CHAPTERS) - 1 else None
    pg = '<div class="pager">'
    pg += ('<a href="/tariff/%02d">← Chapter %02d: %s</a>' % (prev_ch, prev_ch, esc(chapters.get(str(prev_ch), {}).get('t', ''))) if prev_ch else '<span></span>')
    pg += ('<a href="/tariff/%02d">Chapter %02d: %s →</a>' % (next_ch, next_ch, esc(chapters.get(str(next_ch), {}).get('t', ''))) if next_ch else '<span></span>')
    pg += '</div>'
    out.append(pg)
    out.append('<p><a href="/tariff">← All chapters of the Nepal Customs Tariff %s</a></p>' % YEAR)
    out.append('</div>' + FOOT)
    (pub / 'tariff' / (nn + '.html')).write_text(''.join(out), encoding='utf-8')

# ---- tariff index ----
# Dec 2026 (Search Console, 3 months): "custom tariff nepal 2083 84 pdf" 98 impr. at 4.4, "bhansar rate in nepal 2083 pdf
# download" 72 at 6.9, "custom tariff nepal" 379 at 8.7, "nepal bhansar rate list" 317 at 4.5. This is the landing page
# for all of them: the official PDF links (from data/sources/customs_files.csv, the customs.gov.np crawl), the date the
# tariff took effect, what changed (summarised from /tariff/2083-84-changes, which cites its sources) and a way into search.
import csv as _csv, collections as _col2

def _src_files():
    out = []
    with open(root / 'data/sources/customs_files.csv', encoding='utf-8') as fh:
        for r in _csv.DictReader(fh):
            if r['category'] in ('/category/customs-tariff-rates/', '/category/unified-tariff-rates/') and r['file'].startswith('https://'):
                out.append((r['category'], r['link_text'].strip(), r['file'].strip(), r['page'].strip()))
    return out

_SRCF = _src_files()
_pdf = lambda cat, needle: next((f for c, t, f, _ in _SRCF if c == cat and needle in t), None)
PDF_EN = _pdf('/category/customs-tariff-rates/', '2026-27')
PDF_INT = _pdf('/category/unified-tariff-rates/', '२०८३')
PAGE_EN = 'https://customs.gov.np/content/50/customs-tarrif/'
PAGE_INT = 'https://customs.gov.np/content/46/integrated-tariff-rate/'
if not PDF_EN:
    raise SystemExit('seo_pages: the Customs Tariff 2026-27 PDF is missing from data/sources/customs_files.csv')
_ND = str.maketrans('०१२३४५६७८९।', '0123456789/')
_EARLIER = [(t.translate(_ND).replace('-', '/'), f) for c, t, f, _ in _SRCF
            if c == '/category/unified-tariff-rates/' and f != PDF_INT][:3]   # 2082/83, 2081/82, 2080/81 integrated tariffs
_ext = lambda url, text: '<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (esc(url), text)
_gen = _col2.Counter(num(r[5]) for r in D['rows'])
_tiers = sorted(v for v in _gen if v is not None)
_nspec = sum(1 for r in D['rows'] if num(r[5]) is None and str(r[5]).strip()
             and 'corresponding new articles' not in str(r[5]))      # same count as /tariff/2083-84-changes
_fmtr = lambda v: 'Free (0%)' if v == 0 else '%g%%' % v

title = 'Nepal Customs Tariff %s (PDF + Searchable)' % FY_BS
desc = ('Nepal customs tariff %s (%s), भन्सार दर %s: official PDF download plus every HS code with general and SAARC '
        'duty, searchable. %s lines.' % (FY_BS, YEAR, FY_BS, format(len(D['rows']), ',')))
assert len(title) <= 60 and len(desc) <= 155, (len(title), len(desc))
TFAQ = [
    ('Where can I download the Nepal Customs Tariff %s PDF?' % FY_BS,
     'The Department of Customs publishes the Customs Tariff %s (FY %s) as a PDF on its Customs Tariff page at '
     'customs.gov.np, and the integrated tariff (एकीकृत भन्सार महसुल दरबन्दी, in Nepali, with the VAT and excise columns) on its '
     'Integrated Tariff page. This page links to both files. Every rate on Customs Nepal is transcribed from the official '
     'tariff and can be searched by product or HS code.' % (YEAR, FY_BS)),
    ('When did the %s customs tariff take effect?' % FY_BS,
     'Fiscal year %s began on 1 Shrawan 2083 (17 July 2026), with the Finance Act 2083 in force. The budget was presented on '
     '15 Jestha 2083 (29 May 2026), and some Finance Bill measures applied from that day. The tariff book itself does not '
     'print a start date.' % FY_BS),
    ('What is भन्सार दर (bhansar dar)?',
     'भन्सार दर (bhansar dar) is Nepali for the customs duty rate: the percentage, or the amount per unit, charged on an '
     'import under its HS code. The %s tariff has %d general ad-valorem rates (%s) and %s lines with specific or '
     'compound rates.' % (FY_BS, len(_tiers), ', '.join(_fmtr(t) for t in _tiers), format(_nspec, ','))),
]
tfaq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in TFAQ]}
ds_ld = {"@context": "https://schema.org", "@type": "Dataset", "name": "Nepal Customs Tariff %s (%s)" % (FY_BS, YEAR),
         "alternateName": "भन्सार दर %s" % FY_BS, "url": SITE + '/tariff', "inLanguage": ["en", "ne"],
         "description": "Import duty (general and SAARC rates) for all %s HS code lines of the Nepal Customs Tariff %s, "
                        "transcribed from the Department of Customs PDF." % (format(len(D['rows']), ','), YEAR),
         "creator": {"@type": "GovernmentOrganization", "name": "Department of Customs, Government of Nepal", "url": "https://www.customs.gov.np"},
         "isBasedOn": PDF_EN,
         "distribution": [{"@type": "DataDownload", "encodingFormat": "application/pdf", "contentUrl": PDF_EN}]}
bc = [('Home', '/'), ('Tariff ' + YEAR, '')]
out = [page_head(title, desc, '/tariff', bc).replace('</head>', ''.join(
           '<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace('</', '<\\/') + '</script>'
           for x in (tfaq_ld, ds_ld)) + '</head>', 1), crumb_html(bc)]
out.append('<h1>Nepal Customs Tariff %s (PDF + searchable) <span class="h1np" lang="ne">भन्सार दर %s</span></h1>' % (FY_BS, FY_BS))
out.append('<p class="lede">The <b>Nepal Customs Tariff %s</b> (%s, HS 2022) is the Department of Customs&rsquo; schedule of '
           'import duty — the <i>bhansar dar</i> — for every HS code. It applies to fiscal year %s, which began on '
           '<b>1 Shrawan 2083 (17 July 2026)</b>. Download the official PDF below, or search all %s lines and their general and '
           'SAARC duty here.</p>' % (FY_BS, YEAR, FY_BS, format(len(D['rows']), ',')))
out.append('<form class="tsearch" action="/" method="get" role="search" aria-label="Search the tariff">'
           '<label class="vh" for="tq">Product name or HS code</label>'
           '<input id="tq" name="q" type="search" autocomplete="off" placeholder="Product or HS code, e.g. solar panel, 8517 or मोबाइल">'
           '<button type="submit" class="btn">Search the tariff</button></form>')
out.append('<h2>Customs Tariff %s PDF download</h2>' % FY_BS)
out.append('<ul class="pdfs"><li>%s — English, published by the Department of Customs (%s).</li>'
           % (_ext(PDF_EN, '<b>Customs Tariff %s (FY %s) — official PDF</b>' % (YEAR, FY_BS)), _ext(PAGE_EN, 'tariff page')))
if PDF_INT:
    out.append('<li>%s — Nepali, with the VAT and excise columns (%s).</li>'
               % (_ext(PDF_INT, '<b lang="ne">एकीकृत भन्सार महसुल दरबन्दी २०८३/०८४</b> (integrated tariff %s)' % FY_BS),
                  _ext(PAGE_INT, 'integrated tariff page')))
out.append('</ul>')
if _EARLIER:
    out.append('<p class="fineprint">Earlier years (integrated tariff, Nepali): %s. Older editions are on the %s.</p>'
               % (' · '.join(_ext(f, esc(t)) for t, f in _EARLIER), _ext(PAGE_EN, 'Department of Customs tariff page')))
out.append('<p>The PDFs are the legal text; links open the files on the government&rsquo;s servers. The rates on this site are '
           'transcribed from them, with the source page noted in each code&rsquo;s detail view. Customs Nepal does not re-host the files.</p>')
out.append('<h2>What changed from 2082/83</h2>')
out.append('<ul><li>Customs duty tiers cut from <b>11 to 7</b>. In the published tariff the general column uses exactly %d '
           'ad-valorem rates: %s.</li>'
           '<li>Lower duty on <b>273 industrial raw materials</b>, kept at least one tier below the finished goods made from them.</li>'
           '<li>Customs-point levies merged into a single <b>green tax</b>; excise abolished on 360 goods.</li>'
           '<li>A <b>50%% customs-duty concession</b> on petrol, kerosene and diesel under the Finance Bill 2083.</li></ul>'
           % (len(_tiers), ', '.join(_fmtr(t) for t in _tiers)))
out.append('<p><a href="/tariff/2083-84-changes">All the %s changes, with dates and sources &rarr;</a></p>' % FY_BS)
out.append('<h2>The %s tariff in numbers</h2>' % FY_BS)
out.append('<div class="tscroll"><table class="tbl"><thead><tr><th>General duty</th><th>Tariff lines</th></tr></thead><tbody>%s'
           '<tr><td>Specific or compound (Rs per unit)</td><td>%s</td></tr></tbody></table></div>'
           % (''.join('<tr><td>%s</td><td>%s</td></tr>' % (_fmtr(t), format(_gen[t], ',')) for t in _tiers), format(_nspec, ',')))
out.append('<p>Most-searched lines: %s. Or <a href="/import-duty">find the duty by product name</a> and work out the full tax with '
           'the <a href="/calculator">calculator</a> (<a href="/guides/custom-duty-in-nepal-how-it-is-calculated">how the duty is '
           'calculated</a>).</p>' % ' · '.join('<a href="/import-duty/%s">%s</a>' % (s, l) for s, l in
           (('mobile', 'mobile'), ('motorcycle', 'motorcycle'), ('tv', 'TV'), ('laptop', 'laptop'), ('gold', 'gold'),
            ('washing-machine', 'washing machine'), ('car', 'car'), ('solar-panel', 'solar panel'))))
out.append('<h2>Frequently asked questions</h2>' + ''.join('<h3 class="head">%s</h3><p>%s</p>' % (esc(q), esc(a)) for q, a in TFAQ))
out.append('<h2 class="sec">All chapters of the Customs Tariff %s</h2>' % FY_BS)
out.append('<p>Pick a chapter to see every HS code in it with its general and SAARC import duty (bhansar rate).</p>')
# chapter tiles: icon, the most common duty rate, and a shade for how much Nepal imports under it
import viz as _viz, collections as _col
try:
    _ST = json.loads((root / 'data/stats.json').read_text(encoding='utf-8'))
    _CHIMP = {int(r[0]): float(r[2] or 0) for r in _ST.get('chapters', [])}
    _STFY = _ST.get('fy', '')
except Exception:
    _CHIMP, _STFY = {}, ''
_ranked = sorted((v for v in _CHIMP.values() if v > 0), reverse=True)
def _heat(c):
    v = _CHIMP.get(c, 0)
    if v <= 0 or not _ranked:
        return 0
    return 4 - min(3, int(_ranked.index(v) / max(1, len(_ranked)) * 4))
def _mode_rate(c):
    rs = [str(r['g']).strip() for r in by_ch[c] if str(r['g']).strip() not in ('', 'None')]
    if not rs:
        return ''
    m = _col.Counter(rs).most_common(1)[0][0]
    return 'Free' if m in ('0', '0.0') or m.lower() == 'free' else (m + '%' if re.fullmatch(r'[\d.]+', m) else m)
def _amt(th):
    r = th * 1000.0
    return ('Rs %.2f kharba' % (r / 1e11)) if r >= 1e11 else (('Rs %.1f arba' % (r / 1e9)) if r >= 1e9 else (('Rs %.0f crore' % (r / 1e7)) if r >= 1e7 else 'under Rs 1 crore'))
out.append('<p class="chkey"><span>Shade shows how much Nepal imported under the chapter%s:</span> <i class="h1"></i>least <i class="h2"></i><i class="h3"></i><i class="h4"></i>most</p>'
           % ((' in FY ' + esc(_STFY)) if _STFY else ''))
for sec in sections:
    sec_chs = [c for c in CHAPTERS if section_of(c) is sec]
    if not sec_chs:
        continue
    out.append('<h2 class="sec">Section %s — %s</h2>' % (esc(sec['n']), esc(sec['t'])))
    out.append('<div class="chgrid">')
    for c in sec_chs:
        nn = '%02d' % c
        ct = chapters.get(str(c), {}).get('t', '')
        mr = _mode_rate(c); iv = _CHIMP.get(c, 0)
        out.append('<a class="chcard h%d" href="/tariff/%s"><span class="ic" aria-hidden="true">%s</span><span class="n">Chapter %s</span>'
                   '<span class="t">%s</span><span class="c">%d HS codes%s</span>%s</a>'
                   % (_heat(c), nn, _viz.chap_icon(nn), nn, esc(ct), len(by_ch[c]), (' · mostly ' + esc(mr)) if mr else '',
                      ('<span class="v">%s imported</span>' % _amt(iv)) if iv > 0 else ''))
    out.append('</div>')
out.append('</div>' + FOOT)
(pub / 'tariff.html').write_text(''.join(out), encoding='utf-8')

# ---- FAQ page (crawlable, answer-engine friendly; FAQ source shared with assemble.py) ----
title = 'Nepal Customs & HS Code FAQ — Duty, VAT & Landed Cost | Customs Nepal'
desc = ('Answers to common questions about Nepal HS codes, customs duty, VAT (13%%), SAARC preferential '
        'rates and landed cost, based on the official Customs Tariff %s.' % YEAR)
bc = [('Home', '/'), ('FAQ', '')]
out = [page_head(title, desc, '/faq', bc), crumb_html(bc)]
out.append('<h1>Nepal customs &amp; HS code — frequently asked questions</h1>')
out.append('<p class="lede">Clear, plain-language answers about HS codes, customs duty, VAT and landed cost in '
           'Nepal, based on the official Customs Tariff %s. Customs Nepal is an independent reference tool, '
           'not a government website.</p>' % YEAR)
out.append('<div class="tools"><a class="btn" href="/">Search HS codes</a>'
           '<a class="btn ghost" href="/#calc">Duty &amp; landed-cost calculator</a></div>')
for f in FAQ:
    out.append('<h2 class="sec">%s</h2><p>%s</p>' % (esc(f['q']), esc(f['a'])))
out.append('<p style="margin-top:1.6em"><a href="/tariff">Browse the full Nepal Customs Tariff %s →</a></p>' % YEAR)
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "url": SITE + "/faq", "inLanguage": "en",
          "mainEntity": [{"@type": "Question", "name": f['q'],
                          "acceptedAnswer": {"@type": "Answer", "text": f['a']}} for f in FAQ]}
out.append('<script type="application/ld+json">' + json.dumps(faq_ld, ensure_ascii=False).replace('</', '<\\/') + '</script>')
out.append('</div>' + FOOT)
(pub / 'faq.html').write_text(''.join(out), encoding='utf-8')

# ---- 404 page (Vercel serves public/404.html for any path with no file and no rewrite) ----
bc = [('Home', '/'), ('Page not found', '')]
h404 = page_head('Page not found | Customs Nepal', 'This page does not exist on Customs Nepal.', '/404', bc)
h404 = h404.replace('<link rel="canonical" href="' + SITE + '/404">', '').replace(
    '<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex">')
out = [h404, crumb_html(bc), '<h1>Page not found</h1>',
       '<p class="lede">There is no page at this address. It may have moved, or the link may be mistyped.</p>',
       '<div class="tools"><a class="btn" href="/">Search HS codes</a><a class="btn ghost" href="/tariff">Customs Tariff %s</a>'
       '<a class="btn ghost" href="/import-duty">Import duty by product</a><a class="btn ghost" href="/calculator">Calculator</a></div>' % YEAR,
       '</div>' + FOOT]
(pub / '404.html').write_text(''.join(out), encoding='utf-8')

# ---- shared stylesheet ----
UI_CSS = """
.tsearch{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0 8px;max-width:640px}.tsearch input{flex:1 1 240px;min-width:0;font:inherit;font-size:1rem;padding:11px 14px;border-radius:12px;border:1.5px solid var(--border);background:var(--card);color:var(--fg)}
.tsearch input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}.tsearch .btn{border:0;cursor:pointer;font:inherit;font-weight:700;transition:filter .15s}.tsearch .btn:hover{filter:brightness(1.08)}.tsearch .btn:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.vh{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.pdfs{padding-left:1.2em}.pdfs li{margin:.4em 0;line-height:1.55}
.chcard{position:relative;border-left:5px solid var(--border)}.chcard .ic{font-size:1.5rem;line-height:1;display:block;margin-bottom:6px}
.chcard .v{display:block;font-size:.76rem;font-weight:700;color:var(--fg2);margin-top:4px}
.chcard.h1{border-left-color:#cfe1f7}.chcard.h2{border-left-color:#8fb8ea}.chcard.h3{border-left-color:#4a8bd8}.chcard.h4{border-left-color:#184e9e}
.chkey{font-size:.8rem;color:var(--muted);display:flex;align-items:center;gap:6px;flex-wrap:wrap}.chkey i{display:inline-block;width:18px;height:10px;border-radius:3px}
.chkey .h1{background:#cfe1f7}.chkey .h2{background:#8fb8ea}.chkey .h3{background:#4a8bd8}.chkey .h4{background:#184e9e}
.cstack{margin:14px 0 6px;display:grid;gap:14px}.cstack .cs-l{display:flex;justify-content:space-between;gap:10px;font-size:.9rem;font-weight:700;margin-bottom:6px}
.cstack .cs-l span{font-weight:400;color:var(--muted)}
.cs-bar{display:flex;height:38px;border-radius:10px;overflow:hidden;background:var(--border)}
.cs-bar i{display:flex;align-items:center;justify-content:center;font-style:normal;font-size:.74rem;font-weight:700;color:#fff;white-space:nowrap;overflow:hidden;min-width:2px}
.cs-bar .c{background:#64748b}.cs-bar .d{background:#eb6834}.cs-bar .v{background:#2a78d6}.cs-bar .o{background:#9a3412}
.cs-key{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:.8rem;color:var(--fg2);margin-top:6px}.cs-key i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px}
.cs-key .c{background:#64748b}.cs-key .d{background:#eb6834}.cs-key .v{background:#2a78d6}.cs-key .o{background:#9a3412}
"""
import family
(pub / 'seo.css').write_text(CSS + NAV_CSS.strip() + UI_CSS + family.CSS, encoding='utf-8')

# ---- sitemap (homepage + tariff index + every chapter) ----
# App routes (/calculator, /imports, /exports, /trade-data, /ask-ai, /browse, /about, /privacy) are added by
# app_pages.py, which gives each its own static HTML. Never list a path here that has no real page of its own.
urls = [(SITE + '/', '1.0', 'weekly'), (SITE + '/tariff', '0.9', 'monthly'),
        (SITE + '/faq', '0.7', 'monthly')]
for ch in CHAPTERS:
    urls.append((SITE + '/tariff/%02d' % ch, '0.7', 'monthly'))
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for loc, pr, cf in urls:
    sm.append('  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq><priority>%s</priority></url>'
              % (loc, TODAY, cf, pr))
sm.append('</urlset>')
(pub / 'sitemap.xml').write_text('\n'.join(sm) + '\n', encoding='utf-8')

print('seo_pages: %d chapter pages + tariff index + FAQ (%d Q) + seo.css; sitemap has %d URLs'
      % (len(CHAPTERS), len(FAQ), len(urls)))
