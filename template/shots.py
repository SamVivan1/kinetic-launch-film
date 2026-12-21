"""Capture the product's screens in layers. Point `goto` at your own page (a local copy with sample data)."""
import os, pathlib, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
from capture import layer, save, session

with session() as page:
    page.goto((pathlib.Path(__file__).parent / "demo/site.html").resolve().as_uri())
    form = page.locator("#form")
    parts = {f"p{i}": page.locator("#plants button").nth(i) for i in range(3)}
    parts |= {f"l{i}": page.locator("#light button").nth(i) for i in range(3)} | {"go": page.locator(".go")}
    layer(page, "form", form, parts)
    parts["p1"].click(); parts["l2"].click()                    # the same card after the clicks the film shows
    layer(page, "form2", form, parts)
    layer(page, "plan", page.locator("#plan"), {"n": page.locator(".n")} | {f"d{i}": page.locator(".d span").nth(i) for i in range(7)}, text=("n",))
    done = page.locator("#task button")
    layer(page, "task", page.locator("#task"), {"b": done})
    done.click()
    layer(page, "task2", page.locator("#task"), {"b": done})
    save("demo")
