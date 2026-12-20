from decimal import Decimal
import importlib.util
import json
from threading import Thread
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import quote

import pytest
import requests
from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import OWL, RDF, Graph, Literal, RDFS

from aada_kg.conversion import build_assertions
from aada_kg.dataset import assign_identifiers, normalize_record
from aada_kg.graphdb import compare_rows, execute_query, response_failure, unpack
from aada_kg.ontology import AADA, build_schema, period_uri
from aada_kg.querying import QUERY_ROOT, render
from aada_kg.common import ROOT


def server_client():
    spec = importlib.util.spec_from_file_location("aada_frontend_server", ROOT / "frontend/server.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    server = module.ThreadingHTTPServer(("127.0.0.1", 0), module.Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{server.server_port}"


@pytest.mark.parametrize(("prop", "inverse"), [
    (AADA.foundAt, False), (AADA.heldBy, False), (AADA.hasPhoto, True)
])
def test_property_conflicts_entail_identity(prop, inverse):
    model = build_schema()
    common, first, second = [AADA[f"fixture/{label}"] for label in ("common", "left", "right")]
    for term in (first, second):
        model.add((term, prop, common) if inverse else (common, prop, term))
    assert (first, OWL.sameAs, second) not in model
    DeductiveClosure(OWLRL_Semantics).expand(model)
    assert (first, OWL.sameAs, second) in model


def test_catalogue_rows_with_shared_photo_dont_merge():
    fixture = {"Collection": "KM", "Main number": "23", "Phase": "IA", "Photo ID": "shared"}
    rows = [normalize_record(fixture, "test", "test", row, "IronAge", "BronzeObject", "test")[0]
            for row in (2, 3)]
    assign_identifiers(rows)
    graph = build_schema() + build_assertions(rows)
    DeductiveClosure(OWLRL_Semantics).expand(graph)
    assert not any(left != right for left, right in graph.subject_objects(OWL.sameAs))
    assert len({row["artefact_key"] for row in rows}) == 2


def test_historical_municipality_uris_stay_separate_in_cq04():
    graph = Graph()
    for index, name in enumerate(("Jalasjärvi", "Kurikka")):
        site, municipality, artefact = (AADA[f"fixture/{kind}-{index}"] for kind in ("site", "muni", "artefact"))
        graph.add((artefact, AADA.foundAt, site))
        graph.add((site, AADA.locatedInMunicipality, municipality))
        graph.add((municipality, RDFS.label, Literal(name)))
    path = QUERY_ROOT / "local/cq04_municipality.rq"
    assert [row.artefact for row in graph.query(render(path, "Jalasjärvi"))] == [AADA["fixture/artefact-0"]]
    assert [row.artefact for row in graph.query(render(path, "Kurikka"))] == [AADA["fixture/artefact-1"]]


def test_missing_certainty_and_duplicate_identifications():
    model = Graph()
    artefact, missing, known_a, known_b = (AADA[f"fixture/{name}"] for name in ("artefact", "missing", "a", "b"))
    model.add((artefact, AADA.identifiedAs, known_a))
    model.add((artefact, AADA.identifiedAs, known_b))
    model.add((AADA["fixture/without-certainty"], AADA.identifiedAs, missing))
    model.add((known_a, AADA.certainty, Literal(1)))
    model.add((known_b, AADA.certainty, Literal(1)))
    query = next((QUERY_ROOT / "local").glob("cq07_*.rq"))
    assert [row.artefact for row in model.query(render(query))] == [artefact]


def test_negative_iron_age_match_requires_the_phase():
    graph = build_schema()
    a = AADA["fixture/bronze-age-only"]
    graph.add((a, RDF.type, AADA.BronzeObject))
    graph.add((a, AADA.hasPhase, period_uri("BronzeAge")))
    DeductiveClosure(OWLRL_Semantics).expand(graph)
    assert (a, RDF.type, AADA.MetalArtefact) in graph
    assert (a, RDF.type, AADA.IronAgeBronzeArtefact) not in graph


def test_graphdb_comparison_ignores_column_order_but_reports_duplicates():
    fields, rows = unpack("cq08", {"head": {"vars": ["longitude", "site", "latitude"]},
                    "results": {"bindings": [{key: {"value": value} for key, value in [
                        ("site", "https://example.org/site"), ("latitude", "60.00"), ("longitude", "24.0")]}]}})
    assert fields == ("site", "latitude", "longitude")
    reference = {("https://example.org/site", Decimal(60), Decimal(24))}
    assert compare_rows("cq08", rows, reference)["equal"]
    assert compare_rows("cq08", rows * 2, reference) == {
        "equal": False, "duplicates": 1, "missing": 0, "extra": 0
    }


def test_failures_and_empty_sparql_responses_are_distinct(monkeypatch):
    class Client:
        def select(self, query):
            return {"head": {"vars": ["artefact"]}, "results": {"bindings": []}}

    files = []
    monkeypatch.setattr("aada_kg.graphdb.write_csv", lambda *args: files.append(args[0]))
    monkeypatch.setattr("aada_kg.graphdb.write_json", lambda *args: files.append(args[0]))
    from aada_kg.common import ROOT
    success = execute_query(Client(), "cq01", "SELECT ?artefact WHERE {}", ROOT)
    assert success["status"] == "success, zero rows" and success["rows"] == 0 and len(files) == 2

    class Unreachable:
        def select(self, query):
            raise requests.ConnectionError("connection refused")

    failure = execute_query(Unreachable(), "cq01", "SELECT ?artefact WHERE {}", ROOT)
    assert failure["status"] == "network failure" and "rows" not in failure and len(files) == 2
    assert response_failure(URLError(TimeoutError()))["status"] == "timeout"


def test_frontend_stats_and_requirements_endpoints():
    server, base = server_client()
    try:
        stats = json.loads(urlopen(base + "/api/stats", timeout=5).read())
        assert stats["total"] == 33660
        assert stats["asserted_triples"] == 684058
        requirements = json.loads(urlopen(base + "/api/requirements", timeout=5).read())
        assert len(requirements["rows"]) >= 20
        assert set(requirements["summary"]) == {"Done", "Partial", "Missing"}
        questions = json.loads(urlopen(base + "/api/queries", timeout=5).read())
        assert len(questions) == 11
        assert {item["code"] for item in questions} == {f"cq{i}" for i in range(1, 12)}
    finally:
        server.shutdown()
        server.server_close()


def test_frontend_pagination_bounds_and_filters():
    server, base = server_client()
    try:
        data = json.loads(urlopen(base + "/api/artefacts?limit=1&page=1&period=StoneAge", timeout=5).read())
        assert data["limit"] == 1 and data["page"] == 1
        assert len(data["rows"]) == 1
        assert data["rows"][0]["period"] == "StoneAge"
        with pytest.raises(HTTPError) as exc:
            urlopen(base + "/api/artefacts?limit=bad&page=1", timeout=5)
        assert exc.value.code == 400
    finally:
        server.shutdown()
        server.server_close()


def test_frontend_custom_sparql_blocks_updates():
    server, base = server_client()
    try:
        request = Request(base + "/api/query/custom", data=json.dumps({
            "sparql": "DELETE WHERE { ?s ?p ?o }"
        }).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
        with pytest.raises(HTTPError) as exc:
            urlopen(request, timeout=5)
        assert exc.value.code == 400
    finally:
        server.shutdown()
        server.server_close()


def test_frontend_ontology_reasoning_figures_and_provenance_endpoints():
    server, base = server_client()
    try:
        ontology = json.loads(urlopen(base + "/api/ontology", timeout=10).read())
        assert len(ontology["classes"]) == 21
        assert len(ontology["objectProperties"]) == 9
        assert len(ontology["datatypeProperties"]) == 8
        assert ontology["figure"] == "/visualizations/01_tbox.png"
        assert {"child", "parent"} <= set(ontology["hierarchy"][0])
        reasoning = json.loads(urlopen(base + "/api/reasoning", timeout=10).read())
        assert reasoning["owlrl"]["inferred"] == 603009
        assert reasoning["hermitSampleExpectations"] == reasoning["hermitSampleExpected"] == 55
        assert reasoning["hermitSample"]["class_counts"]["NonMetalArtefact"] == 5
        assert reasoning["hermitSample"]["class_counts"]["PhotographedArtefact"] == 11
        assert "FILTER NOT EXISTS" in reasoning["cq6ClosedWorldSparql"]
        from rdflib.plugins.sparql.parser import parseQuery
        assert parseQuery(reasoning["cq6ClosedWorldSparql"])[1].name == "SelectQuery"
        assert reasoning["hermitFull"]["status"] == "Partial / Not run"
        figures = json.loads(urlopen(base + "/api/figures", timeout=10).read())
        assert len(figures) == 10
        provenance = json.loads(urlopen(base + "/api/provenance", timeout=10).read())
        assert len(provenance["selected"]) == 7
        assert provenance["datasetDoi"] == "10.5281/zenodo.10437704"
        assert "KKJ" in provenance["sourceNotes"]
        assert "noncommercial" in provenance["sourceNotes"].lower()
        assert any(row["name"] == "FindSampo portal" and not row["available"] for row in provenance["evidence"])
        proposal = next(row for row in provenance["evidence"] if row["name"] == "KRR_TEAM6_PROJECT.pdf")
        assert proposal["available"]
        response = urlopen(base + "/api/evidence?path=" + quote(proposal["path"], safe=""), timeout=10)
        assert response.headers.get_content_type() == "application/pdf"
        linking = json.loads(urlopen(base + "/api/linking", timeout=10).read())
        assert any(row["identifier"] == "Q11759" and row["status"] == "rejected" for row in linking["reviewLedger"])
    finally:
        server.shutdown()
        server.server_close()


def test_frontend_artifact_detail_and_filter_whitelist():
    server, base = server_client()
    try:
        page = json.loads(urlopen(base + "/api/artefacts?limit=1&page=1", timeout=5).read())
        key = page["rows"][0]["artefactKey"]
        detail = json.loads(urlopen(base + "/api/artefact?key=" + quote(key, safe=""), timeout=5).read())
        assert detail["uri"].endswith("/" + key)
        assert len(detail["relations"]) == 9
        with pytest.raises(HTTPError) as exc:
            urlopen(base + "/api/artefacts?unexpected=1", timeout=5)
        assert exc.value.code == 400
    finally:
        server.shutdown()
        server.server_close()


def test_frontend_query_endpoint_marks_graphdb_as_not_run():
    server, base = server_client()
    try:
        data = json.loads(urlopen(base + "/api/query/cq1?engine=graphdb", timeout=5).read())
        assert data["status"] == "Partial / Not run"
        assert data["live"] is False
        assert "GraphDB" in data["error"]
        assert data["sparql"].startswith("PREFIX")
        with pytest.raises(HTTPError) as exc:
            urlopen(base + "/api/query/cq4?municipality=%22%20%7D%20%23", timeout=5)
        assert exc.value.code == 400
    finally:
        server.shutdown()
        server.server_close()


def test_frontend_parameterized_cq8_executes_and_compares_to_pandas():
    server, base = server_client()
    try:
        result = json.loads(urlopen(
            base + "/api/query/cq8?engine=python&bounds=60,61,21,25", timeout=60
        ).read())
        assert result["live"] is True
        assert result["total"] == 2447
        assert result["parity"] == "PASS"
        assert result["seconds"] >= 0
        csv_response = urlopen(base + result["csvUrl"], timeout=60)
        assert csv_response.headers.get_content_type() == "text/csv"
        assert len(csv_response.read().splitlines()) == result["total"] + 1
    finally:
        server.shutdown()
        server.server_close()


def test_ground_triples_equal_ignores_serialization_order(tmp_path):
    from rdflib import Graph, URIRef, Literal
    from aada_kg.submission_audit import ground_triples_equal
    g = Graph()
    g.add((URIRef("urn:a"), URIRef("urn:p"), Literal("x")))
    g.serialize(tmp_path / "a.owl", format="xml")
    g.serialize(tmp_path / "a.ttl", format="turtle")
    assert ground_triples_equal(tmp_path / "a.owl", tmp_path / "a.ttl")["ground_equal"]


def test_graphdb_verified_requires_all_eleven_queries():
    from aada_kg.submission_audit import graphdb_verified
    assert not graphdb_verified({"preflight": {"status": "success"}, "queries": []})
    assert graphdb_verified({"preflight": {"status": "success"}, "all_queries_verified": True,
                             "queries": [{}] * 11})
