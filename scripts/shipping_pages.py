"""Shipping to Nepal — static, crawlable SEO pages on customsnepal.com (the authoritative
Nepal domain). Nepal is landlocked; this section maps how ocean cargo physically reaches it:
the Indian / Bangladeshi gateway ports, the Nepal dry ports (ICDs), the transit corridors,
indicative transit times, and an honest carrier-tracking directory (we link to each line's own
authoritative tracker — we do not store live tracking). Open-data / curated reference, built once.

Mirrors seo_pages.py / export_pages.py (same header/nav/canonical/GA/seo.css).

Emits into public/:
  /shipping              (shipping.html)          hub: landlocked logistics + corridors + transit + node grids
  /shipping/<slug>       (shipping/<slug>.html)   one page per gateway port / Nepal dry port
  /shipping/track        (shipping/track.html)    carrier & cargo tracking directory (deep-links out)
Appends shipping styles to /seo.css and the new URLs to /sitemap.xml.

Run after export_pages.py:  python3 scripts/shipping_pages.py
"""
import pathlib, json, datetime, html

root = pathlib.Path(__file__).resolve().parents[1]
pub = root / 'public'
(pub / 'shipping').mkdir(parents=True, exist_ok=True)

SITE = 'https://www.customsnepal.com'
TODAY = datetime.date.today().isoformat()

def esc(s):
    return html.escape(str(s if s is not None else ''), quote=True)

FAVICON = ("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E"
           "%3Crect width=%2732%27 height=%2732%27 rx=%277%27 fill=%27%230F172A%27/%3E"
           "%3Ctext x=%2716%27 y=%2721%27 font-family=%27monospace%27 font-size=%2713%27 font-weight=%27700%27 "
           "fill=%27white%27 text-anchor=%27middle%27%3EHS%3C/text%3E%3C/svg%3E")
ANALYTICS = ("<meta name=\"google-adsense-account\" content=\"ca-pub-2178461169570588\"><script>(function(){var h=location.hostname;"
             "if(h.indexOf('customsnepal.com')<0&&h.indexOf('vercel.app')<0)return;if(navigator.webdriver||/HeadlessChrome|Lighthouse|PhantomJS/.test(navigator.userAgent))return;window.dataLayer=window.dataLayer||[];window.gtag=window.gtag||function(){dataLayer.push(arguments)};var E=['scroll','wheel','pointerdown','touchstart','keydown'],d=0,mx=null;function mm(e){var k=e.clientX+','+e.clientY;if(mx===null){mx=k;return}if(k!==mx)go()}function go(){if(d)return;d=1;E.forEach(function(e){removeEventListener(e,go,true)});removeEventListener('mousemove',mm,true);"
             "if(/(^|\\.)customsnepal\\.com$/.test(h)&&h.indexOf('world.')!==0){var a=document.createElement('script');a.async=true;a.crossOrigin='anonymous';a.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2178461169570588';document.head.appendChild(a);}"
             "var g=document.createElement('script');g.async=true;g.src='https://www.googletagmanager.com/gtag/js?id=G-T1FQWWL2VV';document.head.appendChild(g);"
             "window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('js',new Date());gtag('config','G-T1FQWWL2VV',{content_group:location.pathname.split('/')[1]||'home'});"
             "}E.forEach(function(e){addEventListener(e,go,{capture:true,passive:true})});addEventListener('mousemove',mm,{capture:true,passive:true});})();</script>")
from nav import render_nav, OTHER_SITES

def page_head(title, desc, path, breadcrumb, extra_ld=None):
    lds = [{"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": b[0],
                                 **({"item": SITE + b[1]} if b[1] else {})} for i, b in enumerate(breadcrumb)]}]
    if extra_ld:
        lds += extra_ld
    ldj = ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace('</', '<\\/') + '</script>' for x in lds)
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
        + ldj + ANALYTICS +
        '</head><body>'
        '<header class="top"><div class="wrap topbar">'
        '<a class="logo" href="/" aria-label="Customs Nepal — home"><span class="mark">HS</span><span class="lt">Customs Nepal<small>HS codes, duty &amp; trade</small></span></a>'
        '<nav class="topnav">' + nav + '</nav></div></header>'
        '<div class="wrap">'
    )

def crumb_html(breadcrumb):
    parts = ['<a href="' + p + '">' + esc(n) + '</a>' if p else esc(n) for n, p in breadcrumb]
    return '<nav class="crumb">' + ' › '.join(parts) + '</nav>'

FOOT = ('<footer><div class="wrap">'
        '<p><b>Transit times &amp; distances are indicative planning ranges</b>, not quotes — actual times vary with '
        'sailing schedules, transshipment, port congestion, documentation and season. Confirm routing, rates and '
        'timings with your freight forwarder or shipping line. <b>Tracking links go to third-party carriers and '
        'authorities</b> (we do not store or provide live tracking data).</p>'
        '<p>Transit framework: Nepal&ndash;India Treaty of Transit and Nepal&ndash;Bangladesh transit arrangements. '
        'Dry ports are operated under the <a href="https://nitdb.gov.np" target="_blank" rel="noopener noreferrer nofollow">Nepal Intermodal Transport Development Board (NITDB)</a>; '
        'clearance is by the <a href="https://www.customs.gov.np" target="_blank" rel="noopener noreferrer nofollow">Department of Customs</a>.</p>'
        '<p><b>Not a government website.</b> Customs Nepal is an independent reference tool, not affiliated with the Government of Nepal.</p>'
        '<p><a href="/">Home</a> · <a href="/shipping">Shipping</a> · <a href="/shipping/track">Track a container</a> · '
        '<a href="/imports">Imports</a> · <a href="/export">Export guides</a> · <a href="/calculator">Landed-cost calculator</a> · © customsnepal.com</p>' + OTHER_SITES + '</div></footer>'
        '</body></html>')

# ---------------- nodes (curated reference) ----------------
# type: 'gateway' (sea port used for Nepal transit) | 'icd' (Nepal inland clearance depot / dry port)
NODES = {
 'kolkata': dict(type='gateway', name='Kolkata Port (Syama Prasad Mookerjee Port)', short='Kolkata',
   country='India', locode='INCCU', lat=22.55, lon=88.32, mode='Broad-gauge rail + road',
   tagline="Nepal's traditional sea gateway on the east coast.",
   to_birgunj='~720 km · ~3–6 days (after port release)',
   chain=['Ocean vessel', 'Kolkata Port', 'Broad-gauge rail', 'Raxaul (border)', 'Birgunj ICD', 'Nepal market'],
   about=("Kolkata Port (officially the Syama Prasad Mookerjee Port, Kolkata) is Nepal's traditional and still-"
          "heavily-used sea gateway under the Nepal–India Treaty of Transit. It is a riverine port on the Hooghly, "
          "so vessel draft is limited and larger ships often work the downstream docks at Haldia."),
   role=("Containers for Nepal move from Kolkata by broad-gauge rail to Raxaul, across the border from Birgunj, and "
         "on to the Birgunj ICD (Sirsiya) for Nepal Customs clearance. Congestion and dwell at Kolkata can be "
         "significant, which is a large part of why Visakhapatnam has grown as an alternative east-coast gateway."),
   feeds='birgunj'),
 'haldia': dict(type='gateway', name='Haldia Dock Complex', short='Haldia',
   country='India', locode='INHAL', lat=22.03, lon=88.09, mode='Broad-gauge rail + road',
   tagline="Deeper-draft dock complex downstream of Kolkata.",
   to_birgunj='~770 km · ~3–6 days (after port release)',
   chain=['Ocean vessel', 'Haldia Dock', 'Broad-gauge rail', 'Raxaul (border)', 'Birgunj ICD', 'Nepal market'],
   about=("Haldia, downstream of Kolkata on the Hooghly estuary, is part of the Kolkata port trust and handles "
          "deeper-draft vessels than the Kolkata docks themselves."),
   role=("For Nepal it plays the same role as Kolkata — an eastern gateway feeding the Birgunj rail corridor — and "
         "the two are usually quoted together as “Kolkata/Haldia.” Larger vessels from the Far East and Europe "
         "often discharge here rather than at the shallower Kolkata docks."),
   feeds='birgunj'),
 'visakhapatnam': dict(type='gateway', name='Visakhapatnam Port (Vizag)', short='Visakhapatnam',
   country='India', locode='INVTZ', lat=17.69, lon=83.28, mode='Container block trains (rail)',
   tagline="Deep-water east-coast port, Nepal's fast-growing alternative to Kolkata.",
   to_birgunj='~1,400 km · ~4–7 days (after port release)',
   chain=['Ocean vessel', 'Visakhapatnam Port', 'Container block train', 'Raxaul (border)', 'Birgunj ICD', 'Nepal market'],
   about=("Visakhapatnam (Vizag) is a deep-water port on India's east coast that was opened to Nepal's transit "
          "cargo (operational from 2018) specifically as an alternative to congested Kolkata. It takes bigger ships "
          "and offers direct container block-train service on the broad-gauge network toward the Nepal border."),
   role=("Though farther from Nepal than Kolkata, Vizag's deeper draft, larger-vessel calls and more reliable rail "
         "have made it a fast-growing choice for Nepal's containerized imports — particularly bulkier and "
         "Far-East-origin cargo that benefits from fewer transshipments and less port dwell."),
   feeds='birgunj'),
 'nhava-sheva': dict(type='gateway', name='Jawaharlal Nehru Port (Nhava Sheva / JNPT)', short='Nhava Sheva',
   country='India', locode='INNSA', lat=18.95, lon=72.95, mode='Rail (Concor) / road',
   tagline="India's largest container port — the west-coast gateway for Europe, Gulf & Americas cargo.",
   to_birgunj='~1,850 km · ~6–9 days (after port release)',
   chain=['Ocean vessel', 'Nhava Sheva (JNPT)', 'Rail (Concor) / road', 'Birgunj corridor', 'Birgunj ICD', 'Nepal market'],
   about=("Jawaharlal Nehru Port (Nhava Sheva, JNPT), near Mumbai, is India's largest container port and its main "
          "west-coast gateway, with calls from nearly every major shipping line."),
   role=("For Nepal it matters most for cargo originating in Europe, the Middle East and the Americas, which reaches "
         "India's west coast faster than the east. The inland haul to Nepal is long (~1,800+ km), handled by rail "
         "(Container Corporation of India) or road, usually routed to the Birgunj dry port."),
   feeds='birgunj'),
 'mundra': dict(type='gateway', name='Mundra Port', short='Mundra',
   country='India', locode='INMUN', lat=22.74, lon=69.70, mode='Rail (Concor) / road',
   tagline="India's largest private port (Gujarat) — a west-coast option with strong rail links.",
   to_birgunj='~2,000 km · ~6–9 days (after port release)',
   chain=['Ocean vessel', 'Mundra Port', 'Rail (Concor) / road', 'Birgunj corridor', 'Birgunj ICD', 'Nepal market'],
   about=("Mundra, in Gujarat, is India's largest private port (operated by the Adani group) and a growing west-"
          "coast gateway with its own dedicated rail corridors toward northern India."),
   role=("Like Nhava Sheva, Mundra serves Nepal cargo from Europe and the Gulf, offering an alternative west-coast "
         "entry with strong Concor rail connectivity toward the Nepal border and the Birgunj dry port."),
   feeds='birgunj'),
 'mongla': dict(type='gateway', name='Mongla Port', short='Mongla',
   country='Bangladesh', locode='BDMGL', lat=22.49, lon=89.59, mode='Road/rail via Banglabandha–Phulbari',
   tagline="Bangladesh's second seaport — an eastern-corridor alternative for Nepal.",
   to_birgunj='via Kakarbhitta (eastern Nepal)',
   chain=['Ocean vessel', 'Mongla Port', 'Banglabandha–Phulbari transit', 'Kakarbhitta (border)', 'Eastern Nepal'],
   about=("Mongla is Bangladesh's second seaport, made available to Nepal for transit trade — giving eastern Nepal "
          "an alternative to the Indian corridor."),
   role=("Cargo moves via the Banglabandha–Phulbari route (a short transit through India) toward the Kakarbhitta "
         "area in far-eastern Nepal. It is an emerging option, strongest for eastern Nepal and for trade with "
         "Bangladesh itself, though the multi-border routing adds complexity."),
   feeds='kakarbhitta'),
 'chittagong': dict(type='gateway', name='Chattogram Port (Chittagong)', short='Chattogram',
   country='Bangladesh', locode='BDCGP', lat=22.31, lon=91.80, mode='Road/rail via Banglabandha–Phulbari',
   tagline="Bangladesh's principal seaport — available to Nepal under transit arrangements.",
   to_birgunj='via Kakarbhitta (eastern Nepal)',
   chain=['Ocean vessel', 'Chattogram Port', 'Banglabandha–Phulbari transit', 'Kakarbhitta (border)', 'Eastern Nepal'],
   about=("Chattogram (Chittagong) is Bangladesh's principal and largest seaport, better-connected internationally "
          "than Mongla, and is also offered to Nepal under a transit arrangement."),
   role=("For Nepali traders it is mainly relevant for the eastern corridor and for growing Nepal–Bangladesh trade. "
         "It is farther from Nepal than the Indian east-coast ports, but its deeper international network can suit "
         "cargo bound for eastern Nepal."),
   feeds='kakarbhitta'),
 'birgunj': dict(type='icd', name='Birgunj ICD (Sirsiya Inland Container Depot)', short='Birgunj ICD',
   country='Nepal', operator='NITDB', lat=27.00, lon=84.87, mode='Rail-linked (broad gauge) + road', rail=True,
   tagline="Nepal's flagship rail-linked dry port — where most sea cargo is cleared.",
   border='Raxaul (India) — ~6 km broad-gauge rail link',
   chain=['Indian gateway (Kolkata / Vizag)', 'Broad-gauge rail', 'Raxaul (border)', 'Birgunj ICD', 'Nepal market'],
   about=("Birgunj ICD at Sirsiya is Nepal's flagship inland container depot and its only rail-linked dry port. A "
          "broad-gauge line runs about 6 km to Raxaul in India, connecting directly to Kolkata, Haldia and "
          "Visakhapatnam."),
   role=("Operated under the Nepal Intermodal Transport Development Board (NITDB), Birgunj is where the bulk of "
         "Nepal's containerized sea imports are cleared by Nepal Customs. For most ocean freight into Nepal, this is "
         "the destination node — the point where the sea-and-rail journey ends and goods enter the Nepali market."),
   fed_by=['kolkata', 'haldia', 'visakhapatnam', 'nhava-sheva', 'mundra']),
 'biratnagar': dict(type='icd', name='Biratnagar ICD', short='Biratnagar ICD',
   country='Nepal', operator='NITDB', lat=26.45, lon=87.28, mode='Road', rail=False,
   tagline="Road-based dry port serving eastern Nepal.",
   border='Jogbani (India)',
   chain=['Indian gateway', 'Rail / road to border', 'Jogbani (border)', 'Biratnagar ICD', 'Eastern Nepal'],
   about=("Biratnagar ICD, in eastern Nepal near the Jogbani (India) border, is a road-based inland clearance depot "
          "serving the eastern region and its industrial corridor."),
   role=("It handles cargo trucked from the Indian rail/road network and is part of Nepal's NITDB dry-port system, "
         "clearing goods destined for eastern Nepal without routing everything through Birgunj."),
   fed_by=['kolkata', 'haldia', 'visakhapatnam']),
 'bhairahawa': dict(type='icd', name='Bhairahawa ICD', short='Bhairahawa ICD',
   country='Nepal', operator='NITDB', lat=27.50, lon=83.45, mode='Road', rail=False,
   tagline="Road-based dry port serving western & central Nepal.",
   border='Belahiya / Sunauli (India)',
   chain=['Indian gateway', 'Rail / road to border', 'Belahiya–Sunauli (border)', 'Bhairahawa ICD', 'Western Nepal'],
   about=("Bhairahawa ICD, near the Belahiya/Sunauli border in Rupandehi, is a road-based dry port serving western "
          "and central Nepal, including the Lumbini region."),
   role=("Cargo is trucked in from the Indian side; it is a key clearance point for the western corridor, shortening "
         "the inland leg for goods bound for western Nepal compared with clearing at Birgunj."),
   fed_by=['nhava-sheva', 'mundra', 'kolkata']),
 'kakarbhitta': dict(type='icd', name='Kakarbhitta ICD', short='Kakarbhitta ICD',
   country='Nepal', operator='NITDB', lat=26.64, lon=88.16, mode='Road', rail=False,
   tagline="Far-eastern dry port — the node for the Bangladesh corridor.",
   border='Panitanki (India) / Banglabandha (Bangladesh)',
   chain=['Bangladesh port (Mongla / Chattogram)', 'Banglabandha–Phulbari transit', 'Kakarbhitta (border)', 'Kakarbhitta ICD', 'Eastern Nepal'],
   about=("Kakarbhitta ICD, in far-eastern Nepal near the Panitanki (India) crossing, sits at the junction of the "
          "eastern and Bangladesh corridors."),
   role=("The Banglabandha–Phulbari route from Mongla and Chattogram feeds cargo here, making Kakarbhitta the Nepal "
         "entry node for Bangladesh-routed sea freight as well as overland trade with far-eastern India."),
   fed_by=['mongla', 'chittagong']),
 'chobhar': dict(type='icd', name='Chobhar Dry Port (Kathmandu)', short='Chobhar Dry Port',
   country='Nepal', operator='NITDB', lat=27.65, lon=85.29, mode='Road', rail=False,
   tagline="Kathmandu Valley dry port — clearance near the capital's market.",
   border='fed overland from Birgunj / the southern border',
   chain=['Indian gateway', 'Birgunj corridor', 'Road to Kathmandu', 'Chobhar Dry Port', 'Kathmandu market'],
   about=("Chobhar Dry Port, in the Kathmandu Valley (operational from 2020), was built to decongest border "
          "clearance and move customs closer to the capital's consumption centre."),
   role=("Cargo is trucked up from the border and Birgunj corridor; Chobhar clears goods destined for the Kathmandu "
         "market, easing pressure on the southern dry ports for capital-bound freight."),
   fed_by=['birgunj']),
}
GATEWAYS = ['kolkata', 'haldia', 'visakhapatnam', 'nhava-sheva', 'mundra', 'mongla', 'chittagong']
ICDS = ['birgunj', 'biratnagar', 'bhairahawa', 'kakarbhitta', 'chobhar']

# ---------------- carrier / cargo tracking directory ----------------
CARRIERS = [
 ('Maersk', 'https://www.maersk.com/tracking', 'World #1 line; strong India east- and west-coast coverage.'),
 ('MSC', 'https://www.msc.com/en/track-a-shipment', 'Largest container line; wide India service network.'),
 ('CMA CGM', 'https://www.cma-cgm.com/ebusiness/tracking/search', 'Major India calls and transshipment hubs.'),
 ('Hapag-Lloyd', 'https://www.hapag-lloyd.com/en/online-business/track/track-by-container.html', 'Strong Europe–India coverage.'),
 ('ONE (Ocean Network Express)', 'https://ecomm.one-line.com/one-ecom/manage-shipment/cargo-tracking', 'Asia–India services.'),
 ('COSCO Shipping', 'https://elines.coscoshipping.com/ebusiness/cargoTracking', 'China–India routes.'),
 ('Evergreen', 'https://www.shipmentlink.com/', 'Far-East network via ShipmentLink.'),
 ('HMM', 'https://www.hmm21.com/', 'Asia–India and Europe services.'),
]
INLAND = [
 ('CONCOR (India rail)', 'https://www.concorindia.co.in/', 'Container Corporation of India — tracks the rail leg to Raxaul / the Nepal border.'),
 ('Nepal Customs (ASYCUDA)', 'https://www.customs.gov.np/', 'Declaration and clearance status at the Nepal dry port.'),
 ('NITDB', 'https://nitdb.gov.np/', 'Nepal Intermodal Transport Development Board — the dry ports / ICDs.'),
]
COURIER_DIR = [
 ('DHL Express', 'https://www.dhl.com/global-en/home/tracking.html', 'Global air express — the most common door-to-door courier into Nepal.'),
 ('FedEx', 'https://www.fedex.com/fedextrack/', 'Worldwide express parcels and documents.'),
 ('UPS', 'https://www.ups.com/track', 'Global express; tracking numbers start “1Z”.'),
 ('Aramex', 'https://www.aramex.com/track/results', 'Strong Gulf & South-Asia express — widely used for Nepal.'),
 ('TNT (FedEx)', 'https://www.tnt.com/express/en_gc/site/shipping-tools/tracking.html', 'Europe-heavy express, now part of FedEx.'),
 ('17TRACK — any carrier', 'https://www.17track.net/en', 'Universal tracker: couriers, post and air cargo in one place.'),
]
AIRCARGO_DIR = [
 ('Qatar Airways Cargo', 'https://www.qrcargo.com/', 'AWB prefix 157 · Doha hub — a top gateway for Nepal air cargo.'),
 ('Turkish Cargo', 'https://www.turkishcargo.com/', 'AWB prefix 235 · wide Europe–Asia air-cargo reach.'),
 ('Emirates SkyCargo', 'https://www.skycargo.com/', 'AWB prefix 176 · Dubai hub into Kathmandu.'),
 ('Etihad Cargo', 'https://www.etihadcargo.com/', 'AWB prefix 607 · Abu Dhabi hub.'),
 ('Cathay Cargo', 'https://www.cathaycargo.com/', 'AWB prefix 160 · Hong Kong / East-Asia hub.'),
 ('Track-Trace air cargo', 'https://www.track-trace.com/aircargo', 'Universal AWB lookup — auto-detects the airline from the prefix.'),
]
POSTAL_DIR = [
 ('Nepal Post', 'https://www.nepalpost.gov.np/', 'The final-leg postal operator for EMS and mail into Nepal.'),
 ('India Post', 'https://www.indiapost.gov.in/', 'Common transit for mail and EMS routed via India.'),
 ('17TRACK — post & EMS', 'https://www.17track.net/en', 'Universal postal tracker across national carriers.'),
]

def chain_html(segs):
    inner = ' <span class="ar">→</span> '.join('<span class="seg">%s</span>' % esc(s) for s in segs)
    return '<div class="chain">' + inner + '</div>'

def node_card(slug):
    n = NODES[slug]
    sub = ('%s · %s' % (n['country'], n.get('locode', n.get('operator', '')))) if n['type'] == 'gateway' \
          else ('%s · %s' % (n['country'], n.get('operator', '')))
    return ('<a class="chcard" href="/shipping/%s"><span class="t">%s</span>'
            '<span class="c">%s — %s</span></a>' % (slug, esc(n['short']), esc(sub), esc(n['tagline'])))

def node_tiles(n):
    t = 'Sea gateway' if n['type'] == 'gateway' else 'Nepal dry port'
    c2l, c2v = ('UN/LOCODE', n['locode']) if n['type'] == 'gateway' else ('Operator', n.get('operator', 'NITDB'))
    return ('<div class="exstats">'
            '<div class="extile"><b>%s</b><span>Type</span></div>'
            '<div class="extile"><b>%s</b><span>%s</span></div>'
            '<div class="extile"><b>%s</b><span>Mode to Nepal</span></div></div>'
            % (esc(t), esc(c2v), esc(c2l), esc(n['mode'])))

# ---------------- node pages ----------------
for slug, n in NODES.items():
    path = '/shipping/' + slug
    is_gw = n['type'] == 'gateway'
    kind = 'gateway port' if is_gw else 'Nepal dry port'
    title = '%s → Nepal: %s | Customs Nepal' % (n['short'], ('sea gateway' if is_gw else 'inland dry port'))
    if len(title) > 70:
        title = '%s — shipping to Nepal | Customs Nepal' % n['short']
    desc = '%s %s' % (n['tagline'], ('How cargo routes through %s to Nepal, the inland leg to the Birgunj dry port, and transit times.' % n['short']) if is_gw else ('How sea cargo reaches %s, the border crossing it uses, and which gateway ports feed it.' % n['short']))
    bc = [('Home', '/'), ('Shipping', '/shipping'), (n['short'], '')]
    place = {"@context": "https://schema.org", "@type": ("Seaport" if is_gw else "Place"),
             "name": n['name'], "address": {"@type": "PostalAddress", "addressCountry": n['country']},
             "geo": {"@type": "GeoCoordinates", "latitude": n['lat'], "longitude": n['lon']}}
    out = [page_head(title, desc, path, bc, extra_ld=[place]), crumb_html(bc)]
    out.append('<h1>%s</h1>' % esc(n['name']))
    out.append('<p class="lede">%s</p>' % esc(n['tagline']))
    out.append(node_tiles(n))
    out.append('<h2 class="sec">About</h2><p>%s</p>' % esc(n['about']))
    out.append('<h2 class="sec">%s</h2><p>%s</p>' % ('Role for Nepal cargo' if is_gw else 'What clears here', esc(n['role'])))
    out.append('<h2 class="sec">How cargo reaches Nepal</h2>')
    out.append(chain_html(n['chain']))
    if is_gw:
        out.append('<p><b>Inland leg to Birgunj ICD:</b> %s. <b>Mode:</b> %s.</p>' % (esc(n['to_birgunj']), esc(n['mode'])))
    else:
        out.append('<p><b>Border crossing:</b> %s. <b>Mode:</b> %s%s.</p>'
                   % (esc(n['border']), esc(n['mode']), ' — Nepal’s only rail-connected dry port' if n.get('rail') else ''))
    # related nodes
    if is_gw:
        feed = n.get('feeds')
        out.append('<p>Feeds the <a href="/shipping/%s">%s</a>.</p>' % (feed, esc(NODES[feed]['short'])) if feed else '')
        rel = [g for g in GATEWAYS if g != slug]
        rel_title = 'Other gateway ports'
    else:
        fb = n.get('fed_by', [])
        if fb:
            links = ', '.join('<a href="/shipping/%s">%s</a>' % (g, esc(NODES[g]['short'])) for g in fb)
            out.append('<p><b>Fed by:</b> %s.</p>' % links)
        rel = [i for i in ICDS if i != slug]
        rel_title = 'Other Nepal dry ports'
    out.append('<div class="tools"><a class="btn" href="/shipping/track">Track a container to Nepal</a>'
               '<a class="btn ghost" href="/calculator">Estimate landed cost</a>'
               '<a class="btn ghost" href="https://www.openstreetmap.org/?mlat=%s&mlon=%s#map=11/%s/%s" target="_blank" rel="noopener noreferrer nofollow">View location ↗</a></div>'
               % (n['lat'], n['lon'], n['lat'], n['lon']))
    out.append('<h2 class="sec">%s</h2><div class="guidegrid">' % rel_title)
    for s in rel:
        out.append(node_card(s))
    out.append('</div>')
    out.append('<p class="fineprint">Transit times and distances are indicative planning ranges, not quotes — '
               'confirm with your freight forwarder. See the <a href="/shipping">shipping overview</a> for the full '
               'corridor and transit-time tables.</p>')
    out.append('</div>' + FOOT)
    (pub / 'shipping' / (slug + '.html')).write_text(''.join(out), encoding='utf-8')

# ---------------- the smart one-box tracker (client-side) ----------------
TRACKER_BOX = (
    '<form class="trkbox" id="trkform" role="search" aria-label="Track a shipment">'
    '<input id="trkin" type="search" inputmode="latin" autocomplete="off" spellcheck="false" '
    'placeholder="Paste any tracking no. — container, air waybill, DHL / FedEx / UPS, EMS…" '
    'aria-label="Tracking number — container, bill of lading, air waybill, courier or postal item">'
    '<button type="submit" class="trkgo">Track</button></form>'
    '<div id="trkresult" class="trkresult" aria-live="polite"></div>')

TRACKER_SCRIPT = """<script>
(function(){
 var LINES={
  maersk:{n:'Maersk',u:'https://www.maersk.com/tracking',t:'https://www.maersk.com/tracking/{n}'},
  msc:{n:'MSC',u:'https://www.msc.com/en/track-a-shipment'},
  cmacgm:{n:'CMA CGM',u:'https://www.cma-cgm.com/ebusiness/tracking',t:'https://www.cma-cgm.com/ebusiness/tracking/search?SearchBy=Container&Reference={n}'},
  hapag:{n:'Hapag-Lloyd',u:'https://www.hapag-lloyd.com/en/online-business/track/track-by-container.html',t:'https://www.hapag-lloyd.com/en/online-business/track/track-by-container.html?container={n}'},
  one:{n:'ONE',u:'https://ecomm.one-line.com/one-ecom/manage-shipment/cargo-tracking'},
  cosco:{n:'COSCO',u:'https://elines.coscoshipping.com/ebusiness/cargoTracking'},
  oocl:{n:'OOCL',u:'https://www.oocl.com/eng/ourservices/eservices/cargotracking/'},
  evergreen:{n:'Evergreen',u:'https://www.shipmentlink.com/'},
  yangming:{n:'Yang Ming',u:'https://www.yangming.com/e-service/Track_Trace/track_trace_cargo_tracking.aspx'},
  hmm:{n:'HMM',u:'https://www.hmm21.com/'},
  zim:{n:'ZIM',u:'https://www.zim.com/tools/track-a-shipment',t:'https://www.zim.com/tools/track-a-shipment?consnumber={n}'},
  pil:{n:'PIL',u:'https://www.pilship.com/'},
  wanhai:{n:'Wan Hai',u:'https://www.wanhai.com/'},
  hamburgsud:{n:'Hamburg Sud',u:'https://www.hamburgsud-line.com/'},
  sealand:{n:'Sealand (Maersk)',u:'https://www.sealandmaersk.com/tracking',t:'https://www.sealandmaersk.com/tracking/{n}'}
 };
 var COURIERS={
  dhl:{n:'DHL Express',u:'https://www.dhl.com/global-en/home/tracking.html',t:'https://www.dhl.com/global-en/home/tracking.html?tracking-id={n}&submit=1'},
  fedex:{n:'FedEx',u:'https://www.fedex.com/fedextrack/',t:'https://www.fedex.com/fedextrack/?trknbr={n}'},
  ups:{n:'UPS',u:'https://www.ups.com/track',t:'https://www.ups.com/track?loc=en_US&tracknum={n}'},
  aramex:{n:'Aramex',u:'https://www.aramex.com/track/results',t:'https://www.aramex.com/track/results?ShipmentNumber={n}'},
  tnt:{n:'TNT',u:'https://www.tnt.com/express/en_gc/site/shipping-tools/tracking.html',t:'https://www.tnt.com/express/en_gc/site/shipping-tools/tracking.html?searchType=con&cons={n}'}
 };
 var UNI={
  t17:{n:'17TRACK',u:'https://www.17track.net/en',t:'https://www.17track.net/en/track?nums={n}'},
  parcels:{n:'ParcelsApp',u:'https://parcelsapp.com/',t:'https://parcelsapp.com/en/tracking/{n}'}
 };
 var AIRLINES={'020':'Lufthansa Cargo','057':'Air France Cargo','074':'KLM Cargo','098':'Air India','125':'British Airways','131':'Japan Airlines','157':'Qatar Airways Cargo','160':'Cathay Cargo','176':'Emirates SkyCargo','180':'Korean Air Cargo','217':'Thai Airways','235':'Turkish Cargo','607':'Etihad Cargo','618':'Singapore Airlines Cargo','988':'Asiana'};
 var PFX={MAEU:'maersk',MRKU:'maersk',MSKU:'maersk',MRSU:'maersk',MVIU:'maersk',MNBU:'maersk',MWCU:'maersk',
  MSCU:'msc',MEDU:'msc',
  CMAU:'cmacgm',CGMU:'cmacgm',CMCU:'cmacgm',ECMU:'cmacgm',APLU:'cmacgm',APHU:'cmacgm',
  HLCU:'hapag',HLXU:'hapag',HPLU:'hapag',HASU:'hapag',
  ONEU:'one',ONUU:'one',
  COSU:'cosco',CBHU:'cosco',CCLU:'cosco',CSLU:'cosco',CSNU:'cosco',CXDU:'cosco',
  OOLU:'oocl',OOCU:'oocl',
  EGLV:'evergreen',EISU:'evergreen',EMCU:'evergreen',EGHU:'evergreen',
  YMLU:'yangming',YMMU:'yangming',YMCU:'yangming',
  HMMU:'hmm',HDMU:'hmm',
  ZIMU:'zim',ZCSU:'zim',ZMOU:'zim',
  PCIU:'pil',PABV:'pil',
  WHLU:'wanhai',WHSU:'wanhai',
  SUDU:'hamburgsud',
  SEGU:'sealand',SEKU:'sealand',SEAU:'sealand'};
 var BLPFX={ONEY:'one',MEDU:'msc',MSCU:'msc',MAEU:'maersk',MRKU:'maersk',HLCU:'hapag',HLXU:'hapag',COSU:'cosco',CSNU:'cosco',CMDU:'cmacgm',CMAU:'cmacgm',APLU:'cmacgm',OOLU:'oocl',YMLU:'yangming',YMJA:'yangming',YMMU:'yangming',EGLV:'evergreen',EGHU:'evergreen',EISU:'evergreen',HDMU:'hmm',HMMU:'hmm',ZIMU:'zim',SUDU:'hamburgsud',SEAU:'sealand'};
 var V={A:10,B:12,C:13,D:14,E:15,F:16,G:17,H:18,I:19,J:20,K:21,L:23,M:24,N:25,O:26,P:27,Q:28,R:29,S:30,T:31,U:32,V:34,W:35,X:36,Y:37,Z:38};
 function iso6346(cn){
  if(!/^[A-Z]{4}[0-9]{7}$/.test(cn)) return null;
  var sum=0,i,c,v;
  for(i=0;i<10;i++){c=cn.charAt(i);v=(i<4)?V[c]:parseInt(c,10);sum+=v*Math.pow(2,i);}
  var cd=sum%11; if(cd===10) cd=0;
  return cd===parseInt(cn.charAt(10),10);
 }
 function esc(s){var d=document.createElement('div');d.textContent=(s==null?'':s);return d.innerHTML;}
 function copy(t){try{if(navigator.clipboard)navigator.clipboard.writeText(t);}catch(e){}}
 function norm(s){return(s||'').toUpperCase().replace(/[^A-Z0-9]/g,'');}
 function btn(key,num,useTpl){var L=LINES[key];var href=(useTpl&&L.t&&num)?L.t.replace('{n}',encodeURIComponent(num)):L.u;
  return '<a class="btn trkopen" href="'+href+'" target="_blank" rel="noopener noreferrer nofollow" data-num="'+esc(num||'')+'">Track on '+esc(L.n)+' ↗</a>';}
 function obtn(L,num,label){if(!L)return '';var href=(L.t&&num)?L.t.replace('{n}',encodeURIComponent(num)):L.u;
  return '<a class="btn trkopen" href="'+href+'" target="_blank" rel="noopener noreferrer nofollow" data-num="'+esc(num||'')+'">'+esc(label||('Track on '+L.n))+' ↗</a>';}
 function tiles(map,num){var s='',k;for(k in map){if(Object.prototype.hasOwnProperty.call(map,k)){s+=obtn(map[k],num,map[k].n);}}return s;}
 function fmtDate(s){try{var d=new Date(s);if(isNaN(d.getTime()))return s;return d.toLocaleString(undefined,{year:'numeric',month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'});}catch(e){return s;}}
 // Progressive enhancement: draw a live milestone timeline on this page IF the carrier is integrated
 // and the server has an API key. Otherwise the server returns {configured:false} and nothing renders —
 // the "Track on <line>" route-out stays as-is.
 function liveStatus(cn,key){
  try{
   fetch('/api/track?n='+encodeURIComponent(cn)+'&carrier='+encodeURIComponent(key)).then(function(r){return r.json();}).then(function(d){
    if(!d||!d.ok||!d.configured||!d.events||!d.events.length)return;
    var box=document.getElementById('trkresult');if(!box)return;
    var card=box.querySelector('.trkcard');var nm=(LINES[key]&&LINES[key].n)||key;
    var tl='<div class="trktl"><p class="trktl-h">Live status · '+esc(nm)+'</p><ol class="trktl-list">';
    for(var i=d.events.length-1;i>=0;i--){var e=d.events[i];
     tl+='<li class="'+(e.planned?'pln':'act')+'"><span class="trktl-m">'+esc(e.milestone)+'</span>'
       +(e.location?'<span class="trktl-l">'+esc(e.location)+'</span>':'')
       +(e.time?'<span class="trktl-t">'+esc(fmtDate(e.time))+(e.planned?' · expected':'')+'</span>':'')+'</li>';}
    tl+='</ol><p class="trktl-src">Live from '+esc(nm)+'’s tracking API · newest first. Still moving? The Nepal-bound rail &amp; customs legs follow the sea leg.</p></div>';
    (card||box).insertAdjacentHTML('beforeend',tl);
   }).catch(function(){});
  }catch(e){}
 }
 function render(raw){
  var box=document.getElementById('trkresult'); if(!box) return;
  var cn=norm(raw);
  if(!cn){box.innerHTML='';return;}
  var isC=iso6346(cn);
  var fmt=/^[A-Z]{4}[0-9]{7}$/.test(cn)?(cn.slice(0,4)+' '+cn.slice(4,10)+'-'+cn.slice(10)):cn;
  var h,detected=null;
  if(/^1Z[0-9A-Z]{16}$/.test(cn)){
   copy(cn);
   h='<div class="trkcard ok"><p class="trkhdr">📦 Looks like a <b>UPS</b> tracking number</p>'
     +'<p class="trknum">'+esc(cn)+'</p><div class="trkbtns">'+obtn(COURIERS.ups,cn,'Track on UPS')+obtn(UNI.t17,cn,'17TRACK (any)')+'</div>'
     +'<p class="trkhint">Opens UPS and copies your number to the clipboard. Not UPS? Pick another courier below.</p></div>';
  }else if(isC===true){
   var key=PFX[cn.slice(0,4)];
   if(key){
    detected=key;
    h='<div class="trkcard ok"><p class="trkhdr">✓ Looks like a <b>'+esc(LINES[key].n)+'</b> container <span class="trkchk">check digit valid</span></p>'
      +'<p class="trknum">'+esc(fmt)+'</p><div class="trkbtns">'+btn(key,cn,true)+'</div>'
      +'<p class="trkhint">Opens '+esc(LINES[key].n)+'’s own tracker and copies the number to your clipboard. Not '+esc(LINES[key].n)+'? Pick another line below.</p></div>';
   }else{
    copy(cn);
    h='<div class="trkcard ok"><p class="trkhdr">✓ Valid container number <span class="trkchk">check digit valid</span></p>'
      +'<p class="trknum">'+esc(fmt)+'</p>'
      +'<p class="trkhint">This looks like a leased box, so the owner code doesn’t name the line. Pick your shipping line below — your number is already copied to the clipboard.</p></div>';
   }
  }else if(isC===false){
   h='<div class="trkcard warn"><p class="trkhdr">⚠ That looks like a container number, but the check digit doesn’t match</p>'
     +'<p class="trknum">'+esc(fmt)+'</p>'
     +'<p class="trkhint">Check for a typo — a letter or digit may be swapped. You can still pick your line below and search manually.</p></div>';
  }else if(/^[0-9]{3}-?[0-9]{8}$/.test(cn)){
   var pfx=cn.slice(0,3),air=AIRLINES[pfx]||'',awb=pfx+'-'+cn.slice(cn.length-8);
   copy(cn);
   h='<div class="trkcard ok"><p class="trkhdr">✈ Looks like an <b>air waybill</b>'+(air?(' — <b>'+esc(air)+'</b>'):'')+'</p>'
     +'<p class="trknum">'+esc(awb)+'</p>'
     +'<div class="trkbtns">'+obtn(UNI.t17,cn,'Track AWB on 17TRACK')+obtn(UNI.parcels,cn,'ParcelsApp')+'</div>'
     +'<p class="trkhint">The first three digits ('+esc(pfx)+') are the airline prefix'+(air?', '+esc(air):'')+'. Use a universal lookup above, or open the airline’s own cargo tracker below. Number copied to the clipboard.</p></div>';
  }else if(/^[A-Z]{2}[0-9]{9}[A-Z]{2}$/.test(cn)){
   var dest=cn.slice(-2),isNP=(dest==='NP');
   copy(cn);
   h='<div class="trkcard ok"><p class="trkhdr">✉ Looks like a <b>postal / EMS</b> item'+(isNP?' bound for <b>Nepal</b>':'')+'</p>'
     +'<p class="trknum">'+esc(cn)+'</p>'
     +'<div class="trkbtns">'+obtn(UNI.t17,cn,'Track on 17TRACK')+obtn(UNI.parcels,cn,'ParcelsApp')
     +(isNP?'<a class="btn trkopen" href="https://www.nepalpost.gov.np/" target="_blank" rel="noopener noreferrer nofollow" data-num="'+esc(cn)+'">Nepal Post ↗</a>':'')+'</div>'
     +'<p class="trkhint">A '+esc(cn.slice(0,2))+'… code is a Universal Postal Union item'+(isNP?'; Nepal Post handles the final leg':'')+'. The universal trackers above follow it across postal networks. Number copied to the clipboard.</p></div>';
  }else{
   var p4=cn.slice(0,4),bkey=(/^[A-Z]{4}/.test(cn)&&cn.length>=10)?(BLPFX[p4]||PFX[p4]):null;
   copy(cn);
   if(bkey){
    detected=bkey;
    h='<div class="trkcard ok"><p class="trkhdr">✓ Looks like a <b>'+esc(LINES[bkey].n)+'</b> booking / B/L number</p>'
      +'<p class="trknum">'+esc(cn)+'</p><div class="trkbtns">'+btn(bkey,cn,false)+'</div>'
      +'<p class="trkhint">Opens '+esc(LINES[bkey].n)+'’s own tracker and copies your number to the clipboard — paste it there. Detected from the “'+esc(p4)+'” prefix (best-effort); not '+esc(LINES[bkey].n)+'? Pick another line below.</p></div>';
   }else{
    var guess=/^[0-9]{10}$/.test(cn)?'dhl':((/^[0-9]{12}$/.test(cn)||/^[0-9]{15}$/.test(cn)||/^[0-9]{20,22}$/.test(cn))?'fedex':'');
    var gn=guess?COURIERS[guess].n:'';
    h='<div class="trkcard'+(guess?' ok':'')+'"><p class="trkhdr">'+(guess?('📦 Looks like a <b>'+esc(gn)+'</b> courier number'):'Courier, parcel or booking number')+'</p>'
      +'<p class="trknum">'+esc(cn)+'</p>'
      +'<div class="trkbtns">'+(guess?obtn(COURIERS[guess],cn,'Track on '+gn):'')+obtn(UNI.t17,cn,'17TRACK (any carrier)')+'</div>'
      +'<p class="trkhint">'+(guess?('Opens '+esc(gn)+' and copies your number. Not '+esc(gn)+'? '):'We couldn’t match it automatically — container numbers are 4 letters + 7 digits. ')+'Pick your courier or line below; your entry is copied to the clipboard.</p>'
      +'<div class="trkbtns alt">'+tiles(COURIERS,cn)+'</div></div>';
   }
  }
  h+='<p class="trkhint" style="margin-top:10px;border-top:1px solid var(--border);padding-top:10px">Arriving into Nepal? <a href="/calculator">Estimate its customs duty &amp; landed cost →</a></p>';
  box.innerHTML=h;
  var o=box.querySelectorAll('.trkopen'),i;
  for(i=0;i<o.length;i++){o[i].addEventListener('click',function(){var n=this.getAttribute('data-num');if(n)copy(n);});}
  if(detected){liveStatus(cn,detected);}
 }
 var form=document.getElementById('trkform'),inp=document.getElementById('trkin');
 if(form&&inp){form.addEventListener('submit',function(e){e.preventDefault();render(inp.value);if(window.gtag){try{gtag('event','track_lookup');}catch(_){}}});}
 var grid=document.querySelectorAll('.guidegrid a.chcard'),g;
 for(g=0;g<grid.length;g++){grid[g].addEventListener('click',function(){var v=norm(inp&&inp.value);if(v)copy(v);});}
 try{var q=new URLSearchParams(location.search).get('n');if(q&&inp){inp.value=q;render(q);}}catch(e){}
})();
</script>"""

# ---------------- tracking directory ----------------
path = '/shipping/track'
title = 'Track a shipment to Nepal: sea, air cargo & courier | Customs Nepal'
desc = ("Track any shipment to Nepal in one box — ocean containers and B/Ls, air waybills (AWB), DHL / FedEx / UPS / "
        "Aramex couriers and EMS post. We detect the carrier and link to its own official tracker; no data is stored.")
bc = [('Home', '/'), ('Shipping', '/shipping'), ('Track a shipment', '')]
out = [page_head(title, desc, path, bc), crumb_html(bc)]
out.append('<h1>Track a shipment to Nepal</h1>')
out.append('<p class="lede">Paste any tracking number — a sea container or B/L, an air waybill, a DHL / FedEx / UPS / '
           'Aramex courier number, or an EMS postal code. We detect what it is and take you straight to the carrier’s '
           'own official tracker. We don’t store tracking data; the live status lives on the carrier’s site.</p>')
out.append(TRACKER_BOX)
out.append('<div class="note">Because Nepal is landlocked, the full journey is usually tracked in <b>two or three '
           'legs</b>, each by a different party:\n'
           '1. <b>The ocean line</b> (Maersk, MSC, …) — from the origin port to the Indian gateway (Kolkata / Vizag) '
           'or Bangladeshi port.\n'
           '2. <b>CONCOR / Indian Railways</b> — the rail leg from the gateway port to Raxaul / the Nepal border.\n'
           '3. <b>Nepal Customs (ASYCUDA)</b> — declaration and clearance at the Birgunj or other dry port.</div>')
out.append('<h2 class="sec">Ocean carriers</h2>')
out.append('<p>Track the sea leg to the Indian or Bangladeshi gateway port by container number:</p>')
out.append('<div class="guidegrid">')
for name, url, note in CARRIERS:
    out.append('<a class="chcard" href="%s" target="_blank" rel="noopener noreferrer nofollow">'
               '<span class="t">%s ↗</span><span class="c">%s</span></a>' % (url, esc(name), esc(note)))
out.append('</div>')
out.append('<h2 class="sec">Inland & clearance (the Nepal leg)</h2>')
out.append('<div class="guidegrid">')
for name, url, note in INLAND:
    out.append('<a class="chcard" href="%s" target="_blank" rel="noopener noreferrer nofollow">'
               '<span class="t">%s ↗</span><span class="c">%s</span></a>' % (url, esc(name), esc(note)))
out.append('</div>')
out.append('<h2 class="sec">Air couriers &amp; express</h2>')
out.append('<p>For parcels and documents by air — DHL, FedEx, UPS, Aramex and TNT. Paste the number in the box above to '
           'auto-detect the courier, or open one directly:</p>')
out.append('<div class="guidegrid">')
for name, url, note in COURIER_DIR:
    out.append('<a class="chcard" href="%s" target="_blank" rel="noopener noreferrer nofollow">'
               '<span class="t">%s ↗</span><span class="c">%s</span></a>' % (url, esc(name), esc(note)))
out.append('</div>')
out.append('<h2 class="sec">Air cargo (by airline)</h2>')
out.append('<p>Air freight moves on an <b>air waybill (AWB)</b> — an 11-digit number whose first three digits identify the '
           'airline. Track on the airline’s own cargo site, or use a universal AWB lookup that reads the prefix for you:</p>')
out.append('<div class="guidegrid">')
for name, url, note in AIRCARGO_DIR:
    out.append('<a class="chcard" href="%s" target="_blank" rel="noopener noreferrer nofollow">'
               '<span class="t">%s ↗</span><span class="c">%s</span></a>' % (url, esc(name), esc(note)))
out.append('</div>')
out.append('<h2 class="sec">Post &amp; EMS</h2>')
out.append('<p>For postal and EMS items — a code like <span class="mono">RR123456789NP</span> (ending in the destination '
           'country, e.g. <b>NP</b> for Nepal):</p>')
out.append('<div class="guidegrid">')
for name, url, note in POSTAL_DIR:
    out.append('<a class="chcard" href="%s" target="_blank" rel="noopener noreferrer nofollow">'
               '<span class="t">%s ↗</span><span class="c">%s</span></a>' % (url, esc(name), esc(note)))
out.append('</div>')
out.append('<div class="tools"><a class="btn" href="/shipping">Shipping overview &amp; transit times</a>'
           '<a class="btn ghost" href="/calculator">Estimate landed cost</a></div>')
out.append('<p class="fineprint">Carrier and authority links are provided for convenience and point to third-party '
           'websites; Customs Nepal is not affiliated with them and does not control their content or availability. '
           'Container-line detection is a best-effort guess from the owner code and is not guaranteed.</p>')
out.append(TRACKER_SCRIPT)
out.append('</div>' + FOOT)
(pub / 'shipping' / 'track.html').write_text(''.join(out), encoding='utf-8')

# ---------------- hub ----------------
OCEAN = [
 ('Shanghai / Ningbo (China)', 'Kolkata / Vizag', '~14–22 days*'),
 ('Singapore', 'Kolkata / Vizag', '~7–12 days'),
 ('Port Klang (Malaysia)', 'Kolkata', '~8–12 days'),
 ('Jebel Ali (UAE)', 'Nhava Sheva', '~5–8 days'),
 ('Rotterdam / Hamburg (Europe)', 'Nhava Sheva', '~20–28 days'),
 ('Rotterdam (Europe)', 'Kolkata', '~26–32 days'),
 ('US East Coast (New York)', 'Nhava Sheva', '~30–40 days'),
]
INLAND_T = [
 ('Kolkata / Haldia', '~720–770 km', 'Broad-gauge rail → Raxaul + road', '~3–6 days'),
 ('Visakhapatnam', '~1,400 km', 'Container block trains', '~4–7 days'),
 ('Nhava Sheva / Mundra', '~1,850–2,000 km', 'Rail (CONCOR) / road', '~6–9 days'),
]
faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": "Does Nepal have a seaport?",
     "acceptedAnswer": {"@type": "Answer", "text": "No. Nepal is landlocked. Ocean cargo reaches Nepal by sea to a gateway port in India (mainly Kolkata/Haldia or Visakhapatnam) or Bangladesh (Mongla/Chattogram), then by rail or road to a Nepal dry port, where it is cleared by Nepal Customs."}},
    {"@type": "Question", "name": "Which port is used for shipping to Nepal?",
     "acceptedAnswer": {"@type": "Answer", "text": "Most of Nepal's sea cargo is routed through Kolkata/Haldia or, increasingly, Visakhapatnam on India's east coast, then by broad-gauge rail to the Birgunj dry port (ICD Sirsiya). West-coast ports (Nhava Sheva, Mundra) are used for cargo from Europe, the Gulf and the Americas."}},
    {"@type": "Question", "name": "How long does ocean freight to Nepal take?",
     "acceptedAnswer": {"@type": "Answer", "text": "Indicatively 3–6 weeks door-to-dry-port: the sea leg to an Indian gateway (roughly 1–6 weeks depending on origin) plus the inland rail/road leg to Birgunj (about 3–9 days) and customs clearance. Congestion, transshipment and documentation can extend this."}}]}
title = 'Shipping to Nepal: ocean freight ports, routes & transit times | Customs Nepal'
desc = ("How ocean freight reaches landlocked Nepal — the Indian and Bangladeshi gateway ports (Kolkata, Haldia, "
        "Visakhapatnam, Nhava Sheva, Mundra, Mongla, Chattogram), the Nepal dry ports/ICDs, transit corridors, "
        "indicative transit times, and how to track your container.")
bc = [('Home', '/'), ('Shipping', '')]
out = [page_head(title, desc, '/shipping', bc, extra_ld=[faq]), crumb_html(bc)]
out.append('<h1>Shipping &amp; ocean freight to Nepal</h1>')
out.append('<p class="lede">Nepal is landlocked — it has no seaport. Every container of sea freight reaches Nepal the '
           'same way: by ocean to a gateway port in India or Bangladesh, then by rail or road to a Nepal dry port, '
           'where it is cleared by Nepal Customs. Here are the ports, the corridors, the transit times, and how to '
           'track it.</p>')
out.append('<div class="exstats">'
           '<div class="extile"><b>0</b><span>Nepal seaports (landlocked)</span></div>'
           '<div class="extile"><b>7</b><span>Gateway ports used</span></div>'
           '<div class="extile"><b>5</b><span>Nepal dry ports (ICD)</span></div></div>')
out.append('<div class="note">Nepal’s sea access runs on the <b>Nepal–India Treaty of Transit</b> (the main '
           'route, via Indian ports) and a <b>Nepal–Bangladesh</b> transit arrangement (an eastern alternative). '
           'Goods for China move overland instead — by road via Rasuwagadhi (Kerung) and Tatopani (Khasa) — not by '
           'sea.</div>')

# ---- route map: ports, dry ports and the inland legs drawn on Natural Earth (data/trade/route_map.json, offline) ----
def route_map():
    import math
    f = root / 'data' / 'trade' / 'route_map.json'
    if not f.exists():
        return ''
    M = json.loads(f.read_text(encoding='utf-8'))
    W, H, k, (tx, ty) = M['w'], M['h'], M['k'], M['t']
    def xy(lat, lon):
        return tx + k * math.radians(lon), ty - k * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    b = ['<rect width="%d" height="%d" class="rm-sea"/>' % (W, H)]
    for iso, d in M['paths'].items():
        b.append('<path d="%s" class="%s"/>' % (d, 'rm-np' if iso == 'NPL' else 'rm-land'))
    for iso, lab, lat, lon in (('IND', 'INDIA', 22.8, 78.6), ('BGD', 'BANGLADESH', 24.3, 90.1), ('NPL', 'NEPAL', 28.6, 83.4), ('CHN', 'CHINA', 30.2, 86.0)):
        x, y = xy(lat, lon)
        b.append('<text x="%.0f" y="%.0f" class="rm-cty" text-anchor="middle">%s</text>' % (x, y, lab))
    for lab, lat, lon in (('Bay of Bengal', 18.6, 88.6), ('Arabian Sea', 18.2, 69.4)):
        x, y = xy(lat, lon)
        b.append('<text x="%.0f" y="%.0f" class="rm-seal" text-anchor="middle">%s</text>' % (x, y, lab))
    # inland legs: each gateway to the dry port it feeds
    for key, n in NODES.items():
        if n['type'] != 'gateway' or not n.get('feeds') or n['feeds'] not in NODES:
            continue
        d = NODES[n['feeds']]
        x1, y1 = xy(n['lat'], n['lon']); x2, y2 = xy(d['lat'], d['lon'])
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1; ln = math.hypot(dx, dy) or 1
        bend = 0.12 * ln * (1 if key not in ('haldia',) else -1)
        cx, cy = mx - dy / ln * bend, my + dx / ln * bend
        rail = n['country'] == 'India'   # Indian gateways move Nepal boxes mainly by container train; Bangladesh legs are mainly road
        cls = ('rm-bd' if n['country'] == 'Bangladesh' else 'rm-in') + (' rm-rail' if rail else '')
        b.append('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" class="rm-leg %s"><title>%s to %s: %s, %s</title></path>'
                 % (x1, y1, cx, cy, x2, y2, cls, n['short'], d['short'], n['mode'], n.get('to_birgunj', '')))
    for key, n in NODES.items():
        x, y = xy(n['lat'], n['lon']); gw = n['type'] == 'gateway'
        lab = n['short'].replace(' ICD', '').replace(' Dry Port', '')
        if gw:
            shape = '<circle cx="%.1f" cy="%.1f" r="8" class="rm-port %s"/>' % (x, y, 'rm-bd' if n['country'] == 'Bangladesh' else 'rm-in')
        else:
            shape = '<rect x="%.1f" y="%.1f" width="13" height="13" rx="3" class="rm-icd"/>' % (x - 6.5, y - 6.5)
        # label placement: dry ports above (they cluster on the border), ports to the side away from the coast
        if not gw:
            lx, ly, anc = x, y - 13, 'middle'
            if key in ('chobhar',): lx, ly, anc = x + 12, y - 4, 'start'
            if key in ('biratnagar',): lx, ly, anc = x - 10, y + 22, 'end'
            if key == 'birgunj': lx, ly, anc = x - 12, y + 5, 'end'
        else:
            west = n['lon'] < 80
            lx, ly, anc = (x + 13, y + 5, 'start') if west else (x - 13, y + 5, 'end')
            if key == 'haldia': lx, ly, anc = x - 13, y + 18, 'end'
            if key == 'mongla': lx, ly, anc = x + 13, y + 5, 'start'
            if key == 'chittagong': lx, ly, anc = x + 4, y + 26, 'end'
        b.append('<a href="/shipping/%s" aria-label="%s">%s<text x="%.1f" y="%.1f" class="rm-lab" text-anchor="%s">%s</text></a>'
                 % (key, html.escape(n['name']), shape, lx, ly, anc, html.escape(lab)))
    svg = ('<svg class="rmap" viewBox="0 0 %d %d" role="img" aria-label="Sea gateways in India and Bangladesh and the rail and road legs to Nepal’s dry ports" '
           'xmlns="http://www.w3.org/2000/svg">%s</svg>' % (W, H, ''.join(b)))
    css = ('<style>.rmfig{margin:1.2em 0;background:var(--card);border:1px solid var(--border);border-radius:16px;padding:14px;overflow:hidden}'
           '.rmfig figcaption{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px 16px;font-weight:700;margin-bottom:10px}'
           '.rmfig .rmleg{display:flex;flex-wrap:wrap;gap:4px 14px;font-weight:400;font-size:.8rem;color:var(--fg2)}'
           '.rmleg i{display:inline-block;vertical-align:middle;margin-right:5px}.rmleg .p{width:10px;height:10px;border-radius:50%;background:#2a78d6}'
           '.rmleg .pb{width:10px;height:10px;border-radius:50%;background:#eb6834}.rmleg .s{width:10px;height:10px;border-radius:3px;background:#1baf7a}'
           '.rmleg .r{width:22px;border-top:3px dashed #2a78d6}.rmleg .o{width:22px;border-top:3px solid #2a78d6}'
           '.rmwrap{overflow-x:auto}.rmswipe{display:none}@media(max-width:660px){.rmswipe{display:inline}}'
           '.rmap{display:block;width:100%;min-width:620px;height:auto}'
           '.rmap .rm-sea{fill:#e6f0fb}.rmap .rm-land{fill:#f7f8fa;stroke:#c9d3df;stroke-width:.8}.rmap .rm-np{fill:#fde6dc;stroke:#e0603a;stroke-width:1.4}'
           '.rmap .rm-cty{font:700 13px var(--f,system-ui);letter-spacing:.18em;fill:#94a3b8}.rmap .rm-seal{font:italic 13px var(--f,system-ui);fill:#7da7d9}'
           '.rmap .rm-leg{fill:none;stroke-width:3;stroke-linecap:round;opacity:.9}.rmap .rm-leg.rm-in{stroke:#2a78d6}.rmap .rm-leg.rm-bd{stroke:#eb6834}'
           '.rmap .rm-leg.rm-rail{stroke-dasharray:9 6}'
           '.rmap .rm-port{stroke:#fff;stroke-width:2.5}.rmap .rm-port.rm-in{fill:#2a78d6}.rmap .rm-port.rm-bd{fill:#eb6834}.rmap .rm-icd{fill:#1baf7a;stroke:#fff;stroke-width:2}'
           '.rmap .rm-lab{font:700 14px var(--f,system-ui);fill:#0f172a;paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round}'
           '.rmap a:hover .rm-lab,.rmap a:focus .rm-lab{fill:#2a5bd7;text-decoration:underline}'
           '@media(prefers-color-scheme:dark){.rmap .rm-sea{fill:#0e1d33}.rmap .rm-land{fill:#1a2436;stroke:#2c3a52}.rmap .rm-np{fill:#4a2418;stroke:#ff8a5c}'
           '.rmap .rm-lab{fill:#e2e8f0;stroke:#0b1220}.rmap .rm-cty{fill:#55657d}.rmap .rm-seal{fill:#3d6aa3}}</style>')
    return (css + '<figure class="rmfig"><figcaption><span>How sea freight reaches Nepal</span><span class="rmleg">'
            '<span><i class="p"></i>Indian gateway port</span><span><i class="pb"></i>Bangladesh gateway port</span><span><i class="s"></i>Nepal dry port</span>'
            '<span><i class="r"></i>Rail leg</span><span><i class="o"></i>Road leg</span></span></figcaption><div class="rmwrap">' + svg + '</div>'
            '<p class="fineprint" style="margin:.6em 0 0">Tap a port or dry port to open its guide. Lines show which dry port each gateway mainly feeds; they are drawn '
            'as curves, not the actual rail or road alignment. <span class="rmswipe">Swipe the map to see the western ports. </span>Map: Natural Earth.</p></figure>'
            '<script>(function(){var w=document.querySelector(".rmwrap");if(w&&w.scrollWidth>w.clientWidth)w.scrollLeft=(w.scrollWidth-w.clientWidth)*0.9;})();</script>')

out.append(route_map())
out.append('<h2 class="sec">The corridors</h2>')
out.append('<h3 class="head">Eastern India corridor — the primary route</h3>')
out.append(chain_html(['Ocean vessel', 'Kolkata / Haldia / Vizag', 'Broad-gauge rail', 'Raxaul (border)', 'Birgunj ICD', 'Nepal market']))
out.append('<h3 class="head">Western India corridor — for Europe, Gulf & the Americas</h3>')
out.append(chain_html(['Ocean vessel', 'Nhava Sheva / Mundra', 'Rail (CONCOR) / road', 'Birgunj corridor', 'Birgunj / Bhairahawa ICD', 'Nepal market']))
out.append('<h3 class="head">Bangladesh corridor — an eastern alternative</h3>')
out.append(chain_html(['Ocean vessel', 'Mongla / Chattogram', 'Banglabandha–Phulbari transit', 'Kakarbhitta (border)', 'Eastern Nepal']))

out.append('<h2 class="sec">Indicative transit times</h2>')
out.append('<p>Planning ranges only — not quotes. Totals run roughly <b>3–6 weeks door-to-dry-port</b> once you add '
           'port dwell and customs clearance.</p>')
out.append('<h3 class="head">Ocean leg · origin → Indian gateway</h3>')
out.append('<div class="tscroll"><table class="tbl"><thead><tr><th>From</th><th>To gateway</th><th>Typical sea transit</th></tr></thead><tbody>')
for a, b, c in OCEAN:
    out.append('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (esc(a), esc(b), esc(c)))
out.append('</tbody></table></div>')
out.append('<h3 class="head">Inland leg · Indian gateway → Birgunj ICD</h3>')
out.append('<div class="tscroll"><table class="tbl"><thead><tr><th>Gateway</th><th>Distance</th><th>Mode</th><th>Typical transit</th></tr></thead><tbody>')
for a, b, c, d in INLAND_T:
    out.append('<tr><td>%s</td><td class="unit">%s</td><td>%s</td><td>%s</td></tr>' % (esc(a), esc(b), esc(c), esc(d)))
out.append('</tbody></table></div>')
out.append('<p class="fineprint">*Most East-Asia routings transship at Singapore, Port Klang or Colombo. Sea times '
           'exclude port dwell and the inland leg; add customs clearance at the dry port.</p>')

out.append('<h2 class="sec">Gateway ports</h2>')
out.append('<p>The sea ports Nepal’s cargo passes through — in India and Bangladesh:</p>')
out.append('<div class="guidegrid">')
for s in GATEWAYS:
    out.append(node_card(s))
out.append('</div>')

out.append('<h2 class="sec">Nepal dry ports (ICDs)</h2>')
out.append('<p>Where the sea-and-rail journey ends and Nepal Customs clears the goods:</p>')
out.append('<div class="guidegrid">')
for s in ICDS:
    out.append(node_card(s))
out.append('</div>')

out.append('<div class="tools"><a class="btn" href="/shipping/track">Track a container to Nepal</a>'
           '<a class="btn ghost" href="/calculator">Landed-cost calculator</a>'
           '<a class="btn ghost" href="/imports">Import duty &amp; HS codes</a></div>')
out.append('<p class="fineprint">A reference overview for Nepali importers and exporters. Routing, rates and transit '
           'times vary — always confirm with your freight forwarder, shipping line and the '
           '<a href="https://www.customs.gov.np" target="_blank" rel="noopener noreferrer nofollow">Department of Customs</a>.</p>')
out.append('</div>' + FOOT)
(pub / 'shipping.html').write_text(''.join(out), encoding='utf-8')

# ---------------- append styles to seo.css ----------------
SHIPCSS = """
.chain{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:.5em 0 1.2em}
.chain .seg{background:var(--accent-bg);color:var(--accent);font-weight:600;font-size:.82rem;padding:5px 10px;border-radius:8px;white-space:nowrap}
.chain .ar{color:var(--muted);font-weight:700}
.trkbox{display:flex;gap:8px;margin:1em 0 .4em;flex-wrap:wrap}
.trkbox input{flex:1 1 240px;min-width:0;height:50px;padding:0 15px;border:1.5px solid var(--border);border-radius:12px;background:var(--card);color:var(--fg);font-size:1rem;outline:none}
.trkbox input:focus{border-color:var(--accent)}
.trkbox .trkgo{flex:0 0 auto;height:50px;padding:0 22px;border:0;border-radius:12px;background:var(--accent);color:#fff;font-weight:700;font-size:.95rem;cursor:pointer}
.trkresult{margin:.2em 0 1em}
.trkcard{background:var(--card);border:1px solid var(--border);border-left:4px solid var(--accent);border-radius:12px;padding:14px 16px}
.trkcard.ok{border-left-color:var(--free)}
.trkcard.warn{border-left-color:var(--mid)}
.trkhdr{margin:0 0 4px;font-weight:600}
.trkchk{font-size:.7rem;font-weight:600;color:var(--free);background:var(--free-bg);padding:2px 7px;border-radius:6px;margin-left:6px;white-space:nowrap}
.trknum{font-family:var(--mono);font-size:1.1rem;letter-spacing:.02em;margin:.2em 0 .6em}
.trkbtns{display:flex;flex-wrap:wrap;gap:8px;margin:.3em 0}
.trkhint{font-size:.82rem;color:var(--muted);margin:.4em 0 0}
.trktl{margin:14px 0 2px;border-top:1px solid var(--border);padding-top:12px}
.trktl-h{margin:0 0 10px;font-weight:700;font-size:.9rem}
.trktl-list{list-style:none;margin:0;padding:0}
.trktl-list li{position:relative;padding:0 0 14px 20px;border-left:2px solid var(--border)}
.trktl-list li:last-child{padding-bottom:0}
.trktl-list li:before{content:"";position:absolute;left:-7px;top:3px;width:11px;height:11px;border-radius:50%;background:var(--free);border:2px solid var(--card)}
.trktl-list li.pln:before{background:var(--muted)}
.trktl-list li.pln{opacity:.75}
.trktl-m{display:block;font-weight:600;font-size:.9rem}
.trktl-l{display:block;font-size:.84rem;color:var(--fg-2)}
.trktl-t{display:block;font-size:.76rem;color:var(--muted)}
.trktl-src{font-size:.76rem;color:var(--muted);margin:10px 0 0}
.trkbtns.alt{gap:6px;margin-top:4px}
.trkbtns.alt .btn{font-size:.8rem;padding:7px 11px;background:var(--card);color:var(--fg-2);border:1px solid var(--border)}
.trkbtns.alt .btn:hover{border-color:var(--accent);color:var(--accent)}
"""
css_path = pub / 'seo.css'
cur = css_path.read_text(encoding='utf-8') if css_path.exists() else ''
if '.chain{' not in cur:
    css_path.write_text(cur + '\n' + SHIPCSS.strip() + '\n', encoding='utf-8')

# ---------------- inject URLs into sitemap.xml ----------------
sm_path = pub / 'sitemap.xml'
sm = sm_path.read_text(encoding='utf-8')
rows = ['  <url><loc>%s/shipping</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>' % (SITE, TODAY),
        '  <url><loc>%s/shipping/track</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>' % (SITE, TODAY)]
for slug in list(NODES.keys()):
    rows.append('  <url><loc>%s/shipping/%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>' % (SITE, slug, TODAY))
if '/shipping</loc>' not in sm:
    sm = sm.replace('</urlset>', '\n'.join(rows) + '\n</urlset>')
    sm_path.write_text(sm, encoding='utf-8')

print('shipping_pages: hub + track + %d node pages (%d gateways, %d ICDs); styles + %d sitemap URLs'
      % (len(NODES), len(GATEWAYS), len(ICDS), len(NODES) + 2))
