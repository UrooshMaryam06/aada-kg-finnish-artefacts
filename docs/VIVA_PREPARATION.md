# Viva preparation

Use the [line-by-line guide](QUERY_LINE_GUIDE.md) beside the eleven query files and the [ten-minute run sheet](FINAL_DEMO_SCRIPT.md) for the practical demonstration.

## Project-specific questions and answers

1. **Why AADA?** It joins Finnish find sites, catalogue entries, periods and type identifications in a documented source with reproducible XLSX inputs.
2. **Why these seven worksheets?** They match the proposal's single-artefact subset and reconcile to exactly 33,660 records.
3. **Why exclude pottery?** Its sheets use different recording granularity, including counts and groups. Giving each row the same individual-artefact interpretation would distort totals.
4. **Does one RDF IRI establish one physical find?** No. It identifies one source catalogue record. Shared identifiers, duplicate catalogue descriptions and fragmentation require specialist review before physical-object deduplication.
5. **Why use RDF triples?** A common graph joins an artefact's find site, period, museum and external identifiers with one consistent subject–predicate–object model.
6. **Can an SQL database do the queries?** It can reproduce local joins and counts. OWL adds formally defined entailments and distinguishes absence of evidence from evidence of exclusion.
7. **Why 21 classes?** The proposal specifies sixteen domain classes and five defined classes. A class is a type or concept, while KM 20648:2 is one individual.
8. **What is the T-Box?** The class, property and restriction definitions. The period individuals appear as nominal operands in the schema.
9. **What is the A-Box?** Facts such as the assertion that KM 20648:2 is a StoneTool and was found at Laulaja.
10. **How is Period restricted?** An enumeration lists three individuals. An AllDifferent axiom requires each pair to denote different entities.
11. **What is the MetalArtefact definition?** An equivalent union of BronzeObject, IronArtefact and SilverGoldArtefact. Belonging to any one suffices.
12. **What is the NonMetalArtefact definition?** Artefact intersected with the complement of MetalArtefact. StoneTool and Amber are disjoint with each member of the metal union.
13. **What is the IronAgeBronzeArtefact definition?** BronzeObject intersected with a hasPhase restriction whose value is the named IronAge individual.
14. **Why is a Bronze Age phase not proof of exclusion from Iron Age bronze?** The graph does not make hasPhase functional. A Bronze Age bronze artefact therefore fails the positive Iron Age entailment without implying its complement.
15. **What is the PhotographedArtefact definition?** Artefact with at least one hasPhoto filler of type Photograph. Its evidence is a catalogue photo reference.
16. **What is the FoundAtSiteArtefact definition?** Artefact with at least one foundAt filler of type ArchaeologicalSite and with every foundAt filler restricted to that type.
17. **Why include a universal restriction as well as an existential?** The universal says what any filler must be. The existential requires a filler, so it rules out vacuous satisfaction.
18. **How does a property domain work in OWL?** Use of the property can infer a class for its subject. OWL domain and range are semantic axioms, unlike form-input validation.
19. **Why can a functional property imply identity?** If one artefact has two foundAt values, functionality requires both values to denote the same site unless an explicit inequality causes inconsistency.
20. **Why is hasPhoto inverse-functional?** It constrains each photo-reference individual to have one owning artefact, so sharing its IRI across artefacts would entail equality.
21. **Why can photoId repeat safely?** The repeated value is a literal attached to distinct photo nodes. Inverse-functionality is applied to the object IRI, not the shared literal.
22. **Do all 33,660 records have image files?** The graph establishes 33,660 catalogue references. It does not verify that the corresponding image binaries exist or are publicly accessible.
23. **How are duplicate catalogue URI candidates handled?** The normalized key is checked for collisions. A deterministic worksheet and row suffix separates colliding keys, with the original source retained in the manifest.
24. **How does the open-world assumption affect a missing find site?** Neither a site relationship nor its negation follows from a missing statement. HermiT checked both sides in an isolated fixture.
25. **Why are beads unclassified?** Bead belongs to Artefact. The ontology supplies no sufficient evidence forcing a given Bead into or outside the metal union.
26. **What does FILTER NOT EXISTS do here?** It checks whether a matching known-metal pattern can be found in the loaded graph. It therefore returns both proven non-metals and unclassified records.
27. **Why use OWL RL as well as HermiT?** OWL RL produces scalable forward-rule entailments. HermiT checks OWL 2 DL models and can infer the sample's complement and qualified-cardinality memberships.
28. **How was full CQ6 evaluated?** SPARQL traverses HermiT's verified subclass taxonomy from each asserted artefact type. Its 2,526 metal, 30,142 non-metal, and 992 unclassified results were compared with pandas.
29. **What did the optional full HermiT timeout show?** Only that the configured run did not finish in time. It gave no full ontology consistency verdict.
30. **Why were coordinates converted?** AADA stores KKJ projected northing and easting in metres. The converter passes easting then northing to EPSG:2393 → EPSG:4326 and publishes longitudes and latitudes in decimal degrees.
31. **How can we catch an axis swap?** Swap the easting and northing of a known Finnish point in a test. The candidate falls outside the study region. Independent Finnish Heritage Agency coordinates and round-trip residuals give further checks.
32. **What if a site has conflicting municipality labels?** The converter preserves its site identity and withholds the ambiguous municipality edge, so CQ4 avoids assigning a site arbitrarily.
33. **How do you treat a missing certainty?** A missing value gives no certainty triple. CQ7 filters explicitly stored certainty 1.
34. **Why use DISTINCT in CQ2?** Counting distinct phases avoids counting repeated same-period finds as evidence of multiple archaeological periods.
35. **How can CQ3 avoid overcounting?** Group by museum and period and count distinct artefact IRIs.
36. **Why use owl:sameAs carefully?** It asserts identity and logical substitutability. Merging a former municipality with a present-day municipality can change query results and is unwarranted.
37. **Why use skos:exactMatch for materials?** It records a reviewed conceptual correspondence across schemes without implying OWL individual identity.
38. **Why are global Wikidata periods not exact matches?** The local Period individuals apply to Finland-specific chronological bounds. A world-wide period concept has a different geographical and chronological scope.
39. **Why are Jalasjärvi and Kurikka not merged?** Jalasjärvi has a separate reviewed Wikidata identity. The selected AADA graph records Kurikka for Laulaja and stores no Jalasjärvi municipality node, so that candidate stays outside the loaded identity graph.
40. **How does SERVICE work?** It evaluates a clause at an external SPARQL endpoint and joins remote bindings to local entities. The Python fallback performs the equivalent bind join explicitly.
41. **Why did CQ9 have 27 observations for six municipalities?** Eura contributes 22 different dated best-rank statements. Each of the other five municipalities contributes one. P1082 is not restricted to a single current value.
42. **What does CQ10 verify locally?** KM holds 149 and TMM holds two of the eligible Bronze Age bronze rows. Their Wikidata administrative places and coordinates are joined through reviewed identifiers.
43. **Why can CQ11 return Gold while no artefact has material Gold?** CQ11 enriches six vocabulary concepts. It does not require that any artefact is linked to that concept. All 83 records in the silver/gold sheet are source-labelled silver.
44. **What replaced KM 17847:1?** The approved workbook search found no exact catalogue or photo match. Iron Age workbook IA iron row 2 has an Iron spearhead with catalogue components 22029:1, blank signum, and stable row-based URI row~ia-iron-2.
45. **What is the difference between a timeout and zero rows for SERVICE?** A timeout gives no completed answer. A zero-row result is a successful execution with no returned binding.
46. **How does source bias affect scientific interpretation?** Stone Age is nearly 90% of the selected rows. Scope, uneven digitization and museum practices affect counts, which makes raw frequencies unsuitable as direct estimates of prehistoric activity.
47. **How is the archived submission verified?** It has a member checksum manifest and a ZIP SHA-256. The runtime, licences, raw workbooks, caches and redundant large RDF copies are excluded.
48. **What still needs manual verification?** Confirm HermiT classification in the interactive Protégé GUI and execute the GraphDB repository and all its queries if a licensed local runtime is available.


## Explain the graph in one minute

AADA entries are catalogue rows stored in spreadsheets. The graph gives each row its own artefact URI and connects it to well-defined entities for sites, museums, times and identifications. The ontology explains what those connections mean. SPARQL asks for patterns and HermiT decides which additional facts logically follow.

## The terms behind the demonstration

| Concept | In this project |
|---|---|
| Subject, predicate and object | KM 20648:2 is the subject. foundAt is the predicate. Laulaja is the object. |
| URI and literal | Laulaja's site URI can participate in other triples. The string `"Laulaja"` is a value attached with siteName. |
| Class and individual | StoneTool is a class. KM 20648:2 is a particular source artefact entry belonging to the class. |
| T-Box and A-Box | The T-Box defines the classes, restrictions and properties. The A-Box supplies facts such as an artefact's period. |
| RDF, RDFS and OWL | RDF expresses triples. RDFS adds terms such as subClassOf and range. OWL adds expressive constructs such as complement and cardinality. |
| Object and datatype properties | foundAt links two individuals. certainty has an xsd:integer literal object. |
| Domain and range | A foundAt assertion allows inference of Artefact for its subject and ArchaeologicalSite for its object. |
| Functional property | Two foundAt values for the same subject imply equality of the two site objects. |
| Inverse-functional property | Two hasPhoto subjects sharing one photo individual imply equality of those subjects. Artefact-specific reference IRIs prevent this accidental inference. |
| Equivalence | The defined class and its expression describe the same set of individuals. |
| Disjointness and complement | StoneTool is disjoint from each metal subclass. This establishes that a stone tool lies outside the metal union. |
| Enumeration | Period has exactly the three named members. AllDifferent makes them distinct despite OWL's lack of a unique-name assumption. |
| Union and intersection | Any bronze, iron or silver/gold artefact is metal. An IronAgeBronzeArtefact requires both BronzeObject and hasPhase value IronAge. |
| Cardinality | One typed Photograph filler establishes minimum qualified cardinality 1. |
| Existential restriction | foundAt some ArchaeologicalSite requires an actual site filler. |
| Universal restriction | foundAt only ArchaeologicalSite constrains every filler, including vacuous satisfaction in a case with zero fillers. |
| Open-world assumption | Missing evidence about a bead's metal class leaves its membership undetermined. |
| Closed-world-style pattern | FILTER NOT EXISTS tests absence of a matching triple pattern in the graph being queried. |
| Automated reasoning | An asserted BronzeObject is classified as MetalArtefact by the class expression. |
| OWL RL and HermiT | OWL RL materializes supported graph rules. HermiT can additionally decide the OWL 2 DL complement and minimum-cardinality examples. |
| sameAs and exactMatch | sameAs states entity identity. exactMatch maps a conceptual material to a matching vocabulary concept without identifying the individual. |
| Five-star linked data | Structured nonproprietary RDF with URIs and external links advances linked-data publication. Licence clarity and resolvable project URIs remain relevant. |

## How to read the eleven queries

Use the [line-by-line competency query guide](SPARQL_EXPLAINED.md) next to the actual `.rq` files. Trace each SELECT variable to a pattern, BIND, or aggregate. For a property path, draw the intermediate entity. For each aggregate, first write two rows with the same site but different periods, then count distinct period values.

- CQ1 and CQ5 each have a direct property pattern and an independent reasoner interpretation.
- CQ2 combines GROUP BY, distinct COUNT and HAVING. CQ3 uses GROUP BY and distinct COUNT for the museum and period pair.
- CQ4 uses VALUES plus a two-edge path. CQ7 reaches a certainty literal through the identification node. CQ8 compares numeric coordinates with four supplied bounds.
- CQ6 uses EXISTS in BIND and a separate FILTER NOT EXISTS demonstration. Compare a bead returned by the latter with the inferred class view.
- CQ9–CQ11 join local verified identity or concept URIs to external values in SERVICE. OPTIONAL in CQ10 retains incomplete locations. CQ11 uses VALUES to list description predicates. The companion UNION demonstration matches description and comment alternatives. DISTINCT removes duplicate rows after the selected bindings.

## Likely viva questions

**Can you infer that all beads are non-metal?** A bead is an Artefact, but the ontology permits it to belong to a metal subclass. Lack of class evidence leaves the two complementary classifications open.

**Why did you keep duplicate catalogue keys?** A row has independent provenance. The key collision report identifies each affected row and gives it a deterministic suffix. Deciding that two rows describe one object would need additional evidence.

**Why is the museum missing for one sample individual?** The source collection signum is blank. We retain its catalogue components and typology, but a heldBy statement would guess an institution.

**Why does CQ5 cover every selected row?** Every selected row carries a catalogue-derived Photo ID. The query establishes that a reference is present. Verification of image files would require a separate photographic archive.

**Can coordinates be compared directly?** The northing and easting columns are in metres in EPSG:2393. We transform easting first and northing second into longitude and latitude, then query decimal degrees.

**What does HermiT say about the inconsistent fixture?** It finds no model for the same individual asserted in disjoint StoneTool and BronzeObject classes. Production ontologies are separate from that fixture.

**Why do some periods have few results?** The selected worksheets and digitization patterns determine the observed frequencies. These counts cannot estimate the prevalence of prehistoric artefacts across Finland without a sampling model.
