# Pencil boards, lecture 8 on
Files: `pen8.py` (Python API), `board8.js`, `board8.css`, `shots8.py` (screenshots). You write `boards8.py`; without it the deck builds with plain slides.
**A slide opts in** by a key in its dict. `S`, `QX`, `XLS`, `MCX` take no `bk` argument, so set it on the next line: `SL[-1]['bk'] = 'ev1'`. One board per slide; not on title, opener or end slides.
On screen: arriving opens the board on the full question; each click is one step (a click while the pencil writes completes the step); after the last step a click goes to the next slide. The button at the top left closes the board and shows the slide: it reads "Excel" when the slide holds a live sheet. `✏️` in the footer of the slide returns to the same step. `✏️ עם עיפרון` in the bar, or `presentation.html?slides`, turns all the boards off.
## The board: `PB(key, sid, h, story, rows, q, stg=(), ans='', terms=())`
`key` = the value of `bk`. `sid` = `None` (or a slide id, used only if no slide has `bk=key`). `h` heading. `story` list of sentences. `rows` list of `(name, value)`, values as strings; the name is the id of the row. `q` list of `(letter, text)`. `stg` names of the stages above the drawing. `ans` final answer, shown at the end. `terms` keys of `TM9` for the "forgot a term" button.
Attributes: `b.now` what to do first; `b.keep` one line that replaces the story when space is short; `b.qm=[0,0,1]` which item of `q` belongs to each stage; `b.tabs=[(['', '2026', '2027'], [row names])]` rows with several values become a table (rows are then `(name, v1, v2)`); `b.xl='slide id'` Excel button to another slide; `b.who` small text in the head.
`TM9[key] = (name, meaning, example, do not confuse, [spellings recognised in the words])`.
## Coordinates
Drawing area 880 wide, 580 high. x grows to the RIGHT, y grows DOWN, (0, 0) is the top left, also in Hebrew: the first column of a Hebrew table has the largest x. For text, y is the base line and z the height. Anchor `a`: `'c'` x is the centre, `'l'` the left edge, `'r'` the right edge. The stages and the data panel are outside this area. Start at about y=40, stop at about y=560.
Ink: `NAVY RED GRN GREY AMB PUR TEAL ORG BLU BRN`. Fills: `P_AS P_LI P_EQ P_PL P_Q`.
## Steps
`b.step(t, u=(), k=None, q=0, m=None, f=None, tmp=0)` one click. `t` what is said (under 150 characters). `u` names of the data rows used now: marked yellow, the number ringed in red, ticked green afterwards; `'Q'` marks the question. `k` index of the stage, on its first step. `f={0: '1,200'}` writes a result in stage 0. `q=1` a stop to think. `m='tip'` or `m='not'` colours the words bar. `tmp=1` the drawing leaves with the next click (automatic with `m`).
Everything below draws in the last step and returns `b`, so calls are chained. Order of the calls = order of the drawing.
| method | what it does |
|---|---|
| `w(x, y, t, z=20, c=NAVY, a='c')` | handwriting |
| `p(x, y, t, z=16, w=700, c=GREY, a='c')`, `lab(x, y, t, c=GREY, z=15)` | printed text, small label (centred) |
| `ln(x1, y1, x2, y2, c=NAVY, w=3, dash=0)` | line |
| `arr(x1, y1, x2, y2, b=.15, c=RED)`, `ar(..., b=0, c=GREY)` | arrow, `b` = bend; `ar` leaves with the next click |
| `circ(x, y, rx, ry, c=RED)`, `ring(x, y, t, z=20, c=RED)` | ellipse; ring around text `t` that is centred at (x, y) |
| `hi(x, y, w, h, c)`, `dot(x, y, c=NAVY, z=1)` | highlighter from the top left corner; dot |
| `node(kind, x, y, w, h, t, c=NAVY, z=18, fill='#ffffff', tc=None)` | frame CENTRED at (x, y): `'r'` box, `'d'` question diamond, `'e'` round end; `t` text or list of lines |
| `fly(row, x, y, t, c=NAVY)` | the number `t` flies from its data row to (x, y); then write it there with `w` |
| `eqn(x, y, eq, caps, z=20, c=NAVY, ring=True)` | whole equation at once, x = LEFT edge |
| `grow(x, y, eq, caps, how, z=20, c=NAVY, k=None, f=None)` | equation number by number, makes its own steps |
| `sd(x, y, eq, caps, c=NAVY, z=20, src={0: row})` | side sum in a yellow box, x = CENTRE, leaves with the next click |
| `kp(grp, S, Hh)` | stays until the last step with the same `grp`: `S=[['r',x,y,w,h,fill,stroke,radius]]`, `Hh=[['w',x,y,t,z,c,'c']]` |
| `gag(x, y, sc, c, paths, lines, tx, ty, z=17)` | small cartoon from SVG path strings, leaves with the next click |
| `comic(svg)` | SVG elements in board coordinates; shapes inside `<g class="ck">` are drawn line by line, others fade in |
| `page()` | this step starts on a clean page |
| `ask(*ok, hint='', half=(), no=())` | after `step(q=1)`: typed answer. Each `ok` is a word or a tuple of words that must all appear; no `ok` = any answer. The NEXT step gives the answer |
| `typed(q, v, h)` | a box for the result this step writes: "כמה "+`q`, value `v`, hint `h` |
`tw(t, z)` = width of handwriting.
## An equation with captions and ringed sources
Use `grow`. `caps` = one caption per number, the result included. `how` = `(words, [row])` per click; `[row]` rings that row and its number flies into the equation, `[]` = no source. A third item `(words, [row], 2)` writes two numbers in one click. The counts must add up to the numbers in `eq`. Leave 40 below for the captions. A typing box appears if `TQ9[eq] = 'הוא ...?'` is set.
## A table row by row
Fix the x of each column once, headings with `lab` and a line with `ln`, then a loop: one `step` per row with its data row in `u`, and `y += 40`. See the example.
## Cards, under the data
`b.dfn(key)` definition from `TM9`. `b.card(kind, title, text)`: `'dfn'` definition, `'tip'`, `'not'` do not do, `'say'` a student's objection, `'mix'` confusion, `'rem'` reminder, `'sum'` remember. A card opens at the step AFTER which it is written, and the last one stays open; older ones become small buttons. Before the first `step` it is there from the start.
## Traps
- Signs the pencil knows: Hebrew, digits, `, . ? % + - = × / ( ) : ! ״ ׳ ✓ ✗ ^` and a few Latin letters (`P u t C a l r e n p m f v V F M T D E`). No `₪`, no `÷`. Put other text in `p`.
- Every equality in `w`, equations and words is evaluated, and a wrong one stops the build. Spaces around the signs: `120 / 0.08 = 1,500`. Percent: `10% - 2% = 8%`.
- The build prints `overlaps`: text on text, or text outside the area. It must be 0. It does not check lines, frames or cartoons: look at a screenshot.
- `ring` and `node` use the centre, `eqn` and `grow` the left edge. No long dash, upper maqaf or ellipsis anywhere.
- Row names in `u`, `fly` and `how` must match `rows` letter by letter.
- `shots.py` on a slide with a board photographs the board. Use `LESSON=8 python3 shots8.py outdir ev1:0,5,end,plain`.
## A complete example (`boards8.py`)
```python
exec(compile(R('pen8.py'), 'pen8.py', 'exec'))
TM9.update({'ev': ('שווי הפעילות', 'הערך הנוכחי של התזרימים שהפעילות תייצר.', 'תזרים של 110 בעוד שנה, לפי 10%: 100.', 'זה עוד לא השווי של הבעלים.', ['שווי הפעילות'])})
b = PB('ev1', None, 'מתזרים לשווי ההון העצמי', ['״תמר תוכנה״, אלפי ש״ח.'], [('תזרים, שנה 1', '110'), ('תזרים, שנה 2', '121'), ('שיעור היוון', '10%'), ('חוב פיננסי', '50')],
       [('א', 'חשבו את שווי הפעילות.'), ('ב', 'חשבו את שווי ההון העצמי.')], ['שווי הפעילות', 'שווי ההון העצמי'], 'פעילות 200, הון עצמי 150.', ['ev'])
b.qm = [0, 1]; X = dict(name=742, cf=520, df=345, pv=150); y = 100
b.step('בכל שורה: תזרים, מקדם וערך נוכחי.', k=0).ln(60, 62, 850, 62)
for c, t in (('name', 'מתי'), ('cf', 'תזרים'), ('df', 'מקדם'), ('pv', 'ערך נוכחי')): b.lab(X[c], 48, t, NAVY, 18)
b.dfn('ev')
for row, nm, cf, df, say in (('תזרים, שנה 1', 'שנה 1', '110', '1.10', 'שנה אחת: מחלקים ב-1.10.'), ('תזרים, שנה 2', 'שנה 2', '121', '1.21', 'שנתיים: 1.10 × 1.10 = 1.21.')):
    b.step(say, [row, 'שיעור היוון']).fly(row, X['cf'], y, cf).p(X['name'], y, nm, 18).w(X['cf'], y, cf).w(X['df'], y, df).w(X['pv'], y, '100', c=GRN); y += 40
b.step('מחברים את העמודה.', f={0: '200'}).ln(60, y - 22, 850, y - 22).p(X['name'], y + 18, 'שווי הפעילות', 18, 900, NAVY).w(X['pv'], y + 18, '200', 22, GRN).ring(X['pv'], y + 18, '200', 22)
b.step('עצרו: כל ה-200 שייכים לבעלים?', q=1, k=1).ask(('לא',), ('חוב',), hint='מי מקבל כסף לפני הבעלים?')
b.step('לא. קודם מחזירים את החוב.', ['חוב פיננסי'], m='not').w(440, 290, 'קודם החוב', 20, RED).card('not', 'לא עוצרים בשווי הפעילות', 'מי שקונה את החברה מקבל גם את החוב.')
b.grow(260, 380, '200 - 50 = 150', ['שווי הפעילות', 'חוב פיננסי', 'שווי ההון העצמי'], [('משווי הפעילות', []), ('מפחיתים את החוב.', ['חוב פיננסי']), ('נשארים 150 לבעלים.', [])], z=26, f={1: '150'})
```
