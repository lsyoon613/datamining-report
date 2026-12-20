"""Generate the report only after validating the report-generation skill.

The skill is read as input and its mandatory concepts are checked before the
document builder is executed. This makes the report pipeline auditable rather
than merely claiming that a skill was consulted.
"""
from pathlib import Path
import json
import runpy

PROJECT=Path(__file__).resolve().parents[1]
ROOT=PROJECT.parent
SKILL=PROJECT/"skill"
REPORT=PROJECT/"report"

required_files=[
    "README.md","01_report_brief.md","02_methods_and_identifiers.md",
    "03_evidence_and_interpretation.md","04_results_and_figures.md",
    "05_reproducibility_and_limits.md","06_visual_report_requirements.md",
    "07_data_sources_and_references.md","08_detailed_methods_requirements.md",
    "09_report_completeness_checklist.md",
]
required_terms={
    "database_structure": ["record unit","extracted size","known limitation"],
    "chemical_standardization": ["canonical isomeric SMILES","Cleanup","Uncharger"],
    "gene_protein": ["NCBI Gene ID","UniProt accession","official cross-reference"],
    "evidence_layers": ["evidence_layer","AOP_direct_catalogue","clinical_report"],
    "coexposure": ["unordered chemical pair","shared Protein","synergy score"],
    "individual_context": ["ClinPGx","LINCS","ClinicalTrials.gov"],
    "visuals": ["embedded in the DOCX/PDF","at least one table or figure"],
}

def main():
    texts={}
    missing=[]
    for name in required_files:
        p=SKILL/name
        if not p.exists(): missing.append(name)
        else: texts[name]=p.read_text(encoding="utf-8").lower()
    corpus="\n".join(texts.values())
    checks={k: all(term.lower() in corpus for term in terms) for k,terms in required_terms.items()}
    result={"skill_files":required_files,"missing_files":missing,"checks":checks,"passed":not missing and all(checks.values())}
    (REPORT/"skill_validation.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    if not result["passed"]:
        raise SystemExit("Skill validation failed; report was not generated. See report/skill_validation.json")
    # The detailed builder is executed only after the skill gate passes.
    runpy.run_path(str(REPORT/"build_detailed_final.py"),run_name="__main__")
    print(json.dumps(result,indent=2,ensure_ascii=False))

if __name__=="__main__": main()
