# 04 · Mechanistic pathway visualization

This experiment converts KEGG pathway `entries` and `relations` into a structured graph. It is not limited to pathway membership: relation subtype, direction, node type, compound entries, and terminal genes are retained. The resulting graph can later be joined to chemical targets and AOP MIE/KE/AO events.

Selected first-pass pathways: dopaminergic, serotonergic, GABAergic, glutamatergic, cholinergic synapse, synaptic vesicle cycle, long-term potentiation, and calcium signaling.

Outputs include `mechanistic_nodes.csv`, `mechanistic_edges.csv`, `terminal_gene_roles.csv`, and one PNG per selected pathway. PNGs are visualization products; CSVs are the reproducible analysis layer.

`figures/textbook_schematic/` contains a second visualization style closer to a biochemical textbook: membrane compartment, receptor/messenger/signaling/gene layers, directional KEGG relations, and terminal-gene annotation. The earlier force-directed graphs are retained as exploratory network views.

`figures/clean_textbook_schematic/` is the restrained report version: duplicate labels, missing labels, and unselected endpoints are removed; each layer is capped and edges are drawn only between retained nodes.

`03_filter_primary.py` applies deterministic inclusion gates rather than an arbitrary composite score. A Gene is primary if it has direct chemical evidence or disease-gene evidence within a selected pathway; pathway membership alone is insufficient. It also writes `gene_filter_decisions.csv`, `primary_pathway_genes.csv`, `compound_role_classification.csv`, and `primary_filter_metrics.json`.
