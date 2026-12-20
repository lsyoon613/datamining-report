# 03 · Gene and protein identifier standardization

No project-specific identifier is used as an analysis key.

- Gene analysis key: **NCBI Gene ID**
- Protein analysis key: **UniProt accession**
- Pathway analysis keys: native KEGG/Reactome/WikiPathways IDs

Gene symbols are labels and aliases, not primary keys. Source rows that contain only a symbol or probe identifier are retained as unmapped evidence and are not silently promoted into the NCBI Gene registry.

## Outputs

- `outputs/gene_registry.csv`
- `outputs/gene_identifier_crosswalk.csv`
- `outputs/protein_registry.csv`
- `outputs/uniprot_official_mapping.csv`
- `outputs/gene_protein_crosswalk.csv`
- `outputs/crosswalk_metrics.json`
- `outputs/standardization_metrics.json`

## Reproduce

```bash
python scripts/01_build_registries.py
python scripts/02_uniprot_crosswalk.py
```
