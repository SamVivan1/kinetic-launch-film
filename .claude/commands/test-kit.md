---
description: Build the demo film from a fresh copy of the template and check it
---

1. `python scripts/new_project.py <temporary folder>/demo` and go there.
2. `python kit/voice.py stub`, `python shots.py`, `python kit/build.py`.
3. In parallel: `python kit/sheet.py sheet.jpg`, `python kit/sheet.py --clash`, `python kit/sound.py make` followed by `mix`.
4. Look at `sheet.jpg`. Clashes and page errors must be 0.
5. `npx hyperframes render --quality draft --fps 30 -o renders/draft.mp4`, then look at frames from the file.
