# OWL axioms and entailments

| Class expression | What a reasoner can establish |
|---|---|
| Period equivalent to oneOf StoneAge, BronzeAge, IronAge | Every period is one of those distinct individuals |
| MetalArtefact equivalent to the union of BronzeObject, IronArtefact and SilverGoldArtefact | Any member of any listed class belongs to MetalArtefact |
| NonMetalArtefact equivalent to Artefact intersected with the complement of MetalArtefact | A StoneTool or Amber individual qualifies because disjointness excludes all three metal classes |
| IronAgeBronzeArtefact equivalent to BronzeObject intersected with hasPhase value IronAge | Both the class and the exact period filler are required |
| PhotographedArtefact equivalent to Artefact intersected with hasPhoto min 1 Photograph | One qualifying object relationship establishes membership |
| FoundAtSiteArtefact equivalent to Artefact intersected with foundAt some ArchaeologicalSite and foundAt only ArchaeologicalSite | Requires at least one site and constrains every filler to ArchaeologicalSite |

A universal restriction can hold vacuously when a relationship has no fillers. The global range of foundAt already gives the universal condition for the site's class. The existential therefore establishes the existence required by the definition. The fixture includes an Artefact without a site edge to demonstrate the missing entailment.

Domains and ranges infer classes from property assertions. For example foundAt implies that the subject is an Artefact and its object an ArchaeologicalSite even if the source graph omits those type assertions. OWL can remain consistent in the presence of a missing value. A graph validator checks operational requirements such as the exporter producing one artefact IRI for each selected worksheet row. [OWL 2 Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/)
