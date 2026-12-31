# Visuals of lecture 8 (discounted cash flow). Executed for LESSON >= 8 only, so the taught decks rebuild unchanged.
LV_TEXT = {1: 'איזו שורה נכנסת לטבלת התזרים, ובאיזה סימן',
           2: 'חישוב אחד בגיליון קצר: ערך נוכחי, מס, ערך שייר',
           3: 'טבלת תזרים מלאה, כולל הון חוזר ופחת',
           4: 'מתחזית ועד שווי ההון העצמי, בגיליון אחד',
           5: 'מתקנים תחזית של החברה, ושופטים כמה אפשר לסמוך על התוצאה'}


def TLINE(flows, n0=1, W=1000, H=330, unit='אלפי ש״ח', pv=None):
    """A time axis, today on the left. flows: (year label, amount). pv: what each amount is worth today, written on the arc that brings it back."""
    if MODE == 'pdf':
        rows = [(l, f'{a:,.0f}') + ((f'{pv[i]:,.0f}',) if pv else ()) for i, (l, a) in enumerate(flows)]
        return _ptable(['מתי', 'הסכום, ' + unit] + (['שווה היום'] if pv else []), rows)
    k = len(flows)
    base, x0 = H - 62, 90
    step = (W - 80 - x0) / k
    p = [f'<line x1="{x0 - 30}" y1="{base}" x2="{W - 30}" y2="{base}" stroke="{K_INK}" stroke-width="4"/><circle cx="{x0}" cy="{base}" r="9" fill="{K_ORANGE}"/>' + _t5(x0, base + 36, 'היום', 21, K_ORANGE)]
    for i, (l, a) in enumerate(flows):
        x = x0 + step * (i + 1)
        p.append(_g5(n0, f'<line x1="{x:.0f}" y1="{base - 9}" x2="{x:.0f}" y2="{base + 9}" stroke="{K_INK}" stroke-width="4"/>' + _t5(x, base + 36, l, 20, K_INK) + _t5(x, base - 22, f'{a:,.0f}', 26, K_TEAL)))
        if pv:
            top = base - 62 - 56 * (i + 1) if k > 1 else base - 150
            p.append(_g5(n0 + 1 + i, f'<path d="M{x:.0f} {base - 50} C{x:.0f} {top - 10} {x0} {top - 10} {x0} {base - 16}" fill="none" stroke="{K_NAVY}" stroke-width="3.5" stroke-dasharray="9 7"/><path d="M{x0 - 9} {base - 32}l9 16l9 -16" fill="none" stroke="{K_NAVY}" stroke-width="3.5"/>'
                         + _t5((x + x0) / 2, top + (12 if k > 1 else 4), f'{pv[i]:,.0f}', 26, K_NAVY)))
    return _svgw(''.join(p), W, H, 'x5 x8tl', 'ציר זמן: מתי מתקבל כל סכום')


def TVBARS(vals, n0=1, W=1000, H=340, y0=2026):
    """The forecast years as columns, and after them paler and paler ones with an arrow: the years nobody lists one by one."""
    if MODE == 'pdf':
        return _ptable(['שנה', 'תזרים חופשי'], [(str(y0 + i), f'{v:,.0f}') for i, v in enumerate(vals)] + [('2031 והלאה', 'ערך השייר')])
    hi = max(vals) * 1.42
    base = H - 50
    cw = (W - 40) / 10
    p = [f'<line x1="20" y1="{base}" x2="{W - 14}" y2="{base}" stroke="{K_INK}" stroke-width="4"/><path d="M{W - 30} {base - 11}l18 11l-18 11" fill="none" stroke="{K_INK}" stroke-width="4"/>']
    for i, v in enumerate(vals):
        x = 28 + cw * i
        h = v / hi * (base - 24)
        p.append(_g5(n0, f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{cw - 16:.0f}" height="{h:.0f}" rx="7" fill="{K_TEAL}"/>' + _t5(x + cw / 2 - 8, base - h - 8, f'{v:,.0f}', 17.5, '#0b7a70') + _t5(x + cw / 2 - 8, base + 30, str(y0 + i), 20)))
    g = ''
    for j in range(5):
        x = 28 + cw * (5 + j)
        h = vals[-1] * 1.02 ** (j + 1) / hi * (base - 24)
        g += f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{cw - 16:.0f}" height="{h:.0f}" rx="7" fill="{K_ORANGE}" opacity="{.62 - .11 * j:.2f}"/>' + (_t5(x + cw / 2 - 8, base + 30, str(y0 + 5 + j), 20, K_MUT) if j < 4 else _t5(x + cw / 2 - 8, base + 30, 'והלאה', 20, K_MUT))
    p.append(_g5(n0 + 1, g + _t5(W - 12, 24, 'ערך השייר: כל השנים האלה, במספר אחד', 21, '#b83a18', 800, 'end')))
    return _svgw(''.join(p), W, H, 'x5 x8tv', 'שנות התחזית, ואחריהן ערך השייר')


def SHARE2(a, b, la, lb, n0=1, W=1000, H=190):
    """One bar in two parts: how much of the value comes from the forecast years and how much from after them."""
    if MODE == 'pdf':
        return _ptable(['הרכיב', 'אלפי ש״ח', 'חלק'], [(la, f'{a:,.0f}', f'{a / (a + b):.0%}'), (lb, f'{b:,.0f}', f'{b / (a + b):.0%}')])
    w = (W - 40) * a / (a + b)
    return _svgw(_g5(n0, f'<rect x="{W - 20 - w:.0f}" y="50" width="{w - 4:.0f}" height="96" rx="12" fill="{K_TEAL}"/>' + _t5(W - 20 - w / 2, 36, la, 21) + _t5(W - 20 - w / 2, 92, f'{a:,.0f}', 27, '#fff') + _t5(W - 20 - w / 2, 126, f'{a / (a + b):.0%}', 24, '#fff'))
                 + _g5(n0 + 1, f'<rect x="20" y="50" width="{W - 40 - w:.0f}" height="96" rx="12" fill="{K_ORANGE}"/>' + _t5(20 + (W - 40 - w) / 2, 36, lb, 21) + _t5(20 + (W - 40 - w) / 2, 92, f'{b:,.0f}', 27, '#fff') + _t5(20 + (W - 40 - w) / 2, 126, f'{b / (a + b):.0%}', 24, '#fff')), W, H, 'x5 x8sh', 'חלק השווי שמגיע מכל תקופה')


# ---------------------------------------------------------------- cartoons, drawn for this lecture
_ink = lambda d, w=4, f='none', c='#1b2d55': f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
_face = lambda x, y, r, skin='#ffd9b8', smile=1: (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{skin}" stroke="#1b2d55" stroke-width="4"/><circle cx="{x - r * .35:.0f}" cy="{y - r * .12:.0f}" r="4" fill="#1b2d55"/><circle cx="{x + r * .35:.0f}" cy="{y - r * .12:.0f}" r="4" fill="#1b2d55"/>'
                                                  + _ink(f'M{x - r * .4:.0f} {y + r * .32:.0f}q{r * .4:.0f} {(r * .38 if smile else -r * .3):.0f} {r * .8:.0f} 0'))


def COMIC_SAFE():
    """Profit is not cash: a proud manager with a large profit sign, beside an empty safe with a moth, and a buyer who looks inside."""
    s = '<rect x="6" y="6" width="548" height="448" rx="22" fill="#fffdf6" stroke="#1b2d55" stroke-width="5"/>' + _ink('M20 404q130 -8 260 0t256 -4', 4)
    # the manager and the sign
    s += _ink('M118 238q-36 10 -40 166M118 238q40 8 44 166M92 262l-34 -74M144 262l40 -70', 5) + '<path d="M84 250q34 -22 70 0l10 100h-90z" fill="#7fe3d6" stroke="#1b2d55" stroke-width="4"/>' + _face(118, 204, 34)
    s += _ink('M88 186q28 -34 62 -4', 6, c='#7a4a1c')
    s += '<g transform="rotate(-4 124 100)"><rect x="28" y="44" width="206" height="104" rx="12" fill="#fff0c2" stroke="#1b2d55" stroke-width="5"/>' + _t5(131, 84, 'רווח תפעולי', 27, '#1b2d55') + _t5(131, 130, '8,000', 42, '#c4421f') + '</g>'
    # the safe
    s += '<rect x="312" y="206" width="150" height="172" rx="12" fill="#c9d3ea" stroke="#1b2d55" stroke-width="5"/><rect x="330" y="224" width="114" height="136" rx="6" fill="#22335c"/>' + _ink('M462 210l44 -22v168l-44 20', 5, '#aebde0') + '<circle cx="486" cy="274" r="11" fill="#fff" stroke="#1b2d55" stroke-width="4"/>' + _ink('M332 378v20M442 378v20', 7)
    s += _ink('M330 224q34 10 46 0M330 246q30 6 66 -22M330 270q44 -4 90 -46M348 226q-2 24 -18 46', 1.8, c='#c9d3ea')
    s += '<g>' + _ink('M392 300q-20 -26 -30 -6q-2 18 30 12q32 6 30 -12q-10 -20 -30 6z', 3, '#e9dcc3') + _ink('M392 296v18M388 294l-6 -10M396 294l6 -10', 3) + '</g>'
    # the buyer
    s += _t5(430, 92, 'יפה מאוד.', 25) + _t5(430, 124, 'ואיפה הכסף?', 27, '#c4421f') + _ink('M330 58h200q14 0 14 14v62q0 14 -14 14h-96l-26 30l2 -30h-80q-14 0 -14 -14v-62q0 -14 14 -14z', 4)
    s += _ink('M268 288q-22 20 -20 114M268 288q22 26 18 114M270 306l38 -14', 5) + '<path d="M246 292q22 -14 44 0l6 74h-56z" fill="#ff9d85" stroke="#1b2d55" stroke-width="4"/>' + _face(270, 254, 28, '#e8b98d', 0) + '<circle cx="322" cy="284" r="19" fill="#dff4ff" fill-opacity=".75" stroke="#1b2d55" stroke-width="5"/>' + _ink('M308 298l-14 16', 7)
    return f'<svg class="x8com" viewBox="0 0 560 460" dir="ltr" role="img" aria-label="מנהל גאה מחזיק שלט רווח תפעולי 8,000, ולידו כספת ריקה. הקונה שואל: ואיפה הכסף?">{s}</svg>'


def COMIC_TAIL():
    """The tail wags the dog: a small dog, five years long, and an enormous tail that shakes it."""
    s = '<rect x="6" y="6" width="608" height="318" rx="22" fill="#fffdf6" stroke="#1b2d55" stroke-width="5"/>' + _ink('M20 284q150 -8 300 0t280 -4', 4)
    s += _ink('M196 196C300 60 330 40 420 44C540 50 596 130 560 196C536 238 470 224 474 178C476 140 420 132 380 160C320 200 270 236 206 232Z', 5, '#ffcf9e') + _t5(444, 98, 'ערך השייר', 34, '#b83a18') + _t5(400, 134, 'כל השנים שאחרי', 20)
    s += _ink('M92 190q50 -20 116 4q14 24 0 48q-60 16 -118 0q-14 -28 2 -52z', 5, '#ffcf9e') + _ink('M104 240v40M126 244v36M176 244v36M198 240v40', 7)
    s += _ink('M52 146q34 -26 62 2q14 26 -8 46q-34 16 -60 -6q-12 -22 6 -42z', 5, '#ffcf9e') + _ink('M58 148q-20 0 -20 34q12 4 22 -14M106 146q18 -4 24 28q-12 6 -22 -12', 4, '#c98f55') + '<circle cx="72" cy="164" r="5" fill="#1b2d55"/><circle cx="94" cy="164" r="5" fill="#1b2d55"/><ellipse cx="82" cy="180" rx="8" ry="6" fill="#1b2d55"/>' + _ink('M74 194q8 -8 18 0', 3)
    s += _t5(150, 220, '5 שנים', 20) + _ink('M66 122q-6 -12 2 -22M88 118q0 -14 8 -20M196 170q8 -12 4 -24M216 176q12 -8 12 -22', 3.5, c='#c4421f')
    return f'<svg class="x8com" viewBox="0 0 620 330" dir="ltr" role="img" aria-label="כלב קטן, חמש שנות תחזית, וזנב ענק שמנענע אותו: ערך השייר">{s}</svg>'
