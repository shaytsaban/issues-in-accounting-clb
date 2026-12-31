# Lecture 8 on: the kit of the pencil boards (31.12.2026), ported from pen9.py of the financial analysis course. The guide is README_BOARDS8.md.
# A board takes the place of its slide. It opens on the whole question with all of its data and nothing solved; then one small move a click: first in words,
# then the pencil writes or draws. Every written sum is evaluated here. boards8.py starts with: exec(compile(R('pen8.py'), 'pen8.py', 'exec'))
import json as _pj, math, re
_bj = R('board8.js')
FW = {m.group(1): float(m.group(2)) for m in re.finditer(r"'(.)':\[([\d.]+),'M", _bj)}
NAVY, RED, GRN, GREY, AMB = '#16213a', '#d4381c', '#12804c', '#5d6880', '#a86a00'
CST = ['#5b3be0', '#0f7a6e', '#c4421f', '#1f4f8f']     # the colours of stages 1 to 4, as on the axis of the slide
PUR, TEAL, ORG, BLU, BRN = '#5b3be0', '#0b7a70', '#b83a18', '#27447f', '#7d5a00'          # ink
P_AS, P_LI, P_EQ, P_PL, P_Q = '#e4f6f3', '#fdeae3', '#e8edfc', '#fff4d6', '#f3efff'         # fills: assets, liabilities, equity, results, question
PBS = []
TM9 = {}    # terms: key -> (name, what it means, example, do not confuse, [spellings that are recognised in the words of a step])
TQ9 = {}    # equation of grow() -> the end of the question "how much ..." in the typing box; an equation that is not here has no box


def tw(t, z):
    u = z / 10
    return sum((5 if c == ' ' else FW[c] + 1.9) * u for c in t) - 1.9 * u


def nev(t):
    t = re.sub(r'([\d.,]+)%', r'(\1*0.01)', t)
    return eval(t.replace(',', '').replace('×', '*').replace('−', '-').replace('^', '**').strip(), {'__builtins__': {}})


def chk(key, t):
    """Every equality that is said or written holds, to the decimals of its result."""
    t = t.replace('−', '-').replace('×', '*')
    for m in re.finditer(r'[-(]*\d[\d,.]*%?\)*(?: +[-+*/=^] +\(*-?\d[\d,.]*%?\)*)+', t):
        if '=' not in m.group(): continue
        P_ = [p.strip().rstrip('.,') for p in m.group().rstrip('.,').split('=')]; r_ = P_[-1]
        d_ = len(r_.rstrip('%)').split('.')[1]) if '.' in r_ else 0
        tol = .5001 * 10 ** -d_ * (.01 if r_.endswith('%') else 1)
        V_ = [nev(p) for p in P_]
        assert max(V_) - min(V_) < tol, (key, m.group(), V_)


DOT = ['M-4.6 0A4.6 4.6 0 1 0 4.6 0A4.6 4.6 0 1 0 -4.6 0', 'M-2.2 0A2.2 2.2 0 1 0 2.2 0A2.2 2.2 0 1 0 -2.2 0']


class PB:
    def __init__(s, key, sid, h, story, rows, q, stg=(), ans='', terms=()):
        story = [story] if isinstance(story, str) else list(story); stg, terms = list(stg), list(terms); rows = [tuple(r) for r in rows]
        s.key, s.sid, s.h, s.story, s.rows, s.q, s.stg, s.ans, s.terms = key, sid, h, story, rows, q, stg, ans, terms
        s.steps, s.side = [], []
        s.tabs = []; s.keep, s.qm = '', []     # what stays of the story when it steps aside, and the item of the question that belongs to every stage
        s.now, s.who, s.xl = 'קוראים את הנתונים ואת מה שנדרש. אחר כך העיפרון פותר, צעד אחד בכל לחיצה.', '', None
        PBS.append(s)

    # ---- a click: what is said, which data it uses, its stage, a stop to think (q), a tip or a "what not to do" (m), and what was found (f)
    def step(s, t, u=(), k=None, q=0, m=None, f=None, tmp=0, g=()):
        d = dict(t=t, s=[], h=[], u=list(u), tmp=tmp or int(bool(m)), g=list(g))
        if k is not None: d['k'] = k
        if q: d['q'] = 1
        if m: d['m'] = m
        if f: d['f'] = f
        s.steps.append(d)
        return s

    def _h(s, L): s.steps[-1]['h'].append(L); return s
    def _s(s, L): s.steps[-1]['s'].append(L); return s
    def p(s, x, y, t, z=16, w=700, c=GREY, a='c'): return s._h(['t', round(x, 1), round(y, 1), t, z, w, c, a])
    def w(s, x, y, t, z=20, c=NAVY, a='c'): return s._h(['w', round(x, 1), round(y, 1), t, z, c, a])
    def circ(s, x, y, rx, ry, c=RED): return s._h(['c', round(x, 1), round(y, 1), round(rx, 1), round(ry, 1), c])
    def ln(s, x1, y1, x2, y2, c=NAVY, w=3, dash=0): return s._h(['l', round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1), c, w] + ([1] if dash else []))
    def arr(s, x1, y1, x2, y2, b=.15, c=RED): return s._h(['a', round(x1), round(y1), round(x2), round(y2), b, c])
    def hi(s, x, y, w, h, c='#ffd84d'): return s._h(['m', round(x), round(y), round(w), round(h), c])
    def dot(s, x, y, c=NAVY, z=1): return s._h(['d', round(x, 1), round(y, 1), z, c, DOT])
    def kp(s, grp, S=(), Hh=()):
        """Sums that stay on the board until the last step of their group."""
        d = s.steps[-1].setdefault('kp', dict(s=[], h=[])); s.steps[-1]['grp'] = grp
        d['s'] += [list(x) for x in S]; d['h'] += [list(x) for x in Hh]
        return s

    def ar(s, x1, y1, x2, y2, b=.0, c=GREY):
        """An arrow that leaves with the next click."""
        s.steps[-1].setdefault('ar', []).append(['a', round(x1), round(y1), round(x2), round(y2), b, c]); return s

    def ring(s, x, y, t, z=20, c=RED): return s.circ(x - 2.5, y - z * .5, tw(t, z) / 2 + 16, z * .6 + 8, c)
    def fly(s, row, x, y, t, c=NAVY): s.steps[-1].setdefault('fl', []).append([row, round(x, 1), round(y - 8, 1), t, c]); return s

    def sd(s, x, y, eq, caps, c=NAVY, z=20, src=None):
        """The side sum: an equation in the free corner of the chart, with a caption under every number. It leaves with the next click."""
        d = s.steps[-1].setdefault('sd', dict(s=[], h=[]))
        W_ = tw(eq, z)
        wd = max(W_ + 44, 250)
        if x - wd / 2 < 0 and ' = ' in eq:      # a narrow corner: the calculation on one line, its result on the next
            lhs, res = eq.rsplit(' = ', 1); z = max(z, 16.5); W_ = tw(lhs, z); wd = min(2 * x - 8, max(W_ + 30, 230)); chk(s.key, eq)
            assert W_ < wd - 6, (s.key, eq, W_, wd)
            d['s'].append(['r', round(x - wd / 2, 1), y - 34, round(wd, 1), 146, '#fff9e3', '#e6cf8a', 10]); d['h'].append(['w', x, y - 4, lhs, z, c, 'c'])
            s._caps(d['h'], x - W_ / 2, y + 18, lhs, caps[:-1], z)
            d['h'] += [['w', x, y + 74, '= ' + res, z + 2, c, 'c'], ['t', x, y + 97, caps[-1], 15, 800, c, 'c']]
            for i, row in (src or {}).items(): s._from(row, x - W_ / 2, y - 4, lhs, i, z, c)
            return s
        d['s'].append(['r', round(x - wd / 2, 1), y - 34, round(wd, 1), 74, '#fff9e3', '#e6cf8a', 10])
        d['h'].append(['w', x, y, eq, z, c, 'c'])
        n = len(d['h'])
        s._caps(d['h'], x - W_ / 2, y + 24, eq, caps, z)
        for i, row in (src or {}).items(): s._from(row, x - W_ / 2, y, eq, i, z, c)
        if any(q[2] > y + 30 for q in d['h'][n:]): d['s'][-1][4] = 90   # captions on two lines
        return s

    def _nums(s, eq): return [(m.start(), m.end()) for m in re.finditer(r'-?\d[\d,.]*', eq.replace('(-', '( '))]

    def _from(s, row, x0, y, eq, i, z, c):
        """Number i of the equation comes from the data: it flies from its ringed row."""
        a, e = s._nums(eq)[i]
        s.fly(row, x0 + (tw(eq[:a], z) + tw(eq[:e], z)) / 2, y, eq[a:e], c)

    def grow(s, x, y, eq, caps, how, z=20, c=NAVY, k=None, f=None):
        """An equation that stays, written one number a click: how = [(what is said, data rows, how many numbers)]. The ring closes on the result."""
        eq = eq.replace('= ', '=  '); N, C, a0, i = s._nums(eq), [], 0, 0
        s._caps(C, x, y + 23, eq, caps, z)
        b0 = len(s.steps)
        assert len(C) == len(N) == sum((h + (1,))[2] for h in how), (s.key, eq)
        for j, h in enumerate(how):
            n = (h + (1,))[2]
            s.step(h[0], h[1], k=k if j == 0 else None, f=f if j == len(how) - 1 else None)
            e = N[i + n - 1][1]; e += eq[e:e + 1] == '%'; seg = eq[a0:e]; a = a0 + len(seg) - len(seg.lstrip())
            s._h(['w', round(x + tw(eq[:a], z), 1), y, seg.strip(), z, c, 'l'])
            s.steps[-1]['h'] += C[i:i + n]
            if h[1]: s._from(h[1][0], x, y, eq, i, z, c)
            a0, i = e, i + n
        s._ans(y)
        res = eq.rsplit('= ', 1)[1].strip()
        # the result can be typed before the first click of the equation: the hint is the same equation in words
        lhs, cp = eq.rsplit('=', 1)[0], iter(caps)
        wd = re.sub(r'\(?-?\d[\d,.]*%?\)?', lambda m: next(cp), lhs).strip()
        if eq.replace('=  ', '= ') in TQ9: s.steps[b0].setdefault('ty', dict(q='כמה '.replace('כ', 'בכ' if TQ9[eq.replace('=  ', '= ')][0] == '@' else 'כ', 1) + TQ9[eq.replace('=  ', '= ')].lstrip('@'), v=res, n=len(how), h=wd))
        return s.ring(x + tw(eq, z) - tw(res, z) / 2, y, res, z)

    def _caps(s, L, x0, y, eq, caps, z, cz=15.2):
        """Captions, one under every number of eq that starts at x0; neighbours that are close go down by one line."""
        pos = [(m.start(), m.end()) for m in re.finditer(r'-?\d[\d,.]*', eq.replace('(-', '( '))]
        last = [-1e9, -1e9]
        for (a, b), c in zip(pos, caps):
            if not c: continue
            mid = x0 + tw(eq[:a] + eq[a:b], z) - tw(eq[a:b], z) / 2
            half = len(c) * cz * .27
            r = 0 if mid - half > last[0] + 3 else 1
            last[r] = mid + half
            L.append(['t', round(mid, 1), round(y + r * (cz + 2.5), 1), c, cz, 700, GREY, 'c'])

    def eqn(s, x, y, eq, caps, z=20, c=NAVY, ring=True):
        """An equation that stays: written left to right from x, captions under the numbers, a ring on the result."""
        if ring: eq = eq.replace('= ', '=  ')   # room for the ring
        s._h(['w', x, y, eq, z, c, 'l'])
        s._caps(s.steps[-1]['h'], x, y + 23, eq, caps, z)
        s._ans(y)
        if ring:
            r = eq.rsplit('= ', 1)[1].strip()
            s.ring(x + tw(eq, z) - tw(r, z) / 2, y, r, z)
        return s

    def _ans(s, y):
        """The answer to an item of the WANT list: its question mark leaves."""
        for k, v in getattr(s, 'want', {}).items():
            if 26 <= y - v <= 44: s.steps[-1]['un'] = k

    def gag(s, x, y, sc, c, paths, lines, tx, ty, z=17):
        """A small cartoon after an effort: drawn last, gone with the next click."""
        d = s.steps[-1].setdefault('d', [])
        d.append(['d', x, y, sc, c, paths])
        for i, l in enumerate(lines): d.append(['t', tx, ty + i * z * 1.3, l, z, 800, NAVY, 'c'])
        return s

    # ---- flowcharts (31.12.2026): a box (r), a question (d) or an end (e) around (x, y); the pencil draws the frame and then writes in it
    def node(s, kind, x, y, w, h, t, c=NAVY, z=18, fill='#ffffff', tc=None):
        L = [t] if isinstance(t, str) else list(t)
        x0, y0, x1, y1 = x - w / 2, y - h / 2, x + w / 2, y + h / 2; k = (int(x * 7 + y * 13) % 5 - 2) * .6
        if kind == 'd':
            s._s(['y', [[x, y0], [x1, y], [x, y1], [x0, y]], fill]); P = [f'M{x + k:.1f} {y0:.1f}Q{(x + x1) / 2 + 2:.1f} {(y0 + y) / 2 - 2 + k:.1f} {x1:.1f} {y:.1f}Q{(x + x1) / 2 + k:.1f} {(y1 + y) / 2 + 2:.1f} {x:.1f} {y1:.1f}Q{(x + x0) / 2 - 2:.1f} {(y1 + y) / 2 + k:.1f} {x0:.1f} {y:.1f}Q{(x + x0) / 2:.1f} {(y0 + y) / 2 - 2:.1f} {x + 4:.1f} {y0 - 3:.1f}']
            lim = lambda i: w * (1 - abs((i - (len(L) - 1) / 2) * z * 1.3) / (h / 2)) - 14
        else:
            r = h / 2 if kind == 'e' else 7
            s._s(['r', round(x0, 1), round(y0, 1), w, h, fill, 'none', r])
            P = [f'M{x0 + r:.1f} {y0 + k:.1f}Q{x:.1f} {y0 - 2 + k:.1f} {x1 - r:.1f} {y0:.1f}Q{x1 + 1:.1f} {y0:.1f} {x1:.1f} {y0 + r:.1f}Q{x1 + 1.5 + k:.1f} {y:.1f} {x1:.1f} {y1 - r:.1f}Q{x1:.1f} {y1 + 1:.1f} {x1 - r:.1f} {y1:.1f}Q{x:.1f} {y1 + 2 - k:.1f} {x0 + r:.1f} {y1:.1f}Q{x0 - 1:.1f} {y1:.1f} {x0:.1f} {y1 - r:.1f}Q{x0 - 1.5:.1f} {y:.1f} {x0:.1f} {y0 + r:.1f}Q{x0:.1f} {y0 - 1:.1f} {x0 + r + 5:.1f} {y0 - 1:.1f}']
            lim = lambda i: w - 12
        s._h(['d', 0, 0, 1, c, P])
        ph = z * 1.42 if kind == 'd' or len(L) == 1 else max(z * 1.42, min(z * 1.68, (h - z - 8) / (len(L) - 1)))   # lines of a box: apart, also under a letter that goes below the line
        for i, l in enumerate(L):
            q = z
            while tw(l, q) > lim(i) and q > 11: q -= .5
            assert tw(l, q) <= lim(i) + 1, (s.key, l, tw(l, q), lim(i))
            s._h(['w', round(x, 1), round(y + z * .5 + (i - (len(L) - 1) / 2) * ph, 1), l, q, tc or c, 'c'])
        return s

    def ask(s, *ok, hint='', half=(), no=()):
        """The answer to this stop question, typed: words that are accepted (a set of roots, all of them in the answer), or nothing for an open answer."""
        s.steps[-1]['tq'] = dict(ok=[list(x) if isinstance(x, (tuple, list)) else [x] for x in ok], h=hint, half=list(half), no=list(no)); return s

    def typed(s, q, v, h):
        """This one click writes a result that can be typed first."""
        s.steps[-1]['ty'] = dict(q='כמה ' + q, v=v, n=1, h=h); return s

    def lab(s, x, y, t, c=GREY, z=15): return s.p(x, y, t, z, 800, c)
    def page(s): s.steps[-1]['pg'] = 1; return s
    def comic(s, svg): s.steps[-1].setdefault('cx', []).append(svg); return s

    def dfn(s, k):
        """The definition card of a term of TM9."""
        return s.card('dfn', TM9[k][0], f'<p><b>{TX(TM9[k][1])}</b></p><p class="ex">{TX("לדוגמה: " + TM9[k][2])}</p><p class="ex">{TX("לא לבלבל: " + TM9[k][3])}</p>')

    def card(s, k, title, html):
        ic = dict(dfn='📖', say='🙋', rem='🔔', mix='⚠️', tip='💡', sum='📌', **{'not': '🚫'})[k]
        s.side.append(dict(k=k, at=len(s.steps), t=f'{ic} {title}', b=html if html.startswith('<') else f'<p>{TX(html)}</p>'))
        return s


def _hits(t, keys):
    used, out = [], {}
    for w_, k_ in sorted(((w_, k_) for k_ in keys for w_ in TM9[k_][4]), key=lambda x: -len(x[0])):
        for m in re.finditer(r'(?<![א-תA-Za-z])[והבלכמש]?-?(' + re.escape(w_) + ')(?![א-תA-Za-z])', t):
            a_, z_ = m.span(1)
            if any(a_ < y_ and z_ > x_ for x_, y_ in used): continue
            used.append((a_, z_)); out.setdefault(k_, (a_, z_))
    return out


def boxes(L):
    for x in L:
        if x[0] == 'w': w_, z_, x_, y_, a_, s_ = tw(x[3], x[4]), x[4], x[1], x[2], x[6], x[3]
        elif x[0] in 'pt': w_, z_, x_, y_, a_, s_ = len(x[3]) * x[4] * .5, x[4], x[1], x[2], x[7], x[3]
        else: continue
        l_ = x_ - w_ if a_ == 'r' else x_ - w_ / 2 if a_ == 'c' else x_
        yield (l_, y_ - z_ * .95, l_ + w_, y_ + z_ * .12, s_, x[0])


def BOARDS():
    """Checks, terms, and the export to the deck."""
    out, bad = {}, []
    dup = [b.key for b in PBS if [x.key for x in PBS].count(b.key) > 1]; assert not dup, ('two boards with one key', dup)
    want = [x['bk'] for x in SL if x.get('bk')]; assert len(want) == len(set(want)), ('one board on two slides', want)
    for k_ in want:
        if k_ not in [b.key for b in PBS]: print('  no board yet for bk =', k_, '- the plain slide is shown')
    for b in PBS:
        sl = next((x for x in SL if x.get('bk') == b.key), None) or next((x for x in SL if b.sid and x['id'] == b.sid and not x.get('bk')), None)
        if sl is None: print('  no slide for the board', b.key, '- it is left out'); continue
        assert b.steps, (b.key, 'a board without steps')
        for k_ in b.terms: assert k_ in TM9, (b.key, 'a term that is not in TM9', k_)
        if b.xl: assert b.xl in [x['id'] for x in SL], (b.key, 'xl is not the id of a slide', b.xl)
        ids = {'Q': 0, **{r[0]: i + 1 for i, r in enumerate(b.rows)}}
        keys = b.terms
        mk = lambda t: TX(t)
        prev, acc, keep = [], [], []
        known = set(re.findall(r'\d[\d,.]*\d|\d', ' '.join([' '.join(map(str, r_[1:])) + ' ' + r_[0] for r_ in b.rows] + list(b.story) + [q_[1] for q_ in b.q])))
        ends = {st['grp']: i + 1 for i, st in enumerate(b.steps) if st.get('grp')}
        for i, st in enumerate(b.steps):
            if st.get('q') and 'tq' in st: assert i + 1 < len(b.steps), (b.key, i + 1, 'a question needs a next step with its answer'); o_ = b.steps[i + 1].get('ty'); b.steps[i + 1]['ty'] = dict(n=1, o=1, **st.pop('tq'), **(dict(nx=o_) if o_ else {}))
        for st in b.steps:
            for y_ in (st.get('ty'), st.get('ty', {}).get('nx')):
                if y_: y_.update({k_: TX(y_[k_]) for k_ in ('q', 'h') if y_.get(k_)})
        for i, st in enumerate(b.steps):
            chk((b.key, i + 1), re.sub(r'[$]', '', st['t']))
            pl = re.sub('<[^>]+>|[$]', '', st['t'])
            g = [keys.index(k) for k, _ in sorted(_hits(pl, keys).items(), key=lambda x: x[1][0])]
            st['g'] = g or prev
            if not g and prev: st['gp'] = 1
            prev = st['g']
            for x in st['h'] + st.get('sd', {}).get('h', []) + st.get('d', []) + st.get('ex', []) + st.get('kp', {}).get('h', []):
                if x[0] == 'w':
                    chk((b.key, i + 1), x[3])
                    for c in x[3]: assert c == ' ' or c in FW, (b.key, i + 1, c, x[3])
            for u in st['u']: assert u in ids, (b.key, i + 1, u)
            st['u'] = [ids[u] for u in st['u']]
            if 'fl' in st: st['fl'] = [[q[0] if isinstance(q[0], int) else ids[q[0]]] + q[1:] for q in st['fl']]
            assert len(pl) < 150, (b.key, i + 1, len(pl), pl)
            # a result that this click writes is hidden in the words until the pencil has written its calculation
            wr = {m_ for x in st['h'] + st.get('sd', {}).get('h', []) + st.get('kp', {}).get('h', []) if x[0] == 'w' for m_ in re.findall(r'\d[\d,.]*', x[3])[-1:]}
            if not st.get('q'):
                st['t'] = ''.join(z_ if z_.startswith('<') else re.sub(r'\d[\d,.]*\d|\d', lambda m_: f'<u class="rz">{m_.group()}</u>' if m_.group() in wr - known and len(m_.group()) > 3 else m_.group(), z_) for z_ in re.split(r'(<span class="xlf".*?</span>|<[^>]+>)', st['t']))
            known |= wr | set(re.findall(r'\d[\d,.]*\d|\d', pl))
            st['t'] = TX(st['t'])
            # what is written may not stand on what is already there
            if i and b.steps[i - 1]['tmp']: acc = [a for a in acc if a[6] != i - 1]
            if st.get('pg'): acc, keep = [], []
            if 'kp' in st: st['kp']['tl'] = ends[st['grp']]
            keep = [k_ for k_ in keep if i + 1 <= k_[7]]
            now = [(q, 'kp') for q in boxes(st.get('kp', {}).get('h', []))] + [(q, 'h') for q in boxes(st['h'])] + [(q, 'sd') for q in boxes(st.get('sd', {}).get('h', []))] + [(q, 'd') for q in boxes(st.get('d', []) + st.get('ex', []))]
            for q, kd in now:
                if q[0] < -13 or q[2] > 879 or q[1] < 0 or q[3] > 579: bad.append(f'{b.key}:{i + 1} outside {[round(v) for v in q[:4]]} {q[4]}')
                for a in acc + keep:
                    if min(q[2], a[2]) - max(q[0], a[0]) > 2 and min(q[3], a[3]) - max(q[1], a[1]) > 2: bad.append(f'{b.key}:{i + 1} "{q[4]}" on "{a[4]}" ({a[6] + 1})')
                acc.append(q + (i,))
            keep += [q + (i, st['kp']['tl']) for q, kd in now if kd == 'kp']
            st.pop('grp', None)
            acc = [a for a in acc if a[6] != i or a[:6] in [q[:6] for q, kd in now if kd == 'h']]
        # the data: a row with several values goes to a table with a column for each (b.tabs: heading and names of rows); the others are a list, in two columns when it is long
        R_ = {r[0]: r for r in b.rows}; T_ = [(hd, [R_[n_] for n_ in nm]) for hd, nm in b.tabs]; in_ = {n_ for _, nm in b.tabs for n_ in nm}; L_ = [r for r in b.rows if r[0] not in in_]
        def tab(m):
            at = lambda r: f' data-d="{ids[r[0]]}"' if m else ''
            o = ''.join('<table class="bdtb"><tr>' + ''.join(f'<th>{TX(h_)}</th>' for h_ in hd) + '</tr>' + ''.join(f'<tr{at(r)}><td>{TX(r[0])}</td>' + ''.join(f'<td><b>{TX(str(v))}</b></td>' for v in r[1:]) + '</tr>' for r in rs) + '</table>' for hd, rs in T_)
            two = f' two" style="--n:{(len(L_) + 1) // 2}' if len(L_) > (5 if T_ else 11) else ''
            return o + (f'<div class="bdt{two}">' + ''.join(f'<div{at(r)}><span>{TX(r[0])}</span><b>{TX(str(r[1]))}</b></div>' for r in L_) + '</div>' if L_ else '')
        st_ = ''.join(f'<p class="sty">{TX(x)}</p>' for x in b.story)
        qh = lambda m: ''.join(f'<p class="qq"{" data-d=" + chr(34) + "0" + chr(34) if m else ""}>{f"<b>{l}.</b> " if l else ""}{TX(q)}</p>' for l, q in b.q)
        big = (f'<div class="bgr"><h5>📋 הנתונים</h5>{st_}{tab(0)}</div><div class="bgl"><h5>❓ מה נדרש</h5>{qh(0)}<div class="nw"><b>מה עושים עכשיו?</b> {TX(b.now)}</div></div>')
        data = f'<h5><button class="fl" data-k="full">השאלה המלאה</button>📋 השאלה והנתונים</h5>{st_}{f"<p class={chr(34)}kp{chr(34)}>{TX(b.keep)}</p>" if b.keep else ""}{tab(1)}{qh(1)}' + (f'<p class="an">✔ {TX(b.ans)}</p>' if b.ans else '')
        out[b.key] = dict(h=b.h, q=b.who, xl=b.xl, v=[880, 580], base=[], steps=b.steps, side=b.side, big=big, data=data, t0='', stg=b.stg, qm=b.qm,
                          g=[dict(n=TM9[k][0], w='', d=TX(TM9[k][1]), e=TX(TM9[k][2]), m=TX(TM9[k][3])) for k in keys])
        sl['bk'], sl['pre'] = b.key, f'<button class="bdb" data-bd="{b.key}" data-pen="1">✏️ חזרה ללוח העיפרון</button>'
    print('boards', len(out), 'clicks', {b.key: len(b.steps) for b in PBS if b.key in out}, 'overlaps', len(bad))
    for x in bad: print('  ', x)
    if not out: return ''
    t = _pj.dumps(out, ensure_ascii=False)
    for c in '—־–…': assert c not in t, (c, t[t.index(c) - 60:t.index(c) + 20])
    return '<script>window.BD=' + t.replace('</', '<\\/') + ';</script>\n<script>\n' + _bj + '</script>\n'
