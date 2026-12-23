# A Reproducible Knowledge Graph for Finnish Archaeological Artefacts

**Uroosh Maryam, Emaan Fatima, and Mazhar Guftar**

AI311 Knowledge Representation and Problem Solving, Team 6

## Abstract

The Archaeological Artefact Database of Finland (AADA) brings together catalogued prehistoric artefacts, find locations, chronology, collections, and photographic references. This project transforms a scoped subset into a reproducible RDF knowledge graph using OWL and SPARQL. Seven catalogue worksheets contribute 33,660 records. The ontology contains 21 classes, nine object properties, and eight datatype properties; the asserted graph contains 684,058 triples. A separate OWL-RL run produced a closure of 1,287,067 triples, while sample HermiT checks matched all 55 recorded semantic expectations. GraphDB Free/server 9.8.1 returned 76 CQ2 rows, 41 CQ3 rows, and 33,660 CQ6 classifications, all matching independent pandas comparisons. Its Workbench dashboard reported 2,045,987 statements: 684,100 explicit and 1,361,887 inferred. These repository counts are kept distinct from the separate OWL-RL closure. The results demonstrate the value and limitations of knowledge-graph integration, including source coverage, missing values, open-world semantics, reasoning scalability, and endpoint availability.

**Index Terms—** Archaeological data, knowledge graphs, RDF, OWL, SPARQL, reasoning, data integration, AADA.

## I. Introduction

Archaeological catalogues distribute related information across records and spreadsheets: an artefact may have an identifier, type, material, period, find site, museum, and photograph reference. Queries connecting these concepts require joins and consistent identifiers. AADA provides a detailed resource covering Finnish prehistoric artefacts and typological identifications [1], [2], making it a useful knowledge-representation case.

This project builds an RDF knowledge graph from seven selected catalogue sheets rather than attempting to ingest the full AADA collection. The selected sheets contain Stone Age stone and amber artefacts, Bronze Age bronze objects, and Iron Age bronze, iron, silver, and bead records. The project’s intent is not to estimate the full archaeological population or to replace the source database. It is to preserve selected catalogue statements in a structured graph, connect them to a domain ontology, and evaluate whether reusable semantic queries can answer competency questions over the integrated data.

The workflow verifies the source archive, preprocesses selected worksheets, assigns resource identifiers, generates and validates RDF, applies ontology reasoning, and executes local and federated queries. It preserves asserted statements separately from reasoning outputs and compares query results with independent calculations. Correct results on a curated subset do not establish representativeness, and a rule closure is not equivalent to full description-logic consistency checking and realization.

The report addresses four questions:

1. How can the selected AADA records be transformed into an auditable graph without losing catalogue provenance or confusing references with real-world identity?
2. Which archaeological concepts and logical axioms are useful for representing artefacts, materials, periods, sites, and collections?
3. Do graph queries answer selected competency questions consistently with independent calculations over the source records?
4. What do the project’s OWL-RL, HermiT, and GraphDB results demonstrate, and what remains beyond their scope?

The following sections describe the data, ontology, queries, results, reasoning experiments, and limitations.

## II. Background

### A. RDF and OWL

RDF represents information as subject–predicate–object triples, and datasets can organize multiple named graphs [3]. An artefact resource can connect to a site through `foundAt`, a period through `hasPhase`, and a museum through `heldBy`. Stable IRIs make these entities addressable across graphs.

OWL adds classes, properties, individuals, and logical axioms [4]. Class definitions, disjointness, property characteristics, and restrictions can entail classifications. Under its open-world assumption, absence of a triple does not establish falsity. A missing `foundAt` relationship may indicate incomplete source data rather than an artefact with no find site.

OWL 2 profiles trade expressive power for computational characteristics. OWL 2 RL supports rule-based reasoning over a constrained fragment [5]. The project uses OWL-RL for materialization and HermiT separately for OWL 2 DL checks on a sample and semantic fixtures. The former records supported rule consequences; the latter can test consistency and entailments for richer sample axioms.

### B. SPARQL and competency questions

SPARQL is the W3C query language for RDF graphs [6], supporting graph patterns, property paths, grouping, aggregation, and filtering. These operations express questions such as which sites span multiple periods or how many artefacts each museum holds per period.

SPARQL’s `SERVICE` extension permits federated queries [7]. The project also implements Python bind joins against Wikidata and DBpedia. Unlike fixed local queries, live federation depends on endpoint access and evolving external data.

## III. Data and Method

### A. Dataset scope and source reconciliation

The AADA v1 archive was checked against its publisher’s version record and checksum, and ZIP integrity was verified before extraction. The workbook inventory includes 25 catalogue sheets with 47,935 rows plus chronology lookups. The graph selects seven sheets; their row counts reconcile exactly to 33,660 records and unique artefact identifiers.

**TABLE I — SELECTED AADA SHEETS**

| Period | Catalogue sheet | Records |
|---|---|---:|
| Stone Age | `SA_stone` | 29,126 |
| Stone Age | `SA_amber` | 1,016 |
| Bronze Age | `BA bronze artefacts` | 167 |
| Iron Age | `IA bronze` | 877 |
| Iron Age | `IA iron` | 1,399 |
| Iron Age | `IA silver` | 83 |
| Iron Age | `IA beads` | 992 |
| **Total** | **7 selected sheets** | **33,660** |

The subset contains 30,142 Stone Age, 167 Bronze Age, and 3,351 Iron Age records. Almost nine tenths are Stone Age, a feature of this worksheet selection, not evidence of archaeological abundance. Pottery and other AADA catalogues are excluded.

### B. Preprocessing, identity, and provenance

The pipeline audits workbooks, normalizes fields, transforms available Finnish KKJ coordinates to WGS84, and records source sheet and row provenance. Each selected row receives a distinct artefact IRI; collision suffixes prevent ambiguous catalogue keys from silently merging records.

All selected rows have a photo-reference ID, but this does not verify image availability. Photograph references are artefact-specific nodes; repeated source photo-ID values do not automatically identify the same OWL individual. There are 31,489 distinct photo-ID values across 33,660 reference nodes. Accession numbers remain strings to preserve source formatting.

Coordinate conversion yielded 33,064 usable pairs; 596 rows lacked a plausible complete pair. Round-trip checks validate the transformation, not archaeological positional accuracy. Site aggregation exposed coordinate and municipality conflicts; alternatives were retained while conflicting coordinates or links were withheld. Another 166 artefacts lack a usable site ID and 20 lack a museum signum.

### C. RDF construction and validation

The conversion generates a T-Box and catalogue A-Box in RDF/XML and Turtle. Validation checks source reconciliation, serialization consistency, expected class/property use, and generated IRIs. The full record reports 33,660 artefacts, 684,058 combined asserted triples, no missing or unexpected IRIs, and successful property checks.

The A-Box contains 683,821 triples; the combined graph contains 684,058. Reviewed outbound links are kept separately from local catalogue assertions.

## IV. Ontology Design

### A. Core classes and properties

The ontology declares 21 classes: 16 core and five defined. Core classes include `Artefact` and its catalogue categories, `ArchaeologicalSite`, `Municipality`, `Museum`, `Collection`, `Period`, `SubPeriod`, `Material`, `Photograph`, and `TypeIdentification`. Source categories include `StoneTool`, `Amber`, `BronzeObject`, `IronArtefact`, `SilverGoldArtefact`, and `Bead`; three individuals represent the broad periods.

Nine object properties connect resources: `foundAt`, `heldBy`, `partOfCollection`, `hasPhase`, `hasSubPeriod`, `hasMaterial`, `identifiedAs`, `locatedInMunicipality`, and `hasPhoto`. Eight datatype properties retain identifiers, labels, coordinates, certainty, and photo IDs. Domains and ranges specify intended use; for example, `foundAt` links an `Artefact` to an `ArchaeologicalSite`.

`foundAt` and `heldBy` are functional, and `hasPhoto` is inverse-functional. These axioms can entail identity: multiple fillers may be inferred to denote the same resource. The project audits these patterns and avoids sharing photograph individuals solely because photo-ID values repeat. GraphDB checks found no explicit conflicts for these properties and no non-reflexive `owl:sameAs` pairs in the relevant results.

**Fig. 1.** Generated overview of the AADA object-property model.

![AADA object-property model](../outputs/visualizations/01_tbox.png)

### B. Defined classes and logical distinctions

The five defined classes demonstrate different OWL modelling patterns:

- `MetalArtefact` is equivalent to the union of `BronzeObject`, `IronArtefact`, and `SilverGoldArtefact`.
- `NonMetalArtefact` is defined as an `Artefact` whose membership in `MetalArtefact` is logically excluded, using a complement expression.
- `IronAgeBronzeArtefact` is equivalent to a `BronzeObject` having `IronAge` among its phases.
- `PhotographedArtefact` is an `Artefact` with at least one `hasPhoto` filler of type `Photograph`.
- `FoundAtSiteArtefact` is an `Artefact` with some `foundAt` value in `ArchaeologicalSite` and only such site values.

The period class is an enumeration of three explicitly distinct individuals. `StoneTool` and `Amber` are disjoint with each metal category. `Bead` is intentionally not disjoint with the metal union. A bead with neither membership is therefore not automatically a non-metal; that is a consequence of the axioms and open-world semantics, not data cleaning.

Because `hasPhase` is not functional, a Bronze Age assertion does not exclude an artefact from also having an Iron Age phase. This permits multiple or broad chronological assignments rather than treating one period as a negative statement about all others.

**Fig. 2.** Protégé sample view showing inferred types and the class hierarchy for selected individuals. The image documents a sample demonstration, not full-corpus HermiT realization.

![Protégé inferred sample types](evidence/protege/03_individual_inferred_types.png)

## V. Query Design and Execution

### A. Competency questions

The project defines eight local and three federated competency questions. This report focuses on CQ2, CQ3, and CQ6: grouped site chronology, institutional holdings, and classification. Their existing definitions under `queries/local/` were not altered.

CQ2 binds artefacts to sites and phases, groups by site, counts distinct periods, and retains sites with more than one period. CQ3 groups artefacts by museum and period and counts distinct artefact resources; its rows represent museum-period combinations, not unique museums.

CQ6 selects resources typed as `Artefact` or a subclass, then tests for paths to `MetalArtefact` and `NonMetalArtefact`. It assigns “Inferred metal,” “Inferred non-metal,” or “Unclassified.” The last label means neither membership was found; it is not an assertion of non-metal status.

### B. Validation and GraphDB execution

Local results were compared with independent pandas computations over normalized source data. Validation passed for CQ2 (76 rows), CQ3 (41), and CQ6 (33,660). The GraphDB runner imported the project graphs into repository `aada` and recorded matching outcomes for all three queries.

The runtime was GraphDB Free/server 9.8.1 with Workbench 1.8.0, not GraphDB Desktop, using OWL2-RL. An earlier REST initialization attempt returned HTTP 500 and incomplete configuration. Repository creation through Workbench in an isolated data directory succeeded; the project runner then imported the graphs and executed the queries without changing ontology or query logic.

**TABLE II — TARGET QUERY RESULTS**

| Query | Result unit | GraphDB rows | Independent comparison |
|---|---|---:|---|
| CQ2 | Sites with more than one represented period | 76 | Match |
| CQ3 | Museum-period groups with artefact counts | 41 | Match |
| CQ6 | Artefact status classifications | 33,660 | Match |

Workbench displayed only the first 1,000 CQ6 rows and indicated that at least 1,001 were available. This is a UI limit, not the total count: the execution record contains all 33,660 rows and matches the independent comparison.

**Fig. 3.** GraphDB Workbench for repository `aada`, showing its reported total statement count and explicit/inferred breakdown.

![GraphDB aada repository statement count](evidence/graphdb/01_repository_triple_count.png)

**Fig. 4.** GraphDB CQ6 query and visible result rows. The Workbench view is paginated and does not display all 33,660 rows at once.

![GraphDB CQ6 query results](evidence/graphdb/04_cq06.png)

## VI. Results

### A. Graph scale and reasoning

The combined asserted graph contains 684,058 triples, including 683,821 A-Box triples. A separate full-corpus OWL-RL execution reported 603,009 additional triples and a closure of 1,287,067. No non-reflexive `owl:sameAs` triples were found in that closure. The closure included 2,526 `MetalArtefact` members and 877 `IronAgeBronzeArtefact` members. OWL-RL did not materialize `NonMetalArtefact` memberships in its full-corpus metrics; complement reasoning is outside what should be inferred from that materialization result.

The sample HermiT run checked an OWL 2 DL ontology and matched all 55 recorded entailment or non-entailment expectations. It found the sample consistent, with no unsatisfiable named classes and no equality between distinct artefact IRIs. Sample checks support the period enumeration, metal union, non-metal complement, Iron Age bronze restriction, and selected property inferences. The full-corpus HermiT realization exceeded its configured 600-second limit and was stopped after approximately 975 seconds without a full-corpus realization result. No complete HermiT result is claimed.

**TABLE III — DISTINCT GRAPH AND REASONING MEASURES**

| Measure | Count | Execution context |
|---|---:|---|
| Combined asserted triples | 684,058 | Project RDF validation |
| OWL-RL closure size | 1,287,067 | Standalone full-graph rule run |
| Additional OWL-RL triples | 603,009 | Difference reported by that run |
| GraphDB total statements | 2,045,987 | Workbench dashboard for `aada` |
| GraphDB explicit statements | 684,100 | Workbench dashboard |
| GraphDB inferred statements | 1,361,887 | Workbench dashboard |

The GraphDB explicit count consists of the combined asserted graph plus 21 reviewed external-link triples and 21 imported HermiT taxonomy triples. Its dashboard total is the sum of its explicit and inferred statement counts. These numbers must not be conflated with the independent OWL-RL file’s closure count: they come from separate executions, with different graph inputs and repository inference accounting. The project also records GraphDB special-dataset count queries whose values differ from the dashboard, reinforcing that metrics must be read with their execution context.

### B. CQ6 classification composition

CQ6 classified 2,526 records as metal, 30,142 as non-metal, and 992 as unclassified, summing to 33,660. The non-metal count corresponds to Stone Age stone and amber; the beads remain unclassified because the model does not force them into a metal/non-metal partition. The categories follow class membership and hierarchy, not a closed-world default.

### C. Local and external query coverage

All eight local questions have saved comparisons. CQ1 returned 877 Iron Age bronze artefacts; CQ4 returned 718 records for its default municipality; CQ5 returned 33,660 photo references; CQ7 returned 26,952 certain identifications; and CQ8 returned 2,447 sites within default bounds. These are counts for the selected graph.

Python saved bind-join evidence for all three external questions. GraphDB’s live CQ9 and CQ10 requests returned HTTP 500 responses associated with Wikimedia’s robot policy. This does not affect the local queries, and Python bind-join success does not establish that GraphDB `SERVICE` will work under the same conditions.

## VII. Discussion

### A. Benefits and data-quality observations

The graph makes cross-sheet relationships directly queryable. CQ2 finds multi-period sites, CQ3 groups holdings by period, and CQ6 applies a reusable classification vocabulary. Matching independent calculations support the transformations and query patterns for these questions.

The model distinguishes a catalogue row from a physical object, an accession identifier from a globally unique identity, and a photo reference from an available image. It preserves source identifiers as strings and row-level provenance for tracing resources to workbooks.

Some rows lack site or museum identifiers, 596 lack coordinates, and site aggregation exposes conflicting assignments. These limitations remain inspectable. The Stone Age-heavy subset would require sampling analysis and broader coverage before supporting population-level interpretation.

### B. Materialization versus reasoning

“Inference” does not denote one interchangeable result. GraphDB’s OWL2-RL repository reported 1,361,887 inferred statements; the standalone OWL-RL run materialized 603,009 additional triples. The imported HermiT taxonomy is separate schema evidence produced outside GraphDB. HermiT was not run in GraphDB.

Rule materialization derives supported consequences for large-graph queries. Sample HermiT checks address OWL 2 DL entailments, consistency, and class membership, but not full-corpus realization; that attempt timed out. Open-world semantics also prevent treating missing values as negative facts. CQ6 “Unclassified” is not equivalent to an OWL assertion of non-metal.

### C. Reproducibility and usability

The repository retains selection configuration, conversion and validation outputs, query definitions, reasoning metrics, and GraphDB screenshots. The UI evidence identifies `aada`; execution records provide complete counts when the UI limits visible rows.

After REST initialization failed, the team created the repository in an isolated data directory through Workbench, preserving project code and query definitions.

## VIII. Limitations and Future Work

The graph is a selected subset, excludes other sheets, and is Stone Age-heavy. Missing or inconsistent fields remain, and photo IDs do not guarantee image access. Coordinate round-trip checks do not measure source positional accuracy.

Full OWL-RL closure completed, but does not replace OWL 2 DL reasoning. HermiT evaluated the sample and fixtures, not the full corpus. GraphDB dashboard statistics are repository-specific; CQ6 pagination also makes execution logs necessary alongside screenshots.

Federation depends on endpoint policy and network access, so Python joins and GraphDB `SERVICE` failures must be distinguished. The dataset record requests attribution and noncommercial use, while project materials also note a CC BY 4.0 badge. The project documents both without resolving their legal interaction; reuse should follow authoritative terms and institutional guidance.

Future work could expand sheet coverage, strengthen coordinate provenance and conflict review, and test larger reasoning workloads with controlled resources. Stable endpoint access would permit repeat GraphDB federation. Extensions should preserve the distinction between asserted facts, imported taxonomy, and derived statements.

## IX. Conclusion

This project transforms 33,660 Finnish archaeological catalogue records into a validated RDF graph supporting chronology, material, site, collection, and classification queries. Independent comparisons establish expected GraphDB results for CQ2, CQ3, and CQ6. Responsible interpretation requires keeping GraphDB statistics distinct from standalone OWL-RL closure, recognizing that HermiT checks covered only a sample, and treating missing assertions as unknown rather than false.

## References

[1] P. Pesonen, U. Nordfors, M. Roose, J. Saipio, J. Tiilikkala, U. Sanwal, V. Immonen, O. Vesakoski, and P. Onkamo, “Archaeological Artefact Database of Finland (AADA),” *Scientific Data*, vol. 11, no. 1, Art. no. 815, Jul. 2024, doi: [10.1038/s41597-024-03602-8](https://doi.org/10.1038/s41597-024-03602-8).

[2] P. Pesonen *et al*., “Archaeological Artefact Database of Finland (AADA),” Zenodo, version 1, 2024, doi: [10.5281/zenodo.10846809](https://doi.org/10.5281/zenodo.10846809).

[3] R. Cyganiak, D. Wood, and M. Lanthaler, Eds., “RDF 1.1 Concepts and Abstract Syntax,” W3C Recommendation, Feb. 2014. [Online]. Available: [https://www.w3.org/TR/rdf11-concepts/](https://www.w3.org/TR/rdf11-concepts/).

[4] W3C OWL Working Group, “OWL 2 Web Ontology Language Document Overview (Second Edition),” W3C Recommendation, Dec. 2012. [Online]. Available: [https://www.w3.org/TR/owl2-overview/](https://www.w3.org/TR/owl2-overview/).

[5] B. Motik, B. Cuenca Grau, I. Horrocks, Z. Wu, A. Fokoue, and C. Lutz, “OWL 2 Web Ontology Language Profiles (Second Edition),” W3C Recommendation, Dec. 2012. [Online]. Available: [https://www.w3.org/TR/owl2-profiles/](https://www.w3.org/TR/owl2-profiles/).

[6] S. Harris and A. Seaborne, Eds., “SPARQL 1.1 Query Language,” W3C Recommendation, Mar. 2013. [Online]. Available: [https://www.w3.org/TR/sparql11-query/](https://www.w3.org/TR/sparql11-query/).

[7] E. Prud’hommeaux and C. Buil-Aranda, Eds., “SPARQL 1.1 Federated Query,” W3C Recommendation, Mar. 2013. [Online]. Available: [https://www.w3.org/TR/sparql11-federated-query/](https://www.w3.org/TR/sparql11-federated-query/).

[8] U. Maryam, E. Fatima, and M. Guftar, “AADA Knowledge Graph — Finnish Artefacts,” Team 6 project repository, 2026. [Online]. Available: [https://github.com/UrooshMaryam06/aada-kg-finnish-artefacts](https://github.com/UrooshMaryam06/aada-kg-finnish-artefacts). See the linked dataset audit, ontology source, query definitions, validation outputs, reasoning metrics, and GraphDB execution evidence cited in this report.

Project evidence includes the [dataset audit](DATASET_AUDIT.md), [RDF validation](../outputs/validation/full_validation.json), [OWL-RL metrics](../outputs/reasoning/owlrl_full_metrics.json), [HermiT results](REASONING_RESULTS.md), [GraphDB initialization record](../evidence/m4/graphdb/20261222T130000182352Z/execution.json), [GraphDB query record](../evidence/m4/graphdb/20261222T130525326229Z/execution.json), and [Workbench screenshots](evidence/graphdb/).
