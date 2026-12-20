# Analysis evidence schema and derived criteria

This document records project-derived analysis fields. These labels are not
claims that the source databases use the same terminology.

## Evidence layers

| project label | meaning | does not mean |
|---|---|---|
| `direct_chemical_target_mechanism` | ChEMBL mechanism record links a chemical to a target; action type is retained | clinical toxicity or mixture synergy |
| `curated_CTD_chemical_gene_to_official_protein` | CTD chemical–gene record was linked to UniProt through an official NCBI Gene–UniProt cross-reference | direct physical protein binding unless CTD says so |
| `curated_chemical_gene` | curated chemical–gene association from CTD | causal neurotoxicity |
| `pathway_context` | Gene/protein is a member of, or has a relation in, KEGG/Reactome/WikiPathways | pathway activation or inhibition by the chemical |
| `AOP_direct_catalogue` | AOP-Wiki MIE/KE/AO catalogue record | proof that a project chemical triggers the AOP |
| `clinical_report` | SIDER/clinical source reports an adverse-effect term | causality, incidence, or patient risk |
| `expression_context` | RNA/proteomic context from GEO/Atlas/LINCS | protein activity or toxicity proof |
| `hypothesis` | project-level inferred connection requiring testing | observed evidence |

## Gene inclusion rule

For the primary pathway analysis, a Gene is retained when it has either:

1. direct chemical–gene evidence; or
2. disease-gene evidence and membership in a selected primary pathway.

Pathway membership alone is not sufficient for primary Gene inclusion. Excluded
records are retained in the decision table with an exclusion reason.

## Primary pathway rule

The 35 pathway candidates were reduced to a 13-pathway primary set for the
first-pass analysis. The primary set emphasizes neurotransmission, synaptic
plasticity, calcium signaling, redox/mitochondrial context, apoptosis, and MAPK.
The remaining pathways are retained as supporting context rather than deleted.

## Co-exposure prioritization rule

Pairs are generated only when two chemicals share at least one protein, Gene,
pathway, or clinical adverse-event category. Primary mechanistic pairs require
at least one shared protein, Gene, or pathway. Ranking is deterministic:

1. number of distinct evidence layers shared, descending;
2. number of shared features, descending;
3. chemical names, alphabetical tie-break.

This is a candidate-prioritization rule, not a toxicity score, synergy score,
probability, or causal estimate.

## Clinical outcome rule

SIDER terms were collapsed into eight reporting categories: suicidality,
self-harm, depression, anxiety/panic, psychosis/hallucination, mania,
aggression/impulsivity, and CNS depression. Original terms and identifiers are
retained. The categories summarize reported adverse effects and are not
interpreted as causal outcomes.

## Interpretation rule

Every final claim must state whether it is:

- direct source evidence;
- a cross-database identity mapping;
- pathway/mechanistic context;
- an AOP catalogue connection;
- a clinical reported association; or
- a project hypothesis.

The future `skill/` and English report must reproduce these definitions,
thresholds, exclusions, and limitations rather than presenting project labels
as database-native facts.
