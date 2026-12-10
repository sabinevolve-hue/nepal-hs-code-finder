#!/usr/bin/env python3
"""Inline duty calculator for the static product pages (/import-duty/<product> and /import-duty/<name>-<code>).

Why: visitors who land on the home page nearly all use the calculator; visitors who land on a product page mostly
read the Rs 1,00,000 example and leave. This puts the same sum on the page for their own value.

The arithmetic is exactly the worked example's: duty = CIF value x rate; VAT = 13% of (value + duty); landed = value
+ duty + VAT. It is offered only where that sum is the whole story:
  * the general rate is a plain percentage (no specific or compound duty), and
  * the chapter carries no excise or other charge that tariff.json does not hold (NO_CALC below).
Elsewhere the page keeps its note and its link to the full calculator. Never show a figure the data cannot support.

    import minicalc
    html = minicalc.block(code_ch2, gen_rate, saarc_rate)   # '' when the calculator must not be shown
    minicalc.ensure_css(pub / 'seo.css')                    # once per generator run

The first time a visitor changes a value the page sends GA4 `duty_calculate` with source=inline, once per page view
(the same event the full calculator sends, so "calculations" stay one number; split them by the source parameter).
"""
import re

# chapters with excise or other charges that are not in tariff.json: alcohol, tobacco, petroleum, vehicles
NO_CALC = {'22', '24', '27', '87'}
DEFAULT = 100000
VAT = 0.13


def _num(r):
    return ('%.4f' % r).rstrip('0').rstrip('.')


def allowed(ch2, gen):
    return gen is not None and str(ch2).zfill(2) not in NO_CALC and 0 <= gen <= 100


SCRIPT = (
    "<script>(function(){var f=document.getElementById('mc');if(!f)return;"
    "var v=document.getElementById('mc-v'),o=document.getElementById('mc-o'),out=document.getElementById('mc-out'),sent=false;"
    "function inr(n){n=Math.round(n);var s=String(Math.abs(n)),l=s.slice(-3),r=s.slice(0,-3);"
    "if(r)l=','+l;r=r.replace(/\\B(?=(\\d{2})+(?!\\d))/g,',');return 'Rs '+(n<0?'-':'')+r+l;}"
    "function run(user){var val=parseFloat(String(v.value).replace(/[^0-9.]/g,''))||0;"
    "var rate=parseFloat(o&&o.value==='s'?f.getAttribute('data-saarc'):f.getAttribute('data-gen'))||0;"
    "if(val<=0){out.innerHTML='<p class=\"mc-empty\">Enter the value of your goods in rupees.</p>';return;}"
    "var d=val*rate/100,t=(val+d)*0.13,L=val+d+t;"
    "out.innerHTML='<div class=\"mc-row\"><span>Customs duty ('+rate+'%)</span><b>'+inr(d)+'</b></div>'"
    "+'<div class=\"mc-row\"><span>VAT (13% of value + duty)</span><b>'+inr(t)+'</b></div>'"
    "+'<div class=\"mc-row mc-tot\"><span>Landed cost</span><b>'+inr(L)+'</b></div>';"
    "if(user&&!sent){sent=true;try{if(window.gtag)gtag('event','duty_calculate',{source:'inline'});}catch(e){}}}"
    "v.addEventListener('input',function(){run(true)});if(o)o.addEventListener('change',function(){run(true)});"
    "f.addEventListener('submit',function(e){e.preventDefault();run(true)});run(false);})();</script>"
)


def block(ch2, gen, saarc=None):
    """The calculator's HTML (form, result area and its script), or '' where it must not be shown."""
    if not allowed(ch2, gen):
        return ''
    has_saarc = saarc is not None and 0 <= saarc < gen
    origin = ''
    if has_saarc:
        origin = ('<label class="mc-f"><span>Coming from</span><select id="mc-o">'
                  '<option value="g">Any country (general rate %s%%)</option>'
                  '<option value="s">India or SAARC with SAFTA certificate (%s%%)</option></select></label>'
                  % (_num(gen), _num(saarc)))
    return ('<form class="mc" id="mc" data-gen="%s"%s novalidate>'
            '<h2 class="sec">Work out your own duty</h2>'
            '<div class="mc-in"><label class="mc-f"><span>Value of your goods (CIF, in Rs)</span>'
            '<input id="mc-v" type="text" inputmode="decimal" autocomplete="off" value="%d" aria-describedby="mc-h"></label>%s</div>'
            '<div class="mc-out" id="mc-out" aria-live="polite"></div>'
            '<p class="mc-h" id="mc-h">CIF = price of the goods + freight + insurance to the Nepal border. '
            'Bank, clearing agent and transport costs are extra. '
            '<a href="/calculator">Full calculator with freight, currency and fees →</a></p>'
            '</form>%s'
            % (_num(gen), (' data-saarc="%s"' % _num(saarc)) if has_saarc else '', DEFAULT, origin, SCRIPT))


CSS = """
.mc{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:4px 16px 12px;margin:1.1em 0 1.4em}
.mc .sec{margin-top:.7em}
.mc-in{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-bottom:12px}
.mc-f{display:flex;flex-direction:column;gap:5px;font-size:.85rem;color:var(--fg2)}
.mc-f input,.mc-f select{font:inherit;font-size:1rem;min-height:44px;padding:8px 11px;border:1px solid var(--border);border-radius:10px;background:var(--bg);color:var(--fg);width:100%;box-sizing:border-box}
.mc-f input:focus-visible,.mc-f select:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.mc-row{display:flex;justify-content:space-between;gap:12px;align-items:baseline;padding:8px 0;border-top:1px solid var(--border);font-size:.95rem}
.mc-row b{font-variant-numeric:tabular-nums;white-space:nowrap}
.mc-tot{font-weight:600}.mc-tot b{font-size:1.25rem;color:var(--accent)}
.mc-empty,.mc-h{font-size:.82rem;color:var(--muted);margin:.6em 0 0}
"""


def ensure_css(css_path):
    cur = css_path.read_text(encoding='utf-8') if css_path.exists() else ''
    if '.mc{' not in cur:
        css_path.write_text(cur.rstrip('\n') + '\n' + CSS.strip() + '\n', encoding='utf-8')


def expected(val, rate):
    """Reference sum, for tests: (duty, vat, landed)."""
    d = val * rate / 100.0
    t = (val + d) * VAT
    return d, t, val + d + t
