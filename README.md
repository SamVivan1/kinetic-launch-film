# kinetic-launch-film

A [Claude Code](https://claude.com/claude-code) skill, and a small Python kit, for making vertical product launch films in which **the voiceover is the design**: the headline is the sentence being spoken, one word at a time, and the pictures are your real product taken apart and animated. The film is an HTML page driven by GSAP and rendered to MP4 by [HyperFrames](https://github.com/heygen-com/hyperframes).

<p align="center"><img src="docs/demo.gif" width="300" alt="Demo film: a sentence about buying a plant appears word by word, turns into a card, a search field, a logo, an app form and a schedule"></p>

<p align="center"><a href="docs/demo.mp4">Demo with sound (20 s, MP4)</a> · Fernwell is a fictional product. This exact film is the template you start from.</p>

![Nine frames from the demo film](docs/frames.png)

- [What you get](#what-you-get)
- [Requirements](#requirements)
- [Install](#install)
- [Quick start with Claude](#quick-start-with-claude)
- [Quick start by hand](#quick-start-by-hand)
- [How it works](#how-it-works)
- [Make it yours](#make-it-yours)
- [Writing scenes](#writing-scenes)
- [Voice](#voice)
- [Capturing your product](#capturing-your-product)
- [Sound](#sound)
- [3D objects](#3d-objects)
- [Rendering](#rendering)
- [Troubleshooting](#troubleshooting)
- [Limits](#limits)
- [Credits and licences](#credits-and-licences)

## What you get

| Trait of the style | How the kit does it |
|---|---|
| Text is the voice, word by word, always centred, one keyword in an accent chip | `head()` measures the font and takes each word's time from the recording |
| Nothing cuts: a chip becomes a card, a circle, a field, a dot, a logo | One persistent shape, moved by `morph()` |
| Real product UI, large, no phone mockup, every part moves on its own | `capture.py` photographs a page in layers; `card()` and `kid()` put it back together |
| A big cursor on a curve, and UI that answers the click | `cursor()`, `click()`, two captured states |
| Numbers that run | `count()` |
| Light and dark grounds with one accent glowing from below | `flood()` and `iris()` change the ground |
| Quiet sound on each action, music that ducks under the voice | `sound.py` synthesises and mixes everything |

Change a line of the script and rebuild: every word, click and sound moves with it, because no time is typed by hand.

The full set of style rules, with numbers, is in [references/style.md](references/style.md).

## Requirements

| Needed for | Install |
|---|---|
| Everything | Python 3.10+, [FFmpeg](https://ffmpeg.org) on PATH |
| Building and previewing | `python -m pip install fonttools brotli pillow numpy soundfile playwright` |
| A browser for captures and sheets | Edge or Chrome already installed, or `python -m playwright install chromium` |
| Rendering | Node.js 22+; `npx hyperframes` downloads itself |
| Timing a real voice | `python -m pip install faster-whisper` (runs locally on the CPU; downloads a model of about 500 MB once) |
| Generated voice, optional | A [Gemini API key](https://aistudio.google.com/apikey) in `GEMINI_API_KEY` |
| 3D clips, optional | [Blender](https://www.blender.org) 4.2+ |

Developed and tested on Windows 11 with Python, Blender 5.3 and an NVIDIA GPU. The scripts contain nothing specific to Windows, but macOS and Linux have not been tested yet.

## Install

As a skill for every project:

```bash
git clone https://github.com/SamVivan1/kinetic-launch-film ~/.claude/skills/kinetic-launch-film
```

In PowerShell:

```powershell
git clone https://github.com/SamVivan1/kinetic-launch-film "$HOME\.claude\skills\kinetic-launch-film"
```

For one project only, clone it into that project's `.claude/skills/` folder. Start a new Claude Code session afterwards. Update with `git pull` in the same folder.

## Quick start with Claude

Ask for the film and say where the product is:

> Make a 30 second launch reel for the app in this repository. Voice: Gemini, Puck. Show the draft before the final render.

Or call it by name with `/kinetic-launch-film`. Claude reads the product, writes the script, captures the screens, builds the scenes, checks them on contact sheets and gives you a low-resolution draft. The full-size render waits for your approval.

Things worth saying up front: language, voice, length, accent colour, the one action the viewer should take, and what must not appear on screen.

## Quick start by hand

```bash
python ~/.claude/skills/kinetic-launch-film/scripts/new_project.py my-film
cd my-film

python kit/voice.py stub            # estimated word times, no voice needed
python shots.py                     # capture the demo page in layers
python kit/build.py                 # index.html at 540x960
python kit/sheet.py sheet.jpg       # look at it
python kit/sound.py make            # effects and music
python kit/sound.py mix
npx hyperframes render --quality draft --fps 30 -o renders/draft.mp4
```

You now have the demo film, silent apart from music and effects. For the voice, set `GEMINI_API_KEY` and run `python kit/voice.py gemini`, then `build.py` and `sound.py mix` again.

## How it works

```
lines.json ──> voice.py ──> words.json ──┐
                                         ├──> scenes.py + lib.py ──> build.py ──> index.html ──> hyperframes ──> MP4
your site ──> shots.py ──> ui-*.json ────┘                              │                           ▲
              (capture.py)  + PNG layers                                └──> cues.json ──> sound.py ┘ mix.wav
```

```
my-film/
  film.json      title, language, colours, name, logo, fonts, voice, gaps between lines
  lines.json     the script: one id and one spoken text per scene
  shots.py       which screens to capture, and their parts
  scenes.py      the film
  assets/        fonts and logo; captures, voice and audio are generated into it
  blender/       optional turntable for an STL file
  demo/          the fictional product page that the demo captures
  kit/           the engine; you should not need to edit it
```

Three decisions make it work:

1. **The voice is the clock.** Whisper finds when each word is spoken, the script stays the truth about what was said, and `W("plan", 5)` is the time of the sixth word of that line.
2. **Layout is measured before it is animated.** Word widths come from the font file, so a row can be centred at every moment while words arrive, and a chip's exact box is known when it has to turn into something else.
3. **Looking is cheap.** `sheet.py` seeks the page in a browser and saves a contact sheet in seconds. `sheet.py --clash` samples the film every 0.1 s and lists text that overlaps other text or a card.

## Make it yours

`film.json`:

| Key | Meaning |
|---|---|
| `accent`, `ink`, `paper`, `night` | The accent, dark text, light ground, dark ground. White text sits on the accent: keep its contrast at 4.5:1 or more |
| `name` | The product name in two parts; the second is tinted. Use `["Name", ""]` for one colour |
| `logo` | SVG or PNG, square, readable on the dark ground |
| `font.files` | WOFF2 or TTF files in `assets/fonts` for weights 700 and 800 |
| `lang`, `thousands` | Language code for Whisper and the page; separator for running numbers |
| `voice` | Gemini voice name, model and a sentence of direction |
| `lead`, `gaps` | Seconds before the first line and after each line |

`lines.json` holds the script. Each `id` is a scene with the same name in `scenes.py`; punctuation shows on screen as you write it.

## Writing scenes

A complete scene: a headline in two sentences, a card, two clicks, an exit.

```python
k = "add"; a = S[k] - .1; end = S["plan"]
scene(k, a, end)
head(k, [line(k, 0, 3, (2,))], 420, 118, INK, out=W(k, 3) - .42)     # "Pick your [plant.]"
head(k, [line(k, 3, 6, (5,))], 420, 118, INK, out=end - .42)         # "Set the [light.]"

s = 2.7; X, Y = 78, 600                                              # scale and place of the captured card
card(k, "form", "form", s, X, Y, kid("form", "p1", s) + kid("form2", "p1", s))
st("#form2_p1", 0, "{opacity:0}")                                    # the selected state waits
ft("#form", a, .9, "{opacity:0,y:700,rotationX:36}", "{opacity:1,y:0,rotationX:0}")

t = W(k, 2) + .3                                                     # just after "plant"
cursor(t - .75, 1000, 1600)
cursor(t - .7, *centre("form", "p1", s, X, Y), d=.62)
click(t)
st("#form2_p1", t, "{opacity:1}")
to("#form", end - .42, .34, "{opacity:0,y:-300}", "power3.in")
```

The canvas is always 1080x1920, whatever size you render. Tweens are plain [GSAP](https://gsap.com) at absolute times. The API and a table of proven scene patterns (upload, options, form, estimate, waiting time, status, payment, deadline and more) are in [references/scenes.md](references/scenes.md).

## Voice

| Command | Use |
|---|---|
| `voice.py stub` | Design the whole film before there is a voice |
| `voice.py gemini` | All lines in one request, so the performance is consistent and one film costs one request |
| `voice.py gemini plan tap` | Redo only those lines |
| `voice.py split take.wav` | Any recording with the lines in order: your own voice or another tool |

The key is read from the environment and is never written to a file. Your script text is sent to Google when you use `gemini`; `stub` and `split` stay on your machine. Check Google's current terms and limits for your plan. If your platform asks you to label synthetic voices, do so.

## Capturing your product

```python
with session(mask=[(r"ORD-\d+", "ORD-••••")]) as page:
    page.goto("http://127.0.0.1:3000/order")
    form = page.locator("#order-form")
    layer(page, "form", form, {"name": page.locator("#name"), "go": page.locator("button[type=submit]")})
    save("order")
```

Use a local copy or a staging site with sample data. E-mail addresses and long digit groups are masked while the page runs, but the rule cannot read images, QR codes or canvases: look at every PNG before you publish. More in [references/capture.md](references/capture.md).

## Sound

`sound.py make` computes nine soft effects and a simple music bed with NumPy, so the default audio has no licence to clear. The bed is deliberately plain. For something richer, put your own track at `assets/audio/music.wav`, or your own effect over a file in `assets/audio/sfx/`, and run `sound.py mix` again.

The mix levels the voice lines, ducks the music by 7 dB while someone speaks, drops it for a moment before the logo, keeps effects low, and masters to -14.5 LUFS with a -1.5 dBTP ceiling.

## 3D objects

If your product is a physical thing, show the thing:

```bash
blender -b -P blender/spin.py -- part.stl frames 1080 128 "#12824c"
ffmpeg -framerate 30 -i frames/%04d.png -c:v libx264 -crf 12 -pix_fmt yuv420p -g 15 assets/video/part.mp4
```

```python
video("part", "part.mp4", t, 5, 0, 140, 500, 800, 800, "mix-blend-mode:screen")
```

The clip has a black ground, so it disappears into the film's dark one. The script uses OptiX, CUDA, HIP, Metal or oneAPI when Blender finds a device.

## Rendering

| Purpose | Commands |
|---|---|
| Draft, 540x960 | `python kit/build.py` then `npx hyperframes render --quality draft --fps 30 -o renders/draft.mp4` |
| Final, 1080x1920 | `python kit/build.py 1` then `npx hyperframes render --quality high --crf 12 --fps 30 -o renders/final.mp4` |

Add `--gpu --browser-gpu` for hardware encoding and drawing if your machine supports it. Run `npx hyperframes render --help` for the rest. Keep important text between y=250 and y=1500: Reels, Shorts and TikTok draw their own controls over the edges.

## Troubleshooting

| Message or symptom | What to do |
|---|---|
| `row too wide (1034 px)` | Split the row into two, or lower the size |
| `KeyError` in `W()` or `S[]` | The id is missing in `lines.json`, or `voice.py` has not run since you added it |
| `Build the draft first` | `sheet.py` works on the 540x960 build: `python kit/build.py 0.5` |
| `No browser` | `python -m playwright install chromium` |
| A captured part is empty | It appears on scroll, or it was hidden when captured. See [capture.md](references/capture.md#when-a-capture-is-wrong) |
| Words appear early or late | Compare the `heard:` line with your script; a misheard name shifts its neighbours. Record that line again |
| Film and sound disagree after an edit | Run `sound.py mix` again; it reads the times that `build.py` writes |
| Gemini HTTP 429 | The daily or per-minute limit. Wait, or pass only the ids you changed |
| Fonts look wrong | File names in `film.json` must match `assets/fonts` |

## Limits

- Vertical 9:16 only. Other shapes need a new layout, not a crop.
- One scene per spoken line, one accent colour, two grounds. That is the style.
- The word timing was tuned for languages written with spaces.
- `--clash` finds overlapping headlines and cards. It does not judge taste, contrast or your own custom elements.
- No karaoke captions. The headlines carry the words, so add platform captions if you need them for accessibility.
- The preview page loads GSAP from a CDN, so previews and renders need a connection.

## Contributing

Issues and pull requests are welcome, above all new scene patterns and reports from macOS and Linux. Before you send a change to the kit, make a fresh project with `new_project.py`, run the quick start, and check that `sheet.py --clash` prints 0.

## Credits and licences

- Code, documentation and the demo: [MIT](LICENSE).
- [Plus Jakarta Sans](https://github.com/tokotype/PlusJakartaSans): SIL Open Font License 1.1, in [template/assets/fonts/OFL.txt](template/assets/fonts/OFL.txt).
- [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) renders the film and [GSAP](https://gsap.com/standard-license) animates it. They are downloaded when used and are not part of this repository.
- The voice in the demo video was generated with Gemini TTS.

This is an independent project, not affiliated with Anthropic, HeyGen or Google.
