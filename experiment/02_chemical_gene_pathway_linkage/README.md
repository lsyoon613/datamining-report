# 02 · Chemical–gene–pathway linkage

This experiment projects the unified chemical structures onto the existing CTD chemical–gene associations, disease–gene associations, and pathway gene-membership table.

## Rule

CTD chemical IDs are MeSH IDs. They are joined to `experiment/01_chemical_identifier_unification/outputs/identifier_xwalk.csv`. The analysis key is the official `inchikey_skeleton`; `registry_id` is retained only for internal traceability. Disease and pathway joins use the normalized NCBI Gene ID (`gene_id`). Pathway membership is treated as annotation, not as evidence of causal activation.

## Outputs

- `outputs/chemical_gene_edges.csv`: source chemical–gene edges plus `registry_id`.
- `outputs/chemical_disease_gene_hits.csv`: chemical-associated genes overlapping curated disease genes.
- `outputs/chemical_pathway_gene_hits.csv`: chemical-associated genes appearing in pathway membership.
- `outputs/linkage_metrics.json`: reproducible counts and mapping coverage.
- `outputs/table_*.csv`: compound, disease, and pathway summaries.
- `figures/fig01_chemical_gene_disease_overlap.png`: report-ready overlap plot.
- `data/02_linkage/*.csv`: trimmed workbook extracts used by the script.

## Reproduce

```bash
cd experiment/02_chemical_gene_pathway_linkage
python scripts/01_build_linkage.py
python scripts/02_figures_tables.py
```

This is an association layer. It does not claim that a chemical causes a disease or activates every pathway containing an associated gene; direction and evidence quality must be modeled separately in the mixed-exposure analysis.
