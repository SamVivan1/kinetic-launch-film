"""Voiceover from lines.json, cut into one file per line with word timings.

python kit/voice.py stub                estimated timings, silent. Design the film before paying for a voice
python kit/voice.py gemini [id ...]     Gemini TTS (GEMINI_API_KEY), all lines in ONE request, then split
python kit/voice.py split FILE [id ...] split a recording you already have (any voice, any tool)

With ids, only those lines are made and merged into words.json; the other takes stay.
"""
import base64, difflib, json, os, re, subprocess, sys, urllib.error, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CFG = json.load(open(f"{ROOT}/film.json", encoding="utf-8"))
LINES = json.load(open(f"{ROOT}/lines.json", encoding="utf-8"))
OUT = f"{ROOT}/assets/voice"
os.makedirs(OUT, exist_ok=True)


def save(new):
    path, old = f"{OUT}/words.json", {}
    if os.path.exists(path): old = json.load(open(path, encoding="utf-8"))
    old.update(new)
    json.dump({l["id"]: old[l["id"]] for l in LINES if l["id"] in old}, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("words.json:", {k: v["dur"] for k, v in new.items()})


def stub(lines):
    out = {}
    for l in lines:
        t, words = 0.0, []
        for w in l["text"].split():
            d = .13 + .045 * len(w)
            words.append([w, round(t, 3), round(t + d, 3)])
            t += d + (.32 if w[-1] in ".?!" else .16 if w[-1] in ",;:" else .02)
        out[l["id"]] = dict(dur=round(words[-1][2] + .1, 3), words=words)
        if os.path.exists(f"{OUT}/vo-{l['id']}.wav"): os.remove(f"{OUT}/vo-{l['id']}.wav")
    save(out)


def gemini(lines):
    """One request for the whole script: one consistent performance, and it saves daily quota."""
    v = CFG["voice"]
    body = dict(model=v["model"], store=False, response_format=dict(type="audio", mime_type="audio/wav"),
                generation_config=dict(speech_config=[dict(voice=v["name"])]),
                input=[dict(type="user_input", content=[dict(type="text", text="\n\n".join(l["text"] for l in lines), annotations=[dict(type="speech_metadata", style=v["style"])])])])
    key = os.environ.get("GEMINI_API_KEY") or sys.exit("Set GEMINI_API_KEY, or use `stub` / `split`.")
    rq = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": key})
    try: r = json.load(urllib.request.urlopen(rq, timeout=120))
    except urllib.error.HTTPError as e: sys.exit(f"Gemini HTTP {e.code}: {e.read().decode()[:500]}")
    audio = [c for s in r.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "audio"]
    if not audio: sys.exit(f"Gemini returned no audio ({r.get('status')})")
    path = f"{OUT}/full.wav"
    open(path, "wb").write(base64.b64decode(audio[0]["data"]))
    return path


def split(path, lines):
    import numpy as np, soundfile as sf
    from faster_whisper import WhisperModel
    heard = [w for s in WhisperModel("small", device="cpu", compute_type="int8").transcribe(path, language=CFG["lang"], word_timestamps=True)[0] for w in s.words]
    print("heard:", " ".join(w.word.strip() for w in heard))
    norm = lambda t: "".join(re.findall(r"\w+", t.lower())) or "_"
    want = [(l["id"], w) for l in lines for w in l["text"].split()]
    a, b, at = [norm(w) for _, w in want], [norm(w.word) for w in heard], [None] * len(want)
    # The script is the truth, whisper only supplies the clock: misheard words share the time of their block
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if i1 == i2 or j1 == j2: continue
        if tag == "equal":
            for d in range(i2 - i1): at[i1 + d] = [heard[j1 + d].start, heard[j1 + d].end]
        else:
            t0, t1, total = heard[j1].start, heard[j2 - 1].end, sum(len(a[i]) + 1 for i in range(i1, i2))
            for i in range(i1, i2):
                e = t0 + (t1 - heard[j1].start) * (len(a[i]) + 1) / total
                at[i], t0 = [t0, e], e
    for i in range(len(at)):
        if at[i] is None: p = at[i - 1][1] if i else 0; at[i] = [p, p + .15]
    x, sr = sf.read(path)
    x = x if x.ndim == 1 else x.mean(1)
    hop = int(.01 * sr)
    rms = np.array([np.sqrt((x[i:i + 4 * hop] ** 2).mean()) for i in range(0, len(x) - 4 * hop, hop)])
    smooth = np.convolve(rms, np.ones(8) / 8, "same")
    idx, cuts = [[i for i, s in enumerate(want) if s[0] == l["id"]] for l in lines], [0.0]
    for p, q in zip(idx, idx[1:]):                             # cut at the quietest point between two lines
        k = np.arange(int(max(0, at[p[-1]][1] - .25) * 100), min(len(smooth), int((at[q[0]][0] + .25) * 100)))
        cuts.append(float(k[np.argmin(smooth[k])]) / 100)
    cuts.append(len(x) / sr)
    out = {}
    for l, p, c0, c1 in zip(lines, idx, cuts, cuts[1:]):
        on = np.where(rms[int(c0 * 100):int(c1 * 100)] > .012)[0]
        s0, s1 = max(c0, c0 + on[0] / 100 - .04), min(c1, c0 + on[-1] / 100 + .14)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.3f}", "-to", f"{s1:.3f}", "-i", path, "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse", "-ar", "48000", f"{OUT}/vo-{l['id']}.wav"], check=True)
        out[l["id"]] = dict(dur=round(float(s1 - s0), 3), words=[[want[i][1], round(float(max(0, at[i][0] - s0)), 3), round(float(at[i][1] - s0), 3)] for i in p])
    save(out)


mode, rest = (sys.argv[1:2] or [""])[0], sys.argv[2:]
src = rest.pop(0) if mode == "split" and rest else None
pick = [l for l in LINES if not rest or l["id"] in rest]
if mode == "stub": stub(pick)
elif mode == "gemini": split(gemini(pick), pick)
elif mode == "split" and src: split(src, pick)
else: sys.exit(__doc__)
