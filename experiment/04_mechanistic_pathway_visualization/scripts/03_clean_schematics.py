"""Create restrained, non-overlapping textbook schematics."""
from pathlib import Path
import re
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, FancyArrowPatch, Rectangle

ROOT=Path(__file__).resolve().parents[3]; BOOK=ROOT/"통합데이터/Pathway.xlsx"
OUT=Path(__file__).resolve().parents[1]/"outputs"; FIG=Path(__file__).resolve().parents[1]/"figures/clean_textbook_schematic"; FIG.mkdir(parents=True,exist_ok=True)
PIDS={"hsa04728":"Dopaminergic synapse","hsa04726":"Serotonergic synapse","hsa04727":"GABAergic synapse","hsa04724":"Glutamatergic synapse"}
MESS={"C00076":"Ca2+","C00575":"cAMP","C00942":"cGMP","C00165":"DAG","C01245":"IP3","C00002":"ATP","C00035":"GTP"}
def short(s):
    s=str(s); s=re.sub(r"\s+"," ",s); return s.split(",")[0].strip()[:18]
def main():
    e=pd.read_excel(BOOK,sheet_name="T004_kgml_entries",dtype=str); r=pd.read_excel(BOOK,sheet_name="T009_kgml_relations",dtype=str)
    for pid,title in PIDS.items():
        ee=e[e.pathway_id==pid].copy(); rr=r[r.pathway_id==pid].copy(); ee["degree"]=ee.entry_id.map(pd.concat([rr.entry1,rr.entry2]).value_counts()).fillna(0); ee["node"]=ee.entry_id
        compounds=ee[ee.entry_type.eq("compound") & ee.entry_name.str.contains("C",na=False)].copy(); compounds["cid"]=compounds.entry_name.str.extract(r"(C\d+)")[0]; compounds=compounds[compounds.cid.isin(MESS)].drop_duplicates("cid").head(4)
        all_gene=ee[ee.entry_type.eq("gene")].copy(); all_gene["label"]=all_gene.graphics_name.map(short)
        receptors=all_gene[all_gene.label.str.contains(r"DRD|HTR|GABR|GRIA|GRIN|CHRM|SLC6|CACNA",case=False,regex=True,na=False)].sort_values("degree",ascending=False).drop_duplicates("label").head(4)
        genes=all_gene[~all_gene.entry_id.isin(receptors.entry_id)].sort_values("degree",ascending=False); genes=genes[genes.label.str.lower().ne("nan")].drop_duplicates("label").head(6)
        signals=all_gene[~all_gene.entry_id.isin(set(genes.entry_id)|set(receptors.entry_id))].sort_values("degree",ascending=False); signals=signals[signals.label.str.lower().ne("nan")].drop_duplicates("label").head(4)
        fig,ax=plt.subplots(figsize=(14,8)); ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis("off")
        ax.add_patch(Rectangle((.04,.73),.92,.17,facecolor="#fff5f5",edgecolor="#e53e3e",lw=1.4)); ax.text(.06,.86,"synaptic / extracellular space",color="#9b2c2c",fontsize=11)
        ax.plot([.04,.96],[.70,.70],color="#d53f8c",lw=4); ax.text(.06,.675,"cell membrane",color="#97266d",fontsize=10)
        ax.add_patch(Rectangle((.04,.06),.92,.60,facecolor="#f7fafc",edgecolor="#718096")); ax.text(.06,.62,"intracellular signaling",fontsize=11,color="#2d3748")
        layers=[(receptors,.82,"receptor/protein","#f6ad55"),(compounds,.57,"second messenger","#68d391"),(signals,.38,"kinase/signaling","#63b3ed"),(genes,.18,"terminal gene","#b794f4")]
        pos={}
        labels={}; styles={}
        for data,y,_,color in layers:
            n=len(data)
            for i,(_,row) in enumerate(data.iterrows()):
                x=(i+1)/(n+1); key=row.node; pos[key]=(x,y); labels[key]=MESS.get(row.get("cid"),row.get("label",short(row.get("graphics_name","")))); styles[key]=color
        # Draw edges first, so arrows never cover node labels.
        keep=set(pos)
        for _,z in rr.iterrows():
            a,b=z.entry1,z.entry2
            if a in keep and b in keep:
                rel=str(z.subtype_name).lower()
                arrow="-[" if "inhibit" in rel or "dephosph" in rel else "-|>"
                linestyle="--" if rel in {"compound","association"} else "-"
                ax.add_patch(FancyArrowPatch(pos[a],pos[b],arrowstyle=arrow,mutation_scale=14,lw=1.6,color="#4a5568",alpha=.65,linestyle=linestyle,connectionstyle="arc3,rad=.06",zorder=1))
        for key,(x,y) in pos.items():
            color=styles[key]; lab=labels[key]
            patch=Ellipse((x,y),.11,.06,facecolor=color,edgecolor="#2d3748",zorder=3) if color=="#68d391" else FancyBboxPatch((x-.055,y-.03),.11,.06,boxstyle="round,pad=.008",facecolor=color,edgecolor="#2d3748",zorder=3)
            ax.add_patch(patch); ax.text(x,y,lab,ha="center",va="center",fontsize=10,weight="medium",zorder=4)
        ax.text(.05,.95,title,fontsize=18,weight="bold")
        ax.text(.05,.925,"selected mechanistic nodes; source relations shown only when both endpoints are retained",fontsize=9,color="#4a5568")
        ax.add_patch(FancyBboxPatch((.70,.075),.24,.055,boxstyle="round,pad=.01",facecolor="#fff5f5",edgecolor="#c53030",lw=1.5));ax.text(.82,.102,"AOP / clinical outcome",ha="center",va="center",fontsize=10,color="#9b2c2c")
        ax.plot([],[],color="#4a5568",lw=1.8,label="activation / positive relation")
        ax.plot([],[],color="#4a5568",lw=1.8,ls=":",label="inhibition")
        ax.plot([],[],color="#4a5568",lw=1.6,ls="--",label="compound / association")
        ax.legend(loc="lower left",fontsize=8,frameon=True)
        fig.tight_layout();fig.savefig(FIG/f"{pid}_clean_schematic.png",dpi=240);plt.close(fig)
    print("written",FIG)
if __name__=="__main__":main()
