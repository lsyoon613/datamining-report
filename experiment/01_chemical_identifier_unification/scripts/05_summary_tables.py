"""
05_summary_tables.py
--------------------
Compact tables + an auto-written English summary that the report step can cite.

Outputs (outputs/tables/):
  table1_source_coverage.csv     per database: identifiers, resolution, structures
  table2_resolution_methods.csv  how structures were obtained
  table3_cross_db_overlap.csv    pairwise shared structures
  table4_unification_examples.csv  the same drug seen through 5 databases
  table5_showcase_identifiers.csv  identifiers of 12 well-known psychoactives
  table6_evidence_mix.csv        how many registry rows rest on which evidence level
  RESULTS_SUMMARY.md             key numbers in prose (regenerated, never hand-edited)

Run:  python 05_summary_tables.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "outputs"
TAB = OUT / "tables"
TAB.mkdir(parents=True, exist_ok=True)

DB_ORDER = ["INCB", "SIDER", "PubChem", "ChEMBL", "CTD"]


def main() -> None:
    rec = pd.read_csv(OUT / "01_identifier_records.csv", dtype=str)
    res = pd.read_csv(OUT / "02_resolution.csv", dtype=str, low_memory=False)
    reg = pd.read_csv(OUT / "chemical_registry.csv", low_memory=False)
    metrics = json.loads((OUT / "qa_metrics.json").read_text(encoding="utf-8"))
    ov = pd.read_csv(OUT / "qa_cross_db_overlap.csv", index_col=0)

    # ---------------------------------------------------------- table 1
    t1 = (res.groupby("source_db")
          .apply(lambda g: pd.Series({
              "identifiers": len(g),
              "resolved": int((g.resolution_status == "resolved").sum()),
              "resolution_pct": round((g.resolution_status == "resolved").mean() * 100, 1),
              "unique_structures": g[g.resolution_status == "resolved"].merge_skeleton.nunique(),
          }), include_groups=False)
          .reindex([d for d in DB_ORDER if d in res.source_db.unique()]))
    t1.loc["TOTAL"] = [t1.identifiers.sum(), t1.resolved.sum(),
                       round(t1.resolved.sum() / t1.identifiers.sum() * 100, 1),
                       metrics["unique_structures_skeleton"]]
    t1.to_csv(TAB / "table1_source_coverage.csv", encoding="utf-8-sig")

    # ---------------------------------------------------------- table 2
    t2 = (res[res.resolution_status == "resolved"]
          .resolution_method.value_counts().rename_axis("resolution_method")
          .reset_index(name="entities"))
    t2["share_pct"] = (t2.entities / t2.entities.sum() * 100).round(1)
    t2.to_csv(TAB / "table2_resolution_methods.csv", index=False, encoding="utf-8-sig")

    # ---------------------------------------------------------- table 3
    ov.to_csv(TAB / "table3_cross_db_overlap.csv", encoding="utf-8-sig")

    # ---------------------------------------------------------- table 4
    cols = ["registry_id", "preferred_name", "smiles", "inchikey", "cas_rn", "cid",
            "chembl_id", "mesh_id", "stitch_flat_id", "source_dbs", "n_source_dbs"]
    ex = reg.sort_values(["n_source_dbs", "in_incb"], ascending=False).head(20)[cols]
    ex.to_csv(TAB / "table4_unification_examples.csv", index=False, encoding="utf-8-sig")

    # ---------------------------------------------------------- table 5
    # the same well-known psychoactive drug seen through each of the five databases
    show = ["COCAINE", "MORPHINE", "FENTANYL", "DIAZEPAM", "KETAMINE", "FLUOXETINE",
            "HALOPERIDOL", "OLANZAPINE", "AMFETAMINE", "METHADONE", "CAFFEINE", "ETHANOL"]
    s5 = reg[reg.preferred_name.astype(str).str.upper().isin(show)][cols]
    s5.to_csv(TAB / "table5_showcase_identifiers.csv", index=False, encoding="utf-8-sig")

    # ---------------------------------------------------------- table 6
    # How much of the registry rests on an explicit structure / ID join / CAS / name
    ev_order = ["explicit structure in source", "identifier join",
                "CAS registry lookup", "name lookup"]
    ev = (reg.structure_evidence.value_counts().rename_axis("structure_evidence")
          .reset_index(name="registry_rows"))
    ev["share_pct"] = (ev.registry_rows / ev.registry_rows.sum() * 100).round(1)
    ev["_o"] = ev.structure_evidence.map({k: i for i, k in enumerate(ev_order)}).fillna(9)
    ev = ev.sort_values("_o").drop(columns="_o").reset_index(drop=True)
    ev.to_csv(TAB / "table6_evidence_mix.csv", index=False, encoding="utf-8-sig")

    # ---------------------------------------------------- auto summary (EN)
    unresolved_top = (res[res.resolution_status != "resolved"]
                      .source_db.value_counts().to_dict())
    md = f"""# Identifier unification — key numbers (auto-generated)

## What was unified

* Source entities collected from five databases: **{metrics['source_entities']:,}**
  (CTD {int((rec.source_db=='CTD').sum()):,}; SIDER {int((rec.source_db=='SIDER').sum()):,};
  ChEMBL {int((rec.source_db=='ChEMBL').sum()):,}; PubChem {int((rec.source_db=='PubChem').sum()):,};
  INCB narcotic/psychotropic list {int((rec.source_db=='INCB').sum()):,}).
* Entities that reached a chemical structure: **{metrics['resolved_entities']:,}**
  ({metrics['entity_resolution_rate']*100:.1f}%).
* Distinct compounds after de-duplication (InChIKey skeleton): **{metrics['unique_structures_skeleton']:,}**;
  distinct stereoisomers: **{metrics['unique_stereo_structures']:,}**.
* Identifier records in the cross-walk table: **{metrics['identifiers_total']:,}**
  ({', '.join(f'{k} {v:,}' for k, v in metrics['identifiers_by_namespace'].items())}).

## Where the structures came from

| resolution route | entities |
|---|---|
""" + "\n".join(f"| {r.resolution_method} | {r.entities:,} |" for r in t2.itertuples()) + f"""

## How much of the registry rests on which evidence

| evidence level | registry rows | share |
|---|---|---|
""" + "\n".join(f"| {r.structure_evidence} | {r.registry_rows:,} | {r.share_pct:.1f}% |"
                for r in ev.itertuples()) + f"""

A CAS RN is an authoritative registry number, so it is reported apart from a free-text name
lookup: only {ev.loc[ev.structure_evidence == 'name lookup', 'share_pct'].sum():.1f}% of registry
rows depend on name matching alone.

## Cross-database convergence

* Structures reported by more than one database: **{metrics['structures_in_multiple_dbs']:,}**
  ({metrics['structures_in_multiple_dbs']/metrics['unique_structures_skeleton']*100:.1f}% of the registry).
* ChEMBL ∩ CTD: {int(ov.loc['ChEMBL','CTD']):,}; SIDER ∩ CTD: {int(ov.loc['SIDER','CTD']):,};
  INCB ∩ CTD: {int(ov.loc['INCB','CTD']):,}; INCB ∩ SIDER: {int(ov.loc['INCB','SIDER']):,}.

## Data-quality notes

* Same name mapped to different structures: {metrics['same_name_conflicts']:,} cases
  (kept as separate registry rows; list in `qa_conflicts.csv`).
* Same CAS RN mapped to different structures: {metrics['same_cas_conflicts']:,}.
* Tautomer key: {metrics['tautomer_normalised_structures']:,} rows share a tautomer-normalised
  key, but only {metrics['tautomer_merge_groups']:,} registry rows were formed by uniting two
  *different* original skeletons, and all of them have identical molecular weight
  (max spread {metrics['tautomer_merge_groups_max_mw_spread']} Da) — e.g.
  {', '.join(t['names'].split(';')[0].strip() for t in metrics['tautomer_merge_examples'][:5])}.
* Unresolved entities by source: {unresolved_top}.
"""
    (OUT / "RESULTS_SUMMARY.md").write_text(md, encoding="utf-8")

    print(t1.to_string())
    print()
    print(t2.to_string())
    print()
    print(ex.head(8).to_string())
    print("\nwritten:", TAB)


if __name__ == "__main__":
    main()
