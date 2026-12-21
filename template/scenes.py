"""The demo film: seven scenes. Replace them with yours; the kit stays as it is.

Rhythm of every scene: a = its start (a little before the voice), scene(k, a, end), headline, object, exit before the next one enters.
"""
from lib import *

BACKGROUNDS = [("k1", "night"), ("w1", "paper"), ("k2", "night")]
CSS = """.plant{position:absolute;left:340px;width:400px;height:400px}.plant path{stroke-dasharray:1;fill:none;stroke:#fff;stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round}.plant .f{fill:_ACCENT;stroke:none}
.num{position:absolute;font-weight:700;color:_ACCENT;letter-spacing:-.06em}"""

# ===== 1 hook: the keyword chip grows into a card that holds the object
k = "hook"; scene(k, 0, S["ask"]); out = E[k] + .1
hid = head(k, [[("You", 0, ""), ("just", W(k, 1), "")], line(k, 2, 5, (4,))], 900, 126, out=out)
chip = f"{hid}r1w2"; sfx("tick", W(k, 4))
morph_set(out, *WORD_BOX[chip], 34, ACCENT); st("#" + chip, out + .01, "{visibility:'hidden'}"); morph(out, .6, 540, 900, 760, 760, 84, "#0d2217"); sfx("whoosh", out + .3)
h("ov", '<svg class="plant" id="plant" style="top:700px" viewBox="0 0 100 100"><path class="f" d="M50 46c0-22 12-34 34-34 0 24-12 34-34 34z"/><path class="f" d="M50 58C28 58 18 44 18 24c22 0 32 12 32 34z" style="opacity:.75"/>'
        '<path class="s" pathLength="1" d="M50 72V34"/><path class="s" pathLength="1" d="M32 72h36l-5 22H37z"/></svg>')
ft("#plant", out + .2, .6, "{opacity:0,scale:.5}", "{opacity:1,scale:1}"); ft("#plant .s", out + .25, .8, "{strokeDashoffset:1}", "{strokeDashoffset:0}", "power2.inOut")
ft("#plant .f", out + .5, .7, "{scale:0,transformOrigin:'0% 100%'}", "{scale:1,stagger:.12}", "back.out(1.6)")

# ===== 2 ask: card -> dot -> search field, the question is typed as it is spoken
k = "ask"; a = S[k] - .5; scene(k, a, S["brand"])
morph(a, .26, 540, 1010, 190, 190, 95, ACCENT, "power3.in"); morph(a + .26, .42, 540, 1010, 900, 176, 88, "#ffffff", "back.out(1.25)"); sfx("paper", a + .3)
to("#plant", a, .6, "{scale:.6,y:-240}", "expo.inOut"); last = typed(k, 1010, 56, chip=(4,)); sfx("keys", S[k])

# ===== 3 brand: the typed chip -> point -> logo
k = "brand"; a = S[k] - .42; b0 = W(k, 1); scene(k, a, S["add"] - .02)
st("#ty", a, "{opacity:0}"); morph_set(a, *last, 30, ACCENT); morph(a, .42, 540, 880, 30, 30, 15, ACCENT); to("#plant", a, .4, "{scale:.05,y:-20,opacity:0}", "power3.in")
head(k, [line(k, 0, 1)], 560, 84, "rgba(255,255,255,.82)", out=E[k] + .3); logo(k, "A", b0, 880); to("#M", b0 - .28, .2, "{scale:0}", "power2.in"); morph_hide(b0)
fl = S["add"] - .62; morph_set(fl, 540, 1000, 40, 40, 20, ACCENT); flood(fl, "w1"); to("#lgiA,#lgmA,#haloA", fl, .3, "{opacity:0,scale:1.25}", "power2.in")

# ===== 4 add: the form flies in, its parts land one by one, the cursor picks
k = "add"; a = S[k] - .1; end = S["plan"]; scene(k, a, end); s = 2.7; X, Y = (1080 - UI["form"]["w"] * s) / 2, 600; p2 = W(k, 3)
head(k, [line(k, 0, 3, (2,))], 420, 118, INK, out=p2 - .42); head(k, [line(k, 3, 6, (5,))], 420, 118, INK, out=end - .42)
names = [f"p{i}" for i in range(3)] + [f"l{i}" for i in range(3)] + ["go"]
card(k, "form", "form", s, X, Y, "".join(kid("form", q, s) for q in names) + kid("form2", "p1", s) + kid("form2", "l2", s), r=54)
st("#form2_p1,#form2_l2", 0, "{opacity:0}"); ft("#form", a, .9, "{opacity:0,y:700,rotationX:36}", "{opacity:1,y:0,rotationX:0}"); sfx("paper", a + .1)
for i, q in enumerate(names): ft(f"#form_{q}", a + .3 + i * .06, .5, "{opacity:0,scale:.5}", "{opacity:1,scale:1}", "back.out(1.8)")
c1, c2 = W(k, 2) + .3, W(k, 5) + .2
cursor(c1 - .75, 1000, 1600); cursor(c1 - .7, *centre("form", "p1", s, X, Y), d=.62); click(c1); cursor(c1 + .25, *centre("form", "l2", s, X, Y), d=c2 - c1 - .35); click(c2)
for q, t in (("p1", c1), ("l2", c2)): st(f"#form2_{q}", t, "{opacity:1}"); ft(f"#form2_{q}", t + .01, .35, "{scale:.88}", "{scale:1}", "back.out(3)")
cursor_hide(end - .4); to("#form", end - .42, .34, "{opacity:0,y:-300,rotationX:-30,scale:.86}", "power3.in")

# ===== 5 plan: the number counts, the days light up
k = "plan"; a = S[k] - .02; end = S["tap"]; scene(k, a, end - .02); s = 2.7; Y = 640; p2 = W(k, 5); n = UI["plan"]["k"]["n"]
head(k, [line(k, 0, 2, (1,)), line(k, 2, 5)], 400, 100, INK, out=p2 - .42); head(k, [line(k, 5, 7), line(k, 7, 9, (7, 8))], 400, 116, INK, out=end - .5)
days = "".join(kid("plan", f"d{i}", s) for i in range(7))
card(k, "plan", "plan", s, X, Y, days + f'<div class="num" id="num" style="left:{n[0] * s:.0f}px;top:{n[1] * s:.0f}px;font-size:{96 * s:.0f}px;line-height:{n[3] * s:.0f}px">0</div>', r=54)
ft("#plan", a, .85, "{opacity:0,y:760,rotationX:40}", "{opacity:1,y:0,rotationX:0}"); sfx("paper", a + .1)
for i in range(7): ft(f"#plan_d{i}", a + .45 + i * .07, .4, "{opacity:0,y:60}", "{opacity:1,y:0}", "back.out(1.6)")
count("#num", 0, 5, p2, W(k, 7) - p2 + .1); sfx("pop", W(k, 7) + .1); ft("#num", W(k, 7) + .1, .5, "{scale:1.18}", "{scale:1}", "back.out(3)"); to("#plan_d0,#plan_d5", W(k, 8), .4, "{y:-14,scale:1.12}", "back.out(3)")
to("#plan", end - .5, .34, "{opacity:0,scale:.8,y:-160}", "power2.in")

# ===== 6 tap: night again, one card, one click
k = "tap"; iris(S[k] - .42, "k2", "56%"); a = S[k] - .08; end = S["end"]; scene(k, a, end - .1); s = 2.7; Y = 860; p2 = W(k, 1)
head(k, [line(k, 0, 1)], 560, 150, out=p2 - .42); head(k, [line(k, 1, 3, (1, 2)), line(k, 3, 6)], 540, 124, out=end - .5)
card(k, "task", "task", s, X, Y, kid("task", "b", s) + kid("task2", "b", s), r=54, style="border:1px solid rgba(255,255,255,.14);background:#151a16;"); st("#task2_b", 0, "{opacity:0}")
ft("#task", a, 1.1, "{opacity:0,scale:1.9,y:500}", "{opacity:1,scale:1,y:0}"); sfx("knock", a + .4); c = W(k, 2) + .15
cursor(c - .7, 980, 1700); cursor(c - .65, *centre("task", "b", s, X, Y), d=.58); click(c); st("#task2_b", c, "{opacity:1}"); ft("#task2_b", c + .01, .5, "{scale:.6}", "{scale:1}", "back.out(3)")
to("#task", c + .05, .5, f'{{boxShadow:"0 0 160px 20px rgba({RGB},.6)"}}'); cursor_hide(end - .7); to("#task", end - .5, .34, "{opacity:0,scale:.6}", "power3.in")

# ===== 7 end: lockup, promise, one action
k = "end"; a = S[k] - .3; b0 = S[k] + .05; scene(k, a, T + 1); logo(k, "B", b0, 760); head(k, [line(k, 1, 4, (3,))], 1180, 92)
h(k, '<div class="pill" id="cta" style="left:330px;top:1330px;width:420px">fernwell.example</div>'); ft("#cta", E[k] + .15, .6, "{opacity:0,y:90,scale:.7}", "{opacity:1,y:0,scale:1}", "back.out(1.7)"); sfx("pop", E[k] + .2)
to("#cta", E[k] + .9, 1.4, "{scale:1.04}", "sine.inOut")
