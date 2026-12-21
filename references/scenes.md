# Writing scenes

`scenes.py` runs top to bottom once. Each call adds HTML or a GSAP tween at an absolute time. The demo's `scenes.py` shows every pattern below in about 80 lines; read it first.

## Skeleton

```python
k = "add"; a = S[k] - .1; end = S["plan"]          # start a little before the voice
scene(k, a, end)
head(k, [line(k, 0, 3, (2,))], 420, 118, INK, out=W(k, 3) - .42)      # first sentence
head(k, [line(k, 3, 6, (5,))], 420, 118, INK, out=end - .42)          # second takes its place
card(k, "form", "form", s, X, Y, parts)
ft("#form", a, .9, "{opacity:0,y:700,rotationX:36}", "{opacity:1,y:0,rotationX:0}")
click(W(k, 2) + .3)                                                    # react just after the word
to("#form", end - .42, .34, "{opacity:0,y:-300}", "power3.in")
```

## API (`kit/lib.py`)

| Call | Does |
|---|---|
| `S[k]`, `E[k]`, `W(k, i)`, `T` | Start and end of a line, time of word i, film length |
| `head(scene, rows, cy, size, color, out)` | Kinetic headline centred on y=`cy`; returns its id. Word i of row r is `#<id>r<r>w<i>` and its box is `WORD_BOX` |
| `line(k, a, b, chips)` | Words a to b as one row; indexes in `chips` get the accent chip |
| `typed(k, y, size, chip)` | Types the line into a field; returns the chip's box for a morph |
| `card`, `kid`, `centre` | Rebuild captured UI; canvas centre of a part, for the cursor |
| `morph_set`, `morph`, `morph_hide` | The single shape that turns into chip, card, dot, field, button |
| `flood(t, bg)`, `iris(t, bg, y)` | Change ground: button swallows the screen, or a circle opens |
| `cursor(t, x, y)`, `cursor(t, x, y, d)`, `click(t)`, `cursor_hide(t)` | Appear, travel, press, leave |
| `count(sel, a, b, t, d, prefix, suffix)` | Running number |
| `video(id, "clip.mp4", t, d, start, x, y, w, h, style, z)` | Clip from `assets/video` |
| `logo(scene, n, t, y)` | Lockup with beam, rings and hit; `n` is a unique letter |
| `ft`, `to`, `st` | GSAP `fromTo`, `to`, `set` at an absolute time |
| `sfx(name, t, gain)` | click, tick, pop, whoosh, paper, keys, knock, rise, logo |

Layers from back to front: ground 1, video 3, scenes 5, morph shape 20, `ov` overlay 30, cursor 40. Put a thing in scene `"ov"` when it must sit on the morph shape or outlive its scene.

`BACKGROUNDS` lists grounds in the order they appear; the first is on from the start. `CSS` in `scenes.py` is added to the page; `_ACCENT`, `_RGB`, `_INK`, `_PAPER`, `_NIGHT` are replaced with your colours.

## Patterns

| Moment | Build it as |
|---|---|
| Hook | Keyword chip -> `morph` to a card holding the object, drawn or in 3D |
| Question | Card -> dot -> white field; `typed()` with the keyword in a chip |
| Brand | That chip -> point -> `logo()`; one word above it ("Meet") |
| "Open the site" | Hero page card, camera from scale 2.1 back to 1, cursor on the real button, `morph_set` on the button, `flood` |
| Upload | File chip dragged by the cursor into the drop zone; zone swaps for the chosen-file row, card shrinks |
| Pick options | Tall card scrolls (`y`) from group to group as each is named; selected state swaps on click |
| "Not sure? Take X" | One option lifted out, twice as large, with an accent glow |
| Fill a form | Focus ring slides from field to field; filled captures wiped in with `clipPath` |
| Where a value comes from | Small dark panel with the values; copies fly as chips into the fields |
| Estimate or total | Rows arrive as they are named, `count()` runs to each partial sum, then a small bump |
| Waiting time | Ring draws while the number lands inside it; the ring opens as an `iris` to the next scene |
| Status | Dark card, value changes, chain of pills fills up to the current step |
| Payment choice | The total bar of the last scene slides up and becomes the progress bar |
| Made or failed | 3D clip on night ground, one event timed to the verb |
| Deadline ("7 days") | Seven tiles fill one by one; the last becomes the button of the closing scene |
| End | Lockup, promise, address in a white pill, hold two seconds |

## Timing that works

- Entry .7 to .9 s, `expo.out`. Exit .3 to .4 s, `power3.in`. Morph .4 to .6 s, `expo.inOut`.
- A reaction starts 0 to .15 s after the word, never before it.
- Gaps between lines: .5 s; 1.0 to 1.5 s where a morph or the logo needs room (`gaps` in `film.json`).
- If a scene needs more time, lengthen its gap; do not slow the motion down.
