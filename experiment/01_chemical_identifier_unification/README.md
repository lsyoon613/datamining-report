# 01 · Chemical identifier unification

목적: 통합데이터(`Chemical.xlsx`)에 흩어져 있는 화학물질 식별자(MeSH ID, CAS RN, STITCH ID,
PubChem CID, ChEMBL ID, 이름, InChI/InChIKey/SMILES)를 **하나의 구조(SMILES + InChIKey)** 로
통합한다. 이후 단계(유전자/단백질/패스웨이 연결, 혼합독성 네트워크)는 공식 구조 식별자인
`inchikey_skeleton`을 화학물질 분석 키로 사용한다. `registry_id`는 내부 추적·파일 간
연결을 위한 관리용 키이며 분석의 생물학적 식별자로 사용하지 않는다.

## 결과 요약

| 단계 | 수치 |
|---|---|
| 소스 개체(DB별 1행) | **8,567** |
| 구조 해석 성공 | **7,507 (87.6%)** |
| 해석 실패 | 1,060 |
| 화학물질 registry (골격 기준) | **4,709** |
| 입체이성질체 변형 (전체 InChIKey) | 4,948 |
| 식별자 → registry 매핑 행 | 20,851 |
| 2개 이상 DB가 공유하는 구조 | 1,443 (30.6%) |
| tautomer 정규화로 합쳐진 구조 | 340 |
| 동일 CAS·상이 구조 충돌 | **0** |
| 동일 이름·상이 구조 충돌 | 59 |

DB별 커버리지와 그림·표는 `outputs/tables/`, `figures/` 참조.

## 산출물

| 파일 | 내용 |
|---|---|
| `outputs/01_identifier_records.csv` | 소스별 화학물질 1행 = 1개체(8,567행). 보유 식별자를 모두 wide 형태로 유지 |
| `outputs/02_resolution.csv` | 개체별 구조 해석 결과 + 사용된 해석 경로(`resolution_method`) + 계산된 descriptor |
| `outputs/chemical_registry.csv` | **최종 화학물질 registry** 1행 = 1개 구조(InChIKey skeleton 기준) |
| `outputs/structure_variants.csv` | 입체이성질체 단위(전체 InChIKey) 기록 |
| `outputs/identifier_xwalk.csv` | 식별자(namespace, identifier) → `registry_id` + SMILES + InChIKey |
| `outputs/unresolved_identifiers.csv` | 구조를 찾지 못한 개체(추후 수동 확인용) |
| `outputs/qa_conflicts.csv` | 이름/CAS 충돌(같은 이름·CAS가 서로 다른 구조로 매핑된 경우) |
| `outputs/qa_cross_db_overlap.csv` | DB 간 공유 구조 수(5×5) |
| `outputs/qa_metrics.json` | 커버리지·중복제거·해석경로 요약 지표 |
| `outputs/smiles_standardization_audit.json` | 최종 SMILES 재변환 검증 결과 |
| `outputs/tables/table1~5*.csv` | 보고서용 표(소스 커버리지, 해석 경로, DB 중복, 통합 예시, 대표 물질 식별자) |
| `outputs/RESULTS_SUMMARY.md` | 위 수치를 문장으로 정리한 자동 요약(보고서 초안용) |
| `figures/fig01~05*.png` | 보고서용 그림 5종 |

## 처리 흐름

1. `scripts/prepare_data_extracts.py` — `통합데이터/Chemical.xlsx`에서 필요한 시트만
   `data/01_chemical/*.csv`로 추출(원본 워크북 없이도 재현 가능).
2. `scripts/01_extract_identifiers.py` — 소스별 개체 단위로 식별자 묶음 생성.
3. `scripts/02_resolve_identifiers.py` — 아래 cascade로 구조 해석, HTTP 응답은
   `experiment/_cache/http_cache.sqlite`에 캐시(재실행 시 네트워크 호출 없음).
4. `scripts/03_build_registry.py` — InChIKey 기준 중복 제거, registry / xwalk / QA 산출.
5. `scripts/04_figures.py` — matplotlib 그림 생성.
6. `scripts/05_summary_tables.py` — 보고서용 표와 `RESULTS_SUMMARY.md` 생성.
7. `scripts/06_finalize_smiles.py` — 모든 저장 SMILES를 다시 `SMILES → Mol → canonical
   isomeric SMILES`로 변환하고 `smiles_standardization_audit.json`에 변경/실패/중복을 기록.

### 구조 해석 cascade (`resolution_method`)

```
structure_from_source:SMILES → structure_from_source:InChI   (워크북에 이미 있는 구조)      911
→ id_join:PubChem_CID / id_join:ChEMBL                       (식별자 → 구조 직접 조회)  1,358 / 1,181
→ inchikey_join:local_index / inchikey_lookup                (InChIKey 조회)
→ cas_lookup → name_lookup                                   (PubChem name 엔드포인트) 2,830 / 1,227
```

우선순위가 높은 경로일수록 사람이 검증한 구조에 가깝다. 그래서 `resolution_method`를
버리지 않고 남겨 두고, 이후 분석에서 **근거 수준(`structure_evidence`)** 으로 요약한다
(experimental/curated structure → identifier join → name/CAS lookup).

### 정규화 규칙

- RDKit 파싱 후 **최대 fragment만 유지**(염/혼합물 → 모화합물), 원래 fragment 수는 `n_fragments_input`에 기록.
- `rdMolStandardize.Cleanup` → `Uncharger`(중성화) 순으로 정규화하고, **구조를 바꾸는 tautomer
  재작성은 저장 구조에는 적용하지 않는다**(tautomerization이 tautomer site 옆 입체중심을 지워
  `LJISPDSOSA` 같은 올바른 stereo layer가 사라지는 문제 때문).
- 저장 필드: 정식 SMILES(isomeric), connectivity SMILES, InChI, InChIKey, 분자식, MW, cLogP,
  TPSA, HBD/HBA, 회전결합, 고리 수, Fsp3, 입체중심 수(`n_stereo_centers`), **정의된 입체중심 수
  (`n_defined_stereo`)**, formal charge.

### 두 개의 키: `inchikey_skeleton` vs `merge_key`

| 필드 | 정의 | 쓰임 |
|---|---|---|
| `inchikey` | 전체 InChIKey (27자) | 입체이성질체 단위 식별 |
| `inchikey_skeleton` | 앞 14자 (골격) | "constitution" 단위; 입체만 다른 기록은 같은 물질로 본다 |
| `merge_key` | tautomer-insensitive 키 | 중복 제거(registry 행 생성) 기준 |
| `merge_skeleton` | `merge_key`의 앞 14자 | registry 그룹화 실제 키 |

`merge_key`는 저장 구조를 건드리지 않고 **복사본에만** RDKit `TautomerEnumerator`를 적용해
만든다. 다만 tautomer화가 (a) 고리 수를 바꾸거나 (b) 정의된 입체중심을 줄이면 신뢰할 수
없으므로, 그 경우 `merge_key = inchikey`로 되돌린다(fallback). 이 규칙 덕분에 olanzapine처럼
DB마다 tautomer로 다르게 기록된 물질이 1행으로 합쳐지고, 동시에 cocaine/nicotine 등의
stereo layer는 원형 그대로 보존된다. 합쳐진 340건은 `n_tautomer_normalised`로 추적한다.

### 대표 구조 선택 규칙

registry 1행에는 여러 소스 기록이 모인다. 대표 구조는 아래 순서로 고른다.

1. `n_defined_stereo` 내림차순 — 입체가 가장 완전하게 지정된 기록
2. `resolution_method`가 `structure_from_source*`인 기록 우선 — 워크북에 실험/큐레이션 구조가 있던 경우
3. heavy atom 수 내림차순 → `n_stereo_centers` 내림차순

`n_stereo_centers`(정의+미정의)만으로 정렬하면 입체가 일부만 지정된 flat SMILES가 대표가 되어
cocaine이 `ZPUCINDJJBIVPJ-…`(부분 지정)로 잡히는 문제가 있었다. `n_defined_stereo` 기준으로
바꾼 뒤 cocaine은 표준값 `ZPUCINDJVBIVPJ-LJISPDSOSA-N`으로 복원되었다.

## 재현 방법

```bash
python scripts/prepare_data_extracts.py          # 1회, 워크북 → data/
cd experiment/01_chemical_identifier_unification/scripts
python 01_extract_identifiers.py
python 02_resolve_identifiers.py                 # 캐시 없으면 최초 1회 20~30분
python 03_build_registry.py
python 04_figures.py
python 05_summary_tables.py
python 06_finalize_smiles.py
```

## 주의

- PubChem/ChEMBL 응답은 시점에 따라 달라질 수 있다. 캐시(`experiment/_cache`)를 지우면
  최신 응답으로 재해석되며, 소수 개체의 결과가 바뀔 수 있다.
- CTD는 CAS RN이 없는 개체가 39%이고 이름이 체계명인 경우가 많아 name lookup 실패율이
  상대적으로 높다(83.1%). 실패 개체는 `unresolved_identifiers.csv`에 남는다.
- ChEMBL 1,642개 중 1,391개는 워크북에 ID만 있고 구조/이름이 없어 API에서 구조를 가져왔다
  (`id_join:ChEMBL`). 이 중 210개는 단백질/항체 등 **구조가 정의되지 않는 biotherapeutic**이라
  해석 불가로 남는다.
- INCB 미해석 33건은 대마초·코카엽·아편 같은 **식물 재료**와 전구체 코드라서 분자 구조가
  존재하지 않는다. 오류가 아니라 데이터의 성격이며, 보고서에서 별도 서술한다.
- 이름 기반 매칭(`name_lookup`)은 염/유리염기 혼동 가능성이 있어 `resolution_method`로 구분해 두었다.
- 당류 일부가 open-chain으로 남는 것은 PubChem 레코드 자체가 open-chain이기 때문이며,
  우리 정규화 코드의 문제가 아니다.
