# Submission package — *Food Security* (Springer)

**Prepared 2026-12-05.** Venue decision and its evidence: `docs/decisions.md` D-22. The rejection
that forced the move: D-21.

> **Status: prepared, NOT submitted.** Nothing here has been sent to Springer. Upload requires the
> author's go-ahead, and three items below are the author's to supply.

## 1. The venue

| Field | Value |
|---|---|
| Title | *Food Security* — The Science, Sociology and Economics of Food Production and Access to Food |
| Publisher | Springer |
| ISSN / e-ISSN | 1876-4517 / 1876-4525 |
| Scopus | **INDEXED**, sourceId 19500157549 (Elsevier serial-title API, 2026-12-05) |
| Cost to author | **Free via the subscription route** — "publication free of charge" (Springer's own journal page) |
| Impact factor | 4.5 (2025); 5-year 7.7 |
| Median to first decision | 36 days |
| Publishing model | Hybrid (Open Choice optional; declining it costs nothing) |

## 2. Requirement-by-requirement compliance

Verified against the journal's own submission guidelines (fetched 2026-12-05,
`.scratch/foodsecurity_guidelines.txt`).

| Requirement | Status |
|---|---|
| Research Article structure: Title, Abstract, Keywords, Introduction, Materials and Methods, Results, Discussion, References, Figures, Tables, bios | **Met** — restructured |
| Results and Discussion as **separate** sections | **Met** (were already separate) |
| No "Methodology"/"Background"/"Data" style headings | **Met** — `Methods` renamed; `Study area` and `Literature review` demoted to subsections |
| ~8,000 words excluding abstract/keywords/refs/figures/tables | **Met** — body ≈4,755 words |
| Abstract: one paragraph, no citations, no undefined abbreviations | **Met** — ~198 words, one paragraph |
| Title < 25 words | **Met** — 8 words |
| Running title ≤ 70 characters | **Met** — see §3 |
| **Mandatory line numbering** | **Met** — `scripts/add_line_numbers.py` injects continuous numbering |
| Word (.docx) submission | **Met** — `manuscript.docx` |
| ≤ 3 heading levels | **Met** — max depth is 3 |
| "Statements and Declarations" block with Competing interests, Funding, Ethics approval, Consent, Data availability, Code availability, Author contributions, Acknowledgements | **Met** — consolidated into one section |
| APA 7 references | **Met** — already built with `csl: apa.csl` |
| LLM use documented **in the Methods section** | **Met** — `## Use of generative AI tools` now sits inside Materials and Methods |
| Author bios, 50–150 words | **Met (draft)** — 78 words; author should confirm wording |
| Author photos | **Author's call** — the journal accepts an explicit refusal |
| **≥ 4 suggested reviewers, ≥ 2 countries, not ATBU, with emails** | **Action required** — see §4 |

## 3. Running title

> Urban agriculture concentration in Nigerian cities

49 characters (limit 70).

## 4. Suggested reviewers — **2 of 4 emails verified**

Affiliations below were verified against the published papers via OpenAlex (2026-12-05). Emails
were then traced to sources that actually publish them; **two are verified and three are not**.
The journal requires at least four reviewers from at least two countries, with name, email,
affiliation and a specific justification each. **The list cannot be submitted as it stands:** two
addresses are still missing, and no address was guessed.

| # | Name | Affiliation | Country | Email status |
|---|---|---|---|---|
| 1 | Benjamin Herfort | Heidelberg University / HeiGIT | Germany | **Verified** — publisher `mailto:` link on the Nature Communications article, and the HeiGIT team page |
| 2 | Alexander Zipf | Heidelberg University / HeiGIT | Germany | **Verified** — HeiGIT team page `mailto:` link |
| 3 | Muki Haklay | University College London | United Kingdom | Not obtained — UCL returned 502/404 on every profile path tried |
| 4 | Enrico Gottero | Politecnico di Torino, Viale Mattioli 39, 10125 Torino | Italy | Not obtained — MDPI withholds the address; Polito staff URL returned 400 |
| 5 | Yana Prados | Czech University of Life Sciences Prague | Czechia | Not obtained |

**The addresses themselves are kept out of this file deliberately.** This repository is public on
GitHub, so committing colleagues' contact details would republish them; they live in
`.reviewers.local.md`, which is gitignored (`.gitignore:99`). Everything needed to write the
submission — names, affiliations, countries and justifications — is below.

**What was tried, so it is not repeated blindly:** MDPI landing page and PDF (CORS-blocked,
then address withheld), HeiGIT team and profile pages (success — that is where the two verified
addresses came from), UCL profile paths (502, then 404), Politecnico staff URL (400),
DuckDuckGo (bot challenge), Bing (no addresses in results), and server-side fetch of MDPI
(HTTP 403). Nature Communications was the only publisher that printed a corresponding address.

### Per-reviewer justification (required by the journal, and already written)

1. **Herfort** — lead author of the global OpenStreetMap building-completeness analysis
   (Nature Communications, 2023) on which this paper's coverage correction is directly built. He
   is the single most qualified person to judge whether the exposure control is specified
   correctly.
2. **Zipf** — head of HeiGIT and a co-author of that same completeness work; a GIScience
   authority on volunteered geographic information quality at scale.
3. **Haklay** — author of the foundational critique of VGI quality (2010) that this study treats
   as a hypothesis to be tested rather than an assumption. Best placed to judge whether the test
   is adequate.
4. **Gottero** — works on spatial approaches to urban and peri-urban agriculture; represents the
   agricultural rather than the geospatial side of the paper's readership.
5. **Prados** — works on drivers of urbanisation and land-use change in African cities, which is
   the peri-urban land-conversion pressure this paper's policy argument rests on.

Four countries are represented (DE, GB, IT, CZ) and none is ATBU. Reviewers 1–3 are cited in the
manuscript, which is normal and permitted. **Do not submit the list until every email is
verified** — and, separately, consider whether naming a cited author as a reviewer is the
impression you want to give; an uncited specialist may read better.

### The alternative, if the remaining addresses cannot be found

Swap 3–5 for scholars whose institutional pages publish addresses openly. Heidelberg/HeiGIT
worked because it publishes `mailto:` links on its team page; universities that do the same are
much easier to satisfy this requirement with. Ask the author before substituting names, since
reviewer choice is a professional judgement, not a clerical one.

## 5. Cover letter (draft)

> Dear Editors,
>
> I am pleased to submit "Where urban agriculture concentrates in Nigerian cities: A spatial
> analysis with coverage correction" for consideration as a Research Article in *Food Security*.
>
> Urban agriculture is widely promoted as a lever for urban food security in Nigeria, yet its
> spatial distribution has rarely been measured: the evidence base is dominated by single-city
> household surveys that cannot say where cultivation concentrates, and therefore cannot tell a
> planner which land to protect. This study supplies that layer. It extracts cultivated-land
> features from OpenStreetMap for five Nigerian cities and analyses their distribution across 774
> Local Government Areas, using Moran's I, false-discovery-rate-controlled local indicators, a
> join-count test and Ripley's K, with scale modelled by negative binomial regression using area
> as an exposure offset.
>
> The central methodological problem is that volunteered geographic information is contributed
> unevenly, so a map of cultivation is easily mistaken for a map of mapping effort. The paper
> confronts this directly: every spatial finding is tested against an independent per-area
> measure of mapping completeness. Density is strongly clustered (Moran's I = 0.300) and falls by
> about 66 per cent per doubling of local government area, and the effect strengthens under
> coverage control. The same data analysed without that control would have supported a climate
> conclusion the data cannot carry; that hypothesis is withdrawn and the withdrawal reported as
> part of the contribution.
>
> The findings speak directly to the journal's remit: because cultivation concentrates in a small
> number of identifiable areas, targeted rather than blanket agricultural land protection becomes
> feasible. The manuscript is original, is not under consideration elsewhere, and all data are
> openly licensed with provenance frozen to disk. I am the sole author and declare no competing
> interests.
>
> Thank you for considering this work.
>
> Yours sincerely,
> Jerry Zachary Bannister
> Statistician, Abubakar Tafawa Balewa University (ATBU), Bauchi, Nigeria
> jzbannister@atbu.edu.ng · ORCID 0009-0002-3302-9558

## 6. What changed in the manuscript for this venue

All changes are in `manuscript/manuscript.qmd`; the numbers were not touched, and the claims gate
still passes 54/54.

- `# Methods` → `# Materials and Methods`.
- `# Literature review` → `## Literature review` under Introduction; its three subsections → `###`.
- `# Study area` → `## Study area`, moved inside Materials and Methods.
- `# Conclusion` → `## Conclusion`, as the final subsection of Discussion (the journal's format
  ends at Discussion).
- `# Data and code availability`, `# Funding`, `# Author Contributions`, `# Declaration of
  Interest` → merged into `# Statements and Declarations` with the journal's subheadings.
- `# Declaration of Generative AI Use` → `## Use of generative AI tools`, **inside Materials and
  Methods**, because Springer requires LLM use to be documented there rather than declared
  separately.
- `# Supplementary Material` → `# Supplementary Information` (Springer's term).
- **Removed** `# Additional Reading` and `# Key Terms and Definitions`. Neither is part of the
  journal's article format; "Additional Reading" also duplicated four entries already in the
  reference list, and "Key Terms" was a TeMA-era requirement. Recoverable from git history.
- **Added** `# Author Biography` (required by the journal).
- Fixed a pre-existing dangling cross-reference: `(@fig-extent)` pointed at a figure that does not
  exist in the manuscript, and rendered literally as "(@fig-extent)". It now points to the
  supplementary information.
- Replaced hard-coded "Section 2 / 4.3 / 5.1 / 5.5" cross-references with named references, which
  the restructure would otherwise have made wrong.

## 7. Build and verification

```
cd manuscript && quarto render manuscript.qmd --to docx
python scripts/fix_docx_trp.py
python scripts/normalize_docx_meta.py
python scripts/add_line_numbers.py          # Food Security: line numbering is mandatory
python scripts/verify_trp_format.py
python scripts/verify_author_block.py
Rscript analysis/spatial/verify_manuscript_claims.R
```

Observed on 2026-12-05: format gate **all checks passed**; claims gate **54 passed, 0
discrepancies**; `document.xml` parses and carries `lnNumType`.

`verify_author_block.py` reports 3 failures, all of the form `.codewhale/state/*` contains
"YohannaPaper". Those are agent state files, they are gitignored (`.gitignore:61`), they are not
part of any submission artefact, and the rendered `manuscript.docx` contains no stale name. The
gate scans the working tree including ignored directories; that is a pre-existing blind spot, not
a problem with the manuscript.

## 8. Open items before upload

1. **Two reviewer emails** (§4). Two of the four required are verified; Haklay and Gottero (or
   replacements) still need addresses. Nothing has been guessed.
2. **An Editorial Manager account.** `editorialmanager.com/fose` requires a username and password;
   the author does not currently have a session there. Registration is the author's step.
3. **Author photo or explicit refusal** — the journal accepts either.
4. **Bio wording** — confirm or edit the 78-word draft.
5. **Open Choice** — decline it. It is optional and costs nothing to decline; the subscription
   route is free.

Nothing has been submitted. The upload itself is the one step that has not been attempted, because
it needs (2) and cannot be undone.
