from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE=Path(__file__).resolve().parents[1]; OUT=HERE/"outputs"; FIG=HERE/"figures/case_studies"; FIG.mkdir(parents=True,exist_ok=True)
PATHWAY_NAMES={"hsa00480":"Glutathione metabolism","hsa04010":"MAPK signaling","hsa04020":"Calcium signaling","hsa04064":"NF-kappa B signaling","hsa04137":"Mitophagy","hsa04140":"Autophagy","hsa04668":"TNF signaling","hsa04720":"Long-term potentiation","hsa04721":"Synaptic vesicle cycle","hsa04723":"Retrograde endocannabinoid signaling","hsa04724":"Glutamatergic synapse","hsa04725":"Cholinergic synapse","hsa04726":"Serotonergic synapse","hsa04727":"GABAergic synapse","hsa04728":"Dopaminergic synapse"}

def box(ax,x,y,w,h,text,color,fontsize=11):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle="round,pad=.012",facecolor=color,edgecolor="#2d3748",lw=1.2,zorder=2))
    ax.text(x,y,text,ha="center",va="center",fontsize=fontsize,wrap=True,zorder=3)

def main():
    diversity=OUT/"diversity_selected_cases.csv"
    cases=pd.read_csv(diversity if diversity.exists() else OUT/"top5_case_studies.csv",dtype=str)
    if "case_id" not in cases:
        cases["case_id"]=cases.chemical_a_name+"__"+cases.chemical_b_name
    ev=pd.read_csv(HERE.parent/"08_coexposure_analysis/outputs/coexposure_pair_evidence.csv",dtype=str)
    for _,c in cases.iterrows():
        cid=c.case_id; q=ev[((ev.chemical_a==c.chemical_a)&(ev.chemical_b==c.chemical_b))|((ev.chemical_a==c.chemical_b)&(ev.chemical_b==c.chemical_a))]
        fig,ax=plt.subplots(figsize=(16,10));ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis("off")
        ax.text(.05,.95,f"{c.chemical_a_name} + {c.chemical_b_name}",fontsize=20,weight="bold")
        ax.text(.05,.915,"Evidence convergence schematic — not proof of synergy or causality",fontsize=12,color="#4a5568")
        box(ax,.18,.76,.24,.10,c.chemical_a_name,"#f6ad55",16);box(ax,.18,.58,.24,.10,c.chemical_b_name,"#f6ad55",16)
        ax.text(.18,.67,"co-exposure candidates",ha="center",fontsize=11,color="#9c4221")
        layers=[("shared_protein",.79,"shared Protein","#63b3ed"),("shared_gene",.62,"shared Gene","#b794f4"),("shared_pathway",.45,"shared Pathway","#68d391")]
        for et,y,label,color in layers:
            z=q[q.evidence_type==et]
            if z.empty: continue
            vals=[]
            for s in z.shared_features.dropna(): vals.extend(str(s).split(";"))
            vals=list(dict.fromkeys([v for v in vals if v and v!="nan"]))[:6]
            if et=="shared_pathway": vals=[PATHWAY_NAMES.get(v,v) for v in vals]
            text=label+"\n"+"\n".join(vals) if vals else label
            box(ax,.70,y,.46,.14,text,color,13)
            ax.add_patch(FancyArrowPatch((.30,.76),(.48,y+.03),arrowstyle="-|>",mutation_scale=12,lw=1.5,color="#718096"))
            ax.add_patch(FancyArrowPatch((.30,.58),(.48,y-.03),arrowstyle="-|>",mutation_scale=12,lw=1.5,color="#718096"))
        clinical=q[q.evidence_type=="shared_clinical_outcome"]
        outcomes=[]
        for s in clinical.shared_features.dropna(): outcomes.extend(str(s).split(";"))
        outcomes=list(dict.fromkeys([x for x in outcomes if x and x!="nan"]))
        outcome_text="Shared clinical outcomes:\n"+"\n".join(outcomes[:5]) if outcomes else "No direct clinical outcome overlap\nin current extract\n(mechanistic hypothesis only)"
        box(ax,.70,.20,.46,.16,outcome_text,"#fc8181" if outcomes else "#e2e8f0",13)
        pathway_names=[PATHWAY_NAMES.get(v,v) for v in list(dict.fromkeys([x for s in q[q.evidence_type=="shared_pathway"].shared_features.dropna() for x in str(s).split(";")]))]
        rationale=("Why selected: different chemical contexts converge on " + ", ".join(pathway_names[:3]) + ".") if pathway_names else "Why selected: shared molecular evidence was detected, but pathway annotation was not available in this extract."
        ax.text(.05,.08,rationale,fontsize=11,color="#2d3748",wrap=True)
        ax.text(.05,.035,"Interpretation: shared target/pathway evidence supports a testable hypothesis; it does not establish an adverse outcome or synergy.",fontsize=10,color="#4a5568")
        fig.tight_layout();fig.savefig(FIG/f"{cid}_evidence_schematic.png",dpi=240);plt.close(fig)
    print("case figures written to",FIG)
if __name__=="__main__": main()
