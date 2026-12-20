"""Build chemical--gene--disease/pathway linkage tables from the workbook extracts."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "통합데이터"
DATA = ROOT / "data" / "02_linkage"
OUT = Path(__file__).resolve().parents[1] / "outputs"
DATA.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)


def save_extract(book: str, sheet: str, filename: str) -> pd.DataFrame:
    df = pd.read_excel(BOOK / book, sheet_name=sheet)
    df.to_csv(DATA / filename, index=False, encoding="utf-8-sig")
    return df


def main() -> None:
    xwalk = pd.read_csv(
        ROOT / "experiment/01_chemical_identifier_unification/outputs/identifier_xwalk.csv",
        dtype=str,
    )
    xwalk = xwalk[xwalk.namespace == "MeSH_ID"].copy()
    xwalk = xwalk[["identifier", "registry_id", "preferred_name", "smiles", "inchikey"]]
    xwalk = xwalk.rename(columns={"identifier": "chemical_id"}).drop_duplicates("chemical_id")

    chem_gene = save_extract("Gene.xlsx", "T014_ctd_incb_chemical_ge", "ctd_chemical_gene.csv")
    disease_gene = save_extract("Gene.xlsx", "T013_ctd_disease_genes_cu", "ctd_disease_gene.csv")
    pathway_gene = save_extract("Pathway.xlsx", "T002_gene_membership", "pathway_gene_membership.csv")

    # Normalize IDs before joins; retain the original source fields for audit.
    chem_gene["chemical_id"] = chem_gene.chemical_id.astype(str).str.strip()
    chem_gene["gene_id"] = chem_gene.gene_id.astype(str).str.replace(r"\.0$", "", regex=True)
    disease_gene["gene_id"] = disease_gene.gene_id.astype(str).str.replace(r"\.0$", "", regex=True)
    # KEGG membership extract stores the NCBI Gene identifier as kegg_gene_id.
    pathway_gene = pathway_gene.rename(columns={"kegg_gene_id": "gene_id", "kegg_gene_name": "gene_symbol"})
    pathway_gene["gene_id"] = pathway_gene.gene_id.astype(str).str.replace(r"\.0$", "", regex=True)

    edges = chem_gene.merge(xwalk, on="chemical_id", how="left", validate="many_to_one")
    # Official chemical analysis key; registry_id is bookkeeping only.
    edges["inchikey_skeleton"] = edges["inchikey"].astype("string").str.split("-").str[0]
    edges["chemical_resolution"] = edges.registry_id.notna().map({True: "registry_match", False: "unmatched_mesh_id"})
    edges.to_csv(OUT / "chemical_gene_edges.csv", index=False, encoding="utf-8-sig")

    # Disease-level overlap: chemical-associated genes that are also disease genes.
    disease_hits = edges.merge(
        disease_gene[["query_term", "disease_id", "disease_name", "gene_id", "gene_symbol", "direct_evidence"]],
        on="gene_id", how="inner", suffixes=("_chemical", "_disease"),
    )
    disease_hits.to_csv(OUT / "chemical_disease_gene_hits.csv", index=False, encoding="utf-8-sig")

    # Pathway overlap is intentionally kept as membership, not causal direction.
    pathway_hits = edges.merge(pathway_gene, on="gene_id", how="inner", suffixes=("_chemical", "_pathway"))
    pathway_hits.to_csv(OUT / "chemical_pathway_gene_hits.csv", index=False, encoding="utf-8-sig")

    stats = {
        "source_chemical_gene_edges": int(len(chem_gene)),
        "chemical_gene_edges": int(len(edges)),
        "mapped_edges": int(edges.registry_id.notna().sum()),
        "unmatched_mesh_edges": int(edges.registry_id.isna().sum()),
        "mapped_registry_compounds": int(edges.registry_id.nunique()),
        "chemical_genes": int(edges.gene_id.nunique()),
        "disease_gene_rows": int(len(disease_gene)),
        "disease_gene_overlap_rows": int(len(disease_hits)),
        "disease_gene_overlap_compounds": int(disease_hits.registry_id.nunique()),
        "disease_gene_overlap_genes": int(disease_hits.gene_id.nunique()),
        "pathway_membership_rows": int(len(pathway_gene)),
        "pathway_overlap_rows": int(len(pathway_hits)),
        "pathway_overlap_compounds": int(pathway_hits.registry_id.nunique()),
        "pathway_overlap_genes": int(pathway_hits.gene_id.nunique()),
        "diseases_with_hits": int(disease_hits.disease_id.nunique()),
    }
    (OUT / "linkage_metrics.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(stats, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
