# kinetic-launch-film

A Claude Code skill (`SKILL.md`, `references/`) plus the project template it copies (`template/`).

- `template/kit/` is the engine: lib (scene API), build, voice, capture, sheet, sound. Python standard style, no framework; the page is HTML and GSAP, rendered by HyperFrames.
- `template/scenes.py`, `shots.py`, `lines.json`, `film.json`, `demo/` are the demo film for a fictional product. It is also the test: every kit feature should be used there.
- Generated files (captures, voice, audio, index.html, renders) are never committed.
- Everything in this repository is public: only fictional products and sample data. No keys, no real customer or business content.
- `SKILL.md` stays short; detail goes to `references/`. Its description says only when to use the skill.
- README, SKILL.md and references must agree with the code: change them together.

Test loop: `/test-kit`.
