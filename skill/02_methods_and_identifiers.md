# Methods: identifiers and data integration

## Chemical identity

Every structure is parsed with RDKit and standardized as:

```text
source structure → Mol → Cleanup → Uncharger → canonical isomeric SMILES
```

The official chemical analysis identity is the canonical isomeric SMILES.
InChIKey is retained for external database cross-reference and QA. `registry_id`
is an internal traceability field only and must not be described as a biological
or official chemical identifier.

Current chemical results:

- 8,567 source entities
- 7,507 resolved structures
- 4,990 canonical-SMILES chemical records
- 4,948 stereo-specific structure variants
- 0 missing or invalid SMILES after final audit
- 0 recomputed SMILES–InChIKey mismatches

Tautomer-insensitive keys were used during earlier QA, but the final chemical
grouping and downstream analysis use canonical SMILES. Explain this transition
explicitly if the earlier 4,709 figure appears in historical logs.

## Gene identity

The official Gene analysis key is **NCBI Gene ID**. Symbols are labels, not
primary keys. Ensembl, HGNC, aliases, and source namespaces are cross-reference
fields when available. Symbol-only records are not silently converted into
official Gene records.

Current Gene registry: 3,212 unique NCBI Gene IDs.

## Protein identity

The official Protein analysis key is **UniProt accession**. UniProt records are
linked to NCBI Gene, Ensembl, and RefSeq only through official cross-references.
Gene–Protein is a one-to-many relationship because one Gene may produce several
protein isoforms.

Current Protein registry: 6,487 UniProt accessions; 6,449 have an official
NCBI Gene or Ensembl cross-reference; 38 remain unmapped at that cross-reference
stage.

## Pathway identity

Native KEGG, Reactome, and WikiPathways IDs are preserved. A pathway membership
edge means that an entity is annotated as a pathway member; it does not prove
that a chemical activates or inhibits the pathway.
