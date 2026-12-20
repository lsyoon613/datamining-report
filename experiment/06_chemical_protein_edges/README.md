# 06 · Chemical–protein target edges

This experiment converts ChEMBL mechanism records into chemical–protein edges using official ChEMBL target records and UniProt accessions. CTD chemical–gene records are converted to protein edges only when an official NCBI Gene–UniProt cross-reference exists. `registry_id` is retained for traceability; canonical SMILES is the chemical analysis identity.

Outputs:

- `outputs/chembl_chemical_protein_edges.csv`
- `outputs/ctd_chemical_protein_edges.csv`
- `outputs/chemical_protein_metrics.json`

Action type and source evidence remain on every edge. A mechanism record is not automatically an adverse-effect or neurotoxicity claim.
