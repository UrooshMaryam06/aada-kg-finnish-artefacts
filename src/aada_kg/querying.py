from decimal import Decimal
from http.client import HTTPException
import re
from urllib.error import HTTPError, URLError

import pandas as pd
from rdflib import Literal, RDF
from rdflib.plugins.sparql.parser import parseQuery
from SPARQLWrapper import GET, JSON, POST, SPARQLWrapper

from .common import ROOT, PROCESSED, write_csv, write_json
from .dataset import segment
from .ontology import AADA, ONTOLOGY, graph
from .conversion import RDF_OUTPUT
from .reasoning import EVIDENCE

QUERY_ROOT = ROOT / "queries"
RESULTS = ROOT / "outputs/query_results"
DEFAULT_BOUNDS = (60, 61, 21, 25)
USER_AGENT = "AADA-KG-Team6/1.0 (AI311 scholarly coursework)"


def decimal_bounds(bounds):
    min_lat, max_lat, min_lon, max_lon = values = tuple(Decimal(str(value)) for value in bounds)
    if not all(value.is_finite() for value in values):
        raise ValueError("Bounding coordinates must be finite")
    if not (-90 <= min_lat <= max_lat <= 90 and -180 <= min_lon <= max_lon <= 180):
        raise ValueError("Invalid latitude/longitude bounds")
    return values


def render(path, municipality="Turku", bounds=DEFAULT_BOUNDS):
    query = path.read_text(encoding="utf-8")
    if "# parameter: municipality" in query:
        # RDFLib may use triple-quoted syntax for newlines. Keep the VALUES clause on one line.
        query = re.sub(r'(?m)^.*# parameter: municipality$', lambda _: (
            "  VALUES ?municipalityName { " + Literal(municipality).n3() + " }"), query)
    if "# parameter: bounds" in query:
        values = " ".join(format(value, "f") for value in decimal_bounds(bounds))
        query = re.sub(r'(?m)^.*# parameter: bounds$', (
            f"  VALUES (?minLat ?maxLat ?minLon ?maxLon) {{ ({values}) }}"), query)
    parseQuery(query)
    return query


def expected_results(municipality, bounds):
    frame = pd.read_csv(PROCESSED / "normalized.csv", dtype=str, keep_default_na=False)
    frame["artefact"] = str(AADA) + "artefact/" + frame["artefact_key"]
    located = frame.loc[frame.site_id.ne("")]
    by_period = located.groupby("site_id").period.nunique()
    holdings = frame.loc[frame.museum.ne("")].groupby(["museum", "period"]).artefact.nunique()
    names = located.loc[located.municipality.ne("")].groupby("site_id").municipality.agg(set)
    matching = names[names.map(lambda observed: observed == {municipality})].index
    min_lat, max_lat, min_lon, max_lon = decimal_bounds(bounds)
    pairs = located.loc[located.latitude.ne(""), ["site_id", "latitude", "longitude"]].drop_duplicates()
    pairs = pairs.loc[~pairs.site_id.duplicated(keep=False)]
    in_box = pairs.loc[
        pairs.latitude.map(lambda value: min_lat <= Decimal(value) <= max_lat)
        & pairs.longitude.map(lambda value: min_lon <= Decimal(value) <= max_lon)
    ]
    source_categories = {"StoneTool": "Inferred non-metal", "Amber": "Inferred non-metal",
                         "BronzeObject": "Inferred metal", "IronArtefact": "Inferred metal",
                         "SilverGoldArtefact": "Inferred metal", "Bead": "Unclassified"}

    def artefacts(condition):
        return {(value,) for value in frame.loc[condition, "artefact"]}

    return {
        "cq01": artefacts(frame["class"].eq("BronzeObject") & frame.period.eq("IronAge")),
        "cq02": {(str(AADA[f"site/{segment(s)}"]), str(n)) for s, n in by_period.items() if n > 1},
        "cq03": {(str(AADA[f"museum/{segment(m)}"]), str(AADA[f"period/{p}"]), str(n))
                 for (m, p), n in holdings.items()},
        "cq04": artefacts(frame.site_id.isin(matching)),
        "cq05": artefacts(frame.photo_id.ne("")),
        "cq06": set(zip(frame.artefact, frame["class"].map(source_categories))),
        "cq07": artefacts(frame.certainty.eq("1")),
        "cq08": {(str(AADA[f"site/{segment(s)}"]), Decimal(lat), Decimal(lon))
                 for s, lat, lon in in_box.itertuples(index=False, name=None)},
    }


def _local_graph(sample):
    asserted_path = ONTOLOGY / "aada_sample.ttl" if sample else RDF_OUTPUT / "aada_combined.ttl"
    result = graph().parse(asserted_path)
    name = "sample" if sample else "full"
    types = EVIDENCE / f"hermit_{name}_memberships.ttl"
    taxonomy = EVIDENCE / "hermit_schema_hierarchy.ttl"
    if types.exists():
        result.parse(types)
    if taxonomy.exists():
        result.parse(taxonomy)
    return result, types.exists(), taxonomy.exists()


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
        actual = set(values)
        if code == "cq08":
            actual = {(s, Decimal(lat), Decimal(lon)) for s, lat, lon in values}
        if code in expected:
            missing, extra = expected[code] - actual, actual - expected[code]
            if missing or extra:
                write_json(target / f"{code}_mismatch.json",
                           {"missing": sorted(missing), "extra": sorted(extra)})
            status = "PASS" if not missing and not extra else "FAIL"
        else:
            status = "executed on curated sample"
        report.append({"query": code, "rows": len(values), "status": status})
    if classified:
        paths = {
            "cq01": "IronAgeBronzeArtefact", "cq05": "PhotographedArtefact",
            "cq06": None
        }
        inferred_counts = {}
        for code, cls in paths.items():
            if cls:
                direct_path = next((QUERY_ROOT / "local").glob(f"{code}_*.rq"))
                direct = {row[0] for row in result.query(render(direct_path, municipality, bounds))}
                inferred = set(result.subjects(RDF.type, AADA[cls]))
                inferred_counts[code] = {"direct_count": len(direct), "inferred_count": len(inferred),
                                         "equal": direct == inferred}
        write_json(target / "hermit_relationship_comparison.json", inferred_counts)
    if classified or taxonomy:
        demo = result.query(render(QUERY_ROOT / "validation/no_known_metal.rq"))
        write_csv(target / "no_known_metal.csv", [{"artefact": str(row[0])} for row in demo], ["artefact"])
        write_json(target / "cq06_reasoning_source.json", {
            "source": "HermiT instance classifications" if classified else
                      "HermiT inferred T-Box subclass relationships with SPARQL subclass traversal"
        })
    write_csv(target / "query_validation.csv", report)
    print(report)
    if any(item["status"] == "FAIL" for item in report):
        raise ValueError("At least one local query disagrees with the normalized tables")


def remote_select(endpoint, sparql, timeout=90):
    client = SPARQLWrapper(endpoint, agent=USER_AGENT)
    client.setMethod(GET if endpoint == "https://dbpedia.org/sparql" else POST)
    client.setTimeout(timeout)
    client.setQuery(sparql)
    client.setReturnFormat(JSON)
    return client.query().convert()


def error_status(error):
    if isinstance(error, HTTPError) and error.code == 429:
        return "rate limited"
    if isinstance(error, TimeoutError) or isinstance(getattr(error, "reason", None), TimeoutError):
        return "timeout"
    if isinstance(error, HTTPError):
        return f"HTTP failure {error.code}"
    if isinstance(error, (OSError, URLError, HTTPException)):
        return "network failure"
    return "query or response failure"
