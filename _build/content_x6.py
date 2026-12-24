# Visuals of lecture 6 (one company, all the ratio groups). Executed for LESSON >= 6 only, so the taught decks rebuild unchanged.
# Shay, 15.12.2026: "מושקע ומושלם, הנפשות, פדגוגיה טובה יותר, סרגל מאמצים עם עלייה הדרגתית ברמות קושי".
# The effort meter sits in the kick line of every slide; the climb opens every part; the scorecard, the traffic lights, the chain of causes
# and the amount waterfall are revealed click by click. Each has a print branch for the summary PDF.

LV_NAMES = {1: 'זיהוי', 2: 'חישוב', 3: 'השוואה', 4: 'קישור', 5: 'שיפוט'}
LV_TEXT = {1: 'איזה יחס עונה על איזו שאלה, ומאיפה בדוחות לוקחים כל נתון',
           2: 'חישוב של קבוצת יחסים לשתי שנים, בגיליון',
           3: 'מגמה מול השנה הקודמת, ומיקום מול ממוצע הענף',
           4: 'הסבר של ממצא בקבוצה אחת בעזרת קבוצה אחרת',
           5: 'הסברים חלופיים, תרחישים, ומסקנה מנומקת'}
LV_COL = {1: '#25a65f', 2: '#0f9d90', 3: '#e8960c', 4: '#ff6a4d', 5: '#e0454f'}
LV_MARKS = []        # (slide index, level): a slide gets the level of the last mark at or before it


def EFF(level):
    """Every slide added from here on is at this level of effort, until the next call."""
    LV_MARKS.append((len(SL), level))


def EFFBAR(level):
    """The effort meter: five bars of rising height, filled up to the level, in the kick line of a slide."""
    if MODE == 'pdf':
        return ''
    bars = ''.join(f'<i class="{"f" if k <= level else "e"}" style="--k:{k}"></i>' for k in range(1, 6))
    return (f'<span class="eff" style="--ec:{LV_COL[level]}" title="סרגל המאמץ: רמה {level} מתוך 5, {LV_NAMES[level]}">'
            f'<span class="eff-b">{bars}</span><b>רמה {level} מתוך 5 · {LV_NAMES[level]}</b></span>')


def CLIMB(level, big=False, sm=False):
    """Five steps rising from right to left, the climber on the current one (it hops up from the step below when the slide opens)."""
    if MODE == 'pdf':
        return f'<b>סרגל המאמץ: רמה {level} מתוך 5, {LV_NAMES[level]}.</b> {LV_TEXT[level]}.' if level else ''
    st = ''
    for k in range(1, 6):
        c = 'done' if (k < level or not level) else 'cur' if k == level else 'next'
        st += f'<div class="clb-s {c}" style="--k:{k};--ec:{LV_COL[k]}"><div class="clb-t"><b>{k}</b><span>{LV_NAMES[k]}</span></div><div class="clb-c"></div></div>'
    man = f'<div class="clb-man" style="--lv:{level}">🧗</div>' if level else ''
    return f'<div class="clb{" big" if big else ""}{" sm" if sm else ""}">{st}{man}</div>'


def apply_levels():
    """Every slide gets the level of the last mark before it (s['lv']). build_deck draws the meter in the kick and the climb on the part openers."""
    marks = sorted(LV_MARKS)
    for i, s in enumerate(SL):
        lv = 0
        for j, l in marks:
            if j <= i: lv = l
        if lv: s['lv'] = lv
    for i, s in enumerate(SL):   # a part opener shows the level its first slide starts at
        if s.get('kind') == 'opener' and i + 1 < len(SL) and SL[i + 1].get('lv'):
            s['lv'] = SL[i + 1]['lv']


# ---------------------------------------------------------------- a statement on a slide, with lines lit by clicks
def STMTX(title, unit, cols, rows, marks=(), notes=True):
    """rows: (key, label, values, kind) with kind '' / 'tot' / 'h' (a heading line). marks: (click, keys, text, colour class):
    at that click the lines light up in the colour and the note appears beside the statement."""
    if MODE == 'pdf':
        h = ''.join(f'<th>{TX(c)}</th>' for c in cols)
        b = ''.join(f'<tr class="{k}"><td>{TX(l)}</td>' + ''.join(f'<td class="amt">{TX(_f6(v))}</td>' for v in vs) + '</tr>' for key, l, vs, k in rows)
        return f'<p><b>{TX(title)}</b> ({TX(unit)})</p><table class="tbl2 stx"><tr><th></th>{h}</tr>{b}</table>' + (STXN(marks) if notes and marks else '')
    lit = {}
    for n, keys, t, c in marks:
        for k in keys: lit.setdefault(k, []).append((n, c))
    def tr(key, l, vs, k):
        hl = ''.join(ST(n, '', cls=f'x6hl x6{c}') for n, c in lit.get(key, []))
        return f'<tr class="{k}"><td>{hl}{TX(l)}</td>' + ''.join(f'<td class="amt">{TX(_f6(v))}</td>' for v in vs) + '</tr>'
    h = ''.join(f'<th>{TX(c)}</th>' for c in cols)
    tbl = f'<div class="stx-h">{TX(title)}<small>{TX(unit)}</small></div><table class="stx"><tr><th></th>{h}</tr>' + ''.join(tr(*r) for r in rows) + '</table>'
    side = ''.join(ST(n, f'<span class="stx-k x6{c}"></span><span>{TX(t)}</span>', cls='stx-m') for n, keys, t, c in marks)
    return f'<div class="stxw"><div class="stx-p">{tbl}</div>' + (f'<div class="stx-side">{side}</div>' if marks and notes else '') + '</div>'


def STXN(marks, cols=2):
    """The notes of lit statement lines, as a block of their own (when two statements sit side by side)."""
    if MODE == 'pdf':
        return '<ul class="pl">' + ''.join(f'<li>{TX(t)}</li>' for n, keys, t, c in marks) + '</ul>'
    return f'<div class="stx-notes" style="--nc:{cols}">' + ''.join(ST(n, f'<span class="stx-k x6{c}"></span><span>{TX(t)}</span>', cls='stx-m') for n, keys, t, c in marks) + '</div>'


def _f6(v):
    if v is None or v == '': return ''
    if isinstance(v, str): return v
    s = f'{abs(v):,.0f}' if abs(v - round(v)) < 1e-9 else f'{abs(v):,.2f}'
    return f'({s})' if v < 0 else s


# ---------------------------------------------------------------- the scorecard: two years, the trend, the industry
def _fmt6(v, f):
    if v is None: return ''
    if f == 'pct1': return f'{v * 100:.1f}%'
    if f == 'num0': return f'{v:,.0f}'
    if f == 'num1': return f'{v:.1f}'
    return f'{v:.2f}'


def SCORE(rows, n0=1, cap='', ask=False):
    """rows: (ratio, 2025, 2024, industry or None, +1 when higher is better / -1 when lower is better / 0 neutral, format).
    One row per click: the trend arrow turns into place, and the verdict against the industry lights up.
    ask=True: the numbers are on the slide from the start, and only the arrow and the verdict wait for the click, so the class judges first."""
    def verdict(v, ind, good):
        if ind is None or not good: return ('na', 'אין ממוצע ענפי' if ind is None else 'תלוי בהקשר')
        return ('ok', 'טוב מהענף') if (v - ind) * good > 0 else ('bad', 'חלש מהענף')
    def trend(a, b, good):
        if abs(a - b) < 1e-9: return ('flat', '■', 'ללא שינוי')
        up = a > b
        cls = 'flat' if not good else ('ok' if (1 if up else -1) * good > 0 else 'bad')
        return (cls, '▲' if up else '▼', 'עלה' if up else 'ירד')
    if MODE == 'pdf':
        b = ''.join(f'<tr><td>{TX(r)}</td><td class="amt">{TX(_fmt6(a, f))}</td><td class="amt">{TX(_fmt6(b_, f))}</td><td>{trend(a, b_, g)[2]}</td>'
                    f'<td class="amt">{TX(_fmt6(i, f))}</td><td>{verdict(a, i, g)[1]}</td></tr>' for r, a, b_, i, g, f in rows)
        return '<table class="tbl2 cen"><tr><th>היחס</th><th>2025</th><th>2024</th><th>מגמה</th><th>ענף</th><th>מול הענף</th></tr>' + b + '</table>'
    out = ''
    for k, (r, a, b_, i, g, f) in enumerate(rows):
        tc, ta, tt = trend(a, b_, g)
        vc, vt = verdict(a, i, g)
        if ask and n0:
            out += (f'<tr class="sc-row"><td class="sc-r">{TX(r)}</td><td class="amt b">{TX(_fmt6(a, f))}</td><td class="amt">{TX(_fmt6(b_, f))}</td>'
                    f'<td>{ST(n0 + k, ta, tag="span", cls=f"x6ar {tc}")}</td><td class="amt">{TX(_fmt6(i, f))}</td><td>{ST(n0 + k, vt, tag="span", cls=f"sc-v {vc}")}</td></tr>')
            continue
        cells = (f'<td class="sc-r">{TX(r)}</td><td class="amt b">{TX(_fmt6(a, f))}</td><td class="amt">{TX(_fmt6(b_, f))}</td>'
                 f'<td><span class="x6ar {tc}" title="{tt}">{ta}</span></td><td class="amt">{TX(_fmt6(i, f))}</td><td><span class="sc-v {vc}">{vt}</span></td>')
        out += ST(n0 + k, cells, tag='tr', cls='sc-row') if n0 else f'<tr class="sc-row">{cells}</tr>'
    c = f'<p class="sc-cap">{TX(cap)}</p>' if cap else ''
    return f'<div class="card scw"><table class="sc"><tr><th>היחס</th><th>2025</th><th>2024</th><th>מגמה</th><th>ענף</th><th>מול הענף</th></tr>{out}</table>{c}</div>'


# ---------------------------------------------------------------- six traffic lights, one per group
def LIGHTS(items, n0=1):
    """items: (icon, group, colour 'g' / 'y' / 'r', verdict, evidence). One group per click; its light comes on."""
    if MODE == 'pdf':
        w = {'g': 'ירוק', 'y': 'צהוב', 'r': 'אדום'}
        return '<table class="tbl2"><tr><th>קבוצה</th><th>רמזור</th><th>בשורה אחת</th><th>הראיות</th></tr>' + ''.join(
            f'<tr><td><b>{TX(g)}</b></td><td>{w[c]}</td><td>{TX(v)}</td><td>{TX(e)}</td></tr>' for ic, g, c, v, e in items) + '</table>'
    out = ''
    for k, (ic, g, c, v, e) in enumerate(items):
        out += ST(n0 + k, f'<div class="lt-top"><span class="lt-i">{ic}</span><b>{TX(g)}</b><span class="lt-l {c}"><i></i><i></i><i></i></span></div><div class="lt-v {c}">{TX(v)}</div><p>{TX(e)}</p>', cls=f'lt {c} pop')
    return f'<div class="lts">{out}</div>'


# ---------------------------------------------------------------- the chain of causes: one link per click
G6COL = {'liq': '#0f9d90', 'sol': '#27447f', 'eff': '#e8960c', 'prf': '#25a65f', 'ret': '#6d4df2', 'mkt': '#ff6a4d', 'act': '#5d6a86'}
G6NAME = {'liq': 'נזילות', 'sol': 'איתנות', 'eff': 'יעילות', 'prf': 'רווחיות', 'ret': 'תשואה', 'mkt': 'שוק', 'act': 'ההחלטה'}


def CHAIN(nodes, n0=1, per=4):
    """nodes: (group key, head, the evidence in numbers). Right to left, `per` to a row; an arrow leads into every link."""
    if MODE == 'pdf':
        return '<ol class="pl">' + ''.join(f'<li><b>{G6NAME[g]}: {TX(h)}.</b> {TX(t)}</li>' for g, h, t in nodes) + '</ol>'
    out = ''
    for k, (g, h, t) in enumerate(nodes):
        arr = '<span class="ch-a">←</span>' if k % per else ('<span class="ch-a x6dn">↲</span>' if k else '')
        out += ST(n0 + k, f'{arr}<div class="ch-n" style="--gc:{G6COL[g]}"><div class="ch-top"><i>{k + 1}</i><em>{G6NAME[g]}</em></div><b>{TX(h)}</b><p>{TX(t)}</p></div>', cls='ch-w pop')
    return f'<div class="chain" style="--per:{per}">{out}</div>'


# ---------------------------------------------------------------- a waterfall of amounts (from the net profit to the cash from operations)
def WF(start, effects, end, n0=1, W=1000, H=380, unit='אלפי ש״ח'):
    """start, end: (label, amount); effects: (label, change, short line). Right to left, one bar per click."""
    fm = lambda v: f'{abs(v):,.0f}'
    if MODE == 'pdf':
        return _ptable(['השלב', 'השינוי, ' + unit, 'הסכום'], [(start[0], '', fm(start[1]))] + [(l, ('+' if e >= 0 else '−') + fm(e), '') for l, e, _ in effects] + [(end[0], '', fm(end[1]))])
    vals = [start[1]]
    for _, e, _ in effects: vals.append(vals[-1] + e)
    hi = max(vals + [end[1], start[1]]) * 1.14
    base = H - 92
    Yv = lambda v: base - v / hi * (base - 46)
    k = len(effects) + 2
    cw = (W - 60) / k
    bw = min(104, cw * .62)
    cx = [W - 30 - cw * (i + .5) for i in range(k)]
    p = [f'<line x1="20" y1="{base}" x2="{W - 20}" y2="{base}" stroke="{K_INK}" stroke-width="3"/>']
    def bar(i, a, b, col, txt, lab, sub, n):
        yt, yb = Yv(max(a, b)), Yv(min(a, b))
        g = (f'<rect class="bar" x="{cx[i] - bw / 2:.1f}" y="{yt:.1f}" width="{bw:.1f}" height="{max(3, yb - yt):.1f}" rx="6" fill="{col}"/>'
             + _t5(cx[i], yt - 11, txt, 21, col) + _t5(cx[i], base + 28, lab, 18, K_INK) + _t5(cx[i], base + 51, sub, 16.5, K_MUT, 700))
        return _g5(n, g, 'an-grow')
    p.append(bar(0, 0, start[1], K_NAVY, fm(start[1]), start[0], '', n0))
    for i, (lab, e, sub) in enumerate(effects):
        a = vals[i]
        p.append(bar(i + 1, a, a + e, K_GREEN if e >= 0 else K_RED, ('+' if e >= 0 else '−') + fm(e), lab, sub, n0 + 1 + i))
        p.append(_g5(n0 + 1 + i, f'<line x1="{cx[i] - bw / 2:.1f}" y1="{Yv(a):.1f}" x2="{cx[i + 1] + bw / 2:.1f}" y2="{Yv(a):.1f}" stroke="{K_MUT}" stroke-width="2" stroke-dasharray="5 4"/>'))
    p.append(bar(k - 1, 0, end[1], K_PURPLE, fm(end[1]), end[0], '', n0 + 1 + len(effects)))
    return _svgw(''.join(p), W, H, 'x5 x6wf', 'מפל סכומים')


# ---------------------------------------------------------------- two growth rates side by side: what the company grew, and what it could finance by itself
def GAPBAR(items, n0=1, W=640, H=330, gap=None):
    """items: (label, rate, colour, sub). gap: (text, i, j) draws a bracket between bars i and j."""
    if MODE == 'pdf':
        return _ptable(['', 'שיעור'], [(l, _pc(v)) for l, v, c, s in items])
    hi = max(v for _, v, _, _ in items) * 1.25
    base = H - 74
    Yv = lambda v: base - v / hi * (base - 40)
    n = len(items)
    cw = (W - 120) / n
    cx = [W - 40 - cw * (i + .5) for i in range(n)]
    p = [f'<line x1="70" y1="{base}" x2="{W - 20}" y2="{base}" stroke="{K_INK}" stroke-width="3"/>']
    for i, (l, v, c, s) in enumerate(items):
        g = (f'<rect class="bar" x="{cx[i] - 60:.1f}" y="{Yv(v):.1f}" width="120" height="{base - Yv(v):.1f}" rx="8" fill="{c}"/>'
             + _t5(cx[i], Yv(v) - 12, _pc(v), 26, c) + _t5(cx[i], base + 28, l, 19, K_INK) + _t5(cx[i], base + 52, s, 16.5, K_MUT, 700))
        p.append(_g5(n0 + i, g, 'an-grow'))
    if gap:
        t, i, j = gap
        y1, y2 = Yv(items[i][1]), Yv(items[j][1])
        x = 60
        g = (f'<path d="M{cx[j] - 70:.1f} {y2:.1f}H{x}V{y1:.1f}H{cx[i] - 70:.1f}" fill="none" stroke="{K_RED}" stroke-width="3" stroke-dasharray="7 5"/>'
             + _t5(x + 8, (y1 + y2) / 2 + 6, t, 18, K_RED, 800, 'start'))
        p.append(_g5(n0 + n, g, 'an-draw'))
    return _svgw(''.join(p), W, H, 'x5 x6gap', 'שני שיעורי צמיחה')


# ---------------------------------------------------------------- the conclusion, built block by block
def PARA(blocks, n0=1):
    """blocks: (kind, label, text). Kinds: find, evid, alt, check. One block per click, in the order an answer is written."""
    if MODE == 'pdf':
        return '<div class="band note">' + ' '.join(f'<b>{TX(l)}:</b> {TX(t)}' for k, l, t in blocks) + '</div>'
    return '<div class="para">' + ''.join(ST(n0 + i, f'<em>{TX(l)}</em><span>{TX(t)}</span>', cls=f'pb {k} pop') for i, (k, l, t) in enumerate(blocks)) + '</div>'


# a plus sign belongs to its number, as the minus does: '+44%' stays in one left to right run (lecture 6 on; the taught decks keep the old pattern).
# A number after a Latin name, as in IFRS 16, stays with the name: isolating it turned the pair around.
import lib as _lib
_lib.NUM = re.compile(r'(?<![A-Z] )(?:(?<![^\s(>])[+−-]|(?<![\w.,/]))(?:\d{1,3}(?:,\d{3})+(?:\.\d+)?%?|\d+(?:\.\d+)*%?)')


# ---------------------------------------------------------------- how the findings of the groups explain each other (24.12.2026, from the hostile student's reading)
def LINKMAP(lanes, end, n0=1):
    """lanes: (title, [(group, headline, small line)]); end: the same kind of list, where the lanes meet. One box per click, an arrow into each."""
    if MODE == 'pdf':
        return ''.join(f'<p><b>{TX(t)}</b></p><ol class="pl">' + ''.join(f'<li><b>{TX(h)}</b> ({G6NAME.get(g, g)}): {TX(x)}</li>' for g, h, x in ns) + '</ol>' for t, ns in list(lanes) + [end])
    n, out = n0, ''
    for i, (t, ns) in enumerate(list(lanes) + [end]):
        row = ''
        for g, h, x in ns:
            row += ST(n, f'<em>{G6NAME.get(g, g)}</em><b>{TX(h)}</b><p>{TX(x)}</p>', cls='lm-n pop').replace('lm-n pop"', f'lm-n pop" style="--gc:{G6COL.get(g, "#5d6a86")}"', 1)
            n += 1
        out += f'<div class="lm-row{" end" if i == len(lanes) else ""}"><div class="lm-t">{TX(t)}</div><div class="lm-c" style="--n:{len(ns)}">{row}</div></div>'
    return f'<div class="lm">{out}</div>'


def WRITE4(rows):
    """Four blocks the student writes before seeing a model answer. rows: (kind, label, guiding question)."""
    if MODE == 'pdf':
        return '<ul class="pl">' + ''.join(f'<li><b>{TX(l)}:</b> {TX(q)}</li>' for k, l, q in rows) + '</ul>'
    return '<div class="para">' + ''.join(f'<label class="pb {k} wr4"><em>{TX(l)}</em><span><i>{TX(q)}</i><textarea rows="2" spellcheck="false" aria-label="{l}"></textarea></span></label>' for k, l, q in rows) + '</div>'


def INDSTRIP(a, b, n, maxd, W=1000, txt=''):
    """The industry's self-financed period on the very scale of CYCLE_TL above it (same x0, x1 and maxd), so the two bars compare by length."""
    if MODE == 'pdf': return ''
    x0, x1 = 46, W - 70
    X = lambda d: x0 + (x1 - x0) * d / maxd
    return ST(n, f'<svg class="x6ind" viewBox="0 0 {W} 50" dir="ltr" role="img" aria-label="מחזור המרת המזומן בענף"><rect x="{X(a):.1f}" y="3" width="{X(b) - X(a):.1f}" height="42" rx="12" fill="#dcf5e6" stroke="#107c41" stroke-width="3.5"/>'
                 f'<text x="{(X(a) + X(b)) / 2:.1f}" y="32" text-anchor="middle" font-size="22" font-weight="800" fill="#107c41" direction="rtl">{txt}</text></svg>')
