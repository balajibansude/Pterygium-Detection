# Literature Search Protocol

**Project:** deep-learning pterygium detection and exploratory analysis of recorded clinical grades.

**Version 1:** search executed on 2026-10-03.

**Status:** structured scoping search, documented to be reproducible. It is **not** a PRISMA systematic review: there was one screener, no second reviewer and no registered protocol.

**Evidence files:**

| File | Contents |
|---|---|
| `LITERATURE_MATRIX.csv` | Included records, one row per paper |
| `working_notes/lit_image.md` | Image-AI search: query log and per-paper notes |
| `working_notes/lit_multimodal.md` | Fusion, tabular and guideline search: query log and per-paper notes |
| `working_notes/papers_summary.md` | Full-text summaries of the local PDFs |
| `working_notes/crossref_verification_log.csv` | Re-verification of every DOI on Crossref |
| `working_notes/journals.md` | Notes on candidate journals |

---

## 1. Review questions

| # | Question |
|---|---|
| Q1 | What AI systems exist for pterygium **detection**, **grading or extent**, **segmentation or measurement**, and **recurrence**? What does each system actually **feed into the model**? |
| Q2 | Has any published system combined anterior-segment or eye images **with structured clinical variables** (age, sex, visual acuity, refraction, lens status, keratometry, clinical grade, …) **in one trained predictive model** for pterygium presence, extent, severity or recurrence? |
| Q3 | Which machine-learning models use **only structured clinical data** for pterygium-related targets? |
| Q4 | What image + structured-data fusion designs exist in **wider ophthalmology**, and what do they show about added value? |
| Q5 | Which **reporting guidelines** apply (CLAIM, TRIPOD+AI, STARD-AI, …)? |
| Q6 | Where did the **BR-Pterygium** dataset come from, and has anyone used it before? |

## 2. Sources actually used

| Source | How it was accessed | Used for |
|---|---|---|
| **PubMed / MEDLINE** | NCBI E-utilities (`esearch`, `esummary`, `efetch`) | Q1–Q5; hit counts; abstracts |
| **Europe PMC** | REST API (`/search`; `fullTextXML` for open-access full text). Includes PMC and preprints (`SRC:PPR`). | Q1–Q5; full-text reads; preprints |
| **Crossref** | REST API: `/works/<DOI>` for verification; `query.bibliographic` for discovery (2,285 pterygium records since 2015, screened by title) | Finding IEEE, Springer, SPIE and regional-journal papers; verifying **every** DOI |
| **Semantic Scholar / OpenAlex** | Public APIs | Abstracts when PubMed lacked them |
| **General web search** | Search engine (15 image queries, 6 fusion queries; listed in the working notes) | Grey literature; dataset origin |
| **NLM Catalog; journal websites** | Web | Journal indexing; author guidelines |
| **Local PDFs** (`Research Papers/`) | `pdftotext`, read in full | 9 unique papers (r1 and r5 are byte-identical) |

### Not used, or not accessible (coverage gaps)

- **No access:** Google Scholar, Scopus, Web of Science, IEEE Xplore's native search, Embase, CNKI, Wanfang and other Chinese-language databases. IEEE and Springer content was reached only through Crossref metadata and web search.
- **Blocked by Cloudflare or login:**
  - Roboflow Universe (dataset page)
  - Springer chapter pages
  - SCImago (journal rankings)
  - several publisher sites: ARVO, BMJ, ScienceDirect, MDPI
- **Full text not accessible:** e.g. Liu Z et al. 2026, *Am J Pathol*.

## 3. Date range and languages

- **Primary window:** 2015-01-01 to 2026-10-03, with priority on 2020–2026 and especially 2024–2026.
- **Earlier work** was included when foundational, e.g. the 2012 "Brazil Pterygium" image database and pre-deep-learning image-analysis methods.
- **Language:** English titles and abstracts. Chinese-language journals were not searched.

## 4. Exact queries

All searches were run on 2026-10-03. Hit counts are the totals each API reported. Europe PMC queries without field tags search full text, which inflates counts with passing mentions.

### 4.1 Required image-AI queries (Europe PMC all-field / PubMed default)

| # | Query | Europe PMC | PubMed |
|---|---|---:|---:|
| 1 | `pterygium deep learning` | 403 | 33 |
| 2 | `pterygium artificial intelligence` | 427 | 48 |
| 3 | `pterygium detection anterior segment photographs` | 202 | 7 |
| 4 | `pterygium severity grading CNN` | 42 | 0 |
| 5 | `pterygium semantic segmentation` | 34 | 6 |
| 6 | `pterygium slit-lamp photographs` | 516 | 20 |
| 7 | `explainable AI pterygium` | 26 | 1 |
| 8 | `pterygium external validation` | 498 | 13 |
| 9 | `pterygium systematic review meta-analysis deep learning` | 69 | 1 |
| 10–17 | supplementary: `pterygium machine learning`, `… convolutional neural network`, `… smartphone`, `… recurrence prediction machine learning`, `… segmentation`, `… neural network`, `… automated detection`, `… image classification` | see `working_notes/lit_image.md` §1a | |

### 4.2 Screening queries (main candidate sets)

- **Europe PMC (308 hits, all titles screened):**

  `(TITLE:"pterygium" OR ABSTRACT:"pterygium" OR TITLE:"pterygia") AND ("deep learning" OR "artificial intelligence" OR "machine learning" OR "neural network" OR "convolutional" OR "segmentation" OR "computer vision" OR "computer-aided" OR "automated" OR "transformer" OR "YOLO" OR "classification") AND PUB_YEAR:[2015 TO 2026]`

- **Europe PMC (62 hits):** multi-disease models that mention pterygium. Exact string in `working_notes/lit_image.md` §1b.

- **Crossref:** `query.bibliographic=pterygium`, `filter=from-pub-date:2015-01-01`. All 2,285 records were pulled and their titles regex-filtered for AI, segmentation and detection terms.

### 4.3 Fusion, tabular and multimodal queries (required terms included)

| Source | Query | Hits |
|---|---|---:|
| PubMed | `pterygium clinical features machine learning` | 2 |
| PubMed | `pterygium demographic clinical parameters prediction` | 1 |
| PubMed | `pterygium multimodal learning` | 4 |
| PubMed | `pterygium recurrence prediction` | 36 |
| PubMed | `pterygium nomogram` | 5 |
| PubMed | `pterygium AND (clinical data OR clinical information OR metadata) AND (deep learning OR artificial intelligence)` | 9 |
| PubMed | `(pterygium[tiab]) AND (machine learning[tiab] OR deep learning[tiab] OR artificial intelligence[tiab] OR neural network[tiab]) AND (clinical[tiab] OR demographic[tiab] OR age[tiab])` | 28 |
| Europe PMC | `TITLE_ABS:"pterygium" AND ("multimodal" OR "multi-modal" OR "fusion")` | 136 |
| Europe PMC | `"pterygium" AND ("deep learning" OR "convolutional") AND ("clinical metadata" OR "tabular" OR "clinical variables" OR "multimodal fusion" OR "late fusion" OR "early fusion")` | 25 |
| Europe PMC | `"pterygium" AND "multilayer perceptron"` | 20 |
| Europe PMC | `ophthalmology image tabular data fusion` | 174 |
| Europe PMC | `anterior segment image clinical metadata fusion` | 303 |
| Europe PMC | `multimodal ophthalmic diagnosis` | 5,490 (only the top 30–50 by relevance were screened) |

The full log of 31 PubMed and Europe PMC queries and 6 web queries is in `working_notes/lit_multimodal.md` §1.

### 4.4 Guideline and dataset-origin queries

- **Guidelines:** Crossref `query.bibliographic` with the titles of CLAIM 2024, TRIPOD+AI, STARD-AI, TRIPOD-LLM, DECIDE-AI, CONSORT-AI, SPIRIT-AI and PROBAST+AI.
- **Dataset origin:** web searches for `BR-Pterygium`, `Gobira roboflow`, `"Cópia de" pterygium`, `"Brazil Pterygium" database` and related terms (listed in `working_notes/lit_image.md` §1c).
- **Local evidence on the dataset** (`Datasets/BR-Pterygium Dataset.v2i.folder/README.roboflow.txt`): the source URL `universe.roboflow.com/mauro-gobira/br-pterygium-dataset`, licence CC BY 4.0, and the pre-processing steps.

## 5. Eligibility criteria

### Included

- **Pterygium studies:** primary studies that apply AI or automated image analysis (deep learning, classical machine learning, segmentation, measurement) to pterygium detection, grading, extent, recurrence or related prediction.
- **Clinical-data studies:** machine-learning or statistical prediction models for pterygium that use structured clinical data (for Q3).
- **Multi-disease studies** in which pterygium is an explicit class.
- **Wider multimodal ophthalmology:** studies that combine images with structured clinical data in one model (for Q4). These are included selectively, as illustrations, not exhaustively.
- **Reviews:** systematic reviews, meta-analyses and narrative reviews of pterygium AI or corneal/anterior-segment AI.
- **Reporting guidelines** relevant to imaging AI and prediction models.

### Excluded

- Pterygium studies with no automated or predictive component: purely surgical, epidemiological or histological work, unless it is a clinical prediction model.
- Imaging that is not AI (e.g. AS-OCT descriptive studies).
- Duplicate publications. The same dataset under different titles was kept, with the overlap noted.
- Records with no retrievable abstract or metadata.

### Classification rule for model inputs (strict)

A paper is classed as **image + structured fusion (C6)** only if its methods state that structured variables **enter the same trained predictive model** as image-derived information. Demographics reported in a baseline table, or analysed separately, **do not** count; those papers are C5. Each matrix row records the variables actually used, taken from the text that was accessed.

## 6. Screening procedure

1. **Title screen** of every API result set, with full-text searches restricted by field tags where the hit counts were noisy.
2. **Abstract screen** of every candidate.
3. **Full-text read** for open-access candidates: Europe PMC full-text XML, read with targeted extraction of methods and results, plus the 9 local PDFs read in full.

   **Final matrix:** 130 records, of which 31 were read in full text, 45 as abstracts only, and 54 as metadata or snippets only.

   **Category counts:** C1 31, C2 16, C3 12, C4 13, C5 1, C6 1, C7 23, C8 4, reviews 13, guidelines 12, dataset/other 4.
4. **Data extraction** into the working notes, then merged into `LITERATURE_MATRIX.csv`.
5. **Verification:**
   - Every DOI was re-queried on Crossref and its title, year and journal compared (`crossref_verification_log.csv`). Results: 126 verified; 2 year mismatches, corrected (L036, L128); 1 record with no DOI (He 2022); 1 DataCite DOI (arXiv).
   - An independent random re-check of 12 DOIs, plus every DOI cited in `EXISTING_SYSTEMS_AND_NOVELTY.md`, matched on Crossref.
   - Each paper has an **access level**: `FULL_TEXT_READ`, `ABSTRACT_ONLY` or `METADATA_SNIPPET_ONLY`.
   - Performance figures are cited from the **primary study** where possible. The source of each figure is recorded in the `metrics_source` column.
6. **Screening was done by one reviewer**, AI-assisted. There was no independent second screener and no formal risk-of-bias assessment; we relied on the QUADAS-2 results of Tiong et al. 2025 for the studies that review covers.

**Known problem with secondary sources:** the local reviews (r7–r10) were found to contain transcription errors relative to the primary papers (`working_notes/papers_summary.md`).
- **Example:** Tiong 2025 Table 1 reports Fang 2022's referable-pterygium *sensitivities* as specificities.
- **Example:** the Tiong 2025 abstract says no included study had external validation, but Fang 2022 had two external test sets.

For this reason, review-reported numbers are never used when the primary paper is accessible.

## 7. Limitations of this search

1. **Not a systematic review.** One screener, no second-reviewer agreement, no registered protocol. The search must not be described as exhaustive.
2. **Database coverage gaps** (§2): no Scopus, Web of Science, Embase, native IEEE Xplore search, Google Scholar or Chinese-language databases. Conference papers on pterygium (IEEE, SPIE, Springer LNCS) are well represented in Crossref metadata but were mostly not read in full.
3. **Abstract-only extraction** for most non-open-access papers. In those papers, the "variables used by the model" field reflects the abstract only and could miss clinical inputs described in the methods.
4. **Broad multimodal queries** (thousands of hits) were screened by relevance ranking only. The wider ophthalmology fusion literature (Q4) is **illustrative, not complete**.
5. **Fast-moving field:** several 2026 papers are early-access, and a search on another date will return different counts.
6. **Dataset origin is unconfirmed:** the Roboflow page could not be opened, and no published paper names "BR-Pterygium".

**Allowed wording that follows from these limits:**
- "Not identified in the searched sources" is allowed.
- "No such system exists" is **not** allowed.

## 8. Update plan before submission

| When | Action |
|---|---|
| **About 2 weeks before submission** (target 2026-10-20) | Re-run every query in §4 with the same strings; record the new hit counts and screen the new records. Re-check the early-access 2026 papers for final citation details. |
| **Before submission** | Ask an institutional library (if available) to run the core queries in **Scopus, Web of Science and Embase**, and IEEE Xplore natively. Record the results in an appendix to this protocol. |
| **Before submission** | Obtain full text for the key abstract-only papers, especially any whose methods could contain clinical inputs, and re-check the C5/C6 classification. |
| **At submission** | Re-verify every reference DOI on Crossref, and check that no cited paper has been retracted (Retraction Watch / Crossref `update-to`). |
| **During revision** | Repeat the update and document every change in a version-2 section of this file. |
