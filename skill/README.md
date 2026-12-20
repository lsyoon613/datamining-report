# Report-generation skill

This folder is the instruction and evidence guide for generating the final
English report with Solar Pro 4. The report must be based on the files in
`data/` and `experiment/`. It must describe the analysis as a reproducible
public-data study and must not present database associations as clinical
causality or proven mixture synergy.

## Required reading order

1. `01_report_brief.md`
2. `02_methods_and_identifiers.md`
3. `03_evidence_and_interpretation.md`
4. `04_results_and_figures.md`
5. `05_reproducibility_and_limits.md`
6. `../experiment/METHODS_EVIDENCE_SCHEMA.md`
7. `07_data_sources_and_references.md`
8. `08_detailed_methods_requirements.md`
9. `09_report_completeness_checklist.md`

## Writing requirements

- Write the entire report in English.
- Target approximately 10–13 pages including references; never exceed the
  project maximum of 20 pages.
- Use cautious language: *associated with*, *consistent with*, *supports a
  hypothesis*, and *candidate mechanism*.
- Distinguish direct assay evidence, curated database association, pathway
  context, AOP catalogue evidence, clinical reports, expression context, and
  project hypotheses.
- Do not invent missing identifiers, measurements, effect sizes, doses, or
  causal relationships.
- Explain that co-exposure candidates are prioritization results, not evidence
  of synergy, treatment efficacy, poisoning management, or patient risk.
- The final report must not be text-only. It must include readable tables and
  report-ready figures generated from `experiment/`.
- Every major result section must contain at least one table or figure.
- Figures must be embedded in the DOCX/PDF, not merely mentioned by file path.
- A figure caption must explain the data source, analysis rule, and
  interpretation limit.
- Figure numbering must be sequential with no duplicates or missing numbers.
- All generated case-study schematics must be embedded in the final report (not only one representative case), with combination name, shared evidence, outcome/hypothesis label, and interpretation limit.
- The report build must pass `report/build_report_from_skill.py` (skill-file presence + required-concept validation) before DOCX generation.
- Korean review DOCX is local-only working material and must not be committed/pushed.
- Prefer tables for DB structure/record units/extracted scale, identifier mapping, QA/conflict handling, evidence layers, and co-exposure ranking; use text to interpret tables/figures.
