# Duck River

Seasonal rainbow trout tailwater below Normandy Dam, Tennessee,
from the dam down to Three Forks Bridge.

## Contents

- [Duck River Wade Guide](index.html) - Robust guide site:
  generation and release schedule pulled live at the top as
  the first data point, ahead of safety, map, and access;
  map and downstream list driven by access-points.json;
  float sections, regulations and stocking, rigs, seasonal
  flies, gauge, downloads.
- [generation.json](generation.json) - Tennessee Valley
  Authority (TVA) schedule snapshot for Normandy Dam,
  interpreted for wading; the guide site pulls the live TVA
  feed at page load and falls back to this snapshot.
  Normandy is a non-power dam, so no hourly generation unit
  schedule is published; the outlook reads observed
  discharge, predicted outflow, and TVA notices against
  wading bands. Refresh: scripts/fetch_generation.py.
- [access-points.json](access-points.json) - Single source
  of truth access data set. Every surface derives from it.
  Cortner Mill stays unpinned there until public status and
  coordinate are verified; no map pin for that point.
- [duck-river-access.kml](duck-river-access.kml) and
  [duck-river-access.gpx](duck-river-access.gpx) - Pinned
  access points only, generated from access-points.json.

## Stocking and rules

- Tennessee Wildlife Resources Agency (TWRA) stocks rainbow
  trout in the Normandy tailwater, November through June in the
  tailwater summary (schedule table months: January, February,
  March, April, November, December), under statewide
  regulations. Confirm current rules on the TWRA trout page.
- Recent stockings in the TWRA report updated 2026-12-23:
  2026-11-12, 2026-11-25, and 2026-12-23, all rainbow.
- Summer water warms past trout survival; this is a seasonal
  fishery, not year-round trout water.

## Water

- Normandy Dam is a Tennessee Valley Authority (TVA) non-power
  dam: a steady minimum release rather than generation pulses.
  Observed release about 80 cubic feet per second (cfs) in late
  December 2026.
- Flow reference: United States Geological Survey (USGS) gauge
  03598000, Duck River near Shelbyville. It read 228 cfs and
  falling on the evening of 2026-12-25, low wadeable water.
- Releases can change without notice. Check the gauge on the
  day before wading.

## Notes

Access, rigs, and seasonal observations accumulate in this
folder as they prove out on the water. Public facts only; no
personal trip, lodging, or contact details.

Human-Curated, AI-Enabled
