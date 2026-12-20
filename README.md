# The OPTI Enterprise AI Benchmark 2026

Marian Călborean and Cătălin Chivu, OPTI Software, Romania  
December 2026 | Edition 1.1

## Overview

From 4 to 7 December 2026 we tested Gemini 4 Neon, GPT-6.2 Astra, Claude Opus 5.5 and Claude Sonnet 5.5 on five enterprise tasks. The inputs came from an industrial catalogue integration and a 172-page Romanian-language business guide. We ran each task three times per model, for 60 planned runs.

## Read the study

[Study (PDF)](studies/2026-12/STUDY.pdf) | [Study on Zenodo](https://doi.org/10.5281/zenodo.25445940) | [Markdown version](studies/2026-12/STUDY.md) | [Methodology](studies/2026-12/METHODOLOGY.md) | [Data dictionary](studies/2026-12/DATA_DICTIONARY.md)

[OPTI article and interactive score calculator](https://www.opti-software.com/post/enterprise-ai-benchmark-2026/)

## Results

All four models exceeded 97% F1 when extracting industrial product dimensions, but complete product accuracy ranged from 87% to 94%. On usable runs, Astra recovered the largest share of the verified quantitative claims in both the web pages and the PDF text. Neon achieved the highest F1 for explicit cross-references (98.49%). Sonnet delivered usable final results for all 15 planned runs at the lowest recorded API cost.

| Model | Overall score / 100 | Usable final results | Recorded API cost |
|---|---:|---:|---:|
| Gemini 4 Neon | 89.15 | 14/15 | $16.52 |
| GPT-6.2 Astra | 89.31 | 14/15 | $21.97 (incomplete) |
| Claude Opus 5.5 | 76.06 | 11/15 | $21.74 |
| Claude Sonnet 5.5 | 85.31 | 15/15 | $10.41 |

Six runs produced no usable final result. The scores include failures at zero. Completion includes recovered results, not just first attempts. Astra's cost is incomplete. Costs are usage estimates, not invoices.

The 0.16-point difference between Astra and Neon does not establish statistical superiority. The [alternative scoring analysis](results/sensitivity.csv) retains the original scores and shows the effect of equal task weights and removing the unused T2 hard-violation term.

![Dimension association F1 and completely correct products](figures/01_industrial_extraction.png)

## Reproduce the results

Requires Python 3.10 or later. No API keys, internet connection or private data are required for verification.

```bash
python scripts/reproduce.py
```

The script verifies the 60 runs, 525 metric records and published calculations. It regenerates the result tables and the three guide reference CSVs. Expected results: 54 usable final results out of 60; $70.65 recorded API cost (incomplete); 558 accepted guide reference groups.

To regenerate the figures:

```bash
python -m pip install -r requirements.txt
python scripts/generate_figures.py
```

Use `sha256sum -c MANIFEST.sha256` to check the release files before regenerating figures. Figure bytes can depend on the plotting library and font versions.

The private export script requires the original authorized archive and a locally set `OPTI_PRIVATE_PATTERN` regex for confidential identifiers. This setting is not needed to reproduce the public results.

## Repository contents

| Path | Contents |
|---|---|
| [studies/2026-12/](studies/2026-12/) | Study, methodology and [limitations](studies/2026-12/LIMITATIONS.md) |
| [data/](data/) and [results/](results/) | Recorded measurements and derived results |
| [datasets/guide-1/](datasets/guide-1/) | Romanian guide text, web snapshots and [reviewed references](datasets/guide-1/references/) |
| [datasets/industrial/](datasets/industrial/) | Dataset description and redacted queries |
| [prompts/](prompts/) and [config/](config/) | Archived task prompts and API settings |
| [scripts/](scripts/) and [figures/](figures/) | Calculation, export and plotting tools |

The guide dataset contains [4,742 reviewed candidate variants](data/guide_reference_candidates.jsonl). The three reference tables group accepted variants into 227 web claims, 187 document claims and 144 directed references.

The guide dataset is archived on Zenodo as [Romanian Business Document Information Extraction Dataset: Quantitative Claims and Cross-References](https://doi.org/10.5281/zenodo.25447069) (version 1.1.0) 
 and can be visualized on [Hugging Face](https://huggingface.co/datasets/optisoftware/romanian-business-information-extraction)

## Scope and disclosures

The reference is pooled, not exhaustive. The repository reproduces the published calculations, not the original API execution or independent item-level scoring. The full prompt assembly, final runner, raw responses and candidate-to-run associations are not included. Proprietary industrial inputs and judgments are withheld.

OPTI Software is a Google Cloud Partner. We conducted this study internally. OpenAI's GPT-6.2 Astra was used extensively through ChatGPT to prepare the study and repository, including assistance with research software. Astra was also evaluated through its API. We disclose this as a potential source of bias in presentation and interpretation. The authors retain responsibility for the published work.

## Citation and license

Călborean, M., & Chivu, C. (2026). *The OPTI Enterprise AI Benchmark 2026* (Version 1.1). OPTI Software. <https://doi.org/10.5281/zenodo.25445940>

GitHub uses [CITATION.cff](CITATION.cff) for the study citation. If you reuse the guide dataset, please also cite its [separate Zenodo record](https://doi.org/10.5281/zenodo.25447069).

Original scripts: MIT. Study and OPTI-owned released data: CC BY 4.0. Third-party rights are excluded. See [LICENSE](LICENSE) and [NOTICE](NOTICE.md).
