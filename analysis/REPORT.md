# Do deer–vehicle collisions carry deer-density signal in Rhode Island? A town-level test

**Answer: yes at the town scale, but not in proportion, and the test can't yet separate deer density from rural land cover.**

Towns whose roads run through land with more modeled deer have more reported collisions, once you allow for traffic and road length. The elasticity is 2.55 (95% CI 1.74–3.36; likelihood-ratio p = 3.8e-07; ΔAIC −23.8 against the exposure-only model). The result is stable by year, after leaving out any one town (2.29–2.83) and after removing residual spatial autocorrelation (Moran's I of residuals 0.22, p = 0.009, before filtering). Without the nine most urban towns the elasticity is 1.25 (0.44–2.06), so the steep overall slope comes mostly from the urban–rural contrast. Harvest density, an independent index, also predicts collisions (elasticity 0.30, 0.18–0.43), and both keep their signal when fitted together (aerial 1.15, 0.42–1.88; harvest 0.19, 0.06–0.32).

Traffic volume itself does not explain collisions across towns (vehicle-km elasticity −0.04, −0.42 to 0.34, exposure-only model). Collisions per vehicle-km is therefore a poor index here: most traffic runs on corridors without deer.

![Collisions against two deer-density indices](dvc_density_test.png)

**Figure.** Each point is a town; collisions are the RIDEM-reported totals for 2022 and 2023, rescaled to the average town's traffic and local-road length using each panel's model. Panel a: aerial-survey model density averaged along federal-aid roads, weighted by traffic (37 towns). Panel b: reported harvest per km² of land per year for the 2022–23 and 2023–24 seasons (33 towns with harvest records). Open triangles are the nine most urban towns (my grouping: Providence, Pawtucket, North Providence, Newport, Woonsocket, East Providence, West Warwick, Cranston, Warwick). Lines are negative binomial fits; slopes are elasticities with Wald 95% confidence intervals.

| Specification | Towns | Elasticity (95% CI) | p (LR) |
|---|---|---|---|
| Primary: aerial-model density along roads | 37 | 2.55 (1.74–3.36) | 3.8e-07 |
| 2022 collisions only | 37 | 2.66 (1.79–3.53) | 6.4e-07 |
| 2023 collisions only | 37 | 2.38 (1.63–3.13) | 3.9e-07 |
| With spatial filtering (2 Moran eigenvectors) | 37 | 2.60 (1.90–3.29) | 2.1e-13 (Wald) |
| Town-mean density instead of road-weighted | 37 | 2.44 (1.54–3.33) | 7.5e-06 |
| Woody wetlands not counted as forest | 37 | 2.72 (1.72–3.71) | 4.1e-06 |
| Only where the report predicted; towns <50% unpredicted traffic | 24 | 1.54 (0.43–2.65) | 1.1e-02 |
| Without the 9 most urban towns | 28 | 1.25 (0.44–2.06) | 5.0e-03 |
| Harvest density instead (towns with harvest) | 33 | 0.30 (0.18–0.43) | 4.7e-05 |
| Harvest density, without the urban towns | 28 | 0.26 (0.11–0.42) | 3.9e-03 |

## What was done

1. **Collisions:** town counts for 2022 (1,544) and 2023 (1,347) from Table 4 of RIDEM's 2022–23 and 2023–24 deer summaries. The 2023 table sums to 1,347, while the same report's Table 1 says 1,374. New Shoreham and Central Falls are not in the tables. Earlier reports (dem.ri.gov/media/... links) refused the download with HTTP 403. 2021 is published only as a map, and 2024–25 onward was not found online; 2025 counts would follow the new salvage and reporting rules anyway.
2. **Deer density:** the URI 2025 aerial survey's best-fit negative binomial model (intercept −1.980, agriculture 1.719, forest 1.241, residential 0.586; report Table 5), applied to NLCD 2021 fractions in 240-m units (forest = classes 41–43 and 90, agriculture = 81–82, residential = 22–23). Density is the expected count per 250 m × 250 m survey unit divided by 0.0625 km². **Check:** this rebuild gives a statewide mean of 6.11 deer/km², against 6.14 in the report (Table 6). The total is 14,054 deer against 15,944, because fewer cells are predicted here. Following the report, cells over 70% developed are masked on the map; for the town test the same formula is applied everywhere.
3. **Traffic exposure:** FHWA HPMS 2024 for RI (60,505 segments). Daily vehicle-km comes from federal-aid mainline roads (functional classes 1–6, facility types 1–2), 31.9 million statewide, with 0.9% imputed by class × urban/rural median. Local roads (7,478 km) carry AADT on 1.7% of their length, so they enter as road-km only.
4. **Model:** negative binomial (NB2): collisions ~ log vehicle-km + log local-road km + log deer index, at the town scale.

## Limits that matter

- **Deer density and land cover are confounded here.** The aerial surface is nothing but forest, farmland and residential fractions (no spatial term), so this test can't tell "collisions track deer" from "collisions track rural roads" (speed, edge, lighting, reporting). Harvest carries partly independent signal, but it shares the same urban–rural gradient.
- **Small n:** 37 towns, two years, with towns as the unit of reporting.
- **The aerial surface is relative abundance with no detection correction,** as its authors say.

## Segment-level test (13 Dec 2026): not runnable on public data yet

**Data:** no located deer–vehicle collisions are public for Rhode Island. RIDOT's crash file has coordinates, but it is not yet published online; DEM and URI's Rhode Kill points are not public. The only public located records are iNaturalist observations. Of 53 RI white-tailed deer annotated dead, 36 have usable coordinates (not obscured, stated accuracy ≤ 100 m or none), and only 7 lie within 50 m of a public road (12 within 100 m; median distance 182 m). For comparison, 57% of other usable dead vertebrates lie within 50 m of a road. Only one of 2,275 RI deer records mentions road kill in its text. Seven points give about 6–9% power (table), so no model was fitted to them.

**What the test needs:** the expected standard error of the segment-level density elasticity comes from the model's Fisher information. It uses the real RI network (22,983 federal-aid mainline segments, 3,034 km, 39 towns), the rebuilt density surface, HPMS traffic and town fixed effects. Checked against the synthetic run (1,500 points, true elasticity 1), it gives SE 0.117, the same as that fit. A traffic hump (quadratic term −0.15), a traffic elasticity of 1 instead of 0.5, town reporting differences (SD 0.3) or segment overdispersion (NB α = 1) each change the SE at 600 collisions by less than 3%.

| Located collisions | Power if elasticity = 0.5 | Power if elasticity = 1.0 | 95% CI half-width |
|---|---|---|---|
| 7 | 0.06 | 0.09 | ±3.35 |
| 12 | 0.07 | 0.12 | ±2.56 |
| 150 | 0.27 | 0.77 | ±0.72 |
| 300 | 0.47 | 0.97 | ±0.51 |
| 600 | 0.76 | 1.00 | ±0.36 |
| 1,000 | 0.93 | 1.00 | ±0.28 |
| 1,500 | 0.99 | 1.00 | ±0.23 |

Full table in `segment_test_power.csv`.

About **160 located collisions** give 80% power if collisions rise in step with density (elasticity 1), and about **660** if the elasticity is 0.5. Statewide reports run about 1,350–1,550 a year (DEM, 2022–23). If RIDOT's animal-coded crashes come anywhere near that, one year should clear the 160 needed for an elasticity of 1. An elasticity of 0.5 may take two to three years once records without coordinates and those off federal-aid roads are dropped. Power assumes points are snapped to the right segment; location error would weaken the effect.

**Power is not the binding problem; confounding is.** Within towns, the rebuilt density is still only forest, farmland and residential share. A positive segment result would therefore show that collisions follow the land-cover pattern the aerial model attributes to deer, not that they follow deer. Separating the two needs density measured independently of land cover: URI's image-sequence counts along the transects, or DEM's trail-camera estimates. Collisions on segments near transects would be regressed on those observed counts, with forest, farmland and residential share as controls.

**Data the segment test needs:**
- **RIDOT (public records request):** police crash reports for 2021–2025 with Most Harmful Event or Sequence of Events coded "Animal" (code 12), or contributing circumstance "Animal(s) in Roadway" (code 5). Fields: crash date and time, town, street, nearest intersection and distance, latitude and longitude, harmful-event codes, posted speed, light condition and severity.
- **RIDEM Division of Fish & Wildlife:** the deer-collision records behind the annual auto-strike tables (date, town, any road or location text), and 2025–26 roadkill salvage-permit reports with their location fields.
- **URI:** the aerial survey's image-sequence counts with footprints and min/max scenarios, and white-tailed deer records from the Rhode Kill survey.

`dvc_density_test.py segment --crashes <file>` runs the model as soon as any of these arrive.
