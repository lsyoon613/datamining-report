from pathlib import Path
import pandas as pd

HERE=Path(__file__).resolve().parents[1]; BASE=HERE.parent/"08_coexposure_analysis/outputs"; OUT=HERE/"outputs"
CASES=[("DIAZEPAM","METHYLPHENIDATE"),("DIAZEPAM","OXYCODONE"),("FENTANYL","DIAZEPAM"),("MDMA","COCAINE"),("MORPHINE","OXYCODONE")]
def main():
    p=pd.read_csv(BASE/"coexposure_pair_evidence.csv",dtype=str)
    top=pd.read_csv(HERE/"outputs/top20_coexposure_candidates.csv",dtype=str)
    rows=[]
    for a,b in CASES:
        q=top[((top.chemical_a_name==a)&(top.chemical_b_name==b))|((top.chemical_a_name==b)&(top.chemical_b_name==a))]
        if q.empty: continue
        r=q.iloc[0].to_dict(); r["case_id"]=f"{a}__{b}"; rows.append(r)
    selected=pd.DataFrame(rows); selected.to_csv(OUT/"top5_case_studies.csv",index=False,encoding="utf-8-sig")
    evidence=[]
    for _,r in selected.iterrows():
        q=p[((p.chemical_a==r.chemical_a)&(p.chemical_b==r.chemical_b))|((p.chemical_a==r.chemical_b)&(p.chemical_b==r.chemical_a))].copy(); q["case_id"]=r.case_id; evidence.append(q)
    pd.concat(evidence,ignore_index=True).to_csv(OUT/"top5_case_evidence.csv",index=False,encoding="utf-8-sig")
    print("case studies",len(selected),"written to",OUT)
if __name__=="__main__": main()
