from __future__ import annotations

import io
import json
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "통합데이터"
OUT = Path(__file__).resolve().parents[1] / "outputs"
CACHE = OUT / "uniprot_mapping_cache"
CACHE.mkdir(exist_ok=True)


def main():
    up = pd.read_csv(OUT / "protein_registry.csv", dtype=str)
    accessions = sorted(up.uniprot_accession.dropna().unique())
    rows = []
    session = requests.Session()
    session.headers["User-Agent"] = "neuro-mix-tox-coursework/1.0"
    fields = "accession,id,protein_name,gene_names,organism_id,reviewed,go_id,xref_geneid,xref_ensembl,xref_refseq"
    for start in range(0, len(accessions), 100):
        chunk = accessions[start:start + 100]
        cache = CACHE / f"batch_{start:05d}.tsv"
        if cache.exists():
            text = cache.read_text(encoding="utf-8")
        else:
            q = " OR ".join(f"accession:{a}" for a in chunk)
            r = session.get("https://rest.uniprot.org/uniprotkb/search",
                            params={"query": f"({q})", "format": "tsv", "fields": fields, "size": 500}, timeout=120)
            r.raise_for_status()
            text = r.text
            cache.write_text(text, encoding="utf-8")
            time.sleep(0.2)
        if text.strip():
            rows.append(pd.read_csv(io.StringIO(text), sep="\t", dtype=str))
        print(f"{min(start + 100, len(accessions))}/{len(accessions)}", flush=True)
    api = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
    api.to_csv(OUT / "uniprot_official_mapping.csv", index=False, encoding="utf-8-sig")

    # Keep the official accession as the protein key; all other IDs are xrefs.
    cross = api.rename(columns={"Entry": "uniprot_accession", "Gene Names": "gene_names",
                               "GeneID": "ncbi_gene_id", "Ensembl": "ensembl_xrefs",
                               "RefSeq": "refseq_xrefs"})
    for col in ["uniprot_accession", "ncbi_gene_id", "ensembl_xrefs", "refseq_xrefs"]:
        if col not in cross:
            cross[col] = pd.NA
    cross["mapping_status"] = cross.apply(
        lambda r: "confirmed_uniprot_crossref" if pd.notna(r.ncbi_gene_id) or pd.notna(r.ensembl_xrefs)
        else "unmapped_official_crossref", axis=1)
    keep = ["uniprot_accession", "ncbi_gene_id", "ensembl_xrefs", "refseq_xrefs",
            "Gene names", "Organism ID", "Reviewed", "mapping_status"]
    keep = [c for c in keep if c in cross.columns]
    cross[keep].drop_duplicates().to_csv(OUT / "gene_protein_crosswalk.csv", index=False, encoding="utf-8-sig")

    metrics = {
        "input_uniprot_accessions": len(accessions),
        "official_records_returned": int(len(api)),
        "mapped_accessions": int(cross.mapping_status.eq("confirmed_uniprot_crossref").sum()),
        "unmapped_accessions": int(cross.mapping_status.eq("unmapped_official_crossref").sum()),
        "with_ncbi_gene_xref": int(cross.ncbi_gene_id.notna().sum()),
        "with_ensembl_xref": int(cross.ensembl_xrefs.notna().sum()),
        "with_refseq_xref": int(cross.refseq_xrefs.notna().sum()),
    }
    (OUT / "crosswalk_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
