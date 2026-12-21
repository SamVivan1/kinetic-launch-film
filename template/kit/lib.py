"""Building blocks for a voice-driven launch film.

Every time comes from the voiceover (assets/voice/words.json) and every position from
measured text or captured UI (assets/ui/ui-*.json). Change a line, rebuild, and the film
re-times itself. The canvas is always 1080x1920; build.py scales it for drafts and finals.
"""
import glob, io, json, os

from fontTools.ttLib import TTFont
from PIL import ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CFG = json.load(open(f"{ROOT}/film.json", encoding="utf-8"))
ACCENT, INK, PAPER, NIGHT = (CFG[k] for k in ("accent", "ink", "paper", "night"))
RGB = ",".join(str(int(ACCENT[i:i + 2], 16)) for i in (1, 3, 5))

# ---------- timing: S start, E end, W word time, T film length ----------
WORDS = json.load(open(f"{ROOT}/assets/voice/words.json", encoding="utf-8"))
_ids = [l["id"] for l in json.load(open(f"{ROOT}/lines.json", encoding="utf-8"))]
S, _t = {}, CFG.get("lead", .3)
for _k in _ids:
    S[_k] = round(_t, 3)
    _t += WORDS[_k]["dur"] + CFG["gaps"].get(_k, CFG["gaps"]["default"])
T = round(_t, 2)
E = {k: S[k] + WORDS[k]["dur"] for k in S}


def W(line, i):
    """Film time at which word i of a line is spoken."""
    return round(S[line] + WORDS[line]["words"][i][1], 3)


# ---------- captured UI ----------
UI = {}
for _f in glob.glob(f"{ROOT}/assets/ui/ui-*.json"):
    UI.update(json.load(open(_f, encoding="utf-8")))

# ---------- collectors read by build.py ----------
HTML, JS, VIDEOS, SFX, WORD_BOX = {}, [], [], [], {}
_n = [0]


def h(scene_id, markup):
    HTML.setdefault(scene_id, []).append(markup)


def js(code):
    JS.append(code)


def sfx(name, t, gain=1.0):
    SFX.append([name, round(max(0, t), 3), gain])


# ---------- text ----------
_fonts = {}


def _font(weight, size=200):
    if weight not in _fonts:
        buf = io.BytesIO()
        f = TTFont(f"{ROOT}/assets/fonts/{CFG['font']['files'][str(weight)]}")
        f.flavor = None
        f.save(buf)
        _fonts[weight] = ImageFont.truetype(io.BytesIO(buf.getvalue()), size)
    return _fonts[weight]


def width(text, size, weight=700, spacing=-.035):
    """Rendered width in px, so sentences can stay centred while words arrive."""
    return _font(weight).getlength(text) * size / 200 + len(text) * size * spacing


def line(k, a, b, chips=()):
    """Words a..b of a line as head() cells. Neighbouring chip words merge into one chip."""
    out = []
    for i in range(a, b):
        w = WORDS[k]["words"][i][0]
        if i in chips and i - 1 in chips and i > a:
            out[-1] = (out[-1][0] + " " + w, out[-1][1], "chip")
        else:
            out.append((w, W(k, i), "chip" if i in chips else ""))
    return out


def head(scene_id, rows, cy, size, color="#fff", out=None, leading=1.2, id=None):
    """Headline that IS the voiceover: rows of (text, time, 'chip'|'').

    Each word rises in as it is spoken and the row slides so it is centred at every moment.
    `out` is the exit time; leave ~.42 s before the next headline in the same place.
    """
    _n[0] += 1
    hid = id or f"h{_n[0]}"
    gap, y0, ids = size * .235, cy - len(rows) * size * leading / 2, []
    for r, row in enumerate(rows):
        ws = [width(x, size) + (size * .56 if c else 0) for x, _, c in row]
        total = sum(ws) + gap * (len(row) - 1)
        assert total < 1010, f"row too wide ({total:.0f} px): {[c[0] for c in row]}. Split it or use a smaller size"
        x, rid, spans, shown, y = (1080 - total) / 2, f"{hid}r{r}", "", 0, y0 + r * size * leading
        for i, ((text, tm, chip), w) in enumerate(zip(row, ws)):
            wid = f"{rid}w{i}"
            ids.append("#" + wid)
            spans += (f'<span class="w {chip}" id="{wid}" style="left:{x:.1f}px;top:{y:.1f}px;width:{w + 2:.1f}px;height:{size * leading:.1f}px;'
                      f'line-height:{size * leading:.1f}px;font-size:{size}px;{"" if chip else "color:" + color}"><i>{text}</i></span>')
            WORD_BOX[wid] = (x + w / 2, y + size * leading / 2, w, size * leading * .92)
            shown += w + (gap if i else 0)
            x += w + gap
            off = (total - shown) / 2
            js(f'gsap.set("#{rid}",{{x:{off:.1f}}});' if i == 0 else f'tl.to("#{rid}",{{x:{off:.1f},duration:.42,ease:"power3.out"}},{tm - .06:.3f});')
            first = tm <= 0                                    # frame 0 must not be empty: it is the thumbnail
            js(f'tl.fromTo("#{wid}",{{opacity:{int(first)},y:{size * (.2 if first else .55):.0f},scale:{.7 if chip else 1},filter:"blur({3 if first else 12}px)"}},'
               f'{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:.45,ease:"{"back.out(1.7)" if chip else "power3.out"}"}},{max(0, tm - .06):.3f});')
        h(scene_id, f'<div class="row" id="{rid}">{spans}</div>')
    if out is not None:
        js(f'tl.to({json.dumps(ids)},{{opacity:0,y:-{size * .5:.0f},filter:"blur(10px)",duration:.26,stagger:.018,ease:"power2.in"}},{out:.3f});')
    return hid


def typed(k, y, size=52, chip=(), prefix="ty"):
    """Type a whole line into a field, letter by letter, in time with the voice. Returns the last chip box."""
    words = [w[0] for w in WORDS[k]["words"]]
    m = lambda s: width(s, size, 700, -.02)
    x = x0 = (1080 - m(" ".join(words)) - 24 * len(chip)) / 2
    spans, box, n, hh = "", None, 0, size * 1.7
    st(f"#{prefix}c", 0, f"{{x:{x0:.0f},opacity:0}}")
    st(f"#{prefix}c", S[k] - .1, "{opacity:1}")
    for i, w in enumerate(words):
        t0, t1 = S[k] + WORDS[k]["words"][i][1], S[k] + WORDS[k]["words"][i][2]
        if i in chip:
            x += 12
            box = (x + m(w) / 2, y, m(w) + 28, hh)
            spans += f'<div class="hl" id="{prefix}h" style="left:{x - 14:.0f}px;top:{y - hh / 2:.0f}px;width:{m(w) + 28:.0f}px;height:{hh:.0f}px"></div>'
            ft(f"#{prefix}h", t0 - .02, .35, "{scaleX:0}", "{scaleX:1}")
        for q, ch in enumerate(w):
            tt = t0 + (t1 - t0) * .75 * q / len(w)
            spans += f'<span id="{prefix}{n}" style="left:{x:.1f}px;top:{y - hh / 2:.0f}px;line-height:{hh:.0f}px;font-size:{size}px;color:{"#fff" if i in chip else INK}">{ch}</span>'
            x += m(ch)
            st(f"#{prefix}{n}", tt, "{opacity:1}")
            st(f"#{prefix}c", tt, f"{{x:{x + 3:.0f}}}")
            n += 1
        x += m(" ") + (12 if i in chip else 0)
    h("ov", f'<div class="typed" id="{prefix}">{spans}<div class="caret" id="{prefix}c" style="top:{y - size * .65:.0f}px;height:{size * 1.3:.0f}px"></div></div>')
    return box


# ---------- tween shorthands (GSAP, absolute times) ----------
def ft(sel, t, d, a, b, ease="expo.out"):
    js(f'tl.fromTo("{sel}",{a},{{...{b},duration:{d},ease:"{ease}"}},{t:.3f});')


def to(sel, t, d, b, ease="power3.out"):
    js(f'tl.to("{sel}",{{...{b},duration:{d},ease:"{ease}"}},{t:.3f});')


def st(sel, t, b):
    js(f'tl.set("{sel}",{b},{t:.3f});' if t else f'gsap.set("{sel}",{b});')


def scene(k, a, b):
    """Show scene k from a to b. Neighbours may overlap in time; their contents must not overlap in place."""
    st("#" + k, a, "{opacity:1}")
    st("#" + k, b, "{opacity:0}")


def count(sel, a, b, t, d, prefix="", suffix=""):
    """A number never appears finished: it runs from a to b."""
    js(f'cnt("{sel}",{a},{b},{t:.3f},{d:.3f},{json.dumps(prefix)},{json.dumps(suffix)});')


# ---------- the morph shape: one element that becomes chip, card, circle, field, button, screen ----------
def morph_set(t, cx, cy, w, hh, r, color):
    js(f'tl.set("#M",{{x:{cx - w / 2:.1f},y:{cy - hh / 2:.1f},width:{w:.1f},height:{hh:.1f},borderRadius:{r},backgroundColor:"{color}",opacity:1,scale:1}},{t:.3f});')


def morph(t, d, cx, cy, w, hh, r, color, ease="expo.inOut"):
    js(f'tl.to("#M",{{x:{cx - w / 2:.1f},y:{cy - hh / 2:.1f},width:{w:.1f},height:{hh:.1f},borderRadius:{r},backgroundColor:"{color}",duration:{d},ease:"{ease}"}},{t:.3f});')


def morph_hide(t):
    st("#M", t, "{opacity:0}")


def flood(t, bg):
    """The morph shape fills the screen, then lifts like a curtain on the next background."""
    morph(t, .42, 540, 960, 1300, 2200, 0, ACCENT, "power3.in")
    st("#" + bg, t + .44, "{opacity:1}")
    to("#M", t + .5, .5, "{y:-2400}", "power3.inOut")
    morph_hide(t + 1.02)
    sfx("whoosh", t + .42)


def iris(t, bg, y="50%"):
    """The next background opens from a circle."""
    st("#" + bg, 0, "{opacity:1}")
    ft("#" + bg, t, .65, f'{{clipPath:"circle(0% at 50% {y})"}}', f'{{clipPath:"circle(85% at 50% {y})"}}', "power3.inOut")
    sfx("whoosh", t + .35)


# ---------- captured UI cards ----------
def img(name, x, y, w, hh, id="", style=""):
    i = f'id="{id}"' if id else ""
    return f'<img src="assets/ui/{name}.png" {i} class="im" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{hh:.1f}px;{style}"/>'


def kid(u, k, s, style=""):
    """One separately captured piece of UI card u, in place. Element id: <u>_<k>."""
    b = UI[u]["k"][k]
    return img(f"{u}__{k}", b[0] * s, b[1] * s, b[2] * s, b[3] * s, f"{u}_{k}", f"border-radius:{b[4] * s:.0f}px;{style}")


def card(scene_id, id, u, s, x, y, inner="", r=40, height=None, style=""):
    """UI card u at scale s. Pass a smaller `height` to start collapsed, then tween #id height open."""
    w, q = UI[u]["w"] * s, UI[u]["h"] * s
    h(scene_id, f'<div class="card" id="{id}" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{(height or q):.1f}px;border-radius:{r}px;{style}">'
                f'{img(u, 0, 0, w, q, id + "_base")}{inner}</div>')


def centre(u, k, s, x, y):
    """Canvas centre of piece k of card u drawn at (x, y): where the cursor should land."""
    b = UI[u]["k"][k]
    return x + (b[0] + b[2] / 2) * s, y + (b[1] + b[3] / 2) * s


# ---------- cursor ----------
def cursor(t, x, y, d=None):
    """With d: travel there on a curve (x and y use different eases). Without: appear there."""
    if d is None:
        st("#cur", t, f"{{x:{x:.0f},y:{y:.0f}}}")
        to("#cur", t, .2, "{opacity:1}")
    else:
        js(f'tl.to("#cur",{{x:{x:.0f},duration:{d:.3f},ease:"power2.inOut"}},{t:.3f});tl.to("#cur",{{y:{y:.0f},duration:{d:.3f},ease:"sine.in"}},{t:.3f});')


def click(t):
    js(f'tl.to("#curi",{{scale:.8,duration:.09,ease:"power2.in"}},{t - .09:.3f});tl.to("#curi",{{scale:1,duration:.3,ease:"back.out(2.5)"}},{t:.3f});')
    st("#ping", t, "{opacity:.9,scale:.2}")
    to("#ping", t + .001, .5, "{opacity:0,scale:1.7}")
    sfx("click", t)


def cursor_hide(t):
    to("#cur", t, .2, "{opacity:0}")


# ---------- video and logo ----------
def video(id, src, t0, d, start, x, y, w, hh, style="", z=3):
    """A clip from assets/video. For 3D on black use style='mix-blend-mode:screen' on a night background."""
    VIDEOS.append(f'<div class="vid" id="{id}" style="left:{x}px;top:{y}px;width:{w}px;height:{hh}px;z-index:{z};{style}">'
                  f'<video id="{id}v" class="clip" src="assets/video/{src}" muted playsinline data-start="{t0:.3f}" data-duration="{d:.3f}" '
                  f'data-media-start="{start}" data-track-index="{len(VIDEOS)}"></video></div>')


def logo(scene_id, n, t, y):
    """Lockup: icon blooms out of a point, the name is wiped on by a light beam, rings spread. t = beam start."""
    a, b = CFG["name"]
    h(scene_id, f'<div class="halo" id="halo{n}" style="top:{y - 700}px"></div>'
      + "".join(f'<div class="ring" id="rg{n}{i}" style="top:{y - 500}px"></div>' for i in range(4))
      + f'<img src="{CFG["logo"]}" class="lgi" id="lgi{n}" style="top:{y - 120}px"/>'
      f'<div class="lgm" id="lgm{n}" style="top:{y + 130}px">{a}<em>{b}</em></div><div class="beam" id="beam{n}" style="top:{y + 90}px"></div>')
    ft(f"#halo{n}", t - .3, 1.2, "{opacity:0,scale:.1}", "{opacity:1,scale:1}")
    ft(f"#lgi{n}", t - .22, .7, "{opacity:0,scale:.1,rotation:-40}", "{opacity:1,scale:1,rotation:0}", "back.out(1.5)")
    ft(f"#lgm{n}", t, .85, '{clipPath:"inset(0% 100% 0% 0%)"}', '{clipPath:"inset(0% 0% 0% 0%)"}', "power2.inOut")
    ft(f"#beam{n}", t, .85, "{x:0}", "{x:910}", "power2.inOut")
    st(f"#beam{n}", t, "{opacity:1}")
    to(f"#beam{n}", t + .72, .25, "{opacity:0}")
    for i in range(4):
        u = t - .2 + i * .16
        ft(f"#rg{n}{i}", u, 1.5, "{scale:.02}", "{scale:1}", "power2.out")
        ft(f"#rg{n}{i}", u, .08, "{opacity:0}", "{opacity:.9}", "none")
        to(f"#rg{n}{i}", u + .08, 1.42, "{opacity:0}", "power2.out")
    sfx("rise", t, .5)
    sfx("logo", t, 1.2)
    HITS.append(t)


HITS = []                                                      # mix.py leaves a short hole in the music before each
