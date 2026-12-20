# Project status

## Frontend and requirements audit

The frontend is redesigned as a zero-build single-page museum interface with separate CSS and JavaScript modules. It provides overview, timeline, paginated artefact explorer, offline SVG map, ontology, reasoning, query console, linking, provenance and compliance views.

The submission audit now writes `outputs/audit/requirements_status.json`. The latest machine-readable audit reports 18 Done, 2 Partial and 0 Missing rows. The two partial rows are full-corpus HermiT realization and live GraphDB execution. Neither can be represented as a successful run on this workstation without the runtime evidence.

## Follow-up verification

All 11 baseline ontology and RDF hashes matched. A fresh workbook scan, RDF serialization check, full OWL RL evidence check, and all eight independent local-query checks passed. The new HermiT probes confirmed the difference between unknown and explicitly negative facts, and caught an inconsistent collapsed-period fixture. The complete automated suite passed 37 tests. The verified source findings, ten-minute demo, line-by-line query walk-through and expanded viva guide are finalized.

Live Wikidata rechecks reproduced the six municipalities and 27 dated population statements. DBpedia resource review confirmed the cached material descriptions while SPARQL endpoint retries timed out. Protégé Desktop loaded the sample and detected the HermiT plug-in. Interactive classification and screenshots remain pending. See the [GraphDB execution report](docs/GRAPHDB_EXECUTION_REPORT.md) for the local repository commissioning evidence.

## Phase zero and source

Read the full six-page proposal and checked Figure 1. Audited the supplied workspace, Windows runtime and all 27 workbook worksheets. The publisher v1 mirror ZIP matched the Zenodo MD5; all three supplied workbooks matched the archive. Selected 33,660 records exactly as proposed from 47,935 catalogue rows. The archive, workbook and column audits are reproducible with `download`, `audit` and `preprocess`.

## M3

Generated schema, hand-annotated sample, and automated sample in RDF/XML and Turtle. HermiT validated OWL 2 DL and consistency, with 55 of 55 expected checks and zero unsatisfiable named classes. Isolated fixtures demonstrate positive inference, open-world absence, and inconsistency. Protégé GUI verification is pending. Reproduce with `build-ontology`, `build-sample`, `reason` and `reason --hermit-jar ...`.

## M4

Full conversion reconciles 33,660 distinct catalogue IRIs and 684,058 combined triples. OWL RL added 603,009 triples and introduced no nonreflexive owl:sameAs. All eight local queries pass against normalized pandas results. Python completed three live endpoint joins and saved 27, 2 and 6 rows for CQ9–CQ11. The external graph carries 21 verified links. Ten figures were rendered and 28 tests passed. Full HermiT instance realization exceeded its execution limit. CQ6 uses the HermiT schema hierarchy, and the 11-artefact sample has direct HermiT membership evidence.

GraphDB preflight refused the connection. The repository template, import procedure and SPARQLWrapper execution path are ready for a licensed local GraphDB runtime. M4 remains partial under the proposal's GraphDB acceptance criterion. See [final compliance audit](docs/FINAL_COMPLIANCE_AUDIT.md).
