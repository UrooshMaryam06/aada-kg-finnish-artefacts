"""Import the verified graph and record GraphDB execution separately from RDFLib."""
from collections import Counter
import json
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
from time import perf_counter
from urllib.error import HTTPError
from urllib.parse import urlsplit

import requests
import yaml

from .common import ROOT, read_csv, write_csv, write_json
from .querying import (DEFAULT_BOUNDS, QUERY_ROOT, RESULTS, error_status, expected_results, render)

CONFIG = yaml.safe_load((ROOT / "config/graphdb_config.yaml").read_text(encoding="utf-8"))
NAMESPACE = "https://w3id.org/aada-kg/"
ONTO = "http://www.ontotext.com/"
INPUTS = (
    ("asserted", "outputs/rdf/aada_combined.ttl", 684058),
    ("external-links", "outputs/rdf/aada_external_links.ttl", 21),
    ("hermit-taxonomy", "outputs/reasoning/hermit_schema_hierarchy.ttl", 21),
)
COLUMNS = {
    "cq01": ("artefact",), "cq02": ("site", "periodCount"),
    "cq03": ("museum", "period", "artefactCount"), "cq04": ("artefact",),
    "cq05": ("artefact",), "cq06": ("artefact", "status"), "cq07": ("artefact",),
    "cq08": ("site", "latitude", "longitude"), "cq09": ("municipality", "entity", "population"),
    "cq10": ("museum", "entity", "location", "coordinates"),
    "cq11": ("material", "entity", "description"),
}


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def response_failure(error):
    if isinstance(error, requests.HTTPError):
        code = error.response.status_code
        translated = HTTPError("", code, str(error), None, None)
        return {"status": error_status(translated), "http_status": code,
                "detail": error.response.text[:2000]}
    if isinstance(error, requests.Timeout):
        return {"status": "timeout", "detail": str(error)}
    if isinstance(error, requests.ConnectionError):
        return {"status": "network failure", "detail": str(error)}
    return {"status": error_status(error), "detail": str(error)}


def unpack(code, response):
    columns = COLUMNS[code]
    if set(response["head"]["vars"]) != set(columns):
        raise ValueError(f"{code}: unexpected SPARQL projection")
    return columns, [
        {column: row.get(column, {}).get("value", "") for column in columns}
        for row in response["results"]["bindings"]
    ]


def compare_rows(code, rows, expected):
    columns = COLUMNS[code]
    values = [tuple(r.get(column, "") for column in columns) for r in rows]
    if code == "cq08":
        values = [(site, Decimal(lat), Decimal(lon)) for site, lat, lon in values]
    duplicates = len(values) - len(set(values))
    actual = set(values)
    missing, extra = expected - actual, actual - expected
    return {"equal": not (missing or extra or duplicates), "duplicates": duplicates,
            "missing": len(missing), "extra": len(extra)}


class GraphDB:
    def __init__(self, endpoint=None):
        self.endpoint = (endpoint or CONFIG["endpoint"]).rstrip("/")
        parsed = urlsplit(self.endpoint)
        path = f"/repositories/{CONFIG['repository']}"
        if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.path != path:
            raise ValueError(f"Use the dedicated repository endpoint ending in {path}")
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("Use a repository URL without credentials, query or fragment")
        self.base = f"{parsed.scheme}://{parsed.netloc}"
        self.timeout = CONFIG["timeout_seconds"]
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "AADA-KG verification runner/1.0"

    def request(self, method, url, **kwargs):
        response = self.session.request(method, url, timeout=self.timeout, **kwargs)
        response.raise_for_status()
        return response

    def select(self, query, infer=True):
        return self.request("POST", self.endpoint, data={"query": query, "infer": str(infer).lower()},
                            headers={"Accept": "application/sparql-results+json"}).json()

    def count(self, body="{ ?s ?p ?o }", dataset="", infer=True):
        response = self.select(f"SELECT (COUNT(*) AS ?count) {dataset} WHERE {body}", infer)
        return int(response["results"]["bindings"][0]["count"]["value"])

    def repository(self, create, config_path):
        url = f"{self.base}/rest/repositories"
        repository = CONFIG["repository"]
        repositories = self.request("GET", url, headers={"Accept": "application/json"}).json()
        entry = next((item for item in repositories if item["id"] == repository), None)
        if entry is None and create:
            with config_path.open("rb") as config:
                self.request("POST", url, files={"config": ("aada-repository.ttl", config, "text/turtle")})
        elif entry is None:
            raise ValueError(f"GraphDB is reachable but repository {repository!r} does not exist")
        detail = self.request("GET", f"{url}/{repository}").json()
        return {"created": entry is None, "configuration": detail}

    def import_graph(self, name, relative, expected, state):
        path = ROOT / relative
        graph_iri = f"{NAMESPACE}graph/{name}"
        digest = sha256(path.read_bytes()).hexdigest()
        count = self.count(f"{{ GRAPH <{graph_iri}> {{ ?s ?p ?o }} }}", infer=False)
        if count:
            if state.get(name) != digest or count != expected:
                raise ValueError(f"Existing graph {graph_iri} lacks matching provenance or count")
            return {"graph": graph_iri, "sha256": digest, "triples": count, "action": "reused"}
        with path.open("rb") as stream:
            self.request("POST", f"{self.endpoint}/statements", params={"context": f"<{graph_iri}>"},
                         headers={"Content-Type": "text/turtle"}, data=stream)
        count = self.count(f"{{ GRAPH <{graph_iri}> {{ ?s ?p ?o }} }}", infer=False)
        if count != expected:
            raise ValueError(f"Graph {graph_iri} contains {count} statements, expected {expected}")
        return {"graph": graph_iri, "sha256": digest, "triples": count, "action": "imported"}


def evidence_run(endpoint=None, municipality="Turku", bounds=DEFAULT_BOUNDS, initialize=False,
                 config_path=None):
    client = GraphDB(endpoint)
    config_path = config_path or ROOT / "graphdb/aada-repository.ttl"
    evidence = ROOT / "evidence/m4/graphdb"
    output = evidence / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output.mkdir(parents=True)
    run = {"endpoint": client.endpoint, "started_utc": utc(), "initialize": initialize,
           "municipality": municipality, "bounds": list(bounds), "queries": [], "imports": [],
           "configuration_template": config_path.name}
    paths = {path.name[:4]: path for path in sorted(QUERY_ROOT.glob("*/cq*.rq"))}
    queries = {key: render(path, municipality, bounds) for key, path in sorted(paths.items())}
    for key, query in queries.items():
        (output / f"{key}.rq").write_text(query, encoding="utf-8")
    expected = expected_results(municipality, bounds)
    state_path = evidence / "import-ledger.json"
    state_key = client.endpoint
    ledger = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    state = ledger.setdefault(state_key, {})
    try:
        try:
            workbench = client.request("GET", client.base + "/", headers={"Accept": "text/html"})
            run["workbench"] = {"url": workbench.url, "http_status": workbench.status_code,
                                "content_type": workbench.headers.get("Content-Type", "")}
        except requests.RequestException as error:
            run["workbench"] = response_failure(error)
        run["repository"] = client.repository(initialize, config_path)
        try:
            run["server_version"] = client.request("GET", f"{client.base}/rest/info/version").text
        except requests.RequestException as error:
            run["server_version_probe"] = response_failure(error)
        client.select("SELECT ?ready WHERE { VALUES ?ready { true } }")
        run["preflight"] = {"status": "success"}
        if initialize:
            # The native comparison must exclude the imported reasoner taxonomy.
            for name, relative, count in INPUTS[:2]:
                imported = client.import_graph(name, relative, count, state)
                run["imports"].append(imported)
                state[name] = imported["sha256"]
                write_json(state_path, ledger)
            taxonomy_context = f"{NAMESPACE}graph/hermit-taxonomy"
            taxonomy_present = client.count(f"{{ GRAPH <{taxonomy_context}> {{ ?s ?p ?o }} }}", infer=False)
            if not taxonomy_present:
                # With no taxonomy loaded yet, the repository default dataset includes native inference.
                native = execute_query(client, "cq06", queries["cq06"], output, "native_cq06")
                run["native_cq06"] = native
            else:
                run["native_cq06"] = {"status": "omitted on repeat to avoid counting taxonomy-derived inferences"}
            name, relative, count = INPUTS[2]
            imported = client.import_graph(name, relative, count, state)
            run["imports"].append(imported)
            state[name] = imported["sha256"]
            write_json(state_path, ledger)

        artefact_count = client.select(f"""SELECT (COUNT(DISTINCT ?a) AS ?count) WHERE {{
            ?a a/rdfs:subClassOf* <{NAMESPACE}Artefact> .
            FILTER(STRSTARTS(STR(?a), "{NAMESPACE}artefact/"))
        }}""".replace("SELECT ", "PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> SELECT ", 1))
        identity_query = f"""SELECT DISTINCT ?left ?right WHERE {{
            ?left <http://www.w3.org/2002/07/owl#sameAs> ?right .
            FILTER(?left != ?right && STRSTARTS(STR(?left), "{NAMESPACE}")
                   && STRSTARTS(STR(?right), "{NAMESPACE}"))
        }}"""
        identity = client.select(identity_query)
        write_json(output / "local_identity_pairs.json", identity)
        conflicts = {}
        for name, pattern in {
            "foundAt": f"?key <{NAMESPACE}foundAt> ?value",
            "heldBy": f"?key <{NAMESPACE}heldBy> ?value",
            "hasPhoto": f"?value <{NAMESPACE}hasPhoto> ?key",
        }.items():
            query = f"""SELECT ?key (COUNT(DISTINCT ?value) AS ?valueCount)
                WHERE {{ {pattern} }} GROUP BY ?key HAVING (COUNT(DISTINCT ?value) > 1)"""
            response = client.select(query, infer=False)
            write_json(output / f"{name}_collisions.json", response)
            conflicts[name] = len(response["results"]["bindings"])
        run["statistics"] = {
            "explicit_queryable": client.count(dataset=f"FROM <{ONTO}explicit>"),
            "implicit_queryable": client.count(dataset=f"FROM <{ONTO}implicit>"),
            "distinct_artefacts": int(artefact_count["results"]["bindings"][0]["count"]["value"]),
            "nonreflexive_local_identity_pairs": len(identity["results"]["bindings"]),
            "explicit_property_conflicts": conflicts,
            "consistency": "inspect repository configuration and checked import status",
        }
        for code, query in queries.items():
            record = execute_query(client, code, query, output)
            if record["status"] in {"success", "success, zero rows"}:
                rows = read_csv(output / f"{code}.csv")
                if code in expected:
                    record["pandas_comparison"] = compare_rows(code, rows, expected[code])
                else:
                    baseline_path = RESULTS / "federation" / f"{paths[code].stem}.csv"
                    baseline = {tuple(row.get(key, "") for key in COLUMNS[code])
                                for row in read_csv(baseline_path)}
                    record["cached_python_comparison"] = compare_rows(code, rows, baseline)
            run["queries"].append(record)

        absence = QUERY_ROOT / "validation/no_known_metal.rq"
        (output / "absence_of_metal.rq").write_text(render(absence), encoding="utf-8")
        response = client.select(render(absence))
        write_json(output / "absence_of_metal.json", response)
        run["absence_of_metal_rows"] = len(response["results"]["bindings"])
    except (requests.RequestException, ValueError, KeyError) as error:
        run["execution_error"] = response_failure(error)
        run.setdefault("preflight", {"status": run["execution_error"].get("status", "failure")})
    finally:
        run["finished_utc"] = utc()
        write_json(output / "execution.json", run)
        print(f"GraphDB evidence: {output}")
    failed = ("execution_error" in run or len(run["queries"]) != len(queries)
              or any(q["status"] not in {"success", "success, zero rows"}
                     or q.get("pandas_comparison", {}).get("equal") is False for q in run["queries"])
              or run.get("statistics", {}).get("distinct_artefacts") != 33660
              or run.get("statistics", {}).get("nonreflexive_local_identity_pairs") != 0
              or any(run.get("statistics", {}).get("explicit_property_conflicts", {}).values()))
    run["all_queries_verified"] = not failed
    write_json(output / "execution.json", run)
    write_json(RESULTS / "graphdb" / "execution.json", {**run, "evidence_dir": str(output.relative_to(ROOT))})
    return not failed


def execute_query(client, code, query, folder, name=None):
    basename = name or code
    record = {"query": code, "started_utc": utc()}
    start = perf_counter()
    try:
        response = client.select(query)
        elapsed = perf_counter() - start
        columns, rows = unpack(code, response)
        write_json(folder / f"{basename}.json", response)
        write_csv(folder / f"{basename}.csv", rows, columns)
        record.update({"status": "success" if rows else "success, zero rows", "rows": len(rows)})
        if code == "cq06":
            record["classifications"] = dict(Counter(row["status"] for row in rows))
    except (requests.RequestException, ValueError, KeyError) as error:
        elapsed = perf_counter() - start
        record.update(response_failure(error))
    record["seconds"] = elapsed
    return record
