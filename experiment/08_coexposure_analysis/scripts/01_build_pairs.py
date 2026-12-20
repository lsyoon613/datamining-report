from __future__ import annotations
from itertools import combinations
from pathlib import Path
import json
import pandas as pd

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/"experiment"
OUT=BASE/"08_coexposure_analysis/outputs"; OUT.mkdir(parents=True,exist_ok=True)

def add_index(index, key, value):
    if pd.isna(key) or not str(key): return
    index.setdefault(str(key),set()).add(str(value))

def pair_rows(index, field):
    out=[]
    for shared, chemicals in index.items():
        for a,b in combinations(sorted(chemicals),2): out.append((a,b,field,shared))
    return out

def main():
    # Official chemical analysis identity is canonical SMILES; registry_id is
    # retained only as a provenance label.
    names={}; protein={}; gene={}; pathway={}; outcome={}
    def register(df):
        for _,r in df.iterrows():
            k=r.get("smiles")
            if pd.notna(k): names[str(k)]=r.get("preferred_name","")
    cp=BASE/"06_chemical_protein_edges/outputs"
    for f in ["chembl_chemical_protein_edges.csv","ctd_chemical_protein_edges.csv"]:
        d=pd.read_csv(cp/f,dtype=str); register(d)
        for _,r in d.iterrows(): add_index(protein,r.get("uniprot_accession"),r.get("smiles"))
    cg=pd.read_csv(BASE/"02_chemical_gene_pathway_linkage/outputs/chemical_gene_edges.csv",dtype=str); register(cg)
    for _,r in cg.iterrows(): add_index(gene,r.get("gene_id"),r.get("smiles"))
    pg=pd.read_csv(ROOT/"data/02_linkage/pathway_gene_membership.csv",dtype=str)
    cg2=cg[["smiles","gene_id"]].dropna().drop_duplicates().merge(pg[["kegg_gene_id","source_pathway_id"]].drop_duplicates(),left_on="gene_id",right_on="kegg_gene_id",how="inner")
    for _,r in cg2.iterrows(): add_index(pathway,r.source_pathway_id,r.smiles)
    ce=pd.read_csv(BASE/"07_outcome_evidence_integration/outputs/clinical_adverse_event_edges.csv",dtype=str)
    register(ce)
    for _,r in ce.iterrows(): add_index(outcome,r.get("outcome_category"),r.get("smiles"))

    pairs=[]
    for idx,field in [(protein,"shared_protein"),(gene,"shared_gene"),(pathway,"shared_pathway"),(outcome,"shared_clinical_outcome")]: pairs.extend(pair_rows(idx,field))
    p=pd.DataFrame(pairs,columns=["chemical_a","chemical_b","evidence_type","shared_id"]).drop_duplicates()
    if p.empty:
        p["shared_count"]=[]
    else:
        p=(p.groupby(["chemical_a","chemical_b","evidence_type"],as_index=False)
             .agg(shared_features=("shared_id",lambda s:";".join(sorted(set(s)))), shared_count=("shared_id","nunique")))
    if not p.empty:
        summary=(p.groupby(["chemical_a","chemical_b"],as_index=False)
                 .agg(shared_evidence_types=("evidence_type",lambda s:";".join(sorted(set(s)))),
                      n_evidence_types=("evidence_type","nunique"),
                      total_shared_features=("shared_count","sum")))
        summary["chemical_a_name"]=summary.chemical_a.map(names)
        summary["chemical_b_name"]=summary.chemical_b.map(names)
        summary["hypothesis_class"]=summary.n_evidence_types.map(lambda n:"multi-layer convergence" if n>=3 else "shared-mechanism candidate")
        summary.sort_values(["n_evidence_types","total_shared_features"],ascending=False).to_csv(OUT/"coexposure_candidate_pairs.csv",index=False,encoding="utf-8-sig")
        mech_types={"shared_protein","shared_gene","shared_pathway"}
        primary_pairs=summary[summary.shared_evidence_types.map(lambda x: bool(mech_types & set(str(x).split(";"))))].copy()
        primary_pairs.to_csv(OUT/"coexposure_primary_pairs.csv",index=False,encoding="utf-8-sig")
        clinical_only=summary[summary.shared_evidence_types.map(lambda x: set(str(x).split(";")) == {"shared_clinical_outcome"})].copy()
        clinical_only.to_csv(OUT/"coexposure_clinical_only_pairs.csv",index=False,encoding="utf-8-sig")
        p.to_csv(OUT/"coexposure_pair_evidence.csv",index=False,encoding="utf-8-sig")
    metrics={"chemicals_in_any_edge":len(names),"candidate_pairs":int(len(p[["chemical_a","chemical_b"]].drop_duplicates())) if not p.empty else 0,"primary_mechanistic_pairs":int(len(primary_pairs)) if not p.empty else 0,"clinical_only_pairs":int(len(clinical_only)) if not p.empty else 0,"evidence_rows":int(len(p)),"pairs_by_evidence_type":p.evidence_type.value_counts().to_dict() if not p.empty else {}}
    (OUT/"coexposure_metrics.json").write_text(json.dumps(metrics,indent=2,ensure_ascii=False),encoding="utf-8");print(json.dumps(metrics,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
