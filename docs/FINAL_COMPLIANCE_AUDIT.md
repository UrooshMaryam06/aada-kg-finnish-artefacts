# Final compliance audit

**M3 passed the data, ontology, manual annotation, conversion and command-line HermiT checks.** Protégé Desktop 5.6.9 opened the sample. Interactive HermiT checks and screenshots remain pending. **M4 is partial under the proposal's acceptance criteria** until the GraphDB repository verification is completed. [Follow-up verification](FINAL_VERIFICATION_REPORT.md)

| Requirement | Proposal | Implementation and verification | Actual evidence | Status | Remaining action |
|---|---|---|---|---|---|
| Source and licensing | pp. 1–2 | Verify official archive by publisher checksum and scan source files | 9,668,813 bytes, Zenodo MD5 match, CRC pass, all three workbook hashes match. Dataset terms documented. | PASS | Clarify terms before uses beyond coursework |
| Catalogue scope | pp. 2–3 | Explicit sheet configuration, inventory and manifest | 47,935 source rows, 33,660 selected across seven sheets, all expected sheet counts match | PASS | — |
| Identity and provenance | pp. 5–6 | Normalize row ids, preserve source locators and validate unique keys | 33,660 catalogue artefact IRIs, 1,118 collision groups covering 3,261 rows, 1,127 shared photo IDs covering 3,298 rows | PASS | — |
| Coordinates | pp. 3, 6 | pyproj, region and round-trip checks, two Kyppi site references | 33,064 transformed, 596 without an accepted pair, both registry transforms within 1 m of published values | PASS | — |
| M3 schema | pp. 4–6 | OWL axioms, exact local inventories, RDF/XML and Turtle | 21 named classes, 9 local object properties, 8 local datatype properties, 237 schema triples | PASS | — |
| M3 hand sample | pp. 2, 6 | Curated Turtle, source annotation table, separate conversion output | 11 artefacts, six subclasses, three periods, 264 manual assertion triples | PASS | — |
| HermiT sample | p. 6 | OWLAPI profile, HermiT consistency, taxonomy, membership and fixtures | OWL 2 DL and consistent, zero unsatisfiable named classes, 55/55 sample checks agree | PASS | — |
| Optional full HermiT instance pass | Beyond p. 6 sample check | Attempt instance realization on full combined RDF/XML | Run exceeded configured time limit. Full CQ6 used HermiT schema classification. | OPTIONAL | Full instance realization remains unverified |
| Protégé and OntoGraf | p. 6 | Official Desktop load, command-line HermiT and demonstration checklist | Desktop 5.6.9 loaded the sample and listed the HermiT plug-in. GUI classification and screenshots are pending. | PARTIAL | Follow the Protégé demo checklist |
| M4 full RDF | p. 6 | Parse full assertion RDF/XML and combined RDF/XML and Turtle, validate core graph | 683,821 assertion triples, 684,058 combined triples, graph QA checks passed | PASS | — |
| OWL RL | p. 6 | Compare asserted graph, closure and identity | 1,287,067 closure triples, 603,009 inferred, 437.47 seconds, zero nonreflexive sameAs | PASS | — |
| External linking | pp. 5–6 | Reviewed identity and concept links, municipality discovery | 21 verified outbound triples, 391 local entities unlinked, 311 municipality candidate rows awaiting review | PASS | Review more historical and institutional identities as coverage permits |
| Eight local queries | pp. 3–4, 6 | RDFLib plus independent pandas checks, HermiT-backed CQ6 | Eight full-data checks pass and eight queries executed on the sample | PASS | Repeat in GraphDB |
| Three federated questions | pp. 3–4, 6 | Standalone SERVICE files and online Python bind joins | 27 Wikidata population rows, 2 museum rows, 6 DBpedia descriptions. Follow-up dated Wikidata results reproduced the population snapshot. | PARTIAL | Execute the SERVICE files on GraphDB |
| GraphDB Free | p. 6 | Dedicated repository templates, named graph imports, evidence runner and endpoint check | Initial localhost:7200 connection refused. See the GraphDB execution report for installation and execution evidence. | BLOCKED | Reach a licensed local GraphDB server and run the repository workflow |
| Visualizations and viva | pp. 4, 6 | Reproducible figures and guide | Ten reviewed figures, line-by-line query guide, 48 viva questions and ten-minute script | PASS | — |
| Automated testing and reproduction | p. 6 and master instructions | pytest, staged workflow and checked commands | 37 tests passed using Python 3.13.7 | PASS | Verify licensed GraphDB setup when available |
| Bonus frontend | p. 6 | Optional after core completion | Deferred while GraphDB remains incomplete | OPTIONAL | Revisit after GraphDB verification |

Operational evidence

- [Archive manifest](../outputs/statistics/archive_manifest.json) and [subset counts](../outputs/statistics/subset_counts.csv)
- [Graph reconciliation](../outputs/statistics/reconciliation.json) and [full validation](../outputs/validation/full_validation.json)
- [HermiT sample](../outputs/reasoning/hermit_sample_metrics.json) and [OWL RL full graph](../outputs/reasoning/owlrl_full_metrics.json)
- [Local SPARQL](../outputs/query_results/full/query_validation.csv), [federated Python results](../outputs/query_results/federation/execution.json), and [GraphDB preflight](../outputs/query_results/graphdb/execution.json)
- [External link coverage](../data/external/coverage.json), [figures](../outputs/visualizations/), and [viva preparation](VIVA_PREPARATION.md)
- [Automated test log](../evidence/verification/pytest.log)
- [Current GraphDB execution report](GRAPHDB_EXECUTION_REPORT.md) and [ten-minute demonstration](FINAL_DEMO_SCRIPT.md)
