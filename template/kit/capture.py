"""Photograph a real web page in layers: the card without its parts, and every part on its own.

Import it from shots.py:  with session() as page:  page.goto(url);  layer(page, "form", root, {"name": locator}); save("form")
A layer becomes assets/ui/<id>.png, <id>__<part>.png and a box in ui-<group>.json, which lib.card/kid put back together.
"""
import contextlib, json, os

from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = f"{ROOT}/assets/ui"
BOXES = {}
# Runs in every page and keeps running: replaces private-looking text before it can be photographed
MASK = r"""()=>{const f=t=>t.replace(/[\w.+-]+@[\w-]+\.[\w.]+/g,'••••@••••').replace(/\+?\d[\d\s-]{8,}\d/g,m=>m.replace(/\d/g,'•')) EXTRA;
const go=()=>{const w=document.createTreeWalker(document.body,4);let n;while(n=w.nextNode()){const v=f(n.nodeValue);if(v!==n.nodeValue)n.nodeValue=v}};go();new MutationObserver(go).observe(document.body,{subtree:true,childList:true,characterData:true})}"""


@contextlib.contextmanager
def session(width=390, height=844, scale=4, mask=(), locale="en-US"):
    """Phone-width page at 4x. mask: extra (js_regex, replacement) pairs, e.g. (r"ORD-\\d+", "ORD-••••")."""
    extra = "".join(f".replace(/{a}/g,{json.dumps(b)})" for a, b in mask)
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        for channel in ("msedge", "chrome", None):
            try: b = p.chromium.launch(channel=channel); break
            except Exception: b = None
        if not b: raise SystemExit("No browser. Run: python -m playwright install chromium")
        c = b.new_context(viewport=dict(width=width, height=height), device_scale_factor=scale, is_mobile=True, has_touch=True, reduced_motion="reduce", locale=locale)
        c.add_init_script("addEventListener('DOMContentLoaded'," + MASK.replace(" EXTRA", extra) + ")")
        yield c.new_page()
        b.close()


def box(l):
    return l.evaluate("e=>{const r=e.getBoundingClientRect();return [r.x+scrollX,r.y+scrollY,r.width,r.height,parseFloat(getComputedStyle(e).borderTopLeftRadius)||0]}")


def _hide(l, on):
    l.evaluate("(e,on)=>{for(const c of [e,...e.querySelectorAll('*')])on?c.style.setProperty('visibility','hidden','important'):c.style.removeProperty('visibility')}", on)


def layer(page, id, root, parts=None, pad=0, union=None, text=()):
    """root: the card. parts: name -> locator, shot alone and removed from the card.
    union: use the box around these locators instead of root's. text: parts you will redraw as live HTML (counters)."""
    parts = parts or {}
    page.evaluate("""()=>{document.activeElement&&document.activeElement.blur();
        for(const e of document.querySelectorAll('header,nav,div')){const s=getComputedStyle(e);if(s.position==='fixed'||(s.position==='sticky'&&/HEADER|NAV/.test(e.tagName)))e.style.display='none'}}""")
    page.wait_for_timeout(350)
    r = box(root.first)
    if union:
        bs = [box(u.first) for u in union]
        x, y = min(q[0] for q in bs), min(q[1] for q in bs)
        r = [x, y, max(q[0] + q[2] for q in bs) - x, max(q[1] + q[3] for q in bs) - y, 0]
    r = [r[0] - pad, r[1] - pad, r[2] + 2 * pad, r[3] + 2 * pad, r[4]]
    # Hold on to the elements themselves: a locator that filters on visibility stops matching once its element is hidden
    els = {n: l.first.element_handle() for n, l in parts.items()}
    kids = {n: box(e) for n, e in els.items()}
    shot = lambda name, q: page.screenshot(path=f"{OUT}/{name}.png", full_page=True, clip=dict(x=q[0], y=q[1], width=q[2], height=q[3]))
    for n, q in kids.items():
        if n not in text: shot(f"{id}__{n}", q)
    for e in els.values(): _hide(e, True)
    shot(id, r)
    for e in els.values(): _hide(e, False)
    BOXES[id] = dict(w=r[2], h=r[3], r=r[4], k={n: [round(q[0] - r[0], 2), round(q[1] - r[1], 2), round(q[2], 2), round(q[3], 2), q[4]] for n, q in kids.items()})
    print(f"{id}: {r[2]:.0f}x{r[3]:.0f}", list(kids))


def save(group):
    json.dump(BOXES, open(f"{OUT}/ui-{group}.json", "w"))
    BOXES.clear()
