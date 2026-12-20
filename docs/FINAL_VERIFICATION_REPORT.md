# Final verification report

The original [AI311 proposal](../KRR_TEAM6_PROJECT.pdf) remains the specification. All 11 pre-existing ontology and RDF files matched their baseline SHA-256 hashes after verification. The source workbooks were read without modification. [Baseline manifest](../evidence/artifacts-before-followup.sha256) · [Machine-readable re-audit](../evidence/verification/submission_audit.json)

| Check | Observed result |
|---|---:|
| Approved worksheets | 7 |
| Selected source rows and distinct artefact IRIs | 33,660 each |
| Stone Age / Bronze Age / Iron Age | 30,142 / 167 / 3,351 |
| Core / defined named classes | 16 / 5 |
| Core object / datatype properties | 9 / 8 |
| A-Box-only / combined asserted triples | 683,821 / 684,058 |
| Handmade sample individuals / matched entailment expectations | 11 / 55 of 55 |
| OWL RL closure / new triples | 1,287,067 / 603,009 |
| Nonreflexive equality in full OWL RL closure | 0 |
| Local queries agreeing with independently calculated and saved outputs | 8 of 8 |

The full RDF/XML and Turtle files parsed successfully. The full grounded assertion comparison passed and the three ontology pairs passed RDF graph isomorphism tests. The RDF audit independently reconciled the artefact IRIs, worksheet counts, and period membership. The separate outbound link graph contains only the 21 reviewed assertions. [RDF validation](../outputs/validation/full_validation.json) · [Local result and duration recheck](../evidence/verification/local_query_recheck.csv)

## Axiom review

| Proposal axiom | Verified structure and consequence |
|---|---|
| Period enumeration | `owl:oneOf` lists StoneAge, BronzeAge, and IronAge. `owl:AllDifferent` contains those same three individuals. HermiT found an isolated fixture inconsistent when it equated BronzeAge with IronAge. |
| MetalArtefact | The equivalent class is the union of BronzeObject, IronArtefact, and SilverGoldArtefact. Sample HermiT inferred a positive individual for each of those three subclasses. |
| NonMetalArtefact | The equivalent class intersects Artefact and the complement of MetalArtefact. StoneTool and Amber are each disjoint with all three members of the metal union. HermiT inferred membership for both StoneTool and Amber individuals. |
| IronAgeBronzeArtefact | The equivalent class intersects BronzeObject and the restriction `hasPhase value IronAge`. The Bronze Age bronze sample does not get this classification. `hasPhase` is unconstrained by functionality, so the BronzeAge assertion alone also does not entail exclusion from IronAgeBronzeArtefact. |
| PhotographedArtefact | Artefact intersected with `hasPhoto min 1 Photograph`. The range axiom supplies the target type when needed. A catalogue reference is the evidence represented by hasPhoto. |
| FoundAtSiteArtefact | Artefact intersected with both `foundAt some ArchaeologicalSite` and `foundAt only ArchaeologicalSite`. The existential supplies the existence condition and the range axiom supports the universal condition. |
| Property characteristics | foundAt and heldBy are functional. hasPhoto is inverse-functional. Test fixtures intentionally trigger the corresponding equality inferences. The production graph has no conflicting fillers or shared photo-node targets. |
| Domain, range and reuse | Object and datatype property declarations match the schema generator and proposal. collectionNumber specializes dcterms:identifier. latitude and longitude specialize the WGS84 terms. |

No defined-class individual memberships were inserted into the asserted sample or full assertions. Separate evidence stores HermiT and OWL RL entailments. Under the open-world assumption a missing assertion establishes neither the relationship nor its negation. HermiT independently confirmed this for site and photo relationships. It established the photo complement in a different synthetic individual with an explicit maximum cardinality of zero. Distinct IRIs may denote the same real entity under OWL unless the axioms distinguish them. The production collision and photo URI strategies avoid introducing the graph patterns known to trigger accidental equality. The three period individuals are explicitly distinct. [Semantic fixture results](../evidence/verification/semantics/semantic_checks.json) · [Open-world probes](../evidence/verification/semantics/open_world_probes.csv)

## Reasoning scope and scalability

The archived full HermiT attempt targeted the 684,058-triple combined RDF/XML with OWLAPI profile checking, consistency testing, hierarchy and individual realization, and equality checks. The Java runtime was Oracle Java 8u491 with `-Xmx3g`. This Windows machine reported 24 GiB installed RAM during the follow-up. Free memory at the original execution time was not recorded. The wrapper reported a 600-second timeout, and the surviving Java process was explicitly stopped after 975.14 seconds with no full instance result. There is no consistency verdict from that run.

HermiT checks models for the interaction of class expressions, cardinalities, equality, and other OWL 2 DL axioms. OWL RL materializes forward rule consequences within its supported profile. The preserved full OWL RL closure was parsed and counted independently. Its original closure calculation took 437.467 seconds. Full CQ6 uses HermiT's schema subclass entailments over the asserted artefact types. Complete full-graph HermiT realization is optional in the proposal. [Timeout evidence](../outputs/reasoning/hermit_full_attempt.txt) · [Closure metrics](../outputs/reasoning/owlrl_full_metrics.json)

See the [GraphDB execution report](GRAPHDB_EXECUTION_REPORT.md), [Protégé demonstration](PROTEGE_DEMONSTRATION.md), and [consolidated results](SCIENTIFIC_RESULTS.md) for the remaining operational checks and results.
