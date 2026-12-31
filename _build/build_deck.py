# Lesson deck. Run: python3 build_deck.py 1  (or 2)  ->  ../lectures/lecture-N/presentation.html
import os, re, json, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
R = lambda f: open(os.path.join(H, f), encoding='utf8').read()
MODE = 'deck'
LESSON = int(sys.argv[1]) if len(sys.argv) > 1 else 1
exec(R('content_a.py'))

HEAD = f'{COURSE} · הרצאה {LESSON}' + (f' · {LMETA["date"]}' if LMETA['date'] else '')


def render(s, total):
    k = s['kind']
    if k == 'title':
        if LMETA.get('hook'):   # from lecture 8: the deck opens on a question of its story, beside a cartoon
            return (f'<section class="slide dark s1 on" id="s-title" data-title="פתיחה"><div class="hk8"><div class="tx"><div class="kick" style="color:#ffb199"><span>{TX(HEAD)}{" · טיוטה" if LMETA.get("draft") else ""}</span></div>'
                    + HOOK8 + f'<p class="by"><b style="color:#fff">ד״ר שי צבאן</b> · {INST} · {SEM}</p></div><div class="pic">{COMIC_SAFE()}</div></div></section>')
        chips = (['טיוטה'] if LMETA.get('draft') else []) + [f'{NX} גיליונות Excel חיים בתוך השקפים'] + ([f'{NSV} תרגילים עם רמזים'] if NSV else []) + [f'{NMC} שאלות רב ברירה', LMETA['chip']]
        return (f'<section class="slide dark s1 on" id="s-title" data-title="פתיחה">'
                '<div class="orb" style="width:320px;height:320px;background:radial-gradient(circle at 30% 30%,#58e0cf,#0f9d90 60%,transparent 72%);left:-90px;top:-70px"></div>'
                '<div class="orb" style="width:180px;height:180px;background:radial-gradient(circle at 30% 30%,#ffd37a,#e8960c 60%,transparent 72%);left:230px;bottom:90px;animation-delay:-3s"></div>'
                '<div style="position:absolute;right:70px;top:84px;width:960px">'
                f'<div class="kick" style="color:#ffb199"><span>{TX(HEAD)}</span></div>'
                f'<h1><span>{LMETA["h1"][0]}</span> <span style="color:#7fe3d6">{LMETA["h1"][1]}</span></h1>'
                '<p class="sub" style="margin-top:20px;font-size:27px;color:#c8d4f2">' + TX(LMETA['sub']) + '</p>'
                '<div class="chipbar" style="margin-top:24px">' + ''.join(f'<span class="chip">{TX(c)}</span>' for c in chips) + '</div></div>'
                f'<div style="position:absolute;right:70px;bottom:58px;font-size:22px;color:#c8d4f2"><b style="color:#fff">ד״ר שי צבאן</b> · {INST} · {SEM}</div></section>')
    if k == 'end':
        return ('<section class="slide dark s1" id="s-end" data-title="סיום"><div style="position:relative;max-width:980px;margin-top:110px">'
                f'<div class="kick" style="color:#ffb199">סוף הרצאה {LESSON}</div>'
                f'<h1 style="font-size:60px">בהרצאה הבאה: <span style="color:#7fe3d6">{LMETA["next_h"]}</span></h1>'
                '<p class="sub" style="font-size:25px;margin-top:20px;color:#c8d4f2;max-width:940px">' + TX(LMETA['next_t']) + '</p>'
                '<p class="sub" style="font-size:22px;margin-top:26px;color:#c8d4f2">פניות רק במייל: <span dir="ltr">shay.tsaban@gmail.com</span>. חובה לרשום את שם המוסד ואת שם הקורס.</p></div></section>')
    if k == 'opener':
        n = s['part']
        when = f'לתרגול עצמי · כ-{s["mins"]} דקות' if s.get('self') else f'כ-{s["mins"]} דקות'
        note = f'<div class="pd-note">{TX(s["note"])}</div>' if s.get('note') else ''
        if s.get('lv'): note += f'<div class="pd-note">{CLIMB(s["lv"], sm=True)}</div>'   # lecture 6 on: the effort climb
        return (f'<section class="slide dark pd" id="{s["id"]}" data-title="{s["title"]}" style="--pc:#7fe3d6"><div class="pd-num">{n}</div><div class="pd-in">'
                f'<div class="kick" style="color:#ffb199"><span>חלק <span class="n">{n}</span> מתוך <span class="n">{total}</span> · {TX(when)}</span></div><div class="pd-h">{s["h"]}</div><div class="pd-q">{TX(s["q"])}</div>{note}'
                f'<div class="pd-cols"><div class="pd-box"><b>מה נעשה בחלק הזה</b><ul>{"".join("<li>" + TX(x) + "</li>" for x in s["learn"])}</ul></div></div></div></section>')
    kick = f'<div class="kick"><span>{TX(s["kick"])}</span>{EFFBAR(s["lv"]) if s.get("lv") else ""}</div>' if s.get('kick') else ''   # lecture 6 on: the effort meter
    body = s['body']
    # Shay, 2026-11-24: no empty halves. From lecture 3 the body of a content slide (not a live sheet) is scaled to fill the free height (autofit.js).
    if LMETA.get('autofit') and 'qslide' not in s['cls'] and 'act xlq' not in body:
        body = f'<div class="afit">{body}</div>'
    bk = f' data-bk="{s["bk"]}"' if s.get('pre') else ''   # lecture 8 on: the pencil board that stands in place of this slide (boards8.py)
    return f'<section class="slide {s["cls"]}" id="{s["id"]}" data-title="{re.sub("<[^>]+>", "", s["title"])}"{bk}>{s.get("pre", "")}{kick}<h2>{TX(s["h"])}</h2>{body}</section>'


BDJS = ''
if LESSON >= 8 and os.path.exists(os.path.join(H, 'boards8.py')):   # lecture 8 on: the pencil boards. Their names stay apart from the names of the build
    _bn = dict(globals()); exec(compile(R('boards8.py'), 'boards8.py', 'exec'), _bn); BDJS = _bn['BOARDS']()
NMC = sum(s['body'].count('class="mc"') for s in SL)
NX = sum(s['body'].count('act xlq') for s in SL)
NSV = sum(s['body'].count('act sv') for s in SL)
slides_html = '\n'.join(render(s, TOTAL_PARTS) for s in SL)
fonts = R('shell/fonts.css')
base = R('shell/base.css')
tail = R('shell/tail.html')
# the glossary of a lesson holds the terms its slides use
_used = set(re.findall(r'data-t="(\w+)"', slides_html))
gj = json.dumps({k: {f: (TX(FXW(v)) if f != 'en' else v) for f, v in g.items()} for k, g in G.items() if k in _used}, ensure_ascii=False)
js = f'const COURSE={json.dumps(COURSE, ensure_ascii=False)};const LESSON={LESSON};\nconst G={gj};\n' + R('deck.js') + '\n' + R('xl.js') + '\n' + R('act.js') + (('\n' + R('autofit.js')) if LMETA.get('autofit') else '')
if LESSON >= 5:
    # lecture 5 on: live charts may label the y axis in percent (ypct), and every question with a sheet gets a blank-sheet lab (lab.js, from the AFM course)
    for _a, _b in (("tx(ml-7,Y(t)+5,fg(t),{a:'end'})", "tx(ml-7,Y(t)+5,c.ypct?Math.round(t*1000)/10+'%':fg(t),{a:'end'})"),
                   ("xl:c.xl,yl:c.yl,xpct:c.xpct}", "xl:c.xl,yl:c.yl,xpct:c.xpct,ypct:c.ypct}"),
                   ("f.Y(y)+(y<0?22:-11),fg(y),", "f.Y(y)+(y<0?22:-11),c.ypct?Math.round(y*1000)/10+'%':fg(y),")):
        assert js.count(_a) == 1, _a
        js = js.replace(_a, _b)
    js += '\n' + R('lab.js')
if LESSON >= 6:
    # opening a slide by a direct link: the browser's own jump to the id shifts the stage; put it back
    js += '''
addEventListener('load',()=>{const f=()=>{scrollTo(0,0);document.querySelectorAll('.stage,.slide.on,.slide.act').forEach(e=>{e.scrollLeft=0;e.scrollTop=0});};f();setTimeout(f,120);});
'''
if LESSON >= 7:
    # lecture 7 on: the live sheets know MEDIAN (peer multiples); the taught decks keep their engine byte-identical
    from engine7 import median
    js = median(js)
    js += '\n' + R('fitq7.js')
title = f'{COURSE} | הרצאה {LESSON} | {LMETA["title"]}'
L3CSS = R('deck3.css') if LESSON >= 3 else ''
L3CSS += R('deck4.css') if LESSON >= 4 else ''   # lecture 4 on   # lecture 3 on: its own styles, so the taught decks rebuild byte-identical
L3CSS += (R('deck5.css') + R('lab.css')) if LESSON >= 5 else ''   # lecture 5 on: its charts and the blank-sheet lab
L3CSS += R('deck6.css') if LESSON >= 6 else ''   # lecture 6 on: the effort meter, the climb, the scorecard and the chain
L3CSS += R('deck7.css') if LESSON >= 7 else ''   # lecture 7 on: value blocks, the fair value levels, the range chart
L3CSS += R('board8.css') if BDJS else ''   # lecture 8 on: the pencil boards
L3CSS += R('deck8.css') if LESSON >= 8 else ''   # lecture 8 on: the opening question with its cartoon, time axis and terminal value
html = (f'<!doctype html>\n<html lang="he" dir="rtl">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{title}</title>\n<style>\n'
        + fonts + base + R('deck.css') + L3CSS + '</style>\n</head>\n<body>\n<div class="stage" id="stage">\n' + slides_html + '\n' + tail
        + '<script>\n(function(){\n' + js + '\n})();\n</script>\n' + BDJS + '</body>\n</html>\n').replace('¤', '$')
for bad in ('—', '־', '–', '…'):
    assert bad not in html.replace(fonts, ''), 'forbidden character ' + bad
out = os.path.join(H, '..', 'lectures', f'lecture-{LESSON}')
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'presentation.html'), 'w', encoding='utf8').write(html)
css = fonts + base + R('deck.css') + L3CSS
used = set()
for m in re.finditer(r'class="([^"]+)"', slides_html + tail + R('deck.js') + R('act.js')):
    for c in m.group(1).split():
        if re.fullmatch(r'[\w-]+', c): used.add(c)
missing = sorted(c for c in used if not re.search(r'\.' + re.escape(c) + r'(?![\w-])', css))
print('slides', html.count('<section class="slide'), 'activities', NACT[0], 'excel', NX, 'solve', NSV, 'mc', NMC, 'bytes', len(html))
print('classes without a rule:', missing)
