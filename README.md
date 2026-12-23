# AADA Knowledge Graph

## Submission and verification

The [final verification report](docs/FINAL_VERIFICATION_REPORT.md), [consolidated results](docs/SCIENTIFIC_RESULTS.md), and [ten-minute demo](docs/FINAL_DEMO_SCRIPT.md) describe the frozen project and the checks actually executed. See [the GraphDB execution report](docs/GRAPHDB_EXECUTION_REPORT.md) and [Protégé checklist](docs/PROTEGE_DEMONSTRATION.md) for the outstanding GUI and repository checks.

To repeat verification from the working project after installing dependencies, run:

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py scripts/aada.py audit-submission
& $py scripts/aada.py audit-semantics --hermit-jar .deps/hermit.jar --ecj-jar .deps/ecj.jar
& $py scripts/aada.py audit-external
& $py scripts/aada.py test
& $py scripts/package_submission.py
```

The curated ZIP includes the full combined Turtle graph, the separate reviewed outbound links, sample and schema serializations, and audit evidence. It excludes raw publisher workbooks, third-party binaries, GraphDB licences and redundant large RDF serializations. Use the ZIP's SHA256SUMS to verify its contents. The `audit-submission` command is for the original working project, where all eleven frozen serializations and the full closure are present. In an unpacked ZIP, use `download`, `convert`, `validate` and `reason --full` to independently regenerate and validate the omitted derivatives. Regenerated RDF serializations can differ bytewise while remaining graph-isomorphic. The version record includes attribution and noncommercial-use language. [AADA v1 record](https://zenodo.org/records/10846809)

AI311 Knowledge Representation and Problem Solving · Team 6 · Fall 2026

Uroosh Maryam (2024650), Emaan Fatima (2024154), Mazhar Guftar (2024286). Instructor Engr. Aneeqa Ramzan.

## Team work division

- **Uroosh Maryam** built and integrated the core knowledge-graph pipeline, ontology and project implementation, and shared responsibility with Emaan for the GraphDB setup and query evidence.
- **Emaan Fatima** shared responsibility for the GraphDB repository setup, imports, inference checks and query execution, and prepared the final written report.
- **Mazhar Guftar** completed earlier project work and evidence, including the modelling and Protégé checks, and later developed the redesigned offline frontend and its report sections.

AADA combines three Finnish archaeological catalogues. This project represents artefacts, find sites, municipalities, museums, periods, and typological identifications in RDF. OWL lets the graph infer categories such as Iron Age bronze, while SPARQL answers questions that otherwise span several worksheets. The seven selected sheets have 33,660 catalogue rows across the Stone, Bronze and Iron Ages. [AADA dataset](https://doi.org/10.5281/zenodo.10846809) · [Scientific Data article](https://doi.org/10.1038/s41597-024-03602-8)

## Install in PowerShell

```powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
```

Python 3.13.7 and Java 8u491 were used for the local workflow. Refer to the HermiT guide for the independent Java tools. GraphDB 11 has separate runtime and license requirements.

## Reproduce M3

```powershell
& $py scripts/aada.py download
& $py scripts/aada.py audit
& $py scripts/aada.py preprocess
& $py scripts/aada.py build-ontology
& $py scripts/aada.py build-sample
& $py scripts/aada.py reason
& $py scripts/aada.py reason --hermit-jar .deps/hermit.jar --ecj-jar .deps/ecj.jar
& $py scripts/aada.py query --sample
& $py scripts/aada.py test
```

Existing workbooks can support the audit and preprocessing if archive acquisition is temporarily unavailable. The archive manifest and checksum comparison show which copy was validated. Open [aada_sample.owl](ontology/aada_sample.owl) or [aada_tbox.owl](ontology/aada_tbox.owl) in Protégé. The sample is written independently in [manual_sample.ttl](data/samples/manual_sample.ttl). Its source rows and expected classifications are listed in [sample_annotations.csv](data/samples/sample_annotations.csv).

## Reproduce M4

```powershell
& $py scripts/aada.py convert
& $py scripts/aada.py validate
& $py scripts/aada.py reason --full
& $py scripts/aada.py reason --schema --hermit-jar .deps/hermit.jar --ecj-jar .deps/ecj.jar
& $py scripts/aada.py query --municipality Turku --bounds 60 61 21 25
& $py scripts/aada.py link
& $py scripts/aada.py link-candidates
& $py scripts/aada.py federate
& $py scripts/aada.py visualize
& $py scripts/aada.py query --graphdb --endpoint http://localhost:7200/repositories/aada
```

Use [GraphDB setup](docs/GRAPHDB_SETUP.md) before running the last command. The full asserted graph, asserted schema and data, reviewed external links, and reasoner derivatives are written under `outputs/`. Local queries save CSVs and compare all applicable rows to pandas computations. `federate` evaluates the local patterns, requests the matching external IRIs in batches, and joins the results in Python. The standalone SERVICE queries run as written on GraphDB once configured. The optional full HermiT run exceeded its execution limit on this workstation. Review [project status](PROJECT_STATUS.md), [compliance](docs/FINAL_COMPLIANCE_AUDIT.md), and [limitations](docs/LIMITATIONS.md) for actual run evidence.

## Run the redesigned frontend

From the project root, start the offline, zero-build report frontend:

```powershell
$env:PYTHONPATH="D:\GIKI\KPR Project\.deps;D:\GIKI\KPR Project\src"
python frontend/server.py
```

Open `http://127.0.0.1:8000`. The report has Overview, Data & Provenance, Artefact Explorer, Map, Ontology, Reasoning, Query Console, Linking, Visualizations and Compliance pages. It reads catalogue, ontology, query and audit evidence from the generated project files. GraphDB and full-corpus HermiT results are marked partial when they have not run. Stop the server with `Ctrl+C`.

To refresh the local evidence and the frontend's test count, run these from the project root:

```powershell
$env:PYTHONPATH="D:\GIKI\KPR Project\.deps;D:\GIKI\KPR Project\src"
python scripts/aada.py convert
python scripts/aada.py validate
python scripts/aada.py reason --full
python scripts/aada.py query
python scripts/aada.py audit-submission
python scripts/aada.py test
```
