import csv
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
import json
import math
import re
import sys
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import quote
from urllib.parse import parse_qs, urlencode, urlparse

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"
sys.path.insert(0, str(ROOT / "src"))
NORMALIZED = ROOT / "data" / "processed" / "normalized.csv"
QUERY_RESULTS = ROOT / "outputs" / "query_results" / "full"
QUERY_ROOT = ROOT / "queries" / "local"
FEDERATION_RESULTS = ROOT / "outputs" / "query_results" / "federation"
REQUIREMENTS = ROOT / "outputs" / "audit" / "requirements_status.json"
GRAPHDB_RESULTS = ROOT / "outputs" / "query_results" / "graphdb" / "execution.json"
FORBIDDEN_SPARQL = re.compile(r"\b(INSERT|DELETE|DROP|CLEAR|CREATE|LOAD|ADD|MOVE|COPY)\b", re.I)
PARAMETERIZED_QUERY_CSV = {}
PARAMETERIZED_QUERY_CSV_LOCK = Lock()
SOURCE_FILES = {
    "dataset-config": ROOT / "config" / "dataset_config.yaml",
    "dataset-pipeline": ROOT / "src" / "aada_kg" / "dataset.py",
    "ontology": ROOT / "src" / "aada_kg" / "ontology.py",
    "reasoning": ROOT / "src" / "aada_kg" / "reasoning.py",
    "cq6-closed-world": ROOT / "queries" / "demonstrations" / "closed_world_not_metal_cq6.rq",
    "querying": ROOT / "src" / "aada_kg" / "querying.py",
    "linking": ROOT / "src" / "aada_kg" / "linking.py",
    "graphdb": ROOT / "src" / "aada_kg" / "graphdb.py",
    "requirements": ROOT / "src" / "aada_kg" / "submission_audit.py",
    "provenance": ROOT / "docs" / "DATASET_AUDIT.md",
    "visualization": ROOT / "src" / "aada_kg" / "visualization.py",
}
LOCAL_CQS = {
    f"cq{index}": f"cq{index:02d}_{name}"
    for index, name in enumerate((
        "iron_age_bronze", "multiperiod_sites", "museum_period", "municipality",
        "photographs", "metal_status", "certainty", "bounding_box",
    ), 1)
}
FEDERATED_CQS = {
    "cq9": "cq09_population", "cq10": "cq10_museum_location",
    "cq11": "cq11_material_description",
}
CQ_DETAILS = {
    "cq1": ("Iron Age bronze artefacts", "BronzeObject, Period", "hasPhase"),
    "cq2": ("Sites with artefacts from more than one period", "ArchaeologicalSite, Artefact", "foundAt, hasPhase"),
    "cq3": ("Artefact counts per museum and period", "Museum, Artefact, Period", "heldBy, hasPhase"),
    "cq4": ("Artefacts in a selected municipality", "Artefact, ArchaeologicalSite, Municipality", "foundAt, locatedInMunicipality"),
    "cq5": ("Artefacts with one or more photographs", "Artefact, Photograph", "hasPhoto"),
    "cq6": ("Metal, non-metal and unclassified artefacts", "Artefact, MetalArtefact, NonMetalArtefact", "subClassOf"),
    "cq7": ("Artefacts with certainty equal to 1", "Artefact, TypeIdentification", "identifiedAs, certainty"),
    "cq8": ("Sites inside a latitude/longitude bounding box", "ArchaeologicalSite", "latitude, longitude"),
    "cq9": ("Wikidata population for municipalities with Stone Age finds", "Municipality, Artefact", "foundAt, locatedInMunicipality, owl:sameAs, wdt:P1082"),
    "cq10": ("Wikidata location information for museums holding Bronze Age objects", "Museum, Artefact", "heldBy, hasPhase, owl:sameAs, wdt:P131, wdt:P625"),
    "cq11": ("DBpedia descriptions for linked materials", "Material", "skos:exactMatch, dbo:description"),
}
FIGURE_CAPTIONS = {
    "01_tbox.png": "T-Box ontology overview",
    "02_class_hierarchy.png": "OWL class hierarchy",
    "03_sample_abox.png": "Sample A-Box individuals",
    "04_find_locations.png": "Archaeological find locations",
    "05_museum_holdings.png": "Museum holdings",
    "06_external_links.png": "Reviewed external links",
    "07_asserted_inferred.png": "Asserted and inferred graph",
    "08_period_distribution.png": "Records by period",
    "09_category_distribution.png": "Records by artefact class",
    "10_linking_coverage.png": "External-link coverage",
}


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND), **kwargs)

    def send_json(self, data, status=200):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def send_text(self, text, content_type="text/plain; charset=utf-8", status=200):
        payload = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path.startswith("/api/"):
            try:
                self.handle_api(path, parse_qs(parsed.query))
            except Exception as error:
                self.log_error("API request failed for %s: %s", path, error)
                self.send_json({"error": f"API request failed: {error}"}, 500)
        elif path.startswith("/ontology/"):
            file = ROOT / "ontology" / path.rsplit("/", 1)[-1]
            if file.is_file():
                self.send_file(file)
            else:
                self.send_error(404)
        elif path.startswith("/visualizations/"):
            file = ROOT / "outputs" / "visualizations" / path.rsplit("/", 1)[-1]
            if file.is_file():
                self.send_file(file)
            else:
                self.send_error(404)
        elif path.startswith("/assets/"):
            relative_path = path[len("/assets/"):]
            file = (FRONTEND / relative_path).resolve()
            try:
                file.relative_to(FRONTEND.resolve())
            except ValueError:
                self.send_error(404)
                return
            if file.is_file():
                self.send_file(file)
            else:
                self.send_error(404)
        else:
            super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/query/custom":
            self.send_error(404)
            return
        try:
            length = min(int(self.headers.get("Content-Length", "0")), 10000)
            payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            sparql = str(payload.get("sparql", "")).strip()
            if not sparql:
                self.send_json({"error": "SPARQL text is required."}, 400)
                return
            from rdflib.plugins.sparql.parser import parseQuery
            if FORBIDDEN_SPARQL.search(sparql):
                self.send_json({"error": "Only read-only SELECT SPARQL is accepted."}, 400)
                return
            try:
                parsed = parseQuery(sparql)
            except Exception as error:
                self.send_json({"error": f"Invalid SPARQL: {error}"}, 400)
                return
            if parsed[1].name != "SelectQuery":
                self.send_json({"error": "Only SELECT queries are accepted."}, 400)
                return
            limit_match = re.search(r"\bLIMIT\s+(\d+)\b", sparql, re.I)
            if limit_match:
                sparql = sparql[:limit_match.start(1)] + str(min(int(limit_match.group(1)), 101)) + sparql[limit_match.end(1):]
            else:
                sparql += "\nLIMIT 101"
            from rdflib import Graph
            graph = Graph().parse(ROOT / "outputs/rdf/aada_combined.ttl")
            external = ROOT / "outputs/rdf/aada_external_links.ttl"
            if external.exists():
                graph.parse(external)
            executor = ThreadPoolExecutor(max_workers=1)
            future = executor.submit(graph.query, sparql)
            try:
                answer = future.result(timeout=10)
            except FutureTimeout:
                future.cancel()
                self.send_json({"error": "Custom query exceeded the 10-second limit."}, 408)
                return
            finally:
                executor.shutdown(wait=False, cancel_futures=True)
            fields = [str(field) for field in answer.vars]
            rows = [{field: str(value) if value is not None else "" for field, value in zip(fields, row)}
                    for row in answer]
            self.send_json({"rows": rows[:100], "fields": fields, "truncated": len(rows) > 100})
        except Exception as error:
            self.send_json({"error": f"SPARQL validation failed: {error}"}, 400)

    def send_file(self, file):
        payload = file.read_bytes()
        types = {
            ".owl": "application/rdf+xml",
            ".ttl": "text/turtle; charset=utf-8",
            ".pdf": "application/pdf",
            ".png": "image/png",
            ".csv": "text/csv",
            ".json": "application/json; charset=utf-8",
            ".yaml": "text/yaml; charset=utf-8",
            ".py": "text/plain; charset=utf-8",
            ".md": "text/markdown; charset=utf-8",
            ".css": "text/css",
            ".js": "application/javascript",
        }
        self.send_response(200)
        self.send_header("Content-Type", types.get(file.suffix.lower(), "application/octet-stream"))
        self.send_header("Content-Length", str(len(payload)))
        cache_control = "no-cache" if file.suffix.lower() in {".html", ".css", ".js"} else "public, max-age=300"
        self.send_header("Cache-Control", cache_control)
        self.end_headers()
        self.wfile.write(payload)

    def do_HEAD(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path.startswith("/assets/"):
            file = (FRONTEND / path[len("/assets/"):]).resolve()
            try:
                file.relative_to(FRONTEND.resolve())
            except ValueError:
                self.send_error(404)
                return
        elif path.startswith("/ontology/"):
            file = ROOT / "ontology" / path.rsplit("/", 1)[-1]
        elif path.startswith("/visualizations/"):
            file = ROOT / "outputs" / "visualizations" / path.rsplit("/", 1)[-1]
        else:
            file = FRONTEND / (path.lstrip("/") or "index.html")
            if not file.is_file():
                file = FRONTEND / "index.html"
        if file.is_file():
            types = {
                ".owl": "application/rdf+xml", ".png": "image/png", ".csv": "text/csv",
                ".css": "text/css", ".js": "application/javascript", ".html": "text/html",
                ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            }
            self.send_response(200)
            self.send_header("Content-Type", types.get(file.suffix.lower(), "application/octet-stream"))
            self.send_header("Content-Length", str(file.stat().st_size))
            self.end_headers()
        else:
            self.send_error(404)

    def handle_api(self, path, params):
        if path == "/api/stats":
            rows = read_csv(NORMALIZED)
            from aada_kg.common import CONFIG, ROOT as PROJECT_ROOT
            from aada_kg.ontology import DATA_PROPERTIES, OBJECT_PROPERTIES, SUBCLASSES
            periods, classes, sheets = {}, {}, {}
            museums = set()
            sites = set()
            municipalities = set()
            for row in rows:
                periods[row["period"]] = periods.get(row["period"], 0) + 1
                classes[row["class"]] = classes.get(row["class"], 0) + 1
                sheets[row["sheet"]] = sheets.get(row["sheet"], 0) + 1
                if row["museum"]:
                    museums.add(row["museum"])
                if row["site_id"]:
                    sites.add(row["site_id"])
                if row["municipality"]:
                    municipalities.add(row["municipality"])
            reconciliation = json.loads((PROJECT_ROOT / "outputs/statistics/reconciliation.json").read_text(encoding="utf-8"))
            inference = json.loads((PROJECT_ROOT / "outputs/reasoning/owlrl_full_metrics.json").read_text(encoding="utf-8"))
            audit_path = PROJECT_ROOT / "evidence/verification/submission_audit.json"
            submission = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else {}
            validation_log = PROJECT_ROOT / "outputs/validation/pytest.log"
            test_text = validation_log.read_text(encoding="utf-8") if validation_log.exists() else ""
            test_match = re.search(r"(\d+) passed", test_text)
            schema = json.loads(REQUIREMENTS.read_text(encoding="utf-8")) if REQUIREMENTS.exists() else {}
            query_files = list((PROJECT_ROOT / "queries").glob("**/cq*.rq"))
            link_rows = read_csv(PROJECT_ROOT / "data/external/verified_links.csv")
            self.send_json({
                "total": len(rows),
                "periods": dict(sorted(periods.items(), key=lambda item: item[0])),
                "classes": dict(sorted(classes.items())),
                "sheets": dict(sorted(sheets.items())),
                "museum_count": len(museums),
                "sites": len(sites),
                "museums": sorted(museums),
                "municipalities": sorted(municipalities),
                "asserted_triples": reconciliation["combined_triples"],
                "inferred_triples": inference["inferred"],
                "classes_count": submission.get("named_classes"),
                "object_properties": len(OBJECT_PROPERTIES),
                "datatype_properties": len(DATA_PROPERTIES),
                "external_links": len(link_rows),
                "competency_questions": len(query_files),
                "tests_passed": int(test_match.group(1)) if test_match else None,
                "test_status": "passed" if test_match else "Not recorded",
                "requirements": schema.get("summary", {}),
                "graphdb": "Partial / Not run",
            })
        elif path == "/api/artefacts":
            allowed = {"q","period","class","museum","municipality","certainty","hasPhoto","metal","collection","limit","page"}
            unknown = set(params) - allowed
            if unknown:
                self.send_json({"error": f"Unsupported filter parameter: {sorted(unknown)[0]}."}, 400)
                return
            rows = read_csv(NORMALIZED)
            q = (params.get("q", [""])[0]).lower()
            period = params.get("period", [""])[0]
            class_name = params.get("class", [""])[0]
            museum = params.get("museum", [""])[0]
            municipality = params.get("municipality", [""])[0]
            certainty = params.get("certainty", [""])[0]
            has_photo = params.get("hasPhoto", [""])[0].lower()
            metal = params.get("metal", [""])[0].lower()
            collection = params.get("collection", [""])[0].lower()
            if period and period not in {"StoneAge", "BronzeAge", "IronAge"}:
                self.send_json({"error": "Unsupported period filter."}, 400)
                return
            if class_name and class_name not in {"StoneTool", "Amber", "BronzeObject", "IronArtefact", "SilverGoldArtefact", "Bead"}:
                self.send_json({"error": "Unsupported class filter."}, 400)
                return
            if certainty and certainty not in {"1", "2", "3"}:
                self.send_json({"error": "Certainty must be 1, 2 or 3."}, 400)
                return
            if has_photo not in {"", "true", "false"}:
                self.send_json({"error": "hasPhoto must be true or false."}, 400)
                return
            if metal not in {"", "metal", "nonmetal", "unclassified"}:
                self.send_json({"error": "Unsupported metal classification."}, 400)
                return
            if museum and museum not in {row["museum"] for row in rows}:
                self.send_json({"error": "Unknown museum filter."}, 400)
                return
            if municipality and municipality not in {row["municipality"] for row in rows}:
                self.send_json({"error": "Unknown municipality filter."}, 400)
                return
            filtered = [
                row for row in rows
                if (not period or row["period"] == period)
                and (not class_name or row["class"] == class_name)
                and (not museum or row["museum"] == museum)
                and (not municipality or row["municipality"] == municipality)
                and (not certainty or row["certainty"] == certainty)
                and (not has_photo or (bool(row["photo_id"]) == (has_photo == "true")))
                and (not metal or (
                    (metal == "metal" and row["class"] in {"BronzeObject", "IronArtefact", "SilverGoldArtefact"})
                    or (metal == "nonmetal" and row["class"] in {"StoneTool", "Amber"})
                    or (metal == "unclassified" and row["class"] == "Bead")
                ))
                and (not collection or collection in f"{row['museum']} {row['main']}:{row['sub']}".lower())
                and (not q or q in " ".join([
                    row["type"], row["subtype"], row["municipality"],
                    row["museum"], row["main"], row["sub"], row["collectionNumber"] if "collectionNumber" in row else ""
                ]).lower())
            ]
            try:
                limit = min(max(int(params.get("limit", ["15"])[0]), 1), 100)
                page = min(max(int(params.get("page", ["1"])[0]), 1), 1000000)
            except ValueError:
                self.send_json({"error": "page and limit must be integers."}, 400)
                return
            start_index = (page - 1) * limit
            page_rows = filtered[start_index:start_index + limit]
            output = [{
                "collectionNumber": f"{row['museum']} {row['main']}_{row['sub']}" if row["main"] or row["sub"] else row["museum"],
                "type": row["type"] or row["category"],
                "period": row["period"],
                "class": row["class"],
                "municipality": row["municipality"],
                "certainty": row["certainty"] or "Unknown",
                "museum": row["museum"],
                "hasPhoto": bool(row["photo_id"]),
                "artefactKey": row["artefact_key"],
                "latitude": row["latitude"],
                "longitude": row["longitude"],
                "siteId": row["site_id"],
            } for row in page_rows]
            self.send_json({
                "rows": output, "total": len(filtered), "page": page, "limit": limit,
                "start": start_index + 1 if filtered else 0,
                "end": min(start_index + limit, len(filtered))
            })
        elif path == "/api/artefact":
            key = params.get("key", [""])[0]
            rows = read_csv(NORMALIZED)
            row = next((item for item in rows if item["artefact_key"] == key), None)
            if not row:
                self.send_json({"error": "Artefact not found."}, 404)
                return
            metals = {"BronzeObject", "IronArtefact", "SilverGoldArtefact"}
            nonmetals = {"StoneTool", "Amber"}
            metal_status = "Metal" if row["class"] in metals else "Non-metal" if row["class"] in nonmetals else "Unclassified"
            uri = f"https://w3id.org/aada-kg/artefact/{row['artefact_key']}"
            collection_number = " ".join(filter(None, (row["museum"], row["main"])))
            if row["sub"]:
                collection_number += ":" + row["sub"]
            turtle = (
                f"<{uri}> a <https://w3id.org/aada-kg/{row['class']}> ;\n"
                f"  <https://w3id.org/aada-kg/hasPhase> <https://w3id.org/aada-kg/period/{row['period']}>"
                + (f" ;\n  <https://w3id.org/aada-kg/heldBy> <https://w3id.org/aada-kg/museum/{row['museum']}>" if row["museum"] else "")
                + " ."
            )
            links = read_csv(ROOT / "data/external/verified_links.csv")
            external = [item for item in links if item["key"] == row["municipality"] or item["key"] == row["museum"]]
            relation_properties = {
                "foundAt": row["site_id"], "heldBy": row["museum"], "hasPhase": row["period"],
                "hasMaterial": row["material"], "identifiedAs": row["type"] or row["category"],
                "hasPhoto": row["photo_id"], "partOfCollection": collection_number,
                "hasSubPeriod": row["subperiods"], "locatedInMunicipality": row["municipality"],
            }
            self.send_json({
                "row": row,
                "uri": uri,
                "relations": relation_properties,
                "metalStatus": metal_status,
                "assertedClass": row["class"],
                "inferredTypes": [],
                "inferenceNote": "Full-corpus HermiT realization was not run; asserted and full OWL-RL type evidence is not substituted for HermiT.",
                "externalLinks": external,
                "turtle": turtle,
            })
        elif path == "/api/requirements":
            file = REQUIREMENTS
            if not file.exists():
                self.send_json({"error": "Requirements audit has not generated outputs/audit/requirements_status.json."}, 503)
                return
            self.send_json(json.loads(file.read_text(encoding="utf-8")))
        elif path == "/api/linking":
            self.send_json({
                "verified": read_csv(ROOT / "data/external/verified_links.csv"),
                "reviewLedger": read_csv(ROOT / "data/external/link_review.csv"),
                "unresolved": read_csv(ROOT / "data/external/unresolved_links.csv"),
                "rejected": read_csv(ROOT / "data/external/rejected_links.csv"),
                "coverage": json.loads((ROOT / "data/external/coverage.json").read_text(encoding="utf-8")),
            })
        elif path == "/api/map":
            rows = read_csv(NORMALIZED)
            points = {}
            for row in rows:
                if row["latitude"] and row["longitude"]:
                    key = (row["site_id"], row["latitude"], row["longitude"], row["period"])
                    points[key] = points.get(key, 0) + 1
            self.send_json({"points": [
                {"siteId": key[0], "latitude": key[1], "longitude": key[2], "period": key[3], "count": count}
                for key, count in points.items()
            ]})
        elif path == "/api/ontology":
            from aada_kg.ontology import AADA, COMMENTS, DATA_PROPERTIES, OBJECT_PROPERTIES, SUBCLASSES
            from rdflib import OWL, RDF, RDFS, Graph
            schema_graph = Graph().parse(ROOT / "ontology/aada_tbox.ttl")
            classes = sorted(
                (str(node).removeprefix(str(AADA)) for node in schema_graph.subjects(RDF.type, OWL.Class)
                 if str(node).startswith(str(AADA)))
            )
            object_properties = [{
                "name": name, "domain": domain, "range": target,
                "characteristic": str(characteristic).rsplit("#", 1)[-1] if characteristic else "None",
                "label": str(schema_graph.value(AADA[name], RDFS.label) or name),
            } for name, (domain, target, characteristic) in OBJECT_PROPERTIES.items()]
            datatype_properties = [{
                "name": name, "domain": domain, "range": str(target),
                "parent": str(parent) if parent else "",
                "label": str(schema_graph.value(AADA[name], RDFS.label) or name),
            } for name, (domain, target, parent) in DATA_PROPERTIES.items()]
            self.send_json({
                "namespace": str(AADA),
                "classes": [{"name": name, "axiom": COMMENTS.get(name, "Subclass of Artefact." if name in SUBCLASSES else "Defined OWL class or domain class.")} for name in classes],
                "hierarchy": sorted(
                    [{
                        "child": str(child).removeprefix(str(AADA)),
                        "parent": str(parent).removeprefix(str(AADA)) if str(parent).startswith(str(AADA)) else str(parent),
                    } for child, parent in schema_graph.subject_objects(RDFS.subClassOf)
                     if str(child).startswith(str(AADA))],
                    key=lambda item: (item["parent"], item["child"]),
                ),
                "objectProperties": object_properties,
                "datatypeProperties": datatype_properties,
                "reusedVocabularies": [
                    {"property": "collectionNumber", "vocabulary": "dcterms:identifier"},
                    {"property": "latitude", "vocabulary": "geo:lat"},
                    {"property": "longitude", "vocabulary": "geo:long"},
                ],
                "downloads": [f"/ontology/{name}.{extension}" for name in ("aada_tbox", "aada_sample") for extension in ("owl", "ttl")],
                "figure": "/visualizations/01_tbox.png",
            })
        elif path == "/api/figures":
            figure_dir = ROOT / "outputs/visualizations"
            files = sorted(file.name for file in figure_dir.glob("*.png"))
            self.send_json([{
                "file": name, "caption": FIGURE_CAPTIONS.get(name, name),
                "url": f"/visualizations/{quote(name)}", "download": f"/visualizations/{quote(name)}",
            } for name in files])
        elif path == "/api/reasoning":
            inference_file = ROOT / "outputs/reasoning/owlrl_full_metrics.json"
            hermit_file = ROOT / "outputs/reasoning/hermit_sample_metrics.json"
            audit_file = ROOT / "evidence/verification/submission_audit.json"
            if not all(file.exists() for file in (inference_file, hermit_file, audit_file)):
                self.send_json({"error": "Reasoning evidence is incomplete."}, 503)
                return
            audit = json.loads(audit_file.read_text(encoding="utf-8"))
            self.send_json({
                "owlrl": json.loads(inference_file.read_text(encoding="utf-8")),
                "hermitSample": json.loads(hermit_file.read_text(encoding="utf-8")),
                "hermitFull": {
                    "status": "Partial / Not run",
                    "reason": "Full-corpus realization exceeded the workstation execution limit.",
                    "evidence": "outputs/reasoning/hermit_full_attempt.txt",
                },
                "hermitSampleExpectations": audit.get("hermit_sample_expectations_matched", 0),
                "hermitSampleExpected": audit.get("hermit_sample_expectations", 0),
                "inconsistencyFixture": "outputs/reasoning/hermit_inconsistent_fixture.log",
                "openWorldFixture": "outputs/reasoning/hermit_open_world_fixture.log",
                "queryEvidence": audit.get("owlrl", {}),
                "cq6ClosedWorldSparql": (ROOT / "queries/demonstrations/closed_world_not_metal_cq6.rq").read_text(encoding="utf-8"),
            })
        elif path == "/api/provenance":
            from aada_kg.common import CONFIG
            selected = {
                name: {"period": details[0], "class": details[1], "records": details[3]}
                for name, details in CONFIG["sheets"].items()
            }
            inventory_path = ROOT / "outputs/statistics/dataset_inventory.csv"
            inventory = read_csv(inventory_path) if inventory_path.exists() else []
            excluded = [{
                "sheet": row["sheet"], "workbook": row["workbook"], "records": row["records"],
            } for row in inventory if row["kind"] == "catalogue" and row["sheet"] not in selected]
            artifacts = [
                ROOT / "data/raw/AADA-DATABase-v1.zip",
                ROOT / "data/external/coordinate_references.csv",
                ROOT / "data/external/link_review.csv",
                ROOT / "outputs/statistics/dataset_inventory.csv",
                ROOT / "outputs/statistics/coordinate_registry_check.csv",
                ROOT / "outputs/statistics/coordinate_spot_checks.csv",
                ROOT / "outputs/query_results/federation/execution.json",
                ROOT / "KRR_TEAM6_PROJECT.pdf",
            ]
            external_references = [
                {"name": "LOD Cloud", "reference": "Referenced in the proposal; no local snapshot.", "url": "https://lod-cloud.net/"},
                {"name": "Publisher GitHub repository", "reference": "Referenced in the proposal; no local snapshot.", "url": "https://github.com/AADA-DATA/AADA-DATABase"},
                {"name": "URHIA AADA viewer", "reference": "Referenced in the proposal; no local snapshot.", "url": "https://sites.utu.fi/urhia/aada/"},
                {"name": "FindSampo portal", "reference": "Referenced in the proposal; no local snapshot.", "url": ""},
            ]
            self.send_json({
                "selected": selected, "excluded": excluded,
                "sourceNotes": "\n\n".join(
                    f"## {path.stem.replace('_', ' ').title()}\n\n{path.read_text(encoding='utf-8')}"
                    for path in (
                        ROOT / "docs/DATASET_AUDIT.md",
                        ROOT / "docs/DATA_DICTIONARY.md",
                        ROOT / "docs/MODELLING_DECISIONS.md",
                        ROOT / "docs/LIMITATIONS.md",
                    )
                ),
                "attribution": (ROOT / "docs/REFERENCES.md").read_text(encoding="utf-8"),
                "datasetDoi": CONFIG["doi"],
                "evidence": [
                    {
                        "name": item.name, "path": str(item.relative_to(ROOT)).replace("\\", "/"),
                        "available": item.is_file(),
                    } for item in artifacts
                ] + [
                    {"name": item["name"], "reference": item["reference"], "url": item["url"], "available": False}
                    for item in external_references
                ],
            })
        elif path == "/api/evidence":
            allowed = {
                "data/raw/AADA-DATABase-v1.zip",
                "data/external/coordinate_references.csv",
                "data/external/link_review.csv",
                "outputs/statistics/dataset_inventory.csv",
                "outputs/statistics/coordinate_registry_check.csv",
                "outputs/statistics/coordinate_spot_checks.csv",
                "outputs/query_results/federation/execution.json",
                "KRR_TEAM6_PROJECT.pdf",
            }
            relative = params.get("path", [""])[0].replace("\\", "/")
            file = ROOT / relative
            if relative not in allowed or not file.is_file():
                self.send_json({"error": "Evidence file is not available."}, 404)
                return
            self.send_file(file)
        elif path.startswith("/api/source/"):
            key = path.removeprefix("/api/source/")
            file = SOURCE_FILES.get(key)
            if file is None or not file.is_file():
                self.send_json({"error": "Unknown or unavailable source file."}, 404)
                return
            self.send_file(file)
        elif path == "/api/queries":
            validation_path = QUERY_RESULTS / "query_validation.csv"
            validation = {row["query"]: row for row in read_csv(validation_path)} if validation_path.exists() else {}
            federation = {}
            federation_path = FEDERATION_RESULTS / "execution.json"
            if federation_path.exists():
                federation = {row["query"]: row for row in json.loads(federation_path.read_text(encoding="utf-8"))}
            questions = []
            for code, stem in LOCAL_CQS.items():
                title, classes, properties = CQ_DETAILS[code]
                result_file = QUERY_RESULTS / f"{stem}.csv"
                number = int(code[2:])
                validation_row = validation.get(f"cq{number:02d}", {})
                questions.append({
                    "code": code, "title": title, "classes": classes, "properties": properties,
                    "kind": "local Python / GraphDB query",
                    "parity": validation_row.get("status", "Not recorded"),
                    "rows": int(validation_row["rows"]) if validation_row.get("rows", "").isdigit() else None,
                    "live": False,
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(result_file.stat().st_mtime)) if result_file.exists() else None,
                })
            for code, stem in FEDERATED_CQS.items():
                title, classes, properties = CQ_DETAILS[code]
                record = federation.get(code, {})
                questions.append({
                    "code": code, "title": title, "classes": classes, "properties": properties,
                    "kind": "federated cached evidence",
                    "service": "DBpedia" if code == "cq11" else "Wikidata",
                    "parity": "Cached join; GraphDB parity not run",
                    "rows": record.get("rows"),
                    "live": False,
                    "timestamp": record.get("finished_utc"),
                })
            self.send_json(questions)
        elif path.startswith("/api/query/"):
            parts = [part for part in path.split("/") if part]
            if len(parts) not in {3, 4} or (len(parts) == 4 and parts[-1] != "csv"):
                self.send_json({"error": "Invalid competency question URL."}, 404)
                return
            code = parts[2] if len(parts) > 2 else ""
            local_suffixes = {
                "cq1": "cq01_iron_age_bronze", "cq2": "cq02_multiperiod_sites",
                "cq3": "cq03_museum_period", "cq4": "cq04_municipality",
                "cq5": "cq05_photographs", "cq6": "cq06_metal_status",
                "cq7": "cq07_certainty", "cq8": "cq08_bounding_box",
            }
            federation_suffixes = {
                "cq9": "cq09_population", "cq10": "cq10_museum_location",
                "cq11": "cq11_material_description",
            }
            engine = params.get("engine", ["python"])[0].lower()
            stem = local_suffixes.get(code) or federation_suffixes.get(code)
            if not stem:
                self.send_json({"error": "Unknown competency question."}, 404)
                return
            if engine not in {"python", "graphdb"}:
                self.send_json({"error": "engine must be python or graphdb."}, 400)
                return
            allowed = {"engine"}
            if code == "cq4":
                allowed.add("municipality")
            if code == "cq8":
                allowed.add("bounds")
            if code in {"cq4", "cq8"}:
                allowed.add("format")
            if set(params) - allowed:
                self.send_json({"error": f"Unsupported query parameter: {sorted(set(params)-allowed)[0]}."}, 400)
                return
            if params.get("format", [""])[0] not in {"", "csv"}:
                self.send_json({"error": "format must be csv when supplied."}, 400)
                return
            if params.get("format", [""])[0] == "csv" and code not in {"cq4", "cq8"}:
                self.send_json({"error": "Live CSV is only supported for parameterized CQ4 and CQ8."}, 400)
                return
            if len(parts) >= 4 and parts[-1] == "csv":
                file = FEDERATION_RESULTS / f"{stem}.csv" if code in federation_suffixes else QUERY_RESULTS / f"{stem}.csv"
                if file.is_file():
                    self.send_file(file)
                else:
                    self.send_error(404)
                return
            file = FEDERATION_RESULTS / f"{stem}.csv" if code in federation_suffixes else QUERY_RESULTS / f"{stem}.csv"
            sparql_file = ((QUERY_ROOT.parent / "federated" / f"{stem}.rq")
                           if code in federation_suffixes else QUERY_ROOT / f"{stem}.rq")
            sparql = sparql_file.read_text(encoding="utf-8") if sparql_file.is_file() else ""
            if engine == "graphdb":
                graphdb = json.loads(GRAPHDB_RESULTS.read_text(encoding="utf-8")) if GRAPHDB_RESULTS.exists() else {}
                status = graphdb.get("preflight", {}).get("status", "Not run")
                self.send_json({
                    "rows": read_csv(file)[:500] if file.exists() else [],
                    "total": len(read_csv(file)) if file.exists() else 0, "sparql": sparql,
                    "engine": "graphdb", "source": "cached evidence",
                    "live": False, "status": "Partial / Not run",
                    "error": f"Live GraphDB was not available at last recorded preflight ({status}).",
                    "timestamp": graphdb.get("finished_utc"),
                    "details": CQ_DETAILS[code],
                })
                return
            from aada_kg.ontology import graph
            from aada_kg.querying import DEFAULT_BOUNDS, render
            from rdflib import Graph
            from decimal import Decimal
            requested_query = (QUERY_ROOT.parent / "federated" / f"{stem}.rq") if code in federation_suffixes else QUERY_ROOT / f"{stem}.rq"
            if code in federation_suffixes:
                self.send_json({
                    "rows": read_csv(file)[:500] if file.exists() else [],
                    "total": len(read_csv(file)) if file.exists() else 0, "sparql": sparql, "engine": "python",
                    "source": "cached evidence", "live": False,
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(file.stat().st_mtime)) if file.exists() else None,
                    "parity": "Not compared with local pandas; federated results use saved endpoint joins.",
                    "details": CQ_DETAILS[code],
                })
                return
            municipality = params.get("municipality", ["Turku"])[0]
            bounds_raw = params.get("bounds", [",".join(map(str, DEFAULT_BOUNDS))])[0].split(",")
            if len(bounds_raw) != 4:
                self.send_json({"error": "bounds must contain minLat,maxLat,minLon,maxLon."}, 400)
                return
            try:
                bounds = tuple(Decimal(value) for value in bounds_raw)
                min_lat, max_lat, min_lon, max_lon = bounds
                if (not all(value.is_finite() for value in bounds)
                        or not (-90 <= min_lat <= max_lat <= 90 and -180 <= min_lon <= max_lon <= 180)):
                    raise ValueError
            except (ValueError, ArithmeticError):
                self.send_json({"error": "Invalid latitude/longitude bounds."}, 400)
                return
            if code == "cq4":
                valid_names = {row["municipality"] for row in read_csv(NORMALIZED) if row["municipality"]}
                if municipality not in valid_names:
                    self.send_json({"error": "Select a municipality present in the normalized dataset."}, 400)
                    return
            cache_key = (code, municipality if code == "cq4" else "", bounds if code == "cq8" else ())
            if params.get("format", [""])[0] == "csv":
                with PARAMETERIZED_QUERY_CSV_LOCK:
                    csv_result = PARAMETERIZED_QUERY_CSV.get(cache_key)
                if csv_result is not None:
                    self.send_text(csv_result, "text/csv; charset=utf-8")
                    return
            query = render(requested_query, municipality, bounds)
            started = time.perf_counter()
            result_graph = Graph().parse(ROOT / "outputs/rdf/aada_combined.ttl")
            taxonomy_path = ROOT / "outputs/reasoning/hermit_schema_hierarchy.ttl"
            if taxonomy_path.exists():
                result_graph.parse(taxonomy_path)
            executor = ThreadPoolExecutor(max_workers=1)
            future = executor.submit(result_graph.query, query)
            try:
                answer = future.result(timeout=30)
            except FutureTimeout:
                future.cancel()
                self.send_json({"error": "Local query exceeded the 30-second execution limit."}, 408)
                return
            finally:
                executor.shutdown(wait=False, cancel_futures=True)
            fields = [str(field) for field in answer.vars]
            result_rows = [{field: str(value) if value is not None else "" for field, value in zip(fields, row)}
                           for row in answer]
            validation_rows = read_csv(QUERY_RESULTS / "query_validation.csv")
            query_id = f"cq{int(code[2:]):02d}"
            saved_parity = next((row["status"] for row in validation_rows if row["query"] == query_id), "Not checked")
            parity = saved_parity
            if code in {"cq4","cq8"}:
                from aada_kg.graphdb import compare_rows
                from aada_kg.querying import expected_results
                expected = expected_results(municipality, bounds)[query_id]
                parity_result = compare_rows(query_id, result_rows, expected)
                parity = "PASS" if parity_result["equal"] else "FAIL"
            csv_url = None
            if code in {"cq4","cq8"}:
                csv_params = {"engine":"python","format":"csv"}
                if code == "cq4": csv_params["municipality"] = municipality
                else: csv_params["bounds"] = ",".join(map(str,bounds))
                csv_url = f"/api/query/{code}?{urlencode(csv_params)}"
                import io
                output=io.StringIO()
                writer=csv.DictWriter(output,fieldnames=fields)
                writer.writeheader()
                writer.writerows(result_rows)
                with PARAMETERIZED_QUERY_CSV_LOCK:
                    PARAMETERIZED_QUERY_CSV.pop(cache_key, None)
                    PARAMETERIZED_QUERY_CSV[cache_key] = output.getvalue()
                    if len(PARAMETERIZED_QUERY_CSV) > 8:
                        PARAMETERIZED_QUERY_CSV.pop(next(iter(PARAMETERIZED_QUERY_CSV)))
            if params.get("format", [""])[0] == "csv":
                self.send_text(PARAMETERIZED_QUERY_CSV[cache_key], "text/csv; charset=utf-8")
                return
            self.send_json({
                "rows": result_rows[:500], "total": len(result_rows), "fields": fields, "sparql": query,
                "engine": "python", "source": "live local RDFLib execution", "live": True,
                "seconds": round(time.perf_counter() - started, 4), "parity": parity,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "details": CQ_DETAILS[code], "csvUrl": csv_url,
            })
        else:
            self.send_json({"error": "Unknown API endpoint."}, 404)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("AADA frontend running at http://127.0.0.1:8000")
    server.serve_forever()
