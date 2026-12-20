"""
04_figures.py
-------------
Report-ready figures for the identifier-unification step (matplotlib only).

Input  : outputs/01_identifier_records.csv, 02_resolution.csv,
         chemical_registry.csv, qa_cross_db_overlap.csv
Output : figures/fig01_identifier_availability.png
         figures/fig02_resolution_cascade.png
         figures/fig03_cross_db_overlap.png
         figures/fig04_identity_gain.png
         figures/fig05_chemical_space.png

Run:  python 04_figures.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "outputs"
FIG = HERE / "figures"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

DB_ORDER = ["INCB", "SIDER", "PubChem", "ChEMBL", "CTD"]
DB_COLORS = {"INCB": "#2b6cb0", "SIDER": "#2f855a", "PubChem": "#b7791f",
             "ChEMBL": "#805ad5", "CTD": "#c53030"}
BLUE = LinearSegmentedColormap.from_list("blue", ["#f7fbff", "#08306b"])


def fig01(rec: pd.DataFrame) -> None:
    fields = {"name": "trivial name", "cas_rn": "CAS RN", "inchikey": "InChIKey",
              "inchi": "InChI", "smiles": "SMILES", "cid": "PubChem CID",
              "chembl_id": "ChEMBL ID", "mesh_id": "MeSH ID",
              "stitch_flat_id": "STITCH ID"}
    mat = []
    for db in DB_ORDER:
        g = rec[rec.source_db == db]
        mat.append([g[f].notna().mean() for f in fields])
    mat = np.array(mat)

    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    im = ax.imshow(mat, cmap=BLUE, vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(fields)), list(fields.values()), rotation=35, ha="right")
    ax.set_yticks(range(len(DB_ORDER)),
                  [f"{db} (n={int((rec.source_db == db).sum()):,})" for db in DB_ORDER])
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            if mat[i, j] > 0:
                ax.text(j, i, f"{mat[i, j]*100:.0f}", ha="center", va="center",
                        color="white" if mat[i, j] > 0.55 else "#1a202c", fontsize=8)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-.5, len(fields), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(DB_ORDER), 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.2)
    ax.tick_params(which="minor", length=0)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.set_label("share of entities (%)", fontsize=8)
    cb.set_ticks([0, 0.5, 1])
    cb.set_ticklabels(["0", "50", "100"])
    ax.set_title("Identifier types carried by each source before unification", loc="left", pad=8)
    fig.savefig(FIG / "fig01_identifier_availability.png")
    plt.close(fig)


def fig02(res: pd.DataFrame) -> None:
    steps = ["structure_from_source:SMILES", "structure_from_source:InChI",
             "id_join:PubChem_CID", "id_join:ChEMBL", "inchikey_join:local_index",
             "inchikey_lookup", "cas_lookup", "name_lookup"]
    labels = ["SMILES in source", "InChI in source", "PubChem CID join", "ChEMBL ID join",
              "InChIKey join (cached)", "InChIKey lookup", "CAS lookup", "name lookup"]
    r = res[res.resolution_status == "resolved"]
    pairs = [(lab, int((r.resolution_method == s).sum())) for s, lab in zip(steps, labels)]
    pairs = [(lab, c) for lab, c in pairs if c > 0]
    n_unres = int((res.resolution_status != "resolved").sum())
    pairs = [("not resolved", n_unres)] + pairs[::-1]
    labels_, counts = [p[0] for p in pairs], [p[1] for p in pairs]
    colors = ["#e2e8f0"] + ["#4a5568"] * (len(pairs) - 1)

    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    y = np.arange(len(labels_))
    ax.barh(y, counts, color=colors, height=0.62)
    for yy, c in zip(y, counts):
        ax.text(c + max(counts) * 0.012, yy, f"{c:,}", va="center", fontsize=8)
    ax.set_yticks(y, labels_)
    ax.set_xlabel("source entities")
    ax.set_xlim(0, max(counts) * 1.14)
    ax.set_title(f"Resolution cascade — {len(r):,} of {len(res):,} entities ({len(r)/len(res)*100:.0f}%) "
                 "reached a structure", loc="left", pad=8)
    fig.savefig(FIG / "fig02_resolution_cascade.png")
    plt.close(fig)


def fig03(reg: pd.DataFrame, ov: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 2.7),
                             gridspec_kw={"width_ratios": [1.15, 1]})
    m = ov.values.astype(float)
    np.fill_diagonal(m, np.nan)
    ax = axes[0]
    im = ax.imshow(m, cmap=BLUE)
    ax.set_xticks(range(len(ov)), ov.columns, rotation=35, ha="right")
    ax.set_yticks(range(len(ov)), ov.index)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            if not np.isnan(m[i, j]):
                ax.text(j, i, f"{int(m[i, j])}", ha="center", va="center", fontsize=7,
                        color="white" if m[i, j] > np.nanmax(m) * 0.55 else "#1a202c")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-.5, len(ov), 1), minor=True)
    ax.set_yticks(np.arange(-.5, len(ov), 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.2)
    ax.tick_params(which="minor", length=0)
    ax.set_title("shared structures between databases", loc="left", fontsize=9)

    ax = axes[1]
    vc = reg.n_source_dbs.value_counts().sort_index()
    bars = ax.bar(vc.index.astype(str), vc.values,
                  color=["#cbd5e0", "#90cdf4", "#4299e1", "#2b6cb0", "#1a365d"][:len(vc)])
    for b, v in zip(bars, vc.values):
        ax.text(b.get_x() + b.get_width() / 2, v + max(vc) * 0.02, f"{v:,}", ha="center", fontsize=8)
    ax.set_xlabel("databases reporting the same structure")
    ax.set_title("structures per evidence count", loc="left", fontsize=9)
    ax.set_ylim(0, max(vc) * 1.15)
    fig.savefig(FIG / "fig03_cross_db_overlap.png")
    plt.close(fig)


def fig04(rec: pd.DataFrame, res: pd.DataFrame, reg: pd.DataFrame, metrics: dict) -> None:
    raws = [int((rec.source_db == d).sum()) for d in DB_ORDER]
    uniq = [int(res[(res.source_db == d) & (res.resolution_status == "resolved")].merge_skeleton.nunique())
            for d in DB_ORDER]

    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    x = np.arange(len(DB_ORDER))
    ax.bar(x - 0.19, raws, width=0.36, color="#cbd5e0", label="identifiers in source")
    ax.bar(x + 0.19, uniq, width=0.36, color="#2b6cb0", label="unique structures after mapping")
    for xi, (a, b) in enumerate(zip(raws, uniq)):
        ax.text(xi - 0.19, a + 60, f"{a:,}", ha="center", fontsize=7)
        ax.text(xi + 0.19, b + 60, f"{b:,}", ha="center", fontsize=7)
    ax.set_xticks(x, DB_ORDER)
    ax.set_ylabel("count")
    ax.set_ylim(0, max(raws) * 1.12)
    ax.legend(frameon=False, fontsize=8, loc="upper center",
              bbox_to_anchor=(0.5, -0.13), ncol=2)
    ax.set_title(
        f"From {metrics['source_entities']:,} source identifiers to "
        f"{metrics['unique_structures_skeleton']:,} structures "
        f"({metrics['unique_stereo_structures']:,} counting stereoisomers)",
        loc="left", pad=8)
    fig.savefig(FIG / "fig04_identity_gain.png")
    plt.close(fig)


def fig05(reg: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.0))
    for ax, col, label, bins in [
            (axes[0], "mw", "molecular weight (Da)", np.arange(0, 900, 25)),
            (axes[1], "clogp", "cLogP", np.arange(-6, 9, 0.5))]:
        allv = reg[col].dropna()
        allv = allv[(allv >= bins[0]) & (allv <= bins[-1])]
        ax.hist(allv, bins=bins, color="#cbd5e0", edgecolor="white",
                label=f"all structures (n={len(reg):,})")
        incb = reg[reg.in_incb == 1][col].dropna()
        incb = incb[(incb >= bins[0]) & (incb <= bins[-1])]
        if len(incb):
            ax.hist(incb, bins=bins, histtype="step", linewidth=1.6,
                    color="#2b6cb0", label=f"INCB narcotics/psychotropics (n={len(reg[reg.in_incb==1]):,})")
        ax.set_xlabel(label)
        ax.set_xlim(bins[0], bins[-1])
    axes[0].set_ylabel("structures")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=7.5, ncol=2,
               loc="lower center", bbox_to_anchor=(0.5, -0.12))
    fig.suptitle("Chemical space of the unified registry", x=0.01, ha="left", fontsize=10)
    fig.savefig(FIG / "fig05_chemical_space.png")
    plt.close(fig)


def main() -> None:
    rec = pd.read_csv(OUT / "01_identifier_records.csv", dtype=str)
    res = pd.read_csv(OUT / "02_resolution.csv", dtype=str, low_memory=False)
    reg = pd.read_csv(OUT / "chemical_registry.csv", low_memory=False)
    ov = pd.read_csv(OUT / "qa_cross_db_overlap.csv", index_col=0)
    import json
    metrics = json.loads((OUT / "qa_metrics.json").read_text(encoding="utf-8"))

    fig01(rec)
    fig02(res)
    fig03(reg, ov)
    fig04(rec, res, reg, metrics)
    fig05(reg)
    print("figures written to", FIG)


if __name__ == "__main__":
    main()
