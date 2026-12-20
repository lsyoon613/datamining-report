from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/"experiment/08_coexposure_analysis/outputs"
OUT=Path(__file__).resolve().parents[1]/"outputs"; FIG=Path(__file__).resolve().parents[1]/"figures"
OUT.mkdir(parents=True,exist_ok=True); FIG.mkdir(parents=True,exist_ok=True)

def main():
    d=pd.read_csv(BASE/"coexposure_primary_pairs.csv",dtype=str)
    d["n_evidence_types"]=pd.to_numeric(d.n_evidence_types,errors="coerce")
    d["total_shared_features"]=pd.to_numeric(d.total_shared_features,errors="coerce")
    # Transparent ranking rule: more independent evidence layers first, then
    # number of shared features. This is prioritization, not a toxicity score.
    d["priority_rule"]="evidence_layers_desc_then_shared_features_desc"
    d=d.sort_values(["n_evidence_types","total_shared_features","chemical_a_name","chemical_b_name"],ascending=[False,False,True,True]).reset_index(drop=True)
    top=d.head(20).copy(); top["rank"]=range(1,len(top)+1)
    top.to_csv(OUT/"top20_coexposure_candidates.csv",index=False,encoding="utf-8-sig")
    types=["shared_protein","shared_gene","shared_pathway","shared_clinical_outcome"]
    mat=pd.DataFrame({t:top.shared_evidence_types.fillna("").str.contains(t).astype(int) for t in types},index=top.index)
    labels=top.apply(lambda r:f"{r.chemical_a_name or r.chemical_a} + {r.chemical_b_name or r.chemical_b}",axis=1)
    mat.index=labels
    fig,ax=plt.subplots(figsize=(9,8)); ax.imshow(mat.values,aspect="auto",cmap="Blues",vmin=0,vmax=1); ax.set_xticks(range(len(types)),types,rotation=30,ha="right"); ax.set_yticks(range(len(mat)),mat.index,fontsize=7); ax.set_xlabel("evidence layer shared"); ax.set_ylabel(""); ax.set_title("Top co-exposure candidates: shared evidence layers"); fig.tight_layout(); fig.savefig(FIG/"fig01_top20_evidence_heatmap.png",dpi=240); plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,6)); plot=top.iloc[::-1]; labels=plot.apply(lambda r:f"{r.chemical_a_name or r.chemical_a} + {r.chemical_b_name or r.chemical_b}",axis=1); ax.barh(labels,plot.total_shared_features,color="#805ad5"); ax.set_xlabel("shared features (within reported evidence layers)"); ax.set_title("Top co-exposure candidates"); fig.tight_layout(); fig.savefig(FIG/"fig02_top20_shared_features.png",dpi=240); plt.close(fig)
    print("top candidates",len(top),"written to",OUT)
if __name__=="__main__": main()
