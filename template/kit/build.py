"""scenes.py -> index.html (a HyperFrames composition) + assets/audio/cues.json.

python kit/build.py [scale]     0.5 = 540x960 draft (default), 1 = 1080x1920 final
"""
import json, os, sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from lib import *  # noqa: E402,F403
import scenes  # noqa: E402  fills the collectors

K = float(sys.argv[1]) if len(sys.argv) > 1 else .5
PW, PH = f"{1080 * K:.0f}", f"{1920 * K:.0f}"
faces = "".join(f"@font-face{{font-family:Film;src:url(assets/fonts/{f});font-weight:{w}}}" for w, f in CFG["font"]["files"].items())
CSS = faces + """
*{margin:0;padding:0;box-sizing:border-box}html,body{width:_PWpx;height:_PHpx;overflow:hidden;background:_NIGHT}i{font-style:normal}
#root{position:relative;width:_PWpx;height:_PHpx;overflow:hidden;font-family:Film,sans-serif}
#cv{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;transform-origin:0 0;transform:scale(_K);background:_NIGHT}
.bg{position:absolute;inset:0;overflow:hidden;z-index:1;opacity:0}.paper{background:_PAPER}.night{background:_NIGHT}
.gl{position:absolute;left:-360px;top:1180px;width:1800px;height:1300px;background:radial-gradient(closest-side,rgba(_RGB,.62),rgba(_RGB,.2) 55%,rgba(_RGB,0))}
.paper .gl{background:radial-gradient(closest-side,rgba(_RGB,.34),rgba(_RGB,.1) 55%,rgba(_RGB,0))}
.sc{position:absolute;inset:0;opacity:0;perspective:2200px;z-index:5}#ov{opacity:1;z-index:30}
.row{position:absolute;left:0;top:0;width:1080px;z-index:6}.w{position:absolute;font-weight:700;letter-spacing:-.035em;white-space:nowrap;text-align:center}
.chip i{display:block;background:_ACCENT;color:#fff;border-radius:.26em;height:92%;margin-top:4%;line-height:1.1;padding-right:.03em}
.im{position:absolute;display:block}.card{position:absolute;overflow:hidden;background:_PAPER;box-shadow:0 60px 130px -30px rgba(20,10,10,.35)}
.vid{position:absolute}.vid video,.vid img{width:100%;height:100%;object-fit:cover;display:block}
#M{position:absolute;left:0;top:0;width:10px;height:10px;opacity:0;z-index:20}
.typed span{position:absolute;font-weight:700;letter-spacing:-.02em;opacity:0;white-space:pre}.hl{position:absolute;background:_ACCENT;border-radius:24px;transform-origin:0 50%}
.caret{position:absolute;left:0;width:5px;background:_ACCENT;border-radius:3px}
.halo{position:absolute;left:-160px;width:1400px;height:1400px;background:radial-gradient(closest-side,rgba(_RGB,.6),rgba(_RGB,.16) 55%,transparent)}
.ring{position:absolute;left:40px;width:1000px;height:1000px;border-radius:50%;border:3px solid rgba(_RGB,.9)}
.lgi{position:absolute;left:420px;width:240px;height:240px}.lgm{position:absolute;left:0;width:1080px;text-align:center;color:#fff;font-weight:800;font-size:128px;letter-spacing:-.045em;line-height:1.25;white-space:nowrap}.lgm em{font-style:normal;color:_ACCENT;filter:brightness(1.35)}
.beam{position:absolute;left:78px;width:12px;height:240px;border-radius:6px;background:#fff;box-shadow:0 0 60px 24px rgba(_RGB,.9),0 0 160px 60px rgba(_RGB,.6);opacity:0}
.big{position:absolute;left:0;width:1080px;text-align:center;font-weight:800;font-size:330px;letter-spacing:-.06em;line-height:1;color:_ACCENT}.big small{font-size:.36em;letter-spacing:-.03em;margin-left:22px;color:_INK}
.pill{position:absolute;height:104px;border-radius:52px;display:flex;align-items:center;justify-content:center;gap:20px;font-size:44px;font-weight:700;letter-spacing:-.02em;background:#fff;color:_INK}
.glass{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.2);color:#fff}
.centred{position:absolute;left:0;width:1080px;text-align:center;letter-spacing:-.02em;font-weight:700}
#cur{position:absolute;left:0;top:0;width:120px;height:120px;opacity:0;z-index:40}#curi{position:absolute;width:118px;height:118px;transform-origin:20% 10%;filter:drop-shadow(0 18px 22px rgba(0,0,0,.4))}
#ping{position:absolute;left:-70px;top:-76px;width:180px;height:180px;border-radius:50%;border:8px solid rgba(_RGB,.9);opacity:0}
""" + getattr(scenes, "CSS", "")
for a, b in (("_PW", PW), ("_PH", PH), ("_K", str(K)), ("_RGB", RGB), ("_ACCENT", ACCENT), ("_INK", INK), ("_PAPER", PAPER), ("_NIGHT", NIGHT)):
    CSS = CSS.replace(a, b)
NL = "\n"
bgs = "".join(f'<div class="bg {kind}" id="{i}"><div class="gl"></div></div>' for i, kind in scenes.BACKGROUNDS)
body = "".join(f'<div class="sc" id="{k}">{"".join(HTML.get(k, []))}</div>\n' for k in S)
st("#" + scenes.BACKGROUNDS[0][0], 0, "{opacity:1}")
open(f"{ROOT}/index.html", "w", encoding="utf-8").write(f"""<!doctype html><html lang="{CFG['lang']}"><head><meta charset="UTF-8"/><meta name="viewport" content="width={PW}, height={PH}"/><title>{CFG['title']}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="{PW}" data-height="{PH}"><div id="cv">
{bgs}
{NL.join(VIDEOS)}
{body}<div id="M"></div><div class="sc" id="ov">{"".join(HTML.get("ov", []))}</div>
<div id="cur"><div id="ping"></div><svg id="curi" viewBox="0 0 24 24"><path d="M4 2l15.5 9.2-6.9 1.5-3.6 6.3z" fill="#111" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/></svg></div>
</div><audio id="mix" src="assets/audio/mix.wav" data-start="0" data-duration="{T}" data-track-index="20" data-volume="1"></audio></div>
<script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
const sep={json.dumps(CFG.get('thousands', ','))};const fmt=n=>String(Math.round(n)).replace(/\\B(?=(\\d{{3}})+$)/g,sep);
function cnt(s,a,b,t,d,p,q){{const e=document.querySelector(s),o={{v:a}};tl.fromTo(o,{{v:a}},{{v:b,duration:d,ease:"power2.out",immediateRender:false,onUpdate(){{e.textContent=p+fmt(o.v)+q}}}},t)}}
gsap.set(".gl",{{x:-120}});tl.to(".gl",{{x:160,y:-60,scale:1.12,duration:{T / 8:.3f},repeat:7,yoyo:true,ease:"sine.inOut"}},0);
{NL.join(JS)}
window.__timelines["main"]=tl;</script></body></html>""")
os.makedirs(f"{ROOT}/assets/audio", exist_ok=True)
json.dump(dict(T=T, S=S, hits=HITS, sfx=sorted(SFX, key=lambda x: x[1])), open(f"{ROOT}/assets/audio/cues.json", "w"), indent=0)
print(f"index.html {PW}x{PH}, {T} s, {len(JS)} moves, {len(SFX)} sound cues")
print("scene starts:", {k: round(v, 2) for k, v in S.items()})
