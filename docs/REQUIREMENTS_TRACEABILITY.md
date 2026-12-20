# Requirements traceability

| ID | Proposal | Implementation | Verification | Status | Evidence | Remaining limitation |
|---|---|---|---|---|---|---|
| R01 | pp. 1–2 domain and non-RDF evidence | PROPOSAL_ANALYSIS.md | Proposal, version-specific Zenodo record and publisher repository | PASS | Dataset audit and archive manifest | Scope of current discovery is the surveyed sources |
| R02 | p. 2 source distribution and attribution | acquisition.py | Archive MD5, CRC, SHA-256 and source comparison | PASS | archive_manifest.json and workbook_comparison.json | Record usage text and proposed license badge differ |
| R03 | pp. 2–3 seven-sheet scope and data quality | dataset.py and dataset_config.yaml | Full inventory, exact record totals, string and missingness tests | PASS | dataset_inventory.csv, subset_manifest.csv, pytest | Source duplicates are retained as separate catalogue rows |
| R04 | pp. 3, 6 KKJ conversion | dataset.py | Numeric, regional, round-trip and Kyppi checks | PASS | coordinate_registry_check.csv and coordinate_conversion.json | Source locations can differ from current registry centres |
| R05 | pp. 4–5 conceptual model and vocabulary | ontology.py | Unit inventories, OWL restriction tests, OWLAPI DL profile | PASS | aada_tbox.owl and hermit_schema.log | Namespace resolution pending |
| R06 | pp. 2, 6 M3 annotations and initial conversion | manual_sample.ttl, sample_annotations.csv and conversion.py | Source comparison and serialization checks | PASS | aada_sample.owl and aada_sample_auto.owl | One proposed catalogue example was absent from v1 |
| R07 | pp. 5–6 M3 consistency and OWL entailments | HermitEvidence.java and reasoning.py | Profile, consistency, satisfiability, fixture runs | PASS | hermit_sample.log and hermit_sample_verification.csv | Protégé GUI verification pending |
| R08 | p. 6 URI and full graph | dataset.py and conversion.py | Collision accounting and source-to-RDF reconciliation | PASS | reconciliation.json and full_validation.json | Missing centroids and municipality conflicts are recorded |
| R09 | pp. 5–6 Wikidata and DBpedia interoperability | linking.py and link_review.csv | Authoritative item review and live municipality batch | PASS | coverage.json, verified_links.csv and batch candidates | 391 local entities have no reviewed outbound link |
| R10 | pp. 3–4 and 6 CQ1–8 | queries/local and querying.py | Full independent pandas checks and sample execution | PASS | query_validation.csv and competency coverage | Scoped query outputs reflect only selected source data |
| R11 | pp. 3–4 and 6 CQ9–11 | queries/federated and linking.py | Live remote calls and source-identity joins through Python | PASS | federation execution report and result CSVs | GraphDB SERVICE execution pending |
| R12 | p. 6 code reasoning | reasoning.py | Full measured OWL RL closure and sameAs audit | PASS | owlrl_full_metrics.json | Rules do not materialize all OWL 2 DL class expressions |
| R13 | p. 6 GraphDB Free and two execution paths | graphdb/, graphdb.py and GRAPHDB_SETUP.md | Endpoint preflight, separate named graph imports, timed query evidence and source comparison | BLOCKED | GRAPHDB_EXECUTION_REPORT.md | Requires a reachable licensed GraphDB runtime |
| R14 | pp. 4, 6 diagrams and reflection | visualization.py and docs/ | Ten rendered PNGs, corpus limitations and viva guide | PASS | outputs/visualizations and LIMITATIONS.md | OntoGraf alternative is programmatic |
| R15 | p. 6 optional search application | Optional scope | After completion of GraphDB verification | OPTIONAL | — | Bonus scope |
