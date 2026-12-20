# Shared Molecular Targets and Signaling Pathways Linking Diverse Chemical Exposures to Neurotoxicity and Psychiatric Adverse-Event Hypotheses under Co-exposure

## Abstract

This project integrates public chemical, Gene, Protein, pathway, adverse-event,
and adverse-outcome data to identify shared molecular features that may be
relevant to neurotoxicity and neurological or psychiatric adverse-event
hypotheses under co-exposure. Chemical structures were standardized as
canonical isomeric SMILES. Genes were analyzed using NCBI Gene IDs and Proteins
using UniProt accessions. ChEMBL and CTD records were retained as typed edges,
while KEGG pathway membership, AOP-Wiki event catalogues, and SIDER clinical
reports were kept as separate evidence layers. The chemical workflow began with
8,567 source entities, resolved 7,507 structures, and produced 4,990 final
canonical-SMILES chemical records. The Gene and Protein resources contained
3,212 NCBI Gene IDs and 6,487 UniProt accessions, respectively. Co-exposure
candidate pairs were prioritized when they shared Protein, Gene, pathway, or
clinical adverse-event evidence. The results are hypothesis-generating rather
than causal, clinical, or synergy claims.

**Keywords:** chemical standardization; neurotoxicity; signaling pathway;
chemical–Protein network; AOP-Wiki; adverse events; co-exposure

## 1. Introduction

Chemical exposures relevant to the nervous system include controlled substances,
medicines, environmental chemicals, and other compounds collected in
neurotoxicity-oriented databases. Their effects may converge on receptors,
transporters, ion channels, second messengers, kinases, transcriptional
responses, and cellular outcomes. Co-exposure is therefore difficult to assess
using names or database membership alone.

The research question was:

> Which shared molecular targets and signaling pathways may connect diverse
> chemical exposures to neurotoxicity and neurological or psychiatric
> adverse-event hypotheses under co-exposure?

The project had five objectives: (1) standardize chemical identities; (2)
standardize Gene and Protein identifiers; (3) connect chemicals to targets and
pathways; (4) distinguish AOP mechanisms from clinical adverse-event reports;
and (5) identify interpretable co-exposure candidates for further testing.

## 2. Data sources and scope

The chemical integration used trimmed extracts from CTD, SIDER, ChEMBL,
PubChem, and the INCB reference lists. The project was not restricted to
psychoactive substances: the INCB list was retained as a reference class within
a broader chemical universe. Gene and Protein information came from CTD, KEGG,
UniProt, ChEMBL, and related public resources. Pathway information was obtained
from KEGG and supplemented by the existing Reactome, WikiPathways, and AOP-Wiki
collection.

The database extracts are not complete copies of the source databases. They are
bounded, report-relevant extracts stored in `data/`. Raw and intermediate
analysis outputs are retained in `experiment/` for reproducibility.

## 3. Methods

### 3.1 Chemical standardization

Each available structure was parsed with RDKit and processed as follows:

```text
source SMILES/InChI → Mol → Cleanup → Uncharger → canonical isomeric SMILES
```

The final analysis identity was the canonical isomeric SMILES. InChIKey was
retained for external database cross-reference and quality checks. Internal
`registry_id` values were used only for file traceability and were not used as
biological analysis identifiers.

The final audit found 4,990 valid canonical-SMILES records, no missing SMILES,
no invalid SMILES, and no recomputed SMILES–InChIKey mismatches. The registry
also retained 4,948 stereo-specific variants.

### 3.2 Gene and Protein standardization

The Gene analysis key was the official NCBI Gene ID. Gene symbols were retained
as human-readable labels and aliases, not as primary keys. The Protein analysis
key was the UniProt accession. UniProt records were linked to NCBI Gene,
Ensembl, and RefSeq only through official cross-references.

The resulting resources contained 3,212 unique NCBI Gene IDs and 6,487 UniProt
accessions. Official cross-references were available for 6,449 Protein records;
38 remained unmapped at that stage. Gene–Protein relationships were treated as
one-to-many because a Gene may produce multiple isoforms.

### 3.3 Evidence layers

The analysis used project-defined evidence-layer labels. These labels are an
explicit analysis schema, not database-native causal classifications.

| Layer | Interpretation |
|---|---|
| Direct chemical target | ChEMBL mechanism/target record with action type |
| Curated chemical–Gene | CTD curated chemical–Gene association |
| Protein cross-reference | CTD Gene edge converted through official Gene–UniProt mapping |
| Pathway context | KEGG/Reactome/WikiPathways membership or relation |
| AOP direct catalogue | AOP-Wiki MIE/KE/AO event structure |
| Clinical report | SIDER reported adverse-effect term |
| Expression context | GEO, Expression Atlas, or LINCS context |
| Hypothesis | Project-derived, untested connection |

### 3.4 Pathway and outcome framework

Pathway membership was not interpreted as pathway activation. Mechanistic
relations were represented as edges between selected receptor/Protein,
second-messenger, signaling, and terminal-Gene nodes. AOP-Wiki was treated as
a mechanistic adverse-outcome framework:

```text
Molecular Initiating Event → Key Event → Adverse Outcome
```

Clinical adverse effects were kept separate from AOP events. SIDER terms were
collapsed into eight reporting categories: suicidality, self-harm,
depression, anxiety/panic, psychosis/hallucination, mania,
aggression/impulsivity, and CNS depression. Original terms were retained.

### 3.5 Co-exposure analysis

Two chemicals became a candidate pair when they shared at least one Protein,
Gene, pathway, or clinical adverse-event category. Primary mechanistic pairs
required at least one shared Protein, Gene, or pathway. Clinical-only pairs
were retained separately and were not treated as mechanistic candidates.

Pairs were prioritized by the number of distinct evidence layers shared and
then by the number of shared features. This rule is a transparent prioritization
procedure, not a toxicity score, synergy probability, or clinical risk model.

## 4. Results

### 4.1 Identity integration

The workflow began with 8,567 source chemical entities. A structure was resolved
for 7,507 entities (87.6%). Canonical-SMILES grouping produced 4,990 final
chemical records. The final chemical audit contained no missing or invalid
SMILES.

The Gene standardization produced 3,212 unique NCBI Gene IDs. The Protein
standardization produced 6,487 UniProt accessions. These official identifiers
allow chemical, Gene, Protein, and pathway records to be joined without using
ambiguous names as primary keys.

### 4.2 Chemical–Gene and Chemical–Protein connections

The CTD chemical–Gene extract contained 770 edges involving nine chemicals and
583 Genes. ChEMBL mechanism records generated 1,129 chemical–Protein edges,
while CTD chemical–Gene edges converted through official Gene–UniProt mappings
generated 462 additional Protein edges. Action types such as agonist,
antagonist, inhibitor, and blocker were retained rather than collapsed into a
generic interaction.

### 4.3 Pathway and adverse-outcome context

The initial pathway collection contained 35 KEGG pathway candidates. A primary
set emphasized neurotransmission, synaptic plasticity, calcium signaling,
redox/mitochondrial context, apoptosis, and MAPK signaling. The selected
pathways included dopaminergic, serotonergic, GABAergic, glutamatergic, and
cholinergic synapses; synaptic vesicle cycling; calcium signaling; long-term
potentiation; glutathione metabolism; apoptosis; and MAPK signaling.

The AOP collection contained 58 unique AOPs and 45 unique AO events. SIDER
matching produced 5,437 rows across the eight clinical categories and mapped to
748 standardized chemical records. These values describe database coverage,
not population incidence or causal risk.

### 4.4 Co-exposure candidates

The pair-generation step found 1,014 primary mechanistic pairs with shared
Protein, Gene, or pathway evidence. A much larger clinical-only set was kept
separate because shared adverse-event categories alone do not establish a
shared molecular mechanism.

Five representative cases were selected for visualization. One familiar
combination was retained as a known-risk control, while four were selected as
mechanistically complementary candidates to avoid making the report a list of
obvious same-direction drug combinations:

- Diazepam + oxycodone (known-risk control)
- Fentanyl + MDMA
- Fentanyl + cocaine
- Heroin + methylphenidate
- Morphine + MDMA

The corresponding figures show convergence of target, Gene, pathway, and/or
clinical evidence. They are candidate mechanism diagrams, not proof that the
pairs produce synergistic toxicity.

## 5. Discussion

The principal value of the workflow is identity and evidence separation. A
chemical can be connected to a Protein through a ChEMBL mechanism record, to a
Gene through CTD, to a pathway through membership, and to a clinical outcome
through SIDER; these edges do not have identical evidentiary meaning. Keeping
them typed prevents a pathway annotation or adverse-effect label from being
mistaken for a causal toxicological mechanism.

The pathway schematics emphasize a compact textbook-style view: receptor or
signaling Protein, second messenger, kinase/signaling layer, terminal Gene, and
outcome. The complete relation tables remain available in `experiment/`, while
the report figures show only a small interpretable subgraph.

The co-exposure candidates suggest where multiple evidence layers converge. For
example, opioid, benzodiazepine, and stimulant combinations can share target,
pathway, and clinical-outcome context in the available public data. This does
not establish dose-dependent interaction or clinical synergy. It provides a
reproducible shortlist for literature review, assay design, and future
experimental testing.

### 5.1 Exploratory analyses and rejected shortcuts

Several exploratory routes were tested before selecting the final analysis
design. Direct string matching of names, CAS, CID, ChEMBL ID, InChIKey, and
SMILES was rejected because source records differed in salts, stereochemistry,
tautomer representation, and identifier formatting. Structure parsing followed
by canonical isomeric SMILES generation was therefore used, with InChIKey kept
for cross-reference QA.

An earlier InChIKey-skeleton registry was useful for constitution-level overlap
auditing but did not match the final requirement that canonical SMILES define
analysis identity. The registry was rebuilt using canonical SMILES, increasing
the final count from the historical 4,709 skeleton groups to 4,990 records.

Pathway membership alone was also tested as a Gene filter. It produced too many
Genes and was rejected as the sole inclusion criterion. The final primary Gene
rule requires direct chemical evidence or disease-gene evidence within a
selected pathway. Membership-only Genes remain in decision tables but are not
used in primary mechanistic figures. A composite Gene importance score was
also rejected because binding, disease association, pathway membership, and
RNA expression are not commensurate measurements; deterministic gates and
explicit exclusion reasons were preferred.

Finally, treating every SIDER adverse-effect category as mechanistic evidence
generated 223,299 clinical-only pairs. The final design separates these from
1,014 primary mechanistic pairs so common labels such as depression or anxiety
do not dominate target-based discovery.

### 5.2 Individual variability and additional public resources

ClinPGx, LINCS/iLINCS, GEO/Expression Atlas, TCGA/GDC/cBioPortal, and
ClinicalTrials.gov were retained as secondary context layers rather than pooled
as equivalent evidence.

The ClinPGx extract contained 133 INCB-related summary records. It can connect
drug, Gene, variant, phenotype, and evidence level, supporting questions about
individual response variability. A pharmacokinetic or efficacy annotation is
not automatically a neurotoxicity association, and population allele frequency
is not an individual's genotype or risk.

The LINCS extract contained 43 signature records. Perturbation signatures can
show transcriptional response context or pathway convergence, but they do not
directly measure Protein activity or clinical adverse events. Cell line, dose,
time, and assay context must remain attached.

The selected GEO extracts contained 32,552 count rows, 18,131 differential-
expression rows, and 61 significant-gene rows; Expression Atlas extracts
contained 7,606 differential-expression rows. These were treated as expression
context only. Microarray and RNA-seq results were not pooled, and RNA abundance
was not interpreted as Protein activity.

The selected cBioPortal extracts contained 7 molecular rows and 1 project row
from a liver-cancer context. They are not primary neurological evidence. The
ClinicalTrials.gov extract contained 190 rows. Trial registration or completion
does not establish a positive result; intervention, population, design,
outcome, results-posted status, and applicability must be checked.

These resources extend the evidence model as follows:

```text
chemical–Protein/Gene mechanism + pathway/AOP context
    + clinical adverse-event reports + PGx variation
    + perturbation/expression context + trial applicability
```

They are not independent measurements of one outcome and are never pooled
without preserving their measurement layer.

## 6. Limitations and research significance

The extracts are incomplete relative to their parent databases, and source
records differ in species, tissue, assay, dose, time, and evidence quality.
ChEMBL target mechanisms do not automatically describe neurotoxicity. CTD
associations do not necessarily indicate direct binding. Pathway membership does
not establish activation. RNA expression is contextual and does not directly
measure Protein activity. SIDER reports do not establish individual risk or
causality. AOP catalogues do not prove that a project chemical triggers an AOP.

The analysis also does not estimate exposure concentration, dose response,
incidence, treatment efficacy, or poisoning-management recommendations. The
results are computational and literature-based hypotheses only.

Despite these limitations, the project provides a reusable integration pattern:
official chemical, Gene, and Protein identifiers are connected to typed
mechanistic, pathway, AOP, and clinical evidence. This structure supports
transparent comparison of diverse chemical exposures without assuming that all
database edges have the same biological meaning.

## 7. Conclusion

Canonical structure standardization and official Gene/Protein identifiers made
it possible to compare heterogeneous chemical records across public databases.
The integrated network identified candidate co-exposure pairs with shared
Proteins, Genes, pathways, and clinical adverse-event categories. These pairs
should be interpreted as testable neurotoxicity and psychiatric adverse-event
hypotheses, not as proven synergistic interactions. The accompanying data,
experiment scripts, evidence schema, and figures provide a reproducible basis
for future literature validation and experimental prioritization.

## References and data resources

The final reference list should include the official documentation and release
pages for PubChem, ChEMBL, CTD, SIDER, UniProt, KEGG, Reactome, WikiPathways,
AOP-Wiki, ClinPGx, LINCS, GEO/Expression Atlas, and ClinicalTrials.gov, along
with the source papers cited by the selected database records. Retrieval dates,
source URLs, and record-level provenance are retained in the `data/` and
`experiment/` outputs.
