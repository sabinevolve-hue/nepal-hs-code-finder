"""Written guides to importing into Nepal: /guides and /guides/<slug>.

Why: most of the site is reference data (tariff lines, product pages, country pages). Google AdSense turned the site
down for "low value content" on 26 Nov 2026. These guides are the long-form, written explanations that sit on top of
the data: how importing works, which documents, how customs values and classifies goods, what happens at the customs
office and every tax at the border. Figures quoted in them come from data/tariff.json and data/integrated.json, so
they stay correct when the tariff is rebuilt. Rules quoted from laws and notices carry their source and the date the
guide was last reviewed; re-read them when the Finance Act, Customs Act or Customs Regulation changes.

Run before trust_pages.py (the About page counts the guides) and before meta_pass.py:
    python3 scripts/guides_pages.py
"""
import json, pathlib, sys, collections, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pagekit as k
from statsfields import TARIFF_FY, TARIFF_FY_AD

root, pub, esc, SITE = k.root, k.pub, k.esc, k.SITE
(pub / 'guides').mkdir(exist_ok=True)
REVIEWED = '4 December 2026'
REVIEWED_ISO = '2026-12-04'
AUTHOR = 'Customs Nepal team'
PUBLISHER = 'Evolve Tech Pvt. Ltd.'

T = json.loads((root / 'data/tariff.json').read_text(encoding='utf-8'))
I = json.loads((root / 'data/integrated.json').read_text(encoding='utf-8'))
ROWS = T['rows']


def _num(x):
    x = str(x).strip().lower()
    if x in ('free', 'nil', 'exempt'):
        return 0.0
    try:
        return float(x)
    except ValueError:
        return None


GEN = collections.Counter(_num(r[5]) for r in ROWS)
N_LINES = len(ROWS)
N_SPECIFIC = sum(1 for v in I.values() if v.get('sp'))
N_SAFTA_LOWER = sum(1 for r in ROWS if _num(r[5]) is not None and _num(r[4]) is not None and _num(r[4]) < _num(r[5]))
N_OTHER = sum(1 for r in ROWS if re.match(r'(?i)^[-\s]*other\b', r[1]))
FEES = collections.Counter(kk for v in I.values() for kk in (v.get('e') or {}))
N_VAT_EXEMPT = sum(1 for v in I.values() if v.get('v') == 0)
AG_RATES = sorted({(v.get('e') or {}).get('ag') for v in I.values() if (v.get('e') or {}).get('ag') is not None})
RO_RATES = sorted({(v.get('e') or {}).get('ro') for v in I.values() if (v.get('e') or {}).get('ro') is not None})
EX_CH = collections.Counter(c[:2] for c, v in I.items() if (v.get('e') or {}).get('ex') is not None)
CHN = {c.zfill(2): v['t'] for c, v in T['chapters'].items()}
SHORT = {'87': 'vehicles and their parts', '39': 'plastics and plastic articles', '73': 'articles of iron and steel',
         '72': 'iron and steel', '20': 'preparations of vegetables and fruit', '16': 'preparations of meat and fish',
         '84': 'machinery', '33': 'cosmetics and perfumery'}
fmt = lambda n: format(n, ',')
pc = lambda x: ('%g%%' % x)

F = dict(ty=TARIFF_FY, tyad=TARIFF_FY_AD, lines=fmt(N_LINES), sections=len(T['sections']), chapters=len(T['chapters']),
         heads=fmt(len(T['heads'])), other=fmt(N_OTHER), safta=fmt(N_SAFTA_LOWER), specific=fmt(N_SPECIFIC),
         ex=fmt(FEES['ex']), ag=fmt(FEES['ag']), ro=fmt(FEES['ro']), gr=fmt(FEES['gr']), cl=fmt(FEES['cl']),
         ot=fmt(FEES['ot']), vatx=fmt(N_VAT_EXEMPT), ag_rates=' and '.join(pc(x) for x in AG_RATES),
         ro_rates=', '.join(pc(x) for x in RO_RATES),
         g0=fmt(GEN[0.0]), g5=fmt(GEN[5.0]), g10=fmt(GEN[10.0]), g15=fmt(GEN[15.0]), g20=fmt(GEN[20.0]),
         g30=fmt(GEN[30.0]), g80=fmt(GEN[80.0]),
         ex_top=', '.join('%s (chapter %s, %d lines)' % (SHORT.get(c) or esc(CHN.get(c, c).split(';')[0]).lower(), int(c), n)
                          for c, n in EX_CH.most_common(3)))

# ---------------------------------------------------------------------------------------------------- sources
SRC = {
    'doc': ('Department of Customs, Government of Nepal', 'https://www.customs.gov.np'),
    'tariff': ('Customs Tariff %s, Department of Customs' % TARIFF_FY_AD, 'https://www.customs.gov.np'),
    'nnsw': ('Nepal National Single Window — FAQ on the EXIM code and licences, permits and certificates (LPCO)', 'https://nnsw.gov.np/trade/adminFaq/list'),
    'act': ('Customs Act, 2082 — Nepal Law Commission', 'https://www.lawcommission.gov.np/content/13544/customs-act--2082/'),
    'reg': ('“Nepal implements new Customs Regulations 2083”, Ratopati, 10 May 2026', 'https://english.ratopati.com/story/62113'),
    'reg2': ('“Customs Regulation 2083 replaces 2064 rules”, Khabarhub, 10 May 2026', 'https://english.khabarhub.com/2026/10/548024/'),
    'valdb': ('“Nepal pilots online customs valuation system”, The Kathmandu Post, 8 Oct 2025', 'https://kathmandupost.com/money/2025/10/08/nepal-pilots-online-customs-valuation-system-to-boost-trade-transparency'),
    'pen': ('“Govt imposes cash fine up to 200% for customs fraud”, Republica', 'https://myrepublica.nagariknetwork.com/news/govt-imposes-cash-fine-up-to-200-for-customs-fraud-91-92.html'),
    'ita': ('Nepal Country Commercial Guide: Import Requirements and Documentation, US International Trade Administration (June 2026)', 'https://www.trade.gov/country-commercial-guides/nepal-import-requirements-and-documentation'),
    'itatar': ('Nepal Country Commercial Guide: Import Tariffs, US International Trade Administration (June 2026)', 'https://www.trade.gov/country-commercial-guides/nepal-import-tariffs'),
    'doc_comm': ('Department of Commerce, Supplies and Consumer Protection (import and export restrictions)', 'https://www.doc.gov.np'),
    'tepc': ('Trade and Export Promotion Centre — procedures', 'https://tepc.gov.np/category/procedure/'),
    'nrb': ('Nepal Rastra Bank — Foreign Exchange Management Department', 'https://www.nrb.org.np'),
    'mof': ('Ministry of Finance — Finance Act and budget', 'https://www.mof.gov.np'),
    'ird': ('Inland Revenue Department — PAN and VAT registration', 'https://ird.gov.np'),
    'wco': ('World Customs Organization — the Harmonized System', 'https://www.wcoomd.org/en/topics/nomenclature/overview.aspx'),
    'logc': ('Logistics Cluster — Nepal customs information', 'https://dlca.logcluster.org/node/1026'),
}



def fill(text):
    """Insert the %(name)s figures from F; any other % sign is literal (a doubled %% also becomes one %)."""
    text = re.sub(r'%\((\w+)\)[sd]', lambda m: str(F[m.group(1)]), text)
    return text.replace('%%', '%')


# ---------------------------------------------------------------------------------------------------- guides
G = []

G.append(dict(
    slug='how-to-import-goods-into-nepal',
    title='How to import goods into Nepal: step by step',
    short='Import into Nepal, step by step',
    dek='From registering the business to getting the goods out of customs: the eight steps of a commercial import, '
        'what each one involves and where people usually get stuck.',
    body=fill('''
<p>Importing into Nepal is not hard once you know the order of things. Most delays come from doing a step too late —
finding out at the border that the goods need a permit, or that the invoice does not match the letter of credit. This
guide walks through a normal commercial import from start to finish. The later guides go deeper into
<a href="/guides/documents-for-customs-clearance-nepal">documents</a>, <a href="/guides/how-to-find-the-right-hs-code">classification</a>,
<a href="/guides/customs-valuation-in-nepal">valuation</a>, <a href="/guides/customs-clearance-process-nepal">the clearance itself</a> and
<a href="/guides/taxes-on-imports-in-nepal">the taxes</a>.</p>

<h2>1. Register the business and get a PAN</h2>
<p>Customs, banks and the permit-issuing agencies all ask who the importer is. A registered firm or company with a
Permanent Account Number (PAN) from the Inland Revenue Department is the starting point. If the business is registered for
VAT, the 13% VAT paid at customs can usually be claimed back as input tax, which makes a large difference to cash flow.
Open a bank account in the business's name: foreign payments for imports go through banks.</p>

<h2>2. Get an EXIM code</h2>
<p>The EXIM code is the Department of Customs' registration of an importer or exporter. It is applied for online through the
Nepal National Single Window (NNSW): you enter the business PAN and an email address, confirm the one-time code sent to
the email, fill in the form (business details, tax details, registration and attachments) and submit it. The application
goes to the customs office for approval. Without an EXIM code a declaration cannot be lodged in your name, so do this
before the first shipment, and keep it renewed.</p>

<h2>3. Find the HS code and the duty</h2>
<p>Every product has an 8-digit HS code in the Nepal Customs Tariff %(ty)s, and the code decides the duty, any excise and
fees, whether VAT applies and whether a permit is needed. Search the <a href="/">tariff</a>, then read the
<a href="/guides/how-to-find-the-right-hs-code">classification guide</a> if two codes look possible. Use the
<a href="/calculator">landed-cost calculator</a> to see what the shipment will cost in rupees once duty and VAT are added —
before you agree a price with the supplier, not after.</p>
<p>If the classification really is uncertain, the Customs Regulation 2083 lets an importer ask the Department of Customs for
an <b>advance ruling</b> on classification or origin before importing. According to reports of the new regulation, the request
must be made at least 45 days before the import and the ruling is valid for two years.</p>

<h2>4. Check whether the goods need a permit</h2>
<p>Most goods need no import licence. A smaller group is banned outright or needs approval from another agency first — for
example medicines, food and plants, telecommunications and radio equipment, arms and explosives, precious metals, and
chemicals. Licences, permits, certificates and other approvals (LPCO) are now requested through the NNSW portal, and where
a quota applies the system will not let you import more than the approved quantity. Look up your HS code on
<a href="/import-rules">import permits</a> to see which authority, if any, you need.</p>

<h2>5. Agree the terms and pay through a bank</h2>
<p>Agree the price and the delivery term (Incoterm) with the supplier. The term matters because customs duty is charged on
the <b>CIF value</b> — cost, insurance and freight up to the Nepal border — so if you buy FOB or EXW you must add the freight
and insurance yourself when you work out the cost. Payment abroad goes through a Nepali commercial bank under Nepal Rastra
Bank's foreign exchange rules: by letter of credit (LC), by documentary collection, or by advance payment within the limits
the central bank sets. The bank will want a <a href="/invoice">proforma invoice</a> to open an LC; make sure the description,
quantity and HS code on it match what the supplier will actually ship.</p>

<h2>6. Ship the goods to a Nepal customs point</h2>
<p>Sea cargo for Nepal lands at an Indian or Bangladeshi port — usually Kolkata/Haldia or Visakhapatnam — and travels on to a
Nepal dry port such as Birgunj in transit, under transit documents and insurance arranged by the forwarder. Air cargo
arrives at Tribhuvan International Airport in Kathmandu. Goods from India and China by road enter through the border customs
offices. Which customs office you use decides where the goods are cleared; see <a href="/shipping">shipping routes</a> and
<a href="/customs-offices">customs offices</a>.</p>

<h2>7. Declare the goods and pay the taxes</h2>
<p>The import declaration is lodged electronically in the customs system (NECAS, built on ASYCUDA World), almost always by a
licensed customs agent acting for the importer, with the invoice, packing list, transport document and any permits attached.
The system assigns a risk channel: low-risk goods are released with little or no checking, others have their documents
checked or are physically examined. Customs confirms the classification and value, the duty, excise, fees and VAT are paid,
and the goods are released. The <a href="/guides/customs-clearance-process-nepal">clearance guide</a> explains each stage.</p>

<h2>8. Keep the records</h2>
<p>Clearance is not the end of customs' interest. Under the new regulation, customs can carry out a post-clearance audit of
documents, accounts and stock at the importer's premises within four years of clearance. Keep the invoice, the declaration,
the bank documents and the permits together for each shipment, and use the declared values in your own accounts.</p>

<div class="box"><p><b>Checklist before the first shipment</b></p><ul>
<li>Business registered, PAN (and VAT, if registered) in hand</li>
<li>EXIM code approved in NNSW</li>
<li>HS code chosen and landed cost worked out</li>
<li>Permit requirement checked; LPCO applied for if needed</li>
<li>Incoterm agreed; payment route agreed with the bank</li>
<li>Customs agent and forwarder appointed</li>
</ul></div>
'''),
    sources=['nnsw', 'reg', 'reg2', 'ita', 'doc', 'ird', 'nrb', 'doc_comm'],
    related=[('/calculator', 'Landed-cost calculator'), ('/import-rules', 'Import permits by HS code'),
             ('/shipping', 'Shipping routes to Nepal'), ('/invoice', 'Proforma invoice maker')],
))

G.append(dict(
    slug='documents-for-customs-clearance-nepal',
    title='Documents needed for customs clearance in Nepal',
    short='Documents for customs clearance',
    dek='The papers customs, the bank and the transit authorities ask for, what each one proves, and the mismatches '
        'that hold shipments up.',
    body=fill('''
<p>Customs clears goods on the strength of documents. Each one answers a question — what the goods are, what was paid,
where they come from, who is importing them and whether another authority has approved them. When the answers disagree
with each other, the shipment stops. This is the usual set for a commercial import; your customs agent will tell you if a
particular office or product needs more.</p>

<h2>The core set</h2>
<ul>
<li><b>Commercial invoice</b> — seller, buyer, a clear description of each item, quantity, unit price, total, currency and the
delivery term (Incoterm). It is the starting point for the customs value. A vague description (“parts”, “accessories”,
“goods as per PI”) invites questions; describe what the item is and what it is made of.</li>
<li><b>Packing list</b> — what is in each package, with gross and net weights. Customs uses it to examine the goods and to check
quantities.</li>
<li><b>Transport document</b> — bill of lading (sea), air waybill (air) or consignment note / lorry receipt (road).</li>
<li><b>Certificate of origin</b> — needed to claim a lower preferential rate, such as the SAFTA rate for goods made in India and
other SAARC countries. Without it the general rate applies. See <a href="/safta">SAFTA lower duty</a>.</li>
<li><b>Bank payment documents</b> — the letter of credit, documentary collection papers or the bank's advance-payment record,
showing the foreign exchange was paid through the banking system.</li>
<li><b>Importer's registration</b> — PAN/VAT certificate and the EXIM code issued through the National Single Window.</li>
<li><b>Insurance</b> — the policy or certificate, which also shows the insurance cost that forms part of the CIF value.</li>
</ul>

<h2>Documents that depend on the goods</h2>
<ul>
<li><b>Licences, permits and certificates (LPCO)</b> from the agency that controls the product — for example drugs, food and plant
or animal products (quarantine), telecommunications equipment, chemicals and explosives. These are now requested and
issued through the NNSW portal. Look up your code on <a href="/import-rules">import permits</a>.</li>
<li><b>Test, quality or conformity certificates</b> where the product is covered by a Nepal standard or a safety rule.</li>
<li><b>Exemption letters</b> where the goods are imported duty-free under a project, agreement or Ministry of Finance approval.</li>
</ul>

<h2>Documents for goods in transit through India</h2>
<p>Sea cargo for Nepal moves from the Indian port to the Nepal border in transit. The forwarder arranges the transit
declaration (Customs Transit Declaration), transit insurance and the other papers the Indian authorities require for that
leg. These travel with the goods and are closed at the Nepal border; delays here are about the transit papers, not Nepal
customs, so give the forwarder complete invoices and packing lists early.</p>

<h2>The mismatches that cause most delays</h2>
<ul>
<li>The invoice description, quantity or value differs from the LC or the proforma invoice the bank holds.</li>
<li>The HS code the supplier printed on the invoice is the exporting country's code, not the Nepal 8-digit code. Nepal's code
is the one that counts; check it in the <a href="/tariff">Nepal tariff</a>.</li>
<li>The certificate of origin names a different exporter, invoice number or product than the invoice.</li>
<li>Weights on the packing list do not match the transport document.</li>
<li>A permit was applied for after the goods arrived.</li>
</ul>
<p>Customs can impose heavy penalties for false or forged documents — reports of the Customs Act 2082 put the cash penalty for
using counterfeit documents to evade revenue at up to 200%% of the amount evaded. Getting the documents consistent is far cheaper.</p>

<div class="box"><p><b>Tip.</b> The <a href="/invoice">invoice maker</a> lays out a proforma or commercial invoice with the
Nepal HS code and an estimate of duty and VAT for each line, so the bank, the supplier and the customs agent all work from
the same description.</p></div>
'''),
    sources=['ita', 'nnsw', 'doc', 'logc', 'pen', 'doc_comm', 'tepc'],
    related=[('/import-rules', 'Import permits by HS code'), ('/safta', 'SAFTA certificate of origin'),
             ('/invoice', 'Invoice maker'), ('/shipping', 'Shipping and transit routes')],
))

G.append(dict(
    slug='how-to-find-the-right-hs-code',
    title='How to find the right HS code for your product in Nepal',
    short='Find the right HS code',
    dek='How the Nepal tariff is organised, the six rules customs uses to classify goods, and how to avoid the most '
        'common classification mistakes.',
    body=fill('''
<p>The HS code decides almost everything about an import: the customs duty, any excise and fees, whether VAT applies,
whether a permit is needed and which statistics the shipment ends up in. Choosing it is not a matter of finding the line
whose words look closest to your product. Customs classifies goods by a fixed method, and the same method will be applied
to your declaration.</p>

<h2>How the tariff is organised</h2>
<p>Nepal uses the Harmonized System (HS) maintained by the World Customs Organization. The Customs Tariff %(ty)s has
%(sections)d sections, %(chapters)d chapters, %(heads)s headings and %(lines)s 8-digit tariff lines. The first six digits
are the international HS subheading, the same in every country; Nepal adds the last two digits for its own national
lines. Take 8471.30.10: chapter 84 (machinery), heading 84.71 (automatic data-processing machines — computers),
subheading 8471.30 (portable computers weighing not more than 10 kg), and Nepal's national line 8471.30.10 (notebooks and
laptops), next to 8471.30.20 for tablets and 8471.30.90 for other portable machines.</p>
<p>Each section and chapter begins with <b>legal notes</b>. They are part of the law, not commentary: they say what a chapter
includes and excludes, and they override the wording of individual lines. Many classification mistakes come from skipping
them. You can read them on each chapter page of the <a href="/tariff">tariff</a>.</p>

<h2>The six General Rules of Interpretation, in plain words</h2>
<ol>
<li><b>Rule 1.</b> Classification is decided by the wording of the headings and the section and chapter notes. The titles of
sections and chapters are only a guide.</li>
<li><b>Rule 2.</b> (a) An incomplete or unassembled article is classified as the finished article if it already has its essential
character — a flat-packed table is still a table. (b) A reference to a material includes mixtures and goods made of it,
which then go to Rule 3.</li>
<li><b>Rule 3.</b> When goods could fall in two or more headings: (a) the most specific description wins; (b) mixtures, composite
goods and sets put up for retail sale go by the material or component that gives them their essential character; (c) if neither decides it, the
heading that comes last in numerical order applies.</li>
<li><b>Rule 4.</b> Goods that fit no heading go with the goods they are most akin to.</li>
<li><b>Rule 5.</b> Cases made for a particular article (camera cases, instrument cases) go with the article; ordinary packing
goes with the goods it contains.</li>
<li><b>Rule 6.</b> Within a heading, the subheading is chosen by the same rules, comparing only subheadings at the same level.</li>
</ol>
<p>The full official text is in the <a href="/browse">Browse</a> section of this site.</p>

<h2>A practical method</h2>
<ol>
<li><b>Describe the product precisely</b>: what it is, what it is made of, what it does, and whether it is complete, a part or
an accessory.</li>
<li><b>Find the chapter</b> by what the product is, not by the industry that uses it. A steel bolt used in a car is still a steel
bolt (chapter 73), not a car part (chapter 87).</li>
<li><b>Read the chapter and section notes</b> before choosing a heading. Section XVI, for example, has its own rules for parts of
machines.</li>
<li><b>Choose the heading, then the subheading</b>, applying Rules 1 to 6 in order.</li>
<li><b>Choose the national line</b> and read the whole path of indented descriptions above it — a line that just says “Other”
means “other than the lines above it under the same heading”. %(other)s of Nepal's %(lines)s lines begin with “Other”.</li>
<li><b>Check the result</b> against what customs has accepted before: the product pages on this site show how much Nepal imported
under each code, which tells you whether a code is in normal use.</li>
</ol>

<h2>Common mistakes</h2>
<ul>
<li><b>Using the supplier's code.</b> The exporting country's code shares only the first six digits with Nepal's, and sometimes
not even those, because countries apply different HS editions.</li>
<li><b>Classifying parts as the machine.</b> Parts are classified by the notes on parts; many have their own headings.</li>
<li><b>Classifying by use instead of by what the goods are</b>, unless the heading itself is defined by use.</li>
<li><b>Choosing a lower-duty line that does not describe the goods.</b> Customs reclassifies, charges the difference and may
impose a penalty. A lower duty is only available if the goods genuinely fit the line — or come from a SAFTA country with a
certificate of origin.</li>
</ul>

<h2>When you are still unsure</h2>
<p>Try <a href="/ask-ai">Ask AI</a> for a ranked list of likely codes with reasons, then check each against the tariff text.
For a binding answer before you import, the Customs Regulation 2083 provides for an <b>advance ruling</b> from the Department
of Customs on classification (and origin); reports of the regulation say it must be requested at least 45 days before the
import and is valid for two years. A licensed customs agent can also advise on how a particular office has classified
similar goods.</p>
'''),
    sources=['tariff', 'wco', 'reg', 'reg2', 'doc'],
    related=[('/tariff', 'Tariff by chapter, with legal notes'), ('/browse', 'Rules of classification (GRI)'),
             ('/ask-ai', 'Ask AI'), ('/import-duty', 'Import duty by product')],
))

G.append(dict(
    slug='customs-valuation-in-nepal',
    title='How customs values imported goods in Nepal',
    short='How customs values your goods',
    dek='Why duty is charged on the CIF value, what counts as the transaction value, the other valuation methods, and '
        'how the new valuation database is used.',
    body=fill('''
<p>Customs duty in Nepal is mostly <i>ad valorem</i> — a percentage of the value of the goods. So the value customs accepts
matters as much as the rate. A 15%% duty on a value that customs raises by a fifth costs the same as an 18%% duty on the
value you declared.</p>

<h2>The basis: CIF value at the Nepal border</h2>
<p>The customs value is the value of the goods delivered to the Nepal border: the <b>cost</b> of the goods plus the
<b>insurance</b> and <b>freight</b> to the border — the CIF value. If you buy on FOB or EXW terms, the freight and insurance you
pay separately are added. The value in foreign currency is converted into rupees at the exchange rate customs applies on
the day of the declaration. Customs duty is calculated on this rupee value; excise and VAT are then calculated on the
value plus the duty (see <a href="/guides/taxes-on-imports-in-nepal">taxes on imports</a>).</p>

<h2>Transaction value comes first</h2>
<p>Nepal is a member of the World Trade Organization and follows the WTO Customs Valuation Agreement. The primary method is
the <b>transaction value</b>: the price actually paid or payable for the goods when sold for export to Nepal, with certain
adjustments. Reports of the Customs Regulation 2083 describe the transaction value as the primary basis, with the other
methods used only when it cannot be accepted.</p>
<p>What is typically added to the price paid, if not already included: freight and insurance to the border, commissions
(other than buying commissions), the cost of containers and packing, tools, moulds or materials the buyer supplied free to
the seller, and royalties or licence fees that are a condition of the sale.</p>

<h2>When customs does not accept the declared value</h2>
<p>Customs can question a value that looks too low or too high — because the buyer and seller are related, because the price
is out of line with recent imports of the same goods, or because the documents do not support it. The importer is then
asked to explain or prove the price (contracts, bank payments, price lists). If the transaction value still cannot be
used, the regulation sets out the fallback methods in order: the value of <b>identical goods</b>, then of <b>similar goods</b>,
then the <b>deductive</b> value (working back from the resale price in Nepal) and the <b>computed</b> value (building up from the
cost of production).</p>

<h2>The valuation database</h2>
<p>For years traders complained that customs used fixed reference prices rather than the price actually paid. In September
2025 the Department of Customs began piloting an <b>online valuation database</b> at the Biratnagar customs office. It records
the values recently accepted for previously imported goods and is used as a risk tool to flag possible under- or
over-declaration — a check on the declared value, not a price list that replaces it. The new regulation refers to an
electronic database being used to verify prices.</p>

<h2>Practical points</h2>
<ul>
<li>Make the invoice, the LC or bank payment and the declaration show the same price. The bank payment is strong evidence of
the price actually paid.</li>
<li>Keep the freight and insurance invoices: they are part of the value and customs may ask for them.</li>
<li>Discounts are accepted when they are real and shown on the invoice; a discount that appears only in a side letter will be
questioned.</li>
<li>If you have a related-party supplier, be ready to show the price is not influenced by the relationship.</li>
<li>Undervaluation is treated as revenue evasion. Penalties under the Customs Act 2082 are severe, and customs can audit
values for up to four years after clearance.</li>
</ul>

<h2>How the figures on this site relate to valuation</h2>
<p>Each <a href="/import-duty">product page</a> shows the average declared value per unit for that HS code in the last fiscal
year — the total import value divided by the quantity, across every grade, brand and origin. It is a useful sense-check on
a supplier's quote, but it is not a customs reference price and customs does not use it.</p>
'''),
    sources=['reg', 'reg2', 'valdb', 'pen', 'doc'],
    related=[('/calculator', 'Landed-cost calculator'), ('/insights/average-import-prices-nepal', 'Average import prices'),
             ('/guides/taxes-on-imports-in-nepal', 'Taxes on imports')],
))

G.append(dict(
    slug='customs-clearance-process-nepal',
    title='What happens at Nepal customs: declaration to release',
    short='Customs clearance, stage by stage',
    dek='Who files the declaration, how the risk channels work, what examination involves, how taxes are paid, and the '
        'new trusted-trader and audit rules.',
    body=fill('''
<p>Clearance is the part of an import most people never see: the customs agent handles it and the goods either come out
or they do not. Knowing the stages helps you give the agent what they need and understand why a shipment is held.</p>

<h2>1. The declaration</h2>
<p>Every import is declared electronically in the customs system, NECAS (Nepal's customs automation system, built on UNCTAD's
ASYCUDA World). The declaration states the importer and its EXIM code, the supplier, the origin, the HS code, the
quantity, the value and the delivery term for each item, and the supporting documents are attached. In practice the
declaration is filed by a <b>licensed customs agent</b> acting for the importer; the importer remains responsible for what is
declared.</p>

<h2>2. Risk selection: the channels</h2>
<p>The system scores each declaration for risk and routes it to a channel. Reports of the Customs Regulation 2083 name four
channels — green, yellow, red and blue — replacing routine inspection of everything. In the ASYCUDA-based system they
normally work like this:</p>
<ul>
<li><b>Green</b> — low risk: released without physical examination.</li>
<li><b>Yellow</b> — documents are checked before release.</li>
<li><b>Red</b> — the goods are physically examined against the declaration.</li>
<li><b>Blue</b> — released, with the declaration selected for checking after clearance (post-clearance audit).</li>
</ul>
<p>A clean compliance record, consistent documents and a correct HS code all make a green or blue outcome more likely.</p>

<h2>3. Examination and assessment</h2>
<p>If the goods are examined, a customs officer compares them with the declaration: description, quantity, origin markings,
and whether the HS code fits. The officer may question the value (see <a href="/guides/customs-valuation-in-nepal">valuation</a>)
or reclassify the goods. Reclassification to a higher-duty line means paying the difference, and possibly a penalty.</p>

<h2>4. Paying the duty and taxes</h2>
<p>The system calculates customs duty, any excise and fees, and VAT from the assessed value and the HS code (the order is
explained in <a href="/guides/taxes-on-imports-in-nepal">taxes on imports</a>). The amounts are paid — increasingly
electronically through banks — and the payment is recorded against the declaration.</p>

<h2>5. Release</h2>
<p>Once the taxes are paid and any permits are matched, the goods are released from the customs area. Keep the released
declaration: it is the proof that the goods were legally imported and that VAT was paid, which a VAT-registered importer
needs to claim input tax.</p>

<h2>Advance rulings</h2>
<p>For goods whose classification or origin is uncertain, the regulation lets the importer ask the Department of Customs for
an advance ruling before importing. As reported, the application must be made at least 45 days before the import, and the
ruling is valid for two years. It is the way to get certainty on a recurring product before the first shipment.</p>

<h2>Authorised business persons</h2>
<p>The regulation introduces a trusted-trader status. As reported, an importer that has complied with customs law for three
consecutive years, with no outstanding dues or penalties and with sound records, can become an <b>authorised business
person</b> and receive faster clearance in a separate area, with goods released without being held at customs.</p>

<h2>After clearance: audit</h2>
<p>Customs can examine documents, accounts and stock at the importer's premises within four years of clearance. Errors found
then are treated like errors found at the border.</p>

<h2>Penalties</h2>
<p>The Customs Act 2082 raised penalties for revenue evasion. As reported, using counterfeit documents to evade duty can attract
a cash penalty of 200%% of the amount evaded, imprisonment, or both. Honest classification mistakes are handled differently
from deliberate evasion, but either way the duty difference is payable.</p>

<h2>Choosing and working with a customs agent</h2>
<ul>
<li>Use an agent licensed by the Department of Customs and experienced at the customs office your goods will use.</li>
<li>Give them the invoice, packing list, transport document, origin certificate and permits as soon as the goods ship.</li>
<li>Agree the HS code with them before the goods arrive, not at the counter.</li>
<li>Ask for a copy of the declaration and the tax receipt for every shipment.</li>
</ul>
'''),
    sources=['reg', 'reg2', 'act', 'pen', 'doc', 'logc'],
    related=[('/customs-offices', 'Customs offices'), ('/the-border', 'Every customs gate on the border'),
             ('/guides/documents-for-customs-clearance-nepal', 'Documents for clearance')],
))

G.append(dict(
    slug='taxes-on-imports-in-nepal',
    title='Every tax on imports into Nepal, and the order they are charged',
    short='Taxes on imports, in order',
    dek='Customs duty, excise, VAT and the special fees in the %s tariff: which goods carry them, how much, and how they '
        'stack up — with a worked example.' % TARIFF_FY,
    body=fill('''
<p>The duty rate printed next to an HS code is only the first of the taxes on an import. Depending on the product there
may be excise duty, one or more special fees and VAT on top, each calculated on a base that already includes the
taxes before it. That is why the total tax on a 10%% duty line is usually well over 23%%, not 10%% + 13%%. The figures
below are counted from the integrated tariff for %(ty)s (%(tyad)s).</p>

<h2>1. Customs duty</h2>
<p>Charged on the CIF value in rupees, at the rate for the HS code. The general rates in %(ty)s are: 0%% on %(g0)s
lines, 5%% on %(g5)s, 10%% on %(g10)s, 15%% on %(g15)s, 20%% on %(g20)s, 30%% on %(g30)s and 80%% on %(g80)s. Some
%(specific)s lines carry a <b>specific</b> duty — a fixed amount per kilogram, litre or piece — instead of, or as well as, a
percentage.</p>
<p>Goods made in India and other SAARC countries and imported with a SAFTA certificate of origin can use the lower
<b>SAFTA rate</b>, which is lower than the general rate on %(safta)s lines. See <a href="/safta">SAFTA lower duty</a>.</p>

<h2>2. Excise duty</h2>
<p>Excise is charged on certain goods at import as well as on local production — %(ex)s tariff lines in all. The largest
groups are %(ex_top)s. Most rates are percentages; a few are fixed amounts per unit. Alcohol and tobacco are taxed mainly
through fixed amounts per litre or per quantity rather than percentages. A percentage excise is calculated on the CIF value
plus customs duty.</p>

<h2>3. Special fees</h2>
<ul>
<li><b>Agriculture reform fee</b> — on %(ag)s lines of agricultural goods (live animals, fish, dairy produce, vegetables,
fruit, tea and spices, cereals and flour, oilseeds, edible oils, sugar and animal feed), at %(ag_rates)s. It is collected separately from customs duty.</li>
<li><b>Road construction fee</b> — on %(ro)s lines, all of them vehicles in chapter 87, at %(ro_rates)s.</li>
<li><b>Green tax</b> on %(gr)s lines, the <b>clean-infrastructure fee</b> on %(cl)s lines and other line-specific taxes on %(ot)s
lines, as set by the Finance Act.</li>
</ul>

<h2>4. VAT</h2>
<p>VAT is 13%%, charged on the CIF value plus customs duty, excise and the fees. %(vatx)s tariff lines are VAT-exempt —
mainly machinery in chapter 84, vegetables, fish and meat, medicines, fertilisers, seeds, wood and some clothing. A
VAT-registered importer can usually claim the VAT paid at customs as input tax.</p>

<h2>5. Costs that are not taxes</h2>
<p>The customs agent's fee, port and transit charges, container detention, demurrage, inland transport and bank charges for
the LC add to the landed cost but are not customs taxes. The <a href="/calculator">calculator</a> has a field for them.</p>

<h2>Worked example</h2>
<p>A shipment with a CIF value of <b>Rs 1,00,000</b> on a line with 15%% customs duty and 10%% excise duty:</p>
<ol>
<li>Customs duty: 15%% of 1,00,000 = <b>Rs 15,000</b></li>
<li>Excise: 10%% of (1,00,000 + 15,000) = <b>Rs 11,500</b></li>
<li>VAT: 13%% of (1,00,000 + 15,000 + 11,500) = <b>Rs 16,445</b></li>
<li>Total taxes: <b>Rs 42,945</b> — 42.9%% of the CIF value — and a landed cost before local costs of <b>Rs 1,42,945</b>.</li>
</ol>
<p>The same goods with a SAFTA certificate on a line whose SAFTA rate is 10%%: duty Rs 10,000, excise Rs 11,000, VAT Rs 15,730 —
a saving of Rs 6,215 on the same invoice.</p>

<h2>Where to find the rates for your product</h2>
<p>Search the HS code on the <a href="/">home page</a>: the result shows customs duty (general and SAFTA), excise, each fee,
VAT and the total effective rate by origin. The <a href="/calculator">calculator</a> adds them up for your value and
quantity, and each <a href="/import-duty">product page</a> has a worked landed-cost example. Rates change every year with
the Finance Act, so check them again for each new fiscal year (see <a href="/tariff/2083-84-changes">what changed in
2083/84</a>).</p>
'''),
    sources=['tariff', 'mof', 'itatar', 'doc', 'ird'],
    related=[('/guides/custom-duty-in-nepal-how-it-is-calculated', 'How custom duty is calculated, with examples'),
             ('/calculator', 'Landed-cost calculator'), ('/insights/effective-tax-rate-by-product-group', 'Effective tax rate by product group'),
             ('/duty-free', 'Duty-free goods'), ('/safta', 'SAFTA lower duty')],
))

# ---------------------------------------------------------------------------------------------------- duty calculation
# "custom duty in nepal" (Search Console, Dec 2026: 170 impressions at position 18.5; "import duty in nepal" 36 at 18.9).
# Every rate in the worked examples is read from data/tariff.json + data/integrated.json via taxcalc.py, and the build
# stops if the arithmetic stops reproducing the integrated tariff's own total effective rate for an example line.
import taxcalc
from statsfields import IMP_VALUE

_STATS = json.loads((root / 'data/stats.json').read_text(encoding='utf-8'))
_TROW = {r[0]: r for r in ROWS}


def _rs(v):
    s = str(int(round(v)))
    return 'Rs ' + ((re.sub(r'\B(?=(\d{2})+(?!\d))', ',', s[:-3]) + ',' + s[-3:]) if len(s) > 3 else s)


def _pc(v):
    return ('%.2f' % v).rstrip('0').rstrip('.') + '%'


def _cap(t):
    return t[:1].upper() + t[1:]


EXAMPLES = [   # (HS code, plain name, product page)
    ('8517.13.00', 'a smartphone', '/import-duty/mobile'),
    ('8528.72.91', 'a colour TV up to 48 inches (assembled)', '/import-duty/tv'),
    ('7108.13.00', 'gold in semi-manufactured form (non-monetary)', '/import-duty/gold'),
    ('8450.11.00', 'a fully-automatic washing machine (up to 10 kg)', '/import-duty/washing-machine'),
]


def _example(code, name, page, n):
    r = _TROW[code]
    b = taxcalc.breakdown(code, r[5])
    if not taxcalc.agrees(b):
        raise SystemExit('guides_pages: worked example %s no longer matches the integrated tariff total' % code)
    steps = ['<li><b>CIF value:</b> %s</li>' % _rs(b['cif']),
             '<li><b>Customs duty</b> at %s of CIF: <b>%s</b></li>' % ('0% (free)' if not b['rate'] else _pc(b['rate']), _rs(b['duty']))]
    base = 'CIF + duty'
    others = ([('excise duty', b['excise_rate'], b['excise'])] if b['excise'] else []) + b['fees']
    for label, rate, amt in others:
        steps.append('<li><b>%s</b> at %s of (%s): <b>%s</b></li>' % (_cap(label), _pc(rate), base, _rs(amt)))
        base += ' + ' + label.replace(' duty', '')
    if b['vat_rate']:
        steps.append('<li><b>VAT</b> at 13%% of (%s): <b>%s</b></li>' % (base, _rs(b['vat'])))
    else:
        steps.append('<li><b>VAT:</b> none — the integrated tariff lists this line as VAT-exempt</li>')
    steps.append('<li><b>Total taxes: %s</b> (%s of the CIF value) — landed cost before local charges <b>%s</b></li>'
                 % (_rs(b['total_tax']), _pc(b['effective']), _rs(b['landed'])))
    saarc = taxcalc.duty_pct(r[4])
    note = ''
    if saarc is not None and saarc != b['rate']:
        note = ('<p>From India or another SAARC country with a SAFTA certificate of origin the customs duty on this line is %s '
                'instead of %s.</p>' % (_pc(saarc), _pc(b['rate'])))
    trade = ''
    imp = _STATS['imports'].get(code.replace('.', ''))
    if imp:
        try:
            val, rev = float(imp[IMP_VALUE]), float(imp[4])
        except (TypeError, ValueError, IndexError):
            val = rev = 0.0
        # only when the collected share agrees with the computed rate: otherwise exemptions or concessions are at work
        if val > 0 and rev > 0 and abs(100.0 * rev / val - b['effective']) <= 1.0:
            trade = ('<p>A real-world check: in FY %s Nepal imported %s worth of goods under HS %s, and customs collected '
                     '%s on them — %.1f%% of the value, in line with the rate above.</p>'
                     % (_STATS.get('fy', ''), k.money(val), code, k.money(rev), 100.0 * rev / val))
    extra = (' and ' + ', '.join('a %s %s' % (_pc(rt), lb) for lb, rt, _ in others)) if others else ''
    vat_bit = '' if b['vat_rate'] else ', and no VAT'
    html_ = ('<h3>Example %d: %s (HS %s)</h3>'
             '<p>%s has a general customs duty of %s in the %s tariff%s%s.</p><ol>%s</ol>%s%s'
             '<p><a href="%s">Every HS line and rate for this product &rarr;</a></p>'
             % (n, esc(_cap(name)), code, esc(_cap(name)), 'nil' if not b['rate'] else _pc(b['rate']), TARIFF_FY,
                extra, vat_bit, ''.join(steps), note, trade, page))
    return html_, b


_ex = [_example(c, nm, pg, i + 1) for i, (c, nm, pg) in enumerate(EXAMPLES)]
_mob, _tv, _gold, _wm = [b for _, b in _ex]
DUTY_FAQ = [
    ('How is custom duty calculated in Nepal?',
     'Customs duty is a percentage of the CIF value (cost, insurance and freight to the Nepal border) converted into rupees. '
     'Excise duty, where it applies, is charged on the CIF value plus customs duty; special fees such as the green tax are '
     'charged on the running total; and 13% VAT is charged last, on the CIF value plus all of those taxes.'),
    ('Is VAT in Nepal charged on the CIF value or on CIF plus duty?',
     'On CIF plus duty. VAT at 13%% is calculated on the CIF value plus customs duty, excise and any special fees, so it is '
     'more than 13%% of the invoice. %s of the %s tariff lines are VAT-exempt.' % (F['vatx'], F['lines'])),
    ('What is the total tax on a mobile phone imported into Nepal?',
     'Smartphones (HS 8517.13.00) have nil customs duty in the %s tariff, but the integrated tariff adds a %s green tax and '
     '13%% VAT, so the total is %s of the CIF value: %s on a %s shipment.'
     % (TARIFF_FY, _pc(_mob['fees'][0][1]), _pc(_mob['effective']), _rs(_mob['total_tax']), _rs(_mob['cif']))),
    ('What is the custom duty on gold in Nepal?',
     'Non-monetary gold in semi-manufactured form (HS 7108.13.00) carries %s customs duty in the %s tariff, and the '
     'integrated tariff lists it as VAT-exempt, so the tax is %s of the CIF value.' % (_pc(_gold['rate']), TARIFF_FY, _pc(_gold['effective']))),
    ('Is there a calculator for Nepal import duty?',
     'Yes. The free landed-cost calculator on customsnepal.com loads the duty, excise, fees and VAT for any HS code and '
     'works out the rupee amounts for your invoice value, freight, insurance and exchange rate.'),
]

G.append(dict(
    slug='custom-duty-in-nepal-how-it-is-calculated',
    title='Custom duty in Nepal: how it is calculated',
    seo_title='Custom Duty in Nepal: How It Is Calculated (with Examples)',
    short='How custom duty is calculated',
    seo_desc='How custom duty in Nepal is calculated: CIF value, duty, excise, green tax and 13% VAT, with 2083/84 '
             'examples for mobile, TV, gold and washing machine.',
    reviewed=('19 December 2026', '2026-12-19'),
    dek='The formula customs uses for every import into Nepal — CIF value, customs duty, excise, fees and 13% VAT — '
        'with worked examples for a mobile phone, a TV, gold and a washing machine.',
    body=fill("""
<p>Custom duty in Nepal — <span lang="ne">भन्सार महसुल</span>, often searched as <i>bhansar dar</i> — is only the first
line of the tax bill on an import. The amount you pay at the border is built up in a fixed order, each tax on a base
that already includes the ones before it. This guide sets out that order, then works through real lines of the
%(ty)s (%(tyad)s) tariff so you can check a quote or a clearing agent's estimate yourself.</p>

<h2>The formula, step by step</h2>
<ol>
<li><b>CIF value in rupees.</b> Start from the value of the goods delivered to the Nepal border: cost + insurance +
freight (CIF). On FOB or EXW terms, add the freight and insurance you pay separately. Convert the foreign-currency value to
rupees at the exchange rate customs applies on the day of the declaration. See
<a href="/guides/customs-valuation-in-nepal">customs valuation</a>.</li>
<li><b>Customs duty = duty rate × CIF.</b> The rate is the one printed for the 8-digit HS code: %(g0)s lines are free,
and the rest pay 5%%, 10%%, 15%%, 20%%, 30%% or 80%%. Goods of SAARC origin with a SAFTA certificate can use the lower
SAARC rate where there is one. %(specific)s lines charge a fixed amount per unit instead of, or as well as, a percentage.</li>
<li><b>Excise duty = excise rate × (CIF + customs duty)</b>, on the %(ex)s lines that carry it.</li>
<li><b>Special fees</b> — the green tax (%(gr)s lines), the road construction fee (%(ro)s lines), the clean-infrastructure
fee and others — are charged on the running total. The agriculture reform fee is collected separately.</li>
<li><b>VAT = 13%% × (CIF + customs duty + excise + fees).</b> %(vatx)s lines are VAT-exempt. A VAT-registered importer
can usually claim this VAT back as input tax.</li>
<li><b>Landed cost</b> = CIF + all of the above + your own costs (clearing agent, port and transit charges, inland
transport), which are not customs taxes.</li>
</ol>
<div class="box"><p><b>The short version:</b> total tax = duty + excise + fees + 13%% VAT on (CIF + duty + excise + fees).
On a line with 10%% duty and nothing else, that is 10%% + 13%% × 110%% = 24.3%% of CIF, not 23%%.</p></div>

<h2>Worked examples with %(ty)s rates</h2>
<p>Each example uses a CIF value of Rs 1,00,000 and the general (non-SAARC) rate. Customs duty comes from the Customs
Tariff %(tyad)s; excise, fees and VAT from the integrated tariff. The totals match the integrated tariff's own
"total effective rate" for each line.</p>
""") + ''.join(h for h, _ in _ex) + """
<h2>Why the duty rate alone does not tell you the cost</h2>
<p>Compare the examples: smartphones pay nil duty but still carry %(mob)s in tax because of the green tax and VAT, while gold
pays %(gold)s duty and nothing more because it is VAT-exempt. The excise, fees and VAT status of the exact 8-digit line all
count. The same product can also sit on several lines with different totals: an assembled colour TV up to 48 inches pays
%(tv)s in all, and the rate changes for larger screens and for unassembled sets.</p>

<h2>Do it for your own product</h2>
<ol>
<li>Find the 8-digit HS code: search the product on the <a href="/">home page</a> or read
<a href="/guides/how-to-find-the-right-hs-code">how to find the right HS code</a>.</li>
<li>Open the <a href="/calculator">landed-cost calculator</a>, pick the code, and enter the invoice value, currency, exchange
rate, freight and insurance. It loads the duty, excise, fees and VAT for that line and shows every step in rupees.</li>
<li>For common goods the <a href="/import-duty">import duty by product</a> pages already show the worked figures — for example
<a href="/import-duty/mobile">mobile</a>, <a href="/import-duty/tv">TV</a>, <a href="/import-duty/gold">gold</a>,
<a href="/import-duty/laptop">laptop</a> and <a href="/import-duty/motorcycle">motorcycle</a>.</li>
<li>Check the rate for the year you import in. This guide uses the %(ty)s tariff: see
<a href="/tariff/2083-84-changes">what changed in 2083/84</a> and the <a href="/tariff">full tariff</a>.</li>
</ol>
""" % dict(mob=_pc(_mob['effective']), gold=_pc(_gold['rate']), tv=_pc(_tv['effective']), ty=TARIFF_FY),
    faq=DUTY_FAQ,
    sources=['tariff', 'mof', 'act', 'itatar', 'ird'],
    related=[('/calculator', 'Landed-cost calculator'), ('/guides/taxes-on-imports-in-nepal', 'Every tax on imports, in order'),
             ('/import-duty', 'Import duty by product'), ('/safta', 'SAFTA lower duty'), ('/duty-free', 'Duty-free goods')],
))

# ---------------------------------------------------------------------------------------------------- render
CSS = ('<style>.gd h2{font-size:1.15rem;letter-spacing:-.01em;margin:1.7em 0 .45em;padding-bottom:.3em;border-bottom:1px solid var(--border)}'
       '.gd p,.gd li{line-height:1.65;max-width:70ch}.gd ul,.gd ol{padding-left:1.3em}.gd li{margin:.3em 0}'
       '.gd .by{color:var(--muted);font-size:.85rem;margin:.2em 0 1.4em}'
       '.gd .box{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:12px 16px;margin:1.2em 0}'
       '.gd .box p{margin:.3em 0}.gd .src li{font-size:.88rem}.gd .toc{font-size:.92rem}'
       '.gcards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;margin:1em 0 1.6em}'
       '.gcard{display:block;background:var(--card);border:1px solid var(--border);border-radius:14px;padding:14px 16px;'
       'text-decoration:none;color:inherit}.gcard:hover{border-color:var(--accent)}.gcard b{display:block;margin-bottom:4px}'
       '.gcard span{color:var(--fg2);font-size:.9rem;line-height:1.5}.gcard i{display:block;font-style:normal;color:var(--accent);font-weight:600;font-size:.82rem;margin-bottom:6px}</style>')
FOOT = ('<b>About these guides:</b> written by the %s at %s from the laws, notices and official data they cite. Reviewed %s. '
        'They explain the rules in general; they are not legal advice or an official ruling.' % (AUTHOR, PUBLISHER, REVIEWED))


def guide_page(g, i):
    path = '/guides/' + g['slug']
    bc = [('Home', '/'), ('Guides', '/guides'), (g['short'], '')]
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": g['title'], "description": g['dek'],
          "datePublished": g.get('reviewed', (0, REVIEWED_ISO))[1], "dateModified": g.get('reviewed', (0, REVIEWED_ISO))[1], "inLanguage": "en",
          "mainEntityOfPage": SITE + path,
          "author": {"@type": "Organization", "name": "Customs Nepal", "url": SITE + "/about"},
          "publisher": {"@type": "Organization", "name": "Customs Nepal", "url": SITE + "/",
                        "logo": {"@type": "ImageObject", "url": SITE + "/icon-512.png"}}}
    lds = [ld]
    faq_html = ''
    if g.get('faq'):
        lds.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in g['faq']]})
        faq_html = '<h2>Frequently asked questions</h2>' + ''.join('<h3>%s</h3><p>%s</p>' % (esc(q), esc(a)) for q, a in g['faq'])
    head = k.page_head(g.get('seo_title') or (g['title'] + ' | Customs Nepal'), g.get('seo_desc') or g['dek'], path, bc, extra_ld=lds)
    srcs = ''.join('<li><a href="%s" target="_blank" rel="noopener noreferrer">%s</a></li>' % (SRC[s][1], esc(SRC[s][0])) for s in g['sources'])
    rel = ''.join('<li><a href="%s">%s</a></li>' % (h, esc(l)) for h, l in g['related'])
    others = ''.join('<li><a href="/guides/%s">%s</a></li>' % (o['slug'], esc(o['title'])) for o in G if o is not g)
    out = [head.replace('</head>', CSS + '</head>', 1), k.crumb_html(bc), '<article class="gd">',
           '<h1>%s</h1>' % esc(g['title']), '<p class="lede">%s</p>' % esc(g['dek']),
           '<p class="by">By the %s · Reviewed %s · Guide %d of %d</p>' % (AUTHOR, g.get('reviewed', (REVIEWED,))[0], i + 1, len(G)),
           g['body'], faq_html,
           '<h2>Sources</h2><ul class="src">%s</ul>' % srcs,
           '<h2>Related on Customs Nepal</h2><ul>%s</ul>' % rel,
           '<h2>More guides</h2><ul>%s</ul>' % others,
           '<p class="fineprint">This guide explains the rules in general terms. It is not legal advice or an official ruling; the '
           'customs office decides classification, value and taxes when goods are declared. Spotted something out of date? '
           '<a href="/contact">Tell us</a>.</p>',
           '</article>', k.foot(FOOT)]
    (pub / 'guides' / (g['slug'] + '.html')).write_text(''.join(out), encoding='utf-8')
    return path


paths = [guide_page(g, i) for i, g in enumerate(G)]

# hub
bc = [('Home', '/'), ('Guides', '')]
hub_desc = ('Plain-language guides to importing into Nepal: the steps, documents, HS classification, customs valuation, '
            'clearance and every tax at the border, with sources.')
ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Guides to importing into Nepal", "url": SITE + "/guides",
      "hasPart": [{"@type": "Article", "headline": g['title'], "url": SITE + '/guides/' + g['slug']} for g in G]}
head = k.page_head('Guides to Importing into Nepal — Steps, Documents, Duty | Customs Nepal', hub_desc, '/guides', bc, extra_ld=[ld])
cards = ''.join('<a class="gcard" href="/guides/%s"><i>Guide %d</i><b>%s</b><span>%s</span></a>'
                % (g['slug'], i + 1, esc(g['title']), esc(g['dek'])) for i, g in enumerate(G))
hub = [head.replace('</head>', CSS + '</head>', 1), k.crumb_html(bc), '<article class="gd">',
       '<h1>Guides to importing into Nepal</h1>',
       '<p class="lede">The rest of this site answers “what is the duty on this product?”. These guides answer the questions '
       'around it: what to do first, which papers you need, how customs decides the code and the value, what happens at the '
       'customs office and how the taxes add up. Read them in order for a first import, or jump to the one you need.</p>',
       '<p class="by">By the %s · Reviewed %s</p>' % (AUTHOR, REVIEWED),
       '<div class="gcards">%s</div>' % cards,
       '<h2>Also useful</h2><ul>'
       '<li><a href="/import-rules">Import permits by HS code</a> — which authority to ask before importing.</li>'
       '<li><a href="/safta">SAFTA lower duty</a> — the certificate of origin for goods from India and SAARC.</li>'
       '<li><a href="/shipping">Shipping routes to Nepal</a> — ports, dry ports and transit.</li>'
       '<li><a href="/export">Export guides</a> — product-by-product guides for exporters.</li>'
       '<li><a href="/faq">Frequently asked questions</a>.</li></ul>',
       '</article>', k.foot(FOOT)]
(pub / 'guides.html').write_text(''.join(hub), encoding='utf-8')
print('guides_pages: /guides + %d guides; +%d sitemap URLs' % (len(paths), k.add_to_sitemap(['/guides'] + paths)))
