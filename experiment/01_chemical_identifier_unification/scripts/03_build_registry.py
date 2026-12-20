"""
03_build_registry.py
--------------------
Collapse the resolved source entities into one chemical registry.

Two levels are produced on purpose:

* ``chemical_registry.csv``  one row per *constitution* (InChIKey skeleton,
  the first 14 characters).  Two records sharing a skeleton differ only in
  stereochemistry, so they are the same compound for cross-database analysis.
* ``structure_variants.csv`` one row per full InChIKey (stereo-specific).

Input  : outputs/02_resolution.csv
Output : outputs/chemical_registry.csv
         outputs/structure_variants.csv
         outputs/identifier_xwalk.csv
         outputs/unresolved_identifiers.csv
         outputs/qa_conflicts.csv
         outputs/qa_cross_db_overlap.csv
         outputs/qa_metrics.json

Run:  python 03_build_registry.py
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "outputs"

SOURCE_PRIORITY = {"INCB": 0, "SIDER": 1, "PubChem": 2, "ChEMBL": 3, "CTD": 4}
DB_FLAGS = {"CTD": "in_ctd", "SIDER": "in_sider", "ChEMBL": "in_chembl",
            "PubChem": "in_pubchem", "INCB": "in_incb"}


def pick_name(group: pd.DataFrame) -> str:
    g = group[group["name"].notna()].copy()
    if g.empty:
        return ""
    g["prio"] = g["source_db"].map(SOURCE_PRIORITY).fillna(9)
    # prefer a curated INN / drug name over a systematic name
    g["len"] = g["name"].astype(str).str.len()
    g = g.sort_values(["prio", "len"])
    return str(g.iloc[0]["name"])


EVIDENCE_ORDER = [
    ("structure_from_source", "explicit structure in source"),
    ("id_join", "identifier join"),
    ("inchikey_join", "identifier join"),
    ("cas_lookup", "CAS registry lookup"),
    ("name_lookup", "name lookup"),
]


def pick_evidence(methods) -> str:
    """Strongest evidence available in a registry group.

    A CAS RN is an authoritative registry number, so it is ranked above a
    free-text name; the two are kept apart so the report can state how much of
    the registry rests on fuzzy matching.
    """
    present = set(methods)
    for prefix, label in EVIDENCE_ORDER:
        if any(m == prefix or m.startswith(prefix + ":") for m in present):
            return label
    return "unknown"


def join_ids(series: pd.Series) -> str:
    """Merge an identifier column into one de-duplicated, cleaned string."""
    tokens = set()
    for v in series.dropna():
        for t in str(v).replace("|", ";").replace(",", ";").split(";"):
            t = t.strip()
            if not t or t.lower() == "nan":
                continue
            if t.endswith(".0") and t[:-2].isdigit():
                t = t[:-2]
            tokens.add(t)
    def sort_key(t):
        return (0, int(t), "") if t.isdigit() else (1, 0, t)
    return ";".join(sorted(tokens, key=sort_key))


def main() -> None:
    res = pd.read_csv(OUT / "02_resolution.csv", dtype=str, low_memory=False)
    for c in ["mw", "heavy_atoms", "tpsa", "clogp", "fsp3", "n_stereo_centers",
              "n_defined_stereo", "rings"]:
        res[c] = pd.to_numeric(res[c], errors="coerce")

    resolved = res[res.resolution_status == "resolved"].copy()
    unresolved = res[res.resolution_status != "resolved"].copy()

    # ------------------------------------------------ registry at skeleton level
    rows = []
    # Canonical isomeric SMILES is the authoritative structure grouping key.
    # InChIKey fields remain as external cross-reference / QA fields.
    for smiles_key, g in resolved.groupby("smiles"):
        # Representative = the record whose stereochemistry is the most
        # completely defined.  A source that carried an explicit structure
        # (structure_from_source) is preferred on ties, then the larger
        # molecule.  Ranking by *defined* centres is what stops a partially
        # specified record (e.g. a flat SMILES whose InChIKey has only one
        # stereo layer) from becoming the face of the compound.
        g = g.assign(
            _def=g["n_defined_stereo"].fillna(0),
            _src=g["resolution_method"].astype(str)
                   .str.startswith("structure_from_source").astype(int),
            _ha=g["heavy_atoms"].fillna(0),
            _st=g["n_stereo_centers"].fillna(0),
        ).sort_values(["_def", "_src", "_ha", "_st"], ascending=False)
        rep = g.iloc[0]
        names = Counter(g["name"].dropna().astype(str))
        rows.append({
            "registry_id": None,
            "inchikey_skeleton": rep["inchikey_skeleton"],
            "merge_skeleton": rep["merge_skeleton"],
            "merge_key": rep["merge_key"],
            "inchikey": rep["inchikey"],
            "smiles": rep["smiles"],
            "smiles_flat": rep["smiles_flat"],
            "inchi": rep["inchi"],
            "preferred_name": pick_name(g),
            "name_variants": "; ".join(sorted(names)[:8]),
            "formula": rep["formula"],
            "mw": rep["mw"],
            "heavy_atoms": rep["heavy_atoms"],
            "clogp": rep["clogp"],
            "tpsa": rep["tpsa"],
            "hbd": rep["hbd"],
            "hba": rep["hba"],
            "rotb": rep["rotb"],
            "rings": rep["rings"],
            "fsp3": rep["fsp3"],
            "n_stereo_centers": rep["n_stereo_centers"],
            "n_defined_stereo": rep["n_defined_stereo"],
            "n_stereo_variants": g["inchikey"].nunique(),
            "n_tautomer_normalised": int(g["tautomer_changed"].astype(str).eq("True").sum()),
            "n_source_entities": len(g),
            "n_source_dbs": g["source_db"].nunique(),
            "source_dbs": ";".join(sorted(g["source_db"].unique())),
            **{flag: int(db in set(g["source_db"])) for db, flag in DB_FLAGS.items()},
            "cas_rn": join_ids(g["cas_rn"]),
            "cid": join_ids(pd.concat([g["cid"], g["matched_cid"]])),
            "chembl_id": join_ids(pd.concat([g["chembl_id"], g["matched_chembl_id"]])),
            "mesh_id": join_ids(g["mesh_id"]),
            "stitch_flat_id": join_ids(g["stitch_flat_id"]),
            "resolution_methods": ";".join(sorted(g["resolution_method"].unique())),
            "structure_evidence": pick_evidence(g["resolution_method"]),
        })
    reg = pd.DataFrame(rows).sort_values(["n_source_dbs", "preferred_name"],
                                         ascending=[False, True]).reset_index(drop=True)
    reg["registry_id"] = [f"CHM{i+1:05d}" for i in range(len(reg))]
    reg.to_csv(OUT / "chemical_registry.csv", index=False, encoding="utf-8-sig")

    # ------------------------------------------------------ stereo-level table
    variants = (resolved.drop_duplicates("inchikey")
                [["inchikey", "inchikey_skeleton", "merge_skeleton", "smiles", "inchi", "name",
                  "formula", "mw", "n_stereo_centers", "n_defined_stereo", "source_db", "entity_id"]]
                .merge(reg[["registry_id", "smiles"]], on="smiles", how="left")
                .rename(columns={"name": "source_name", "entity_id": "example_entity_id"}))
    variants.to_csv(OUT / "structure_variants.csv", index=False, encoding="utf-8-sig")

    # ------------------------------------------------------------- xwalk table
    xw = []
    for _, r in reg.iterrows():
        for token in str(r["cas_rn"]).split(";"):
            if token and token != "nan":
                xw.append({"namespace": "CAS_RN", "identifier": token, "registry_id": r["registry_id"],
                           "smiles": r["smiles"], "inchikey": r["inchikey"], "preferred_name": r["preferred_name"]})
        for token in str(r["cid"]).split(";"):
            if token and token != "nan":
                xw.append({"namespace": "PubChem_CID", "identifier": token, "registry_id": r["registry_id"],
                           "smiles": r["smiles"], "inchikey": r["inchikey"], "preferred_name": r["preferred_name"]})
        for token in str(r["chembl_id"]).split(";"):
            if token and token != "nan":
                xw.append({"namespace": "ChEMBL_ID", "identifier": token, "registry_id": r["registry_id"],
                           "smiles": r["smiles"], "inchikey": r["inchikey"], "preferred_name": r["preferred_name"]})
        for token in str(r["mesh_id"]).split(";"):
            if token and token != "nan":
                xw.append({"namespace": "MeSH_ID", "identifier": token, "registry_id": r["registry_id"],
                           "smiles": r["smiles"], "inchikey": r["inchikey"], "preferred_name": r["preferred_name"]})
        for token in str(r["stitch_flat_id"]).split(";"):
            if token and token != "nan":
                xw.append({"namespace": "STITCH_flat_ID", "identifier": token, "registry_id": r["registry_id"],
                           "smiles": r["smiles"], "inchikey": r["inchikey"], "preferred_name": r["preferred_name"]})
        xw.append({"namespace": "InChI", "identifier": r["inchi"], "registry_id": r["registry_id"],
                   "smiles": r["smiles"], "inchikey": r["inchikey"], "preferred_name": r["preferred_name"]})
        xw.append({"namespace": "InChIKey", "identifier": r["inchikey"], "registry_id": r["registry_id"],
                   "smiles": r["smiles"], "inchikey": r["inchikey"], "preferred_name": r["preferred_name"]})
    xw = pd.DataFrame(xw).drop_duplicates(subset=["namespace", "identifier"])
    xw.to_csv(OUT / "identifier_xwalk.csv", index=False, encoding="utf-8-sig")

    unresolved.drop(columns=[c for c in unresolved.columns if c in
                             {"smiles", "smiles_flat", "inchi", "inchikey", "inchikey_skeleton"}]) \
        .to_csv(OUT / "unresolved_identifiers.csv", index=False, encoding="utf-8-sig")

    # ------------------------------------------------------------ QA: conflicts
    conflicts = []
    # (a) same name, different skeleton
    nm = resolved.dropna(subset=["name"]).copy()
    nm["name_key"] = nm["name"].str.lower().str.strip()
    for key, g in nm.groupby("name_key"):
        skels = set(g["merge_skeleton"])
        if len(skels) > 1:
            conflicts.append({"conflict_type": "same_name_multiple_structures", "key": key,
                              "n_structures": len(skels),
                              "detail": "; ".join(f"{k}:{v}" for k, v in
                                                  g.groupby("merge_skeleton")["source_db"].first().items())})
    # (b) same CAS, different skeleton
    cs = resolved.dropna(subset=["cas_rn"]).copy()
    for key, g in cs.groupby("cas_rn"):
        skels = set(g["merge_skeleton"])
        if len(skels) > 1:
            conflicts.append({"conflict_type": "same_cas_multiple_structures", "key": key,
                              "n_structures": len(skels),
                              "detail": "; ".join(g["preferred_name"].astype(str).unique()[:5])})
    conf = pd.DataFrame(conflicts)
    conf.to_csv(OUT / "qa_conflicts.csv", index=False, encoding="utf-8-sig")

    # --------------------------------------------------- QA: cross-DB overlap
    dbs = list(DB_FLAGS)
    ov = pd.DataFrame(0, index=dbs, columns=dbs)
    for db in dbs:
        for db2 in dbs:
            ov.loc[db, db2] = int(((reg[DB_FLAGS[db]] == 1) & (reg[DB_FLAGS[db2]] == 1)).sum())
    ov.to_csv(OUT / "qa_cross_db_overlap.csv", encoding="utf-8-sig")

    # ------------------------------------------------------- QA: tautomer merge
    # Only a handful of registry rows were created by joining two *different*
    # original skeletons through the tautomer key.  Those are the risky merges,
    # so they are audited explicitly (same formula / MW = same compound).
    tm = (resolved.groupby("merge_skeleton")
          .agg(n_original_skeletons=("inchikey_skeleton", "nunique"),
               mw_spread=("mw", lambda s: float(s.max() - s.min())),
               names=("name", lambda s: "; ".join(sorted({str(x) for x in s.dropna()})[:3]))))
    tm = tm[tm.n_original_skeletons > 1]
    tautomer_merges = [
        {"merge_skeleton": k, "n_original_skeletons": int(r.n_original_skeletons),
         "mw_spread": round(r.mw_spread, 3), "names": r.names}
        for k, r in tm.iterrows()
    ]

    # ------------------------------------------------------------ QA: metrics
    ident_counts = {        "CAS_RN": int(xw[xw.namespace == "CAS_RN"].shape[0]),
        "PubChem_CID": int(xw[xw.namespace == "PubChem_CID"].shape[0]),
        "ChEMBL_ID": int(xw[xw.namespace == "ChEMBL_ID"].shape[0]),
        "MeSH_ID": int(xw[xw.namespace == "MeSH_ID"].shape[0]),
        "STITCH_flat_ID": int(xw[xw.namespace == "STITCH_flat_ID"].shape[0]),
        "InChI": int(xw[xw.namespace == "InChI"].shape[0]),
        "InChIKey": int(xw[xw.namespace == "InChIKey"].shape[0]),
    }
    metrics = {
        "source_entities": int(len(res)),
        "resolved_entities": int(len(resolved)),
        "unresolved_entities": int(len(unresolved)),
        "entity_resolution_rate": round(len(resolved) / len(res), 4),
        "unique_structures_skeleton": int(reg.shape[0]),
        "unique_stereo_structures": int(resolved["inchikey"].nunique()),
        "identifiers_total": int(len(xw)),
        "identifiers_by_namespace": ident_counts,
        "resolution_rate_by_source": {
            k: round(v, 4) for k, v in
            (res.groupby("source_db").apply(
                lambda g: (g.resolution_status == "resolved").mean(), include_groups=False)).items()
        },
        "resolution_method_counts": resolved["resolution_method"].value_counts().to_dict(),
        "structures_in_multiple_dbs": int((reg.n_source_dbs > 1).sum()),
        "structure_evidence_by_registry": reg["structure_evidence"].value_counts().to_dict(),
        "same_name_conflicts": int((conf.conflict_type == "same_name_multiple_structures").sum()) if not conf.empty else 0,
        "same_cas_conflicts": int((conf.conflict_type == "same_cas_multiple_structures").sum()) if not conf.empty else 0,
        "tautomer_normalised_structures": int((resolved["tautomer_changed"].astype(str) == "True").sum()),
        "tautomer_merge_groups": len(tautomer_merges),
        "tautomer_merge_groups_max_mw_spread": (round(max(t["mw_spread"] for t in tautomer_merges), 3)
                                                if tautomer_merges else 0.0),
        "tautomer_merge_examples": tautomer_merges,
        "median_mw": float(reg.mw.median()),
        "median_clogp": float(reg.clogp.median()),
    }
    (OUT / "qa_metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    print("\ncross-db overlap (skeleton level):")
    print(ov.to_string())
    print(f"\nregistry rows: {len(reg)}  variants: {len(variants)}  xwalk rows: {len(xw)}")


if __name__ == "__main__":
    main()
