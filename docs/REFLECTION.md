# Project Reflection

## What worked

The project turns a large catalogue into a reproducible RDF pipeline. The most effective choices were stable artefact keys, explicit source reconciliation, separate asserted and inferred graphs, and independent pandas checks for the competency questions.

## Scientific and engineering tradeoffs

The selected seven-sheet subset favors the Stone Age and does not claim to represent every Finnish archaeological object. Source IDs are retained rather than assumed to identify distinct physical artefacts. Historical municipality names are kept separate from current names so identity review is explicit.

OWL-RL provides broad rule closure efficiently, while HermiT provides complete OWL 2 DL checks on the sample and semantic fixtures. This was preferable to treating OWL-RL closure as complete OWL 2 DL reasoning.

## Remaining limitations

Full HermiT realization exceeded the workstation execution limit. GraphDB accepts the repository and import procedures but requires a reachable licensed runtime. Protégé GUI evidence was captured for the sample and inconsistency fixture; it does not replace full-dataset HermiT realization. Live federation outputs depend on external endpoint availability.

## Lessons

The work showed that data normalization and URI reconciliation are at least as important as ontology modeling. Honest cached evidence, frozen hashes and explicit partial badges are necessary when interactive tools or external services are unavailable.

The Protégé work showed me why asserted and inferred views should be compared. HermiT placed Stone Tool under Non Metal Artefact and inferred Iron Age Bronze Artefact and Photographed Artefact for KM_21965_1, while the Bead example did not acquire a Non Metal type. The inconsistency fixture also showed how disjoint classes can expose a conflict. These checks were useful evidence for the sample, but they do not establish full-dataset HermiT realization. The modelling kept source IDs without assuming each represents a distinct physical artefact, and separated historical municipality names from current names to make identity review explicit. OWL-RL gave scalable rule closure but not complete OWL 2 DL reasoning; HermiT provided stronger checks on the sample and fixtures, not the full dataset.

## GraphDB — Emaan and Uroosh

Emaan and Uroosh used the bundled GraphDB Free/server 9.8.1 Workbench (not GraphDB Desktop) to load and query the `aada` repository with the project's OWL2-RL ruleset. Workbench reported 2,045,987 total statements (684,100 explicit and 1,361,887 inferred); the explicit inputs comprised 684,058 asserted triples, 21 reviewed external links, and 21 HermiT taxonomy triples. The project runner returned 76 CQ2 rows, 41 CQ3 rows, and 33,660 CQ6 classifications, each matching the independent pandas results; its checks found no non-reflexive local `owl:sameAs` pairs or explicit `foundAt`, `heldBy`, or `hasPhoto` conflicts. GraphDB's OWL2-RL inference is distinct from the explicitly imported graphs and from stronger HermiT reasoning: the HermiT taxonomy was imported as schema data, and HermiT was not run in GraphDB. Workbench displayed only the first 1,000 CQ6 rows (at least 1,001), while the project runner recorded all 33,660. An earlier GraphDB 9.8.1 REST initialization attempt returned HTTP 500, so the repository was created in Workbench in an isolated data directory before using the project runner to import and query it; live federated CQ9/CQ10 requests returned HTTP 500 because of Wikimedia's robot policy.
