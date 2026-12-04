"""Standalone "who we are" pages: /about, /contact, /terms, /privacy.

Until Dec 2026 /about and /privacy were copies of the app shell (scripts/app_pages.py) with one section shown and
every tool screen (search, calculator, invoice maker, trade explorer…) hidden in the same HTML. Crawlers and
reviewers saw the whole app on the About and Privacy pages, and /contact and /terms did not exist. Google AdSense
turned the site down for "low value content" on 26 Nov 2026; a clear publisher, contact route, terms and an
advertising disclosure in the privacy policy are part of the fix (see DOCUMENTATION.md "AdSense").

Plain pages on the shared chrome (scripts/pagekit.py). The FAQ that used to sit in the app's About section
(data/faq.json) is shown on /about. Run after app_pages.py and before meta_pass.py:
    python3 scripts/trust_pages.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pagekit as k
from statsfields import TARIFF_FY, TARIFF_FY_AD

root = k.root
pub = k.pub
esc = k.esc
SITE = k.SITE
EMAIL = 'info@customsnepal.com'
PUBLISHER = 'Evolve Tech Pvt. Ltd.'
UPDATED = '4 December 2026'          # change when the wording of these pages changes

T = json.loads((root / 'data/tariff.json').read_text(encoding='utf-8'))
S = json.loads((root / 'data/stats.json').read_text(encoding='utf-8'))
OF = json.loads((root / 'data/offices.json').read_text(encoding='utf-8'))
FAQ = json.loads((root / 'data/faq.json').read_text(encoding='utf-8'))['faqs']
DEP = OF['department']
NLINES = format(len(T['rows']), ',')
FY = S['fy']
N_DUTY = sum(1 for p in (pub / 'import-duty').glob('*.html'))
N_INS = sum(1 for p in (pub / 'insights').glob('*.html'))
N_GUIDES = sum(1 for p in (pub / 'guides').glob('*.html')) if (pub / 'guides').exists() else 0
N_PARTNERS = sum(1 for p in (pub / 'trade-partner').glob('*.html'))
N_OFFICES = sum(1 for p in (pub / 'customs-office').glob('*.html'))
N_EXPORT = sum(1 for p in (pub / 'export').glob('*.html'))

CSS = ('<style>.tp h2{font-size:1.15rem;letter-spacing:-.01em;margin:1.7em 0 .45em;padding-bottom:.3em;border-bottom:1px solid var(--border)}'
       '.tp h3{font-size:1rem;margin:1.2em 0 .3em}.tp p,.tp li{line-height:1.6;max-width:70ch}.tp ul,.tp ol{padding-left:1.3em}'
       '.tp li{margin:.25em 0}.tp .upd{color:var(--muted);font-size:.85rem;margin:.2em 0 1.2em}'
       '.tp .box{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:14px 16px;margin:1em 0}'
       '.tp .box p{margin:.3em 0}.tp dl{display:grid;grid-template-columns:max-content 1fr;gap:.35em 1em;margin:.6em 0}'
       '.tp dt{font-weight:600}.tp dd{margin:0}@media(max-width:560px){.tp dl{grid-template-columns:1fr}.tp dd{margin-bottom:.5em}}</style>')
SRC = ('<b>About this page:</b> written and maintained by the Customs Nepal team at %s, Kathmandu. Last reviewed %s.'
       % (PUBLISHER, UPDATED))


def page(path, title, desc, crumb, h1, lede, body, extra_ld=None):
    bc = [('Home', '/'), (crumb, '')]
    head = k.page_head(title, desc, path, bc, extra_ld=extra_ld)
    out = [head.replace('</head>', CSS + '</head>', 1), k.crumb_html(bc), '<article class="tp">',
           '<h1>%s</h1>' % h1, '<p class="lede">%s</p>' % lede, '<p class="upd">Last reviewed %s</p>' % UPDATED,
           body, '</article>', k.foot(SRC)]
    (pub / (path.strip('/') + '.html')).write_text(''.join(out), encoding='utf-8')
    return path


ORG = {"@context": "https://schema.org", "@type": "Organization", "@id": SITE + "/#org", "name": "Customs Nepal",
       "url": SITE + "/", "email": EMAIL, "logo": SITE + "/icon-512.png",
       "parentOrganization": {"@type": "Organization", "name": PUBLISHER, "address": {
           "@type": "PostalAddress", "addressLocality": "Kathmandu", "addressCountry": "NP"}},
       "sameAs": ["https://world.customsnepal.com/", "https://nepalpublicdata.com/"]}

# ---------------------------------------------------------------- /about
ABOUT = (
    '<h2>Who publishes Customs Nepal</h2>'
    '<p>Customs Nepal is published by <b>%(pub)s</b>, a private company in Kathmandu. Evolve Tech imports and installs '
    'display and audio-visual equipment, so it deals with Nepal customs in its own business: finding the right HS code, '
    'reading the tariff and working out what a shipment will really cost. Customs Nepal puts that information in one place '
    'for everyone who imports into Nepal, and is free to use.</p>'
    '<p>The same team also publishes <a href="https://world.customsnepal.com/">world.customsnepal.com</a> (HS codes and trade '
    'flows for every country) and <a href="https://nepalpublicdata.com/">nepalpublicdata.com</a> (Nepal government statistics '
    'in plain language).</p>'
    '<div class="box"><p><b>Disclosure.</b> Because Evolve Tech trades in display and AV equipment, it has a commercial interest '
    'in that sector. It has no influence over the duty rates or trade figures on this site, which are taken from the official '
    'publications listed below, and no product or supplier pays to appear on any page.</p></div>'

    '<h2>What you will find here</h2>'
    '<ul>'
    '<li><a href="/">HS code search</a> and <a href="/tariff">the full tariff by chapter</a>: all %(lines)s lines of the Nepal '
    'Customs Tariff %(ty)s (%(tyad)s), with the general rate, the SAFTA rate for India and SAARC, and the section and chapter notes.</li>'
    '<li><a href="/calculator">Landed-cost calculator</a> and <a href="/invoice">invoice maker</a>: customs duty, excise, 13%% VAT '
    'and the total cost in rupees.</li>'
    '<li><a href="/import-duty">Import duty by product</a>: %(nduty)s pages, one for each product Nepal actually imports, with '
    'the duty, a worked landed-cost example, how much Nepal imported and from which countries.</li>'
    '<li><a href="/guides">Guides</a>%(nguides)s: how importing works in Nepal, step by step — registration, documents, '
    'valuation, classification and clearance.</li>'
    '<li><a href="/insights">Insights</a> (%(nins)s articles), <a href="/trade-partners">%(npart)s country pages</a>, '
    '<a href="/customs-offices">%(noff)s customs offices</a>, <a href="/export">%(nexp)s export guides</a> and '
    '<a href="/import-rules">import permits by product</a>.</li>'
    '<li><a href="/ask-ai">Ask AI</a>: describe a product and get likely HS codes with the reasons, as a starting point.</li>'
    '</ul>'

    '<h2>Where the information comes from</h2>'
    '<ul>'
    '<li><b>Customs Tariff %(ty)s</b>, Department of Customs (<a href="https://www.customs.gov.np" target="_blank" rel="noopener noreferrer">customs.gov.np</a>): '
    'HS codes, descriptions, duty rates, section and chapter notes.</li>'
    '<li><b>Finance Act</b>, Ministry of Finance (<a href="https://www.mof.gov.np" target="_blank" rel="noopener noreferrer">mof.gov.np</a>): '
    'the yearly changes to customs duty, excise and VAT.</li>'
    '<li><b>Foreign trade statistics</b>, Department of Customs: imports and exports by HS code, country and customs office, '
    'FY %(fy)s and earlier years.</li>'
    '<li>For permits and procedures: the Department of Customs, the Department of Commerce, Supplies and Consumer Protection, '
    'and the agencies named on each page, linked where the rule is quoted.</li>'
    '</ul>'

    '<h2>How the pages are made and checked</h2>'
    '<p>Pages that show rates and figures — the tariff, the product pages, the country and office pages — are built '
    'automatically from the official files above, so every number can be traced to its source and all pages change together '
    'when the tariff or the statistics change. Before anything is published, the build checks the figures against each other: '
    'a product page cannot show country imports that add up to more than its total, every page must point to itself as the '
    'original, and every link must lead to a real page. Product names in the trade statistics often arrive with typing '
    'errors; these are corrected for display, and the official tariff wording is always shown next to the HS code.</p>'
    '<p>Guides and Insights articles are written by people on the team, from the laws, notices and data they cite, and are '
    're-read when the rules change. Each one shows the date it was last reviewed and links to its sources.</p>'
    '<p>Ask AI uses a third-party AI model with instructions limited to Nepal customs questions. Its answers are '
    'suggestions only; the site always shows the official tariff text for any code it suggests.</p>'

    '<h2>How often it is updated</h2>'
    '<ul><li>Duty rates: every fiscal year, when the Finance Act and the new Customs Tariff are published (usually in '
    'Jestha–Shrawan, May–July), and whenever a mid-year change is notified.</li>'
    '<li>Trade statistics: when the Department of Customs publishes new monthly or annual figures.</li>'
    '<li>Guides: reviewed at least once a year and whenever a rule they describe changes.</li></ul>'

    '<h2>Corrections</h2>'
    '<p>If something on the site is wrong or out of date, please tell us at <a href="mailto:%(email)s">%(email)s</a> with the '
    'page address and, if you have it, the source. Confirmed errors are fixed in the next update. See <a href="/contact">Contact</a>.</p>'

    '<h2>Not a government website</h2>'
    '<p>Customs Nepal is independent. It is not affiliated with, endorsed by or speaking for the Government of Nepal, the '
    'Department of Customs or the Ministry of Finance. It is a reference and estimating tool, not an official '
    'classification or assessment: the customs office decides the HS code and the taxes when goods are declared. For a binding '
    'answer, ask the Department of Customs or a licensed customs agent.</p>'
    % dict(pub=PUBLISHER, lines=NLINES, ty=TARIFF_FY, tyad=TARIFF_FY_AD, nduty=format(N_DUTY, ','),
           nguides=(' (%d)' % N_GUIDES) if N_GUIDES else '', nins=N_INS, npart=N_PARTNERS, noff=N_OFFICES, nexp=N_EXPORT,
           fy=esc(FY), email=EMAIL)
    + '<h2>Frequently asked questions</h2>'
    + ''.join('<h3>%s</h3><p>%s</p>' % (esc(f['q']), esc(f['a'])) for f in FAQ)
)

# ---------------------------------------------------------------- /contact
CONTACT = (
    '<div class="box"><dl>'
    '<dt>Email</dt><dd><a href="mailto:%(email)s">%(email)s</a></dd>'
    '<dt>Publisher</dt><dd>%(pub)s, Kathmandu, Nepal</dd>'
    '<dt>Website</dt><dd>www.customsnepal.com</dd>'
    '</dl></div>'
    '<h2>What to write to us about</h2>'
    '<ul>'
    '<li><b>A mistake or something out of date</b> — a duty rate, a figure, a permit rule or a broken page. Please include '
    'the page address and, if you have one, the official source. Confirmed errors are corrected in the next update.</li>'
    '<li><b>Suggestions</b> — a product name the search does not find, a guide you would like, a tool that would save you time.</li>'
    '<li><b>Your account and data</b> — signing in is optional; to have your account and saved items deleted, write from the '
    'email address you signed in with. See the <a href="/privacy">privacy policy</a>.</li>'
    '<li><b>Using our data</b> — linking to and quoting pages with a credit is welcome. Ask before copying the site in bulk.</li>'
    '<li><b>Advertising and partnerships</b>.</li>'
    '</ul>'
    '<h2>What we cannot do</h2>'
    '<p>We cannot give an official HS classification, a customs valuation or a ruling on what duty a particular shipment will '
    'pay, and we cannot clear goods. Those decisions belong to the customs office. For them, contact the Department of Customs '
    'or a licensed customs agent:</p>'
    '<div class="box"><p><b>%(dname)s</b><br>%(daddr)s</p>'
    '<p>Phone %(dphone)s · Toll-free %(dtoll)s · <a href="mailto:%(demail)s">%(demail)s</a> · '
    '<a href="https://www.customs.gov.np" target="_blank" rel="noopener noreferrer">customs.gov.np</a></p>'
    '<p>Office hours: %(dhours)s</p>'
    '<p>Contact details for each border office are on the <a href="/customs-offices">customs offices</a> pages.</p></div>'
    % dict(email=EMAIL, pub=PUBLISHER, dname=esc(DEP['name']), daddr=esc(DEP['address']), dphone=esc(DEP['phone']),
           dtoll=esc(DEP['toll_free']), demail=esc(DEP['email']), dhours=esc(DEP['hours']))
)

# ---------------------------------------------------------------- /terms
TERMS = (
    '<p>These terms apply to www.customsnepal.com and the Customs Nepal Android app, which shows the same site. By using the '
    'site you accept them. The site is published by %(pub)s, Kathmandu ("we").</p>'
    '<h2>1. Reference information, not advice</h2>'
    '<p>The HS codes, duty rates, landed-cost estimates, trade figures, permit rules and guides on this site are general '
    'information taken from official publications. They are not legal, tax or customs advice and they are not an official '
    'classification, valuation or assessment. The customs office decides the HS code, value and taxes when goods are '
    'declared. Check anything you rely on with the Department of Customs, the agency that issues the permit, or a licensed '
    'customs agent.</p>'
    '<h2>2. Accuracy</h2>'
    '<p>We work to keep the site correct and current, and we fix reported errors. But rates and rules change, official '
    'documents sometimes disagree with each other, and mistakes happen. The site is provided "as is", without any warranty '
    'that it is complete, accurate or up to date.</p>'
    '<h2>3. AI suggestions</h2>'
    '<p>Ask AI, "Suggest HS codes" and the invoice reader use a third-party AI model. Their answers can be wrong. Treat them as '
    'a starting point and confirm the code against the tariff text shown next to it. Do not submit personal or confidential '
    'information you do not need classified.</p>'
    '<h2>4. Accounts</h2>'
    '<p>Signing in is optional and only stores the items you choose to save. Keep your sign-in secure. We may suspend '
    'accounts used to abuse the site.</p>'
    '<h2>5. Fair use</h2>'
    '<p>Use the site for its purpose. Do not try to break or overload it, get around its limits, or use the AI features for '
    'anything other than customs and trade questions. Automated copying of large parts of the site is not allowed without '
    'our permission; normal search-engine crawling is welcome.</p>'
    '<h2>6. Content and credit</h2>'
    '<p>The tariff text and trade statistics are published by the Government of Nepal. The site\'s own writing, design, '
    'charts, guides and code belong to %(pub)s. You may quote and link to pages with a credit to Customs Nepal and a link.</p>'
    '<h2>7. Advertising and other sites</h2>'
    '<p>The site may show advertising, including ads served by Google; ads are labelled and are not endorsements. Links to '
    'other websites are provided for convenience; we are not responsible for their content.</p>'
    '<h2>8. Limitation of liability</h2>'
    '<p>To the extent the law allows, we are not liable for any loss arising from use of, or reliance on, the site, including '
    'duty or penalties assessed by customs, delays, or business decisions made using the information here.</p>'
    '<h2>9. Changes and law</h2>'
    '<p>We may change these terms; the date at the top shows the latest version. These terms are governed by the laws of '
    'Nepal.</p>'
    '<h2>10. Contact</h2>'
    '<p>Questions about these terms: <a href="mailto:%(email)s">%(email)s</a>.</p>'
    % dict(pub=PUBLISHER, email=EMAIL)
)

# ---------------------------------------------------------------- /privacy
PRIVACY = (
    '<p>%(pub)s ("we") publishes Customs Nepal at www.customsnepal.com and as an Android app that shows the same site. This '
    'policy explains what information is handled when you use the HS code search, calculator, invoice tools, AI features and '
    'trade data, and the choices you have.</p>'
    '<h2>The short version</h2>'
    '<p>Most of what you do stays on your own device. What you type into the search, calculator and invoice tools lives in '
    'your browser and is cleared when you close the tab; it reaches our servers only if you sign in and choose "Save to my '
    'account". We do not sell your data. We use Google Analytics to count visits, and the site may show ads from Google, which '
    'use cookies.</p>'
    '<h2>Information we handle</h2>'
    '<ul>'
    '<li><b>What you type or upload</b> (searches, product descriptions, invoice details) stays in your browser. Invoice drafts '
    'are kept in session storage and cleared when the tab closes; calculator preferences and saved codes are kept in local '
    'storage on your device.</li>'
    '<li><b>Account information.</b> Signing in is optional. If you sign in with Google or an email link, our sign-in provider '
    '(Supabase) stores your email address — and for Google sign-in, your name — so the items you save are kept against your account.</li>'
    '<li><b>AI features.</b> When you use Ask AI, "Suggest HS codes" or the invoice reader, the text you submit is sent to our '
    'AI provider (DeepSeek, with Anthropic as an alternative) to produce the answer. We do not store it. Send only what you '
    'need classified.</li>'
    '<li><b>Analytics.</b> Google Analytics uses cookies to count visits and to tell us which pages are used, from which '
    'region and on which kind of device. For the search box we record the words searched and the number of results; for Ask '
    'AI only a broad topic, never the question.</li>'
    '<li><b>Server and security logs.</b> The site is hosted on Cloudflare, which processes your IP address and request details '
    'to deliver pages and protect the site from abuse.</li>'
    '</ul>'
    '<h2>Advertising</h2>'
    '<p>The site may show ads served by Google AdSense. Third-party vendors, including Google, use cookies to serve ads based on '
    'a user\'s prior visits to this website or other websites. Google\'s use of advertising cookies enables it and its partners '
    'to serve ads to you based on your visits to this site and/or other sites on the internet.</p>'
    '<ul>'
    '<li>You can opt out of personalised advertising in Google\'s '
    '<a href="https://adssettings.google.com/" target="_blank" rel="noopener noreferrer">Ads Settings</a>.</li>'
    '<li>You can opt out of some other vendors\' use of cookies for personalised advertising at '
    '<a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener noreferrer">www.aboutads.info</a> '
    '(or <a href="https://www.youronlinechoices.eu/" target="_blank" rel="noopener noreferrer">youronlinechoices.eu</a> in Europe).</li>'
    '<li>How Google uses information from sites that use its services: '
    '<a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener noreferrer">policies.google.com/technologies/partner-sites</a>.</li>'
    '</ul>'
    '<p>You can also block or delete cookies in your browser settings; the tools on this site keep working without them.</p>'
    '<h2>How we use information</h2>'
    '<p>To provide and run the tools, keep you signed in and hold the items you choose to save, understand overall use so we '
    'can improve the site, fund it through advertising, and keep it secure.</p>'
    '<h2>Who we share it with</h2>'
    '<p>We do not sell personal data. Information is processed only by the providers needed to run the site — Cloudflare '
    '(hosting and security), Supabase (sign-in and saved items), DeepSeek or Anthropic (AI answers) and Google (analytics and '
    'advertising) — each for its own service. We may disclose information if the law requires it.</p>'
    '<h2>Keeping and deleting data</h2>'
    '<p>Data in your browser is cleared when you close the tab or clear your browser. Saved account data is kept until you '
    'delete it or ask us to. To delete your account and everything linked to it, email '
    '<a href="mailto:%(email)s">%(email)s</a> from the address you signed in with.</p>'
    '<h2>Security</h2>'
    '<p>All traffic to and from the site is encrypted (HTTPS). No method of storage or transmission is completely secure, but '
    'we take reasonable steps to protect your information.</p>'
    '<h2>Children</h2><p>Customs Nepal is a business reference tool and is not directed at children.</p>'
    '<h2>Changes</h2><p>We may update this policy; the date at the top shows the latest version.</p>'
    '<h2>Contact</h2><p>Questions about privacy: <a href="mailto:%(email)s">%(email)s</a>. See also our '
    '<a href="/terms">terms of use</a>.</p>'
    % dict(pub=PUBLISHER, email=EMAIL)
)

paths = [
    page('/about', 'About Customs Nepal — Publisher, Sources and Methods',
         'Customs Nepal is a free, independent reference for Nepal HS codes, import duty and trade data, published by %s, '
         'Kathmandu. Sources, how pages are checked, updates and corrections.' % PUBLISHER,
         'About', 'About Customs Nepal',
         'A free, independent reference for Nepal&rsquo;s customs tariff, import duty and trade data &mdash; who makes it, '
         'where the information comes from and how it is checked.', ABOUT, extra_ld=[ORG]),
    page('/contact', 'Contact Customs Nepal', 'How to reach Customs Nepal: corrections, suggestions, account and data '
         'requests. For official rulings, contact details of the Department of Customs.', 'Contact', 'Contact us',
         'Write to us about corrections, suggestions or your account. For official customs decisions, contact the '
         'Department of Customs (details below).', CONTACT,
         extra_ld=[{"@context": "https://schema.org", "@type": "ContactPage", "url": SITE + "/contact",
                    "mainEntity": {"@id": SITE + "/#org"}}, ORG]),
    page('/terms', 'Terms of Use | Customs Nepal', 'Terms for using Customs Nepal: reference information, not customs '
         'advice; AI suggestions; accounts; fair use; credit; advertising; liability.', 'Terms of use', 'Terms of use',
         'The rules for using Customs Nepal, in plain language.', TERMS),
    page('/privacy', 'Privacy Policy | Customs Nepal', 'How Customs Nepal handles data: tool inputs stay in your browser, '
         'optional sign-in, AI requests, Google Analytics, Google advertising cookies and your choices.', 'Privacy',
         'Privacy policy', 'What information Customs Nepal handles, why, who processes it, and the choices you have.', PRIVACY),
]
print('trust_pages: %s; +%d sitemap URLs' % (', '.join(paths), k.add_to_sitemap(paths)))
