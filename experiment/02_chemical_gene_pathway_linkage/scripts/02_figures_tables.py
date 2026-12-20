from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "outputs"
FIG = HERE / "figures"
FIG.mkdir(exist_ok=True)


def main():
    e = pd.read_csv(OUT / "chemical_gene_edges.csv", dtype=str)
    d = pd.read_csv(OUT / "chemical_disease_gene_hits.csv", dtype=str)
    p = pd.read_csv(OUT / "chemical_pathway_gene_hits.csv", dtype=str)

    compound = (e.groupby(["inchikey_skeleton", "preferred_name"], dropna=False)
                .agg(chemical_genes=("gene_id", "nunique"), source_edges=("gene_id", "size"))
                .reset_index().sort_values("chemical_genes", ascending=False))
    disease = (d.groupby("disease_name", dropna=False).agg(
        compounds=("inchikey_skeleton", "nunique"), genes=("gene_id", "nunique"), edges=("gene_id", "size"))
               .reset_index().sort_values(["genes", "disease_name"], ascending=[False, True]))
    pathway = (p.groupby(["source_pathway_id", "source_pathway_name"], dropna=False).agg(
        compounds=("inchikey_skeleton", "nunique"), genes=("gene_id", "nunique"), edges=("gene_id", "size"))
               .reset_index().sort_values(["compounds", "genes"], ascending=False))
    compound.to_csv(OUT / "table_compound_gene_burden.csv", index=False, encoding="utf-8-sig")
    disease.to_csv(OUT / "table_disease_overlap.csv", index=False, encoding="utf-8-sig")
    pathway.to_csv(OUT / "table_pathway_overlap.csv", index=False, encoding="utf-8-sig")

    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    c = compound.head(12).sort_values("chemical_genes")
    axes[0].barh(c.preferred_name.fillna(c.inchikey_skeleton), c.chemical_genes, color="#2b6cb0")
    axes[0].set_title("Chemical-associated genes")
    axes[0].set_xlabel("unique NCBI Gene IDs")
    axes[0].tick_params(axis="y", labelsize=8)
    dd = disease.sort_values("genes")
    axes[1].barh(dd.disease_name, dd.genes, color="#805ad5")
    axes[1].set_title("Chemical-gene edges overlapping disease genes")
    axes[1].set_xlabel("unique overlapping genes")
    axes[1].tick_params(axis="y", labelsize=8)
    fig.suptitle("Unified chemical registry projected onto gene evidence", fontsize=14)
    fig.savefig(FIG / "fig01_chemical_gene_disease_overlap.png", dpi=220)
    plt.close(fig)
    print("wrote", OUT, FIG)


if __name__ == "__main__":
    main()
