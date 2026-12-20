# Data-source descriptions and references

The final report must explain what each database measures and must not describe
all databases as interchangeable.

| Resource | Main unit | Use in this project | Key limitation |
|---|---|---|---|
| PubChem | chemical compound/CID/structure | identity and structure retrieval | identity does not establish toxicity |
| ChEMBL | molecule, target, mechanism, assay | target/mechanism context | assay conditions and target scope vary |
| CTD | curated chemical–Gene/disease association | chemical–Gene evidence | curated association is not always direct binding |
| SIDER | drug–reported adverse-effect term | clinical adverse-event layer | label/report association is not causal proof |
| UniProt | Protein record/accession | official Protein identity and cross-references | Protein annotation is not activity evidence |
| KEGG | pathway map, relation, reaction, Gene | mechanistic and pathway context | membership is not chemical activation |
| Reactome | reaction/event/physical entity | additional mechanistic context | pathway scope and granularity differ |
| WikiPathways | community pathway | supplementary pathway context | curation and coverage vary |
| AOP-Wiki | MIE/KE/AO and KER | adverse-outcome mechanism catalogue | an AOP is not proof a chemical triggers it |
| ClinPGx | drug–Gene–variant annotation | individual-response context | annotation scope is drug/variant-specific |
| LINCS/Expression Atlas/GEO | perturbation or expression measurement | molecular context | RNA signal is not Protein activity or toxicity |
| ClinicalTrials.gov | registered study | human-study design/outcome context | registration or completion is not a positive result |

## Reference list to expand in the final report

Use the official database documentation and current releases for PubChem,
ChEMBL, CTD, SIDER, UniProt, KEGG, Reactome, WikiPathways, AOP-Wiki, ClinPGx,
LINCS, GEO/Expression Atlas, and ClinicalTrials.gov. Also cite the following
foundational papers:

- Kim S. et al. PubChem 2023 update. *Nucleic Acids Research*.
- Mendez D. et al. ChEMBL: towards direct deposition of bioassay data.
  *Nucleic Acids Research*.
- Davis A.P. et al. The Comparative Toxicogenomics Database. *Nucleic Acids Research*.
- Kuhn M. et al. The SIDER database of drugs and side effects. *Database*.
- The UniProt Consortium. UniProt: the Universal Protein Knowledgebase.
  *Nucleic Acids Research*.
- Kanehisa M. et al. KEGG: integrating viruses and cellular organisms.
  *Nucleic Acids Research*.
- Fabregat A. et al. The Reactome pathway knowledgebase. *Nucleic Acids Research*.
- Vinken M. et al. The adverse outcome pathway framework. Use the cited AOP
  framework paper and AOP-Wiki documentation.

The final bibliography must include access dates and URLs for web resources,
and the exact database release or retrieval snapshot when available.
