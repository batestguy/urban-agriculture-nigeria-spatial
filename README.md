# Can volunteered maps show planners which farmland to protect?

**A national test across Nigeria's 774 local government areas**

[![Status](https://img.shields.io/badge/status-in%20preparation-orange)](#status)
[![Licence: CC BY 4.0](https://img.shields.io/badge/licence-CC%20BY%204.0-blue)](LICENSE)
[![R 4.5.2](https://img.shields.io/badge/R-4.5.2-276DC3)](renv.lock)

**Author:** Jerry Zachary Bannister, Statistician, Abubakar Tafawa Balewa University (ATBU), Bauchi, Nigeria ·
[ORCID 0009-0002-3302-9558](https://orcid.org/0009-0002-3302-9558) · <jzbannister@atbu.edu.ng>

## Status

The paper is being prepared for **Applied Spatial Analysis and Policy** (Springer). We switched our submission to this
journal because it is a better fit for the work.

**Watch:** [`urbanag-walkthrough.mp4`](urbanag-walkthrough.mp4), a captioned walkthrough of just over two minutes.
**Read:** [`manuscript/manuscript.qmd`](manuscript/manuscript.qmd) and
[`manuscript/supplementary.qmd`](manuscript/supplementary.qmd).

![Four maps of Nigeria by local government area: satellite cropland, mapped farmland features, mapped highways, and significant high clusters](results/national/fig1_maps.png)

## The question

Planners who want to protect farmland need to know where it is. OpenStreetMap is free and covers the whole country, but
volunteers map some places far more than others. If an agency used it to choose where to protect farmland, how much would
it miss?

## What we found

- **Mapped farmland hardly follows cropland.** Across 774 areas, the density of the 10,482 mapped farmland features has a
  rank correlation of 0.05 with satellite cropland. Three independent satellite maps give the same answer.
- **It follows mapped roads.** One standard deviation more mapped roads goes with 4.4 times as many features, after
  allowing for cropland, buildings and population.
- **Blanks are not empty.** 383 areas have no mapped farmland, yet they hold 39% of the satellite cropland.
- **As a guide it is close to chance.** Protecting 20% of the land would capture 22% of cropland using the volunteered
  map, 20% on average choosing at random, and 41% using a satellite map. In the most urban areas it does somewhat better
  than chance.
- **Searching only some cities creates false patterns.** When five city areas are searched and the rest of the country is
  set to zero, farms placed at random give a Moran's *I* of 0.60, against 0.22 in the full national data.

![Share of satellite cropland captured when areas are chosen by satellite cropland, by the volunteered map, or at random](results/national/fig3_targeting.png)

## What it means for planning

1. Start from satellite cropland.
2. Read a blank on the volunteered map as "unknown".
3. Use volunteered features for local detail.
4. Send new mapping where it changes decisions. We list 45 such areas in
   [`results/national/unmapped_priority.csv`](results/national/unmapped_priority.csv).

## Limits

Satellite maps miss small, mixed and shaded plots, especially in the south. No field data were collected. The models
describe association, not cause, and the results guide choices among areas, not among plots of land.

## Data

| Layer | Source | Licence |
|---|---|---|
| Farmland, buildings, highways | OpenStreetMap, Geofabrik extract of 23 December 2026 | ODbL © OpenStreetMap contributors |
| Cropland | ESA WorldCover 2021; Digital Earth Africa 2019; Potapov et al. 2019 | providers' terms |
| Population | WorldPop 2020 | CC BY 4.0 |
| Boundaries | GADM 4.1 | GADM terms |

URLs, dates and checksums are in [`data/raw/provenance-national.json`](data/raw/provenance-national.json). The raw layers
(about 760 MB) are not in git. The table used in the analysis is
[`data/processed/national/lga_analysis.csv`](data/processed/national/lga_analysis.csv).

## Reproduce it

```bash
bash analysis/national/run_national.sh     # analysis, about 4 minutes once the raw layers are in place
python scripts/build_submission.py         # paper, supplement, title page and cover letter, with checks
python scripts/build_walkthrough.py        # the video; needs ffmpeg
python scripts/verify_readme_claims.py     # checks the numbers on this page against the results
```

Environment: R 4.5.2 with `sf`, `terra`, `spdep`, `INLA` and `MASS`; Python 3.12; Quarto.

## Earlier five-city results are superseded

`analysis/spatial/`, `results/tables/`, `results/figures/`, `docs/methodology.qmd` and `docs/spatial-report.qmd` come from
a first analysis that searched only five city areas. **Please do not cite those findings** (Moran's *I* 0.300, a 66% fall
in density per doubling of area): the partial search largely produced them. The national analysis replaces them. The
check is `analysis/spatial/13_sampling_frame_check.R`.

## Citing this work

> Bannister, J. Z. (2026). *Can volunteered maps show planners which farmland to protect? A national test across
> Nigeria's local government areas.* Manuscript in preparation.

## Licence

The author's own work here (code, text, figures, tables) is licensed **[CC BY 4.0](LICENSE)**, © 2026 Jerry Zachary
Bannister. Source data remain under their providers' terms. The music in `urbanag-walkthrough-moi-je-prouve.mp4` is not
covered; see [`CREDITS-walkthrough.md`](CREDITS-walkthrough.md).

`abandoned/` holds an unrelated, retired survey paper by a different author, kept for recoverability only.
