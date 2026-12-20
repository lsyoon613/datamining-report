# Identifier unification — key numbers (auto-generated)

## What was unified

* Source entities collected from five databases: **8,567**
  (CTD 4,772; SIDER 1,430;
  ChEMBL 1,642; PubChem 350;
  INCB narcotic/psychotropic list 373).
* Entities that reached a chemical structure: **7,507**
  (87.6%).
* Distinct compounds after de-duplication (InChIKey skeleton): **4,990**;
  distinct stereoisomers: **4,948**.
* Identifier records in the cross-walk table: **21,329**
  (CAS_RN 3,038, PubChem_CID 1,631, ChEMBL_ID 1,379, MeSH_ID 3,967, STITCH_flat_ID 1,418, InChI 4,948, InChIKey 4,948).

## Where the structures came from

| resolution route | entities |
|---|---|
| cas_lookup | 2,830 |
| id_join:PubChem_CID | 1,358 |
| name_lookup | 1,227 |
| id_join:ChEMBL | 1,181 |
| structure_from_source:SMILES | 911 |

## How much of the registry rests on which evidence

| evidence level | registry rows | share |
|---|---|---|
| explicit structure in source | 321 | 6.4% |
| identifier join | 1,904 | 38.2% |
| CAS registry lookup | 1,914 | 38.4% |
| name lookup | 851 | 17.1% |

A CAS RN is an authoritative registry number, so it is reported apart from a free-text name
lookup: only 17.1% of registry
rows depend on name matching alone.

## Cross-database convergence

* Structures reported by more than one database: **1,370**
  (27.5% of the registry).
* ChEMBL ∩ CTD: 650; SIDER ∩ CTD: 802;
  INCB ∩ CTD: 117; INCB ∩ SIDER: 48.

## Data-quality notes

* Same name mapped to different structures: 59 cases
  (kept as separate registry rows; list in `qa_conflicts.csv`).
* Same CAS RN mapped to different structures: 0.
* Tautomer key: 340 rows share a tautomer-normalised
  key, but only 9 registry rows were formed by uniting two
  *different* original skeletons, and all of them have identical molecular weight
  (max spread 0.0 Da) — e.g.
  Deferasirox, Dacarbazine, balsalazide, Olanzapine, Piroxicam.
* Unresolved entities by source: {'CTD': 805, 'ChEMBL': 210, 'INCB': 33, 'SIDER': 12}.
