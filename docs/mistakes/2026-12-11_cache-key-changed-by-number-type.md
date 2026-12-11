# 2026-12-11 — 270 and 270.0 gave two cache keys, so CalculiX ran again for the same design

## What happened

The seal strip design tool stores CalculiX results by a hash of the inputs written as JSON
text. The page sent the pull as `270`, the defaults hold `270.0`. The JSON text differs, so the
hash differs. The page ran the preload hole models again (about 10 minutes) for a design that
was already in the cache.

## Why it went wrong

The input values from the page were stored without their type. A hash of JSON text is only
the same when the numbers are written the same way.

## Prevention rule

Before a cache key is made from inputs, bring every number to one type (in
`strip-seal-design`: `design.fill` keeps the type of each default), and test that the page and
the command line hit the same cache entry.

## Related

- [`strip-seal-design/design.py`](../../modules/compact-stage/simulation/cases/strip-seal-design/design.py), `fill`
