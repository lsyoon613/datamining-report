# Results and figure guide

## Core quantitative results to report

- 8,567 source chemical entities from five source groups
- 7,507 resolved structures (87.6%)
- 4,990 final canonical-SMILES chemical records
- 3,212 NCBI Gene IDs
- 6,487 UniProt Protein accessions
- 35 initial KEGG pathway candidates; 13 primary pathway candidates
- 5,437 SIDER rows matching the eight clinical categories
- 58 unique AOPs and 45 unique AOP outcome events
- 1,014 primary mechanistic co-exposure pairs
- five representative co-exposure case studies

## Recommended main figures

Use no more than four or five main figures:

1. Overall data-integration workflow.
2. Chemical identifier resolution and QA summary.
3. One or two clean textbook-style mechanistic pathway schematics.
4. Top co-exposure evidence-layer heatmap.
5. One representative Chemical–Protein–Gene–Pathway–Outcome case schematic.

The remaining figures should remain in `experiment/` as supplementary or
reproducibility outputs.

## Recommended main tables

1. Source databases and extracted records.
2. Standardization and crosswalk QA metrics.
3. Evidence-layer definitions and pathway selection criteria.
4. Top co-exposure candidate cases, separating a known-risk control from
   mechanistically complementary candidates.

Do not place all 4,990 chemicals, 3,212 Genes, or 6,487 Proteins in the main
text. Link the full CSV outputs in the repository instead.

## Co-exposure case-study rule

The case-study panel must contain one expected-risk control and at least three
chemically or mechanistically complementary candidates. Candidates must have
shared Protein, Gene, or pathway evidence beyond clinical adverse-event overlap.
The caption must state that these are candidate mechanisms, not proven synergy.

The current diversity-aware set is Diazepam + Oxycodone as the control, with
Fentanyl + MDMA, Fentanyl + Cocaine, Heroin + Methylphenidate, and Morphine +
MDMA as complementary candidates.
