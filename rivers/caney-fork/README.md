# Caney Fork

Fly fishing guide for the Caney Fork River below Center Hill Dam,
Tennessee: generation schedule first, then safety, access, float
sections, regulations, rigs, and seasonal notes.

Consolidated under the Fly Fishing federated head
(jdlongmire/fly-fishing) on 2026-12-26, folded in from the
standalone jdlongmire/caney-fork repository (public, ID
1512485916, seed merged at 8802280e) before content accumulated.
That repository is archived as a pointer; this folder is the
canonical home. Content was verified file for file against the
seed before archiving, with no loss.

Robust guide site built 2026-12-28, modeled on the Elk River and
SoHo-Watauga guides. Generation schedule at the top is the first
data point, ahead of safety, map, and access.

## Contents

- [Caney Fork Wade Guide](index.html) - Robust guide site:
  generation schedule and hourly wading strip at the top, safety,
  map and downstream list driven by access-points.json, float
  sections, regulations and stocking, rigs, seasonal notes,
  gauge, downloads.
- [access-points.json](access-points.json) - Single source of
  truth access data set, eight pinned points in downstream order.
  Coordinates are Tennessee Wildlife Resources Agency (TWRA)
  geographic information system access records as reproduced in
  secondary listings, cross-checked 2026-12-28.
- [generation.json](generation.json) - United States Army Corps
  of Engineers (USACE) Nashville District preschedule snapshot
  for Center Hill Dam, interpreted for wading with a 3-hour
  settling buffer. The preschedule page cannot be pulled live
  by a static site; refresh with scripts/fetch_generation.py and
  commit the result.
- [caney-fork-access.kml](caney-fork-access.kml) and
  [caney-fork-access.gpx](caney-fork-access.gpx) - Downloads
  generated from access-points.json.
- [Access](access.md): public access areas and how to use them
- [Generation](generation.md): reading the Center Hill schedule
  and planning a wade window
- [Rigs](rigs.md): rigs and flies for this tailwater
- [Safety](safety.md): generation water, wading, and weather
- [Seasonal notes](seasonal-notes.md): stocking, seasons, and
  what changes through the year

## Ground rules

- Public water, public facts. No personal trip, lodging, or
  contact details are published here.
- Access positions are named areas, not surveyed pins, until a
  position is verified on the ground or from an authoritative
  source. Unverified positions are labeled as such.
- Generation schedules change without notice. The schedule and
  the gauge on the day govern, never this guide.

Human-Curated, AI-Enabled
