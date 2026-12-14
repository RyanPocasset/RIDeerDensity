# Methods: Rhode Island deer density prototype v0.1

PPLT-AGIKS, for the Forest Ecosystem Monitoring Cooperative (FEMC), Rhode Island. 14 December 2026.

The prototype estimates late-winter (post-hunt) white-tailed deer per km² in 240 m cells across Rhode Island, with an 80% range. The spatial pattern is the URI 2025 aerial survey's land-cover model. The statewide level is set by independent population estimates.

## Sources

- **URI 2025 aerial infrared survey** (Mayer, Carroll, Parent & Gerber, for RIDEM). The best-fit negative binomial model of deer counted per 250 m × 250 m survey unit (report Table 5): intercept −1.980 (SE 0.198), agriculture 1.719 (0.379), forest 1.241 (0.224), residential 0.586 (0.292). Statewide estimate 15,944 (95% CI 14,225–17,882), with no correction for deer the camera missed. Full counts of three unhunted areas: Colt State Park, Patience Island and Dutch Island.
- **Statewide totals** used to set the level, as compared in the URI report: DEM's winter trail-camera estimates for 2020–23 (15,526; 22,489; 19,408; 18,686) and the harvest-based statistical population reconstruction of Bellier et al. 2024, Ecosphere (21,200).
- **RIDEM deer harvest summaries**, 2022–23 and 2023–24 seasons: harvest by town (Table 2) and reported auto strikes by town for 2022 and 2023 (Table 4).
- **Russell et al. 2017**, Forest Ecology and Management 384:26–33, [doi:10.1016/j.foreco.2016.10.038](https://doi.org/10.1016/j.foreco.2016.10.038). FIA plots across the northern US, 2008–2012, in four deer-density classes: under 5.8, 5.8–11.6, 11.6–17.4 and over 17.4 deer/km².
- **USFS Forest Health Highlights, Rhode Island 2022**: oak–hickory is over 60% of the state's forest land.
- **NLCD 2021** (MRLC), 30 m land cover.
- **FHWA HPMS 2024**, Rhode Island: AADT and road length, for the collision test and the freeway layer.
- **US Census TIGER/Line 2023** county subdivisions (town boundaries for the data) and the **2023 1:500k cartographic boundary file** (town outlines on the map).

## Processing

1. **Land-cover fractions.** NLCD 2021 is aggregated from 30 m to 240 m cells in EPSG:5070. Forest is deciduous, evergreen and mixed forest plus woody wetland (classes 41–43 and 90). Agriculture is pasture/hay and cultivated crops (81–82). Residential is developed, low and medium intensity (22–23).
2. **Pattern.** Expected deer per survey unit = exp(−1.980 + 1.719 × agriculture + 1.241 × forest + 0.586 × residential), each term the cell's fraction. Density is that count divided by 0.0625 km², the area of one survey unit. At the survey's own level this rebuild gives a statewide mean of 6.11 deer/km², against 6.14 in the report.
3. **Not estimated.** Water-majority cells, and cells in 960 m blocks more than 70% developed (urban cores), as in the URI report: 422 km², holding 38 km² of forest.
4. **Uncertainty.** 1,000 draws of the model coefficients from their published standard errors, drawn independently.
5. **Level.** Each draw is rescaled to a statewide total drawn from a triangular distribution: minimum 15,944 (the aerial survey's own estimate), mode 19,027 (the mean of the four winter camera estimates), maximum 22,489 (the highest camera estimate). The reconstruction's 21,200 falls inside that range.
6. **Summaries.** Each cell's median, 10th and 90th percentiles over the 1,000 draws (raster bands 1–3). For each town: late-winter deer in estimated cells (median and 80% range); deer per km² of estimated land; forest area in estimated cells; deer per km² of forest, the forest-area-weighted mean of the cells' median densities; and the share of forest in cells whose median is 5.8 deer/km² or more. Statewide, the same share is 96% at the median and 92% and 99% at the 10th and 90th percentiles.
7. **Cross-checks** (the flags on the map and in the town table).
   - *Removals.* Yearly removals are harvest (mean of the 2022–23 and 2023–24 seasons) plus reported collisions (mean of 2022 and 2023). A town is flagged when its median herd is less than 1.5 times its removals, which is where removals would exceed 40% of the pre-removal herd. The 40% ceiling is a judgment made for this prototype, not a published threshold. Flagged: Bristol and New Shoreham.
   - *Collisions.* A negative binomial model of each town's reported collisions (2022 plus 2023) on traffic, local-road length and road-weighted modeled density (`analysis/REPORT.md`). A town is flagged where its Pearson residual is above 1.5 (more collisions than predicted) or below −1.5 (fewer). Flagged: Tiverton, Warren and Bristol, all with more.
   - *Urban cores.* The 9 towns with less than half their land estimated are marked as mostly urban core and take no other flag.
   - *Full counts.* The survey's complete counts of three unhunted areas against the model: Colt State Park 27 deer/km² against 3.8 (7.1 times), Patience Island 22 against 7.3 (3.0 times), Dutch Island 60 before its cull against about 4.7 from the model's single cell there.
8. **Web map.** The median, percentiles, status and forest share are reprojected to Web Mercator for the map. They are stored as 8-bit grids in `data/grid.json` (density × 10; 255 is no data), and drawn as PNG overlays on the same grid.

## Limits

- **No hunting-access term.** Densities are too low where hunting is restricted (the full counts above run 3–7 times the model), and because the statewide total is fixed, slightly too high elsewhere.
- **Land cover, not deer.** The pattern is forest, farmland and residential share, with no correction for deer the camera missed, as the survey's authors note. The scaling to independent totals sets the level, not the pattern.
- **A narrow range.** The model spans about 3–17 deer/km², so 95% of estimated forest falls in the 5.8–11.6 class. v0.1 does not rank stands by browse risk.
- **The browse classes are a step, not a gradient.** In Russell et al.'s analysis, the 5.8–11.6, 11.6–17.4 and over-17.4 classes did not differ from each other, the models explained little of the plot-to-plot variation (R² 9.2% for seedlings), and oak/hickory and oak/pine plots showed no deer-density trend, which the authors put down to how hard oak is to regenerate.
- **Shrubland is outside the model.** Block Island (New Shoreham) hunters take about 326 deer a year against a modeled 154.
- **The collision test is confounded.** Within the state, modeled density is only land cover, so collisions tracking it may reflect rural roads as much as deer (`analysis/REPORT.md`). It rests on 37 towns and two years.
- **Data years.** Land cover 2021; collisions 2022–23; harvest 2022–23 and 2023–24 seasons; traffic 2024.

## What v0.2 needs

- Browse observed on the ground: FIA browse-impact ratings and FEMC partner regeneration plots in Rhode Island, to test modeled density against browse actually seen.
- A forest-type layer that separates oak from maple, birch and pine, so the browse classes follow the forest-type results.
- URI's image-sequence counts, to refit the pattern with a hunting-access term (parks, refuges, dwelling setbacks).
- DEM's trail-camera density estimates by site, as ground truth across the state.
- RIDOT's animal-coded crash points, for the road-segment collision test.

## Outputs

- `gis/agiks_deer_density_v01_raster.zip`: `agiks_deer_density_v01_240m.tif`, EPSG:5070, 240 m. Band 1 median, band 2 10th percentile, band 3 90th percentile (deer per km²; multiply by 2.59 for per mi²). Band 4 status: 1 estimated, 2 urban core not estimated, 0 water or outside Rhode Island. README inside.
- `gis/agiks_deer_towns_v01.zip`: town polygons (TIGER 2023, NAD83) with the estimates, flags and cross-check fields listed in `FIELDS.txt`. The same table is in `tables/agiks_deer_towns_v01.csv`.
- `gis/ri_town_dvc_density.zip`: the collision test's town table, with its own `FIELDS.txt`.
