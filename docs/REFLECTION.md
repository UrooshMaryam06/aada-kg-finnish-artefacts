# Project Reflection

## What worked

The project turns a large catalogue into a reproducible RDF pipeline. The most effective choices were stable artefact keys, explicit source reconciliation, separate asserted and inferred graphs, and independent pandas checks for the competency questions.

## Scientific and engineering tradeoffs

The selected seven-sheet subset favors the Stone Age and does not claim to represent every Finnish archaeological object. Source IDs are retained rather than assumed to identify distinct physical artefacts. Historical municipality names are kept separate from current names so identity review is explicit.

OWL-RL provides broad rule closure efficiently, while HermiT provides complete OWL 2 DL checks on the sample and semantic fixtures. This was preferable to treating OWL-RL closure as complete OWL 2 DL reasoning.

## Remaining limitations

Full HermiT realization exceeded the workstation execution limit. GraphDB accepts the repository and import procedures but requires a reachable licensed runtime. Protégé GUI evidence was captured for the sample and inconsistency fixture; it does not replace full-dataset HermiT realization. Live federation outputs depend on external endpoint availability.

## Lessons

The work showed that data normalization and URI reconciliation are at least as important as ontology modeling. Honest cached evidence, frozen hashes and explicit partial badges are necessary when interactive tools or external services are unavailable.

The Protégé work showed me why asserted and inferred views should be compared. HermiT placed Stone Tool under Non Metal Artefact and inferred Iron Age Bronze Artefact and Photographed Artefact for KM_21965_1, while the Bead example did not acquire a Non Metal type. The inconsistency fixture also showed how disjoint classes can expose a conflict. These checks were useful evidence for the sample, but they do not establish full-dataset HermiT realization. The modelling kept source IDs without assuming each represents a distinct physical artefact, and separated historical municipality names from current names to make identity review explicit. OWL-RL gave scalable rule closure but not complete OWL 2 DL reasoning; HermiT provided stronger checks on the sample and fixtures, not the full dataset.