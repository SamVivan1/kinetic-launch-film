"""Look at the film without rendering it.

python kit/sheet.py out.jpg               four moments of every scene on one contact sheet
python kit/sheet.py out.jpg 3.2 4.1 5     those seconds
python kit/sheet.py --clash               text on text, or text on a card, sampled every 0.1 s
"""
import functools, http.server, io, json, os, sys, threading

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CUES = json.load(open(f"{ROOT}/assets/audio/cues.json"))
SEEK = """async t=>{const tl=window.__timelines.main;tl.time(t,false);for(const v of document.querySelectorAll('video')){const s=+v.dataset.start,on=t>=s&&t<s+(+v.dataset.duration);
v.style.visibility=on?'visible':'hidden';if(on){const q=t-s+(+v.dataset.mediaStart);if(v.readyState<2)await new Promise(r=>{v.onloadeddata=r;setTimeout(r,2500)});
if(Math.abs(v.currentTime-q)>.01)await new Promise(r=>{v.onseeked=r;v.currentTime=q;setTimeout(r,1500)})}}await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}"""
CLASH = """t=>{window.__timelines.main.time(t,false);const op=e=>{let o=1;for(;e&&e.id!='cv';e=e.parentElement)o*=+getComputedStyle(e).opacity;return o};
const box=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};const hit=(a,b)=>{const w=Math.min(a[2],b[2])-Math.max(a[0],b[0]),h=Math.min(a[3],b[3])-Math.max(a[1],b[1]);return w>0&&h>0?w*h/Math.min((a[2]-a[0])*(a[3]-a[1]),(b[2]-b[0])*(b[3]-b[1])):0};
const w=[...document.querySelectorAll('.w')].filter(e=>op(e)>.3),c=[...document.querySelectorAll('.card')].filter(e=>op(e)>.3),out=[];
for(let i=0;i<w.length;i++){for(let j=i+1;j<w.length;j++)if(w[i].parentElement!=w[j].parentElement&&hit(box(w[i]),box(w[j]))>.25)out.push(w[i].textContent+' / '+w[j].textContent);
for(const k of c)if(hit(box(w[i]),box(k))>.3)out.push(w[i].textContent+' / card #'+k.id)}return out}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def copyfile(self, src, dst):
        try: super().copyfile(src, dst)
        except (ConnectionError, OSError): pass


def browser(p):
    for channel in ("msedge", "chrome", None):
        try: return p.chromium.launch(channel=channel)
        except Exception: pass
    raise SystemExit("No browser. Run: python -m playwright install chromium")


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = browser(p)
    pg = b.new_page(viewport=dict(width=540, height=960))
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("response", lambda r: r.status >= 400 and "mix.wav" not in r.url and errors.append(f"{r.status} {r.url[-60:]}"))
    pg.goto(f"http://127.0.0.1:{srv.server_port}/index.html")
    pg.evaluate("document.fonts.ready")
    if pg.evaluate("document.querySelector('#root').dataset.width") != "540":
        raise SystemExit("Build the draft first: python kit/build.py 0.5")
    # The simple server cannot seek, so load clips as blobs
    pg.evaluate("async()=>{for(const v of document.querySelectorAll('video')){const r=await fetch(v.getAttribute('src'));if(r.ok){v.src=URL.createObjectURL(await r.blob());v.load()}}}")
    pg.wait_for_timeout(700)
    if sys.argv[1] == "--clash":
        seen = {}
        for i in range(int(CUES["T"] * 10)):
            for c in pg.evaluate(CLASH, i / 10): seen.setdefault(c, []).append(i / 10)
        for c, ts in seen.items(): print(f"{ts[0]:6.1f}-{ts[-1]:.1f} s  {c}")
        print("clashes:", len(seen))
    else:
        ts = [float(x) for x in sys.argv[2:]]
        if not ts:
            starts = list(CUES["S"].values()) + [CUES["T"]]
            ts = [a + (z - a) * f for a, z in zip(starts, starts[1:]) for f in (.12, .4, .68, .94)]
        shots = []
        for t in ts:
            pg.evaluate(SEEK, t)
            im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB").resize((270, 480))
            ImageDraw.Draw(im).text((6, 4), f"{t:.2f}", fill=(255, 210, 0), stroke_width=2, stroke_fill=(0, 0, 0))
            shots.append(im)
        cols = min(8, len(shots))
        sheet = Image.new("RGB", (276 * cols, 486 * -(-len(shots) // cols)), (60, 90, 140))
        for i, im in enumerate(shots): sheet.paste(im, (276 * (i % cols), 486 * (i // cols)))
        sheet.save(sys.argv[1], quality=88)
        print("saved", sys.argv[1])
    b.close()
print("page errors:", errors[:6])
