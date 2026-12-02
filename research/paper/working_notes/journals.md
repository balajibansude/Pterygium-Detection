# Journal shortlist: pterygium CNN benchmark + exploratory clinical grade ML

Compiled 2026-10-03. Read-only research; nothing in the project was changed.

## Access caveats (read first)
- **Blocked by Cloudflare (HTTP 403) for both curl and WebFetch:** scimagojr.com, tvst.arvojournals.org, arvo.org, bmjophth.bmj.com, sciencedirect.com, ophthalmologyscience.org, mdpi.com, plos.org/fees, doaj.org. web.archive.org was also unavailable (rate-limited or blocked).
- **SJR quartiles** below come from search-engine summaries of the scimagojr.com journal pages (the URL is listed). They are labelled **SNIPPET**: probably correct, but I could not open the page itself. Re-check each one in a browser before quoting it.
- **JCR quartiles:** "JCR quartile not verified (paywalled)" unless a publisher page states one. Where a publisher page shows a JIF, it is labelled "per publisher page".
- **MEDLINE status** was VERIFIED for all journals through the NLM Catalog E-utilities (efetch "Current Indexing Status"): https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=nlmcatalog&term=<ISSN>[issn]
- **Comparable articles** were VERIFIED through the Europe PMC REST API (titles, years and DOIs as returned).
- **Reporting guidance relevant to this manuscript:** CLAIM 2024 (imaging AI), TRIPOD+AI 2024 (prediction models, which covers the clinical-grade ML part), and STARD 2015 / STARD-AI 2025 (diagnostic accuracy). Upload completed checklists to any journal on this list, even where the journal does not require them.

---

## 1. Translational Vision Science & Technology (TVST), ARVO
- **Scope fit:** Strong. It covers translational and data-science vision research, and recent issues include rigour-focused anterior-segment AI papers.
- **Publisher:** ARVO, open access. VERIFIED (the journal's own editorial, https://tvst.arvojournals.org/article.aspx?articleid=2776501, which has a "Data Science" section).
- **Indexing:** MEDLINE, currently indexed. VERIFIED (NLM Catalog 101595919). Scopus is listed on SJR (SNIPPET). SCIE status UNVERIFIED.
- **SJR:** Q1 Ophthalmology and Q1 Biomedical Engineering, 2024. SNIPPET (https://www.scimagojr.com/journalsearch.php?q=21100827467&tip=sid). JCR quartile not verified (paywalled).
- **Article type:** "Translational Research" article (UNVERIFIED; the guideline page is blocked).
- **Limits:** UNVERIFIED (https://tvst.arvojournals.org/ss/forauthors.aspx returns 403).
- **APC:** USD 1,850, with a USD 350 discount for ARVO-member corresponding authors (so USD 1,500), plus USD 500 for a CC BY licence. Source: the 2015 "ARVO Embraces Open Access" editorial (https://tvst.arvojournals.org/article.aspx?articleid=2427735). The 2021 data-science editorial also cites USD 1,500 / 1,850. UNVERIFIED as a current price.
- **Waiver:** ARVO Publication Financial Assistance Program; ARVO membership is not required. Listed at https://www.arvo.org/publication-financial-assistance-program (VERIFIED only from the search snippet; the page is blocked).
- **Checklists, ethics and data statements:** UNVERIFIED.
- **Portal:** UNVERIFIED (ARVO uses ScholarOne).
- **Comparable articles (VERIFIED via Europe PMC):**
  - Anisotropy-Aware Cellular Automaton Framework for AI-Powered Pterygium Screening (2026), 10.1167/tvst.15.6.26
  - Leakage-Aware Visit-Level Benchmarking Reveals Representational Overlap in Deep Learning for Bacterial Versus Fungal Keratitis (2026), 10.1167/tvst.15.7.28. This is the same "honest benchmarking" genre as this manuscript.
  - A Deep Learning Model for Detecting the Eyes Receiving Glaucoma Medications Using Anterior Segment Images (2025), 10.1167/tvst.14.8.28
- **Review times:** UNVERIFIED.
- **External validation:** Reviewers will likely ask for it. The reproducibility, seed-stability and leakage framing may carry the paper without it.

## 2. BMJ Open Ophthalmology (BMJ)
- **Scope fit:** Good. It covers all of ophthalmology and accepts sound, modest studies.
- **Publisher:** BMJ Publishing Group, fully open access. VERIFIED (https://authors.bmj.com/open-access/options/ names an ophthalmology OA title). The journal site is blocked (403).
- **Indexing:** MEDLINE, currently indexed. VERIFIED (NLM 101714806). Scopus is listed on SJR (SNIPPET).
- **SJR:** 2024 SJR 0.908, Q2 Ophthalmology, H-index 28. SNIPPET (https://www.scimagojr.com/journalsearch.php?q=21100910195&tip=sid). JCR quartile not verified (paywalled).
- **Article type:** Original research.
- **Limits:** Abstract of at most 300 words, structured; this is BMJ Open-family style (UNVERIFIED). Word, figure and table limits are UNVERIFIED (https://bmjophth.bmj.com/pages/authors returns 403).
- **APC:** GBP 2,163 (search snippet). UNVERIFIED.
- **Waivers:** Full waiver if all authors are in, and the research was done in, a country on the BMJ low-income list. Partial discounts of up to 50% are considered case by case. Applications must be made before or at submission. VERIFIED (https://authors.bmj.com/open-access/fees-discounts/, seen 2026-10-03).
- **Checklists:** BMJ journals generally require EQUATOR checklists (UNVERIFIED for this title).
- **Comparable articles (VERIFIED):**
  - AI-MK: artificial intelligence for assessing and monitoring microbial keratitis (2026), 10.1136/bmjophth-2025-002556
  - Deep learning-based anterior segment identification and parameter assessment of primary angle closure disease in UBM (2025), 10.1136/bmjophth-2023-001600
  - Multidimensional imaging model for diagnosing POAG (2025), 10.1136/bmjophth-2025-002274
- **External validation:** Not strictly needed if the limitations are explicit.

## 3. BMC Ophthalmology (Springer Nature / BMC)
- **Scope fit:** Good. It covers the diagnosis of eye disorders, and editorial decisions are based on soundness, not interest. VERIFIED (https://link.springer.com/journal/12886).
- **Caveat (VERIFIED, research-article guidelines):** "Studies reporting descriptive results from a single institution or region will only be considered if analogous data have not been previously published ... and the conclusions provide distinct insights". This is relevant to the hospital-data part.
- **Indexing:** MEDLINE, currently indexed. VERIFIED (NLM 100967802).
- **Metrics:** JIF 2.1 (2025), 5-year JIF 2.2, median 7 days from submission to first decision. VERIFIED per publisher page (https://link.springer.com/journal/12886). SJR 0.778, Q2 Ophthalmology. SNIPPET (https://www.scimagojr.com/journalsearch.php?q=13727&tip=sid; the year is not shown in the snippet). JCR quartile not verified (paywalled).
- **Article type:** Research article. Abstract of at most 350 words, structured (Background / Methods / Results / Conclusions). 3–10 keywords. Figure titles of at most 15 words; legends of at most 300 words. No main-text word limit is stated. VERIFIED (https://link.springer.com/journal/12886/submission-guidelines/research-article).
- **Required statements:** Declarations must include an ethics approval and consent statement (even when the requirement was waived), consent for publication of any identifiable images, and "Availability of data and materials". VERIFIED (same URL). The guidelines page refers to "community-agreed standards" (EQUATOR); no AI-specific checklist is mandated (VERIFIED by absence on the page).
- **APC:** GBP 2,290 / USD 3,090 / EUR 2,590, plus VAT. VERIFIED (https://link.springer.com/journal/12886/how-to-publish-with-us, seen 2026-10-03).
- **Waivers:** Springer Nature waiver countries, plus discretionary waivers requested at submission (https://www.springernature.com/gp/open-science/policies/journal-policies/apc-waiver-countries).
- **Portal:** "Submit your manuscript" (SNAPP) from the journal page.
- **Comparable article (VERIFIED):** Automated machine learning for detection of granular corneal dystrophy via slit-lamp photographs (2025), 10.1186/s12886-025-04324-0. No pterygium-AI paper was found here in 2020–26.

## 4. Scientific Reports (Springer Nature)
- **Scope fit:** Reasonable. Peer review is based on technical soundness; the journal is multidisciplinary.
- **Indexing:** Web of Science, PubMed, PMC and Scopus. VERIFIED (https://www.nature.com/srep/about). MEDLINE, currently indexed. VERIFIED (NLM 101563288).
- **Metrics:** JIF 4.9 (2025) and SJR 0.893 (2025). VERIFIED per publisher page (https://www.nature.com/srep/about). SJR 2024 Q1 Multidisciplinary. SNIPPET (https://www.scimagojr.com/journalsearch.php?q=21100200805&tip=sid). JCR quartile not verified (paywalled).
- **Limits (Article), all VERIFIED (https://www.nature.com/srep/author-instructions/submission-guidelines, via curl):**
  - Main text of at most 4,500 words, excluding the abstract, methods, references and legends.
  - Title of at most 20 words.
  - Abstract of at most 200 words, unstructured.
  - Up to 6 keywords.
  - Legends of at most 350 words each.
  - No hard display-item limit; at most 4 items are advised for papers of 2,000 words or fewer.
  - LLM use must be documented in the Methods section.
- **Image consent:** Blurring or bars over the eye region are not acceptable as anonymisation. If images are identifiable, the Methods must include a statement that consent to publish was obtained. VERIFIED (same page). Check this for the dataset's photos.
- **APC:** GBP 2,290 / USD 2,850 / EUR 2,490, plus VAT. VERIFIED (https://www.nature.com/srep/open-access, seen 2026-10-03).
- **Waivers:** For the lowest-income countries, plus discretionary waivers requested at submission. VERIFIED (same page).
- **Comparable articles (VERIFIED):**
  - Artificial intelligence to enhance the diagnosis of ocular surface squamous neoplasia (2025), 10.1038/s41598-025-94876-4
  - A deep learning approach for keratoconus detection using spatio-temporal features from corneal imaging (2026), 10.1038/s41598-026-56383-y
- **External validation:** Not strictly required. The journal receives a high volume of small-dataset CNN papers, so the reproducibility angle needs to stand out.

## 5. PLOS ONE
- **Scope fit:** Good for an honest, limitations-heavy paper. The journal's criterion is soundness only.
- **Indexing:** PubMed, PMC, Scopus, Web of Science and MEDLINE. VERIFIED (https://journals.plos.org/plosone/s/journal-information). MEDLINE, currently indexed. VERIFIED (NLM 101285081).
- **SJR:** 2025 SJR 0.726, Q1 Multidisciplinary. SNIPPET (https://www.scimagojr.com/journalsearch.php?q=10600153309&tip=sid). JCR quartile not verified (paywalled).
- **Limits:** No length, figure or table limits. Abstract of at most 300 words. VERIFIED (https://journals.plos.org/plosone/s/submission-guidelines).
- **Checklists:** STARD is mandated for diagnostic-accuracy studies; other designs are pointed to EQUATOR. VERIFIED (same URL).
- **Data and code:** Data must be in a public repository unless it is already in the article; open-source code must be deposited. VERIFIED. The hospital clinical data will need a justified restricted-access statement.
- **Ethics:** The committee name and approval number are required. VERIFIED.
- **APC:** USD 1,931 (the 2023 figure from the PLOS 2024 price-transparency blog). UNVERIFIED as current; plos.org/fees returns 403.
- **Waivers:** PLOS fee assistance / Global Equity programme (UNVERIFIED).
- **Review times:** Median 45 days to first decision and 87 days to final decision, based on Jan–Jun 2023 data. VERIFIED (journal-information page, via WebFetch).
- **Comparable article (VERIFIED):** MaxGRNet: multi-axis vision transformer for eye disease classification (2026), 10.1371/journal.pone.0346329.

## 6. Diagnostics (MDPI)
- **Scope fit:** Good, and it has the closest prior work. The 2024 paper "A Performance Evaluation of Convolutional Neural Network Architectures for Pterygium Detection in Anterior Segment Eye Images" (10.3390/diagnostics14182026) is very close to part (a): the novelty must be framed clearly against it, and it must be cited.
- **Indexing:** SCIE (from Vol. 6) and PubMed/PMC (from Vol. 1), per MDPI pages (SNIPPET; mdpi.com returns 403). MEDLINE: **not** currently indexed. VERIFIED (NLM 101658402); the journal is in PubMed via PMC.
- **Metrics:** SJR 2024 0.773, Q2 Clinical Biochemistry. SNIPPET (https://www.scimagojr.com/journalsearch.php?q=21100852989&tip=sid). JIF 2025 of 3.8, ranked 61/336 Q1 in "Medicine, General & Internal", per an MDPI announcement (SNIPPET). JCR quartile not otherwise verified (paywalled).
- **APC:** CHF 2,600 (SNIPPET from https://www.mdpi.com/journal/diagnostics/apc). UNVERIFIED by direct fetch.
- **Review times:** Median of about 18 days to first decision (H1 2026), per MDPI (SNIPPET).
- **Limits:** No strict limits in MDPI style (UNVERIFIED).
- **Comparable articles (VERIFIED):**
  - 10.3390/diagnostics14182026 (2024, the CNN benchmark above)
  - Application of a Deep Learning System in Pterygium Grading and Further Prediction of Recurrence with Slit Lamp Photographs (2022), 10.3390/diagnostics12040888
  - Group and Shuffle CNNs with Pyramid Pooling Module for Automated Pterygium Segmentation (2021), 10.3390/diagnostics11061104

## 7. Frontiers in Medicine, Ophthalmology section
- **Scope fit:** Good. The section explicitly covers ocular imaging. The Specialty Chief Editor is J. Mehta (SNEC). VERIFIED (https://www.frontiersin.org/journals/medicine/sections/ophthalmology).
- **Indexing:** MEDLINE: **not** currently indexed. VERIFIED (NLM 101648047); the journal is in PubMed via PMC. The section page shows "impact factor 3.6 (Q1)" per the publisher; JCR quartile not otherwise verified.
- **SJR:** 2024 Q1, Medicine (miscellaneous). SNIPPET (https://www.scimagojr.com/journalsearch.php?q=21100868809&tip=sid).
- **Article type:** Original Research (A-type). At most 12,000 words; abstract limit not stated on the article-types page. VERIFIED (https://www.frontiersin.org/journals/medicine/for-authors/article-types).
- **Author guidelines:** Single-paragraph abstract. An ethics statement is required. Data sets in repositories must be cited. No specific checklist is named. VERIFIED (https://www.frontiersin.org/journals/medicine/for-authors/author-guidelines).
- **APC:** CHF 3,150 for A-type articles. VERIFIED (https://www.frontiersin.org/journals/medicine/for-authors/publishing-fees, seen 2026-10-03).
- **Discounts:** Possible for authors in World Bank low **or lower-middle** income countries, applied for through a fee-support form. VERIFIED (same page).
- **Comparable articles (VERIFIED):**
  - A semantic segmentation-based automatic pterygium assessment and grading system (2025), 10.3389/fmed.2025.1507226
  - DBPF-net: ocular surface disease image classification (2023), 10.3389/fmed.2023.1309097
  - A new approach to assessing pterygium progression and volume using SII and AS-OCT (2025), 10.3389/fmed.2025.1758913

## 8. Ophthalmology Science (AAO / Elsevier)
- **Scope fit:** Good on topic (it explicitly covers ophthalmology informatics), but the bar is high.
- **Indexing:** MEDLINE: **not** currently indexed. VERIFIED (NLM 381028); the journal is in PMC.
- **SJR:** 2025 SJR 1.91, Q1. UNVERIFIED (aggregator snippet only, not scimagojr). JCR quartile not verified (paywalled).
- **Limits:** Abstract of at most 350 words, structured, with about 7 headings. "Diagnostic accuracy: STARD/TRIPOD". UNVERIFIED (snippet of the ScienceDirect guide; https://www.sciencedirect.com/journal/ophthalmology-science/publish/guide-for-authors returns 403).
- **APC:** USD 2,500. The search snippet mentions a 20% discount for AAO-member corresponding authors and Research4Life waivers (https://www.sciencedirect.com/journal/ophthalmology-science/publish/open-access-options). UNVERIFIED.
- **Comparable articles (VERIFIED):**
  - A Generalized and Interpretable Multi-Label Multi-Disease Screening System for Ocular Anterior Segment Diseases (2025), 10.1016/j.xops.2025.100883
  - Deep Learning-Based Classification of Slit-Lamp Photograph Quality in Microbial Keratitis (2026), 10.1016/j.xops.2026.101086
- **External validation:** Likely required to be competitive.

## 9. Eye and Vision (Springer Nature; Wenzhou Medical University)
- **Scope fit:** Fair. The journal "focus[es] on novel and high-impact findings". VERIFIED (https://link.springer.com/journal/40662/submission-guidelines).
- **Indexing:** DOAJ, PMC, Scopus and SCIE per the publisher. VERIFIED (https://link.springer.com/journal/40662). MEDLINE: **not** currently indexed. VERIFIED (NLM 101664982).
- **Metrics:** JIF 5.2 (2025) and a median of 5 days to first decision. VERIFIED per publisher page. SJR 2025 1.693, Q1 Ophthalmology. SNIPPET (https://www.scimagojr.com/journalsearch.php?q=21101060497&tip=sid).
- **APC:** GBP 1,990 / USD 2,790 / EUR 2,290. VERIFIED (https://link.springer.com/journal/40662/how-to-publish-with-us, seen 2026-10-03).
- **Limits:** Figure and table titles of at most 15 words; legends of at most 300 words. VERIFIED. Other limits UNVERIFIED.
- **Comparable article (VERIFIED):** Assessing abnormal corneal endothelial cells from IVCM using fully automated deep learning (2023), 10.1186/s40662-023-00340-7.
- **External validation:** Likely required. The "high-impact" scope makes a desk rejection likely for a single small public dataset.

## 10. Journal of Imaging (MDPI), technical fallback
- **Indexing:** Scopus, ESCI, PubMed, PMC and Ei Compendex (SNIPPET from mdpi.com). MEDLINE: not currently indexed. VERIFIED (NLM 101698819).
- **Metrics:** JIF 3.3 (2024 JCR), Q2 "Imaging Science & Photographic Technology", per an MDPI announcement (SNIPPET). SJR 2025 0.726, Q2 in Computer Vision & Pattern Recognition, Radiology/Nuclear Medicine/Imaging, and Electrical & Electronic Engineering. SNIPPET (https://www.scimagojr.com/journalsearch.php?q=21100900151&tip=sid).
- **APC:** CHF 1,800 (SNIPPET). UNVERIFIED.
- **Review times:** Median of about 21 days to first decision (H1 2026), per MDPI (SNIPPET).
- **Fit:** Good for part (a) and the explainability work. It is a poor home for the clinical-grade ML part.
- **Comparable article (VERIFIED):** A Lightweight CNN for Multiclass Retinal Disease Screening with Explainable AI (2025), 10.3390/jimaging11080275.

## Not pursued in depth
- **Heliyon:** Clarivate put it on hold in September 2024. Secondary sources (casrai.org, phdtalks.org) say the hold was lifted on 2026-05-14. UNVERIFIED; check Clarivate Master Journal List before choosing it. MEDLINE: not indexed (VERIFIED, NLM 101672560).
- **Computers in Biology and Medicine:** It published "Deep learning for diagnosing and grading pterygium: systematic review and meta-analysis" (2025, 10.1016/j.compbiomed.2025.110743), which is a must-cite. As a venue, it would want methodological novelty or external validation. Not profiled further.
- **IEEE JBHI and Graefe's:** These need novelty or clinical validation beyond this work. Not profiled.
- **Other must-cite prior work** for the novelty section: Arq Bras Oftalmol 2025, a pterygium deep learning model with field diagnostic accuracy in the Brazilian Amazon (10.5935/0004-2749.2025-0053); Int J Ophthalmol 2024, attention + MobileNetV2 for pterygium (10.18240/ijo.2024.07.02); Front Neurosci 2022, pterygium requiring surgery (10.3389/fnins.2022.1084118).
