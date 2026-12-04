"""Repair product names that arrive damaged in the Department of Customs trade workbooks.

The FTS workbooks carry short product names with two kinds of damage:
  1. a letter lost where the source wrapped a line ("direct reduct on" for "reduction", "st inless", "co ton"),
     or a stray space inside a word ("appara tus");
  2. plain misspellings ("Liquidified Petrolium Gas", "Feul Oil", "kintted").
This module fixes both for DISPLAY only. Page addresses keep using the original text (see statsfields.Name), so
no URL changes.

How: a vocabulary is built from the official tariff's own wording (data/tariff.json). A two-token gap is joined
only when the joined word (with one inserted letter, or none) is in that vocabulary and at least one of the two
fragments is not itself a word. Misspellings come from the reviewed list in FIXES. Nothing is guessed beyond that.
"""
import json, pathlib, re

root = pathlib.Path(__file__).resolve().parents[1]
_T = json.loads((root / 'data' / 'tariff.json').read_text(encoding='utf-8'))
_text = ' '.join([r[1] for r in _T['rows']] + list(_T.get('strs', [])) + [h[0] for h in _T.get('heads', {}).values()]
                 + [c.get('t', '') for c in _T.get('chapters', {}).values()])
VOCAB = {}
for w in re.findall(r"[A-Za-z]{2,}", _text):
    VOCAB[w.lower()] = VOCAB.get(w.lower(), 0) + 1
# everyday words the tariff also uses, so short real words are never treated as fragments
SMALL = set('a an and are as at be by for from in is it of on or the to with not no nor than that this up use used per its into over under other others etc incl excl nes new old raw dry wet big tea oil gas car van bus air sea'.split())

# reviewed misspellings in the source (whole words, case-insensitive) -> correction
FIXES = {
    'liquidified': 'liquefied', 'petrolium': 'petroleum', 'feul': 'fuel', 'kintted': 'knitted', 'preparetions': 'preparations',
    'chasis': 'chassis', 'acumulators': 'accumulators', 'doss': 'doses', 'colis': 'coils', 'trycycle': 'tricycle',
    'alcohalic': 'alcoholic', 'exceedubg': 'exceeding', 'exced': 'exceeding', 'enginee': 'engine', 'wal': 'wall',
    'soyabean': 'soya bean', 'excel': 'excl', 'sugarm': 'sugar', 'mustards': 'mustard',
    # reviewed Dec 2026 (AdSense "low value content" pass): misspellings and run-together words in the FTS names
    'cotto': 'cotton', 'cottion': 'cotton', 'crosheted': 'crocheted', 'crochete': 'crocheted', 'croche': 'crocheted',
    'croch': 'crocheted', 'croacheted': 'crocheted', 'widt': 'width', 'cirtus': 'citrus', 'wheather': 'whether',
    'polymides': 'polyamides', 'strengthby': 'strength by', 'circumfer': 'circumference', 'charcol': 'charcoal',
    'lenthwise': 'lengthwise', 'lenth': 'length', 'singl': 'single', 'brazers': 'blazers', 'footware': 'footwear',
    'grai': 'grain', 'crosssection': 'cross-section', 'electically': 'electrically', 'contanied': 'contained',
    'ambulace': 'ambulance', 'vegitables': 'vegetables', 'autic': 'acetic', 'homoenized': 'homogenised',
    'vermoutn': 'vermouth', 'cigrettee': 'cigarettes', 'celling': 'ceiling', 'chlorid': 'chloride',
    'polymethul': 'polymethyl', 'celluler': 'cellular', 'pipeswithout': 'pipes without', 'paperin': 'paper in',
    'weig': 'weight', 'othe': 'other', 'inclfurther': 'incl further', 'exclelectro': 'excl electro',
    'ciruclar': 'circular', 'pipesa': 'pipes', 'stee': 'steel', 'coppe': 'copper', 'therefo': 'therefor',
    'harddisk': 'hard disk', 'diagnal': 'diagonal', 'hybride': 'hybrid', 'aparatus': 'apparatus', 'measuing': 'measuring',
    'vaccum': 'vacuum', 'forzen': 'frozen', 'onorhynchus': 'Oncorhynchus', 'clariaspp': 'Clarias spp',
    'tenopharyngodon': 'Ctenopharyngodon', 'molluses': 'molluscs', 'moliuscs': 'molluscs', 'capiscum': 'capsicum',
    'spilt': 'split', 'pistachois': 'pistachios', 'macadamianuts': 'macadamia nuts', 'tangarine': 'tangerine',
    'execeeding': 'exceeding', 'fruiits': 'fruits', 'immidiate': 'immediate', 'cunnamomum': 'Cinnamomum',
    'nutmag': 'nutmeg', 'groud': 'ground', 'nither': 'neither', 'powderof': 'powder of', 'prenne': 'perenne',
    'raddish': 'radish', 'oeoresesins': 'oleoresins', 'cetechu': 'catechu', 'wraper': 'wrapper', 'chemially': 'chemically',
    'glycerollyes': 'glycerol lyes', 'caramal': 'caramel', 'vineagar': 'vinegar', 'vineger': 'vinegar',
    'preseved': 'preserved', 'cashewnut': 'cashew nut', 'pinapple': 'pineapple', 'assences': 'essences',
    'proteinvsubstences': 'protein substances', 'mashsla': 'masala', 'byalcohol': 'by alcohol', 'bgasse': 'bagasse',
    'calcarcous': 'calcareous', 'sylnite': 'syenite', 'constru': 'construction', 'constructio': 'construction',
    'sinitered': 'sintered', 'unexpatded': 'unexpanded', 'ferrginous': 'ferruginous', 'manufcture': 'manufacture',
    'meneral': 'mineral', 'asphat': 'asphalt', 'chemicly': 'chemically', 'oragne': 'orange', 'fluoring': 'fluorine',
    'chloratesof': 'chlorates of', 'cobaltetc': 'cobalt etc', 'bordes': 'borides', 'exclcarbides': 'excl carbides',
    'compund': 'compound', 'ethylesters': 'ethyl esters', 'expt': 'except', 'acylic': 'acyclic', 'theirsalts': 'their salts',
    'derivativ': 'derivatives', 'oxalicacid': 'oxalic acid', 'methoxybenzaldehde': 'methoxybenzaldehyde',
    'exclwatermelons': 'excl watermelons', 'xclthose': 'excl those', 'titaniumdioxide': 'titanium dioxide', 'absorbant': 'absorbent', 'itres': 'litres',
}
PHRASES = [(re.compile(r'^Others Paddy$', re.I), 'Paddy (other)'), (re.compile(r'\bspilt-system\b', re.I), 'split-system'),
           (re.compile(r'\bnon-allo\b', re.I), 'non-alloy'), (re.compile(r'\b360o\b'), '360°'), (re.compile(r'\s+\.$'), ''),
           (re.compile(r'\(\s+'), '('), (re.compile(r'\s+\)'), ')'), (re.compile(r'\s+,'), ','), (re.compile(r',(?=[A-Za-z])'), ', '),
           # letters split by stray spaces in the source (reviewed Dec 2026)
           (re.compile(r'\bphos ?p ?orus\b', re.I), 'phosphorus'), (re.compile(r'\br ?evo ?ving\b', re.I), 'revolving'),
           (re.compile(r'\bovera l\b', re.I), 'overall'), (re.compile(r'\bsa nit ry\b', re.I), 'sanitary'),
           (re.compile(r'\bsuture s\b', re.I), 'sutures'), (re.compile(r'\btra v lling\b', re.I), 'travelling'),
           (re.compile(r'\bs orts\b', re.I), 'shorts'), (re.compile(r'\bwoo or\b', re.I), 'wool or'),
           (re.compile(r'\bei c ric\b', re.I), 'electric'), (re.compile(r'\ban d\b', re.I), 'and'),
           (re.compile(r'\biro n\b', re.I), 'iron'), (re.compile(r'\bagricul ?tur ?l\b', re.I), 'agricultural'),
           (re.compile(r'\bma chi ery\b', re.I), 'machinery'), (re.compile(r'\bcros s twill\b', re.I), 'cross twill'),
           (re.compile(r'\btwil l\b', re.I), 'twill'), (re.compile(r'\btwi l\b', re.I), 'twill'),
           (re.compile(r'\bextern a\b', re.I), 'external'), (re.compile(r'\bkalee tc\b', re.I), 'kale etc'),
           (re.compile(r'\bpolyesters aple\b', re.I), 'polyester staple'), (re.compile(r'\bof th genus\b', re.I), 'of the genus'),
           (re.compile(r'\bno electrically insulated\b', re.I), 'not electrically insulated'),
           (re.compile(r'\bother primer\b', re.I), 'other primary'), (re.compile(r'\bNON_EDABLE\b'), 'non-edible'),
           (re.compile(r'\bconcretes ann absolutes\b', re.I), 'concretes and absolutes'), (re.compile(r'\bgor road\b', re.I), 'for road'),
           (re.compile(r'\breinforced o otherwise\b', re.I), 'reinforced or otherwise'), (re.compile(r'\b(capes, cloaks, etc,) f\b', re.I), r'\1 of'),
           (re.compile(r'\bvalances o\b', re.I), 'valances of'), (re.compile(r'\bagglomerated f\b', re.I), 'agglomerated of'),
           (re.compile(r'\bpoly\. vin\. chlorid(e)?\b', re.I), 'polyvinyl chloride')]

# Abbreviations of the trade-statistics names, spelled out for readers (display only, applied last).
ABBR = [(re.compile(r"\bcont'g\b", re.I), 'containing'), (re.compile(r"\bprep's\b", re.I), 'preparations'),
        (re.compile(r"\bprod's\b", re.I), 'products'), (re.compile(r"\bsubst's\b", re.I), 'substances'),
        (re.compile(r"\balc sol's\b", re.I), 'alcoholic solutions'), (re.compile(r"\bsol's\b", re.I), 'solutions'),
        (re.compile(r"\btransm'n\b", re.I), 'transmission'), (re.compile(r'\bhdgs\b', re.I), 'headings'),
        (re.compile(r'\bhdg\b', re.I), 'heading'), (re.compile(r'\bnprs\b', re.I), 'not put up for retail sale'),
        (re.compile(r'\b(?:excl|xcl|exl)\b\.?', re.I), 'excluding'), (re.compile(r'\bincl\b\.?', re.I), 'including'),
        (re.compile(r'\bnes\b', re.I), 'n.e.s.'), (re.compile(r'=<'), '≤'), (re.compile(r'<='), '≤'), (re.compile(r'>='), '≥'),
        # "=<05%" in the source is 0.5%, ">015mm" is 0.15 mm: a leading zero after a comparison lost its decimal point
        (re.compile(r'([≤≥<>]\s*)0(\d+)(?=\s*(?:%|mm|cm|kg|g\b))'), r'\g<1>0.\2')]
LETTERS = 'abcdefghijklmnopqrstuvwxyz'


def _is_word(w):
    w = w.lower()
    return w in SMALL or VOCAB.get(w, 0) >= 2


def _join(a, b):
    """Return the repaired word for fragments a b, or None."""
    al, bl = a.lower(), b.lower()
    if _is_word(al) and _is_word(bl):
        return None
    cands = []
    if VOCAB.get(al + bl, 0) >= 2:
        cands.append((VOCAB[al + bl], a + b))
    for ch in LETTERS:
        w = al + ch + bl
        if VOCAB.get(w, 0) >= 2:
            cands.append((VOCAB[w], a + ch + b))
    if not cands:
        return None
    cands.sort(reverse=True)
    if len(cands) > 1 and cands[0][0] < 3 * cands[1][0]:
        return None                      # ambiguous: leave the source text alone
    return cands[0][1]


_TOK = re.compile(r"[A-Za-z]+| +|[^A-Za-z ]+")


def _best(cands):
    if not cands:
        return None
    cands.sort(reverse=True)
    if len(cands) > 1 and cands[0][0] < 3 * cands[1][0]:
        return None                      # ambiguous: leave the source text alone
    return cands[0][1]


def _gap(a, b):
    """A double space in the source marks a lost letter. Returns the repaired text for 'a  b', or None."""
    al, bl = a.lower(), b.lower()
    j = _best([(VOCAB[al + ch + bl], a + ch + b) for ch in LETTERS if VOCAB.get(al + ch + bl, 0) >= 2])
    if j and not (_is_word(al) and _is_word(bl) and len(al) > 3 and len(bl) > 3):
        return j
    if not _is_word(bl) and len(bl) >= 3:          # letter lost at the start of the second word
        k = _best([(VOCAB[ch + bl], ch + b) for ch in LETTERS if VOCAB.get(ch + bl, 0) >= 2])
        if k:
            return a + ' ' + k
    if not _is_word(al) and len(al) >= 3:          # letter lost at the end of the first word
        k = _best([(VOCAB[al + ch], a + ch) for ch in LETTERS if VOCAB.get(al + ch, 0) >= 2])
        if k:
            return k + ' ' + b
    return None


def fix(name):
    """name: the RAW source text (spacing intact)."""
    toks = _TOK.findall(str(name).strip())
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        if t.isalpha() and i + 2 < len(toks) and toks[i + 2].isalpha() and toks[i + 1].isspace():
            a, b, sp = t, toks[i + 2], toks[i + 1]
            j = None
            if len(sp) >= 2:
                j = _gap(a, b)
            elif (not _is_word(a) or not _is_word(b)) and len(a) + len(b) >= 6:
                j = _join(a, b)          # single stray space inside a word ("appara tus")
            if j:
                # keep going from the repaired text so a following fix can still apply
                toks[i:i + 3] = _TOK.findall(j)
                out.append(toks[i]); i += 1
                continue
        # a gap right after punctuation: the lost letter belongs to the start of the next word ("machines,  elf-contained")
        if t.isspace() and len(t) >= 2 and i + 1 < len(toks) and toks[i + 1].isalpha() and out and not out[-1].isalpha():
            b = toks[i + 1]
            if not _is_word(b) and len(b) >= 3:
                k = _best([(VOCAB[ch + b.lower()], ch + b) for ch in LETTERS if VOCAB.get(ch + b.lower(), 0) >= 2])
                if k:
                    out.append(' '); out.append(k); i += 2; continue
        if t.isalpha() and t.lower() in FIXES:
            rep = FIXES[t.lower()]
            t = (rep[0].upper() + rep[1:]) if t[0].isupper() else rep
        out.append(t); i += 1
    s = ''.join(out)
    s = re.sub(r'\s+', ' ', s)
    for rx, rep in PHRASES:
        s = rx.sub(rep, s)
    for rx, rep in ABBR:
        s = rx.sub(rep, s)
    s = re.sub(r'\b(n\.e\.s)\.(\.)+', r'\1.', s)
    s = re.sub(r'(?<!n\.e\.s)(\s*\.)+\s*$', '', s)
    return re.sub(r'\s{2,}', ' ', s).strip(' ,;:-')


if __name__ == '__main__':
    import sys
    S = json.loads((root / 'data' / 'stats.json').read_text(encoding='utf-8'))
    names = {}
    for k in ('imports', 'exports'):
        for c, v in S[k].items():
            names[v[0]] = max(names.get(v[0], 0), v[3])
    ch = [(v, n, fix(n)) for n, v in names.items() if fix(n) != n]
    ch.sort(reverse=True)
    print(len(names), 'names;', len(ch), 'changed')
    for v, a, b in ch[:int(sys.argv[1]) if len(sys.argv) > 1 else 60]:
        print(' ', a, '\n   ->', b)
