from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]; REPORT=ROOT/"report"; EXP=ROOT/"experiment"
FIG1=EXP/"01_chemical_identifier_unification/figures/fig02_resolution_cascade.png"
FIG2=EXP/"04_mechanistic_pathway_visualization/figures/clean_textbook_schematic/hsa04728_clean_schematic.png"
FIG3=EXP/"09_coexposure_visualization/figures/fig01_top20_evidence_heatmap.png"
FIG4=EXP/"09_coexposure_visualization/figures/case_studies/FENTANYL__MDMA_evidence_schematic.png"
FIG5=EXP/"09_coexposure_visualization/figures/fig03_coexposure_feature_matrix.png"
EMBED=REPORT/"_embedded_figures"; EMBED.mkdir(exist_ok=True)
def embed_image(path):
    out=EMBED/(path.stem+"_rgb.png")
    im=Image.open(path).convert("RGB")
    im.thumbnail((1800,1200),Image.Resampling.LANCZOS)
    im.save(out,format="PNG",optimize=True)
    return out
FIG1=embed_image(FIG1); FIG2=embed_image(FIG2); FIG3=embed_image(FIG3); FIG4=embed_image(FIG4); FIG5=embed_image(FIG5)

def setup(d):
    d.styles["Normal"].font.name="Arial"; d.styles["Normal"].font.size=Pt(9)
    d.styles["Heading 1"].font.name="Arial"; d.styles["Heading 1"].font.size=Pt(15)
    d.styles["Heading 2"].font.name="Arial"; d.styles["Heading 2"].font.size=Pt(11)

def add_table(d, headers, rows):
    t=d.add_table(rows=1,cols=len(headers));t.style="Table Grid";t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for c,h in zip(t.rows[0].cells,headers): c.text=str(h)
    for row in rows:
        cells=t.add_row().cells
        for c,v in zip(cells,row): c.text=str(v)

def add_fig(d,path,caption):
    if path.exists():
        d.add_picture(str(path),width=Inches(6.4)); d.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
        p=d.add_paragraph(caption);p.alignment=WD_ALIGN_PARAGRAPH.CENTER

def english():
    d=Document();setup(d)
    d.add_heading("Shared Molecular Targets and Signaling Pathways under Co-exposure",0)
    d.add_paragraph("A public-data integration study of diverse chemical exposures, neurotoxicity, and neurological or psychiatric adverse-event hypotheses.")
    d.add_heading("Abstract",1);d.add_paragraph("This study integrates public chemical, Gene, Protein, pathway, AOP, and clinical adverse-event records to identify shared molecular features relevant to co-exposure hypotheses. Chemical structures were standardized as canonical isomeric SMILES; Genes used NCBI Gene IDs and Proteins used UniProt accessions. The workflow resolved 7,507 of 8,567 source chemical entities into 4,990 final canonical-SMILES records. It produced 3,212 NCBI Gene IDs, 6,487 UniProt accessions, and 1,014 primary mechanistic co-exposure candidates. These candidates are prioritization results, not proof of synergy or causality.")
    d.add_heading("1. Research question and scope",1);d.add_paragraph("Which shared molecular targets and signaling pathways may connect diverse chemical exposures to neurotoxicity and neurological or psychiatric adverse-event hypotheses under co-exposure? The scope includes controlled substances, medicines, CTD neurotoxicity-relevant chemicals, and other public-data chemical records. INCB substances are a reference class, not the entire scope.")
    d.add_heading("2. Data collection, dataset structure, and standardization",1);d.add_paragraph("The project used bounded extracts rather than complete database downloads. CSV/workbook-derived tables in data/ retain source IDs, URLs, retrieval dates, record-level fields, and provenance where available. Chemical extracts contain identity, structure, mechanism, and adverse-effect records; Gene extracts contain chemical/disease associations and expression results; Protein extracts contain UniProt and target records; pathway extracts contain catalogues, Gene membership, KGML entries, relations, and reactions; AOP extracts contain MIE/KE/AO events and relationships. Canonical isomeric SMILES is the chemical identity; InChIKey is a cross-reference and QA field; NCBI Gene ID is the Gene key; UniProt accession is the Protein key; native pathway IDs are preserved.")
    add_table(d,["Extract","Unit","Size","Role"],[["Chemical source entities","cross-database chemical record","8,567","identity resolution"],["CTD chemical–Gene","chemical–Gene edge","770","curated target context"],["ChEMBL mechanism","chemical–target mechanism","395","Protein target context"],["KEGG membership","pathway–Gene row","5,981","pathway context"],["SIDER adverse effects","drug–term row","52,364","clinical report layer"],["AOP catalogue","outcome event rows","145; 45 unique events","AOP context"],["ClinPGx","drug/Gene/variant summary","133","individual variability"],["LINCS","signature metadata","43","perturbation context"],["ClinicalTrials.gov","trial record","190","human-study context"]])
    add_table(d,["Entity","Result","Analysis key"],[["Chemical","4,990 records; 0 invalid SMILES","canonical isomeric SMILES"],["Gene","3,212 unique records","NCBI Gene ID"],["Protein","6,487 accessions","UniProt accession"],["Pathway","35 initial candidates; 13 primary candidates","native source ID"]])
    d.add_heading("3. Chemical resolution",1);d.add_paragraph("Structures were parsed with RDKit, cleaned, uncharged, and converted to canonical isomeric SMILES. The final audit found no missing or invalid SMILES and no recomputed SMILES–InChIKey mismatches.")
    add_fig(d,FIG1,"Figure 1. Chemical structure-resolution cascade. Counts are source-entity resolution results, not toxicity measurements.")
    d.add_heading("4. Evidence framework, connectivity evaluation, and individual variability",1);d.add_paragraph("Direct ChEMBL target mechanisms, curated CTD chemical–Gene associations, pathway context, AOP-Wiki catalogues, SIDER clinical reports, and expression context were stored as separate evidence layers. Connectivity was evaluated using identifier completeness, structure re-computation, duplicate/conflict audits, official cross-reference success, edge mapping success, and evidence-layer overlap. A successful database join was not treated as a biological effect. AOP direct evidence and clinical reports were never treated as interchangeable. Clinical terms were grouped into suicidality, self-harm, depression, anxiety/panic, psychosis/hallucination, mania, aggression/impulsivity, and CNS depression. ClinPGx (133 records) was used for drug–Gene–variant response context; LINCS (43 signatures), GEO/Expression Atlas, cBioPortal, and ClinicalTrials.gov were kept as secondary measurement-context layers. RNA expression was not interpreted as Protein activity, population allele frequency was not interpreted as individual risk, and trial registration was not interpreted as a positive clinical result.")
    add_table(d,["Layer","Meaning","Interpretation limit"],[["Direct target mechanism","ChEMBL mechanism with action type","Not proof of toxicity"],["Pathway context","Membership or relation","Not pathway activation"],["AOP catalogue","MIE–KE–AO structure","Not proof a chemical triggers it"],["Clinical report","Reported adverse effect","Not causal or individual risk"],["Hypothesis","Project-derived connection","Requires testing"]])
    d.add_heading("5. Mechanistic pathway visualization",1);d.add_paragraph("The textbook-style diagrams retain a small interpretable subgraph: receptor/Protein, second messenger, signaling layer, terminal Gene, and outcome. Edges are drawn only when retained endpoints exist. The diagram is a structured visualization of source relations, not a causal biological model by itself.")
    add_fig(d,FIG2,"Figure 2. Filtered dopaminergic-synapse schematic. Colors separate receptor/Protein, second messenger, signaling, and terminal Gene layers; the outcome box is an interpretation layer.")
    d.add_heading("6. Co-exposure candidates",1);d.add_paragraph("Pairs were generated when chemicals shared at least one Protein, Gene, pathway, or clinical adverse-event category. Primary mechanistic pairs required a shared Protein, Gene, or pathway. Ranking used the number of distinct evidence layers and then shared-feature count; it is not a synergy score.")
    add_table(d,["Candidate pair","Evidence layers","Role"],[["Diazepam + oxycodone","Protein; Gene; pathway; clinical","known-risk control"],["Fentanyl + MDMA","Protein; Gene; pathway","complementary candidate"],["Fentanyl + cocaine","Protein; Gene; pathway","complementary candidate"],["Heroin + methylphenidate","Protein; Gene; pathway","complementary candidate"],["Morphine + MDMA","Protein; Gene; pathway","complementary candidate"]])
    add_fig(d,FIG3,"Figure 3. Evidence-layer heatmap for the top co-exposure candidates. Dark cells indicate that the evidence layer is shared.")
    add_fig(d,FIG5,"Figure 4. Expanded co-exposure feature matrix. Each row is a chemical pair; the number at right is the total shared-feature count.")
    add_fig(d,FIG4,"Figure 5. Example evidence-convergence schematic for fentanyl and MDMA, a mechanistically complementary candidate. Shared evidence does not establish synergy or causality.")
    d.add_heading("7. Exploratory analyses and additional resources",1);d.add_paragraph("Several alternatives were tested and rejected. Direct identifier string matching was unreliable because of salts, stereoisomers, tautomer representations, and source-specific formats. An earlier InChIKey-skeleton grouping was retained for QA but replaced by canonical-SMILES grouping for final analysis. Pathway membership alone produced too many Genes, so primary Gene inclusion requires direct chemical or disease evidence in a selected pathway. A composite Gene score was rejected because binding, disease association, pathway membership, and RNA expression are different evidence types. Clinical-only SIDER overlap generated 223,299 pairs and was separated from the 1,014 primary mechanistic pairs.")
    d.add_paragraph("Secondary individual-variability and context resources were also preserved. The extracts contained 133 ClinPGx summary records, 43 LINCS signatures, 32,552 GEO count rows, 18,131 GEO differential-expression rows, 61 significant-gene rows, 7,606 Expression Atlas differential-expression rows, 7 selected cBioPortal molecular rows, and 190 ClinicalTrials.gov rows. ClinPGx supports drug–Gene–variant context; LINCS and expression resources provide perturbation or RNA context; cBioPortal provides a cancer-cohort example of sample-level heterogeneity; and ClinicalTrials.gov provides study-design and applicability context. None of these layers was treated as direct neurotoxicity or Protein-activity proof.")
    d.add_heading("8. Discussion and limitations",1);d.add_paragraph("The main contribution is separation of identity, target, pathway, AOP, and clinical evidence. Public databases differ in species, assay, tissue, dose, time, and curation. Pathway membership is not activation; expression is not Protein activity; clinical reports do not establish causality; and shared targets do not prove mixture synergy. The study does not estimate dose, incidence, treatment efficacy, or poisoning-management recommendations.")
    d.add_heading("9. Conclusion",1);d.add_paragraph("The integrated workflow identifies reproducible shared-target and shared-pathway candidates across diverse chemical exposures. The five representative pairs provide testable hypotheses for literature review and future experiments while preserving explicit distinctions between source evidence and project interpretation.")
    d.add_heading("References and data resources",1);d.add_paragraph("PubChem; ChEMBL; CTD; SIDER; UniProt; KEGG; Reactome; WikiPathways; AOP-Wiki; ClinPGx; LINCS; GEO/Expression Atlas; and ClinicalTrials.gov. Retrieval dates, URLs, and record-level provenance are retained in data/ and experiment/.")
    d.save(REPORT/"FINAL_REPORT_VISUAL.docx")

def korean():
    d=Document();setup(d)
    d.add_heading("공동 노출에서 화학물질 표적과 신호전달 경로의 통합 분석",0)
    d.add_paragraph("다양한 화학물질 노출과 신경독성·신경계 및 정신과적 이상반응 가설을 연결하는 공개 데이터 통합 연구")
    sections=[("초록","공개 화학물질, 유전자, 단백질, pathway, AOP 및 임상 부작용 자료를 통합해 공동 노출 후보를 탐색했다. 구조는 canonical isomeric SMILES, Gene은 NCBI Gene ID, Protein은 UniProt accession을 기준으로 표준화했다. 8,567개 원본 chemical entity 중 7,507개가 구조로 해석되었고, 최종 4,990개 canonical-SMILES 기록을 구성했다. 결과는 독성이나 synergy의 확정이 아니라 후속 검증을 위한 후보이다."),("1. 연구 질문과 범위","다양한 화학물질이 함께 노출될 때 공통 분자 표적과 신호전달 경로가 신경독성 및 신경계·정신과적 이상반응 가설을 어떻게 연결하는가를 분석한다. INCB 물질은 reference class이며 전체 범위는 의약품과 CTD 신경독성 관련 화학물질을 포함한다."),("2. 표준화 결과","Chemical 4,990개, NCBI Gene ID 3,212개, UniProt Protein 6,487개를 확보했다. Chemical 분석키는 canonical SMILES, Gene은 NCBI Gene ID, Protein은 UniProt accession이다."),("3. 근거 계층","ChEMBL 직접 target, CTD chemical–Gene, pathway context, AOP-Wiki catalogue, SIDER clinical report, expression context를 분리했다. AOP 직접 근거와 임상 보고는 서로 다른 층으로 해석했다."),("4. 공동 노출 분석","두 물질이 Protein, Gene, pathway 또는 clinical adverse-event를 공유하면 후보 pair로 생성했다. Primary mechanistic pair는 Protein/Gene/pathway 중 하나를 공유해야 하며, ranking은 독립 근거층 수와 공유 feature 수를 이용했다. 이는 synergy score가 아니다."),("5. 한계와 의의","Pathway membership은 activation이 아니며, expression은 Protein activity가 아니다. 임상 보고는 인과성이나 개인 위험을 증명하지 않는다. 본 연구는 서로 다른 공개 DB의 식별자와 근거를 분리해 비교 가능한 형태로 만든 점에 의의가 있다."),("결론","통합 결과는 다양한 화학물질의 공통 Protein, Gene, pathway 및 부작용 범주를 바탕으로 후속 문헌 검토와 실험을 위한 공동 노출 후보를 제시한다.")]
    for h,t in sections:d.add_heading(h,1);d.add_paragraph(t)
    d.add_heading("상세 데이터 수집과 분석 시도",1);d.add_paragraph("전체 데이터베이스를 다운로드하지 않고 분석에 필요한 추출본만 data 폴더에 저장했다. Chemical 자료는 여러 DB의 식별자·구조·기전·부작용 행으로 구성했고, Gene 자료는 chemical/disease association과 GEO·Expression Atlas 발현 결과를 포함했다. Protein 자료는 UniProt record와 target record, Pathway 자료는 KEGG catalogue·Gene membership·KGML entry·relation·reaction, AOP 자료는 MIE·KE·AO와 관계로 구성했다. 주요 규모는 Chemical source entity 8,567개, CTD chemical–Gene 770행, ChEMBL mechanism 395행, KEGG membership 5,981행, SIDER adverse-effect 52,364행, AOP 145행, ClinPGx 133행, LINCS 43행, ClinicalTrials.gov 190행이다.")
    d.add_paragraph("분석 과정에서는 이름/CAS 문자열 직접 매칭, InChIKey skeleton grouping, pathway membership-only Gene filter, composite Gene score, clinical term 전체 통합을 비교했다. 최종적으로 canonical SMILES, 공식 NCBI Gene ID/UniProt accession, deterministic inclusion gate, evidence layer 분리를 선택했다. 이 과정은 서로 다른 자료를 단순히 합치지 않고 연결성의 의미와 한계를 보존하기 위한 것이다.")
    d.add_heading("개인차와 임상 자료의 해석",1);d.add_paragraph("ClinPGx는 약물–Gene–variant–phenotype 정보를 통해 개인별 반응 차이를 탐색하는 보조 자료로 사용한다. 그러나 allele frequency는 개인의 genotype이나 위험을 의미하지 않으며, 약물 대사/효능 annotation이 신경독성 증거가 되는 것도 아니다. LINCS와 발현 자료는 perturbation 또는 RNA context이고, cBioPortal은 암 cohort의 sample-level heterogeneity 예시이며, ClinicalTrials.gov는 연구 설계·대상·outcome의 적용 가능성을 확인하는 자료이다. 이들은 직접 독성 근거로 pooled하지 않았다.")
    add_table(d,["항목","개수","분석 기준"],[["Chemical","4,990","canonical SMILES"],["Gene","3,212","NCBI Gene ID"],["Protein","6,487","UniProt accession"],["Primary co-exposure pairs","1,014","shared Protein/Gene/pathway"]])
    add_fig(d,FIG2,"그림 1. 필터링된 도파민성 시냅스 mechanistic schematic.");add_fig(d,FIG3,"그림 2. 공동 노출 후보의 evidence-layer heatmap.");add_fig(d,FIG4,"그림 3. Diazepam–methylphenidate evidence convergence 예시.")
    d.save(REPORT/"FINAL_REPORT_KO_REVIEW.docx")

if __name__=="__main__": english(); korean()
