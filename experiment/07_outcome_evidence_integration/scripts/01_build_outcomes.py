from pathlib import Path
import json
import pandas as pd

ROOT=Path(__file__).resolve().parents[3]
BOOK=ROOT/"통합데이터"/"Chemical.xlsx"
CHEM=ROOT/"experiment/01_chemical_identifier_unification/outputs"
OUT=ROOT/"experiment/07_outcome_evidence_integration/outputs"; OUT.mkdir(parents=True,exist_ok=True)

PATTERNS={
 "suicidality": r"suicid|suicidal",
 "self_harm": r"self.?injur|self.?harm",
 "depression": r"depress",
 "anxiety_panic": r"anxiety|panic",
 "psychosis_hallucination": r"psychosis|psychotic|hallucinat",
 "mania": r"mania|hypomania",
 "aggression_impulsivity": r"aggress|impuls",
 "cns_depression": r"cns depression|depressed level of consciousness",
}

def main():
    x=pd.read_csv(CHEM/"identifier_xwalk.csv",dtype=str)
    x=x[x.namespace=="STITCH_flat_ID"][["identifier","registry_id","smiles","inchikey","preferred_name"]].drop_duplicates("identifier")
    d=pd.read_excel(BOOK,sheet_name="T002_sider_adverse_effect",dtype=str)
    d=d.merge(x,left_on="stitch_flat_id",right_on="identifier",how="left")
    d["side_effect_name"]=d.side_effect_name.fillna("")
    rows=[]
    for cat,pat in PATTERNS.items():
        q=d[d.side_effect_name.str.contains(pat,case=False,regex=True,na=False)].copy()
        q["outcome_category"]=cat
        q["evidence_layer"]="clinical_report"
        q["causal_status"]="reported_adverse_effect_not_causal_proof"
        rows.append(q)
    out=pd.concat(rows,ignore_index=True).drop_duplicates()
    cols=["registry_id","smiles","inchikey","preferred_name","stitch_flat_id","chemical_name","side_effect_name","outcome_category","meddra_umls_id","evidence_layer","causal_status","species","source_url","retrieved_utc"]
    out[[c for c in cols if c in out]].to_csv(OUT/"clinical_adverse_event_edges.csv",index=False,encoding="utf-8-sig")
    # AOP remains a distinct direct-evidence layer; do not infer chemical links.
    aop=ROOT/"Pathway/data/supplement_20261118/aop_outcome_catalogue.csv"
    a=pd.read_csv(aop,dtype=str)
    a["evidence_layer"]="AOP_direct_catalogue"
    a["causal_status"]="AOP_event_catalogue_not_chemical_trigger_proof"
    a.to_csv(OUT/"aop_outcome_evidence.csv",index=False,encoding="utf-8-sig")
    metrics={"sider_matching_rows":len(out),"sider_raw_outcome_terms":int(out.side_effect_name.nunique()),"mapped_registry_compounds":int(out.registry_id.dropna().nunique()),"outcome_categories":int(out.outcome_category.nunique()),"aop_unique_events":int(a.ao_event_id.nunique()),"aop_unique_aops":int(a.aop_id.nunique())}
    metrics["category_counts"]=out.outcome_category.value_counts().to_dict()
    (OUT/"outcome_metrics.json").write_text(json.dumps(metrics,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(metrics,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
