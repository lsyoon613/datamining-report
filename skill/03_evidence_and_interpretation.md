# Evidence and interpretation guide

## Evidence layers

Use the following project-defined labels and explain that they are analysis
schema fields, not database-native claims:

| Layer | Interpretation |
|---|---|
| `direct_chemical_target_mechanism` | ChEMBL mechanism/target record with action type |
| `curated_chemical_gene` | CTD curated chemical–Gene association |
| `curated_CTD_chemical_gene_to_official_protein` | CTD Gene edge converted through official Gene–UniProt mapping |
| `pathway_context` | KEGG/Reactome/WikiPathways membership or relation |
| `AOP_direct_catalogue` | AOP-Wiki MIE/KE/AO catalogue structure |
| `clinical_report` | SIDER or another clinical adverse-effect report |
| `expression_context` | GEO, Expression Atlas, or LINCS context |
| `hypothesis` | Project-derived untested connection |

## AOP versus clinical evidence

AOP-Wiki describes mechanistic event chains:

```text
Molecular Initiating Event → Key Event → Adverse Outcome
```

Clinical reports describe reported human or label-associated adverse effects.
They must remain separate. A SIDER report of suicidal ideation is not proof
that a pathway caused suicidality. An AOP catalogue entry is not proof that a
project chemical triggers that AOP.

Clinical adverse-effect terms are collapsed into eight reporting categories:

- suicidality
- self-harm
- depression
- anxiety/panic
- psychosis/hallucination
- mania
- aggression/impulsivity
- CNS depression

Always retain the original adverse-effect term and source identifier in the
underlying data.

## Pathway interpretation

Mechanistic diagrams may show receptor/protein, second messenger,
kinase/signaling, terminal Gene, and outcome layers. They must include a note
that source pathway relations are not automatically causal chemical effects.
Second messengers must be explicitly classified; not every KEGG compound is a
second messenger.

## Co-exposure interpretation

The co-exposure analysis generates candidates when two chemicals share at least
one Protein, Gene, pathway, or clinical adverse-event category. Primary
mechanistic candidates require a shared Protein, Gene, or pathway. The ranking
rule is transparent prioritization, not a toxicity score, synergy score,
probability, or clinical risk estimate.
