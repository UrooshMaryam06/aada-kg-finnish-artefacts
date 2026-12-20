# Protégé walkthrough

1. Install the desktop distribution for your operating system and open `ontology/aada_tbox.owl`. Review the asserted class and property hierarchies and the three Period individuals.
2. Open `ontology/aada_sample.owl` in a separate window. In the Reasoner menu, choose HermiT and start the reasoner.
3. Inspect the inferred class hierarchy. In the individuals view select KM 20648:2 for NonMetalArtefact and PhotographedArtefact, and KM 21965:1 for IronAgeBronzeArtefact. Inspect KM 21967:1 to see the absence of either metal classification. Verify that the expected classes are missing from the original asserted sample.
4. Use the OntoGraf tab to inspect Artefact and the object-property targets, or use the generated conceptual and sample figures.
5. In a separate ontology window, open the inconsistent fixture under `tests/fixtures/` and start the reasoner. Confirm that reasoner reports inconsistency. Use the positive fixture to demonstrate the effect of the site edge.

The command-line HermiT evidence is reproducible using [the HermiT guide](HERMIT_REASONING_GUIDE.md). Protégé GUI verification is pending. [Protégé downloads](https://protege.stanford.edu/products.php)
