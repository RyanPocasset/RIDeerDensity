# Rhode Island deer density (prototype v0.1)

A statewide map of modeled late-winter white-tailed deer density in Rhode Island, in 240 m cells with an 80% range, read against the deer-density classes that Forest Inventory and Analysis (FIA) plots tie to tree regeneration. Prepared for the Forest Ecosystem Monitoring Cooperative (FEMC), Rhode Island.

Produced by PPLT-AGIKS, Pocasset Pokanoket Land Trust, December 2026. Prototype, not for regulatory use.

## Viewing the map

The live map is at https://ryanpocasset.github.io/RIDeerDensity/. To run it locally, serve the folder rather than double-clicking `index.html`, since the page loads its data with `fetch`:

```
python3 -m http.server 8000
```

Then go to http://localhost:8000.

Switch between density and uncertainty, limit the density layer to forest cells, and point at the map for any cell's median, 80% range, per-mi² value and forest share. Click a town, on the map or in the table, for its forest area, deer per km² of forest, share of forest at 5.8 deer/km² or more, herd estimate, collisions and harvest. A dashed orange outline marks a town flagged by a cross-check.

## Contents

| Path | What it is |
|---|---|
| `index.html`, `data/` | The map (Leaflet) and its data: density, forest-only and uncertainty overlays as PNGs; `grid.json`, the per-cell median, 10th and 90th percentiles, status and forest share behind the hover readout; town outlines with their estimates; freeways. |
| `gis/` | GIS packages, one zip per dataset, each with a README or field list: the 240 m density raster (GeoTIFF), the town estimates (shapefile and CSV), and the town table behind the collision test. |
| `tables/agiks_deer_towns_v01.csv` | The town estimates as a plain table. |
| `METHODS.md` | Sources, processing steps, cross-checks and limits. |
| `analysis/` | The deer–vehicle collision test: `dvc_density_test.py`, which reproduces the town-level test from public data and runs the road-segment test once located collisions are available, with its write-up, figure and power table. |

## Headline numbers

| | |
|---|---|
| Forest in estimated cells (NLCD 2021 forest and woody wetland) | 1,527 km² |
| Share of that forest at 5.8 deer/km² or more | 96% (92–99% across the 80% range) |
| Forest by density class, median | 3.8% under 5.8 · 95.2% at 5.8–11.6 · 1.0% at 11.6–17.4 deer/km² |
| Deer per km² of forest, area-weighted | 9.2 (24 per mi²) |
| Wintering deer statewide | 19,100 (80% range 17,400–21,000) |
| Not estimated (urban cores over 70% developed) | 422 km², holding 38 km² of forest |
| Full counts against the model in unhunted areas | Colt State Park 27 vs 3.8 deer/km²; Patience Island 22 vs 7.3 |

## Reading it with forest plots

- The pattern is land cover (forest, farmland and residential share), with no hunting-access term. Parks, refuges and unhunted land will hold more deer than mapped, and because the statewide total is fixed, the rest of the state reads slightly high.
- In the FIA analysis behind the classes (Russell et al. 2017), seedling counts dropped between the under-5.8 class and the higher ones but did not keep dropping, and oak/hickory and oak/pine plots showed no deer-density trend. Over 60% of Rhode Island's forest is oak–hickory.
- Nearly all forest falls in one density class, so v0.1 is a statewide baseline, not a ranking of stands by browse risk.

`METHODS.md` has the full list of limits and what v0.2 needs.

## Data

- URI 2025 aerial infrared survey of white-tailed deer (Mayer, Carroll, Parent & Gerber, for RIDEM): the land-cover model, the statewide estimate and the full counts of unhunted areas
- RIDEM deer harvest summaries, 2022–23 and 2023–24 seasons: harvest and reported auto strikes by town
- RIDEM winter trail-camera estimates, 2020–23, and the population reconstruction of Bellier et al. 2024 (Ecosphere), as statewide totals
- Russell et al. 2017, Forest Ecology and Management, [doi:10.1016/j.foreco.2016.10.038](https://doi.org/10.1016/j.foreco.2016.10.038): FIA deer-density classes
- USFS Forest Health Highlights, Rhode Island 2022: forest-type composition
- NLCD 2021 land cover (MRLC), 30 m
- FHWA Highway Performance Monitoring System (HPMS) 2024, Rhode Island: traffic and road length
- US Census TIGER/Line 2023 county subdivisions and 2023 cartographic boundary files: town boundaries

The raster is EPSG:5070 (NAD83 / CONUS Albers), 240 m. The town files are NAD83 (EPSG:4269), as distributed by Census. The web map draws in Web Mercator.

## License

All rights reserved; see `LICENSE`. The source land cover, traffic and boundary data are public-domain US government data and remain available from their providers.
