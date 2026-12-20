# Mandatory report completeness checklist

Solar Pro 4 must verify every item below before producing the final report.
The report is incomplete if any item is only named without describing its
record structure, processing, decision rule, result, and limitation.

## A. Database structure and record units

Create a table with one row per resource and the following columns:

```text
resource
record unit
important fields
extracted size
analysis role
known limitation
```

The table must cover PubChem, ChEMBL, CTD, SIDER, UniProt, KEGG, Reactome or
WikiPathways, AOP-Wiki, ClinPGx, LINCS, GEO/Expression Atlas,
TCGA/GDC/cBioPortal, and ClinicalTrials.gov where data were collected or
screened. Explain that a chemical record, a Gene association, a Protein record,
a pathway membership row, an AOP event, an adverse-effect term, a trial, and an
expression measurement are different record units.

## B. Data collection and scale

Describe:

1. why complete databases were not downloaded;
2. how bounded extracts were selected;
3. what provenance fields were retained;
4. what files were written to `data/`;
5. the number of source entities, rows, records, and unique entities.

At minimum report these current values with definitions:

- 8,567 source chemical entities;
- 7,507 resolved chemical structures;
- 4,990 canonical-SMILES chemical records;
- 3,212 NCBI Gene IDs;
- 6,487 UniProt accessions;
- 770 CTD chemical–Gene rows;
- 395 ChEMBL mechanism rows;
- 5,981 KEGG membership rows;
- 52,364 SIDER adverse-effect source rows;
- 145 AOP catalogue rows, 45 unique AO events, 58 unique AOPs;
- 133 ClinPGx summary rows;
- 43 LINCS metadata rows;
- 32,552 GEO count rows, 18,131 GEO differential-expression rows,
  61 significant-gene rows;
- 7,606 Expression Atlas differential-expression rows;
- 190 ClinicalTrials.gov rows.

## C. Step-by-step standardization

### Chemical

Describe the source identifier bundle, resolution cascade, RDKit parsing,
largest-fragment rule, Cleanup, Uncharger, canonical isomeric SMILES generation,
InChIKey QA role, unresolved records, and final audit results. Explain why
name/CAS-only matching was insufficient and why canonical SMILES—not an
internal ID—became the analysis identity.

### Gene

Describe NCBI Gene ID as the analysis key, symbol/alias handling, official
cross-references, organism handling, obsolete/merged/withdrawn/unmapped status,
and why symbol-only matching is unsafe.

### Protein

Describe UniProt accession as the analysis key, official NCBI Gene/Ensembl/
RefSeq cross-references, reviewed status, isoforms, one-to-many Gene–Protein
relationships, and unmapped accessions.

## D. Conflict, priority, and missing-data handling

The report must include a dedicated subsection explaining:

- resolution cascade priority;
- representative structure selection;
- canonical SMILES grouping;
- identifier conflicts;
- same-name and same-CAS conflicts;
- official-ID versus symbol matching;
- human versus non-human records;
- direct versus inferred mappings;
- unresolved and missing records;
- why records were retained rather than silently deleted.

## E. Evidence-layer schema

Explain that `evidence_layer` is a project-defined schema created to prevent
heterogeneous claims from being pooled. For every layer, give its source,
record type, supported claim, unsupported claim, and use in the network:

```text
direct_chemical_target_mechanism
curated_chemical_gene
curated_CTD_chemical_gene_to_official_protein
pathway_context
AOP_direct_catalogue
clinical_report
expression_context
hypothesis
```

Explicitly explain why pathway membership, an RNA change, a clinical label, and
an assay mechanism are not equivalent evidence.

## F. Connectivity evaluation

Describe actual connection checks, not only the final graph:

1. chemical identifier → canonical SMILES;
2. chemical identifier → official structure key;
3. chemical → Gene;
4. chemical → Protein;
5. Gene → Protein official crosswalk;
6. Gene → pathway membership;
7. Protein/Gene → AOP event context;
8. chemical → clinical adverse-event category.

For each connection state the join keys, mapping success, unmapped count,
duplicates, and interpretation limit. Include at least one QA table.

## G. Co-exposure method

Describe the exact sequence:

1. build feature sets for every chemical;
2. generate unordered pairs with at least one shared feature;
3. label each shared feature by evidence layer;
4. define primary mechanistic pairs;
5. separate clinical-only pairs;
6. rank by independent evidence-layer count;
7. break ties by shared-feature count and then name.

Explain conflict handling: preserve conflicting source edges, do not average
incompatible claims, prefer official identity mapping, and never convert a
shared feature into proven synergy. Separate one known-risk control from
mechanistically complementary candidates.

## H. Individual variability and secondary analyses

The report must include an explicit subsection for:

- ClinPGx drug–Gene–variant–phenotype context;
- LINCS perturbation signatures;
- GEO and Expression Atlas expression context;
- TCGA/GDC/cBioPortal cohort-specific molecular context;
- ClinicalTrials.gov study design and outcome applicability.

For each, state what was attempted, what data were available, what was not
available, and why the resource was not treated as direct neurotoxicity proof.

## I. Visual and table interpretation

Every main figure and table must have a caption or paragraph explaining:

- source data;
- unit of analysis;
- filtering or ranking rule;
- what the visual pattern supports;
- what it cannot establish.

The report must contain at least one table for database structure, one for
standardization/QA, one for evidence layers or filters, and one for candidate
pairs. It must contain an identity-resolution figure, a clean pathway
schematic, an evidence-layer matrix, and a representative co-exposure figure.

## Final build rules

- [ ] Figure numbers are sequential (no missing/duplicate numbers).
- [ ] Every generated case-study schematic is embedded in the DOCX (not only one case).
- [ ] The report is generated only after `report/build_report_from_skill.py` passes.
- [ ] Korean review DOCX is local-only and excluded from git commits/pushes.
- [ ] Any regenerated draft (e.g., Solar test) is compared against this checklist before adoption.
