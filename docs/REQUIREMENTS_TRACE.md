# Requirements Trace

| ID | Requirement | Implementing file/function | Test or evidence | Status | Fix applied |
|---|---|---|---|---|---|
| DATA-01 | Seven selected sheets yield 33,660 records | `config/dataset_config.yaml`; `dataset.py::preprocess` | `subset_counts.csv`; submission audit | Done | Exact source totals are preserved and reconciled. |
| DATA-02 | One artefact for every distinct catalogue key | `dataset.py::assign_identifiers`; `conversion.py::build_assertions` | reconciliation metrics; URI collision report | Done | Collision keys receive sheet-code and row suffixes. |
| DATA-03 | KKJ EPSG:2393 coordinates convert to WGS84 | `dataset.py::coordinate_pair` | coordinate registry and round-trip checks | Done | PyProj conversion plus regional and round-trip validation. |
| DATA-04 | String site IDs, TMM normalization and source constraints | `dataset.py::normalize_record` | preprocessing issues; pytest | Done | Museum, certainty, photo and municipality normalization is enforced. |
| DATA-05 | Pottery and all excluded sheets remain outside scope | `dataset_config.yaml`; `dataset.py::preprocess` | subset manifest; subset counts | Done | Scope is documented and checked against seven selected sheet names. |
| OWL-01 | Exactly 21 classes: 16 core and 5 defined | `ontology.py::build_schema` | submission audit; HermiT schema log | Done | Core and defined class inventory is checked. |
| OWL-02 | Period enumeration is Stone, Bronze and Iron Age | `ontology.py::build_schema` | OWL axioms and HermiT schema evidence | Done | The period enumeration and AllDifferent axiom are generated. |
| OWL-03 | Metal, complement, Iron Age Bronze and cardinality definitions | `ontology.py::build_schema` | OWL axioms; HermiT fixtures | Done | Beads remain unclassified; complement and cardinality are HermiT fixtures. |
| OWL-04 | Nine object properties with domains/ranges/characteristics | `ontology.py::OBJECT_PROPERTIES` | ontology inventory tests | Done | Functional and inverse-functional properties are preserved. |
| OWL-05 | Eight datatype properties and reused vocabularies | `ontology.py::DATA_PROPERTIES` | ontology inventory tests | Done | DCTerms identifier and geo lat/long parent properties are configured. |
| M3-01 | T-Box-only and combined OWL deliverables | `ontology.py::build_schema`, `serialize` | `ontology/aada_tbox.*`; sample serializations | Done | OWL and Turtle forms are generated from one RDF graph. |
| M3-02 | Manual sample covers all defined classes | `conversion.py::build_sample` | `data/samples/manual_sample.ttl`; HermiT verification | Done | Fifty-five reviewed HermiT expectations are checked. |
| RL-01 | OWL-RL closure adds 603,009 inferred triples | `reasoning.py::owlrl_run` | full OWL-RL closure and metrics | Done | Closure and inferred graphs are saved and audited. |
| HERM-01 | HermiT proves complement and cardinality behavior | `reasoning.py::hermit_run` | HermiT sample and fixture logs | Done | Positive, open-world and inconsistency fixtures are exported. |
| HERM-02 | Full-corpus HermiT realization | `reasoning.py::hermit_run` | full HermiT attempt log | Partial | The 10-minute workstation execution limit was reached; OWL-RL and sample HermiT remain valid evidence. |
| CQ-01 | CQ1-CQ8 execute in Python and match pandas | `querying.py::local_queries` | local query validation CSV | Done | All eight saved local query checks pass. |
| CQ-02 | CQ9-CQ11 federate external RDF sources | `linking.py::federation` | federation execution and result CSVs | Done | Live joins are saved; endpoint availability is labeled by timestamp. |
| CQ-03 | CQ2/CQ3 subset labels and CQ7 certainty scope | `queries/local/*.rq`; `querying.py` | local result CSVs | Done | Query headings and documentation identify selected-subset and certainty scope. |
| LINK-01 | Identity/exact-match predicate rules | `linking.py::reviewed_mapping` | reviewed link CSV; external links graph | Done | Municipalities and museums use sameAs; materials use exactMatch. |
| LINK-02 | 21 reviewed outbound links | `linking.py::link` | verified and unresolved CSVs | Done | Accepted and rejected identities are retained in a separate ledger. |
| LINK-03 | Exactly six material individuals | `conversion.py::build_assertions` | reconciliation and coverage evidence | Done | Stone, Amber, Bronze, Iron, Silver and Gold are generated. |
| LINK-04 | Dissolved municipalities are not falsely matched | `linking.py::batch_candidates` | unresolved links CSV | Done | Jalasjärvi and other merged-edge cases remain in manual review. |
| GRAPHDB-01 | GraphDB repository, import and SPARQL | `graphdb.py`; `graphdb/aada-repository.ttl` | GraphDB preflight/execution JSON | Partial | Repository and import runner are complete; no licensed runtime is reachable locally. |
| VIS-01 | Proposal-faithful T-Box and generated corpus figures | `visualization.py` | ten PNGs under `outputs/visualizations` | Done | Ten generated SVG/Python figures avoid hotlinked third-party assets. |
| DOC-01 | Attribution and dataset usage documentation | `README.md`; `docs/REFERENCES.md` | evidence and limitations documents | Done | Scientific Data, Zenodo, licence caveat and coursework use are recorded. |
| DOC-02 | Iron Age coverage caveat | `docs/LIMITATIONS.md` | limitations and scientific results | Done | Southern and digitization bias is explicitly documented. |
| DOC-03 | README reproduction instructions | `README.md` | command review | Done | Download, audit, conversion, reasoning and query commands are documented. |
| DOC-04 | Final reflection | `docs/REFLECTION.md` | reflection document | Done | Added a concise reflection covering outcomes and limitations. |
| AUD-01 | Machine-readable requirements status for the frontend | `submission_audit.py::requirements_status` | `outputs/audit/requirements_status.json` | Done | Submission audit emits a JSON status row for every requirement. |
