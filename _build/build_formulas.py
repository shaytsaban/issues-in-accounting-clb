# Formula sheet, DRAFT: every ratio taught so far, in one alphabetical list with no group headings.
# Run: python3 build_formulas.py  ->  ../materials/formula-sheet.pdf (David font, printed by headless Chrome)
# Partial by design: the financial ratios only. The valuation part of the course is added when it is taught.
import os, re, shutil, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__))
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
FONTS = os.path.join(H, '..', '..', 'iit-build', 'fonts')  # David is not committed

# (name, formula in words, note). Names and wording follow the lecture decks and the glossary.
F = [
    ('יחס שוטף', 'נכסים שוטפים חלקי התחייבויות שוטפות', 'לתאריך המאזן'),
    ('יחס מהיר', 'נכסים שוטפים פחות מלאי, חלקי התחייבויות שוטפות', ''),
    ('יחס מזומן', 'מזומנים ושווי מזומנים חלקי התחייבויות שוטפות', ''),
    ('הון חוזר', 'נכסים שוטפים פחות התחייבויות שוטפות', 'בשקלים, לא יחס'),
    ('יחס תזרים מפעילות שוטפת להתחייבויות שוטפות', 'תזרים מזומנים מפעילות שוטפת חלקי התחייבויות שוטפות', 'באחוזים; התזרים נלקח מהדוח כפי שהוא'),
    ('יחס התחייבויות להון עצמי', 'סך ההתחייבויות חלקי ההון העצמי', ''),
    ('יחס התחייבויות לנכסים', 'סך ההתחייבויות חלקי סך הנכסים', ''),
    ('יחס הון עצמי לנכסים', 'ההון העצמי חלקי סך הנכסים', 'משלים את יחס ההתחייבויות לנכסים ל-1'),
    ('יחס כיסוי ריבית', 'רווח תפעולי חלקי הוצאות הריבית', ''),
    ('יחס שירות חוב', 'הכנסה תפעולית נקייה חלקי שירות החוב: הוצאות ריבית ועוד החזר קרן', 'החזר הקרן: מה ששולם בשנה'),
    ('יתרה ממוצעת', 'היתרה לתחילת השנה ועוד היתרה לסופה, חלקי 2', 'כשיחס מחלק סעיף מדוח רווח והפסד ביתרה מהמאזן'),
    ('קניות', 'עלות המכר ועוד מלאי הסגירה, פחות מלאי הפתיחה', 'בחברה מסחרית'),
    ('מחזור מלאי', 'עלות המכר חלקי המלאי הממוצע', ''),
    ('ימי מלאי', '365 חלקי מחזור המלאי', ''),
    ('מחזור לקוחות', 'המכירות (באשראי) חלקי יתרת הלקוחות הממוצעת', ''),
    ('ימי לקוחות', '365 חלקי מחזור הלקוחות', ''),
    ('מחזור ספקים', 'הקניות חלקי יתרת הספקים הממוצעת', ''),
    ('ימי ספקים', '365 חלקי מחזור הספקים', ''),
    ('מחזור תפעולי', 'ימי מלאי ועוד ימי לקוחות', 'בימים'),
    ('מחזור המרת המזומן', 'ימי מלאי ועוד ימי לקוחות, פחות ימי ספקים', 'בימים'),
    ('מחזור נכסים', 'המכירות חלקי סך הנכסים הממוצע', ''),
    ('מחזור רכוש קבוע', 'המכירות חלקי הרכוש הקבוע נטו הממוצע', ''),
    ('שיעור רווח גולמי', 'רווח גולמי חלקי המכירות', ''),
    ('שיעור רווח תפעולי', 'רווח תפעולי חלקי המכירות', ''),
    ('שיעור רווח נקי', 'רווח נקי חלקי המכירות', ''),
    ('שיעור הוצאה מהמכירות', 'ההוצאה חלקי המכירות', 'ניתוח אנכי'),
    ('EBITDA', 'רווח תפעולי ועוד פחת והפחתות', 'אינו מוגדר בתקינה'),
    ('שיעור EBITDA', 'ה-EBITDA חלקי המכירות', ''),
    ('שיעור מס אפקטיבי', 'מסים על ההכנסה חלקי הרווח לפני מסים', ''),
    ('רווח תפעולי מנוטרל', 'רווח תפעולי מדווח, פחות הכנסות חד פעמיות ועוד הוצאות חד פעמיות', ''),
    ('תשואה על הנכסים (ROA)', 'רווח נקי חלקי סך הנכסים הממוצע', 'שווה לשיעור הרווח הנקי כפול מחזור הנכסים'),
    ('מכפיל המינוף', 'סך הנכסים הממוצע חלקי ההון העצמי הממוצע', ''),
    ('תשואה על ההון העצמי (ROE)', 'רווח נקי חלקי ההון העצמי הממוצע', 'שווה ל-ROA כפול מכפיל המינוף'),
    ('פירוק דופונט', 'שיעור רווח נקי, כפול מחזור נכסים, כפול מכפיל המינוף: שווה ל-ROE', ''),
    ('רווח למניה (EPS)', 'רווח נקי לבעלי המניות חלקי הממוצע המשוקלל של מספר המניות', ''),
    ('מכפיל רווח (P/E)', 'מחיר המניה חלקי הרווח למניה', 'שווה גם לשווי השוק חלקי הרווח הנקי'),
    ('מכפיל רווח עתידי', 'מחיר המניה חלקי תחזית הרווח למניה', ''),
    ('תשואת הרווח', 'הרווח למניה חלקי מחיר המניה', '1 חלקי מכפיל הרווח'),
    ('הון עצמי למניה', 'ההון העצמי חלקי מספר המניות במחזור', 'לתאריך המאזן'),
    ('מכפיל הון (P/B)', 'מחיר המניה חלקי ההון העצמי למניה', 'שווה למכפיל הרווח כפול ה-ROE'),
    ('שווי שוק', 'מחיר המניה כפול מספר המניות במחזור', 'בשקלים'),
    ('תשואת דיבידנד', 'דיבידנד למניה חלקי מחיר המניה', ''),
    ('שיעור חלוקה', 'הדיבידנד חלקי הרווח הנקי, או דיבידנד למניה חלקי רווח למניה', ''),
    ('שיעור העיכוב', '1 פחות שיעור החלוקה', ''),
    ('קצב צמיחה בר קיימא', 'ה-ROE כפול שיעור העיכוב', ''),
    ('שיעור צמיחה במכירות', 'המכירות השנה חלקי המכירות אשתקד, פחות 1', ''),
]
F.sort(key=lambda r: re.sub(r'[^א-ת]', '', r[0]) or r[0])

LAT = re.compile(r'([A-Za-z][A-Za-z/]*(?:\s[A-Za-z/]+)*|\d[\d,.%]*)')
tx = lambda s: LAT.sub(lambda m: f'<span dir="ltr">{m.group(1)}</span>', s)

CSS = '''@font-face{font-family:"David";src:url("david.ttf");font-weight:400}
@font-face{font-family:"David";src:url("davidbd.ttf");font-weight:700}
@page{size:A4;margin:13mm 14mm 13mm 14mm;@bottom-center{content:counter(page);font-family:"David";font-size:10pt;color:#5d6a86}}
body{font-family:"David";font-size:11.4pt;line-height:1.28;color:#16213a;margin:0}
.wm{position:fixed;top:44%;left:0;right:0;text-align:center;font-size:120pt;font-weight:700;color:rgba(196,40,47,.07);transform:rotate(-28deg);z-index:0}
.hd{display:flex;justify-content:space-between;align-items:flex-start;border-bottom:2.5pt solid #1b2d55;padding-bottom:2mm;margin-bottom:2.5mm}
h1{font-size:19pt;margin:0;color:#1b2d55}.sub{font-size:10.5pt;color:#5d6a86}
.draft{border:1.6pt solid #c4282f;color:#c4282f;font-weight:700;font-size:13pt;padding:1mm 4mm;border-radius:2mm;white-space:nowrap}
.note{background:#fff3c4;border-right:3pt solid #e8960c;padding:2mm 3mm;margin:0 0 3mm;font-size:10.8pt}
table{width:100%;border-collapse:collapse;position:relative;z-index:1}
th{background:#1b2d55;color:#fff;text-align:right;padding:1.4mm 2mm;font-size:10.8pt}
td{border-bottom:.5pt solid #d5dbe8;padding:1.25mm 2mm;vertical-align:top}
tr:nth-child(even) td{background:#f5f7fb}
td.n{font-weight:700;width:30%}td.f{width:44%}td.r{color:#5d6a86;font-size:10.3pt}
tr{break-inside:avoid}
.ft{margin-top:3mm;font-size:9.8pt;color:#5d6a86}'''
rows = ''.join(f'<tr><td class="n">{tx(n)}</td><td class="f">{tx(f)}</td><td class="r">{tx(r)}</td></tr>' for n, f, r in F)
page = f'''<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><title>סוגיות בחשבונאות | דף נוסחאות, טיוטה</title><style>{CSS}</style></head><body>
<div class="wm">טיוטה</div>
<div class="hd"><div><h1>דף נוסחאות: היחסים הפיננסיים</h1><div class="sub">סוגיות בחשבונאות · ד״ר שי צבאן · עדכון: {tx("17.12.2026")}</div></div><div class="draft">טיוטה</div></div>
<p class="note"><b>טיוטה, דף לא מלא.</b> הדף מרכז רק את חלק היחסים הפיננסיים של הקורס, כפי שנלמדו בהרצאות {tx("1")} עד {tx("6")}. היחסים מסודרים לפי סדר האלף בית, בלי חלוקה לקבוצות. הדף עשוי להשתנות, ואינו דף הנוסחאות הסופי של הקורס.</p>
<table><tr><th>היחס או הסכום</th><th>הנוסחה</th><th>הערה</th></tr>{rows}</table>
<p class="ft">שנה = {tx("365")} ימים. כשאין מאזן של שנה קודמת, מחלקים ביתרת סוף השנה, וכותבים זאת.</p>
</body></html>'''
for bad in ('—', '־', '–', '…'):
    assert bad not in page, bad
d = tempfile.mkdtemp(dir=os.environ.get('TMPDIR'))
for f in ('david.ttf', 'davidbd.ttf'):
    shutil.copy(os.path.join(FONTS, f), d)
p = os.path.join(d, 'f.html')
open(p, 'w', encoding='utf8').write(page)
out = os.path.abspath(os.path.join(H, '..', 'materials', 'formula-sheet.pdf'))
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={d}/p', '--no-pdf-header-footer', '--virtual-time-budget=6000', f'--print-to-pdf={out}', 'file://' + p], capture_output=True, timeout=180)
shutil.rmtree(d, True)
import fitz
doc = fitz.open(out)
print('formulas', len(F), 'pages', len(doc), 'fonts', sorted({f[3].split('+')[-1] for pg in doc for f in pg.get_fonts()}))
