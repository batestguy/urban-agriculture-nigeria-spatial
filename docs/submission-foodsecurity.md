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

## 4. Suggested reviewers — **complete: 4 verified, 2 countries**

The journal requires at least four reviewers, from at least two countries, none at ATBU, each with
name, email, affiliation and a specific justification. **That requirement is now met.** Every
address was taken from a page that publishes it itself — nothing was guessed.

| # | Name | Affiliation | Country | Email |
|---|---|---|---|---|
| 1 | Benjamin Herfort | Heidelberg University / HeiGIT | Germany | verified |
| 2 | Alexander Zipf | Heidelberg University / HeiGIT | Germany | verified |
| 3 | Monika Kuffer | University of Twente, ITC | Netherlands | verified |
| 4 | Richard V. Sliuzas | University of Twente, ITC | Netherlands | verified |

**The addresses are deliberately not written here.** This repository is public on GitHub, so
committing colleagues' contact details would republish them. They are in `.reviewers.local.md`,
which is gitignored (`.gitignore:99`) and confirmed invisible to `git status`.

### Per-reviewer justification (required by the journal)

1. **Herfort** — lead author of the global OpenStreetMap building-completeness analysis (Nature
   Communications, 2023) on which this paper's coverage correction is directly built. The single
   most qualified person to judge whether the exposure control is specified correctly.
2. **Zipf** — head of HeiGIT and co-author of that same completeness work; an authority on
   volunteered geographic information quality at scale.
3. **Kuffer** — professor at ITC Twente working on urban remote sensing and deprivation mapping in
   African cities. Best placed to judge whether the OpenStreetMap feature extraction and the
   city-bounding-box definition are defensible for this setting.
4. **Sliuzas** — professor emeritus at ITC Twente, urban planning and GIS for cities in the Global
   South. Suited to judging the land-policy argument the paper draws from its spatial results.

### Honest weaknesses of this list

- **It is uniformly geospatial.** None of the four is a food-security or agricultural economist.
  That is the right composition for judging a coverage-correction method, and the wrong
  composition for judging the journal's central subject. The strong original picks — Haklay (UCL),
  Gottero (Politecnico di Torino), Prados (Czech ULS) — are better disciplinary fits but their
  addresses could not be verified. **If the author can supply one of them from the paper directly,
  swap it in for Sliuzas**, who is emeritus and the least available of the four.
- **Herfort and Zipf are cited in the manuscript.** Normal and permitted, but worth knowing.
- **Two pairs share an institution.** Allowed by the journal, which only bars the author's own
  institution.

### What was tried, so it is not repeated blindly

HeiGIT team page (success, two addresses), Nature Communications article `mailto:` (success), Twente
people pages (success, two addresses), MDPI landing page and PDF (address withheld, then
CORS-blocked), server-side fetch of MDPI (HTTP 403), UCL profile paths (502, then 404),
Politecnico staff URL (400), Wageningen person and search pages (404, then 500), Glasgow staff
(404 behind a cookie wall), DuckDuckGo (bot challenge), Bing (no addresses in results), PLOS search
(returned no article links). The pattern that works is an institution that publishes `mailto:`
links on its staff pages.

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

`verify_author_block.py` reports failures, all of them the same kind: its identity scan walks the
working tree including gitignored directories, so it matches the **stale on-disk folder name**
wherever it appears in agent state under `.codewhale/state/` (gitignored, `.gitignore:61`). No
submission artefact contains a stale name — the rendered `manuscript.docx` was scanned directly for
the old names and for the old folder name, and all are absent. The gate cannot distinguish "the
artefact contains X" from "a log file mentions X", which is a pre-existing blind spot in the gate,
not a problem with the manuscript. It also matches this document itself, because this document
quotes the names it is confirming are absent. Writing the old folder name here at all was a
mistake: this repository deliberately does not spell it (see `AGENTS.md`), precisely so the record
needs no edit when the pending folder rename lands.

## 8. Open items before upload

1. **An Editorial Manager account.** `editorialmanager.com/fose` requires a username and password;
   there is no session there. Registration is the author's step and the only remaining hard block.
2. **Author photo or explicit refusal** — the journal accepts either.
3. **Bio wording** — confirm or edit the 78-word draft.
4. **Open Choice** — decline it. It is optional and costs nothing to decline; the subscription
   route is free.
5. **Decide whether to swap a reviewer.** The four are all geospatial; §4 explains the trade and
   names the better-fitting alternatives.

Nothing has been submitted. The upload is the one step not attempted, because it needs (1) and
cannot be undone.

## 9. Independent review, 2026-12-05

A fresh read-only review was run against this document's §2 compliance table and §6 change list.
Its purpose was to catch defects introduced by the restructuring — the author of the changes is the
worst judge of them. Verdicts, with what was fixed and what was left for the author.

**Confirmed clean.** Structure matches the journal's prescribed skeleton (Results and Discussion
separate; no "Methodology"/"Background"/"Data" headings; max three heading levels). No prose in
either `.qmd` names a previous venue, Taylor & Francis, or a display-element cap. No `Section N`
cross-references survive. The declarations block contains all nine expected statements. The AI
statement sits inside Materials and Methods. The abstract is one paragraph and carries no citations.

**Defects found and fixed in this pass:**

1. **The abstract juxtaposed two numbers that do not belong together.** It read "falls by about 66
   per cent per doubling … strengthening under coverage control". The 66% is the negative binomial
   offset model (b = −1.551). The coverage-control comparison is a different model pair, where the
   fall moves from 50% (b = −1.001) to 63% (b = −1.421). So the effect does strengthen — but the
   sentence implied that the 66% itself grows, when the figure under coverage control is 63%,
   lower than 66%. Reworded to "and the scale effect strengthens rather than disappears under
   coverage control", which is what the data show. **This defect was pre-existing** — it was in the
   version submitted to African Geographical Review — and the claims gate could not catch it
   because it asserts the string "66 per cent per doubling" is present, not that the surrounding
   claim is coherent.
2. **A dangling hypothesis label of my own making.** My earlier rewrite of the cross-references
   turned "in Section 4.3" into "under Data collection" and left "H4 is not reported" standing. The
   paper never defines H4 (it says "a fourth question"), and the limitation is not in Data
   collection — it is in Results, under "A hypothesis the data could not test". Now reads "discussed
   in the Results, and are the reason a fourth hypothesis is not reported."
3. **The supplementary file stated a rule that no longer applies.** Its visible introduction said
   the material is supplementary "because the article is limited to six display elements". That was
   AGR's ceiling; Food Security imposes none. Replaced with the reason that holds at this venue.

**Defects found and NOT fixed — these are the author's calls:**

4. **Nothing to fix on supplementary duplication — the review's claim did not survive checking.**
   The review reported that five of the seven supplementary tables were "byte-for-byte duplicates"
   of main-text tables. Checked directly by extracting every `<w:tbl>` from both rendered files and
   hashing the cell text: the article carries **4** tables and the supplement **7**, and **zero** of
   the seven match a main-text table by content. They are different tabulations of adjacent
   quantities — S5 gives the scale coefficient in interpretable units (per e-fold, per doubling,
   per tenfold) where the article gives the raw coefficient and IRR; S6 quantifies the confound as
   correlations and medians where the article reports the models that use it. That is the
   arrangement the article's own sentence describes: the supplement "supplies the tabulations
   behind those values rather than claims additional to them". The reported defect was not real,
   and it is recorded here so the check is not repeated.
5. **No display is cited by number in the prose.** The tables and figures are generated inline at
   the point where they are discussed, so the argument flows without needing "as Table 3 shows".
   That is defensible, and common in rendered-from-source manuscripts. Worth knowing that a
   copy-editor may still ask for numbered cross-references.
6. **"A public repository link will be supplied on acceptance."** The withholding reason was
   blind review (D-19). Food Security does not use blind review, and the repository is already
   public on GitHub, so the sentence now withholds something that is neither withheld nor private.
   Left as is because changing it means publishing a URL in the manuscript, which is the author's
   decision.
