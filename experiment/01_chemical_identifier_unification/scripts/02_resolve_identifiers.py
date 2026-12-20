"""
02_resolve_identifiers.py
-------------------------
Resolve every source entity to a structure (canonical SMILES / InChIKey).

Resolution cascade (first hit wins, recorded in `resolution_method`):

  1. structure_from_source   SMILES or InChI already present in the workbook
  2. id_join                 PubChem CID (incl. SIDER stereo ids) or ChEMBL id
  3. inchikey_lookup         InChIKey -> PubChem /compound/inchikey
  4. cas_lookup              CAS RN     -> PubChem /compound/name
  5. name_lookup             trivial name -> PubChem /compound/name

All HTTP traffic goes through the SQLite cache in experiment/_cache, so the
script is resumable: kill it and rerun, already fetched answers are reused.

Input  : outputs/01_identifier_records.csv
Output : outputs/02_resolution.csv, outputs/resolution.log

Run:  python 02_resolve_identifiers.py [--limit N]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

import chem_utils as cu

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

STITCH_CID = re.compile(r"^CID0*(\d+)$")


def log(msg: str) -> None:
    print(msg, flush=True)


def to_cids(value) -> list[int]:
    """CID column may hold one id, ``;`` separated ids, or a STITCH stereo id."""
    if pd.isna(value):
        return []
    out = []
    for token in re.split(r"[;,|\s]+", str(value).strip()):
        if not token:
            continue
        m = STITCH_CID.match(token)
        if m:
            out.append(int(m.group(1)))
        elif token.isdigit():
            out.append(int(token))
        elif token.endswith(".0") and token[:-2].isdigit():
            out.append(int(float(token)))
    return out


def to_chembl(value) -> list[str]:
    if pd.isna(value):
        return []
    return [t for t in re.split(r"[;,|\s]+", str(value)) if t.upper().startswith("CHEMBL")]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    rec = pd.read_csv(OUT / "01_identifier_records.csv", dtype=str)
    if args.limit:
        rec = rec.head(args.limit)
    log(f"entities to resolve: {len(rec)}")

    # ------------------------------------------------------------------ #
    # 1. local structures from the workbook
    # ------------------------------------------------------------------ #
    struct_cache: dict[str, dict] = {}

    def local_struct(row):
        if pd.notna(row.get("smiles")):
            s = cu.std_from_smiles(row["smiles"])
            if s:
                return s, "structure_from_source:SMILES"
        if pd.notna(row.get("inchi")):
            s = cu.std_from_inchi(row["inchi"])
            if s:
                return s, "structure_from_source:InChI"
        return None, None

    resolved: list[dict] = []
    for row in rec.to_dict("records"):
        s, method = local_struct(row)
        resolved.append({"struct": s, "method": method})

    log(f"local structures: {sum(1 for r in resolved if r['struct'])}")

    # ------------------------------------------------------------------ #
    # 2. identifier joins (CID + ChEMBL), batched
    # ------------------------------------------------------------------ #
    all_cids: set[int] = set()
    for row in rec.to_dict("records"):
        all_cids.update(to_cids(row.get("cid")))
        all_cids.update(to_cids(row.get("stitch_stereo_id")))
        all_cids.update(to_cids(row.get("mesh_id")) if False else [])
    all_cids = sorted(all_cids)
    log(f"unique CIDs to fetch: {len(all_cids)}")
    cid_map = cu.pubchem_by_cid(all_cids) if all_cids else {}
    log(f"CID records returned: {len(cid_map)}")

    all_chembl = sorted({c for row in rec.to_dict("records") for c in to_chembl(row.get("chembl_id"))})
    log(f"unique ChEMBL ids to fetch: {len(all_chembl)}")
    chembl_map = cu.chembl_by_ids(all_chembl) if all_chembl else {}
    log(f"ChEMBL records returned: {len(chembl_map)}")

    chembl_struct: dict[str, dict] = {}
    for k, m in chembl_map.items():
        st = m.get("molecule_structures") or {}
        s = cu.std_from_smiles(st.get("canonical_smiles")) if st.get("canonical_smiles") else None
        if s:
            chembl_struct[k] = s

    # index of every structure we already know, by InChIKey
    by_inchikey: dict[str, dict] = {}
    for s in cid_map.values():
        if s.get("InChIKey"):
            by_inchikey.setdefault(s["InChIKey"], s)
    for s in chembl_struct.values():
        by_inchikey.setdefault(s["inchikey"], s)
    for r in resolved:
        if r["struct"]:
            by_inchikey.setdefault(r["struct"]["inchikey"], r["struct"])

    rows = rec.to_dict("records")
    for i, row in enumerate(rows):
        if resolved[i]["struct"]:
            continue
        candidates, how = [], None
        matched_cid, matched_chembl = pd.NA, pd.NA

        for cid in to_cids(row.get("cid")) + to_cids(row.get("stitch_stereo_id")):
            p = cid_map.get(cid)
            if p and p.get("SMILES"):
                s = cu.std_from_smiles(p["SMILES"])
                if s:
                    candidates.append(s)
                    how = "id_join:PubChem_CID"
                    matched_cid = cid
                    break
        if not candidates:
            for cid_s in to_chembl(row.get("chembl_id")):
                if cid_s in chembl_struct:
                    candidates.append(chembl_struct[cid_s])
                    how = "id_join:ChEMBL"
                    matched_chembl = cid_s
                    break
        if not candidates and pd.notna(row.get("inchikey")):
            ik = str(row["inchikey"]).strip()
            if ik in by_inchikey:
                p = by_inchikey[ik]
                s = cu.std_from_smiles(p.get("SMILES")) if p.get("SMILES") else cu.std_from_inchi(p.get("InChI") or p.get("inchi"))
                if s:
                    candidates.append(s)
                    how = "inchikey_join:local_index"
        if candidates:
            resolved[i] = {"struct": candidates[0], "method": how, "n_candidates": len(candidates),
                           "matched_cid": matched_cid, "matched_chembl_id": matched_chembl}

    log(f"after id joins: {sum(1 for r in resolved if r['struct'])}")

    # ------------------------------------------------------------------ #
    # 3. network lookups for whatever is left
    # ------------------------------------------------------------------ #
    todo_ik, todo_cas, todo_name = [], [], []
    for i, row in enumerate(rows):
        if resolved[i]["struct"]:
            continue
        if pd.notna(row.get("inchikey")):
            todo_ik.append((i, str(row["inchikey"]).strip()))
        elif pd.notna(row.get("cas_rn")):
            todo_cas.append((i, str(row["cas_rn"]).strip()))
        elif pd.notna(row.get("name")):
            todo_name.append((i, str(row["name"]).strip()))

    log(f"lookups pending: inchikey={len(todo_ik)} cas={len(todo_cas)} name={len(todo_name)}")

    def run_pubchem_name(item):
        idx, key = item
        props = cu.pubchem_by_name(key)
        return idx, key, props

    pending = todo_ik + todo_cas + todo_name
    set_ik = {i for i, _ in todo_ik}
    set_cas = {i for i, _ in todo_cas}
    done = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        for idx, key, props in ex.map(run_pubchem_name, pending):
            done += 1
            if done % 250 == 0:
                log(f"  ... {done}/{len(pending)} lookups")
            cands = []
            for p in props:
                if p.get("SMILES"):
                    s = cu.std_from_smiles(p["SMILES"])
                    if s:
                        cands.append(s)
                elif p.get("InChI"):
                    s = cu.std_from_inchi(p["InChI"])
                    if s:
                        cands.append(s)
            if cands:
                method = ("inchikey_lookup" if idx in set_ik
                          else "cas_lookup" if idx in set_cas
                          else "name_lookup")
                resolved[idx] = {"struct": cands[0], "method": method, "n_candidates": len(cands),
                                 "matched_cid": pd.NA, "matched_chembl_id": pd.NA}

    # ------------------------------------------------------------------ #
    # 4. assemble
    # ------------------------------------------------------------------ #
    out = []
    for i, row in enumerate(rows):
        r = resolved[i]
        d = {k: row.get(k) for k in ["entity_id", "source_db", "source_table", "entity_type", "name",
                                     "cas_rn", "inchikey", "cid", "chembl_id", "mesh_id",
                                     "stitch_flat_id", "stitch_stereo_id"]}
        d["matched_cid"] = r.get("matched_cid", pd.NA)
        d["matched_chembl_id"] = r.get("matched_chembl_id", pd.NA)
        s = r.get("struct")
        if s:
            d.update({k: s[k] for k in ["smiles", "smiles_flat", "inchi", "inchikey",
                                        "inchikey_skeleton", "merge_key", "merge_skeleton",
                                        "formula", "mw", "heavy_atoms",
                                        "formal_charge", "n_stereo_centers", "n_defined_stereo",
                                        "tpsa", "clogp",
                                        "hbd", "hba", "rotb", "rings", "fsp3", "n_fragments_input",
                                        "tautomer_changed"]})
            d["resolution_method"] = r.get("method")
            d["n_structure_candidates"] = r.get("n_candidates", 1)
            d["resolution_status"] = "resolved"
        else:
            d["resolution_status"] = "unresolved"
            d["resolution_method"] = "none"
            d["n_structure_candidates"] = 0
        out.append(d)

    df = pd.DataFrame(out)
    df.to_csv(OUT / "02_resolution.csv", index=False, encoding="utf-8-sig")
    log("\n=== resolution summary ===")
    log(df.resolution_status.value_counts().to_string())
    log(df.groupby(["source_db", "resolution_status"]).size().unstack(fill_value=0).to_string())
    log(df.resolution_method.value_counts().to_string())


if __name__ == "__main__":
    main()
