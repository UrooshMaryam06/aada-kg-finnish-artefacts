# Project Reflection

## What worked

The project turns a large catalogue into a reproducible RDF pipeline. The most effective choices were stable artefact keys, explicit source reconciliation, separate asserted and inferred graphs, and independent pandas checks for the competency questions.

## Scientific and engineering tradeoffs

The selected seven-sheet subset favors the Stone Age and does not claim to represent every Finnish archaeological object. Source IDs are retained rather than assumed to identify distinct physical artefacts. Historical municipality names are kept separate from current names so identity review is explicit.

OWL-RL provides broad rule closure efficiently, while HermiT provides complete OWL 2 DL checks on the sample and semantic fixtures. This was preferable to treating OWL-RL closure as complete OWL 2 DL reasoning.

## Remaining limitations

Full HermiT realization exceeded the workstation execution limit. GraphDB accepts the repository and import procedures but requires a reachable licensed runtime. Protégé GUI checks remain pending. Live federation outputs depend on external endpoint availability.

## Lessons

The work showed that data normalization and URI reconciliation are at least as important as ontology modeling. Honest cached evidence, frozen hashes and explicit partial badges are necessary when interactive tools or external services are unavailable.
