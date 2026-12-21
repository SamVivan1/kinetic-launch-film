# Capturing the product in layers

A screenshot can only slide. A card photographed without its parts, plus each part alone, can be rebuilt on the canvas and moved piece by piece. That is what `kit/capture.py` does.

```python
with session(mask=[(r"ORD-\d+", "ORD-••••")], locale="en-US") as page:
    page.goto("http://127.0.0.1:3000/order")
    form = page.locator("#order-form section").first
    parts = {"name": page.locator("#name"), "file": page.locator("#file"), "go": page.locator("button[type=submit]")}
    layer(page, "form", form, parts)                       # empty state
    page.fill("#name", "Your name")
    layer(page, "form2", form, parts)                      # filled state, same geometry
    save("order")                                          # -> assets/ui/ui-order.json
```

In a scene: `card(k, "form", "form", s, X, Y, kid("form","name",s) + kid("form2","name",s))`, hide `#form2_name`, then reveal it on the spoken word, either at once (a click) or with a `clipPath` wipe (typing).

## Rules

- Use a local copy or staging site with sample data. Never submit a real order or sign in to someone's account to get a picture.
- Phone width (390) and scale 4: a 342 px card shown at 2.7x is still sharper than the 1080 canvas. Keep the on-canvas scale under 4.
- Capture every state the film shows. Two states of one card must have the same root and parts, or they will not line up.
- A state that makes the card taller (a checkbox opens two fields): capture the tall one, pass `height=` of the short one to `card()`, and tween `#id` to the full height.
- A number that will run is captured as `text=("total",)`: it is removed from the card and you draw it as HTML with `count()`.
- `union=[a, b]` frames an area that has no element of its own.
- Badges that hang over an edge get cut by the element's box. Capture their wrapper, or draw them.
- Private text is masked by a rule that keeps running while the page changes. Look at every PNG anyway: images, QR codes and canvases are not text.
- If the design is only in Figma or does not exist yet, write a small HTML page like `demo/site.html` and capture that. Say in the film's notes that it is a mock-up.

## When a capture is wrong

| What you see | Reason |
|---|---|
| Part is empty | It animates in on scroll. The session asks for reduced motion; if the site ignores that, set `opacity:1` with `page.evaluate` first |
| Timeout after a part was hidden | You passed a locator that filters on visibility or on text of a hidden parent. Select by id, test id or `nth` |
| Sticky header over the card | It is not `position:fixed`. Hide it with `page.evaluate` |
| Focus ring in the shot | `layer()` blurs the active element; a ring that stays is a style of the filled state |
| Faint box around a part | The part's background differs from the card's. Give both the same colour, or use `style="mix-blend-mode:multiply"` on light cards |
