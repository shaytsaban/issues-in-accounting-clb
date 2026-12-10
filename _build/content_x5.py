# Visuals of lecture 5 (return and market ratios). Every chart is drawn here as SVG, revealed click by click; in the summary PDF each one prints as a small table.
K_TEAL, K_NAVY, K_GREEN, K_RED, K_ORANGE, K_PURPLE, K_GOLD, K_INK, K_MUT = '#0f9d90', '#27447f', '#25a65f', '#e0454f', '#ff6a4d', '#6d4df2', '#e8960c', '#1b2d55', '#5d6a86'
_HEB5 = re.compile('[֐-׿]')


def _t5(x, y, t, fs=20, fill=K_INK, w=800, a='middle'):
    """SVG text. Hebrew runs right to left, so 'start' and 'end' swap for it."""
    t = str(t)
    if _HEB5.search(t):
        a = {'start': 'end', 'end': 'start'}.get(a, a)
        return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{fs}" text-anchor="{a}" fill="{fill}" font-weight="{w}" direction="rtl">{_html.escape(t)}</text>'
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{fs}" text-anchor="{a}" fill="{fill}" font-weight="{w}" direction="ltr">{_html.escape(t)}</text>'


def _g5(n, inner, an='an-fade'):
    return f'<g class="st {an}" data-n="{n * 10}">{inner}</g>' if n else f'<g>{inner}</g>'


def _pc(v, d=1):
    s = f'{abs(v) * 100:.{d}f}%'
    return ('−' + s) if v < 0 else s


def _svgw(inner, W, H, cls, lab):
    return f'<svg class="{cls}" viewBox="0 0 {W} {H}" dir="ltr" role="img" aria-label="{lab}">{inner}</svg>'


def _ptable(head, rows):
    return '<table class="tbl2 cen"><tr>' + ''.join(f'<th>{TX(h)}</th>' for h in head) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{TX(str(c))}</td>' for c in r) + '</tr>' for r in rows) + '</table>'


# ---------------------------------------------------------------- ROA as an area: width = asset turnover, height = net margin
def ROAAREA(items, n0=1, W=1000, H=390):
    """items: (name, net margin, asset turnover, colour, background, short line). Two clicks per company: the rectangle, then its area (ROA)."""
    if MODE == 'pdf':
        return _ptable(['החברה', 'שיעור רווח נקי', 'מחזור נכסים', 'ROA'], [(nm, _pc(m), f'{t:g}', _pc(m * t)) for nm, m, t, *_ in items])
    k = len(items)
    slot = W / k
    base = H - 104
    ux = min((slot - 190) / max(t for _, _, t, *_ in items), 150)
    uy = min((base - 70) / max(m * 100 for _, m, *_ in items), 40)
    p = [f'<line x1="20" y1="{base}" x2="{W - 20}" y2="{base}" stroke="{K_INK}" stroke-width="3"/>']
    for i, (nm, m, t, col, bg, sub) in enumerate(items):
        cx = W - slot * (i + .5)   # right to left: the first company on the right
        w, h = t * ux, m * 100 * uy
        x0, y0 = cx - w / 2, base - h
        md = 0 if abs(m * 100 - round(m * 100)) < 1e-9 else 1
        rect = (f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" fill="{bg}" stroke="{col}" stroke-width="3"/>'
                + _t5(cx, base + 28, f'רוחב: מחזור נכסים {t:g}', 19, col) + _t5(cx, base + 54, f'גובה: שיעור רווח נקי {_pc(m, md)}', 19, col)
                + _t5(cx, base + 80, sub, 16, K_MUT, 600) + _t5(cx, y0 - 14, nm, 23))
        wide = w >= 130 and h >= 46
        area = _t5(cx if wide else x0 + w + 12, y0 + h / 2 + 9, f'ROA {_pc(m * t, 1)}', 26, K_INK, 800, 'middle' if wide else 'start')
        p.append(_g5(n0 + 2 * i, rect))
        p.append(_g5(n0 + 2 * i + 1, area, 'an-pop'))
    return _svgw(''.join(p), W, H, 'x5 roaarea', 'תשואה על הנכסים כשטח')


# ---------------------------------------------------------------- a frame for static charts in percent
def _frame5(x0, x1, y0, y1, xt, yt, W, H, xl='', yl='', xf=None, yf=None, ml=70, mb=52):
    mr, mt = 24, 34
    X = lambda v: ml + (v - x0) / (x1 - x0) * (W - ml - mr)
    Y = lambda v: mt + (y1 - v) / (y1 - y0) * (H - mt - mb)
    xf = xf or (lambda v: f'{v:g}')
    yf = yf or (lambda v: f'{v:g}')
    p = [f'<rect x="{ml}" y="{mt}" width="{W - ml - mr}" height="{H - mt - mb}" fill="#fff"/>']
    for t in yt:
        p.append(f'<line x1="{ml}" y1="{Y(t):.1f}" x2="{W - mr}" y2="{Y(t):.1f}" stroke="{K_INK if t == 0 else "#e8e2d4"}" stroke-width="{2.4 if t == 0 else 1}"/>'
                 + _t5(ml - 8, Y(t) + 6, yf(t), 17, K_MUT, 600, 'end'))
    for t in xt:
        p.append(f'<line x1="{X(t):.1f}" y1="{mt}" x2="{X(t):.1f}" y2="{H - mb}" stroke="#f0ebe0"/>' + _t5(X(t), H - mb + 22, xf(t), 17, K_MUT, 600))
    if xl: p.append(_t5((ml + W - mr) / 2, H - 4, xl, 18, '#2a3858', 800))
    if yl: p.append(_t5(ml - 4, mt - 12, yl, 17, '#2a3858', 800, 'start'))
    return X, Y, ''.join(p)


# ---------------------------------------------------------------- iso-ROA curves: the same ROA from a thin margin and a fast turnover, or the opposite
def ISOROA(points, rs=(.05, .10, .20), x1=4.0, y1=.30, n0=1, W=1000, H=430, src=''):
    """points: (name, net margin, asset turnover, colour, dx, dy). The curves appear first (one click), then one company per click.
    A company above the chart is drawn at its top edge, with an arrow and its real margin."""
    if MODE == 'pdf':
        return _ptable(['החברה', 'שיעור רווח נקי', 'מחזור נכסים', 'ROA'], [(nm, _pc(m), f'{t:.2f}', _pc(m * t)) for nm, m, t, *_ in points])
    ys = .01 if y1 <= .1 else .05 if y1 <= .3 else .1
    X, Y, p = _frame5(0, x1, 0, y1, [i * .5 for i in range(int(x1 * 2) + 1)], [i * ys for i in range(int(round(y1 / ys)) + 1)], W, H,
                      'מחזור נכסים: כמה שקלים של מכירות לכל שקל של נכסים', 'שיעור רווח נקי', yf=lambda v: f'{v * 100:.0f}%')
    cur = ''
    for r in rs:
        xa = max(r / y1, .05)
        pts = ' '.join(f'{X(xa + (x1 - xa) * i / 60):.1f},{Y(r / (xa + (x1 - xa) * i / 60)):.1f}' for i in range(61))
        cur += f'<polyline points="{pts}" fill="none" stroke="#b9c3da" stroke-width="3" stroke-dasharray="9 6"/>' + _t5(X(x1) - 6, Y(r / x1) - 9, f'ROA {r * 100:g}%', 17, '#7d8bb0', 800, 'end')
    out = [p, _g5(n0, cur)]
    for i, (nm, m, t, col, dx, dy) in enumerate(points):
        top = m > y1
        cx, cy = X(t), Y(min(m, y1))
        g = (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="{col}" stroke="#fff" stroke-width="2.5"/>'
             + (f'<path d="M{cx:.1f} {cy - 12:.1f}l-8 12h16z" fill="{col}"/>' if top else '')
             + _t5(cx + dx, cy + dy, nm, 19, col, 800) + _t5(cx + dx, cy + dy + 21, f'{_pc(m)} × {t:.2f} = {_pc(m * t)}', 16, K_MUT, 700))
        out.append(_g5(n0 + 1 + i, g, 'an-pop'))
    return _svgw(''.join(out), W, H, 'x5 iso', 'קווי תשואה על הנכסים שווה')


# ---------------------------------------------------------------- the DuPont tree
def DPTREE(vals=None, n0=1, W=1000, H=420):
    """ROE at the top, its three factors below it, with the lecture each one comes from. vals: optional (roe, nm, at, em) as display strings."""
    nodes = [('שיעור רווח נקי', 'רווח נקי ÷ מכירות', 'הרצאה 4: רווחיות', K_GREEN, '#e3f6ea'),
             ('מחזור נכסים', 'מכירות ÷ נכסים ממוצע', 'הרצאה 3: יעילות', K_TEAL, '#d7f1ec'),
             ('מכפיל המינוף', 'נכסים ממוצע ÷ הון עצמי ממוצע', 'הרצאה 2: איתנות', K_ORANGE, '#fde7df')]
    if MODE == 'pdf':
        r = [(a, b, c) for a, b, c, *_ in nodes]
        return _ptable(['הגורם', 'החישוב', 'מאיזו הרצאה'], [('תשואה על ההון העצמי (ROE)', 'רווח נקי ÷ הון עצמי ממוצע', 'היום')] + r)
    box = lambda cx, cy, w, h, col, bg, lines, sz=(24, 18, 16): (f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w}" height="{h}" rx="16" fill="{bg}" stroke="{col}" stroke-width="3.5"/>'
                                                                 + ''.join(_t5(cx, cy - h / 2 + 34 + 27 * j, ln, sz[min(j, 2)], col if j == 0 else K_INK if j == 1 else K_MUT, 800 if j < 2 else 700) for j, ln in enumerate(lines)))
    v = vals or ('', '', '', '')
    top = box(W / 2, 70, 430, 108 if not vals else 128, K_PURPLE, '#ece7fe', ['תשואה על ההון העצמי (ROE)', 'רווח נקי ÷ הון עצמי ממוצע'] + ([v[0]] if vals else []))
    xs = [W - 175, W / 2, 175]   # right to left
    cy = 268
    p = [_g5(n0, top, 'an-pop')]
    for i, (h, f, lec, col, bg) in enumerate(nodes):
        cx = xs[i]
        ln = f'<path pathLength="1" d="M{W / 2:.1f} {124 if not vals else 134} C{W / 2:.1f} 175 {cx:.1f} 160 {cx:.1f} {cy - 62}" fill="none" stroke="{col}" stroke-width="3.5"/>'
        b = box(cx, cy, 300, 124 if not vals else 146, col, bg, [h, f, lec] + ([v[i + 1]] if vals else []), (24, 18, 16))
        mul = _t5((xs[i] + xs[i - 1]) / 2, cy + 12, '×', 44, K_INK) if i else ''
        p.append(_g5(n0 + (1, 2, 4)[i], ln + b + mul))
    br = (f'<rect x="{xs[1] - 170:.1f}" y="{cy - 90:.1f}" width="{xs[0] - xs[1] + 340:.1f}" height="{(146 if vals else 124) + 52}" rx="22" fill="none" stroke="{K_NAVY}" stroke-width="3" stroke-dasharray="10 7"/>'
          + _t5((xs[0] + xs[1]) / 2, cy + (146 if vals else 124) / 2 + 52, 'ביחד: תשואה על הנכסים (ROA)', 20, K_NAVY))
    p.append(_g5(n0 + 3, br))
    return _svgw(''.join(p), W, H, 'x5 dptree', 'פירוק דופונט')


# ---------------------------------------------------------------- financial leverage: ROE against the operating return on assets, two financing structures
def SCISSORS(debt=600, assets=1000, rate=.05, tax=.23, n0=1, W=1000, H=430, x1=.16):
    """Two lines: all equity, and part debt. They cross where the operating return on assets equals the interest rate."""
    eq = assets - debt
    fa = lambda r: r * (1 - tax)
    fb = lambda r: (r * assets - rate * debt) * (1 - tax) / eq
    if MODE == 'pdf':
        return _ptable(['רווח תפעולי חלקי נכסים', 'ROE: בלי חוב', f'ROE: חוב {debt:,}'], [(_pc(r, 0), _pc(fa(r)), _pc(fb(r))) for r in (0, .04, .05, .08, .12, .16)])
    y0, y1 = -.10, .30
    X, Y, p = _frame5(0, x1, y0, y1, [i * .02 for i in range(int(round(x1 / .02)) + 1)], [i * .05 for i in range(-2, 7)], W, H,
                      'רווח תפעולי חלקי סך הנכסים', 'תשואה על ההון העצמי', xf=lambda v: f'{v * 100:.0f}%', yf=lambda v: f'{v * 100:.0f}%')
    la = f'<line pathLength="1" x1="{X(0):.1f}" y1="{Y(fa(0)):.1f}" x2="{X(x1):.1f}" y2="{Y(fa(x1)):.1f}" stroke="{K_TEAL}" stroke-width="5"/>' + _t5(X(x1) - 8, Y(fa(x1)) + 30, 'בלי חוב', 20, K_TEAL, 800, 'end')
    lb = f'<line pathLength="1" x1="{X(0):.1f}" y1="{Y(fb(0)):.1f}" x2="{X(x1):.1f}" y2="{Y(fb(x1)):.1f}" stroke="{K_ORANGE}" stroke-width="5"/>' + _t5(X(x1) - 8, Y(fb(x1)) - 12, f'חוב של {debt:,} בריבית {rate * 100:g}%', 20, K_ORANGE, 800, 'end')
    cx, cy = X(rate), Y(fa(rate))
    cross = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="10" fill="{K_INK}"/>' + f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{Y(y0):.1f}" stroke="{K_INK}" stroke-width="2" stroke-dasharray="6 5"/>' + _t5(cx + 12, cy - 16, f'נקודת האיזון: {rate * 100:g}%, כמו הריבית', 19, K_INK, 800, 'start')
    zr = (f'<rect x="{cx:.1f}" y="{Y(y1):.1f}" width="{X(x1) - cx:.1f}" height="{Y(y0) - Y(y1):.1f}" fill="{K_GREEN}" opacity=".08"/>' + _t5((cx + X(x1)) / 2 + 30, Y(-.06), 'כאן החוב מגדיל את ה-ROE', 20, K_GREEN, 800))
    zl = (f'<rect x="{X(0):.1f}" y="{Y(y1):.1f}" width="{cx - X(0):.1f}" height="{Y(y0) - Y(y1):.1f}" fill="{K_RED}" opacity=".08"/>' + _t5((X(0) + cx) / 2, Y(.20), 'כאן החוב', 20, K_RED, 800) + _t5((X(0) + cx) / 2, Y(.20) + 24, 'מקטין אותו', 20, K_RED, 800))
    return _svgw(p + _g5(n0, la, 'an-draw') + _g5(n0 + 1, lb, 'an-draw') + _g5(n0 + 2, cross, 'an-pop') + _g5(n0 + 3, zr + zl), W, H, 'x5 sciss', 'מינוף פיננסי')


# ---------------------------------------------------------------- a bridge (waterfall): from last year's ratio to this year's, one cause per click
def BRIDGE(start, effects, end, labs=('2025', '2026'), n0=1, W=1000, H=390, unit='נקודות אחוז', d=1):
    """start, end: (label, value in percent points); effects: (label, change in points, short line)."""
    if MODE == 'pdf':
        return _ptable(['השלב', 'השינוי, ' + unit, 'הערך'], [(start[0], '', f'{start[1]:.{d}f}%')] + [(l, f'{e:+.{d}f}'.replace('-', '−'), '') for l, e, _ in effects] + [(end[0], '', f'{end[1]:.{d}f}%')])
    vals = [start[1]]
    for _, e, _ in effects: vals.append(vals[-1] + e)
    hi = max(vals + [end[1]]) * 1.12
    lo = 0
    base = H - 92
    Yv = lambda v: base - (v - lo) / (hi - lo) * (base - 46)
    k = len(effects) + 2
    cw = (W - 80) / k
    bw = min(120, cw * .56)
    p = [f'<line x1="30" y1="{base}" x2="{W - 30}" y2="{base}" stroke="{K_INK}" stroke-width="3"/>']
    cxs = [W - 40 - cw * (i + .5) for i in range(k)]   # right to left
    def bar(i, a, b, col, txt, lab, sub, n, an='an-grow'):
        yt, yb = Yv(max(a, b)), Yv(min(a, b))
        g = (f'<rect class="bar" x="{cxs[i] - bw / 2:.1f}" y="{yt:.1f}" width="{bw:.1f}" height="{max(3, yb - yt):.1f}" rx="6" fill="{col}"/>'
             + _t5(cxs[i], yt - 12, txt, 24, col) + _t5(cxs[i], base + 30, lab, 20, K_INK) + _t5(cxs[i], base + 54, sub, 16, K_MUT, 700))
        return _g5(n, g, an)
    p.append(bar(0, 0, start[1], K_NAVY, f'{start[1]:.{d}f}%', start[0], labs[0], n0))
    for i, (lab, e, sub) in enumerate(effects):
        a = vals[i]
        p.append(bar(i + 1, a, a + e, K_GREEN if e >= 0 else K_RED, (f'{e:+.{d}f}').replace('-', '−'), lab, sub, n0 + 1 + i))
        p.append(_g5(n0 + 1 + i, f'<line x1="{cxs[i] - bw / 2:.1f}" y1="{Yv(a):.1f}" x2="{cxs[i + 1] + bw / 2:.1f}" y2="{Yv(a):.1f}" stroke="{K_MUT}" stroke-width="2" stroke-dasharray="5 4"/>'))
    p.append(bar(k - 1, 0, end[1], K_PURPLE, f'{end[1]:.{d}f}%', end[0], labs[1], n0 + 1 + len(effects)))
    return _svgw(''.join(p), W, H, 'x5 bridge', 'גשר בין שתי שנים')


# ---------------------------------------------------------------- shares through the year: the weighted average
def SHARETL(segs, n0=1, W=1000, H=330, unit='אלפי מניות'):
    """segs: (from month, to month, shares, colour, label). One click per segment, then the weighted average line."""
    tot = sum((b - a) * s for a, b, s, *_ in segs) / 12
    if MODE == 'pdf':
        return _ptable(['התקופה', 'חודשים', 'מספר המניות', 'משקל'], [(lab, b - a, f'{s:,}', f'{b - a}/12') for a, b, s, c, lab in segs] + [('ממוצע משוקלל', 12, f'{tot:,.0f}', '')])
    x0, x1 = 60, W - 40
    X = lambda mth: x1 - (x1 - x0) * mth / 12   # right to left: January on the right
    mx = max(s for _, _, s, *_ in segs) * 1.18
    base = H - 70
    Yv = lambda v: base - v / mx * (base - 40)
    p = [f'<line x1="{x0}" y1="{base}" x2="{x1}" y2="{base}" stroke="{K_INK}" stroke-width="3"/>']
    for mth, lab in ((0, '1.1'), (3, '1.4'), (6, '1.7'), (9, '1.10'), (12, '31.12')):
        p.append(f'<line x1="{X(mth):.1f}" y1="{base}" x2="{X(mth):.1f}" y2="{base + 9}" stroke="{K_INK}" stroke-width="2"/>' + _t5(X(mth), base + 30, lab, 17, K_MUT, 700))
    for i, (a, b, s, col, lab) in enumerate(segs):
        xa, xb = X(b), X(a)
        g = (f'<rect class="bar" x="{xa + 2:.1f}" y="{Yv(s):.1f}" width="{xb - xa - 4:.1f}" height="{base - Yv(s):.1f}" rx="5" fill="{col}" opacity=".85"/>'
             + _t5((xa + xb) / 2, base - 50, f'{s:,}', 26, '#fff', 800) + _t5((xa + xb) / 2, base - 18, f'{b - a} חודשים', 18, '#fff', 800))
        p.append(_g5(n0 + i, g, 'an-grow'))
    ya = Yv(tot)
    p.append(_g5(n0 + len(segs), f'<line x1="{x0}" y1="{ya:.1f}" x2="{x1}" y2="{ya:.1f}" stroke="{K_INK}" stroke-width="3.5" stroke-dasharray="10 6"/>'
                 + f'<rect x="{x1 - 296}" y="{min(ya, Yv(segs[0][2])) - 48:.1f}" width="300" height="38" rx="10" fill="#fff" stroke="{K_INK}" stroke-width="2"/>' + _t5(x1 - 146, min(ya, Yv(segs[0][2])) - 22, f'ממוצע משוקלל: {tot:,.0f}', 21, K_INK), 'an-fade'))
    return _svgw(''.join(p), W, H, 'x5 shtl', 'ממוצע משוקלל של מספר המניות')


# ---------------------------------------------------------------- where each shekel of profit goes: dividend or retained
def PAYSTACK(items, n0=1, W=1000, H=360):
    """items: (name, payout ratio, line under the name). One bar per click: the dividend part and the part kept in the company."""
    if MODE == 'pdf':
        return _ptable(['החברה', 'מחולק כדיבידנד', 'נשאר בחברה', ''], [(nm, _pc(p, 0), _pc(1 - p, 0), sub) for nm, p, sub in items])
    k = len(items)
    rowh = (H - 60) / k
    x0, x1 = 30, W - 300
    p = [_t5((x0 + x1) / 2, 24, 'מכל שקל של רווח נקי', 20, K_MUT, 800)]
    for i, (nm, pr, sub) in enumerate(items):
        y = 44 + rowh * i
        h = rowh - 22
        wd = (x1 - x0) * pr
        g = (f'<rect class="bar" x="{x1 - wd:.1f}" y="{y:.1f}" width="{max(wd, 0):.1f}" height="{h:.1f}" rx="6" fill="{K_ORANGE}"/>'
             + f'<rect class="bar" x="{x0:.1f}" y="{y:.1f}" width="{x1 - x0 - wd:.1f}" height="{h:.1f}" rx="6" fill="{K_TEAL}" opacity=".85"/>'
             + (_t5(x1 - wd / 2, y + h / 2 + 8, f'דיבידנד {_pc(pr, 0)}', 19, '#fff') if wd > 150 else '')
             + (_t5(x0 + (x1 - x0 - wd) / 2, y + h / 2 + 8, f'נשאר בחברה {_pc(1 - pr, 0)}', 19, '#fff') if x1 - x0 - wd > 190 else '')
             + _t5(W - 10, y + h / 2 - 4, nm, 21, K_INK, 800, 'end') + _t5(W - 10, y + h / 2 + 20, sub, 16, K_MUT, 700, 'end'))
        p.append(_g5(n0 + i, g, 'an-fade'))
    return _svgw(''.join(p), W, H, 'x5 pay', 'שיעור החלוקה')


# ---------------------------------------------------------------- a dividend yield that rises because the price falls
def YTRAP(qs, prices, dps, n0=1, W=1000, H=380):
    """qs: period labels; prices; dps: the same annual dividend per share. Click 1: price; click 2: yield; click 3: the gap."""
    ys = [dps / p for p in prices]
    if MODE == 'pdf':
        return _ptable(['התקופה', 'מחיר המניה', 'דיבידנד שנתי למניה', 'תשואת דיבידנד'], [(q, f'{p:g}', f'{dps:g}', _pc(y)) for q, p, y in zip(qs, prices, ys)])
    k = len(qs)
    x0, x1 = 90, W - 90
    X = lambda i: x1 - (x1 - x0) * i / (k - 1)
    pmax = max(prices) * 1.05
    ymax = max(ys) * 1.1
    top, base = 70, H - 70
    mid = (top + base) / 2
    Yp = lambda v: mid - 6 - v / pmax * (mid - 6 - top)        # the price in the upper band
    Yy = lambda v: base - 8 - v / ymax * (base - 8 - mid - 34)   # the yield in the lower band: the two lines never cross
    p = [f'<line x1="{x0 - 30}" y1="{base}" x2="{x1 + 30}" y2="{base}" stroke="{K_INK}" stroke-width="3"/>']
    p += [_t5(X(i), base + 30, q, 18, K_MUT, 700) for i, q in enumerate(qs)]
    lp = ' '.join(f'{X(i):.1f},{Yp(v):.1f}' for i, v in enumerate(prices))
    gp = f'<polyline points="{lp}" fill="none" stroke="{K_NAVY}" stroke-width="5"/>' + ''.join(f'<circle cx="{X(i):.1f}" cy="{Yp(v):.1f}" r="7" fill="{K_NAVY}"/>' + _t5(X(i), Yp(v) - 14, f'{v:g} ₪', 18, K_NAVY) for i, v in enumerate(prices)) + _t5(x1 + 6, Yp(prices[0]) + 34, 'מחיר המניה', 20, K_NAVY, 800, 'end')
    ly = ' '.join(f'{X(i):.1f},{Yy(v):.1f}' for i, v in enumerate(ys))
    gy = f'<polyline points="{ly}" fill="none" stroke="{K_ORANGE}" stroke-width="5" stroke-dasharray="12 6"/>' + ''.join(f'<circle cx="{X(i):.1f}" cy="{Yy(v):.1f}" r="7" fill="{K_ORANGE}"/>' + _t5(X(i), Yy(v) - 14, _pc(v), 18, K_ORANGE) for i, v in enumerate(ys)) + _t5(x1 + 6, Yy(ys[0]) + 34, 'תשואת הדיבידנד', 20, K_ORANGE, 800, 'end')
    note = f'<rect x="{x0 - 20}" y="8" width="430" height="36" rx="10" fill="#fff6e0" stroke="{K_GOLD}" stroke-width="2"/>' + _t5(x0 + 195, 33, f'הדיבידנד לא זז: {dps:g} ₪ למניה בכל תקופה', 19, '#a86703')
    return _svgw(''.join(p) + _g5(n0, gp, 'an-draw') + _g5(n0 + 1, gy, 'an-draw') + _g5(n0 + 2, note, 'an-pop'), W, H, 'x5 ytrap', 'תשואת דיבידנד כשהמחיר יורד')


# ---------------------------------------------------------------- ROE against P/B: four quadrants
def PBQUAD(points, xmid=.10, ymid=1.0, x1=.35, y1=14, n0=1, W=1000, H=440, quads=True):
    """points: (name, ROE, P/B, colour, dx, dy). Click n0: the quadrant labels; then one point per click."""
    if MODE == 'pdf':
        return _ptable(['', 'ROE', 'מכפיל הון (P/B)'], [(nm, _pc(r), f'{b:.2f}') for nm, r, b, *_ in points])
    X, Y, p = _frame5(0 if min(r for _, r, *_ in points) >= 0 else -.05, x1, 0, y1, [i * .05 for i in range(0 if min(r for _, r, *_ in points) >= 0 else -1, int(round(x1 / .05)) + 1)],
                      [i * 2 for i in range(int(y1 / 2) + 1)], W, H, 'תשואה על ההון העצמי (ROE)', 'מכפיל הון (P/B)', xf=lambda v: f'{v * 100:.0f}%')
    q = (f'<line x1="{X(xmid):.1f}" y1="{Y(y1):.1f}" x2="{X(xmid):.1f}" y2="{Y(0):.1f}" stroke="{K_MUT}" stroke-width="2" stroke-dasharray="7 6"/>'
         + f'<line x1="{X(0 if min(r for _, r, *_ in points) >= 0 else -.05):.1f}" y1="{Y(ymid):.1f}" x2="{X(x1):.1f}" y2="{Y(ymid):.1f}" stroke="{K_MUT}" stroke-width="2" stroke-dasharray="7 6"/>'
         + _t5(X(x1) - 10, Y(ymid) - 10, f'P/B = {ymid:g}', 17, K_MUT, 800, 'end'))
    if quads:
        xl0 = X(0 if min(r for _, r, *_ in points) >= 0 else -.05)
        q += (_t5(X(x1) - 14, Y(y1) + 28, 'תשואה גבוהה, ומחיר גבוה', 18, K_GREEN, 800, 'end')
              + _t5(xl0 + 14, Y(y1) + 28, 'ציפייה לצמיחה,', 18, K_GOLD, 800, 'start') + _t5(xl0 + 14, Y(y1) + 50, 'או מחיר מנופח', 18, K_GOLD, 800, 'start')
              + _t5(X(x1) - 14, Y(0) - 34, 'תשואה גבוהה,', 18, K_TEAL, 800, 'end') + _t5(X(x1) - 14, Y(0) - 12, 'ומחיר נמוך', 18, K_TEAL, 800, 'end'))
    out = [p, _g5(n0, q)]
    for i, (nm, r, b, col, dx, dy) in enumerate(points):
        cx, cy = X(r), Y(min(b, y1))
        out.append(_g5(n0 + 1 + i, f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="{col}" stroke="#fff" stroke-width="2.5"/>' + _t5(cx + dx, cy + dy, nm, 18, col, 800)
                       + _t5(cx + dx, cy + dy + 20, f'{_pc(r)}, {b:.2f}', 15, K_MUT, 700), 'an-pop'))
    return _svgw(''.join(out), W, H, 'x5 pbq', 'תשואה על ההון מול מכפיל ההון')


# ---------------------------------------------------------------- a P/E scale with ranges, and markers
def PESCALE(marks, zones=((0, 15, '#d7f1ec', K_TEAL, 'נמוך'), (15, 25, '#fff1d0', K_GOLD, 'בינוני'), (25, 80, '#fde2da', K_RED, 'גבוה: מעל 25')),
            hi=80, n0=1, W=1000, H=330, heads=('', '')):
    """marks: (label, P/E, colour, row). Rows 0 and 2 sit above the scale (2 farther), rows 1 and 3 below it (3 farther).
    The zones appear at n0, then one marker per click; a value above hi sits at the end, with its real value."""
    if MODE == 'pdf':
        return _ptable(['', 'מכפיל רווח'], [(l, f'{v:.1f}') for l, v, *_ in marks])
    x0, x1 = 40, W - 40
    X = lambda v: x1 - (x1 - x0) * min(v, hi) / hi   # right to left: 0 on the right
    y = 138
    z = ''
    for a, b, bg, col, lab in zones:
        z += f'<rect x="{X(b):.1f}" y="{y}" width="{X(a) - X(b):.1f}" height="40" fill="{bg}" stroke="{col}" stroke-width="2"/>' + _t5((X(a) + X(b)) / 2, y + 27, lab, 18, col, 800)
    z += ''.join(f'<line x1="{X(t):.1f}" y1="{y + 40}" x2="{X(t):.1f}" y2="{y + 50}" stroke="{K_INK}" stroke-width="2"/>' + _t5(X(t), y + 68, f'{t:g}', 16, K_MUT, 700) for t in (0, 15, 25, 40, 60, 80))
    if heads[0]: z += _t5(x0, 18, heads[0], 16, K_MUT, 700, 'start')
    if heads[1]: z += _t5(x0, H - 6, heads[1], 16, K_MUT, 700, 'start')
    out = [_g5(n0, z)]
    for i, (lab, v, col, row) in enumerate(marks):
        cx = X(v)
        tx = min(max(cx, x0 + 64), x1 - 64)
        if row in (0, 2):
            ly = y - 34 - (52 if row == 2 else 0)
            g = f'<path d="M{cx:.1f} {y - 2}l-9 -14h18z" fill="{col}"/>' + (f'<line x1="{cx:.1f}" y1="{ly + 8}" x2="{cx:.1f}" y2="{y - 16}" stroke="{col}" stroke-width="2"/>' if row == 2 else '')
            g += _t5(tx, ly - 20, lab, 18, col, 800) + _t5(tx, ly + 2, f'{v:.1f}' + ('+' if v > hi else ''), 18, K_INK, 800)
        else:
            ly = y + 98 + (52 if row == 3 else 0)
            g = f'<path d="M{cx:.1f} {y + 42}l-9 14h18z" fill="{col}"/>' + (f'<line x1="{cx:.1f}" y1="{y + 56}" x2="{cx:.1f}" y2="{ly - 20}" stroke="{col}" stroke-width="2"/>' if row == 3 else '')
            g += _t5(tx, ly, lab, 18, col, 800) + _t5(tx, ly + 22, f'{v:.1f}' + ('+' if v > hi else ''), 18, K_INK, 800)
        out.append(_g5(n0 + 1 + i, g, 'an-pop'))
    return _svgw(''.join(out), W, H, 'x5 pescale', 'סולם מכפיל הרווח')


# ---------------------------------------------------------------- a compact DuPont tree beside a sheet; every value opens its full explanation (Shay, 10.12.2026)
def DPV(v, title, paras, n=0):
    """A value chip. Clicked, it opens a popup with the full verbal explanation. n: the click that reveals it (0: shown from the start)."""
    if MODE == 'pdf':
        return f'<b>{TX(v)}</b>'
    w = (f'<div class="dpw"><button class="morebtn dpv" type="button" title="לחצו להסבר המלא">{TX(v)}</button>'
         f'<div class="more-c" hidden><div class="more-h">{TX(title)}</div>' + ''.join(f'<p>{TX(x)}</p>' for x in paras) + '</div></div>')
    return f'<span class="dps-slot">{ST(n, w, cls="dpst")}</span>' if n else w


def DPSIDE(v, n, order=('nm', 'at', 'eqr', 'em', 'roa', 'roe', 'ni', 'eq', 'chk')):
    """ROE at the top, built from the ROA and the equity multiplier; the ROA built from the margin and the turnover.
    v: key -> (value, popup title, popup paragraphs). n: key -> click (missing: shown from the start); 'chk' also reveals the check row."""
    if MODE == 'pdf':
        return ('<div class="band note"><b>פירוק דופונט, ערך אחר ערך.</b>'
                + ''.join(f'<p><b>{TX(v[k][1])}.</b> ' + ' '.join(TX(x) for x in v[k][2]) + '</p>' for k in order) + '</div>')
    c = lambda k: DPV(*v[k], n=n.get(k, 0) if k not in ('ni', 'eq', 'chk') else 0)
    return ('<div class="card dpt">'
            f'<div class="dpt-n roe"><b>ROE</b><span>תשואה על ההון העצמי</span>{c("roe")}</div>'
            '<div class="dpt-ar"><i>▲</i><em>ה-ROA כפול מכפיל המינוף נותן את ה-ROE</em><i>▲</i></div>'
            '<div class="dpt-lv"><div class="dpt-g roa">'
            f'<div class="dpt-n roa"><b>ROA</b><span>תשואה על הנכסים</span>{c("roa")}</div>'
            '<div class="dpt-ar"><i>▲</i><em>שיעור הרווח כפול המחזור</em><i>▲</i></div>'
            f'<div class="dpt-lf"><div class="dpt-n nm"><span>שיעור רווח נקי</span>{c("nm")}<small>הרצאה 4</small></div><div class="dpt-x">×</div>'
            f'<div class="dpt-n at"><span>מחזור נכסים</span>{c("at")}<small>הרצאה 3</small></div></div></div>'
            '<div class="dpt-x big">×</div><div class="dpt-g em">'
            f'<div class="dpt-n em"><span>מכפיל המינוף</span>{c("em")}</div>'
            '<div class="dpt-ar"><i>▲</i><em>1 חלקי היחס</em></div>'
            f'<div class="dpt-n eqr"><span>הון עצמי חלקי נכסים</span>{c("eqr")}<small>הרצאה 2</small></div></div></div>'
            + ST(n['chk'], f'<span>בדיקה ישירה: רווח נקי</span>{c("ni")}<span>חלקי הון</span>{c("eq")}<span>=</span>{c("chk")}', cls='dpt-chk')
            + '<p class="dpt-hint">🔎 לחצו על כל ערך בעץ, ויפתח הסבר מלא.</p></div>')
