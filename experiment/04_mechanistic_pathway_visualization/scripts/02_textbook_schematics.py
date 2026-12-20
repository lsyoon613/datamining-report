"""Create compact, textbook-style pathway schematics from KEGG KGML tables."""
from pathlib import Path
import re
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, FancyArrowPatch, Rectangle

ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "통합데이터" / "Pathway.xlsx"
OUT = Path(__file__).resolve().parents[1] / "outputs"
FIG = Path(__file__).resolve().parents[1] / "figures" / "textbook_schematic"
FIG.mkdir(parents=True, exist_ok=True)
FILTER = OUT / "gene_filter_decisions.csv"

PATHWAYS = {
    "hsa04728": "Dopaminergic synapse",
    "hsa04726": "Serotonergic synapse",
    "hsa04727": "GABAergic synapse",
    "hsa04724": "Glutamatergic synapse",
}

def label(row):
    x = row.get("graphics_name") or row.get("entry_name") or row.get("compound_name") or row.get("entry_id")
    return re.sub(r"\s+", " ", str(x)).strip()[:30]

def kind(row):
    text = (str(row.get("entry_name", "")) + " " + str(row.get("graphics_name", ""))).upper()
    if row.get("entry_type") == "compound": return "messenger"
    if re.search(r"RECEPTOR|R[0-9A-Z]+$|DRD|HTR|GABR|GRIA|GRIN|CHRM", text): return "receptor"
    if re.search(r"KINASE|AKT|PKA|PKC|CAMK|MAPK|CREB|GSK|ADENYLYL|PLC", text): return "signal"
    return "gene"

def main():
    ent = pd.read_excel(BOOK, sheet_name="T004_kgml_entries", dtype=str)
    rel = pd.read_excel(BOOK, sheet_name="T009_kgml_relations", dtype=str)
    filt = pd.read_csv(FILTER, dtype=str) if FILTER.exists() else pd.DataFrame()
    allowed = set(filt.loc[filt.include_primary.astype(str).str.lower().eq("true"), "ncbi_gene_id"]) if not filt.empty else set()
    all_rows = []
    for pid, title in PATHWAYS.items():
        e = ent[ent.pathway_id == pid].copy()
        r = rel[rel.pathway_id == pid].copy()
        # Keep only selected genes; non-gene signaling nodes and compounds are
        # retained so the mechanism remains interpretable.
        if allowed:
            is_gene = e.entry_type.eq("gene")
            e = e[~is_gene | e.entry_name.astype(str).str.findall(r"hsa:(\d+)").map(lambda xs: bool(set(xs) & allowed))].copy()
        e["node"] = e.entry_id.map(lambda x: f"{pid}:{x}")
        e["label"] = e.apply(label, axis=1); e["kind"] = e.apply(kind, axis=1)
        degree = pd.concat([r.entry1, r.entry2]).value_counts()
        e["degree"] = e.entry_id.map(degree).fillna(0)
        # Keep a legible representative subgraph while retaining source tables.
        keep = set(e.sort_values("degree", ascending=False).head(24).node)
        e = e[e.node.isin(keep)].copy()
        r = r[r.entry1.isin({x.split(":")[-1] for x in keep}) & r.entry2.isin({x.split(":")[-1] for x in keep})].copy()
        positions = {}
        layers = {"receptor": 0.80, "messenger": 0.62, "signal": 0.43, "gene": 0.24}
        for k, y in layers.items():
            part = e[e.kind == k].sort_values("degree", ascending=False)
            for i, (_, row) in enumerate(part.iterrows()):
                positions[row.node] = ((i + 1) / (len(part) + 1), y)
        fig, ax = plt.subplots(figsize=(14, 8), facecolor="white")
        ax.add_patch(Rectangle((0.03, .70), .94, .16, facecolor="#fff5f5", edgecolor="#e53e3e", lw=1.2))
        ax.text(.05, .84, "extracellular / synaptic space", fontsize=10, color="#9b2c2c")
        ax.plot([.03, .97], [.68, .68], color="#d53f8c", lw=3)
        ax.text(.05, .665, "cell membrane", fontsize=9, color="#97266d")
        ax.add_patch(Rectangle((.03, .04), .94, .59, facecolor="#f7fafc", edgecolor="#718096", lw=1.0))
        ax.text(.05, .605, "intracellular signaling", fontsize=10, color="#2d3748")
        # edges first
        for _, row in r.iterrows():
            a, b = f"{pid}:{row.entry1}", f"{pid}:{row.entry2}"
            if a not in positions or b not in positions: continue
            style = "-|>" if str(row.subtype_name).lower() in {"activation", "phosphorylation"} else "-[" if str(row.subtype_name).lower() in {"inhibition", "dephosphorylation"} else "-|>"
            ax.add_patch(FancyArrowPatch(positions[a], positions[b], arrowstyle=style, mutation_scale=12, lw=1.1, color="#718096", alpha=.75, connectionstyle="arc3,rad=0.04"))
        colors = {"receptor": "#f6ad55", "messenger": "#68d391", "signal": "#63b3ed", "gene": "#b794f4"}
        shapes = {"receptor": "round", "messenger": "ellipse", "signal": "round", "gene": "round"}
        for _, row in e.iterrows():
            if row.node not in positions: continue
            x, y = positions[row.node]; c = colors[row.kind]
            if row.kind == "messenger":
                patch = Ellipse((x, y), .105, .055, facecolor=c, edgecolor="#2f855a", lw=1)
            else:
                patch = FancyBboxPatch((x-.055, y-.027), .11, .054, boxstyle="round,pad=0.008", facecolor=c, edgecolor="#2d3748", lw=.8)
            ax.add_patch(patch); ax.text(x, y, row.label, ha="center", va="center", fontsize=6.5)
        ax.text(.82, .12, "terminal gene / functional response", fontsize=9, color="#553c9a")
        ax.text(.05, .92, title, fontsize=17, weight="bold")
        ax.text(.05, .885, "KEGG relations rendered as a directional schematic; not a claim of causal activation", fontsize=9, color="#4a5568")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
        fig.tight_layout(); fig.savefig(FIG / f"{pid}_textbook_schematic.png", dpi=240); plt.close(fig)
    print("schematics written to", FIG)

if __name__ == "__main__": main()
