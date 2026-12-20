# Guide reference tables

The CSVs group the accepted human-reviewed candidates from the December 2026 study.

| File | Task | Accepted groups |
|---|---|---:|
| [guide_quantitative_web_reference.csv](guide_quantitative_web_reference.csv) | T3 web extraction | 227 |
| [guide_quantitative_document_reference.csv](guide_quantitative_document_reference.csv) | T4a document-text extraction | 187 |
| [guide_cross_reference_edges.csv](guide_cross_reference_edges.csv) | T4b explicit directed references | 144 |

Each row represents one `canonical_group` and includes all its accepted variants. The `accepted_variants_json` and `accepted_candidate_ids_json` cells contain JSON arrays. Do not count individual variants as separate reference items.

The [full candidate file](../../../data/guide_reference_candidates.jsonl) retains all 4,742 reviewed variants, including rejected claims and node judgments. The three CSVs exclude nodes because four node groups have mixed verdicts. Candidate-to-run associations are not included.

Recall is measured against this pooled reference. Further valid claims or links may be absent from it and should be checked against the archived source. Group IDs do not identify equivalent items across web and document tasks.

Run `python scripts/reproduce.py` from the repository root to regenerate the tables. The [license](../../../LICENSE) applies to OPTI-owned released data only.
