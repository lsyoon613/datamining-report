"""Standardize Gene/Protein identifiers without inventing analysis keys.

Official analysis keys are NCBI Gene ID and UniProt accession.  Project-local
IDs are deliberately not created.
"""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "통합데이터"
OUT = Path(__file__).resolve().parents[1] / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

def clean_id(s):
    return (s.astype("string").str.strip().str.replace(r"\.0$", "", regex=True)
            .replace({"<NA>": pd.NA, "nan": pd.NA, "None": pd.NA, "": pd.NA}))

def main():
    cg = pd.read_csv(ROOT / "data/02_linkage/ctd_chemical_gene.csv", dtype=str)
    dg = pd.read_csv(ROOT / "data/02_linkage/ctd_disease_gene.csv", dtype=str)
    pg = pd.read_csv(ROOT / "data/02_linkage/pathway_gene_membership.csv", dtype=str)
    cg["gene_id"] = clean_id(cg.gene_id); dg["gene_id"] = clean_id(dg.gene_id)
    pg["gene_id"] = clean_id(pg.kegg_gene_id)

    sources = [
        cg[["gene_id", "gene_symbol"]].assign(source_database="CTD_chemical_gene"),
        dg[["gene_id", "gene_symbol"]].assign(source_database="CTD_disease_gene"),
        pg[["gene_id", "kegg_gene_name"]].rename(columns={"kegg_gene_name": "gene_symbol"})
          .assign(source_database="KEGG_pathway"),
    ]
    allg = pd.concat(sources, ignore_index=True)
    allg = allg[allg.gene_id.notna() & allg.gene_id.str.fullmatch(r"\d+")].copy()
    gene = (allg.groupby("gene_id", as_index=False)
            .agg(approved_symbol=("gene_symbol", lambda s: sorted(set(s.dropna()))[0] if len(set(s.dropna())) else pd.NA),
                 source_databases=("source_database", lambda s: ";".join(sorted(set(s)))),
                 n_source_records=("gene_id", "size")))
    gene = gene.rename(columns={"gene_id": "ncbi_gene_id"})
    gene["organism"] = "Homo sapiens"
    gene["mapping_status"] = "confirmed_ncbi_gene_id"
    gene.to_csv(OUT / "gene_registry.csv", index=False, encoding="utf-8-sig")

    # Crosswalk preserves every source namespace; no local ID is used.
    xw = allg.rename(columns={"gene_id": "identifier", "source_database": "source_database"})
    xw["namespace"] = "NCBI Gene ID"
    xw = xw[["namespace", "identifier", "gene_symbol", "source_database"]].drop_duplicates()
    xw["mapping_status"] = "confirmed_ncbi_gene_id"
    xw.to_csv(OUT / "gene_identifier_crosswalk.csv", index=False, encoding="utf-8-sig")

    # UniProt protein records from the dedicated Protein workbook.
    up = pd.read_excel(BOOK / "Protein.xlsx", sheet_name="T001_uniprot", dtype=str)
    cols = ["uniprot_accession", "uniprot_id", "reviewed", "protein_name", "organism_name", "organism_id", "gene_primary", "gene_names"]
    up = up[[c for c in cols if c in up.columns]].copy()
    up["uniprot_accession"] = clean_id(up.uniprot_accession)
    up = up[up.uniprot_accession.notna()].drop_duplicates("uniprot_accession")
    up["analysis_key"] = "uniprot_accession"
    up.to_csv(OUT / "protein_registry.csv", index=False, encoding="utf-8-sig")

    metrics = {
        "unique_ncbi_genes": int(gene.ncbi_gene_id.nunique()),
        "gene_source_rows": int(len(allg)),
        "gene_crosswalk_rows": int(len(xw)),
        "unique_uniprot_proteins": int(up.uniprot_accession.nunique()),
        "protein_human_rows": int((up.organism_id == "9606").sum()) if "organism_id" in up else None,
        "protein_reviewed_rows": int(up.reviewed.astype(str).str.lower().eq("true").sum()) if "reviewed" in up else None,
        "unmapped_symbol_only_gene_sources": "not promoted to NCBI registry",
    }
    (OUT / "standardization_metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(metrics, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
