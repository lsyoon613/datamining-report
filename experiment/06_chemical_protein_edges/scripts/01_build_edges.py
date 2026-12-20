"""Build typed chemical--protein edges from ChEMBL mechanisms and CTD genes."""
from __future__ import annotations
import json, time
from pathlib import Path
import pandas as pd
import requests

ROOT=Path(__file__).resolve().parents[3]
BOOK=ROOT/"통합데이터"/"Chemical.xlsx"
OUT=ROOT/"experiment/06_chemical_protein_edges/outputs"; OUT.mkdir(parents=True,exist_ok=True)
CHEM=ROOT/"experiment/01_chemical_identifier_unification/outputs"
PROT=ROOT/"experiment/03_gene_protein_standardization/outputs"
CACHE=OUT/"target_cache"; CACHE.mkdir(exist_ok=True)

def main():
    mech=pd.read_excel(BOOK,sheet_name="T011_chembl_target_mechan",dtype=str)
    xw=pd.read_csv(CHEM/"identifier_xwalk.csv",dtype=str)
    chem=xw[xw.namespace=="ChEMBL_ID"][["identifier","registry_id","smiles","inchikey"]].drop_duplicates("identifier")
    mech=mech.merge(chem,left_on="chemical_id",right_on="identifier",how="left")
    targets=sorted(mech.target_chembl_id.dropna().unique())
    s=requests.Session(); s.headers["User-Agent"]="neuro-mix-tox-coursework/1.0"; rows=[]
    for i,t in enumerate(targets):
        cache=CACHE/(t+".json")
        if cache.exists(): data=json.loads(cache.read_text(encoding="utf-8"))
        else:
            r=s.get(f"https://www.ebi.ac.uk/chembl/api/data/target/{t}.json",timeout=90); r.raise_for_status(); data=r.json(); cache.write_text(json.dumps(data),encoding="utf-8"); time.sleep(.12)
        comps=data.get("target_components") or []
        for c in comps:
            acc=c.get("accession") or c.get("component_id")
            if acc: rows.append({"target_chembl_id":t,"uniprot_accession":acc,"component_type":c.get("component_type")})
        print(f"{i+1}/{len(targets)}",flush=True)
    tmap=pd.DataFrame(rows).drop_duplicates()
    edges=mech.merge(tmap,on="target_chembl_id",how="left")
    edges["evidence_layer"]="direct_chemical_target_mechanism"
    edges["mapping_status"]=edges.registry_id.notna().map({True:"chemical_registry_match",False:"chemical_registry_unmatched"})
    cols=["registry_id","smiles","inchikey","chemical_id","target_chembl_id","uniprot_accession","mechanism_of_action","action_type","relation_type","evidence_layer","mapping_status","source_url","retrieved_utc"]
    edges[[c for c in cols if c in edges]].drop_duplicates().to_csv(OUT/"chembl_chemical_protein_edges.csv",index=False,encoding="utf-8-sig")

    # CTD chemical-gene edges become protein edges only through an official
    # NCBI Gene ↔ UniProt cross-reference.
    cg=pd.read_csv(ROOT/"data/02_linkage/ctd_chemical_gene.csv",dtype=str)
    gp=pd.read_csv(PROT/"gene_protein_crosswalk.csv",dtype=str)
    gp["ncbi_gene_id"] = gp.ncbi_gene_id.astype(str).str.replace(r";.*$", "", regex=True).str.strip()
    ctd=cg.merge(xw[xw.namespace=="MeSH_ID"][["identifier","registry_id","smiles","inchikey"]].drop_duplicates("identifier"),left_on="chemical_id",right_on="identifier",how="left")
    ctd=ctd.merge(gp[["uniprot_accession","ncbi_gene_id","mapping_status"]],left_on="gene_id",right_on="ncbi_gene_id",how="inner")
    ctd["evidence_layer"]="curated_CTD_chemical_gene_to_official_protein"
    ctd[["registry_id","smiles","inchikey","chemical_id","uniprot_accession","gene_id","gene_symbol","evidence_layer","mapping_status","pubmed_ids"]].drop_duplicates().to_csv(OUT/"ctd_chemical_protein_edges.csv",index=False,encoding="utf-8-sig")
    metrics={"chembl_mechanism_rows":len(mech),"chembl_target_ids":len(targets),"chembl_protein_edges":int(len(edges)),"chembl_mapped_chemicals":int(edges.registry_id.notna().sum()),"ctd_protein_edges":int(len(ctd)),"ctd_mapped_chemicals":int(ctd.registry_id.nunique()),"ctd_uniprot_proteins":int(ctd.uniprot_accession.nunique())}
    (OUT/"chemical_protein_metrics.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8"); print(json.dumps(metrics,indent=2))
if __name__=="__main__": main()
