# Detailed methods requirements for Solar Pro 4

The report must not jump from a result count to a conclusion. For every major
analysis, explain the purpose, input tables, processing order, priority rules,
conflict handling, outputs, and limitations.

## Required section order

The report must use this order:

1. Research question and scope
2. Data collection and database structure
3. Chemical, Gene, and Protein standardization
4. Evidence-layer schema
5. Pathway and AOP integration
6. Chemical–Gene/Protein connectivity evaluation
7. Co-exposure candidate analysis
8. Exploratory analyses and individual-variability resources
9. Results
10. Limitations and significance

## Required standardization explanation

The report must explain the following steps explicitly.

### Chemical

1. Collect names, CAS, MeSH, STITCH, PubChem CID, ChEMBL ID, InChI,
   InChIKey, and source SMILES.
2. Resolve identifiers in a documented cascade: source structure, PubChem CID,
   ChEMBL ID, InChIKey, CAS, and name lookup.
3. Parse structures with RDKit.
4. Keep the largest fragment for salts or mixtures and record the original
   fragment count.
5. Apply Cleanup and Uncharger.
6. Generate canonical isomeric SMILES.
7. Use canonical SMILES as the final chemical analysis identity.
8. Retain InChIKey only for external cross-reference and QA.
9. Record unresolved structures and conflicts instead of silently assigning a
   structure.

The report must explain why direct name/CAS string matching was insufficient,
why InChIKey was initially useful, and why canonical SMILES became the final
analysis key.

### Gene

1. Use NCBI Gene ID as the official Gene analysis key.
2. Keep approved symbols, aliases, Ensembl IDs, HGNC IDs, and source IDs as
   cross-reference fields.
3. Never merge records solely because their symbols look similar.
4. Retain obsolete, merged, withdrawn, and unmapped statuses when available.
5. Exclude symbol-only records from confirmed Gene identity analysis.

### Protein

1. Use UniProt accession as the official Protein analysis key.
2. Map NCBI Gene, Ensembl, and RefSeq only through official cross-references.
3. Preserve one-to-many Gene–Protein and isoform relationships.
4. Keep reviewed status, organism, and mapping status.
5. Do not interpret Protein identity as Protein activity.

## Required evidence-layer explanation

The report must state that `evidence_layer` is a project-defined analytical
schema, not a universal database standard. It separates records by what they
actually measure or claim:

- direct chemical target mechanism;
- curated chemical–Gene association;
- official Gene–Protein cross-reference;
- pathway membership or relation;
- AOP-Wiki MIE/KE/AO catalogue;
- clinical adverse-effect report;
- expression or perturbation context;
- project-derived hypothesis.

For every layer, explain:

1. what the source record contains;
2. what claim it supports;
3. what claim it cannot support;
4. why it must not be pooled with another layer as equivalent evidence.

The reason for the schema is to prevent a pathway membership, an RNA change,
an adverse-effect label, and a direct assay result from being treated as the
same kind of evidence.

## Required co-exposure method explanation

The report must describe co-exposure analysis as a sequence, not only as a
pair-count result:

1. Construct chemical–Protein, chemical–Gene, pathway, and clinical-outcome
   feature sets using official analysis keys.
2. Generate an unordered chemical pair only when at least one feature is
   shared.
3. Label each shared feature by its evidence layer.
4. Define a primary mechanistic pair as one sharing at least one Protein, Gene,
   or pathway. Clinical-only pairs are retained separately.
5. Prioritize pairs by the number of independent evidence layers shared.
6. Break ties using the number of shared features.
7. Use chemical names only as the final alphabetical tie-breaker.

The report must explicitly state that this is a prioritization rule, not a
toxicity score, synergy score, probability, or clinical-risk estimate.

### Conflict handling

When evidence conflicts, the report must apply these rules:

- Preserve both source records and their provenance.
- Do not average incompatible claims.
- Prefer official identity mappings over symbol/name similarity.
- Prefer direct assay/mechanism evidence over pathway context for target
  identity, but do not convert it into toxicity causality.
- Keep AOP direct evidence separate from clinical reports.
- Keep human evidence separate from non-human evidence.
- Keep expression context separate from Protein activity.
- Mark unresolved or contradictory records instead of forcing a decision.

## Required individual-variability explanation

ClinPGx must be described as a drug–Gene–variant–phenotype context resource.
Explain that allele frequency is not individual genotype, and that
pharmacokinetic or efficacy annotations are not automatically neurotoxicity
evidence. LINCS, GEO, and Expression Atlas are perturbation/expression context;
TCGA/cBioPortal is cohort-specific molecular context; ClinicalTrials.gov is
study-design and outcome-applicability context. None should be pooled as direct
clinical toxicity evidence.

## Required writing style

Every methods subsection must answer:

```text
What was collected?
How was it normalized?
What was the primary key?
What was the priority order?
How were conflicts handled?
What was retained or excluded?
What does the result mean?
What does it not mean?
```
