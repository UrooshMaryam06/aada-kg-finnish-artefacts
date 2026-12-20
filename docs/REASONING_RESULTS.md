# Reasoning results

## HermiT and OWL 2 DL

The hand-annotated sample passed the OWLAPI OWL 2 DL profile check. HermiT found it consistent, with zero unsatisfiable named classes and zero equalities between distinct artefact IRIs. All 55 expected entailment or non-entailment checks agreed with HermiT. Two bead individuals had neither metal membership. The isolated inconsistent fixture was inconsistent. The open-world fixture verified that domain and range facts can be inferred from a foundAt assertion and a separate artefact without a site edge is not classified as FoundAtSiteArtefact. [Sample metrics](../outputs/reasoning/hermit_sample_metrics.json) · [Detailed comparison](../outputs/reasoning/hermit_sample_verification.csv)

| Defined class | HermiT sample members | OWL RL sample members | OWL RL full members |
|---|---:|---:|---:|
| MetalArtefact | 4 | 4 | 2,526 |
| NonMetalArtefact | 5 | 0 | 0 |
| IronAgeBronzeArtefact | 1 | 1 | 877 |
| PhotographedArtefact | 11 | 0 | 0 |
| FoundAtSiteArtefact | 11 | 0 | 0 |

The HermiT schema hierarchy establishes that StoneTool and Amber are subclasses of NonMetalArtefact, and that BronzeObject, IronArtefact and SilverGoldArtefact are subclasses of MetalArtefact. CQ6 traverses this inferred taxonomy or uses available HermiT instance memberships. Its independent pandas category comparison is a cross-check on the data. It returns 30,142 inferred non-metals, 2,526 inferred metals and 992 unclassified entries. All 31,134 positive answers to the separate absence-of-metal query include both the non-metals and unclassified beads.

The optional full HermiT instance run exceeded its configured 600-second limit. Its Java process was stopped after about 975 seconds with no instance result available. CQ6's full result uses the HermiT schema taxonomy and the asserted types. The eight local questions were validated on the full graph. [Full HermiT attempt](../outputs/reasoning/hermit_full_attempt.txt)

## OWL RL

The sample expanded from 501 asserted triples to 1,373, a difference of 872. The full combined graph expanded from 684,058 asserted triples to 1,287,067, a difference of 603,009. Full rule closure took 437.47 seconds on this workstation, excluding parsing and serialization. There were no nonreflexive owl:sameAs triples. [Sample metrics](../outputs/reasoning/owlrl_sample_metrics.json) · [Full metrics](../outputs/reasoning/owlrl_full_metrics.json)

The rule engine inferred the union and the Iron Age intersection with its has-value condition. Its 877 inferred IronAgeBronzeArtefact IRIs exactly matched the direct full-graph CQ1 result. The complement, qualified minimum-cardinality and full existential/universal definition were demonstrated with HermiT. The sample graph preserves asserted facts separately from the reasoner evidence. [OWL 2 profiles](https://www.w3.org/TR/owl2-profiles/) · [CQ1 comparison](../outputs/reasoning/owlrl_full_cq01_comparison.json)
