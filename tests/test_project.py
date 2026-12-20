from collections import Counter
from decimal import Decimal
from hashlib import md5
from io import BytesIO
from zipfile import ZipFile

import pytest
from pyproj import Geod
from rdflib import Graph, Literal, OWL, RDF, RDFS, XSD
from rdflib.collection import Collection
from rdflib.compare import isomorphic

from aada_kg.acquisition import FILENAME, checked_members
from aada_kg.common import CONFIG, PROCESSED, ROOT, read_csv
from aada_kg.conversion import SAMPLES, build_assertions
from aada_kg.dataset import assign_identifiers, clean, coordinate_pair, museum_code, normalize_record
from aada_kg.linking import reviewed_mapping
from aada_kg.ontology import AADA, COMMENTS, DATA_PROPERTIES, OBJECT_PROPERTIES, build_schema, period_uri
from aada_kg.querying import QUERY_ROOT, render
from aada_kg.reasoning import DEFINED
from aada_kg.submission_audit import requirements_status


def test_archive():
    path = ROOT / "data/raw" / FILENAME
    if not path.exists():
        path = ROOT / FILENAME
    if not path.exists():
        pytest.skip("Official archive was not acquired")
    assert md5(path.read_bytes()).hexdigest() == CONFIG["archive_md5"]
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        assert list(checked_members(archive))


def test_rejects_unsafe_archives():
    path = BytesIO()
    with ZipFile(path, "w") as archive:
        archive.writestr("../outside.xlsx", "test")
    with ZipFile(path) as archive, pytest.raises(ValueError, match="Unsafe"):
        list(checked_members(archive))


def test_reconcile_rows():
    records = read_csv(PROCESSED / "normalized.csv")
    assert Counter(r["sheet"] for r in records) == {
        name: fields[3] for name, fields in CONFIG["sheets"].items()
    }
    assert len(records) == len({r["artefact_key"] for r in records}) == 33660
    assert len({(r["sheet"], r["row"]) for r in records}) == len(records)
    manifest = read_csv(PROCESSED / "subset_manifest.csv")
    assert [(r["sheet"], r["row"], r["artefact_key"]) for r in records] == [
        (r["sheet"], r["row"], r["artefact_key"]) for r in manifest
    ]


def test_requirements_status_schema_and_summary():
    status = requirements_status()
    assert set(status) == {"completed_utc", "summary", "rows"}
    assert set(status["summary"]) == {"Done", "Partial", "Missing"}
    assert status["summary"]["Done"] + status["summary"]["Partial"] + status["summary"]["Missing"] == len(status["rows"])
    assert len(status["rows"]) >= 20
    assert len({row["id"] for row in status["rows"]}) == len(status["rows"])
    for row in status["rows"]:
        assert set(row) == {"id", "area", "requirement", "implementation", "evidence", "status", "fix_applied"}
        assert row["status"] in {"Done", "Partial", "Missing"}
    rows = {row["id"]: row for row in status["rows"]}
    assert {"M2-01", "M2-04", "M3-03", "M4-03", "PROTEGE-01"} <= set(rows)
    assert rows["PROTEGE-01"]["status"] == "Partial"
    assert rows["M2-03"]["status"] == "Done"
    assert rows["M4-02"]["status"] == "Done"


def test_normalization():
    assert clean(None) == ""
    assert clean("  A\u030aland ") == "Åland"
    assert museum_code(" tmm ") == museum_code("TMK") == "TMM"
    assert museum_code(" ÅM ") == "ÅM"
    raw = {"Site id": "uusi 4622", "Main number": "00123", "Collection": "ÅM", "Phase": "SA"}
    normalized, _ = normalize_record(raw, "test", "test", 7, "StoneAge", "StoneTool", "test")
    assert normalized["site_id"] == "uusi 4622"
    assert normalized["main"] == "00123"
    assert normalized["certainty"] == ""
    assign_identifiers([normalized])
    assert normalized["artefact_key"] == "%C3%85M_00123"


def test_duplicate_catalogue_and_photo():
    raw = {"Main number": "00123", "Collection": "KM", "Phase": "SA", "Photo ID": "ref"}
    rows = [normalize_record(raw, "test", "test", row, "StoneAge", "StoneTool", "test")[0]
            for row in (7, 8)]
    collisions, photos = assign_identifiers(rows)
    first_keys = [r["artefact_key"] for r in rows]
    assign_identifiers(list(reversed(rows)))
    assert first_keys == [r["artefact_key"] for r in rows]
    assert len(collisions) == len(photos) == 2
    graph = build_assertions(rows)
    assert len(set(graph.objects(None, AADA.hasPhoto))) == 2
    assert set(graph.objects(None, AADA.photoId)) == {Literal("ref", datatype=XSD.string)}
    assert not list(graph.objects(None, AADA.certainty))


def test_coordinates():
    lat, lon, residual = coordinate_pair("3426655", "6698998")
    assert 60 < lat < 61 and 25 < lon < 26
    assert residual < 0.01
    assert coordinate_pair("", "6698998") is None
    with pytest.raises(ValueError):
        coordinate_pair("6698998", "3426655")
    with pytest.raises(ValueError):
        coordinate_pair("NaN", "6698998")


def test_luistari_register_coordinates():
    # Finnish Heritage Agency Kyppi entry 50010032 publishes both coordinate systems.
    latitude, longitude, residual = coordinate_pair("3238661", "6787882")
    _, _, distance = Geod(ellps="WGS84").inv(longitude, latitude, 22.14658815, 61.11261928)
    assert distance < 1
    assert residual < 0.01


def test_schema_inventory_and_ranges():
    result = build_schema()
    local = lambda value: str(value).startswith(str(AADA))
    assert {x for x in result.subjects(RDF.type, OWL.Class) if local(x)} == {AADA[n] for n in COMMENTS}
    assert {x for x in result.subjects(RDF.type, OWL.ObjectProperty) if local(x)} == {
        AADA[n] for n in OBJECT_PROPERTIES
    }
    assert {x for x in result.subjects(RDF.type, OWL.DatatypeProperty) if local(x)} == {
        AADA[n] for n in DATA_PROPERTIES
    }
    for name, (domain, target, characteristic) in OBJECT_PROPERTIES.items():
        assert result.value(AADA[name], RDFS.domain) == AADA[domain]
        assert result.value(AADA[name], RDFS.range) == AADA[target]
        if characteristic:
            assert (AADA[name], RDF.type, characteristic) in result
    for name, (domain, target, parent) in DATA_PROPERTIES.items():
        assert result.value(AADA[name], RDFS.domain) == AADA[domain]
        assert result.value(AADA[name], RDFS.range) == target
        if parent:
            assert result.value(AADA[name], RDFS.subPropertyOf) == parent


def test_owl_axioms():
    result = build_schema()
    periods = result.value(result.value(AADA.Period, OWL.equivalentClass), OWL.oneOf)
    assert set(Collection(result, periods)) == {period_uri(name) for name in CONFIG["workbooks"]}
    for kind in ("StoneTool", "Amber"):
        assert set(result.objects(AADA[kind], OWL.disjointWith)) == {
            AADA.BronzeObject, AADA.IronArtefact, AADA.SilverGoldArtefact
        }
    assert result.value(AADA.Bead, OWL.disjointWith) is None
    for cls, predicate in [
        ("NonMetalArtefact", OWL.complementOf), ("IronAgeBronzeArtefact", OWL.hasValue),
        ("PhotographedArtefact", OWL.minQualifiedCardinality),
        ("FoundAtSiteArtefact", OWL.someValuesFrom), ("FoundAtSiteArtefact", OWL.allValuesFrom)
    ]:
        eq = result.value(AADA[cls], OWL.equivalentClass)
        assert any(result.value(node, predicate) is not None
                   for node in Collection(result, result.value(eq, OWL.intersectionOf)))


def test_serializations_and_manual_sample():
    for name in ("aada_tbox", "aada_sample", "aada_sample_auto"):
        owl = Graph().parse(ROOT / f"ontology/{name}.owl")
        ttl = Graph().parse(ROOT / f"ontology/{name}.ttl")
        assert isomorphic(owl, ttl)
    source = {(r["sheet"], r["row"]): r for r in read_csv(PROCESSED / "normalized.csv")}
    sample = Graph().parse(SAMPLES / "manual_sample.ttl")
    for annotation in read_csv(SAMPLES / "sample_annotations.csv"):
        record = source[annotation["sheet"], annotation["row"]]
        subject = AADA[f"artefact/{record['artefact_key']}"]
        assert (subject, RDF.type, AADA[record["class"]]) in sample
        assert sample.value(subject, AADA.artefactTypeLabel) == Literal(record["type"], datatype=XSD.string)
        assert annotation["municipality"] == record["municipality"]
        photo = sample.value(subject, AADA.hasPhoto)
        assert (str(sample.value(photo, AADA.photoId)) if photo else "") == record["photo_id"]
        assert not any((subject, RDF.type, AADA[name]) in sample for name in DEFINED)


@pytest.mark.parametrize("path", sorted(QUERY_ROOT.glob("*/*.rq")))
def test_sparql_syntax(path):
    assert render(path)


def test_parameter_safety():
    sample = Graph().parse(ROOT / "ontology/aada_sample.ttl")
    query = QUERY_ROOT / "local/cq04_municipality.rq"
    assert len(list(sample.query(render(query, "Turku")))) == 2
    assert not list(sample.query(render(query, '" } # injected\nSELECT * {}')))
    with pytest.raises(ValueError):
        render(QUERY_ROOT / "local/cq08_bounding_box.rq", bounds=(Decimal("NaN"), 80, 0, 1))


def test_multiperiod_counts_distinct_periods():
    result = Graph()
    site = AADA["fixture/site"]
    for index, phase in enumerate(["IronAge", "IronAge", "BronzeAge"]):
        artefact = AADA[f"fixture/artefact-{index}"]
        result.add((artefact, AADA.foundAt, site))
        result.add((artefact, AADA.hasPhase, period_uri(phase)))
    query = QUERY_ROOT / "local/cq02_multiperiod_sites.rq"
    assert [(row.site, int(row.periodCount)) for row in result.query(render(query))] == [(site, 2)]


def test_external_links_require_review():
    asserted = Graph()
    museum = AADA["museum/KM"]
    asserted.add((museum, RDF.type, AADA.Museum))
    review = {"kind": "museum", "key": "KM", "identifier": "Q1418136", "service": "Wikidata",
              "predicate": "sameAs", "evidence": "https://www.wikidata.org/wiki/Q1418136",
              "reviewed_date": "2026-12-17", "status": "verified"}
    assert reviewed_mapping(review, asserted)[:2] == (museum, OWL.sameAs)
    assert reviewed_mapping({**review, "status": "candidate"}, asserted) is None
    with pytest.raises(ValueError, match="Invalid Wikidata"):
        reviewed_mapping({**review, "identifier": "invented"}, asserted)


def test_owlrl_real_inferences():
    from owlrl import DeductiveClosure, OWLRL_Semantics
    result = build_schema()
    candidate = AADA["fixture/candidate"]
    untyped = AADA["fixture/untyped"]
    site = AADA["fixture/site"]
    result.add((candidate, RDF.type, AADA.BronzeObject))
    result.add((candidate, AADA.hasPhase, period_uri("IronAge")))
    result.add((candidate, AADA.foundAt, site))
    result.add((untyped, AADA.foundAt, site))
    result.add((site, AADA.latitude, Literal("60", datatype=XSD.decimal)))
    original_count = len(result)
    expanded = Graph()
    expanded += result
    DeductiveClosure(OWLRL_Semantics).expand(expanded)
    assert len(result) == original_count
    assert (candidate, RDF.type, AADA.Artefact) in expanded
    assert (untyped, RDF.type, AADA.Artefact) in expanded
    assert (candidate, RDF.type, AADA.MetalArtefact) in expanded
    assert (candidate, RDF.type, AADA.IronAgeBronzeArtefact) in expanded
    assert (site, RDF.type, AADA.ArchaeologicalSite) in expanded
    assert list(expanded.objects(site, DATA_PROPERTIES["latitude"][2]))
