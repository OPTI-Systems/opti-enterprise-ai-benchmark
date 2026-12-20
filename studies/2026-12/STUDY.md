# The OPTI Enterprise AI Benchmark 2026

**An applied study of accuracy, reliability and cost across five enterprise AI workloads**

Marian Călborean (<marian.calborean@opti.ro>) and Cătălin Chivu (<catalin.chivu@opti.ro>)

OPTI Software, Romania | Experiment: 4 to 7 December 2026 | Edition 1.1, December 2026  
18 December 2026

[Study PDF](STUDY.pdf) · [OPTI article and score calculator](https://www.opti-software.com/post/enterprise-ai-benchmark-2026/) · [Repository](../../README.md)

## Abstract

In December 2026 we tested Gemini 4 Neon, GPT-6.2 Astra, Claude Opus 5.5 and Claude Sonnet 5.5 on five tasks drawn from an industrial catalogue integration and a 172-page business guide. We ran each task three times per model, for 60 planned runs.

All four models exceeded 97% F1 when extracting industrial product dimensions, but only 87% to 94% of product records were completely correct. Astra recovered more quantitative information from the validated reference, while Neon and Sonnet returned fewer rejected claims. Six runs produced no usable final result. Sonnet delivered usable results for all 15 planned runs and had the lowest recorded API cost, while Astra and Neon obtained nearly identical overall scores.

The study measures performance on specific enterprise workloads, not general model capability. Both the catalogue and the business guide were written in Romanian. The accompanying repository [\[6\]](#references) contains the recorded measurements, an evaluation dataset and scripts to reproduce the calculations.

**Keywords:** enterprise AI benchmark, LLM evaluation, industrial data extraction, technical product search, knowledge extraction, Gemini vs GPT vs Claude, Romanian-language AI benchmark.

## 1. Study design

A product dimension missing from an ERP record can prevent a correct match during quotation. A wrong dimension can lead to an incompatible product recommendation. The same issue arises in document retrieval when an extracted number lacks its original context. We selected tasks for which such errors can be checked against business rules and source material. Our approach draws on multidimensional evaluation in HELM [\[1\]](#references) and application-specific assessment in the NIST AI Risk Management Framework [\[4\]](#references).

The first source is an ERP-derived catalogue belonging to a Romanian industrial distributor. The other sources are a frozen website snapshot and text from the PDF version of OPTI's Romanian edition of Guide 1, “Recomandări inteligente, upsell și reguli”, in the “AI for B2B 2026” series [\[5\]](#references). Models received Romanian task instructions and all the tasks ran separately.

| ID | Task | Input and scope |
|---|---|---|
| T1 | Industrial dimension extraction | 200 product descriptions. 17 defined dimension categories |
| T2 | Technical product search | 10 queries against the same catalogue. Up to 3 ranked products per query |
| T3 | Web knowledge extraction | Landing page and five chapters of Guide 1 |
| T4a | Document knowledge extraction | Extracted text of the 172-page Guide 1 PDF |
| T4b | Explicit cross-reference extraction | Links between guide sections and to other guides in the series |

*Table 1. Five tasks with three repetitions per model. The catalogue was processed in two matched lots for each T1 run.*

## 2. Methodology

### 2.1 Inputs and API settings

For T1, we supplied the product ID, SKU and description, together with the dimension definitions, the relevant PHP code from the distributor's production system and the corresponding database schemas. Models had to extract dimensions from the descriptions and apply all defined rules, including those outside the existing PHP implementation.

T2 asked for relevant products from the closed catalogue using the technical constraints in the query, accounting for technical compatibility. No T1 result was passed to T2.

T3 used the same fetch interface and six-page snapshot captured on 4 December 2026. All 12 T3 runs recorded six fetches and six visited pages. Other guides and external sources were outside the task.

T4a and T4b received identical extracted text with all 172 physical page markers. Images were excluded but available diagram text was retained. Although the T4a prompt mentioned a native PDF, we decided to use text in the actual experiment. The contents of the other guides mentioned in T4b were not supplied to models.

| Model and API identifier | Provider | Reasoning | Cache |
|---|---|---|---|
| Gemini 4 Neon / `gemini-4-neon` | Vertex AI | HIGH | Implicit |
| GPT-6.2 Astra / `gpt-6.2-astra` | OpenAI | high | 24h retention |
| Claude Opus 5.5 / `claude-opus-5-5` | Anthropic | Adaptive / `high` | 1h TTL |
| Claude Sonnet 5.5 / `claude-sonnet-5-5` | Anthropic | Adaptive / `high` | 1h TTL |

*Table 2. API settings used in the experiment. The configured output budget was 65,536 tokens/call. Reasoning effort and effective output limits were not standardized across providers and exact model revisions were not recorded. Cache settings describe the configured policy and recorded costs reflect the cache rates applied for each task.*

### 2.2 Reference data and metrics

A human reviewer examined all 200 product descriptions. The T1 reference contains 506 unique product-dimension associations, including four added manually. All 2,000 T2 query-product pairs received relevance grades from 0 to 3 (1,919 grade 0, 63 grade 1, seven grade 2 and eleven grade 3). The grades account for technical compatibility. The separate hard-violation field was not used in the actual review, all T2 runs recorded `hard_ok` = 1. We include an alternative scoring analysis removing the ten points associated with it.

For guide tasks the reviewer checked extracted claims and their evidence against the source, grouping equivalent claims and rejecting incorrect or out-of-scope candidates. The resulting reference contains 227 web claims, 187 document claims and 144 unique directed references. We use a pooled reference, an established approach in retrieval evaluation [\[2\]](#references), while noting that it does not account for information missed by every model. Four node groups in T4b have mixed verdicts due to subsection conventions, thus we report edge metrics as the main result.

Precision is TP/(TP+FP), recall is TP/(TP+FN) and F1 is 2TP/(2TP+FP+FN). For the guide, recall refers to the pooled reference. T1 also measures completely correct products, including numeric fields and the absence of extra associations. T2 uses normalized discounted cumulative gain at rank three (nDCG@3) [\[3\]](#references) and normalized top-1 relevance. We average per-run metrics over usable results. The historical overall score includes failed runs at zero (see Appendix A).

### 2.3 Output validation

We corrected the validator on 4 December to accept date-only claims without numeric bounds or units. On 7 December it began removing enclosing Markdown fences and dropping individual schema-invalid claims in T3 and T4a. The logs show eight saved-response revalidations (five under the later procedure), nine claims removed across four runs, two technical retries and a resumed missing Sonnet lot. We retained all 60 planned run positions, without a uniform replay of the original responses. Thus, completion in the study means a usable final result after validation and recovery, rather than success on the first attempt.

## 3. Industrial product data

### 3.1 Dimension extraction (T1)

| Model | Precision | Recall | F1 | Completely correct products |
|---|---:|---:|---:|---:|
| Gemini 4 Neon | 99.86% | 96.77% | 98.29% | 92.50% |
| GPT-6.2 Astra | 99.73% | 97.96% | 98.84% | 94.33% |
| Claude Opus 5.5 | 99.80% | 97.17% | 98.46% | 93.33% |
| Claude Sonnet 5.5 | 100.00% | 94.93% | 97.40% | 87.17% |

*Table 3. Means across three usable results per model, with 200 products per repetition.*

![Association F1 exceeded 97% for all four models. Complete records ranged from 87.17% to 94.33%.](../../figures/01_industrial_extraction.png)

*Figure 1. Association F1 and the percentage of entirely correct product records.*

Astra obtained the highest complete-product accuracy, averaging 188.7 of the 200 products. Neon averaged 185.0, Opus 186.7 and Sonnet 174.3. Sonnet made no rejected dimension associations but omitted more reference associations than the other configurations.

Only 15 of the 17 defined categories appear in the reference. Four categories (MM, PN, PE and SDR) make up 356 of the 506 associations. The rules distinguish a metric thread from its length and a range from a compound dimension. Aggregate results tell us less about rare categories. Between roughly 6% and 13% of product records required correction, even though all models exceeded 97% association F1.

### 3.2 Technical product search (T2)

| Model | Mean nDCG@3 | Normalized top-1 relevance |
|---|---:|---:|
| Gemini 4 Neon | 83.78% | 100.00% |
| GPT-6.2 Astra | 83.78% | 100.00% |
| Claude Opus 5.5 | 75.17% | 90.00% |
| Claude Sonnet 5.5 | 78.04% | 93.33% |

*Table 4. Mean over three usable results per model. Top-1 relevance is relative to the best available grade, including the recorded convention for a query with no match.*

Only products graded 3 were considered fully compatible. Lower grades represented lesser degrees of relevance. A product could therefore receive the highest available relevance grade for a query without satisfying every technical requirement. Queries included “surub M14 100mm” (M14 screw, 100 mm length), “reductie PE100 SDR17.6 110x90” (a reduction fitting) and “teu redus DN300x100 PN16” (a reducing tee).

Neon and Astra scored equally in every repetition, though their ranked lists need not match. All models received credit for the no-match case.

Both Astra and Neon achieved 100% normalized top-1 relevance. In each repetition, both models met our success criterion on seven of the ten queries, including the correct no-match response. For queries with a match, success required nDCG@3 ≥ 0.80 and the highest available relevance grade at rank one.

## 4. Extracting knowledge from the guide

### 4.1 Quantitative information (T3 and T4a)

We asked models to extract explicit quantitative statements and cite the source passage. T3 used the website snapshot and T4a used the extracted document text. Their reference sets are different and were not aligned claim by claim. The study therefore compares models within each source.

| Source and model | Usable | Precision | Pooled recall | F1 |
|---|---:|---:|---:|---:|
| Web / Neon | 3/3 | 98.58% | 81.20% | 89.04% |
| Web / Astra | 3/3 | 86.30% | 97.50% | 91.51% |
| Web / Opus | 0/3 | n/a | n/a | n/a |
| Web / Sonnet | 3/3 | 98.55% | 69.90% | 81.78% |
| Document / Neon | 2/3 | 98.10% | 80.75% | 88.55% |
| Document / Astra | 2/3 | 75.86% | 97.06% | 85.13% |
| Document / Opus | 2/3 | 94.80% | 82.89% | 88.45% |
| Document / Sonnet | 3/3 | 98.56% | 59.71% | 74.28% |

*Table 5. Means over usable final results. Opus produced no usable web result, so its semantic accuracy on T3 is unknown.*

![Astra had the highest pooled recall on both sources. Neon and Sonnet had higher precision.](../../figures/02_precision_recall.png)

*Figure 2. Precision and pooled-reference recall. Each panel has its own reference. The axes show the observed range.*

Astra found the largest share of the validated reference on both tasks. On the web task it averaged 221.3 accepted claims out of 227, compared with 184.3 for Neon and 158.7 for Sonnet. It also averaged 35.7 rejected claims, against 2.7 and 2.3 respectively. In the document task Astra recovered an average of 181.5 of the 187 reference claims with 58 rejected claims. Neon recovered 151.0 with 3.0 rejected, Opus 155.0 with 8.5 rejected and Sonnet 111.7 with 1.7 rejected.

Neon's document-text F1 was 88.55%, close to Opus at 88.45%. Astra's greater coverage came at a lower precision of 75.86%. Sonnet had the highest document precision but omitted substantially more claims.

Thus, when an analyst needs to find as many statements as possible, the additional candidates from Astra may be useful. For automatic ingestion, Neon's or Sonnet's smaller set of rejected claims is relevant. Note that a rejected claim need not be a fabricated statement. Examples from our review include treating "most ERPs" as an explicit percentage above 50%, or inferring a price of zero from "free audit". Counting the items in a list or interpreting an indefinite article as a numerical quantity also fell outside the extraction rules. We did not test prompt variants such as “numerical” vs “quantitative”.

### 4.2 Explicit document references (T4b)

All models returned three usable final results on T4b. The reference contains 144 directed links. The task was to find references explicitly made by the author of the guide, including those pointing to chapters and annexes or elsewhere in the guide series. Inferred links between related topics were not requested.

| Model | Edge precision | Pooled edge recall | Edge F1 |
|---|---:|---:|---:|
| Gemini 4 Neon | 98.83% | 98.15% | 98.49% |
| GPT-6.2 Astra | 90.90% | 99.31% | 94.91% |
| Claude Opus 5.5 | 98.35% | 97.22% | 97.78% |
| Claude Sonnet 5.5 | 87.33% | 85.19% | 86.24% |

*Table 6. Mean edge metrics over all three repetitions.*

Neon had the highest mean edge F1, followed closely by Opus. Astra recovered the largest share of the reference but included more rejected links.

### 4.3 Variation between repetitions

The T4b results also illustrate how much quality can vary among usable outputs. Sonnet's edge F1 ranged from 69.26% to 95.83%. Its composite score ranged from 70.34 to 95.82. The three other models varied less on this task. Figure 3 shows the composite scores, which include additional review criteria.

![T4b composite scores across three repetitions. Sonnet ranged from 70.34 to 95.82.](../../figures/05_run_variability.png)

*Figure 3. Three T4b composite scores per model. The line shows the observed range, not a confidence interval; the diamond marks the mean.*

The study repository contains every recorded score by model and task, along with the [observed range and sample standard deviation](../../results/run_variability.csv).

## 5. Operational reliability and cost

Six of the 60 planned runs produced no usable final result. Five were terminated at token limits: one Neon T4a run, all three Opus T3 runs and one Opus T4a run. The remaining failure was caused by invalid JSON in one Astra T4a run which we cannot attribute definitely to the model. Those six failures cost a recorded $10.94, about 15.5% of the recorded API expenditure.

| Model | Usable final results | Recorded API cost | Total recorded run time |
|---|---:|---:|---:|
| Gemini 4 Neon | 14/15 | $16.52 | 141.7 min |
| GPT-6.2 Astra | 14/15 | $21.97\* | 85.6 min |
| Claude Opus 5.5 | 11/15 | $21.74 | 99.2 min |
| Claude Sonnet 5.5 | 15/15 | $10.41 | 67.5 min |
| **Total** | **54/60** | **$70.65\*** |  |

*Table 7. Estimated API costs from recorded usage. \*One Astra web-run charge is incomplete. Times sum recorded elapsed durations, including API calls, rate-limit waits and local processing. Totals are calculated from unrounded values.*

Sonnet had both the highest final completion rate and the lowest estimated API cost in our experiment. Astra's recorded cost was 33% higher than Neon's before the missing charge, making its recorded cost a lower bound.

The configured historical input/output rates per million tokens were `$3/$15` for Neon, `$8/$40` for Astra, `$4/$20` for Opus and `$2/$10` for Sonnet. They included separate cache rates and an Astra long-context adjustment (see [`config/experiment.json`](../../config/experiment.json) in the repository). The resulting costs are not actual invoices and do not account for promotional credits.

| Cost per 100 delivered units | Neon | Astra | Opus | Sonnet |
|---|---:|---:|---:|---:|
| Completely correct products | $0.91 | $0.78 | $0.97 | $0.58 |
| Accepted web claims | $0.67 | n/a | n/a | $0.67 |
| Accepted document claims | $1.01 | $1.28 | $1.63 | $0.52 |
| Accepted references | $0.70 | $0.92 | $0.63 | $0.41 |

*Table 8. Cost across the three repetitions divided by the summed number of correct units in usable results, multiplied by 100. Failed runs contribute cost but no units. Astra T3 is omitted because of incomplete cost accounting and Opus delivered no units at T3.*

Sonnet had the lowest recorded cost per 100 completely correct products, accepted document claims and reference edges. Neon and Sonnet both round to $0.67 per 100 accepted web claims. Thus, this metric is useful for estimating the cost of delivered data, noting that it does not account for the cost of missing information or reviewing rejected output.

## 6. Overall results

The original score weights T1, T2 and T4b at 25% each and T3 and T4a at 12.5% each. Unusable final results receive zero. Formulas and alternative calculations are in Appendix A.

| Task | Neon | Astra | Opus | Sonnet |
|---|---:|---:|---:|---:|
| T1 | 98.46 | 98.87 | 98.46 | 97.41 |
| T2 | 87.02 | 87.02 | 79.14 | 81.76 |
| T3 | 87.86 | 93.03 | 0.00 | 80.14 |
| T4a | 57.87 | 58.29 | 58.13 | 70.92 |
| T4b | 98.26 | 95.68 | 97.58 | 86.53 |
| **Overall** | **89.15** | **89.31** | **76.06** | **85.31** |

*Table 9. Composite scores out of 100 averaged over all three repetitions, including zeros for unusable results.*

![Sonnet had the lowest recorded cost. Astra and Neon finished 0.16 points apart.](../../figures/04_cost_quality.png)

*Figure 4. Recorded API cost and overall weighted score. Astra's cost is a lower bound.*

Astra and Neon differ by only 0.16 points and giving each task equal weight or adjusting the unused hard-violation term in T2 leaves the same ordering. With three repetitions per task, we do not claim statistical superiority. Opus's lower overall score is largely explained by the three failed web runs.

On T4a, Sonnet had the highest mean score across all scheduled runs. Its mean on usable runs was lower than the means for the other three models, each of which failed once. Table A2 reports those means separately.

### 6.1 Conclusion: selecting a model for an enterprise application

| Requirement | Best observed result |
|---|---|
| Completely correct industrial records | Astra (94.33%) |
| Technical product search | Neon and Astra (83.78% nDCG@3) |
| Greatest coverage of quantitative reference | Astra (97.50% web and 97.06% document pooled recall) |
| Explicit cross-references | Neon (98.49% edge F1) |
| Final delivery and estimated API cost | Sonnet (15/15; $10.41) |

*Table 10. Observed outcomes for particular requirements.*

In brief, for industrial integration, one should validate compatibility before committing records. For document ingestion, one should assess the cost of omissions and rejected claims. Production tests should measure completion and cost per correct record.

## 7. Limitations

Our sample covers one catalogue, ten queries and one 172-page guide, with Romanian as the language of model prompts, product descriptions and the guide. All comparisons made are descriptive. The guide was published in January 2026, so prior exposure during model training cannot be ruled out. We did not document randomized run order or test a production search baseline. The tasks excluded autonomous coding, unrestricted web research and image interpretation.

The pooled guide reference may omit information missed by every model. Blinding and interrater agreement were not documented. Because the web and PDF-text references are unaligned, differences cannot be attributed to input format.

Provider compute was not matched, and response recovery was not uniform. T2 had an unused hard-violation field and four T4b node groups include mixed verdicts.

For future tests we would freeze the validator, retain raw responses with provenance and extend the sample using independently checked references.

## 8. Data availability and disclosures

The companion repository contains [run-level results](../../data/runs.csv), the guide sources, settings and task-specific prompt fragments. Its Romanian-language dataset includes [4,742 reviewed candidate variants](../../data/guide_reference_candidates.jsonl), including rejected variants and node judgments. [Three CSVs](../../datasets/guide-1/references/) group accepted variants into 227 web claims, 187 document claims and 144 directed references (558 groups in total).

The archive reproduces the published calculations and grouping of reviewed variants. The full prompt assembly, final runner, raw model responses and candidate-to-run associations are not included, and proprietary industrial inputs and item-level judgments are withheld. Thus, the calculations can be reproduced, but not the original API execution and item-level scoring.

The study and OPTI-owned released data are licensed under CC BY 4.0. Original scripts are licensed under MIT. Third-party rights are excluded.

**Conflict of interest.** OPTI Software is a Google Cloud Partner and develops enterprise AI solutions. The authors conducted the benchmark internally.

**Use of AI.** OpenAI's GPT-6.2 Astra, accessed through the ChatGPT web interface, was used extensively during the preparation of this study and its accompanying repository, including manuscript drafting, editing, repository organization and assistance with research software and figures. GPT-6.2 Astra was also one of the model configurations evaluated in the benchmark (via API). We disclose this potential source of bias, though the authors retain responsibility for all published work.

**Suggested citation:** Călborean, M., & Chivu, C. (2026). *The OPTI Enterprise AI Benchmark 2026*. OPTI Software, edition 1.1.

## References

[1] Bommasani, R., Liang, P., & Lee, T. (2023). Holistic evaluation of language models. Annals of the New York Academy of Sciences, 1525(1), 140-146. <https://doi.org/10.1111/nyas.15007>

[2] Buckley, C., & Voorhees, E. M. (2004). Retrieval evaluation with incomplete information. SIGIR 2004, 25-32. <https://doi.org/10.1145/1008992.1009000>

[3] Järvelin, K., & Kekäläinen, J. (2002). Cumulated gain-based evaluation of IR techniques. ACM Transactions on Information Systems, 20(4), 422-446. <https://doi.org/10.1145/582415.582418>

[4] National Institute of Standards and Technology. (2023). Artificial Intelligence Risk Management Framework (AI RMF 1.0). NIST AI 100-1. <https://doi.org/10.6028/NIST.AI.100-1>

[5] OPTI Software. Recomandări inteligente, upsell și reguli. Guide 1, AI for B2B 2026 series. <https://www.opti.ro/ai-2026/ghid-recomandari-upsell/> (archived representations used in the study).

[6] Official study repository, [opti-enterprise-ai-benchmark](../../README.md)

## Appendix A. Scoring and verification

### A.1. Original scoring rules

The following formulas give the recorded score for a usable result. Components are on a 0 to 1 scale, multiply by 100. The definitions and special denominator conventions are documented in the [repository methodology](METHODOLOGY.md).

| Task | Composite formula |
|---|---|
| T1 | 0.70 F1 + 0.20 numeric F1 + 0.05 supported-prediction fraction + 0.05 for valid output |
| T2 | 0.80 nDCG + 0.10 top-1 relevance + 0.10 `hard_ok` |
| T3 | 0.75 F1 + 0.10 classification + 0.10 evidence + 0.05 coverage |
| T4a | 0.80 F1 + 0.10 classification + 0.10 evidence |
| T4b | 0.80 edge F1 + 0.05 node F1 + 0.05 classification + 0.10 evidence |

*Table A1. Historical per-run scores, unchanged.*

T1's exported evidence metric uses the reference-key denominator. The composite uses the predicted-key denominator (`evidence × (TP+FN)/(TP+FP)`). For guide tasks the classification and evidence components use the reference denominator. T2 uses gain `2^grade − 1` and `log2(rank+1)` discount. An empty list receives full credit when no valid match exists. Top-1 relevance is normalized by the best available grade. The separate `hard_ok` input was not independently populated, but the historical 10% term is retained for transparency.

The overall score is `0.25 T1 + 0.25 T2 + 0.125 T3 + 0.125 T4a + 0.25 T4b`, using each task's mean over three runs. An unusable final result scores zero and no semantic metrics are assigned to it.

### A.2. Scores on usable results

| Task | Neon | Astra | Opus | Sonnet |
|---|---:|---:|---:|---:|
| T1 | 98.46 (3/3) | 98.87 (3/3) | 98.46 (3/3) | 97.41 (3/3) |
| T2 | 87.02 (3/3) | 87.02 (3/3) | 79.14 (3/3) | 81.76 (3/3) |
| T3 | 87.86 (3/3) | 93.03 (3/3) | n/a (0/3) | 80.14 (3/3) |
| T4a | 86.80 (2/3) | 87.44 (2/3) | 87.20 (2/3) | 70.92 (3/3) |
| T4b | 98.26 (3/3) | 95.68 (3/3) | 97.58 (3/3) | 86.53 (3/3) |

*Table A2. Conditional mean composite scores with usable result counts. Compare to Table 9, which includes failures.*

### A.3. Alternative scoring analysis

We calculated two alternative scoring methods: equal task weights of 20%, and the original weights with T2 revised to `100 × (0.8 nDCG + 0.1 top-1)/0.9` per usable run. Both preserve the original rankings.

| Model | Original | Equal task weights | Original weights, revised T2 |
|---|---:|---:|---:|
| Gemini 4 Neon | 89.15 | 85.89 | 88.79 |
| GPT-6.2 Astra | 89.31 | 86.58 | 88.95 |
| Claude Opus 5.5 | 76.06 | 66.66 | 75.48 |
| Claude Sonnet 5.5 | 85.31 | 83.35 | 84.80 |

*Table A3. The same ordering occurs under the two alternatives. The Astra-Neon gap is 0.16 points in the original score, 0.68 with equal weights and 0.16 with revised T2.*
