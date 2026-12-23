# AADA Slide Evidence Audit

## Status table

| # | Item | Status | Summary |
|---:|---|---|---|
| 1 | Target users and use case | PARTIAL | Archaeological catalogue users/researchers and cross-sheet querying are supported; no explicit named persona or formal use-case section exists. |
| 2 | Class hierarchy, reused vocabularies and namespaces | FOUND | 21 classes, 9 object properties, 8 local datatype properties, and reused DCTerms, WGS84, RDF/RDFS/OWL/XSD namespaces are in the T-Box. |
| 3 | External links and 3-5 real examples | FOUND | 21 outbound triples include 9 `owl:sameAs` and 12 `skos:exactMatch` reviewed links. |
| 4 | Turtle OWL axioms | FOUND | Enumeration, intersection, union, complement, cardinality, ranges, functional and inverse-functional properties are present. |
| 5 | All 11 competency questions and saved counts | FOUND | 8 local queries have saved RDFLib/pandas evidence; 3 federated queries have saved endpoint-bind-join evidence. |
| 6 | Python RDF generation, OWL-RL and SPARQL code/output | FOUND | Implemented in conversion, reasoning and querying modules; saved metrics and validation CSV exist. |
| 7 | Federated code and results; SERVICE vs Python joins | PARTIAL | Python local-bind/remote-endpoint joins are implemented and saved. Standalone SERVICE files exist, but GraphDB did not execute them successfully. |
| 8 | GraphDB repository, endpoint and public/localhost status | PARTIAL | Repository and localhost endpoint are present, but live reachability and public exposure are not established; use is local-only in repository evidence. |
| 9 | Existing screenshots | PARTIAL | 6 Protégé and 4 GraphDB screenshots are copied here. OWLViz, a frontend screenshot and GraphDB visual graph screenshot are absent. |
| 10 | Frontend/backend run instructions and connection | PARTIAL | Frontend and local APIs run together in one Python HTTP server. It is connected to local files/RDFLib, not to a live GraphDB backend. |
| 11 | Manual screenshots not yet captured | MISSING | OWLViz, GraphDB visual graph, live frontend, before/after reasoning, and live query screens need manual captures. |

## 1. Target users and use case

**PARTIAL**

`README.md:30-31`

```text
AADA combines three Finnish archaeological catalogues. This project represents artefacts, find sites, municipalities, museums, periods, and typological identifications in RDF. OWL lets the graph infer categories such as Iron Age bronze, while SPARQL answers questions that otherwise span several worksheets. The seven selected sheets have 33,660 catalogue rows across the Stone, Bronze and Iron Ages. [AADA dataset](https://doi.org/10.5281/zenodo.10846809)
```

`docs/AADA_Knowledge_Graph_IEEE_Report.md:15-17`

```text
Archaeological catalogues distribute related information across records and spreadsheets: an artefact may have an identifier, type, material, period, find site, museum, and photograph reference. Queries connecting these concepts require joins and consistent identifiers. AADA provides a detailed resource covering Finnish prehistoric artefacts and typological identifications [1], [2], making it a useful knowledge-representation case.
```

Needed for a stronger slide claim: an explicit intended-user/persona section (for example archaeologists, curators, researchers, or students) and a formal one-sentence use-case statement.

## 2. Class hierarchy, reused vocabularies and namespaces

**FOUND**

`docs/ONTOLOGY_DESIGN.md:3-7`

```text
The 21 named classes are 16 core classes and five defined classes. Artefact is the parent of StoneTool, Amber, BronzeObject, IronArtefact, SilverGoldArtefact and Bead. Supporting classes are ArchaeologicalSite, Municipality, Museum, Collection, Period, SubPeriod, Material, Photograph and TypeIdentification. The five defined classes are explained in the [axiom guide](OWL_AXIOMS_EXPLAINED.md).

The nine object properties link typed resources. Eight start at Artefact. The remaining one connects a site to a municipality.
```

`ontology/aada_tbox.ttl:1-7`

```text
@prefix aada: <https://w3id.org/aada-kg/> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix geo1: <http://www.w3.org/2003/01/geo/wgs84_pos#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
```

`ontology/aada_tbox.ttl:64-82`

```text
aada:artefactTypeLabel a owl:DatatypeProperty ;
    rdfs:label "artefact Type Label"@en ;
    rdfs:domain aada:Artefact ;
    rdfs:range xsd:string .

aada:certainty a owl:DatatypeProperty ;
    rdfs:label "certainty"@en ;
    rdfs:domain aada:TypeIdentification ;
    rdfs:range xsd:integer .

aada:collectionNumber a owl:DatatypeProperty ;
    rdfs:label "collection Number"@en ;
    rdfs:domain aada:Artefact ;
    rdfs:range xsd:string ;
    rdfs:subPropertyOf dcterms:identifier .
```

## 3. External links

**FOUND**

`outputs/rdf/aada_external_links.ttl:4-20`

```text
<https://w3id.org/aada-kg/material/Amber> skos:exactMatch <http://dbpedia.org/resource/Amber>,
        <http://www.wikidata.org/entity/Q25381> .

<https://w3id.org/aada-kg/material/Bronze> skos:exactMatch <http://dbpedia.org/resource/Bronze>,
        <http://www.wikidata.org/entity/Q34095> .

<https://w3id.org/aada-kg/material/Gold> skos:exactMatch <http://dbpedia.org/resource/Gold>,
        <http://www.wikidata.org/entity/Q897> .

<https://w3id.org/aada-kg/material/Iron> skos:exactMatch <http://dbpedia.org/resource/Iron>,
        <http://www.wikidata.org/entity/Q677> .
```

`outputs/rdf/aada_external_links.ttl:22-38`

```text
<https://w3id.org/aada-kg/municipality/Eura> owl:sameAs <http://www.wikidata.org/entity/Q999868> .
<https://w3id.org/aada-kg/municipality/Kurikka> owl:sameAs <http://www.wikidata.org/entity/Q6016> .
<https://w3id.org/aada-kg/municipality/Lahti> owl:sameAs <http://www.wikidata.org/entity/Q28911> .
<https://w3id.org/aada-kg/municipality/Raasepori> owl:sameAs <http://www.wikidata.org/entity/Q633371> .
<https://w3id.org/aada-kg/municipality/Sastamala> owl:sameAs <http://www.wikidata.org/entity/Q1001927> .
<https://w3id.org/aada-kg/municipality/Turku> owl:sameAs <http://www.wikidata.org/entity/Q38511> .
<https://w3id.org/aada-kg/museum/KM> owl:sameAs <http://www.wikidata.org/entity/Q1418136> .
<https://w3id.org/aada-kg/museum/TMM> owl:sameAs <http://www.wikidata.org/entity/Q18346797> .
<https://w3id.org/aada-kg/museum/%C3%85M> owl:sameAs <http://www.wikidata.org/entity/Q2356485> .
```

Examples: 3 Wikidata museum/municipality `owl:sameAs` links and 4 material `skos:exactMatch` links to Wikidata/DBpedia. The file verifies all 21 outbound triples: 9 `sameAs` and 12 `exactMatch`.

## 4. Ontology axioms in Turtle

**FOUND**

Enumeration:

`ontology/aada_tbox.ttl:228-232`

```text
aada:Period a owl:Class ;
    rdfs:label "Period"@en ;
    rdfs:comment "One of the three broad periods of Finnish prehistory used in AADA."@en ;
    owl:equivalentClass [ a owl:Class ;
            owl:oneOf ( <https://w3id.org/aada-kg/period/StoneAge> <https://w3id.org/aada-kg/period/BronzeAge> <https://w3id.org/aada-kg/period/IronAge> ) ] .
```

Intersection and existential/universal restrictions:

`ontology/aada_tbox.ttl:22-30`

```text
aada:FoundAtSiteArtefact a owl:Class ;
    rdfs:label "Found At Site Artefact"@en ;
    rdfs:comment "An artefact with a recorded find site and only archaeological-site fillers."@en ;
    owl:equivalentClass [ a owl:Class ;
            owl:intersectionOf ( aada:Artefact [ a owl:Restriction ;
                        owl:onProperty aada:foundAt ;
                        owl:someValuesFrom aada:ArchaeologicalSite ] [ a owl:Restriction ;
                        owl:allValuesFrom aada:ArchaeologicalSite ;
                        owl:onProperty aada:foundAt ] ) ] .
```

Union:

`ontology/aada_tbox.ttl:155-159`

```text
aada:MetalArtefact a owl:Class ;
    rdfs:label "Metal Artefact"@en ;
    rdfs:comment "A member of at least one of the three designated metal artefact classes."@en ;
    owl:equivalentClass [ a owl:Class ;
            owl:unionOf ( aada:BronzeObject aada:IronArtefact aada:SilverGoldArtefact ) ] .
```

Complement:

`ontology/aada_tbox.ttl:40-44`

```text
aada:NonMetalArtefact a owl:Class ;
    rdfs:label "Non Metal Artefact"@en ;
    rdfs:comment "An artefact whose membership in the metal union is logically excluded."@en ;
    owl:equivalentClass [ a owl:Class ;
            owl:intersectionOf ( aada:Artefact [ a owl:Class ;
                        owl:complementOf aada:MetalArtefact ] ) ] .
```

Cardinality:

`ontology/aada_tbox.ttl:47-54`

```text
aada:PhotographedArtefact a owl:Class ;
    rdfs:label "Photographed Artefact"@en ;
    rdfs:comment "An artefact with at least one Photograph reference."@en ;
    owl:equivalentClass [ a owl:Class ;
            owl:intersectionOf ( aada:Artefact [ a owl:Restriction ;
                        owl:minQualifiedCardinality "1"^^xsd:nonNegativeInteger ;
                        owl:onClass aada:Photograph ;
                        owl:onProperty aada:hasPhoto ] ) ] .
```

Range declarations/restrictions:

`ontology/aada_tbox.ttl:80-112`

```text
aada:hasMaterial a owl:ObjectProperty ;
    rdfs:domain aada:Artefact ;
    rdfs:range aada:Material .

aada:hasSubPeriod a owl:ObjectProperty ;
    rdfs:domain aada:Artefact ;
    rdfs:range aada:SubPeriod .

aada:heldBy a owl:FunctionalProperty,
        owl:ObjectProperty ;
    rdfs:domain aada:Artefact ;
    rdfs:range aada:Museum .

aada:latitude a owl:DatatypeProperty ;
    rdfs:domain aada:ArchaeologicalSite ;
    rdfs:range xsd:decimal .
```

Functional and inverse-functional properties:

`ontology/aada_tbox.ttl:90-94`, `ontology/aada_tbox.ttl:178-192`

```text
aada:heldBy a owl:FunctionalProperty,
        owl:ObjectProperty ;
    rdfs:domain aada:Artefact ;
    rdfs:range aada:Museum .

aada:hasPhoto a owl:InverseFunctionalProperty,
        owl:ObjectProperty ;
    rdfs:domain aada:Artefact ;
    rdfs:range aada:Photograph .

aada:foundAt a owl:FunctionalProperty,
        owl:ObjectProperty ;
    rdfs:domain aada:Artefact ;
    rdfs:range aada:ArchaeologicalSite .
```

## 5. Competency questions

**FOUND**

Saved local counts and status:

`outputs/query_results/full/query_validation.csv:1-9`

```text
query,rows,status
cq01,877,PASS
cq02,76,PASS
cq03,41,PASS
cq04,718,PASS
cq05,33660,PASS
cq06,33660,PASS
cq07,26952,PASS
cq08,2447,PASS
```

### CQ1

`queries/local/cq01_iron_age_bronze.rq:1-12`, saved count 877.

```sparql
PREFIX aada: <https://w3id.org/aada-kg/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT DISTINCT ?artefact WHERE {
  ?artefact a aada:BronzeObject ; aada:hasPhase <https://w3id.org/aada-kg/period/IronAge> .
} ORDER BY ?artefact
```

### CQ2

`queries/local/cq02_multiperiod_sites.rq:8-13`, saved count 76.

```sparql
SELECT ?site (COUNT(DISTINCT ?period) AS ?periodCount) WHERE {
  ?artefact aada:foundAt ?site ; aada:hasPhase ?period .
}
GROUP BY ?site
HAVING (COUNT(DISTINCT ?period) > 1)
ORDER BY ?site
```

### CQ3

`queries/local/cq03_museum_period.rq:8-13`, saved count 41.

```sparql
SELECT ?museum ?period (COUNT(DISTINCT ?artefact) AS ?artefactCount) WHERE {
  ?artefact aada:heldBy ?museum ; aada:hasPhase ?period .
}
GROUP BY ?museum ?period
ORDER BY ?museum ?period
```

### CQ4

`queries/local/cq04_municipality.rq:8-13`, saved count 718.

```sparql
SELECT DISTINCT ?artefact WHERE {
  VALUES ?municipalityName { "Turku" } # parameter: municipality
  ?artefact aada:foundAt/aada:locatedInMunicipality ?municipality .
  ?municipality rdfs:label ?municipalityName .
} ORDER BY ?artefact
```

### CQ5

`queries/local/cq05_photographs.rq:8-12`, saved count 33,660.

```sparql
SELECT DISTINCT ?artefact WHERE {
  ?artefact aada:hasPhoto ?photo .
} ORDER BY ?artefact
```

### CQ6

`queries/local/cq06_metal_status.rq:8-15`, saved count 33,660.

```sparql
SELECT DISTINCT ?artefact ?status WHERE {
  ?artefact rdf:type/rdfs:subClassOf* aada:Artefact .
  BIND(EXISTS { ?artefact rdf:type/rdfs:subClassOf* aada:MetalArtefact } AS ?metal)
  BIND(EXISTS { ?artefact rdf:type/rdfs:subClassOf* aada:NonMetalArtefact } AS ?nonmetal)
  BIND(IF(?metal, "Inferred metal", IF(?nonmetal, "Inferred non-metal", "Unclassified")) AS ?status)
} ORDER BY ?artefact
```

### CQ7

`queries/local/cq07_certainty.rq:8-12`, saved count 26,952.

```sparql
SELECT DISTINCT ?artefact WHERE {
  ?artefact aada:identifiedAs/aada:certainty ?certainty .
  FILTER (?certainty = 1)
} ORDER BY ?artefact
```

### CQ8

`queries/local/cq08_bounding_box.rq:8-15`, saved count 2,447.

```sparql
SELECT DISTINCT ?site ?latitude ?longitude WHERE {
  VALUES (?minLat ?maxLat ?minLon ?maxLon) { (60.0 61.0 21.0 25.0) } # parameter: bounds
  ?site aada:latitude ?latitude ; aada:longitude ?longitude .
  FILTER (?latitude >= ?minLat && ?latitude <= ?maxLat &&
          ?longitude >= ?minLon && ?longitude <= ?maxLon)
} ORDER BY ?site
```

### CQ9

`queries/federated/cq09_population.rq:8-16`, saved 27 rows.

```sparql
SELECT DISTINCT ?municipality ?entity ?population WHERE {
  ?artefact aada:hasPhase <https://w3id.org/aada-kg/period/StoneAge> ;
            aada:foundAt/aada:locatedInMunicipality ?municipality .
  ?municipality a aada:Municipality ; owl:sameAs ?entity .
  FILTER (STRSTARTS(STR(?entity), "http://www.wikidata.org/entity/"))
  SERVICE <https://query.wikidata.org/sparql> {
    ?entity wdt:P1082 ?population .
  }
} ORDER BY ?municipality ?population
```

### CQ10

`queries/federated/cq10_museum_location.rq:8-20`, saved 2 rows.

```sparql
SELECT DISTINCT ?museum ?entity ?location ?coordinates WHERE {
  ?artefact a aada:BronzeObject ;
            aada:hasPhase <https://w3id.org/aada-kg/period/BronzeAge> ;
            aada:heldBy ?museum .
  ?museum owl:sameAs ?entity .
  FILTER (STRSTARTS(STR(?entity), "http://www.wikidata.org/entity/"))
  SERVICE <https://query.wikidata.org/sparql> {
    OPTIONAL { ?entity wdt:P131 ?location }
    OPTIONAL { ?entity wdt:P625 ?coordinates }
  }
} ORDER BY ?museum ?location ?coordinates
```

### CQ11

`queries/federated/cq11_material_description.rq:8-17`, saved 6 rows.

```sparql
SELECT DISTINCT ?material ?entity ?description WHERE {
  ?material a aada:Material ; skos:exactMatch ?entity .
  FILTER (STRSTARTS(STR(?entity), "http://dbpedia.org/resource/"))
  SERVICE <https://dbpedia.org/sparql> {
    VALUES ?descriptionPredicate { dbo:description dbo:abstract rdfs:comment }
    ?entity ?descriptionPredicate ?description .
    FILTER (LANGMATCHES(LANG(?description), "en"))
  }
} ORDER BY ?material ?description
```

Saved federation summary:

`outputs/query_results/federation/execution.json:1-19`

```json
[
  {"query": "cq09", "status": "success", "local_ids": 6, "rows": 27},
  {"query": "cq10", "status": "success", "local_ids": 2, "rows": 2},
  {"query": "cq11", "status": "success", "local_ids": 6, "rows": 6}
]
```

## 6. Python code and saved output

**FOUND**

RDF generation:

`src/aada_kg/conversion.py:16-31`

```python
def build_assertions(rows, sites=None):
    result = graph()
    if sites is None:
        sites = catalogue(rows)

    def entity(path, cls, title=""):
        node = AADA[path]
        result.add((node, RDF.type, AADA[cls]))
        if title:
            result.add((node, RDFS.label, Literal(title)))
        return node
```

`src/aada_kg/conversion.py:116-124`

```python
def convert():
    rows = read_csv(PROCESSED / "normalized.csv")
    sites = catalogue(rows)
    asserted = build_assertions(rows, sites)
    combined = build_schema() + asserted
    serialize(asserted, RDF_OUTPUT / "aada_asserted")
    serialize(combined, RDF_OUTPUT / "aada_combined")
```

OWL-RL reasoning:

`src/aada_kg/reasoning.py:11-26`

```python
def owlrl_run(full=False):
    from .conversion import RDF_OUTPUT
    label = "full" if full else "sample"
    path = RDF_OUTPUT / "aada_combined.ttl" if full else ONTOLOGY / "aada_sample.ttl"
    asserted = graph().parse(path)
    expanded = graph()
    expanded += asserted
    start = perf_counter()
    DeductiveClosure(OWLRL_Semantics).expand(expanded)
```

Saved OWL-RL output:

`outputs/reasoning/owlrl_full_metrics.json:1-13`

```json
{
  "asserted": 684058,
  "closure": 1287067,
  "inferred": 603009,
  "seconds": 416.51582410000265,
  "nonreflexive_sameas": 0,
  "classes": {
    "MetalArtefact": 2526,
    "NonMetalArtefact": 0,
    "IronAgeBronzeArtefact": 877,
    "PhotographedArtefact": 0,
    "FoundAtSiteArtefact": 0
  }
}
```

SPARQL execution:

`src/aada_kg/querying.py:82-122`

```python
def local_queries(sample=False, municipality="Turku", bounds=DEFAULT_BOUNDS):
    result, classified, taxonomy = _local_graph(sample)
    expected = {} if sample else expected_results(municipality, bounds)
    target = RESULTS / ("sample" if sample else "full")
    report = []
    for path in sorted((QUERY_ROOT / "local").glob("cq*.rq")):
        code = path.name[:4]
        if code == "cq06" and not (classified or taxonomy):
            report.append({"query": code, "status": "blocked: HermiT memberships required"})
            continue
        answer = result.query(render(path, municipality, bounds))
        fields = [str(field) for field in answer.vars]
        values = [tuple(str(value) if value is not None else "" for value in row) for row in answer]
        write_csv(target / f"{path.stem}.csv", [dict(zip(fields, row)) for row in values], fields)
```

`evidence/verification/pytest.log:1`

```text
.....................................                                    [100%]
37 passed in 3.97s
```

## 7. Federation code, results and execution mode

**PARTIAL**

Python bind-join implementation:

`src/aada_kg/linking.py:102-146`

```python
def federation(question=None):
    asserted = graph().parse(RDF_OUTPUT / "aada_combined.ttl")
    asserted.parse(RDF_OUTPUT / "aada_external_links.ttl")
    output = RESULTS / "federation"
    reports = []
    for code in (question,) if question else ("cq09", "cq10", "cq11"):
        path = next((QUERY_ROOT / "federated").glob(f"{code}_*.rq"))
        raw = path.read_text(encoding="utf-8")
        prefixes, body = raw.split("SELECT DISTINCT ", 1)
        local_header, remote = re.split(r"\bSERVICE <[^>]+> \{", body, maxsplit=1)
        local_rows = list(asserted.query(prefixes + "SELECT DISTINCT " + " ".join(local_vars) + " WHERE {" + local + "}"))
```

`src/aada_kg/linking.py:108-139`

```python
        # The query's own local graph pattern is also used to bind the remote VALUES block.
        local_header, remote = re.split(r"\bSERVICE <[^>]+> \{", body, maxsplit=1)
        terms, local = local_header.split("WHERE {", 1)
        local_vars = [item for item in terms.split() if item in {"?entity", "?municipality", "?museum", "?material"}]
        local_rows = list(asserted.query(prefixes + "SELECT DISTINCT " + " ".join(local_vars) + " WHERE {" + local + "}"))
        entities = sorted({row[local_vars.index("?entity")] for row in local_rows})
        values = " ".join(entity.n3() for entity in entities)
        query = prefixes + "SELECT DISTINCT " + " ".join(remote_vars) + " WHERE {\n" + "VALUES ?entity { " + values + " }\n" + remote_pattern + "\n}"
```

The saved run used Python joins: CQ9 27, CQ10 2, CQ11 6. It did not execute the `.rq` files directly through GraphDB `SERVICE`. Standalone `SERVICE` queries are present for CQ9-CQ11.

## 8. GraphDB repository and endpoint

**PARTIAL**

`config/graphdb_config.yaml:1-4`

```text
endpoint: http://localhost:7200/repositories/aada
repository: aada
timeout_seconds: 90
ruleset: owl2-rl
```

`graphdb/aada-repository.ttl:1-12`

```text
<#aada> a rep:Repository ;
    rep:repositoryID "aada" ;
    rdfs:label "AADA Knowledge Graph" ;
    rep:repositoryImpl [
        rep:repositoryType "graphdb:SailRepository" ;
        sr:sailImpl [
            gdb:repository-type "file-repository" ;
            gdb:ruleset "owl2-rl" ;
            gdb:check-for-inconsistencies "true" ;
            gdb:disable-sameAs "true" ;
            gdb:base-URL "https://w3id.org/aada-kg/"
        ]
    ] .
```

`outputs/query_results/graphdb/execution.json:1-8`

```json
{
  "endpoint": "http://localhost:7200/repositories/aada",
  "preflight": {
    "status": "network failure",
    "detail": "<urlopen error [WinError 10061] No connection could be made..."
  },
  "queries": []
}
```

Repository name: `aada`. Endpoint: `http://localhost:7200/repositories/aada`. It is configured only as localhost; no public URL or public deployment is present. Live GraphDB preflight failed because nothing was listening at the endpoint.

## 9. Existing screenshots

**PARTIAL**

Copied existing screenshots:

- Protégé asserted hierarchy: [slide_evidence/images/protege_01_asserted_hierarchy.png](images/protege_01_asserted_hierarchy.png)
- Protégé inferred hierarchy: [slide_evidence/images/protege_02_inferred_hierarchy.png](images/protege_02_inferred_hierarchy.png)
- Protégé individuals/inferred types: [slide_evidence/images/protege_03_individual_inferred_types.png](images/protege_03_individual_inferred_types.png)
- Protégé inconsistency explanation: [slide_evidence/images/protege_04_inconsistency_explanation.png](images/protege_04_inconsistency_explanation.png)
- Protégé property characteristics: [slide_evidence/images/protege_05_property_characteristics.png](images/protege_05_property_characteristics.png)
- Protégé OntoGraf: [slide_evidence/images/protege_06_ontograf.png](images/protege_06_ontograf.png)
- GraphDB repository triple count: [slide_evidence/images/graphdb_01_repository_triple_count.png](images/graphdb_01_repository_triple_count.png)
- GraphDB CQ2: [slide_evidence/images/graphdb_02_cq02.png](images/graphdb_02_cq02.png)
- GraphDB CQ3: [slide_evidence/images/graphdb_03_cq03.png](images/graphdb_03_cq03.png)
- GraphDB CQ6: [slide_evidence/images/graphdb_04_cq06.png](images/graphdb_04_cq06.png)

No OWLViz screenshot, frontend screenshot, or GraphDB visual graph screenshot exists in the repository.

## 10. Frontend and backend run instructions/connection

**PARTIAL**

Frontend run:

`README.md:69-75`

```text
From the project root, start the offline, zero-build report frontend:

```powershell
$env:PYTHONPATH="D:\GIKI\KPR Project\.deps;D:\GIKI\KPR Project\src"
python frontend/server.py
```

Open `http://127.0.0.1:8000`.
```

Backend: the server itself at `127.0.0.1:8000` serves both static frontend files and JSON APIs.

`frontend/server.py:782-783`

```python
if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("AADA frontend running at http://127.0.0.1:8000")
    server.serve_forever()
```

Connection:

`frontend/js/api.js:7-11`

```javascript
export async function getJson(path) {
  const response = await fetch(path, {headers: {"Accept": "application/json"}});
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
  return data;
}
```

`frontend/js/queries.js:77-82`

```javascript
  questions=await getJson("/api/queries");
  showCards();
  state(`Loaded ${questions.length} SPARQL competency questions. CQ9–CQ11 show saved federated endpoint evidence.`);
  document.getElementById("runGraphDB").disabled=true;
  document.getElementById("runGraphDB").title="Live GraphDB preflight failed. Cached evidence is available.";
```

The frontend is connected to its Python HTTP API and reads saved CSV/JSON/RDF evidence. It is not connected to a live GraphDB endpoint; GraphDB execution is disabled and cached evidence is displayed.

## 11. Manual screenshot checklist

**MISSING**

- Take Protégé asserted class hierarchy.
- Take Protégé inferred class hierarchy before/after HermiT.
- Take Protégé individual-inferred-types and inconsistency examples.
- Take Protégé OntoGraf and OWLViz.
- Take GraphDB visual graph.
- Take GraphDB live query result screens for CQ1, CQ2, CQ3 and CQ6.
- Take frontend overview and query-console screenshots.

## Checklist of screenshots I must take manually

1. **Protégé asserted hierarchy**
   - Run:
     ```powershell
     & '.deps/protege/Protege-5.6.9/run.bat' (Resolve-Path 'ontology/aada_sample.owl').Path
     ```
   - Open Entities → Classes and expand Artefact.
   - Capture StoneTool, Amber, BronzeObject, IronArtefact, SilverGoldArtefact and Bead.
   - Save as `slide_evidence/images/manual_protege_asserted_hierarchy.png`.

2. **Protégé inferred hierarchy (before/after)**
   - Start HermiT in the Reasoner menu.
   - Capture the asserted hierarchy before reasoning.
   - Capture the inferred hierarchy after reasoning and the absence of an owl:Nothing warning.
   - Save as `manual_protege_before_reasoning.png` and `manual_protege_after_reasoning.png`.

3. **Protégé individuals**
   - Open Individuals by class.
   - Capture an individual such as KM_20648_2 and its asserted/inferred types and relationships.
   - Save as `manual_protege_individual_types.png`.

4. **Protégé consistency check**
   - Run HermiT.
   - Capture a successful consistency result and, separately, open `tests/fixtures/inconsistent.owl` to capture the inconsistency.
   - Save as `manual_protege_consistency.png` and `manual_protege_inconsistency.png`.

5. **Protégé OntoGraf**
   - Open OntoGraf and show connected classes/individuals.
   - Save as `manual_protege_ontograf.png`.

6. **Protégé OWLViz**
   - Open OWLViz for the Artefact hierarchy.
   - Save as `manual_protege_owlviz.png`.

7. **GraphDB repository**
   - Start GraphDB at `http://localhost:7200`.
   - Capture repository setup with repository ID `aada` and OWL2-RL ruleset.
   - Save as `manual_graphdb_repository.png`.

8. **GraphDB visual graph**
   - Import `outputs/rdf/aada_combined.ttl` and open Visual Graph.
   - Capture a representative Artefact, Site, Municipality and Museum neighborhood.
   - Save as `manual_graphdb_visual_graph.png`.

9. **GraphDB query results**
   - Run CQ2, CQ3 and CQ6 from `queries/local/`.
   - Capture the Workbench result table and the saved result count.
   - Save as `manual_graphdb_cq02.png`, `manual_graphdb_cq03.png` and `manual_graphdb_cq06.png`.

10. **Frontend**
   - Run:
     ```powershell
     $env:PYTHONPATH="D:\GIKI\KPR Project\.deps;D:\GIKI\KPR Project\src"
     python frontend/server.py
     ```
   - Open `http://127.0.0.1:8000`.
   - Capture the overview and Query Console pages.
   - Save as `manual_frontend_overview.png` and `manual_frontend_query_console.png`.
