# Consolidated scientific results

## Corpus and graph

| Period | Artefacts | Share |
|---|---:|---:|
| Stone Age | 30,142 | 89.55% |
| Bronze Age | 167 | 0.50% |
| Iron Age | 3,351 | 9.96% |
| Total | **33,660** | **100%** |

Shares are rounded separately. The BronzeObject class spans 167 Bronze Age and 877 Iron Age records. The other asserted artefact subclasses contain 29,126 StoneTool, 1,016 Amber, 1,399 IronArtefact, 83 SilverGoldArtefact, and 992 Bead individuals.

| Graph entity or missing value | Count |
|---|---:|
| Museum signum entities | 33 |
| Museum collection entities | 14,861 |
| Archaeological sites | 12,314 |
| Municipalities | 364 |
| Photograph reference nodes / distinct photo IDs | 33,660 / 31,489 |
| Type identification nodes | 33,660 |
| Valid source coordinate pairs / sites with graph coordinate pairs | 33,064 / 12,214 |
| Rows without usable source coordinates | 596 |
| Certainty 1 / 2 / 3 / missing | 26,952 / 5,417 / 871 / 420 |
| Artefacts without site / museum relationship | 166 / 20 |
| Verified outbound links / unresolved entities | 21 / 391 |
| Combined asserted triples / new OWL RL triples / closure | 684,058 / 603,009 / 1,287,067 |

Photo references are catalogue IDs and do not provide image-file verification. Signum counts reflect source holding labels. Coordinates describe recorded find sites or centroids. A site can have coordinates even when a particular artefact row pointing to it lacked a coordinate pair.

## Query evidence

| Question | Rows | Seconds | Environment |
|---|---:|---:|---|
| CQ1 | 877 | 0.034 | RDFLib |
| CQ2 | 76 | 1.820 | RDFLib |
| CQ3 | 41 | 0.921 | RDFLib |
| CQ4 | 718 | 0.027 | RDFLib, Turku |
| CQ5 | 33,660 | 0.864 | RDFLib |
| CQ6 | 33,660 | 7.898 | RDFLib with HermiT taxonomy |
| CQ7 | 26,952 | 2.034 | RDFLib |
| CQ8 | 2,447 | 1.761 | RDFLib, 60–61°N and 21–25°E |
| CQ9 | 27 | Unrecorded for the original join | Saved live Python binding joins |
| CQ10 | 2 | Unrecorded for the original join | Saved live Python binding joins |
| CQ11 | 6 | Unrecorded for the original join | Saved live Python binding joins |

The local timing includes result materialization and excludes parsing the graph. CQ6 yielded 2,526 metals, 30,142 non-metals, and 992 unclassified beads. The 27 dated CQ9 best-rank statements were rechecked in 1.115 seconds on the second run and reproduced the original municipality–population pairs. The targeted CQ10 recheck took 0.953 seconds and matched both original identities, administrative areas, and coordinate points. See the [external re-audit](../evidence/verification/external_reaudit.json) for the other endpoint details. [Complete local measures](../evidence/verification/local_query_recheck.csv) · [CQ10 recheck](../evidence/verification/cq10_location_status.json)

## Figure review and interpretation

The ten figures were reviewed at reduced scale and retained as a set. The artefact-level views show the dataset model and individual graph connections. The count figures expose the dominance of stone-tool and Stone Age rows, and the link-coverage panel makes the small number of linked municipalities visible against the full local denominator. Figures 03–05 received focused readability corrections to the RDF type label, find-location paths, and museum counts. The original graph and all unaffected figures were preserved.

The two source selection effects to highlight in the viva are the deliberate single-artefact worksheet scope and uneven Iron Age digitization. Using the result tables to estimate the relative abundance of past activities would require a sampling model. [Visualizations](../outputs/visualizations/) · [Limitations](LIMITATIONS.md)
