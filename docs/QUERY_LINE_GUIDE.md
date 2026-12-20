# Line-by-line competency query guide

All eleven query files share the same first eight lines. Line 1 defines the local AADA namespace. Line 2 names RDF, including rdf:type. Line 3 names RDFS for labels and class relationships. Line 4 names OWL for sameAs. Line 5 names SKOS for exactMatch. Line 6 names direct Wikidata properties. Line 7 names DBpedia ontology predicates. Line 8 is a separator. A query may use only the prefixes it needs. A period ends a triple pattern, a semicolon keeps the preceding subject, and `a` abbreviates rdf:type.

| Query | Line | Meaning |
|---|---:|---|
| CQ1 | 9 | Project unique artefact IRIs and open the required pattern. |
| | 10 | Require the BronzeObject class and the exact IronAge period individual on the same artefact. |
| | 11 | Close the pattern and sort by IRI. |
| CQ2 | 9 | Project each site and a count of its distinct periods. |
| | 10 | Bind the site and phase from one artefact. |
| | 11 | End the triple-pattern block. |
| | 12 | Form one group for each site. |
| | 13 | Keep sites with at least two distinct phases. |
| | 14 | Sort by site. |
| CQ3 | 9 | Project museum, period and the count of distinct artefact IRIs. |
| | 10 | Bind each holder and phase from one artefact. |
| | 11 | End the pattern block. |
| | 12 | Form separate museum–period groups. |
| | 13 | Sort by museum, then period. |
| CQ4 | 9 | Project distinct artefact IRIs. |
| | 10 | Bind the municipality label and mark it as a CLI parameter. |
| | 11 | Traverse from artefact to find site to municipality. |
| | 12 | Match the municipality's exact RDF label. |
| | 13 | Close and sort. |
| CQ5 | 9 | Project distinct artefact IRIs. |
| | 10 | Require a catalogue photo-reference relationship. |
| | 11 | Close and sort. |
| CQ6 | 9 | Project one artefact and status per distinct row. |
| | 10 | Follow rdf:type and zero or more subclass links to Artefact. |
| | 11 | Bind the Boolean result of reaching MetalArtefact. |
| | 12 | Bind the Boolean result of reaching NonMetalArtefact. |
| | 13 | Return the corresponding label or Unclassified when both tests are false. |
| | 14 | Close and sort. |
| CQ7 | 9 | Project distinct artefact IRIs. |
| | 10 | Traverse through the type identification node to its certainty. |
| | 11 | Retain numerical certainty 1. |
| | 12 | Close and sort. |
| CQ8 | 9 | Project site and coordinate pair. |
| | 10 | Bind four inclusive boundary values. |
| | 11 | Require both coordinate statements on the same site. |
| | 12 | Check the lower and upper latitude bounds. |
| | 13 | Also require the longitude bounds. |
| | 14 | Close and sort by site. |
| CQ9 | 9 | Project municipality, Wikidata identity, and population. |
| | 10 | Match artefacts in the Stone Age. |
| | 11 | Traverse their sites to municipalities. |
| | 12 | Require a Municipality with a reviewed identity edge. |
| | 13 | Limit identity objects to Wikidata entity IRIs. |
| | 14 | Open the Wikidata SERVICE pattern. |
| | 15 | Retrieve truthy population values. Multiple values can match. |
| | 16 | Close the remote pattern. |
| | 17 | Sort unique rows by municipality and population. |
| CQ10 | 9 | Project the local museum, Wikidata identity, location, and point. |
| | 10 | Require an asserted or inferred BronzeObject. |
| | 11 | Require Bronze Age phase, narrowing the class to the period asked for. |
| | 12 | Bind the museum holding the artefact. |
| | 13 | Bind its reviewed identity edge. |
| | 14 | Require a Wikidata entity IRI. |
| | 15 | Open the Wikidata SERVICE pattern. |
| | 16 | Match the identity entity to a qualifying remote statement. |
| | 17 | Allow an entity label or description as the qualifying statement. |
| | 18 | Request optional administrative location using P131. |
| | 19 | Request optional coordinate location using P625. |
| | 20 | Close the remote pattern. |
| | 21 | Deduplicate and sort by museum, administrative location, and point. |
| CQ11 | 9 | Project local material, external entity, and English description. |
| | 10 | Require a Material with a reviewed concept mapping. |
| | 11 | Limit mappings to DBpedia resource IRIs. |
| | 12 | Open the DBpedia SERVICE pattern. |
| | 13 | Permit description, abstract, and comment predicates. |
| | 14 | Retrieve matching statements about the remote material. |
| | 15 | Keep descriptions with an English language tag. |
| | 16 | Close the remote pattern. |
| | 17 | Deduplicate and sort by material and description. |

The CQ6 predicate paths have different consequences depending on which taxonomy and inference are available. Compare the closed-world-style [absence test](../queries/validation/no_known_metal.rq) with the OWL open-world [semantic probes](../evidence/verification/semantics/open_world_probes.csv).
