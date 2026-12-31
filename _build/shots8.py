# Screenshots of the pencil boards. Usage: LESSON=8 python3 shots8.py outdir key[:step,step...] ...   (no steps: the opening on the whole question, and the last step)
# "plain" as a step shows the slide with the board closed. No keys: every board. One Chrome, one page.
import asyncio, atexit, base64, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request
import websockets
H = os.path.dirname(os.path.abspath(__file__))
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
p = os.path.join(H, '..', 'lectures', f'lecture-{os.environ.get("LESSON", "8")}', 'presentation.html')
sid = dict((k, i) for i, k in re.findall(r'<section class="slide[^"]*" id="([^"]+)" data-title="[^"]*" data-bk="([^"]+)"', open(p, encoding='utf8').read()))
jobs = [(a.split(':')[0], a.split(':')[1].split(',') if ':' in a else ['0', 'end']) for a in sys.argv[2:] or sid]
d = tempfile.mkdtemp(dir=os.environ.get('TMPDIR')); atexit.register(shutil.rmtree, d, True)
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
                    if 'error' in r or 'exceptionDetails' in r.get('result', {}): raise RuntimeError(str(r)[:600])
                    return r['result']
        js = lambda e: cmd('Runtime.evaluate', expression=e, awaitPromise=True, returnByValue=True)
        await cmd('Emulation.setDeviceMetricsOverride', width=1280, height=764, deviceScaleFactor=1, mobile=False)
        await cmd('Page.navigate', url=f'file://{os.path.abspath(p)}')
        for _ in range(100):
            if (await js('document.readyState==="complete"&&!!window.__bd'))['result'].get('value'): break
            await asyncio.sleep(.1)
        await js('Promise.all([...document.fonts].map(f=>f.load().catch(()=>{}))).then(()=>1)')
        for k, L in jobs:
            await js(f'__deck.go({json.dumps(sid[k])});new Promise(r=>setTimeout(r,250))')
            for s in L:
                await js('__bd.close()' if s == 'plain' else f'__bd.open({json.dumps(k)},{999 if s == "end" else int(s)});(()=>{{const a=__bd.api();if(a.busy())a.next();}})()')
                await js("new Promise(r=>setTimeout(r,800))")
                r = await cmd('Page.captureScreenshot', format='png')
                open(f'{out}/{k}-{s}.png', 'wb').write(base64.b64decode(r['data'])); print(f'{out}/{k}-{s}.png')
asyncio.run(main())
