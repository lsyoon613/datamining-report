"""Deterministic primary pathway/Gene filtering and compound-role annotation."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data" / "02_linkage"
OUT = Path(__file__).resolve().parents[1] / "outputs"

PRIMARY = {
    "hsa04720": "Long-term potentiation", "hsa04721": "Synaptic vesicle cycle",
    "hsa04724": "Glutamatergic synapse", "hsa04725": "Cholinergic synapse",
    "hsa04726": "Serotonergic synapse", "hsa04727": "GABAergic synapse",
    "hsa04728": "Dopaminergic synapse", "hsa04730": "Long-term depression",
    "hsa04020": "Calcium signaling pathway", "hsa00190": "Oxidative phosphorylation",
    "hsa00480": "Glutathione metabolism", "hsa04210": "Apoptosis",
    "hsa04010": "MAPK signaling pathway",
}

def main():
    p = pd.read_csv(DATA / "pathway_gene_membership.csv", dtype=str)
    chem = pd.read_csv(DATA / "ctd_chemical_gene.csv", dtype=str)
    dis = pd.read_csv(DATA / "ctd_disease_gene.csv", dtype=str)
    p["gene_id"] = p.kegg_gene_id.astype(str)
    chem_ids = set(chem.gene_id.dropna().astype(str))
    disease_ids = set(dis.gene_id.dropna().astype(str))
    p = p[p.source_pathway_id.isin(PRIMARY)].copy()
    deg = p.groupby("gene_id").size().rename("pathway_membership_count")
    rows = []
    for gene, g in p.groupby("gene_id"):
        direct = gene in chem_ids
        disease = gene in disease_ids
        count = int(deg[gene])
        # Primary inclusion: direct chemical evidence, or disease evidence in
        # a selected pathway. Membership alone is not sufficient.
        include = direct or disease
        reason = "direct_chemical_gene_evidence" if direct else "disease_gene_in_selected_pathway" if disease else "pathway_membership_only"
        for _, r in g.drop_duplicates("source_pathway_id").iterrows():
            rows.append({"source_pathway_id": r.source_pathway_id,
                         "pathway_name": PRIMARY[r.source_pathway_id],
                         "ncbi_gene_id": gene,
                         "gene_symbol": r.kegg_gene_name,
                         "pathway_membership_count": count,
                         "direct_chemical_evidence": direct,
                         "disease_gene_evidence": disease,
                         "include_primary": include,
                         "decision_reason": reason if include else "no_direct_chemical_or_disease_evidence"})
    f = pd.DataFrame(rows)
    f.to_csv(OUT / "gene_filter_decisions.csv", index=False, encoding="utf-8-sig")
    selected = f[f.include_primary].copy()
    selected.to_csv(OUT / "primary_pathway_genes.csv", index=False, encoding="utf-8-sig")

    # A small curated role table avoids incorrectly calling every KEGG compound
    # a second messenger.
    roles = [
        ("C00076", "Calcium ion", "second_messenger", "KEGG", "high"),
        ("C00002", "ATP", "energy_cofactor", "KEGG", "high"),
        ("C00035", "GTP", "signaling_nucleotide", "KEGG", "high"),
        ("C00575", "cAMP", "second_messenger", "KEGG", "high"),
        ("C00942", "cGMP", "second_messenger", "KEGG", "high"),
        ("C00165", "Diacylglycerol", "second_messenger", "KEGG", "high"),
        ("C01245", "Inositol 1,4,5-trisphosphate", "second_messenger", "KEGG", "high"),
        ("C00445", "Phosphatidylinositol 4,5-bisphosphate", "second_messenger_precursor", "KEGG", "medium"),
        ("C00022", "Pyruvate", "metabolite", "KEGG", "high"),
        ("C00031", "Glucose", "metabolite", "KEGG", "high"),
    ]
    pd.DataFrame(roles, columns=["compound_id", "compound_name", "compound_role", "role_source", "confidence"]).to_csv(OUT / "compound_role_classification.csv", index=False, encoding="utf-8-sig")

    metrics = {"all_candidate_pathways": 35, "primary_pathways": len(PRIMARY),
               "candidate_pathway_genes": int(f.ncbi_gene_id.nunique()),
               "primary_pathway_genes": int(selected.ncbi_gene_id.nunique()),
               "excluded_pathway_genes": int(f.loc[~f.include_primary, "ncbi_gene_id"].nunique()),
               "primary_gene_pathway_rows": int(len(selected))}
    (OUT / "primary_filter_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))

if __name__ == "__main__": main()
