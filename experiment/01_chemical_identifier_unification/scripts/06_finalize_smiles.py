"""Final SMILES canonicalization audit.

Every stored SMILES is reparsed and written back as RDKit's canonical
isomeric SMILES. This catches formatting/order differences between source
records while preserving stereochemistry.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from rdkit import Chem

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "outputs"


def canonicalize(value):
    if pd.isna(value) or not str(value).strip():
        return None, "missing"
    try:
        mol = Chem.MolFromSmiles(str(value))
        if mol is None:
            return None, "invalid"
        Chem.SanitizeMol(mol)
        return Chem.MolToSmiles(mol, isomericSmiles=True, canonical=True), "ok"
    except Exception:
        return None, "invalid"


def audit_table(path: Path, key: str):
    df = pd.read_csv(path, dtype=str, low_memory=False)
    original = df["smiles"].copy()
    result = df["smiles"].map(canonicalize)
    df["smiles_original"] = original
    df["smiles"] = result.map(lambda x: x[0])
    df["smiles_canonicalization_status"] = result.map(lambda x: x[1])
    changed = (df["smiles_original"].fillna("") != df["smiles"].fillna(""))
    # Keep the canonicalized table as the authoritative representation.
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return {
        "rows": int(len(df)),
        "valid_smiles": int((df.smiles_canonicalization_status == "ok").sum()),
        "missing_smiles": int((df.smiles_canonicalization_status == "missing").sum()),
        "invalid_smiles": int((df.smiles_canonicalization_status == "invalid").sum()),
        "changed_smiles": int(changed.sum()),
        "duplicate_canonical_smiles": int(df.loc[df.smiles.notna(), "smiles"].duplicated().sum()),
    }


def main():
    registry = audit_table(OUT / "chemical_registry.csv", "registry_id")
    variants = audit_table(OUT / "structure_variants.csv", "inchikey")
    metrics = {"chemical_registry": registry, "structure_variants": variants}
    (OUT / "smiles_standardization_audit.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(metrics, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
