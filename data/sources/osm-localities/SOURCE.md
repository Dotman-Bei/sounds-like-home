# OpenStreetMap named localities in India

© OpenStreetMap contributors. This file is available under the Open Database License (ODbL) 1.0:
https://opendatacommons.org/licenses/odbl/1-0/ · https://www.openstreetmap.org/copyright

| Fact | Value |
|---|---|
| File | `localities.tsv` (1,572,784 bytes, 26,063 records plus a header) |
| Downloaded | 2026-12-23, finished 20:52:26 UTC |
| Service | Overpass API, https://overpass-api.de/api/interpreter |
| SHA-256 | `f8adea8c91e38d8f344e392c7641dd25dbf205dd39a08dd5f537dc6b29d43d25` |
| Contents | every named node in India tagged suburb, neighbourhood, quarter or locality |
| Changes made | none; this is the file as downloaded |

## Query

```
[out:csv(::id,::lat,::lon,name,"name:en",alt_name,place;true;"	")][timeout:50];
area["ISO3166-1"="IN"]["admin_level"="2"]->.a;
node(area.a)["place"~"^(suburb|neighbourhood|quarter|locality)$"]["name"];
out;
```

The separator inside the quotes is a tab character. The query was sent on one line.

## Notes

- Columns: node id, latitude, longitude, `name`, `name:en`, `alt_name`, `place`.
- One name (node 4310279490) contains a line break inside double quotes, so read the file with a CSV
  parser, not line by line.
- Node 4708214301 is Ganesh Talai, in Khandwa. It is missing from the HDX export of OpenStreetMap
  places, which is why this file exists.
