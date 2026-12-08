# 2026-12-08 — A hand sketch was read wrong twice before the analysis

## What happened

The user sent hand sketches of a rubber-sheet wiper. The agent turned each sketch into a CAD layout
and a force model straight away. Twice the layout did not match what the user meant:
- the sheet hung free from its top instead of being clamped by the two holders;
- the front holder sat only outside the end face;
- the rear holder did not sit where it was drawn.

The user had to colour the sketch, and then draw it again digitally. Two rounds of analysis were
wasted.

## Why it went wrong

- The sketches were not to scale and had labels that could be read in more than one way.
- The agent filled the gaps with its own guesses and did not check them first.
- The figures came only after a long calculation, so the user saw the wrong reading late.

## Prevention rule

Before you model a sketch, write back in a short list what each part is, where it sits and what
touches what, and ask the user to confirm. Show a quick layout figure first, before any force or
fit calculation.

## Related

- [Log of 2026-12-08](../log/2026-12-08_wiper-behind-the-brass-scraper.md)
