# Ontology design

The 21 named classes are 16 core classes and five defined classes. Artefact is the parent of StoneTool, Amber, BronzeObject, IronArtefact, SilverGoldArtefact and Bead. Supporting classes are ArchaeologicalSite, Municipality, Museum, Collection, Period, SubPeriod, Material, Photograph and TypeIdentification. The five defined classes are explained in the [axiom guide](OWL_AXIOMS_EXPLAINED.md).

The nine object properties link typed resources. Eight start at Artefact. The remaining one connects a site to a municipality. Functional foundAt and heldBy allow an OWL reasoner to equate fillers if one subject has two values. Inverse-functional hasPhoto allows the reasoner to equate two subjects with a shared photograph. The converter asserts at most one site and museum per row, and assigns photograph reference IRIs per artefact.

Eight AADA datatype properties use strings, decimal coordinates and integer certainty. The schema declares external superproperties dcterms:identifier, geo:lat and geo:long as datatype properties in this ontology, so OWL 2 DL can interpret the required subproperty axioms. These three imported IRIs are outside the count of eight local properties. RDF provenance is linked through a row manifest and processing reports. RDF/XML and Turtle exports use equivalent RDF graphs.

The broad phases follow the proposal's Finnish chronology. The Period enumeration declares StoneAge, BronzeAge and IronAge different. With only these allowed members, a fourth named member of Period would entail equality to at least one of them. Open-world semantics and the lack of a unique-name assumption remain relevant to all other individuals. [OWL 2 specification](https://www.w3.org/TR/owl2-syntax/)
