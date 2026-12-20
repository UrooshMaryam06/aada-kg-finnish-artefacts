from collections import Counter

from rdflib import BNode, OWL, RDF

from .common import ROOT, PROCESSED, read_csv, write_json
from .conversion import RDF_OUTPUT
from .ontology import AADA, COMMENTS, DATA_PROPERTIES, OBJECT_PROPERTIES, SUBCLASSES, graph

OUTPUT = ROOT / "outputs/validation"


def validate():
    result = graph().parse(RDF_OUTPUT / "aada_combined.ttl")
    asserted = graph().parse(RDF_OUTPUT / "aada_asserted.owl", format="xml")
    rows = read_csv(PROCESSED / "normalized.csv")
    expected = {AADA[f"artefact/{row['artefact_key']}"] for row in rows}
    actual = {subject for cls in SUBCLASSES for subject in result.subjects(RDF.type, AADA[cls])}
    missing_constituents = sum(triple not in result for triple in asserted)
    asserted_count = len(asserted)
    del asserted
    combined_xml = graph().parse(RDF_OUTPUT / "aada_combined.owl", format="xml")
    xml_count = len(combined_xml)
    missing_grounded = sum(not any(isinstance(term, BNode) for term in triple)
                           and triple not in result for triple in combined_xml)
    del combined_xml
    photos = Counter(result.objects(None, AADA.hasPhoto))
    checks = {
        "source_to_rdf": actual == expected and len(actual) == len(rows),
        "xml_assertions_in_turtle_combined": missing_constituents == 0,
        "combined_xml_and_turtle_grounded_assertions": xml_count == len(result) and missing_grounded == 0,
        "functional_site_and_museum": all(
            max(Counter(result.subjects(predicate)).values(), default=0) <= 1
            for predicate in (AADA.foundAt, AADA.heldBy)
        ),
        "inverse_functional_photo": max(photos.values(), default=0) <= 1,
        "object_properties": {term for term in result.subjects(RDF.type, OWL.ObjectProperty)
                              if str(term).startswith(str(AADA))} == {AADA[name] for name in OBJECT_PROPERTIES},
        "datatype_properties": {term for term in result.subjects(RDF.type, OWL.DatatypeProperty)
                                if str(term).startswith(str(AADA))} == {AADA[name] for name in DATA_PROPERTIES},
        "named_classes": {term for term in result.subjects(RDF.type, OWL.Class)
                          if str(term).startswith(str(AADA))} == {AADA[name] for name in COMMENTS},
    }
    details = {"selected_rows": len(rows), "artefacts": len(actual), "combined_triples": len(result),
               "asserted_rdfxml_triples": asserted_count, "combined_rdfxml_triples": xml_count,
               "checks": checks,
               "missing_iris": sorted(map(str, expected - actual)),
               "unexpected_iris": sorted(map(str, actual - expected))}
    write_json(OUTPUT / "full_validation.json", details)
    print(checks)
    if not all(checks.values()):
        raise ValueError("Graph validation failed; see full_validation.json")
