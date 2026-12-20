"""Timestamped, read-only recheck of reviewed external entities and CQ observations."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from time import perf_counter

from rdflib import URIRef
from .common import PROCESSED, ROOT, read_csv, write_csv, write_json
from .graphdb import response_failure
from .querying import RESULTS, remote_select
from .dataset import segment

OUT = ROOT / "evidence/verification"
EXTERNAL = ROOT / "data/external"
WIKIDATA = "https://query.wikidata.org/sparql"


def execute(execution, name, endpoint, query):
    (OUT / f"{name}.rq").write_text(query.strip() + "\n", encoding="utf-8")
    entry = {"endpoint": endpoint, "started_utc": datetime.now(timezone.utc).isoformat()}
    start = perf_counter()
    try:
        data = remote_select(endpoint, query, timeout=45)
        write_json(OUT / f"{name}.json", data)
        rows = [{key: value["value"] for key, value in row.items()}
                for row in data["results"]["bindings"]]
        write_csv(OUT / f"{name}.csv", rows, data["head"]["vars"])
        entry.update(status="success" if rows else "success, zero rows", rows=len(rows))
        return rows
    except Exception as error:
        entry.update(response_failure(error))
        return []
    finally:
        entry["seconds"] = round(perf_counter() - start, 3)
        execution[name] = entry


def iris(values):
    return " ".join(URIRef(value).n3() for value in sorted(set(values)))


def audit_museum_location():
    OUT.mkdir(parents=True, exist_ok=True)
    cached = read_csv(RESULTS / "federation/cq10_museum_location.csv")
    execution = {}
    rows = execute(execution, "cq10_wikidata_location_recheck", WIKIDATA, f"""
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
SELECT DISTINCT ?entity ?location ?coordinates WHERE {{
  VALUES ?entity {{ {iris(row['entity'] for row in cached)} }}
  OPTIONAL {{ ?entity wdt:P131 ?location }}
  OPTIONAL {{ ?entity wdt:P625 ?coordinates }}
}} ORDER BY ?entity ?location ?coordinates""")
    fields = ("entity", "location", "coordinates")
    pairs = lambda records: {tuple(record.get(key, "") for key in fields) for record in records}
    status = execution["cq10_wikidata_location_recheck"]
    if status["status"] in {"success", "success, zero rows"}:
        status["matches_cached"] = pairs(cached) == pairs(rows)
    write_json(OUT / "cq10_location_status.json", status)
    print(status)


def external_audit():
    OUT.mkdir(parents=True, exist_ok=True)
    external = read_csv(EXTERNAL / "verified_links.csv")
    wikidata = [row for row in external if row["service"] == "Wikidata"]
    rejected = read_csv(EXTERNAL / "rejected_links.csv")
    unused = [row for row in read_csv(EXTERNAL / "wikidata_candidates.csv")
              if row["kind"] == "municipality" and row["status"] == "verified"
              and row["identifier"] not in {value["identifier"] for value in wikidata}]
    target_ids = ([row["external_uri"] for row in wikidata]
                  + ["http://www.wikidata.org/entity/" + row["identifier"] for row in rejected + unused])
    population = read_csv(RESULTS / "federation/cq09_population.csv")
    museums = read_csv(RESULTS / "federation/cq10_museum_location.csv")
    descriptions = read_csv(RESULTS / "federation/cq11_material_description.csv")
    execution = {}
    cached_by_municipality = Counter(row["municipality"] for row in population)
    source = read_csv(PROCESSED / "normalized.csv")
    holder_counts = Counter(row["museum"] for row in source
                            if row["period"] == "BronzeAge" and row["class"] == "BronzeObject")
    bronze_holders = {f"https://w3id.org/aada-kg/museum/{segment(museum)}": n
                      for museum, n in holder_counts.items() if museum}
    local_observations = defaultdict(set)
    for row in source:
        if row["site_id"] and row["municipality"]:
            local_observations[row["site_id"]].add(row["municipality"])
    stone_sites = {row["site_id"] for row in source if row["period"] == "StoneAge" and row["site_id"]}
    eligible_names = {next(iter(names)) for key, names in local_observations.items()
                      if key in stone_sites and len(names) == 1}
    linked_municipalities = [row for row in wikidata if row["kind"] == "municipality"
                             and row["key"] in eligible_names]
    execute(execution, "wikidata_identity_alias_recheck", WIKIDATA, f"""
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
SELECT DISTINCT ?item ?kind ?value WHERE {{
  VALUES ?item {{ {iris(target_ids)} }}
  {{ ?item rdfs:label ?value . BIND("label" AS ?kind) FILTER(LANG(?value) IN ("en","fi","sv")) }}
  UNION {{ ?item skos:altLabel ?value . BIND("alias" AS ?kind) FILTER(LANG(?value) IN ("en","fi","sv")) }}
  UNION {{ ?item schema:description ?value . BIND("description" AS ?kind) FILTER(LANG(?value)="en") }}
  UNION {{ ?item wdt:P31 ?value . BIND("instanceOf" AS ?kind) }}
}} ORDER BY ?item ?kind ?value""")
    dated = execute(execution, "cq09_wikidata_statement_recheck", WIKIDATA, f"""
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
PREFIX wikibase: <http://wikiba.se/ontology#>
SELECT DISTINCT ?entity ?statement ?population ?date WHERE {{
  VALUES ?entity {{ {iris(row['external_uri'] for row in linked_municipalities)} }}
  ?entity p:P1082 ?statement .
  ?statement a wikibase:BestRank ; ps:P1082 ?population .
  OPTIONAL {{ ?statement pq:P585 ?date }}
}} ORDER BY ?entity ?date ?population ?statement""")
    dbpedia = [row["external_uri"] for row in external if row["service"] == "DBpedia"]
    predicates = execute(execution, "cq11_dbpedia_predicate_recheck", "https://dbpedia.org/sparql", f"""
PREFIX dbo: <http://dbpedia.org/ontology/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT DISTINCT ?entity ?predicate ?description WHERE {{
  VALUES ?entity {{ {iris(dbpedia)} }}
  ?entity dbo:description ?description .
  BIND(dbo:description AS ?predicate)
  FILTER(LANGMATCHES(LANG(?description), "en"))
}} ORDER BY ?entity ?predicate ?description""")
    new_pairs = {(row["entity"], row["population"]) for row in dated}
    old_pairs = {(row["entity"], row["population"]) for row in population}
    dbpedia_pairs = {(row["entity"], row["description"]) for row in predicates}
    cached_descriptions = {(row["entity"], row["description"]) for row in descriptions}
    history = {"Jalasjärvi", "Jääski", "Kivennapa", "Kuolemajärvi", "Säkkijärvi", "Sortavala", "Viipuri"}
    report = {
        "live_rechecks": execution, "cached_population_municipalities": dict(cached_by_municipality),
        "cached_population_unique_values": len(old_pairs),
        "verified_stone_age_municipalities": len(linked_municipalities),
        "live_best_rank_statements": len({row["statement"] for row in dated}),
        "live_distinct_entity_population_pairs": len(new_pairs),
        "live_statements_with_p585": len({row["statement"] for row in dated if row.get("date")}),
        "population_pairs_added_since_cached": sorted(new_pairs - old_pairs) if dated else None,
        "population_pairs_missing_since_cached": sorted(old_pairs - new_pairs) if dated else None,
        "selected_unlinked_historical_place_names": sorted(
            r["label"] for r in read_csv(EXTERNAL / "unresolved_links.csv")
            if r["kind"] == "municipality" and r["label"] in history),
        "bronze_age_holding_counts": bronze_holders,
        "cached_museum_rows": [{**row, "verified_local_holdings": bronze_holders.get(row["museum"], 0),
                                "reviewed_identity": any(item["local_uri"] == row["museum"]
                                                        and item["external_uri"] == row["entity"]
                                                        for item in wikidata)}
                               for row in museums],
        "description_predicates_from_live_recheck": sorted({row["predicate"] for row in predicates}),
        "cached_descriptions_match_live_values": dbpedia_pairs == cached_descriptions if predicates else None,
    }
    write_json(OUT / "external_reaudit.json", report)
    audit_museum_location()
    print(execution)
