from pathlib import Path
import json
import pandas as pd

ROOT=Path(__file__).resolve().parents[3]; BOOK=ROOT/"통합데이터"/"Gene.xlsx"; OUT=ROOT/"experiment/10_additional_context_analysis/outputs"; OUT.mkdir(parents=True,exist_ok=True)
def main():
    pg=pd.read_excel(BOOK,sheet_name="T017_clinpgx_incb_summary",dtype=str)
    li=pd.read_excel(BOOK,sheet_name="T018_ilincs_signature_met",dtype=str)
    geo_sig=pd.read_excel(BOOK,sheet_name="T006_geo_significant_gene",dtype=str)
    atlas=pd.read_excel(BOOK,sheet_name="T007_atlas_differential_e",dtype=str)
    trials=pd.read_excel(BOOK,sheet_name="T019_clinicaltrials_bound",dtype=str)
    pg_summary=pd.DataFrame({"metric":["rows","unique_queries","unique_annotations","unique_genes_in_text","evidence_levels"],"value":[len(pg),pg.query_term.nunique(),pg.annotation_id.nunique(),pg.gene_symbols.dropna().nunique(),pg.level_of_evidence.dropna().nunique()]})
    pg_summary.to_csv(OUT/"clinpgx_summary_metrics.csv",index=False,encoding="utf-8-sig")
    lin_summary=li.groupby("query_kind",dropna=False).size().reset_index(name="rows");lin_summary.to_csv(OUT/"lincs_signature_summary.csv",index=False,encoding="utf-8-sig")
    geo_summary=geo_sig.groupby(["assay","direction"],dropna=False).size().reset_index(name="significant_rows") if "assay" in geo_sig else pd.DataFrame()
    geo_summary.to_csv(OUT/"geo_significant_summary.csv",index=False,encoding="utf-8-sig")
    atlas_summary=atlas.groupby("source_study",dropna=False).size().reset_index(name="differential_rows");atlas_summary.to_csv(OUT/"atlas_study_summary.csv",index=False,encoding="utf-8-sig")
    trials["neural_relevance_screen"]=trials.astype(str).apply(lambda r: r.str.contains(r"neuro|brain|CNS|psychi|seiz|toxicity|adverse",case=False,regex=True).any(),axis=1)
    trials[[c for c in ["query_term","nct_id","brief_title","conditions","interventions","overall_status","neural_relevance_screen"] if c in trials]].to_csv(OUT/"clinicaltrials_relevance_screen.csv",index=False,encoding="utf-8-sig")
    qa=[]
    for name,path,key in [("chemical_registry",ROOT/"experiment/01_chemical_identifier_unification/outputs/chemical_registry.csv","smiles"),("gene_registry",ROOT/"experiment/03_gene_protein_standardization/outputs/gene_registry.csv","ncbi_gene_id"),("protein_registry",ROOT/"experiment/03_gene_protein_standardization/outputs/protein_registry.csv","uniprot_accession")]:
        d=pd.read_csv(path,dtype=str);qa.append({"table":name,"rows":len(d),"unique_key":d[key].nunique(),"missing_key":int(d[key].isna().sum()),"duplicate_key_rows":int(d[key].duplicated().sum())})
    pd.DataFrame(qa).to_csv(OUT/"identity_qa_summary.csv",index=False,encoding="utf-8-sig")
    metrics={"clinpgx_rows":len(pg),"clinpgx_annotations":int(pg.annotation_id.nunique()),"lincs_rows":len(li),"geo_significant_rows":len(geo_sig),"atlas_differential_rows":len(atlas),"clinicaltrials_rows":len(trials),"clinicaltrials_keyword_relevant_rows":int(trials.neural_relevance_screen.sum())}
    (OUT/"additional_context_metrics.json").write_text(json.dumps(metrics,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(metrics,indent=2,ensure_ascii=False))
if __name__=="__main__":main()
