"""Sound for the film, all computed here, so nothing to license.

python kit/sound.py make      soft effects -> assets/audio/sfx/*.wav, and a music bed -> assets/audio/music.wav
python kit/sound.py mix       voice + music + effects -> assets/audio/mix.wav

Replace any file in assets/audio (same name) with your own recording or track, then run `mix` again.
"""
import json, os, subprocess, sys

import numpy as np
import soundfile as sf

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
A, SR = f"{ROOT}/assets/audio", 48000
CFG = json.load(open(f"{ROOT}/film.json", encoding="utf-8"))
db = lambda d: 10 ** (d / 20)
rms = lambda x: float(np.sqrt((x ** 2).mean() + 1e-12))
rng = np.random.default_rng(7)


def band(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def effects():
    t = lambda d: np.arange(int(d * SR)) / SR
    n = lambda d: rng.standard_normal(int(d * SR))
    bell = lambda d, peak, w: np.exp(-((t(d) - peak) / w) ** 2)
    return dict(
        click=band(n(.09), 900, 3800) * np.exp(-t(.09) / .008) + .5 * np.roll(band(n(.09), 700, 3000) * np.exp(-t(.09) / .006), int(.045 * SR)),
        tick=band(n(.06), 1600, 5200) * np.exp(-t(.06) / .006),
        pop=np.sin(2 * np.pi * (150 * t(.16) + 40 * (1 - np.exp(-t(.16) / .02)) * .05)) * np.exp(-t(.16) / .032),
        whoosh=band(n(.7), 250, 2400) * bell(.7, .32, .12),
        paper=band(n(.5), 700, 4200) * bell(.5, .2, .085) * (.7 + .3 * np.abs(band(n(.5), 5, 40)) / .02).clip(0, 1.4),
        keys=sum((np.roll(np.pad(band(n(.05), 1200, 4200) * np.exp(-t(.05) / .007), (0, int(1.05 * SR))), int((i * .115 + rng.uniform(0, .03)) * SR)) * rng.uniform(.6, 1) for i in range(9))),
        knock=np.pad(np.sin(2 * np.pi * 320 * t(.14)) * np.exp(-t(.14) / .02), (0, int(.12 * SR))) + .8 * np.pad(np.sin(2 * np.pi * 410 * t(.14)) * np.exp(-t(.14) / .02), (int(.12 * SR), 0)),
        rise=band(n(1.4), 300, 3000) * (t(1.4) / 1.4) ** 3,
        logo=np.sin(2 * np.pi * (62 * t(.9) + 1.6 * (1 - np.exp(-t(.9) / .04)))) * np.exp(-t(.9) / .2) + .25 * band(n(.9), 200, 1800) * np.exp(-t(.9) / .06))


def music(seconds, bpm=110, root=45):
    """A quiet, tight bed: kick, bass, plucks, pad, hats. Four chords, elements join bar by bar."""
    beat, N = 60 / bpm, int(seconds * SR)
    out = np.zeros(N + SR * 4)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def put(x, at, g):
        i = int(at * SR)
        if i < N: out[i:i + len(x)] += x * g
    tt = lambda d: np.arange(int(d * SR)) / SR
    kick = np.sin(2 * np.pi * (48 * tt(.32) + 3.2 * (1 - np.exp(-tt(.32) / .03)))) * np.exp(-tt(.32) / .11)
    chords = [(0, 3, 7, 10), (-4, 0, 3, 7), (3, 7, 10, 14), (-2, 2, 5, 9)]
    for b in range(int(seconds / beat) + 1):
        bar, q, c = b // 4, b % 4, chords[(b // 4) % 4]
        at = b * beat
        if bar >= 1: put(kick, at, .9)
        if bar >= 1 and q in (1, 3): put(band(rng.standard_normal(int(.16 * SR)), 900, 5200) * np.exp(-tt(.16) / .035), at, .3)
        if bar >= 2:
            for e in (0, .5): put(band(rng.standard_normal(int(.05 * SR)), 6000, 11000) * np.exp(-tt(.05) / .012), at + (e + .25) * beat, .14)
        d = tt(beat * .5)
        for e in (0, .75) if q in (0, 2) else (.5,): put(np.tanh(1.6 * np.sin(2 * np.pi * hz(root - 12 + c[0]) * d)) * np.exp(-d / .16), at + e * beat, .36)
        for i, e in enumerate((0, .5)):
            f, d = hz(root + 24 + c[(b * 2 + i * 3) % 4]), tt(.5)
            put((np.sin(2 * np.pi * f * d) + .3 * np.sin(4 * np.pi * f * d)) * np.exp(-d / .11), at + e * beat, .17)
        if q == 0:
            d = tt(beat * 4.2)
            env = np.minimum(1, d / .5) * np.minimum(1, (d[-1] - d) / .6)
            put(sum(np.sin(2 * np.pi * hz(root + 12 + m) * d * k) for m in c for k in (1, 1.003)) * env, at, .035)
    return out[:N] / np.abs(out[:N]).max() * .9


def load(path, af="anull"):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


# peak gain per effect: all of them sit below the music
GAIN = dict(click=.1, tick=.05, pop=.13, whoosh=.085, paper=.055, keys=.045, knock=.07, rise=.08, logo=.28)
LEAD = dict(whoosh=.32, paper=.0, rise=1.4)                    # seconds from file start to its peak: the peak lands on the cue


def mix():
    c = json.load(open(f"{A}/cues.json"))
    n = int(c["T"] * SR)
    vo, active, takes = np.zeros((n, 2)), np.zeros(n), {}
    for k in c["S"]:
        p = f"{ROOT}/assets/voice/vo-{k}.wav"
        if os.path.exists(p): takes[k] = load(p, "highpass=f=75,equalizer=f=240:t=q:w=1:g=-1.5,equalizer=f=3600:t=q:w=1.1:g=1.5,acompressor=threshold=-20dB:ratio=2.4:attack=8:release=120")
    if takes:
        ref = float(np.median([rms(x) for x in takes.values()]))
        for k, x in takes.items():                             # even out lines recorded at different times, by at most 2.5 dB
            i = int(c["S"][k] * SR)
            x = (x * db(-19) / ref * np.clip(ref / rms(x), db(-2.5), db(2.5)))[:n - i]
            vo[i:i + len(x)] += x
            active[i:i + len(x)] = 1
    m = load(f"{A}/music.wav", "highpass=f=30")
    while len(m) < n: m = np.concatenate([m, m])
    m = m[:n] * db(-19.5) / rms(m[:n])
    w = int(.18 * SR)
    env = 1 - np.clip(np.convolve(active, np.ones(w) / w, "same"), 0, 1) * (1 - db(-7))     # duck under the voice
    for t in c["hits"]:                                        # a breath of silence, then the logo
        a, b, r = int((t - .42) * SR), int((t - .04) * SR), int(.1 * SR)
        if a > 0: env[a:a + r] *= np.linspace(1, .12, r); env[a + r:b] *= .12
    m *= env[:, None]
    f = int(1.1 * SR)
    m[-f:] *= (np.linspace(1, 0, f) ** 1.5)[:, None]
    fx, cache = np.zeros((n, 2)), {}
    for name, t, g in c["sfx"]:
        if name not in cache:
            x = load(f"{A}/sfx/{name}.wav", "lowpass=f=7500")
            cache[name] = x / np.abs(x).max()
        i = max(0, int((t - LEAD.get(name, 0)) * SR))
        x = cache[name][:n - i]
        fx[i:i + len(x)] += x * GAIN.get(name, .08) * g
    tmp = f"{A}/_pre.wav"
    sf.write(tmp, vo + m + fx, SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "loudnorm=I=-14.5:TP=-1.5:LRA=9", "-ar", str(SR), "-c:a", "pcm_s16le", f"{A}/mix.wav"], check=True)
    os.remove(tmp)
    print(f"mix.wav {c['T']} s, {len(takes)}/{len(c['S'])} voice lines, {len(c['sfx'])} effects, loudest effect {20 * np.log10(np.abs(fx).max() + 1e-9):.1f} dBFS")


if sys.argv[1:] == ["make"]:
    os.makedirs(f"{A}/sfx", exist_ok=True)
    for name, x in effects().items(): sf.write(f"{A}/sfx/{name}.wav", x / np.abs(x).max() * .9, SR)
    sf.write(f"{A}/music.wav", music(CFG.get("musicSeconds", 90)), SR)
    print("effects and music written to assets/audio")
elif sys.argv[1:] == ["mix"]: mix()
else: sys.exit(__doc__)
