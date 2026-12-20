"""Export KEGG mechanistic pathway graphs and report-ready visualizations."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import networkx as nx

ROOT = Path(__file__).resolve().parents[3]
BOOK = ROOT / "통합데이터" / "Pathway.xlsx"
OUT = Path(__file__).resolve().parents[1] / "outputs"
FIG = Path(__file__).resolve().parents[1] / "figures"
OUT.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True)

SELECTED = {
    "hsa04720": "Long-term potentiation",
    "hsa04721": "Synaptic vesicle cycle",
    "hsa04724": "Glutamatergic synapse",
    "hsa04725": "Cholinergic synapse",
    "hsa04726": "Serotonergic synapse",
    "hsa04727": "GABAergic synapse",
    "hsa04728": "Dopaminergic synapse",
    "hsa04020": "Calcium signaling pathway",
}

def main():
    entries = pd.read_excel(BOOK, sheet_name="T004_kgml_entries", dtype=str)
    rel = pd.read_excel(BOOK, sheet_name="T009_kgml_relations", dtype=str)
    genes = pd.read_excel(BOOK, sheet_name="T002_gene_membership", dtype=str)
    entries = entries[entries.pathway_id.isin(SELECTED)].copy()
    rel = rel[rel.pathway_id.isin(SELECTED)].copy()
    genes = genes[genes.source_pathway_id.isin(SELECTED)].copy()

    entries["node_id"] = entries.pathway_id + ":" + entries.entry_id
    node_cols = ["pathway_id", "node_id", "entry_id", "entry_type", "entry_name", "graphics_name", "compound_name", "compound_id", "text", "link"]
    entries[node_cols].to_csv(OUT / "mechanistic_nodes.csv", index=False, encoding="utf-8-sig")

    rel["source_node"] = rel.pathway_id + ":" + rel.entry1
    rel["target_node"] = rel.pathway_id + ":" + rel.entry2
    rel["pathway_name"] = rel.pathway_id.map(SELECTED)
    rel[["pathway_id", "pathway_name", "source_node", "target_node", "relation_type", "subtype_name", "subtype_value"]].to_csv(OUT / "mechanistic_edges.csv", index=False, encoding="utf-8-sig")

    genes["pathway_name"] = genes.source_pathway_id.map(SELECTED)
    genes[["source_pathway_id", "pathway_name", "kegg_gene_id", "kegg_gene_name", "ko_annotation", "ec_number"]].to_csv(OUT / "terminal_gene_roles.csv", index=False, encoding="utf-8-sig")

    # Compact textbook-style figures: show the most connected nodes per pathway.
    for pid, title in SELECTED.items():
        ee = entries[entries.pathway_id == pid]
        rr = rel[rel.pathway_id == pid]
        if ee.empty: continue
        G = nx.DiGraph()
        for _, r in ee.iterrows():
            label = r.graphics_name or r.entry_name or r.compound_name or r.entry_id
            G.add_node(r.node_id, label=str(label)[:28], kind=r.entry_type)
        for _, r in rr.iterrows():
            if r.source_node in G and r.target_node in G:
                G.add_edge(r.source_node, r.target_node, relation=r.subtype_name or r.relation_type)
        if len(G) > 45:
            keep = {node for node, _degree in sorted(G.degree, key=lambda x: x[1], reverse=True)[:45]}
            G = G.subgraph(keep).copy()
        pos = nx.spring_layout(G, seed=42, k=1.4 / max(len(G) ** .5, 1))
        fig, ax = plt.subplots(figsize=(10, 7))
        colors = ["#4299e1" if G.nodes[n].get("kind") == "gene" else "#68d391" if G.nodes[n].get("kind") == "compound" else "#f6ad55" for n in G]
        nx.draw_networkx_nodes(G, pos, node_color=colors, node_size=420, ax=ax)
        nx.draw_networkx_edges(G, pos, arrows=True, arrowsize=8, alpha=.45, ax=ax)
        nx.draw_networkx_labels(G, pos, labels={n: G.nodes[n]["label"] for n in G}, font_size=6, ax=ax)
        ax.set_title(f"{title} · KEGG mechanistic relation graph")
        ax.axis("off")
        fig.tight_layout(); fig.savefig(FIG / f"{pid}_mechanistic_graph.png", dpi=220); plt.close(fig)
    print(f"pathways={len(SELECTED)} nodes={len(entries)} edges={len(rel)} terminal_gene_rows={len(genes)}")

if __name__ == "__main__": main()
