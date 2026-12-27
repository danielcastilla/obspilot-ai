# Comparative evaluation — v1.2.0

2026-12-27. Historical provisional review, not certification.

| Case | Inferred scenario | Claude | ChatGPT |
|---|---|---:|---:|
| 01 | progressive-degradation | 100 | 95 |
| 02 | service-down | 92.5 | 95 |
| 03 | database-saturation | 100 | 95 |
| 04 | slo-breach | 100 | 95 |
| 05 | normal | 100 | 95 |
| 06 | payment-timeout | 100 | 95 |
| 07 | policy-failure | 100 | 95 |
| Mean | | 98.93 | 95.00 |

Both models classified 7/7 correctly in the reviewed reports; no critical errors detected. ChatGPT exports contained unresolved trace identifiers in all seven cases; Mermaid source was lost in copied reports. Claude case 02 omitted explicit downstream milestones. Both had an imprecision about consecutive errors. Scores use the extended weighted rubric; Mermaid credit is provisional. Raw blind inputs, private mapping, CSVs and original Mermaid source have not been independently reconciled. Model execution claims are self-reported. No production generalization or causal claim about skill effectiveness.

Deterministic CLI evaluation previously passed 7/7 on Windows and GitHub Actions; separate from LLM review.

## Release gates
- Reconcile original blind JSON, private mapping, CSV and diagrams.
- Validate corrected exports and rerun paired tests with identical conditions.
- Review semantic accuracy manually; automated structural checks are not a substitute.
- Require explicit release authorization.

## Improvements
IMP-01 missing milestones; IMP-02 periodicity; IMP-03 separate assisted mode; IMP-04 CSV schema; IMP-05 business state matrix; IMP-06 report validation; IMP-07 exact IDs; IMP-08 raw Mermaid export.
