# 05 · Diverse chemical exposure scope

The project is not restricted to psychoactive drugs. INCB substances remain a reference class, while medicines, CTD neurotoxicity-relevant chemicals, toxicity-annotation candidates, and unclassified exposures are retained as separate source-derived classes.

The classification is conservative: it records why a substance entered a class and does not infer that source presence proves toxicity. `specific_class` separates source-confirmed INCB substances from keyword candidates such as pesticide, food-additive, cosmetic, environmental, and natural-product candidates. Keyword candidates are explicitly marked `candidate_requires_verification`; they are not treated as confirmed classes until a source record or curated literature supports them.

Outputs:

- `outputs/chemical_scope_classification.csv`
- `outputs/scope_metrics.json`

The analysis will compare classes through shared proteins, genes, mechanistic pathways, AOP events, and clinical adverse-event categories rather than treating all chemicals as one homogeneous population.
