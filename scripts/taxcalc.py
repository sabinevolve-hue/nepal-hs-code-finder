"""Import-tax arithmetic shared by the static generators (alias pages, duty guide).

Same order and bases as the app calculator (src.html calc()) and the integrated tariff's own "total effective rate":
  customs duty   = rate x CIF
  excise         = rate x (CIF + duty)
  each fee       = rate x (CIF + duty + excise + earlier fees)   (road, luxury, green, clean-infrastructure, internal, other)
  VAT            = 13% (or the line's own VAT rate; 0 = exempt) x (CIF + duty + excise + fees)
The agriculture-reform fee and health-risk tax are collected separately and are not in the total.
Rates come from data/tariff.json (customs duty) and data/integrated.json (excise, fees, VAT, official totals).
"""
import json, pathlib

root = pathlib.Path(__file__).resolve().parents[1]
INT = json.loads((root / 'data/integrated.json').read_text(encoding='utf-8'))
FEE_ORDER = [('ro', 'road construction fee'), ('lu', 'luxury fee'), ('gr', 'green tax'),
             ('cl', 'clean-infrastructure fee'), ('in', 'internal production fee'), ('ot', 'other tax')]
SEPARATE = [('ag', 'agriculture reform fee'), ('he', 'health-risk tax')]


def duty_pct(v):
    s = str(v if v is not None else '').strip().lower()
    if s in ('free', 'nil', 'exempt', '0'):
        return 0.0
    try:
        return float(s)
    except ValueError:
        return None


def breakdown(code, general, cif=100000.0):
    """-> dict with each tax in rupees for a CIF value, or None if the duty is not a plain percentage or the line
    carries a specific (per-unit) duty. 'official' is the integrated tariff's total effective rate (other countries)."""
    rate = duty_pct(general)
    rec = INT.get(code, {})
    if rate is None or rec.get('sp'):
        return None
    e = rec.get('e') or {}
    duty = cif * rate / 100.0
    excise = (cif + duty) * e['ex'] / 100.0 if e.get('ex') is not None else 0.0
    base = cif + duty + excise
    fees = []
    for k, label in FEE_ORDER:
        if e.get(k) is not None:
            amt = base * e[k] / 100.0
            fees.append((label, e[k], amt))
            base += amt
    vat_rate = rec.get('v', 13) if rec.get('v') is not None else 13
    vat = base * vat_rate / 100.0
    total_tax = duty + excise + sum(f[2] for f in fees) + vat
    t = rec.get('t') or []
    return dict(cif=cif, rate=rate, duty=duty, excise_rate=e.get('ex'), excise=excise, fees=fees, vat_rate=vat_rate,
                vat=vat, total_tax=total_tax, landed=cif + total_tax, effective=100.0 * total_tax / cif,
                official=(t[3] if len(t) > 3 else None),
                separate=[(label, e[k]) for k, label in SEPARATE if e.get(k) is not None])


def agrees(b, tol=0.02):
    """True when our arithmetic reproduces the integrated tariff's printed total (or it prints none)."""
    return b is not None and (b['official'] is None or abs(b['effective'] - b['official']) <= tol)
