---
name: kinetic-launch-film
description: Use when making a vertical product launch film, app or website promo, how-to-order reel, feature explainer or SaaS motion-graphics video where the voiceover should appear as kinetic type and the real product UI should animate. Also when a draft video feels like slides, uses a static phone mockup, subtitle bars or plain cuts, or when someone asks for a "motion graphics reel" or "launch video style" for Reels, Shorts or TikTok.
---

# Kinetic launch film

A 1080x1920 film in which **the voiceover is the design**: every headline is the sentence being spoken, one word at a time, and every picture is the real product taken apart and moved. Nothing cuts; one thing becomes the next.

The kit derives every time from the voice (`words.json`) and every position from measured text and captured UI. Never type a timestamp you could write as `W(k, i)`: change a line, rebuild, and the film re-times itself.

## Start

```bash
python <this skill>/scripts/new_project.py my-film     # copies the template: a complete small film for a fictional product
cd my-film
python kit/voice.py stub && python shots.py && python kit/build.py && python kit/sheet.py sheet.jpg
```

Open `sheet.jpg`. Then replace the demo with the real product, in this order. Read the reference named in a step before doing it.

1. **Facts and script** -> `film.json`, `lines.json`. Get facts from the product, its repository or the person, never from guesses. 7 to 20 lines, each one short sentence or two (1.5 to 4 s spoken). Order: hook, question, brand, steps, reassurance, action. Read [references/style.md](references/style.md).
2. **Capture the product** -> `shots.py`. Real pages, phone width, 4x, sample data, private details masked. Capture both states of anything the cursor changes. Read [references/capture.md](references/capture.md).
3. **Voice.** `voice.py stub` while designing, then `voice.py gemini`, or `voice.py split file.wav` for any recording. Check that the printed "heard" text matches the script.
4. **Scenes** -> `scenes.py`. One scene per line. Read [references/scenes.md](references/scenes.md) for the API and the scene patterns.
5. **Look**: `kit/sheet.py sheet.jpg` and `kit/sheet.py --clash`. Fix, rebuild, repeat. This takes seconds; rendering takes minutes.
6. **Sound**: `kit/sound.py make`, then `mix`. Run `mix` again after every rebuild that moved a time.
7. **Draft**, 540x960: `npx hyperframes render --quality draft --fps 30 -o renders/draft.mp4`. Watch it as a contact sheet (`ffmpeg -i renders/draft.mp4 -vf "fps=3,scale=160:-1,tile=15x4" -frames:v 1 sheet.jpg`) and send it to the person.
8. **Final**, only once the draft is approved: `python kit/build.py 1`, then render with `--quality high --crf 12`.

## What every scene contains

| Slot | Requirement |
|---|---|
| Headline | The spoken words, via `head()`; one keyword (or phrase) in the accent chip |
| Object | One thing from the product, large, no phone frame |
| Action | The object changes while it is on screen: clicked, filled, counted, expanded, highlighted |
| Entry | From the previous object by `morph`, or in 3D perspective from an edge |
| Exit | Starts about .42 s before the next headline, so nothing overlaps |
| Sound | One or two soft cues on the actions, quieter than the music |

## Checks before you show it

- `--clash` prints 0, or you looked at each hit and it is intended.
- Frame 0 has text on it (it is the thumbnail).
- No number appears finished: `count()` it.
- Totals agree across scenes: the price in the form equals the price on the invoice.
- No phone numbers, e-mails, order codes, account numbers or customer names in any frame.
- Headlines and key UI sit between y=250 and y=1500; the platform's own buttons cover the rest.
- You have looked at frames from the rendered file, not only at the page.

## Common mistakes

| Symptom | Cause and fix |
|---|---|
| Feels like slides | Object enters and waits. Add an action tied to a spoken word, and turn the exit into the next entry with `morph` |
| Text and card collide for 0.2 s | Next headline starts before the last one left. Move `out=` to `next word - .42` |
| `row too wide` | Split the row or lower the size. Do not shrink below 84 |
| A captured part is blank or doubled | It was hidden, or still in the base card. See capture.md |
| 3D clip shows a black box | Needs a night background and `mix-blend-mode:screen` |
| Voice drifts from words | `words.json` came from another take. Run `voice.py split` again |
| Effects sound like tapping | Too many or too loud. One or two per scene; lower the gain, do not add more |
| Gemini HTTP 429 | Free tier has a small daily limit. All lines go in one request; for a fix, pass only the changed ids |
