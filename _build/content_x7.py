# Visuals of lecture 7 (valuation, part A). Executed for LESSON >= 7 only, so the taught decks rebuild unchanged.
# Shay, 24.12.2026: practical, in the language of accountants and their standards, very gradual, inviting, with difficulty that truly rises.
# The effort meter of lecture 6 stays, with its five levels reworded for valuation.
LV_NAMES = {1: 'זיהוי', 2: 'חישוב', 3: 'התאמה', 4: 'קישור', 5: 'שיפוט'}
LV_TEXT = {1: 'איזה סוג של שווי מחפשים, ואיזו גישה עונה על השאלה',
           2: 'שיטה אחת, בגיליון קצר, כשכל הנתונים מוכנים',
           3: 'מתקנים את נתוני הדוחות לפני שמחשבים: שווי הוגן, מס, רווח מייצג',
           4: 'שתי שיטות על אותה חברה, והסבר של הפער ביניהן',
           5: 'בחירת שיטה, טווח שווי, והגנה עליו מול לקוח או רואה חשבון מבקר'}

# ---------------------------------------------------------------- MEDIAN: the sheet engine of lecture 7 on knows it (build_deck patches xl.js for LESSON >= 7)


def BLK(title, parts, n0=1, H=430, W=640, unit='אלפי ש״ח', left='מה יש', right='מי מימן', total=None):
    """Two columns of one height: on the right the thing itself, on the left who finances it. parts: (label, amount, colour, text colour)."""
    tot = sum(a for _, a, _, _ in parts)
    if MODE == 'pdf':
        return _ptable([title, unit], [(l, f'{a:,.0f}') for l, a, _, _ in parts] + [('סך הכול', f'{tot:,.0f}')])
    top, base = 44, H - 14
    bw = 230
    xr, xl = W - 40 - bw, 60
    g = [_g5(n0, f'<rect x="{xr}" y="{top}" width="{bw}" height="{base - top}" rx="12" fill="{K_NAVY}"/>' + _t5(xr + bw / 2, 30, left, 20, K_INK)
             + _t5(xr + bw / 2, (top + base) / 2 - 8, total or title, 21, '#ffffff') + _t5(xr + bw / 2, (top + base) / 2 + 26, f'{tot:,.0f}', 28, '#ffffff'), 'an-pop')]
    y = top
    for i, (l, a, c, tc) in enumerate(parts):
        h = (base - top) * a / tot
        g.append(_g5(n0 + 1 + i, f'<rect x="{xl}" y="{y:.1f}" width="{bw}" height="{h - 4:.1f}" rx="12" fill="{c}"/>'
                     + (_t5(xl + bw / 2, 30, right, 20, K_INK) if i == 0 else '')
                     + _t5(xl + bw / 2, y + h / 2 - 8, l, 20, tc) + _t5(xl + bw / 2, y + h / 2 + 22, f'{a:,.0f}', 26, tc), 'an-pop'))
        y += h
    g.append(_g5(n0, _t5(W / 2 - 5, (top + base) / 2 + 12, '=', 40, K_MUT)))
    return _svgw(''.join(g), W, H, 'x5 x7blk', title)


def PEERCH(items, avg, med, n0=1, W=1000, H=400, unit='מכפיל רווח'):
    """Peer multiples as columns, lowest on the right, one click each; then the average line (red) and the median line (green)."""
    if MODE == 'pdf':
        return _ptable(['החברה', unit], [(l, f'{v:.1f}') for l, v, _ in items] + [('ממוצע', f'{avg:.1f}'), ('חציון', f'{med:.1f}')])
    hi = max(v for _, v, _ in items) * 1.14
    base = H - 60
    Yv = lambda v: base - v / hi * (base - 30)
    k = len(items)
    x0, x1 = 190, W - 20
    cw = (x1 - x0) / k
    p = [f'<line x1="{x0}" y1="{base}" x2="{x1}" y2="{base}" stroke="{K_INK}" stroke-width="3"/>']
    for i, (l, v, c) in enumerate(items):
        cx = x1 - cw * (i + .5)
        p.append(_g5(n0 + i, f'<rect class="bar" x="{cx - 44:.1f}" y="{Yv(v):.1f}" width="88" height="{base - Yv(v):.1f}" rx="7" fill="{c}"/>'
                     + _t5(cx, Yv(v) + 34, f'{v:.1f}', 24, '#ffffff') + _t5(cx, base + 30, l, 18.5, K_INK), 'an-grow'))
    for j, (t, v, c) in enumerate((('ממוצע', avg, K_RED), ('חציון', med, K_GREEN))):
        y = Yv(v)
        p.append(_g5(n0 + k + j, f'<line x1="{x0 - 10}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{c}" stroke-width="4" stroke-dasharray="10 6"/>'
                     + _t5(x0 - 18, y + 7, f'{t} {v:.1f}', 22, c, 800, 'end')))
    return _svgw(''.join(p), W, H, 'x5 x7peer', 'מכפילים של חברות דומות')


def FIELD(rows, lo, hi, n0=1, W=1040, rowh=62, step=10000, band=None, unit='אלפי ש״ח'):
    """The valuation range chart: one bar per method, from its low to its high value. rows: (label, low, high, colour, line below the label).
    band: (low, high, text) a shaded area behind all the bars, revealed last. The axis runs left to right."""
    if MODE == 'pdf':
        return _ptable(['השיטה', 'נמוך, ' + unit, 'גבוה, ' + unit], [(l, f'{a:,.0f}', f'{b:,.0f}') for l, a, b, _, _ in rows])
    H = 40 + rowh * len(rows) + 46
    x0, x1 = 40, W - 330
    X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
    base = 40 + rowh * len(rows)
    p = []
    if band:
        a, b, t = band
        p.append(_g5(n0 + len(rows), f'<rect x="{X(a):.1f}" y="30" width="{X(b) - X(a):.1f}" height="{base - 30}" fill="#fff0c2" stroke="{K_GOLD}" stroke-width="2" stroke-dasharray="7 5"/>' + _t5((X(a) + X(b)) / 2, 21, t, 18.5, '#8a5a00')))
    ax = f'<line x1="{x0}" y1="{base}" x2="{x1}" y2="{base}" stroke="{K_INK}" stroke-width="3"/>'
    v = lo
    while v <= hi + 1:
        ax += f'<line x1="{X(v):.1f}" y1="{base}" x2="{X(v):.1f}" y2="{base + 8}" stroke="{K_INK}" stroke-width="2"/>' + _t5(X(v), base + 30, f'{v:,.0f}', 17, K_MUT, 700)
        v += step
    p.append(ax)
    for i, (l, a, b, c, s) in enumerate(rows):
        y = 40 + rowh * i + 8
        lab = _t5(W - 8, y + 18, l, 20, K_INK, 800, 'end') + _t5(W - 8, y + 40, s, 16.5, K_MUT, 700, 'end')
        if abs(a - b) < 1:
            bar = f'<path d="M{X(a):.1f} {y + 3}l15 17l-15 17l-15 -17z" fill="{c}"/>' + _t5(X(a) + 24, y + 28, f'{a:,.0f}', 19, c, 800, 'start')
        else:
            bar = (f'<rect class="bar" x="{X(a):.1f}" y="{y + 4}" width="{X(b) - X(a):.1f}" height="32" rx="8" fill="{c}"/>'
                   + _t5(X(a) - 8, y + 28, f'{a:,.0f}', 19, c, 800, 'end') + _t5(X(b) + 8, y + 28, f'{b:,.0f}', 19, c, 800, 'start'))
        p.append(_g5(n0 + i, lab + bar))
    return _svgw(''.join(p), W, H, 'x5 x7field', 'טווחי השווי לפי שיטה')


def LEVELS3(rows, n0=1):
    """The fair value hierarchy as three steps, the most reliable on top. rows: (level, name, what it is, example)."""
    if MODE == 'pdf':
        return _ptable(['רמה', 'הנתון', 'מה זה', 'דוגמה'], rows)
    col = (K_TEAL, K_GOLD, K_ORANGE)
    return '<div class="x7lv">' + ''.join(ST(n0 + i, f'<i>{a}</i><div><b>{TX(b)}</b><p>{TX(c)}</p></div><em>{TX(d)}</em>', cls='x7lvr pop').replace('x7lvr pop"', f'x7lvr pop" style="--c:{col[i]};--k:{i}"', 1) for i, (a, b, c, d) in enumerate(rows)) + '</div>'


def ROAD(items, n0=1):
    """A row of cards joined by arrows, right to left. items: (icon, title, text)."""
    if MODE == 'pdf':
        return '<ol class="pl">' + ''.join(f'<li><b>{TX(t)}.</b> {TX(x)}</li>' for _, t, x in items) + '</ol>'
    return f'<div class="x7road" style="--n:{len(items)}">' + ''.join(ST(n0 + i, f'<div class="x7ri">{ic}</div><b>{TX(t)}</b><p>{TX(x)}</p>', cls='x7rc pop') for i, (ic, t, x) in enumerate(items)) + '</div>'


def LEARN(n, text):
    """What the exercise taught, in one or two sentences, at the end of the slide."""
    if MODE == 'pdf':
        return f'<div class="band note"><b>מה לומדים מהתרגיל:</b> {TX(text)}</div>'
    return ST(n, f'<b>מה לומדים מהתרגיל</b><span>{TX(text)}</span>', cls='x7learn pop') if n else f'<div class="x7learn"><b>מה לומדים מהתרגיל</b><span>{TX(text)}</span></div>'


def OFFER(items, n0=1):
    """People with a number each. items: (icon, who, amount, unit, what they say)."""
    if MODE == 'pdf':
        return _ptable(['מי', 'הסכום', 'איך'], [(w, f'{a} {u}', t) for _, w, a, u, t in items])
    return '<div class="x7off">' + ''.join(ST(n0 + i, f'<div class="x7oi">{ic}</div><b>{TX(w)}</b><div class="x7oa"><span class="n">{a}</span> {TX(u)}</div><p>{TX(t)}</p>', cls='x7oc pop') for i, (ic, w, a, u, t) in enumerate(items)) + '</div>'


def QA(items, n0=1):
    """Questions on the right, the answer beside each one on its own click. items: (question, answer)."""
    if MODE == 'pdf':
        return '<ul class="pl">' + ''.join(f'<li><b>{TX(q)}</b> {TX(a)}</li>' for q, a in items) + '</ul>'
    return '<div class="x7qa">' + ''.join(f'<div class="x7qr"><b>{TX(q)}</b>' + ST(n0 + i, TX(a), 'span', 'x7an') + '</div>' for i, (q, a) in enumerate(items)) + '</div>'


# ---------------------------------------------------------------- the effort badge of this lecture says "מאמץ": "רמה 1, 2, 3" belongs to the fair value hierarchy
_effbar6, _climb6 = EFFBAR, CLIMB
def EFFBAR(level): return _effbar6(level).replace('רמה ', 'מאמץ ')
def CLIMB(level, big=False, sm=False): return _climb6(level, big, sm).replace('רמה ', 'מאמץ ')
