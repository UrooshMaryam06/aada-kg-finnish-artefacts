from collections import Counter, defaultdict

from rdflib import Literal, RDF, RDFS, XSD

from .common import ROOT, PROCESSED, STATS, read_csv, write_csv, write_json
from .dataset import segment
from .ontology import AADA, CONFIG, ONTOLOGY, SUBCLASSES, build_schema, graph, period_uri, serialize

SAMPLES = ROOT / "data/samples"
RDF_OUTPUT = ROOT / "outputs/rdf"


def catalogue(rows):
    """Resolve site-level assertions once across the selected catalogue."""
    sites = defaultdict(lambda: defaultdict(set))
    for record in rows:
        if not record["site_id"]:
            continue
        site = sites[record["site_id"]]
        for key in ("site_name", "municipality"):
            if record[key]:
                site[key].add(record[key])
        if record["latitude"] and record["longitude"]:
            site["coordinates"].add((record["latitude"], record["longitude"]))
    return sites


def string(value):
    return Literal(value, datatype=XSD.string)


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

    linked_sites = {record["site_id"] for record in rows if record["site_id"]}
    for site_id in sorted(linked_sites):
        site = entity(f"site/{segment(site_id)}", "ArchaeologicalSite")
        result.add((site, AADA.siteId, string(site_id)))
        info = sites[site_id]
        for name in sorted(info["site_name"]):
            result.add((site, AADA.siteName, string(name)))
        if len(info["municipality"]) == 1:
            name = next(iter(info["municipality"]))
            municipality = entity(f"municipality/{segment(name)}", "Municipality", name)
            result.add((site, AADA.locatedInMunicipality, municipality))
        if len(info["coordinates"]) == 1:
            lat, lon = next(iter(info["coordinates"]))
            result.add((site, AADA.latitude, Literal(lat, datatype=XSD.decimal)))
            result.add((site, AADA.longitude, Literal(lon, datatype=XSD.decimal)))

    materials = {name: entity(f"material/{name}", "Material", name) for name in CONFIG["materials"]}
    for record in rows:
        key = record["artefact_key"]
        artefact = entity(f"artefact/{key}", record["class"])
        result.add((artefact, AADA.hasPhase, period_uri(record["period"])))
        museum = record["museum"]
        main = record["main"]
        if museum:
            museum_node = entity(f"museum/{segment(museum)}", "Museum",
                                 CONFIG["museums"].get(museum, museum))
            result.add((artefact, AADA.heldBy, museum_node))
        if main:
            collection_number = " ".join(filter(None, (museum, main)))
            if record["sub"]:
                collection_number += ":" + record["sub"]
            result.add((artefact, AADA.collectionNumber, string(collection_number)))
            if museum:
                collection = entity(f"collection/{segment(museum)}_{segment(main)}",
                                    "Collection", f"{museum} {main}")
                result.add((artefact, AADA.partOfCollection, collection))
        if record["site_id"]:
            result.add((artefact, AADA.foundAt, AADA[f"site/{segment(record['site_id'])}"]))
        if record["material"]:
            result.add((artefact, AADA.hasMaterial, materials[record["material"]]))
        for flag in filter(None, record["subperiods"].split("|")):
            phase = entity(f"subperiod/{segment(flag)}", "SubPeriod", flag)
            result.add((artefact, AADA.hasSubPeriod, phase))
        if record["type"] or record["certainty"]:
            identification = entity(f"identification/{key}", "TypeIdentification")
            result.add((artefact, AADA.identifiedAs, identification))
            if record["type"]:
                result.add((artefact, AADA.artefactTypeLabel, string(record["type"])))
            description = " / ".join(dict.fromkeys(filter(None, (
                record["type"], record["subtype"], record["subtype2"]))))
            if description:
                result.add((identification, RDFS.label, Literal(description)))
            if record["certainty"]:
                result.add((identification, AADA.certainty, Literal(record["certainty"], datatype=XSD.integer)))
        if record["photo_id"]:
            photo = entity(f"photo/{key}", "Photograph")
            result.add((artefact, AADA.hasPhoto, photo))
            result.add((photo, AADA.photoId, string(record["photo_id"])))
    return result


def build_sample():
    rows = read_csv(PROCESSED / "normalized.csv")
    reviewed = read_csv(SAMPLES / "sample_annotations.csv")
    index = {(record["sheet"], record["row"]): record for record in rows}
    subset = []
    for annotation in reviewed:
        source = index[annotation["sheet"], annotation["row"]]
        if source["artefact_key"] != annotation["artefact_key"]:
            raise ValueError(f"Sample identifier differs from source row: {annotation}")
        subset.append(source)
    manual = graph().parse(SAMPLES / "manual_sample.ttl", format="turtle")
    ids = {AADA[f"artefact/{record['artefact_key']}"] for record in subset}
    actual = {subject for cls in SUBCLASSES for subject in manual.subjects(RDF.type, AADA[cls])}
    if actual != ids:
        raise ValueError(f"Sample annotation/Turtle mismatch: {ids ^ actual}")
    serialize(build_schema() + manual, ONTOLOGY / "aada_sample")
    automated = build_assertions(subset, catalogue(rows))
    serialize(build_schema() + automated, ONTOLOGY / "aada_sample_auto")
    write_csv(STATS / "sample_assertion_differences.csv", [
        {"assertion_graph": name, "subject": subject.n3(), "predicate": predicate.n3(), "object": obj.n3()}
        for name, difference in (("manual", manual - automated), ("automated", automated - manual))
        for subject, predicate, obj in sorted(difference)
    ])
    print("Manually annotated artefacts:", len(ids), "manual assertion triples:", len(manual))


def convert():
    rows = read_csv(PROCESSED / "normalized.csv")
    sites = catalogue(rows)
    asserted = build_assertions(rows, sites)
    combined = build_schema() + asserted
    serialize(asserted, RDF_OUTPUT / "aada_asserted")
    serialize(combined, RDF_OUTPUT / "aada_combined")
    write_csv(STATS / "site_conflicts.csv", [
        {"site_id": site_id, "field": field, "observations": repr(sorted(values))}
        for site_id, info in sorted(sites.items()) for field, values in info.items() if len(values) > 1
    ])
    keys = [r["artefact_key"] for r in rows]
    class_counts = Counter(str(cls) for _, _, cls in asserted.triples((None, RDF.type, None)))
    property_counts = Counter(str(predicate) for _, predicate, _ in asserted)
    write_csv(STATS / "class_instances.csv", [
        {"class": key, "count": count} for key, count in sorted(class_counts.items())
    ])
    write_csv(STATS / "property_usage.csv", [
        {"property": key, "count": count} for key, count in sorted(property_counts.items())
    ])
    metrics = {"selected_rows": len(rows), "unique_artefact_keys": len(set(keys)),
               "asserted_triples": len(asserted), "combined_triples": len(combined),
               "artefacts": sum(class_counts[str(AADA[name])] for name in SUBCLASSES)}
    write_json(STATS / "reconciliation.json", metrics)
    if metrics["artefacts"] != len(rows) or len(set(keys)) != len(rows):
        raise ValueError(f"Reconciliation failed: {metrics}")
    print(metrics)
