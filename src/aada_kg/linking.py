from collections import defaultdict
from time import sleep
import re

from rdflib import OWL, RDF, RDFS, SKOS, URIRef

from .common import ROOT, read_csv, write_csv, write_json
from .conversion import RDF_OUTPUT
from .dataset import segment
from .ontology import AADA, graph
from .querying import QUERY_ROOT, RESULTS, error_status, remote_select

EXTERNAL = ROOT / "data/external"
WIKIDATA = "https://query.wikidata.org/sparql"
DBPEDIA = "https://dbpedia.org/sparql"
ENTITY = {"Wikidata": "http://www.wikidata.org/entity/", "DBpedia": "http://dbpedia.org/resource/"}
CLASSES = {"museum": AADA.Museum, "municipality": AADA.Municipality,
           "material": AADA.Material, "period": AADA.Period}


def reviewed_mapping(row, asserted):
    kind, key, identifier = row["kind"], row["key"], row["identifier"]
    if row["status"] != "verified" or not row["evidence"] or not row["reviewed_date"]:
        return None
    expected = "sameAs" if kind in {"museum", "municipality"} else "exactMatch"
    if row["predicate"] != expected:
        raise ValueError(f"Wrong predicate for reviewed link: {row}")
    local = AADA[f"{kind}/{segment(key)}"]
    if (local, RDF.type, CLASSES[kind]) not in asserted:
        return None
    if row["service"] == "Wikidata" and not re.fullmatch(r"Q[1-9]\d*", identifier):
        raise ValueError("Invalid Wikidata entity identifier")
    if row["service"] == "DBpedia" and not re.fullmatch(r"[A-Za-z0-9_()%-]+", identifier):
        raise ValueError("Invalid DBpedia resource segment")
    return local, OWL.sameAs if expected == "sameAs" else SKOS.exactMatch, URIRef(
        ENTITY[row["service"]] + identifier)


def link():
    asserted = graph().parse(RDF_OUTPUT / "aada_combined.ttl")
    reviewed = read_csv(EXTERNAL / "link_review.csv")
    links = graph()
    accepted, rejected = [], []
    for row in reviewed:
        assertion = reviewed_mapping(row, asserted)
        if assertion:
            links.add(assertion)
            accepted.append({**row, "local_uri": str(assertion[0]), "external_uri": str(assertion[2])})
        elif row["status"] == "rejected":
            rejected.append(row)
    unresolved = []
    coverage = {}
    for kind, cls in CLASSES.items():
        entities = set(asserted.subjects(RDF.type, cls))
        linked = entities.intersection(links.subjects())
        coverage[kind] = {"entities": len(entities), "linked": len(linked), "unlinked": len(entities-linked)}
        for entity in sorted(entities - linked):
            labels = sorted(map(str, asserted.objects(entity, RDFS.label)))
            unresolved.append({"kind": kind, "local_uri": str(entity), "label": " | ".join(labels),
                               "status": "requires identity or scope review"})
    write_csv(EXTERNAL / "wikidata_candidates.csv", [row for row in reviewed if row["service"] == "Wikidata"])
    write_csv(EXTERNAL / "verified_links.csv", accepted)
    write_csv(EXTERNAL / "rejected_links.csv", rejected)
    write_csv(EXTERNAL / "unresolved_links.csv", unresolved)
    write_json(EXTERNAL / "coverage.json", coverage)
    links.serialize(RDF_OUTPUT / "aada_external_links.ttl", format="turtle")
    print("External link triples:", len(links), coverage)


def fetch(endpoint, sparql):
    for attempt in range(2):
        try:
            return remote_select(endpoint, sparql, timeout=25)
        except Exception as error:
            if attempt or error_status(error) not in {"timeout", "network failure", "rate limited"}:
                raise
            sleep(2)


def batch_candidates():
    query = (QUERY_ROOT / "federated/municipality_candidates.rq").read_text(encoding="utf-8")
    try:
        response = fetch(WIKIDATA, query)
        write_json(EXTERNAL / "wikidata_municipality_response.json", response)
        names = defaultdict(set)
        for row in response["results"]["bindings"]:
            names[row["name"]["value"].casefold().strip()].add(row["entity"]["value"])
        proposed = []
        for row in read_csv(EXTERNAL / "unresolved_links.csv"):
            if row["kind"] == "municipality":
                for candidate in sorted(names[row["label"].casefold().strip()]):
                    proposed.append({**row, "candidate": candidate})
        write_csv(EXTERNAL / "wikidata_batch_matched_for_review.csv", proposed,
                  ["kind", "local_uri", "label", "status", "candidate"])
        status = {"status": "success", "candidate_rows": len(proposed)}
    except Exception as error:
        status = {"status": error_status(error), "detail": str(error)}
    write_json(EXTERNAL / "wikidata_batch_status.json", status)
    print(status)


def federation(question=None):
    asserted = graph().parse(RDF_OUTPUT / "aada_combined.ttl")
    asserted.parse(RDF_OUTPUT / "aada_external_links.ttl")
    output = RESULTS / "federation"
    report_path = output / "execution.json"
    reports = []
    # The query's own local graph pattern is also used to bind the remote VALUES block.
    for code in (question,) if question else ("cq09", "cq10", "cq11"):
        path = next((QUERY_ROOT / "federated").glob(f"{code}_*.rq"))
        raw = path.read_text(encoding="utf-8")
        prefixes, body = raw.split("SELECT DISTINCT ", 1)
        local_header, remote = re.split(r"\bSERVICE <[^>]+> \{", body, maxsplit=1)
        terms, local = local_header.split("WHERE {", 1)
        local_vars = [item for item in terms.split() if item in {"?entity", "?municipality", "?museum", "?material"}]
        local_rows = list(asserted.query(prefixes + "SELECT DISTINCT " + " ".join(local_vars) + " WHERE {" + local + "}"))
        entities = sorted({row[local_vars.index("?entity")] for row in local_rows})
        if not entities:
            reports.append({"query": code, "status": "no verified local bindings"})
            continue
        remote_pattern = remote.rsplit("}", 2)[0]
        remote_vars = [item for item in terms.split() if item == "?entity" or item not in local_vars]
        values = " ".join(entity.n3() for entity in entities)
        query = (prefixes + "SELECT DISTINCT " + " ".join(remote_vars) + " WHERE {\n"
                 + "VALUES ?entity { " + values + " }\n" + remote_pattern + "\n}")
        try:
            source = DBPEDIA if code == "cq11" else WIKIDATA
            response = fetch(source, query)
            write_json(output / f"{code}_remote_response.json", response)
            remotes = defaultdict(list)
            for match in response["results"]["bindings"]:
                remotes[match["entity"]["value"]].append(match)
            answers = []
            for row in local_rows:
                local_values = {field[1:]: str(value) for field, value in zip(local_vars, row)}
                for match in remotes[local_values["entity"]]:
                    answers.append({**local_values, **{
                        key: value["value"] for key, value in match.items()
                    }})
            fields = [field[1:] for field in terms.split()]
            write_csv(output / f"{path.stem}.csv", answers, fields)
            reports.append({"query": code, "status": "success" if answers else "success, zero rows",
                            "local_ids": len(entities), "rows": len(answers)})
        except Exception as error:
            reports.append({"query": code, "status": error_status(error), "detail": str(error)})
        sleep(1)
    if question and report_path.exists():
        import json
        previous = json.loads(report_path.read_text(encoding="utf-8"))
        reports = sorted([entry for entry in previous if entry["query"] != question] + reports,
                         key=lambda entry: entry["query"])
    write_json(report_path, reports)
    print(reports)
