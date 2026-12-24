# Can volunteered maps show planners which farmland to protect?

**A national test across Nigeria's 774 local government areas**

[![Status](https://img.shields.io/badge/status-submitted-blue)](#status)
[![Licence: CC BY 4.0](https://img.shields.io/badge/licence-CC%20BY%204.0-blue)](LICENSE)
[![R 4.5.2](https://img.shields.io/badge/R-4.5.2-276DC3)](renv.lock)

**Author:** Jerry Zachary Bannister, Statistician, Abubakar Tafawa Balewa University (ATBU), Bauchi, Nigeria ·
[ORCID 0009-0002-3302-9558](https://orcid.org/0009-0002-3302-9558) · <jzbannister@atbu.edu.ng>

## Contents

[Status](#status) · [Video](#video) · [The question](#the-question) · [Findings](#what-we-found) ·
[Methods and equations](#methods-and-equations) · [Planning advice](#what-it-means-for-planning) · [Limits](#limits) ·
[Data](#data) · [Reproduce it](#reproduce-it) · [Repository layout](#repository-layout) · [Citing](#citing-this-work) ·
[Licence](#licence)

## Status

**Submitted** to *Applied Spatial Analysis and Policy* (Springer) on 24 December 2026. It has not been peer reviewed yet.

**Read:** [`manuscript/manuscript.qmd`](manuscript/manuscript.qmd) and
[`manuscript/supplementary.qmd`](manuscript/supplementary.qmd).

## Video

[![Title frame of the walkthrough video with a play button. Click to open the video](docs/media/poster.png)](https://cdn.jsdelivr.net/gh/batestguy/urban-agriculture-nigeria-spatial@master/urbanag-walkthrough.mp4)

**[Watch the walkthrough](https://cdn.jsdelivr.net/gh/batestguy/urban-agriculture-nigeria-spatial@master/urbanag-walkthrough.mp4)**
(just over two minutes, captioned, no sound) ·
[direct download](https://github.com/batestguy/urban-agriculture-nigeria-spatial/raw/master/urbanag-walkthrough.mp4)

| | |
|---|---|
| ![Video frame: two maps of Nigeria, satellite cropland on the left and volunteer-mapped farmland on the right, with different patterns](docs/media/shot-two-maps.png) | ![Video frame: chart of the share of cropland captured when 10, 20 or 30 per cent of land is protected](docs/media/shot-targeting.png) |
| Two different pictures of the same country | What a planner would lose |
| ![Video frame: clustering score of 0.22 for the whole country, 0.30 for five city areas with the rest set to zero, and 0.60 for farms placed at random in those areas](docs/media/shot-partial-search.png) | ![Video frame: four planning steps, starting from satellite cropland](docs/media/shot-steps.png) |
| A partial search creates a false pattern | Four steps for planning |

## The question

Planners who want to protect farmland need to know where it is. OpenStreetMap is free and covers the whole country, but
volunteers map some places far more than others. If an agency used it to choose where to protect farmland, how much would
it miss?

## What we found

![Four maps of Nigeria by local government area: satellite cropland, mapped farmland features, mapped highways, and significant high clusters](results/national/fig1_maps.png)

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

### What goes with more mapped farmland

Rate ratios for one standard deviation more of each measure, with 95% credible intervals. A value of 1 means no
association.

| Measure | Model 2: mapping effort | Model 3: with spatial effect |
|---|---|---|
| Satellite cropland share | 1.36 (1.16 to 1.59) | 0.77 (0.50 to 1.19) |
| Mapped buildings per person | 1.21 (0.99 to 1.48) | 1.33 (1.05 to 1.69) |
| Mapped highway density | 4.45 (3.31 to 5.98) | 6.61 (4.58 to 9.57) |
| Population density | 0.56 (0.43 to 0.74) | 0.48 (0.33 to 0.70) |

![Rate ratios from the three models. Mapped highway density stands far to the right of the others](results/national/fig2_models.png)

### How much cropland each map would protect

Share of the country's satellite cropland captured, by the share of land an agency can protect. The range for random
choice covers 95% of 999 random orderings.

| Land protected | Satellite map | Volunteered map | Random choice |
|---|---|---|---|
| 10% | 22% | 11% | 10% (8 to 12) |
| 20% | 41% | 22% | 20% (17 to 22) |
| 30% | 56% | 29% | 30% (27 to 33) |

![Share of satellite cropland captured when areas are chosen by satellite cropland, by the volunteered map, or at random](results/national/fig3_targeting.png)

## Methods and equations

The unit is the local government area (LGA), written $i$. It has area $A_i$, a count $y_i$ of mapped farmland features,
satellite cropland share $c_i$, $B_i$ mapped buildings, $H_i$ mapped highway segments and $P_i$ residents.

**1. Agreement between maps.** Spearman's rank correlation, where $R(\cdot)$ is the rank of an LGA. Intervals come from
999 bootstrap samples of LGAs.

```math
\rho = \mathrm{corr}\left( R\!\left(\frac{y_i}{A_i}\right),\; R(c_i) \right)
```

**2. Count models.** The counts vary far more than a Poisson model allows and many are zero, so Models 1 and 2 are negative binomial
with area as an offset. Model 1 has only the cropland term. Model 2 adds mapping effort and population density.

```math
y_i \sim \mathrm{NegBin}(\mu_i, \theta), \qquad \mathrm{Var}(y_i) = \mu_i + \frac{\mu_i^2}{\theta}
```

```math
\log \mu_i = \log A_i + \beta_0 + \beta_1 z^{\mathrm{crop}}_i + \beta_2 z^{\mathrm{bld}}_i + \beta_3 z^{\mathrm{hwy}}_i + \beta_4 z^{\mathrm{pop}}_i
```

Each $z$ is a standardised logarithm, of $c_i + 0.001$, $(B_i+1)/P_i$, $(H_i+1)/A_i$ and $P_i/A_i$ in turn. The rate ratio
for one standard deviation is $\mathrm{RR}_k = e^{\beta_k}$.

**3. Spatial effect.** Model 3 is a Poisson model with a BYM2 term $b_i$ for each LGA. It mixes a part shared with
neighbours, $u^{\ast}_i$, and an independent part, $v_i$. The share $\phi$ says how much is spatial.

```math
y_i \sim \mathrm{Poisson}(\mu_i), \qquad \log \mu_i = \log A_i + \beta_0 + \sum_{k=1}^{4} \beta_k z_{ki} + b_i, \qquad b_i = \sigma \left( \sqrt{1-\phi}\, v_i + \sqrt{\phi}\, u^{\ast}_i \right)
```

Models are fitted with integrated nested Laplace approximations (R-INLA).

**4. Clustering.** Moran's *I* for values $x_i$ in $n$ LGAs. The weights $w_{ij}$ share one unit equally among the LGAs that
touch $i$. Significance uses 999 permutations. Local clusters use 9,999, with a 5% false discovery rate.

```math
I = \frac{n}{\sum_i \sum_j w_{ij}} \cdot \frac{\sum_i \sum_j w_{ij} (x_i - \bar{x})(x_j - \bar{x})}{\sum_i (x_i - \bar{x})^2}
```

**5. Targeting.** Rank the LGAs by a map, then add whole LGAs in order until the next one would pass a share $b$ of the land.
Call the chosen set $S_b$. The score is the share of all satellite cropland inside it.

```math
C(b) = \frac{\sum_{i \in S_b} c_i A_i}{\sum_i c_i A_i}, \qquad \sum_{i \in S_b} A_i \le b \sum_i A_i
```

The satellite ranking is a ceiling, because the same map supplies the score. The fair comparison is the volunteered map
against random choice.

The full account, with robustness checks and changes made after the first results, is in the paper.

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

## Repository layout

| Folder or file | What it holds |
|---|---|
| [`analysis/national/`](analysis/national) | The analysis behind the paper, run by `run_national.sh` |
| [`results/national/`](results/national) | Every table and figure the paper reads its numbers from |
| [`data/processed/national/`](data/processed/national) | The analysis table and mapped features |
| [`manuscript/`](manuscript) | The paper, supplement, title page and cover letter |
| [`scripts/`](scripts) | Data download, paper and video builds, and checks |
| [`docs/decisions.md`](docs/decisions.md) | Why the analysis is the way it is |

## Earlier five-city results are superseded

`analysis/spatial/`, `results/tables/`, `results/figures/`, `docs/methodology.qmd` and `docs/spatial-report.qmd` come from
a first analysis that searched only five city areas. **Please do not cite those findings** (Moran's *I* 0.300, a 66% fall
in density per doubling of area): the partial search largely produced them. The national analysis replaces them. The
check is `analysis/spatial/13_sampling_frame_check.R`.

## Citing this work

> Bannister, J. Z. (2026). *Can volunteered maps show planners which farmland to protect? A national test across
> Nigeria's local government areas.* Manuscript submitted for publication.

## Licence

The author's own work here (code, text, figures, tables) is licensed **[CC BY 4.0](LICENSE)**, © 2026 Jerry Zachary
Bannister. Source data remain under their providers' terms. The music in `urbanag-walkthrough-moi-je-prouve.mp4` is not
covered; see [`CREDITS-walkthrough.md`](CREDITS-walkthrough.md).

`abandoned/` holds an unrelated, retired survey paper by a different author, kept for recoverability only.
