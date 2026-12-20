from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.enum.table import WD_TABLE_ALIGNMENT

R=Path(__file__).resolve().parent
d=Document()
d.styles["Normal"].font.name="Arial"
d.styles["Normal"].font.size=Pt(9)
d.styles["Title"].font.size=Pt(14)

def H(x,n=1): d.add_heading(x,n)
def P(x): d.add_paragraph(x)
def T(heads,rows):
 t=d.add_table(rows=1,cols=len(heads));t.style="Table Grid";t.alignment=WD_TABLE_ALIGNMENT.CENTER
 for c,x in zip(t.rows[0].cells,heads):c.text=x
 for row in rows:
  cs=t.add_row().cells
  for c,x in zip(cs,row):c.text=str(x)

H("다양한 화학물질 노출과 신경독성·정신과적 이상반응 가설",0)
P("영문 보고서 검토용 한국어 상세본")
H("초록")
P("본 연구는 다양한 화학물질이 함께 노출될 때 공통 분자 표적과 신호전달 경로가 신경독성 및 신경계·정신과적 이상반응 가설과 어떻게 연결되는지 분석했다. Chemical 구조는 canonical isomeric SMILES, Gene은 NCBI Gene ID, Protein은 UniProt accession을 기준으로 표준화했다. 8,567개 원본 chemical entity 중 7,507개를 구조로 해석해 4,990개 canonical-SMILES 기록을 만들었으며, 3,212개 NCBI Gene ID와 6,487개 UniProt Protein을 확보했다. 결과는 독성이나 synergy의 증명이 아니라 후속 검증을 위한 후보와 가설이다.")
H("1. 연구 질문과 범위")
P("연구 질문은 다양한 화학물질이 함께 노출될 때 공통 분자 표적과 신호전달 경로가 신경독성 및 신경계·정신과적 이상반응 가설을 어떻게 연결하는가이다. INCB 물질은 reference class이며 전체 범위는 의약품과 CTD 신경독성 관련 Chemical을 포함한다. 목적은 공개자료의 식별자와 근거를 통합하되, 각 자료가 실제로 지지하는 주장과 지지하지 않는 주장을 구분하는 것이다.")
H("2. 데이터 수집과 데이터셋 구조")
P("전체 DB를 다운로드하지 않고 분석에 필요한 bounded extract를 CSV와 workbook-derived table로 저장했다. Chemical record에는 이름·CAS·MeSH·STITCH·PubChem·ChEMBL·InChI·InChIKey·SMILES가 포함된다. ChEMBL에는 molecule·mechanism·target·action, CTD에는 chemical–Gene/disease–Gene association, SIDER에는 drug–adverse-effect term, UniProt에는 Protein accession·Gene·organism·review status가 포함된다. KEGG에는 pathway catalogue·Gene membership·KGML relation·reaction, AOP-Wiki에는 MIE·KE·AO와 관계가 포함된다.")
P("주요 규모는 Chemical source entity 8,567개, CTD chemical–Gene 770행, ChEMBL mechanism 395행, KEGG membership 5,981행, SIDER adverse-effect 52,364행, AOP catalogue 145행과 unique AO 45개, ClinPGx 133행, LINCS 43행, GEO count 32,552행, GEO differential 18,131행, significant Gene 61행, Expression Atlas differential 7,606행, ClinicalTrials.gov 190행이다.")
T(["자료","Record 단위","규모","주요 역할"],[["Chemical sources","source chemical entity","8,567","구조·식별자 표준화"],["CTD","chemical–Gene edge","770","curated association"],["ChEMBL","mechanism record","395","target mechanism"],["KEGG","pathway–Gene membership","5,981","pathway context"],["SIDER","drug–adverse-effect row","52,364","clinical report"],["AOP-Wiki","catalogue rows","145; AO 45개","AOP context"],["ClinPGx","drug/Gene/variant summary","133","개인차 context"],["LINCS","signature metadata","43","perturbation context"],["GEO","count/differential rows","32,552 / 18,131","expression context"],["Expression Atlas","differential row","7,606","expression context"],["ClinicalTrials.gov","trial record","190","임상시험 context"]])
H("3. Chemical 표준화")
P("이름, CAS, MeSH, STITCH, PubChem CID, ChEMBL ID, InChI, InChIKey, source SMILES를 wide identifier table로 만들었다. 구조 해석 우선순위는 source 구조, PubChem CID, ChEMBL ID, InChIKey lookup, CAS lookup, name lookup 순서였다. 직접 name/CAS 문자열 매칭만으로는 salt, stereoisomer, tautomer, 약어와 표기 차이를 해결할 수 없으므로 최종 기준으로 사용하지 않았다.")
P("RDKit으로 구조를 파싱하고 salt/mixture는 largest fragment로 처리하되 fragment 수를 기록했다. Cleanup과 Uncharger를 적용하고 canonical isomeric SMILES를 생성했다. canonical SMILES가 최종 Chemical 분석키이며 InChIKey는 외부 cross-reference와 QA용, registry_id는 내부 추적용이다. 최종 audit에서 valid record 4,990개, missing/invalid SMILES 0개, 재계산 SMILES–InChIKey 불일치 0개였다.")
H("4. Gene 및 Protein 표준화")
P("Gene 분석키는 NCBI Gene ID이다. approved symbol과 alias는 표시용으로 보존하지만 symbol 유사성만으로 병합하지 않았다. Ensembl, HGNC, source ID는 crosswalk로 보존했다. Protein 분석키는 UniProt accession이며 NCBI Gene·Ensembl·RefSeq 연결은 공식 cross-reference가 있을 때만 승인했다. Gene–Protein은 one-to-many 관계와 isoform을 보존했다. 결과는 NCBI Gene ID 3,212개, UniProt accession 6,487개, 공식 cross-reference 확인 Protein 6,449개, 미매핑 38개이다.")
H("5. 충돌·우선순위·미매핑 처리")
P("source 구조와 공식 identifier join을 CAS/name lookup보다 우선했다. 충돌 record는 삭제하거나 평균하지 않고 provenance와 함께 보존했다. 동일 CAS와 동일 name 충돌을 따로 검사했고 공식 ID mapping을 symbol similarity보다 우선했다. 인간/비인간 자료를 자동 병합하지 않았으며 obsolete·merged·withdrawn·unresolved·unmapped 상태를 보존했다. Join 성공은 biological effect를 의미하지 않는다.")
H("6. Evidence layer의 정의와 이유")
P("evidence_layer는 외부 DB의 공통 공식 용어가 아니라, 서로 다른 자료의 주장을 혼동하지 않기 위해 만든 프로젝트 분석 schema이다. Direct chemical target mechanism, curated chemical–Gene, official Gene–Protein cross-reference, pathway context, AOP direct catalogue, clinical report, expression context, project hypothesis를 분리했다. ChEMBL assay, CTD association, pathway membership, AOP event, SIDER label, RNA expression은 서로 다른 근거이므로 동일하게 합치면 안 된다. Pathway membership은 activation이 아니고 clinical report는 causality가 아니며 RNA는 Protein activity가 아니다.")
H("7. Pathway·AOP·임상자료")
P("초기 KEGG pathway 후보는 35개였다. Primary 분석은 neurotransmission, synaptic plasticity, calcium signaling, glutathione/redox, apoptosis, MAPK를 강조하고 나머지는 supporting context로 보존했다. AOP-Wiki는 MIE → KE → AO 구조로 모델링했다. SIDER term은 suicidality, self-harm, depression, anxiety/panic, psychosis/hallucination, mania, aggression/impulsivity, CNS depression의 8개 category로 묶었지만 원문 term은 보존했다.")
H("8. 실제 연결성 평가")
P("chemical identifier–canonical SMILES, source identifier–official structure, chemical–Gene, chemical–Protein, Gene–Protein crosswalk, Gene–pathway membership, Gene/Protein–AOP context, chemical–clinical outcome의 8개 join을 평가했다. 각 join에는 mapping status, duplicate, unmapped, provenance, interpretation limit을 남겼다. Chemical–Protein은 ChEMBL target edge 1,129개와 CTD-derived Protein edge 462개를 만들었다. 수치는 database connectivity이지 biological effect size가 아니다.")
H("9. Co-exposure pair 생성·필터·ranking")
P("각 Chemical에 canonical SMILES, UniProt accession, NCBI Gene ID, native pathway ID, clinical outcome feature set을 만들었다. 최소 하나의 feature가 공유되는 unordered pair만 생성했다. Protein/Gene/pathway를 공유하는 pair를 primary mechanistic pair로 정의하고 clinical-only pair는 별도로 보존했다. ranking은 independent evidence layer 수, shared feature 수, chemical name alphabetical tie-break 순서였다. 이는 toxicity/synergy score가 아니다. Known-risk control은 Diazepam + oxycodone이며 complementary 후보는 Fentanyl + MDMA, Fentanyl + cocaine, Heroin + methylphenidate, Morphine + MDMA이다.")
H("10. 개인차 및 추가 분석")
P("ClinPGx 133개 summary는 drug–Gene–variant–phenotype response heterogeneity를 설명하는 보조 자료이다. Allele frequency는 개인 genotype이나 risk가 아니며 pharmacokinetic/efficacy annotation은 자동으로 neurotoxicity evidence가 아니다. LINCS 43개 signature, GEO와 Expression Atlas는 perturbation/expression context이다. Microarray와 RNA-seq는 pooled하지 않았고 RNA를 Protein activity로 해석하지 않았다. cBioPortal/TCGA 자료는 cancer cohort context, ClinicalTrials.gov는 intervention·population·design·outcome·results status를 확인하는 자료이며 직접 neural toxicity evidence가 아니다.")
H("11. 한계와 의의")
P("Database coverage는 불완전하고 species, tissue, assay, dose, time, curation이 다르다. Pathway membership은 activation이 아니고 clinical report는 causality가 아니며 shared target은 mixture synergy가 아니다. 본 연구는 dose, incidence, treatment efficacy, poisoning management를 추정하지 않는다. 의의는 heterogeneous public record를 official identifier로 연결하면서 evidence type, provenance, conflict, uncertainty를 보존한 점이다.")
H("12. 결론")
P("본 workflow는 다양한 Chemical exposure에서 공통 Protein, Gene, pathway, outcome context를 식별했다. 결과는 clinical conclusion이 아니라 문헌 검토와 후속 실험을 위한 testable hypothesis이며 data·script·evidence schema·table·figure를 repository에 보존했다.")
d.save(R/"FINAL_REPORT_KO_DETAILED.docx")
