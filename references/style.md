# The style, in rules you can check

Measured on three short product films (12 to 52 s, 89 to 110 bpm) and refined on a finished 75 s reel. It is a grammar, not a template: colours, type and objects come from the product.

## Script

- 7 to 20 lines. Average spoken line about 2.3 s, never over 6 s. Under 90 s in total; 20 to 60 s is better.
- Write for the ear: "Upload your file. Twenty megabytes at most." Numbers as words in the text you send to the voice when it would misread digits.
- First line names the viewer's situation, second asks their question, third names the product. No "in this video", no "follow for more".
- One idea per line. A line with two sentences gets two headlines; the second replaces the first.
- Answer the question people are afraid of (what will it cost, what if it fails) before the call to action.
- Last line: one action.

## Type

- The headline is the voice. No subtitle bar, no title card that says something else.
- Words rise about half their height, from blur, at .45 s `power3.out`, .06 s before they are spoken. The row re-centres as each word lands.
- One chip per sentence, on the word that carries it. It overshoots a little (`back.out(1.7)`).
- Sizes on the 1080 canvas: 84 to 150. One to three rows. Tight tracking (-.035em), weight 700.
- Exit: up and into blur, .26 s, words staggered by .018 s.

## Colour and light

- Two grounds, near-black and warm off-white, and one accent. Dark for hook, brand, waiting and ending; light for using the product. Change ground two to six times.
- The accent appears as chip, button, morph shape and one large blurred glow rising from the bottom edge. The glow drifts for the whole film, so no frame is ever still.
- Keep accent area small except in a `flood`, where it fills the screen for a tenth of a second.

## Motion

- Things change shape instead of being replaced: chip -> card -> circle -> field -> chip -> point -> logo. That chain is the first eight seconds of the demo.
- Hard cuts: none, or nearly none. Change ground with `flood` (a button swallows the screen) or `iris` (a ring opens).
- UI arrives in perspective (rotationX 30 to 40, y 700) and settles with a long `expo.out`. Parts land .06 to .1 s apart.
- The cursor is large, moves on a curve, presses, and the UI answers on the same frame.
- Numbers run. Rings and lines draw. Progress fills.
- One thing at a time is the subject; dim or blur the rest.

## Sound

- Voice about -19 dB RMS, music about 7 dB lower while someone speaks, whole mix at -14.5 LUFS, peak -1.5 dBTP.
- Effects stay below the music. Air for movement, a dry tick for a click, a soft low thump for a landing. No bells, no risers longer than 1.5 s.
- Pull the music down for .4 s before the logo and let the hit bring it back.

## Object scenes in 3D

If the product is a physical thing, show it for real in the hook and wherever it is made or fails. `blender/spin.py` renders any STL on black; place it on a night ground with `mix-blend-mode:screen`. Render it at the size it is shown (up to 1080), not smaller.
