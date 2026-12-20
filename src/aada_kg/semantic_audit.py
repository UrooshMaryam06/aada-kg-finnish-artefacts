"""HermiT probes for distinctness, OWL complements, and open-world cases."""
from pathlib import Path
import re

from rdflib import BNode, Literal, OWL, RDF, XSD

from .common import ROOT, write_csv, write_json
from .ontology import AADA, build_schema, period_uri
from .reasoning import compile_hermit, execute_hermit, statements

OUT = ROOT / "evidence/verification/semantics"


def semantic_audit(jar, ecj):
    OUT.mkdir(parents=True, exist_ok=True)
    classpath = compile_hermit(Path(jar).resolve(), ecj)
    consistent = build_schema()
    unknown = AADA["fixture/unknown"]
    negative = AADA["fixture/explicitly-unpictured"]
    early_bronze = AADA["fixture/bronze-age-bronze"]
    later_bronze = AADA["fixture/iron-age-bronze"]
    for person in (unknown, negative):
        consistent.add((person, RDF.type, AADA.Artefact))
    for person, period in ((early_bronze, "BronzeAge"), (later_bronze, "IronAge")):
        consistent.add((person, RDF.type, AADA.BronzeObject))
        consistent.add((person, AADA.hasPhase, period_uri(period)))
    # This fixture alone explicitly rules out all photo edges for one individual.
    restriction = BNode()
    consistent.add((restriction, RDF.type, OWL.Restriction))
    consistent.add((restriction, OWL.onProperty, AADA.hasPhoto))
    consistent.add((restriction, OWL.maxCardinality, Literal(0, datatype=XSD.nonNegativeInteger)))
    consistent.add((negative, RDF.type, restriction))
    path = OUT / "positive_negative_unknown.owl"
    consistent.serialize(path, format="xml")
    result = execute_hermit(classpath, path, "positive_negative_unknown", OUT, probe=True)
    inferred = {(subject, cls) for kind, cls, subject in statements(result.stdout) if kind == "ClassAssertion"}
    complements = {(subject, cls): truth == "true" for subject, cls, truth in
                   re.findall(r"ComplementCheck\((\S+) (\S+) (true|false)\)", result.stdout)}
    cases = []
    for subject, name, positive, negative_result in [
        (unknown, "PhotographedArtefact", False, False),
        (unknown, "FoundAtSiteArtefact", False, False),
        (negative, "PhotographedArtefact", False, True),
        (early_bronze, "IronAgeBronzeArtefact", False, False),
        (later_bronze, "IronAgeBronzeArtefact", True, False),
    ]:
        cases.append({"subject": str(subject), "class": name, "expected_entails_class": positive,
                      "actual_entails_class": (str(subject), str(AADA[name])) in inferred,
                      "expected_entails_complement": negative_result,
                      "actual_entails_complement": complements.get((str(subject), name))})
    tests_ok = all(row["expected_entails_class"] == row["actual_entails_class"]
                   and row["expected_entails_complement"] == row["actual_entails_complement"] for row in cases)
    write_csv(OUT / "open_world_probes.csv", cases)

    same_period = build_schema()
    same_period.add((period_uri("BronzeAge"), OWL.sameAs, period_uri("IronAge")))
    bad_path = OUT / "period_identity_conflict.owl"
    same_period.serialize(bad_path, format="xml")
    bad = execute_hermit(classpath, bad_path, "period_identity_conflict", OUT)
    checks = {"open_world_fixture_consistent": result.returncode == 0 and "CONSISTENT=true" in result.stdout,
              "open_world_expectations_pass": tests_ok,
              "collapsed_period_fixture_inconsistent": bad.returncode == 0 and "CONSISTENT=false" in bad.stdout}
    write_json(OUT / "semantic_checks.json", checks)
    if not all(checks.values()):
        raise ValueError(f"Semantic probe failed: {checks}")
    print(checks)
