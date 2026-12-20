from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parents[1]; OUT=HERE/"outputs"; FIG=HERE/"figures"
def main():
 d=pd.read_csv(OUT/"top20_coexposure_candidates.csv",dtype=str).head(12).copy()
 types=["shared_protein","shared_gene","shared_pathway","shared_clinical_outcome"]
 m=pd.DataFrame({t:d.shared_evidence_types.fillna("").str.contains(t).astype(int) for t in types})
 m["shared_features"]=pd.to_numeric(d.total_shared_features)
 labels=d.apply(lambda r:f"{r.chemical_a_name} + {r.chemical_b_name}",axis=1)
 fig,ax=plt.subplots(figsize=(12,7)); im=ax.imshow(m[types].values,cmap="Blues",vmin=0,vmax=1,aspect="auto")
 ax.set_xticks(range(len(types)),["Protein","Gene","Pathway","Clinical outcome"]);ax.set_yticks(range(len(labels)),labels,fontsize=9)
 for i in range(len(d)):
  ax.text(len(types)-.5,i,str(m.iloc[i].shared_features),ha="right",va="center",color="white" if m.iloc[i].shared_features>0 else "black",fontsize=9)
 ax.text(3.85,-1.2,"shared feature count",ha="center",fontsize=9);ax.set_xlim(-.5,4.4);ax.set_title("Co-exposure candidates: evidence layers and shared-feature count",fontsize=14);ax.set_xlabel("Blue = evidence layer present; number at right = total shared features")
 fig.tight_layout();fig.savefig(FIG/"fig03_coexposure_feature_matrix.png",dpi=240);plt.close(fig)
if __name__=="__main__":main()
