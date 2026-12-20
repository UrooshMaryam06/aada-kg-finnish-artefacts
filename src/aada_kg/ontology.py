import re

import yaml
from rdflib import BNode, DCTERMS, Graph, Literal, Namespace, OWL, RDF, RDFS, XSD
from rdflib.collection import Collection

from .common import ROOT

ONTOLOGY = ROOT / "ontology"
CONFIG = yaml.safe_load((ROOT / "config/ontology_config.yaml").read_text(encoding="utf-8"))
AADA = Namespace(CONFIG["namespace"])
GEO = Namespace("http://www.w3.org/2003/01/geo/wgs84_pos#")
SUBCLASSES = CONFIG["subclasses"]
METALS = ["BronzeObject", "IronArtefact", "SilverGoldArtefact"]
COMMENTS = {
    "Artefact": "A selected single-artefact collection entry in AADA.",
    "StoneTool": "A stone artefact from the selected Stone Age stone sheet.",
    "Amber": "An artefact from the selected Stone Age amber sheet.",
    "BronzeObject": "A bronze artefact from the selected Bronze or Iron Age bronze sheets.",
    "IronArtefact": "An artefact classified by the selected Iron Age iron sheet.",
    "SilverGoldArtefact": "An entry in the Iron Age silver and gold category.",
    "Bead": "An Iron Age bead whose material can vary.",
    "ArchaeologicalSite": "A source-identified archaeological find location.",
    "Municipality": "A municipality or historical local administrative area as identified in AADA.",
    "Museum": "An institution represented by a documented collection signum.",
    "Collection": "A catalogue accession group identified within a museum.",
    "Period": "One of the three broad periods of Finnish prehistory used in AADA.",
    "SubPeriod": "A finer chronological designation recorded by a source flag.",
    "Material": "A material concept used to describe artefact composition.",
    "Photograph": "An artefact-specific reference to source photographic documentation.",
    "TypeIdentification": "A typological assignment and its optional certainty for one artefact.",
    "MetalArtefact": "A member of at least one of the three designated metal artefact classes.",
    "NonMetalArtefact": "An artefact whose membership in the metal union is logically excluded.",
    "IronAgeBronzeArtefact": "A BronzeObject with Iron Age among its phases.",
    "PhotographedArtefact": "An artefact with at least one Photograph reference.",
    "FoundAtSiteArtefact": "An artefact with a recorded find site and only archaeological-site fillers."
}
OBJECT_PROPERTIES = {
    "foundAt": ("Artefact", "ArchaeologicalSite", OWL.FunctionalProperty),
    "heldBy": ("Artefact", "Museum", OWL.FunctionalProperty),
    "partOfCollection": ("Artefact", "Collection", None),
    "hasPhase": ("Artefact", "Period", None),
    "hasSubPeriod": ("Artefact", "SubPeriod", None),
    "hasMaterial": ("Artefact", "Material", None),
    "identifiedAs": ("Artefact", "TypeIdentification", None),
    "locatedInMunicipality": ("ArchaeologicalSite", "Municipality", None),
    "hasPhoto": ("Artefact", "Photograph", OWL.InverseFunctionalProperty),
}
DATA_PROPERTIES = {
    "collectionNumber": ("Artefact", XSD.string, DCTERMS.identifier),
    "artefactTypeLabel": ("Artefact", XSD.string, None),
    "siteId": ("ArchaeologicalSite", XSD.string, None),
    "siteName": ("ArchaeologicalSite", XSD.string, None),
    "latitude": ("ArchaeologicalSite", XSD.decimal, GEO.lat),
    "longitude": ("ArchaeologicalSite", XSD.decimal, GEO.long),
    "certainty": ("TypeIdentification", XSD.integer, None),
    "photoId": ("Photograph", XSD.string, None),
}


def graph():
    result = Graph()
    for key, namespace in {"aada": AADA, "geo": GEO, "dcterms": DCTERMS}.items():
        result.bind(key, namespace)
    return result


def label(name):
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name)


def period_uri(name):
    return AADA[f"period/{name}"]


def build_schema():
    result = graph()
    result.add((AADA.ontology, RDF.type, OWL.Ontology))
    result.add((AADA.ontology, RDFS.label, Literal("AADA Knowledge Graph", lang="en")))
    for name, comment in COMMENTS.items():
        result.add((AADA[name], RDF.type, OWL.Class))
        result.add((AADA[name], RDFS.label, Literal(label(name), lang="en")))
        result.add((AADA[name], RDFS.comment, Literal(comment, lang="en")))
    for name in SUBCLASSES:
        result.add((AADA[name], RDFS.subClassOf, AADA.Artefact))
    for nonmetal in ["StoneTool", "Amber"]:
        for metal in METALS:
            result.add((AADA[nonmetal], OWL.disjointWith, AADA[metal]))
    for name, (domain, range_name, characteristic) in OBJECT_PROPERTIES.items():
        prop = AADA[name]
        result.add((prop, RDF.type, OWL.ObjectProperty))
        result.add((prop, RDFS.domain, AADA[domain]))
        result.add((prop, RDFS.range, AADA[range_name]))
        result.add((prop, RDFS.label, Literal(label(name), lang="en")))
        if characteristic:
            result.add((prop, RDF.type, characteristic))
    for name, (domain, datatype, parent) in DATA_PROPERTIES.items():
        prop = AADA[name]
        result.add((prop, RDF.type, OWL.DatatypeProperty))
        result.add((prop, RDFS.domain, AADA[domain]))
        result.add((prop, RDFS.range, datatype))
        result.add((prop, RDFS.label, Literal(label(name), lang="en")))
        if parent:
            result.add((parent, RDF.type, OWL.DatatypeProperty))
            result.add((prop, RDFS.subPropertyOf, parent))

    def list_expression(kind, items, token):
        node = BNode(token)
        head = BNode(f"{token}-list")
        Collection(result, head, items)
        result.add((node, RDF.type, OWL.Class))
        result.add((node, kind, head))
        return node

    def restriction(prop, kind, target, token):
        node = BNode(token)
        result.add((node, RDF.type, OWL.Restriction))
        result.add((node, OWL.onProperty, AADA[prop]))
        result.add((node, kind, target))
        return node

    periods = []
    for name, (title, dates) in CONFIG["periods"].items():
        individual = period_uri(name)
        periods.append(individual)
        result.add((individual, RDF.type, OWL.NamedIndividual))
        result.add((individual, RDF.type, AADA.Period))
        result.add((individual, RDFS.label, Literal(title, lang="en")))
        result.add((individual, RDFS.comment, Literal(dates, lang="en")))
    result.add((AADA.Period, OWL.equivalentClass,
                list_expression(OWL.oneOf, periods, "periods")))
    distinct = BNode("distinct-periods")
    head = BNode("distinct-list")
    Collection(result, head, periods)
    result.add((distinct, RDF.type, OWL.AllDifferent))
    result.add((distinct, OWL.distinctMembers, head))
    result.add((AADA.MetalArtefact, OWL.equivalentClass,
                list_expression(OWL.unionOf, [AADA[name] for name in METALS], "metals")))

    complement = BNode("metal-complement")
    result.add((complement, RDF.type, OWL.Class))
    result.add((complement, OWL.complementOf, AADA.MetalArtefact))
    iron_age = restriction("hasPhase", OWL.hasValue, period_uri("IronAge"), "iron-age")
    photo = restriction("hasPhoto", OWL.minQualifiedCardinality,
                        Literal(1, datatype=XSD.nonNegativeInteger), "min-photo")
    result.add((photo, OWL.onClass, AADA.Photograph))
    site_some = restriction("foundAt", OWL.someValuesFrom, AADA.ArchaeologicalSite, "some-site")
    site_only = restriction("foundAt", OWL.allValuesFrom, AADA.ArchaeologicalSite, "only-sites")
    definitions = {
        "NonMetalArtefact": [AADA.Artefact, complement],
        "IronAgeBronzeArtefact": [AADA.BronzeObject, iron_age],
        "PhotographedArtefact": [AADA.Artefact, photo],
        "FoundAtSiteArtefact": [AADA.Artefact, site_some, site_only],
    }
    for name, members in definitions.items():
        result.add((AADA[name], OWL.equivalentClass,
                    list_expression(OWL.intersectionOf, members, name)))
    return result


def serialize(result, basename):
    basename.parent.mkdir(parents=True, exist_ok=True)
    for suffix, encoding in [(".ttl", "turtle"), (".owl", "xml")]:
        result.serialize(destination=basename.with_suffix(suffix), format=encoding)


def build_ontology():
    result = build_schema()
    serialize(result, ONTOLOGY / "aada_tbox")
    print("Schema triples:", len(result))
