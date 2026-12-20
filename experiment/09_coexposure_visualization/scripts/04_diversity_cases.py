from pathlib import Path
import pandas as pd
HERE=Path(__file__).resolve().parents[1]; BASE=HERE.parent/"08_coexposure_analysis/outputs"; OUT=HERE/"outputs"
CASES=[("DIAZEPAM","OXYCODONE","known-risk control"),("FENTANYL","MDMA","mechanistically complementary"),("FENTANYL","COCAINE","mechanistically complementary"),("HEROIN","METHYLPHENIDATE","mechanistically complementary"),("MORPHINE","MDMA","mechanistically complementary")]
def main():
 d=pd.read_csv(BASE/"coexposure_primary_pairs.csv",dtype=str); rows=[]
 for a,b,group in CASES:
  q=d[((d.chemical_a_name==a)&(d.chemical_b_name==b))|((d.chemical_a_name==b)&(d.chemical_b_name==a))].copy()
  if q.empty: continue
  r=q.sort_values("total_shared_features",ascending=False).iloc[0].copy();r["case_group"]=group;rows.append(r)
 out=pd.DataFrame(rows);out.to_csv(OUT/"diversity_selected_cases.csv",index=False,encoding="utf-8-sig");print(out[["chemical_a_name","chemical_b_name","case_group","shared_evidence_types","total_shared_features"]].to_string(index=False))
if __name__=="__main__":main()
