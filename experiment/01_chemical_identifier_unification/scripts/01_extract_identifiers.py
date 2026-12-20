"""
01_extract_identifiers.py
-------------------------
Build one row per chemical entity per source database, carrying every
identifier the source tables currently hold (name, CAS RN, InChI, InChIKey,
SMILES, PubChem CID, ChEMBL ID, MeSH ID, STITCH flat/stereo ID).

Input  : data/01_chemical/*.csv   (extracts of the consolidated workbook)
Output : experiment/01_chemical_identifier_unification/outputs/01_identifier_records.csv

Run:  python 01_extract_identifiers.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data" / "01_chemical"
OUT = Path(__file__).resolve().parents[1] / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

COLS = [
    "entity_id", "source_db", "source_table", "entity_type", "name",
    "cas_rn", "inchikey", "inchi", "smiles", "cid", "chembl_id",
    "mesh_id", "stitch_flat_id", "stitch_stereo_id", "n_records",
]


def blank() -> dict:
    return {c: pd.NA for c in COLS}


def to_int(x):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return pd.NA
    return int(x)


def clean(x):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return pd.NA
    s = str(x).strip()
    if s == "" or s.lower() in {"nan", "none", "null", "na"}:
        return pd.NA
    return s


def main() -> None:
    rows: list[dict] = []

    # ---------------------------------------------------------------- CTD
    ctd = pd.read_csv(DATA / "ctd_chemicals_unique.csv", low_memory=False)
    for r in ctd.itertuples(index=False):
        d = blank()
        d.update(
            entity_id=f"CTD:{r.chemical_id}",
            source_db="CTD",
            source_table="T005_ctd_neuro_curated_all",
            entity_type="chemical",
            name=clean(r.chemical_name),
            cas_rn=clean(r.cas_rn),
            mesh_id=clean(r.chemical_id),
            n_records=to_int(r.n_records),
        )
        rows.append(d)

    # -------------------------------------------------------------- SIDER
    sider = pd.read_csv(DATA / "sider_drugs.csv", low_memory=False)
    for r in sider.itertuples(index=False):
        d = blank()
        stereo = clean(r.stitch_stereo_ids)
        d.update(
            entity_id=f"SIDER:{r.stitch_flat_id}",
            source_db="SIDER",
            source_table="T001_sider_drug_names|T002_sider_adverse_effect",
            entity_type="chemical",
            name=clean(r.drug_name),
            stitch_flat_id=clean(r.stitch_flat_id),
            stitch_stereo_id=stereo,
            n_records=to_int(r.n_adverse_effect_records),
        )
        rows.append(d)

    # ------------------------------------------------------------- ChEMBL
    chembl = pd.read_csv(DATA / "chembl_drugs.csv", low_memory=False)
    for r in chembl.itertuples(index=False):
        d = blank()
        d.update(
            entity_id=f"CHEMBL:{r.chembl_id}",
            source_db="ChEMBL",
            source_table="T010_chembl_drug_indications|T011_chembl_target_mechanisms",
            entity_type="chemical",
            chembl_id=clean(r.chembl_id),
            n_records=to_int(r.n_records),
        )
        rows.append(d)

    # ------------------------------------------------------------ PubChem
    pc = pd.read_csv(DATA / "pubchem_cids.csv", low_memory=False)
    for r in pc.itertuples(index=False):
        d = blank()
        d.update(
            entity_id=f"PUBCHEM:{r.cid}",
            source_db="PubChem",
            source_table="T008_pubchem_toxicity_annotations",
            entity_type="chemical",
            name=clean(r.chemical_name),
            cid=clean(r.cid),
            n_records=int(r.n_records),
        )
        rows.append(d)

    # ---------------------------------------------------------------- INCB
    incb = pd.read_csv(DATA / "incb_substances.csv", low_memory=False)
    for r in incb.itertuples(index=False):
        d = blank()
        d.update(
            entity_id=f"INCB:{r.source_row_uid}",
            source_db="INCB",
            source_table="T012_incb_source_rows",
            entity_type="substance",
            name=clean(r.drug_name_inn),
            cas_rn=clean(r.cas_number_incb),
            inchikey=clean(r.inchikey_workbook),
            inchi=clean(r.inchi_workbook),
            smiles=clean(r.smiles_isomeric_workbook),
            cid=clean(r.cid_workbook),
            chembl_id=clean(r.chembl_molecule_ids),
        )
        rows.append(d)

    # ------------------------------------------- PubChem property records
    props = pd.read_csv(DATA / "pubchem_properties.csv", low_memory=False)
    for r in props.itertuples(index=False):
        d = blank()
        d.update(
            entity_id=f"PUBCHEM_PROP:{r.CID}",
            source_db="PubChem",
            source_table="T014_pubchem_properties",
            entity_type="chemical",
            name=clean(getattr(r, "IUPACName", None)),
            smiles=clean(getattr(r, "SMILES", None)),
            inchi=clean(getattr(r, "InChI", None)),
            inchikey=clean(getattr(r, "InChIKey", None)),
            cid=clean(r.CID),
        )
        rows.append(d)

    # ------------------------------------------------ ChEMBL molecule dump
    cm = pd.read_csv(DATA / "chembl_molecules.csv", low_memory=False)
    for r in cm.itertuples(index=False):
        st = json.loads(r.molecule_structures) if isinstance(r.molecule_structures, str) else {}
        d = blank()
        d.update(
            entity_id=f"CHEMBL_MOL:{r.molecule_chembl_id}",
            source_db="ChEMBL",
            source_table="T017_chembl_molecules",
            entity_type="chemical",
            name=clean(r.pref_name),
            smiles=clean(st.get("canonical_smiles")),
            inchi=clean(st.get("standard_inchi")),
            inchikey=clean(st.get("standard_inchi_key")),
            chembl_id=clean(r.molecule_chembl_id),
            cid=clean(r.mapped_cids),
        )
        rows.append(d)

    df = pd.DataFrame(rows, columns=COLS)
    df.to_csv(OUT / "01_identifier_records.csv", index=False, encoding="utf-8-sig")

    print(f"entities: {len(df)}")
    print(df.groupby("source_db").agg(
        entities=("entity_id", "nunique"),
        with_name=("name", lambda s: s.notna().sum()),
        with_cas=("cas_rn", lambda s: s.notna().sum()),
        with_inchikey=("inchikey", lambda s: s.notna().sum()),
        with_smiles=("smiles", lambda s: s.notna().sum()),
        with_cid=("cid", lambda s: s.notna().sum()),
        with_chembl=("chembl_id", lambda s: s.notna().sum()),
    ).to_string())


if __name__ == "__main__":
    main()
