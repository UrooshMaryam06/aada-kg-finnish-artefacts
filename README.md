# AADA Discovery · Finnish Archaeological Knowledge Graph

**[Open the live catalogue](https://aada-discovery.pages.dev/)** · [Explore artefacts](https://aada-discovery.pages.dev/artefacts) · [Browse the map](https://aada-discovery.pages.dev/map) · [Run a query](https://aada-discovery.pages.dev/queries) · [Read the report](docs/AADA_Knowledge_Graph_IEEE_Report.md)

AADA Discovery connects **33,660 archaeological records** from Finland’s Stone, Bronze and Iron Ages. Follow an object from its museum catalogue number to its find site, inspect the RDF behind its description, or ask a question across collections.

The project combines a reproducible RDF and OWL research pipeline with a responsive public catalogue hosted on Cloudflare Pages. The website reads a published snapshot of AADA v1. The repository includes the code, query evidence and documentation needed to examine how each result was produced.

## Try it in two minutes

1. Search for [KM_13714](https://aada-discovery.pages.dev/artefacts?q=KM_13714). Open the bronze axe to see its archive photograph, material, period and collection.
2. Open [KM_347](https://aada-discovery.pages.dev/artefacts/KM_347), a stone adze from Inkoo. Follow **Show find site on map** to Långvik, then select **View artefacts** to see records associated with that site.
3. In the [knowledge graph](https://aada-discovery.pages.dev/knowledge-graph), select a class and follow a relationship. Use the Turtle preview on an artefact page to compare the model with a specific record.
4. Run [CQ4 for Turku](https://aada-discovery.pages.dev/queries?cq=4&municipality=Turku&run=1). The reference dataset returns **718 results**. Open the SPARQL panel to inspect the question behind the table.

## Collection at a glance

| Period | Catalogue records | Records with a published photo |
| --- | ---: | ---: |
| [Stone Age](https://aada-discovery.pages.dev/artefacts?period=StoneAge) | 30,142 | 1,599 |
| [Bronze Age](https://aada-discovery.pages.dev/artefacts?period=BronzeAge) | 167 | 8 |
| [Iron Age](https://aada-discovery.pages.dev/artefacts?period=IronAge) | 3,351 | 43 |
| **Total** | **33,660** | **1,650** |

The combined graph contains **684,058 triples**. It describes 12,314 sites, 364 municipalities and 33 museum identifiers. The map displays 12,214 sites with consistent coordinate pairs. The remaining sites are still searchable in the catalogue.

Photo coverage reflects the current web release. A catalogue photo reference can exist without a published image. Some photographs show multiple objects, so **1,643 distinct photographs** cover 1,650 records. The gallery prioritises available photographs and keeps the remaining records searchable.

[Collection statistics](docs/SCIENTIFIC_RESULTS.md) · [Field definitions](docs/DATA_DICTIONARY.md) · [Data provenance](https://aada-discovery.pages.dev/data) · [Limitations](docs/LIMITATIONS.md)

## How the application works

| Layer | Implementation | Responsibility |
| --- | --- | --- |
| Catalogue interface | [HTML](public/index.html), [JavaScript](public/app.js), [CSS](public/catalogue.css) | Responsive navigation, period filters, search, pagination, record details and RDF export |
| Interactive map | [Leaflet and OpenStreetMap](public/map.js) | Groups site locations into clusters and links selected sites back to catalogue records |
| Research interface | [Research views](public/research.js) and [Oxigraph worker](public/sparql.js) | Ontology exploration, saved evidence and local read-only SPARQL SELECT queries |
| Request handling | [Cloudflare Worker](worker.mjs) and [API](api.mjs) | Resolves page routes and runs parameterised queries against the database |
| Data preparation | [Build script](build.py) | Checks the submission archive, joins records to RDF descriptions and generates SQLite, SQL, figures and evidence |
| Storage | [Local server](local.mjs) and Cloudflare D1 | Uses the same API handlers with SQLite locally and the `DB` binding in production |

### From a search to a record

The browser sends a same-origin request to the Worker. The API applies the selected filters and returns a page of matching rows. The browser uses the artefact key to look up a photograph in the [photo index](public/photos/index.json). Opening the record retrieves its metadata and Turtle description. The original catalogue key connects these views.

| Example request | Response |
| --- | --- |
| [`GET /api/artefacts?period=BronzeAge`](https://aada-discovery.pages.dev/api/artefacts?period=BronzeAge) | Matching rows, total count and pagination |
| [`GET /api/artefact?key=KM_13714`](https://aada-discovery.pages.dev/api/artefact?key=KM_13714) | One record with RDF and mapping status |
| [`GET /api/map?period=BronzeAge`](https://aada-discovery.pages.dev/api/map?period=BronzeAge) | Site locations grouped by period and coordinates |
| [`GET /api/query/cq1`](https://aada-discovery.pages.dev/api/query/cq1) | Iron Age bronze artefacts, with paginated bindings |

**Query execution.** CQ1–CQ8 run against the catalogue database. CQ9–CQ11 display archived federation results. The advanced editor runs SELECT queries in the browser against the sample or full graph. The [reasoning page](https://aada-discovery.pages.dev/research/reasoning) presents evidence from recorded runs. The full graph requires more browser memory than the sample.

## Run the website locally

Use **Python 3.11+** and **Node.js 24+** with built-in SQLite support. Run these commands from the repository root. The web build uses the Python standard library and the checked-in research archive.

```sh
git clone https://github.com/UrooshMaryam06/aada-kg-finnish-artefacts.git
cd aada-kg-finnish-artefacts
python build.py
node local.mjs
```

Open **[localhost on port 8787](http://127.0.0.1:8787/)**. Set `PORT` to use a different port. Stop the server with Ctrl+C. Run the build again after changing the source data, ontology or evidence.

The build reads [normalised records](data/processed/normalized.csv) and [the research archive](submission/AADA-Team6.zip). It verifies the archive checksum and checks that every record has a corresponding RDF subject. Generated files go into `build/`, `public/evidence/` and `public/figures/`.

### Verify the website

Keep the local server running. In a second PowerShell terminal, run the API checks.

```powershell
$env:AADA_URL = 'http://127.0.0.1:8787'
python check-data.py
```

The [data checks](check-data.py) compare all eight local query result sets against archived bindings and check search, empty results, record details and three federation snapshots.

The [browser checks](check-browser.mjs) cover 12 routes at 320, 768 and 1280 pixels. With a dedicated local Chrome test instance listening on debugging port 9433, run `node check-browser.mjs` in the same terminal. Set `AADA_FULL_GRAPH=1` to include a full-graph SELECT. The [demo recorder](submission/record-demo.cjs) uses Playwright Chromium and targets the live website.

## Deploy to Cloudflare

The public website uses **Cloudflare Pages Direct Upload** with a D1 database bound as `DB`. Publishing a Git commit and deploying the website are separate operations.

1. Run `python build.py` and verify the local site.
2. Run `python package-pages.py` to build the Pages archives.
3. For the existing **aada-discovery** project, confirm the production D1 binding and upload **`build/aada-production.zip`** as the production deployment.
4. Open the homepage, check the Bronze Age total of 167, inspect KM_13714 and run CQ4 for Turku.

For a **new database**, configure the `DB` binding first. The import archive contains a setup endpoint. Use it only in a restricted setup deployment, complete the import at `/catalogue-setup`, then replace it with the production archive. Keep credentials in Cloudflare or your authenticated Wrangler session.

[deploy.ps1](deploy.ps1) provides a separate Workers deployment path using [wrangler.jsonc](wrangler.jsonc). It provisions a versioned D1 database, checks the joined record count and deploys the Worker with its assets.

## Research and reproducibility

The research pipeline transforms seven worksheets from three catalogues into RDF. OWL reasoning derives additional classifications. For example, the graph identifies **877 Iron Age bronze objects** by combining period and artefact class. Those objects belong to the Iron Age count in the table above.

[Final verification](docs/FINAL_VERIFICATION_REPORT.md) · [GraphDB execution](docs/GRAPHDB_EXECUTION_REPORT.md) · [Protégé checklist](docs/PROTEGE_DEMONSTRATION.md) · [Ten-minute demonstration](docs/FINAL_DEMO_SCRIPT.md)

<details>
<summary><strong>Reproduce the research pipeline and audits</strong></summary>

### Install in PowerShell

```powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
& $py -m pip install -r requirements.txt
```

Python 3.13.7 and Java 8u491 were used for the local workflow. Refer to the HermiT guide for the independent Java tools. GraphDB 11 has separate runtime and license requirements.

### Reproduce M3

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

Existing workbooks can support the audit and preprocessing if archive acquisition is temporarily unavailable. The archive manifest and checksum comparison show which copy was validated.

Open [aada_sample.owl](ontology/aada_sample.owl) or [aada_tbox.owl](ontology/aada_tbox.owl) in Protégé. The sample is written independently in [manual_sample.ttl](data/samples/manual_sample.ttl). Its source rows and expected classifications are listed in [sample_annotations.csv](data/samples/sample_annotations.csv).

### Reproduce M4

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

Use [GraphDB setup](docs/GRAPHDB_SETUP.md) before running the last command.

The full asserted graph, asserted schema and data, reviewed external links, and reasoner derivatives are written under `outputs/`. Local queries save CSVs and compare all applicable rows to pandas computations.

`federate` evaluates the local patterns, requests the matching external IRIs in batches, and joins the results in Python. The standalone SERVICE queries run as written on GraphDB once configured.

The optional full HermiT run exceeded its execution limit on this workstation. Review [project status](PROJECT_STATUS.md), [compliance](docs/FINAL_COMPLIANCE_AUDIT.md), and [limitations](docs/LIMITATIONS.md) for actual run evidence.

To repeat verification from the working project after installing dependencies, run:

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py scripts/aada.py audit-submission
& $py scripts/aada.py audit-semantics --hermit-jar .deps/hermit.jar --ecj-jar .deps/ecj.jar
& $py scripts/aada.py audit-external
& $py scripts/aada.py test
& $py scripts/package_submission.py
```

The curated ZIP includes the full combined Turtle graph, the separate reviewed outbound links, sample and schema serializations, and audit evidence. It excludes raw publisher workbooks, third-party binaries, GraphDB licences and redundant large RDF serializations. Use the ZIP's `SHA256SUMS` to verify its contents.

The `audit-submission` command is for the original working project, where all eleven frozen serializations and the full closure are present. In an unpacked ZIP, use `download`, `convert`, `validate` and `reason --full` to independently regenerate and validate the omitted derivatives. Regenerated RDF serializations can differ bytewise while remaining graph-isomorphic. The version record includes attribution and noncommercial-use language.


### Offline research report

After installing the research dependencies, run the following from the project root in PowerShell.

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
python frontend/server.py
```

Open [the offline report](http://127.0.0.1:8000/). To use that server for the discovery site's record metadata, set `AADA_BACKEND_URL=http://127.0.0.1:8000` before starting Node. The archived graph supplies the RDF descriptions.

</details>

## Sources and attribution

- **Catalogue** — Pesonen et al. (2024), *Archaeological Artefact Database of Finland*. [AADA v1](https://doi.org/10.5281/zenodo.10846809) · [Scientific Data article](https://doi.org/10.1038/s41597-024-03602-8)
- **Photographs** — Moilanen, Pesonen, Saipio, Tiilikkala and Sanwal (2024), together with Pesonen et al. (2024). [AADA photograph repository](https://zenodo.org/records/11256533)
- **Map** — [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [Natural Earth](https://www.naturalearthdata.com/) and [Leaflet](https://leafletjs.com/)
- **SPARQL engine** — [Oxigraph](https://github.com/oxigraph/oxigraph) with [bundled licence notices](public/vendor/oxigraph/THIRD-PARTY.txt)

The publishers request attribution and specify noncommercial use for the data and photographs. Review the source records before reuse. See the [project references](docs/REFERENCES.md) for the complete bibliography.

## Team 6

**AI311 · Knowledge Representation and Problem Solving**<br>
Ghulam Ishaq Khan Institute of Engineering Sciences and Technology · Fall 2026<br>
Instructor — Engr. Aneeqa Ramzan

| Contributor | Student ID | Contributions |
| --- | --- | --- |
| Uroosh Maryam | 2024650 | Knowledge graph pipeline, ontology, integration and shared GraphDB work |
| Emaan Fatima | 2024154 | GraphDB imports, inference checks, query evidence and final report |
| Mazhar Guftar | 2024286 | Modelling and Protégé evidence, report sections, offline interface, public catalogue, API integration and Cloudflare hosting |
