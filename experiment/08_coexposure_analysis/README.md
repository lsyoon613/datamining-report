# 08 · Co-exposure candidate analysis

Pairs are generated only when two chemicals share at least one official protein, gene, pathway membership, or clinical adverse-event category. Shared features are evidence of convergence, not proof of synergy or causality.

Outputs:

- `outputs/coexposure_candidate_pairs.csv`: one row per candidate chemical pair.
- `outputs/coexposure_primary_pairs.csv`: mechanistic primary candidates with at least one shared protein, gene, or pathway.
- `outputs/coexposure_clinical_only_pairs.csv`: secondary clinical-report convergence; not a mechanistic claim.
- `outputs/coexposure_pair_evidence.csv`: shared feature details by evidence layer.
- `outputs/coexposure_metrics.json`: pair counts and provenance.

The analysis key is canonical SMILES. Names and internal registry fields are labels/provenance only.
