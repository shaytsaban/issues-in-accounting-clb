# Screenshot chosen slides with every reveal shown. Usage: python3 shots.py outdir [ids...] (no ids: all). One Chrome, one page, driven over its debugging socket.
import asyncio, atexit, base64, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request
import websockets
H = os.path.dirname(os.path.abspath(__file__))
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
src = open(os.path.join(H, '..', 'lectures', f'lecture-{os.environ.get("LESSON", "1")}', 'presentation.html'), encoding='utf8').read()
all_ids = re.findall(r'<section class="slide[^"]*" id="([^"]+)"', src)
ids = sys.argv[2:] or all_ids
d = tempfile.mkdtemp(dir=os.environ.get('TMPDIR')); atexit.register(shutil.rmtree, d, True)
p = os.path.join(d, 't.html')
open(p, 'w', encoding='utf8').write(src.replace('</body>', '<style>*{transition:none!important;animation:none!important}</style></body>'))
SHOW = '''(async id=>{const D=window.__deck,s=D.slides.find(x=>x.id===id);D.go(id);D.setAll(s,true);s.querySelectorAll('.mc').forEach(m=>{m.classList.add('done');m.querySelectorAll('.o')[+m.dataset.a].classList.add('ok');});
await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return s.classList.length;})'''
br = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars', '--window-size=1280,764', '--remote-debugging-port=0', f'--user-data-dir={d}/p', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
atexit.register(br.kill)
async def main():
    f = f'{d}/p/DevToolsActivePort'
    for _ in range(400):
        if os.path.exists(f) and open(f).read().strip(): break
        time.sleep(.1)
    port = open(f).read().split()[0]
    page = next(t for t in json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json')) if t['type'] == 'page')
    async with websockets.connect(page['webSocketDebuggerUrl'], max_size=None) as ws:
        n = 0
        async def cmd(m, **k):
            nonlocal n; n += 1; me = n
            await ws.send(json.dumps(dict(id=me, method=m, params=k)))
            while True:
                r = json.loads(await ws.recv())
                if r.get('id') == me:
                    if 'error' in r or 'exceptionDetails' in r.get('result', {}): raise RuntimeError(str(r)[:400])
                    return r['result']
        await cmd('Emulation.setDeviceMetricsOverride', width=1280, height=764, deviceScaleFactor=1, mobile=False)
        await cmd('Page.navigate', url=f'file://{p}#{ids[0]}')
        for _ in range(100):
            r = await cmd('Runtime.evaluate', expression='document.readyState==="complete"&&!!window.__deck', returnByValue=True)
            if r['result'].get('value'): break
            await asyncio.sleep(.1)
        fit = await cmd('Runtime.evaluate', expression='Promise.all([...document.fonts].map(f=>f.load().catch(()=>{}))).then(()=>{const t=performance.now();window.__autofit&&window.__autofit();return performance.now()-t})', awaitPromise=True, returnByValue=True)
        print('one autofit pass, ms', round(fit['result'].get('value') or 0))
        for i in ids:
            await cmd('Runtime.evaluate', expression=f'{SHOW}({json.dumps(i)})', awaitPromise=True)
            r = await cmd('Page.captureScreenshot', format='png')
            open(f'{out}/{all_ids.index(i) + 1:03d}-{i}.png', 'wb').write(base64.b64decode(r['data']))
asyncio.run(main())
print(len(ids))
