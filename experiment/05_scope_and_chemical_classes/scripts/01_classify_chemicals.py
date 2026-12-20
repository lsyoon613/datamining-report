"""Create a conservative chemical-class/scope layer for diverse exposures.

This does not guess a chemical class from a name. Labels are source-derived
and candidates remain explicitly marked when a source is not sufficient for a
definitive class assignment.
"""
from pathlib import Path
import json
import pandas as pd
import re

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "experiment/01_chemical_identifier_unification/outputs"
HERE = Path(__file__).resolve().parents[1]
DEST = HERE / "outputs"
DEST.mkdir(parents=True, exist_ok=True)

def main():
    r = pd.read_csv(OUT / "chemical_registry.csv", dtype=str, low_memory=False)
    def cls(row):
        db = set(str(row.source_dbs).split(";"))
        if row.get("in_incb") == "1": return "controlled_substance", "INCB listed substance"
        if "SIDER" in db or "ChEMBL" in db: return "medicine_or_drug_candidate", "SIDER/ChEMBL source presence"
        if "CTD" in db: return "neurotoxicity_relevant_chemical", "CTD neuro-curated source presence"
        if "PubChem" in db: return "toxicity_annotation_candidate", "PubChem toxicity source presence"
        return "unclassified_exposure", "no class-defining source"
    pairs = r.apply(cls, axis=1, result_type="expand")
    r["chemical_class"] = pairs[0]
    r["class_basis"] = pairs[1]
    r["scope_role"] = r.chemical_class.map({
        "controlled_substance": "reference_class",
        "medicine_or_drug_candidate": "primary_exposure_class",
        "neurotoxicity_relevant_chemical": "primary_exposure_class",
        "toxicity_annotation_candidate": "context_class",
        "unclassified_exposure": "screening_class",
    })
    # Specific exposure classes are deliberately conservative. Keyword hits
    # are candidates, not confirmed toxicological classifications.
    patterns = [
        ("pesticide_candidate", r"pesticide|insecticide|herbicide|fungicide|acaricide|rodenticide|pyrethrin|pyrethroid|organophosphate|carbamate|glyphosate|paraquat|rotenone|ddt|chlorpyrifos|permethrin|piperonyl"),
        ("food_additive_candidate", r"food additive|sweetener|preservative|flavor|flavour|colorant|food colour|aspartame|saccharin|benzoate|glutamate"),
        ("cosmetic_candidate", r"cosmetic|fragrance|perfume|paraben|phthalate|personal care"),
        ("environmental_candidate", r"pcb|polychlorinated|dioxin|pfas|perfluoro|bisphenol|pollutant|air pollut|particulate|heavy metal"),
        ("natural_product_candidate", r"plant|botanical|extract|alkaloid|flavonoid|terpene|essential oil|mushroom|cannabis|coca|opium"),
    ]
    text = (r.preferred_name.fillna("") + " " + r.source_dbs.fillna("")).str.lower()
    r["specific_class"] = r.chemical_class
    r["specific_class_basis"] = "source_database_class"
    r["specific_class_confidence"] = "screening"
    for name, pattern in patterns:
        hit = text.str.contains(pattern, regex=True, na=False)
        r.loc[hit & ~r.in_incb.eq("1"), "specific_class"] = name
        r.loc[hit & ~r.in_incb.eq("1"), "specific_class_basis"] = "name_keyword_candidate"
        r.loc[hit & ~r.in_incb.eq("1"), "specific_class_confidence"] = "candidate_requires_verification"
    r.loc[r.in_incb.eq("1"), "specific_class"] = "controlled_substance"
    r.loc[r.in_incb.eq("1"), "specific_class_basis"] = "INCB_source"
    r.loc[r.in_incb.eq("1"), "specific_class_confidence"] = "source_confirmed"
    cols = ["registry_id", "inchikey_skeleton", "preferred_name", "smiles", "chemical_class", "class_basis", "specific_class", "specific_class_basis", "specific_class_confidence", "scope_role", "source_dbs", "n_source_dbs", "in_incb", "in_ctd", "in_sider", "in_chembl", "in_pubchem"]
    r[cols].to_csv(DEST / "chemical_scope_classification.csv", index=False, encoding="utf-8-sig")
    metrics = {"registry_chemicals": len(r), "class_counts": r.chemical_class.value_counts().to_dict(), "specific_class_counts": r.specific_class.value_counts().to_dict(), "confidence_counts": r.specific_class_confidence.value_counts().to_dict(), "scope_role_counts": r.scope_role.value_counts().to_dict(), "note": "Specific keyword classes are candidates requiring source verification; they are not toxicological verdicts."}
    (DEST / "scope_metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(metrics, indent=2, ensure_ascii=False))

if __name__ == "__main__": main()
