from pathlib import Path
from os import pathsep
import re
from shutil import which
import subprocess
from time import perf_counter

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Literal, OWL, RDF, RDFS, URIRef

from .common import ROOT, read_csv, write_csv, write_json
from .ontology import AADA, DATA_PROPERTIES, ONTOLOGY, SUBCLASSES, build_schema, graph

EVIDENCE = ROOT / "outputs/reasoning"
DEFINED = ["MetalArtefact", "NonMetalArtefact", "IronAgeBronzeArtefact",
           "PhotographedArtefact", "FoundAtSiteArtefact"]


def owlrl_run(full=False):
    from .conversion import RDF_OUTPUT
    label = "full" if full else "sample"
    path = RDF_OUTPUT / "aada_combined.ttl" if full else ONTOLOGY / "aada_sample.ttl"
    asserted = graph().parse(path)
    expanded = graph()
    expanded += asserted
    start = perf_counter()
    DeductiveClosure(OWLRL_Semantics).expand(expanded)
    elapsed = perf_counter() - start
    inferred = expanded - asserted
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    expanded.serialize(EVIDENCE / f"owlrl_{label}_closure.ttl", format="turtle")
    inferred.serialize(EVIDENCE / f"owlrl_{label}_inferred.ttl", format="turtle")
    nontrivial = sorted({(str(s), str(o)) for s, o in expanded.subject_objects(OWL.sameAs) if s != o})
    write_csv(EVIDENCE / f"owlrl_{label}_nonreflexive_sameas.csv",
              [{"subject": s, "object": o} for s, o in nontrivial], ["subject", "object"])
    examples = []
    for kind, predicate, classes in (
        ("subclass", RDF.type, [AADA.Artefact]),
        ("subproperty", None, [p for _, _, p in DATA_PROPERTIES.values() if p]),
        ("defined class", RDF.type, [AADA[c] for c in DEFINED])
    ):
        for term in classes:
            matches = sorted(inferred.triples((None, predicate or term, term if predicate else None)))
            if matches:
                s, p, o = matches[0]
                examples.append({"inference": kind, "subject": str(s), "predicate": str(p), "object": str(o)})
    write_csv(EVIDENCE / f"owlrl_{label}_examples.csv", examples)
    metrics = {
        "asserted": len(asserted), "closure": len(expanded), "inferred": len(inferred),
        "seconds": elapsed, "nonreflexive_sameas": len(nontrivial),
        "classes": {cls: len(set(expanded.subjects(RDF.type, AADA[cls]))) for cls in DEFINED},
    }
    write_json(EVIDENCE / f"owlrl_{label}_metrics.json", metrics)
    compare_owlrl_cq1(expanded, label)
    print(metrics)
    if any("/artefact/" in s and "/artefact/" in o for s, o in nontrivial):
        raise ValueError("OWL RL merged distinct artefact IRIs")


def compare_owlrl_cq1(closure, label):
    from .ontology import period_uri
    direct = set(closure.subjects(RDF.type, AADA.BronzeObject)).intersection(
        closure.subjects(AADA.hasPhase, period_uri("IronAge")))
    inferred = set(closure.subjects(RDF.type, AADA.IronAgeBronzeArtefact))
    write_json(EVIDENCE / f"owlrl_{label}_cq01_comparison.json",
               {"direct": len(direct), "inferred": len(inferred), "equal": direct == inferred})


def compile_hermit(jar, ecj):
    classes = ROOT / ".deps/hermit-classes"
    classes.mkdir(parents=True, exist_ok=True)
    if ecj:
        compiler = ["java", "-jar", str(Path(ecj).resolve()), "-1.8", "-proc:none"]
    elif which("javac"):
        compiler = ["javac", "-source", "8", "-target", "8"]
    else:
        raise RuntimeError("HermiT evidence exporter requires javac or --ecj-jar")
    subprocess.run(compiler + ["-cp", str(jar), "-d", str(classes),
                               str(ROOT / "scripts/HermitEvidence.java")], check=True)
    return pathsep.join((str(classes), str(jar)))


def execute_hermit(classpath, ontology, name, directory=EVIDENCE, probe=False, timeout=600):
    command = ["java", "-Xmx3g", "-cp", classpath, "HermitEvidence", str(ontology.resolve())]
    if probe:
        command.append("--probe")
    directory.mkdir(parents=True, exist_ok=True)
    log = directory / f"hermit_{name}.log"
    with log.open("w", encoding="utf-8") as stream:
        stream.write(f"Arguments: {command}\n")
        stream.flush()
        try:
            process = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, timeout=timeout)
        except subprocess.TimeoutExpired as error:
            stream.write(f"\nTimed out after {error.timeout} seconds\n")
            raise
        stream.write(f"\nExit code: {process.returncode}\n")
    return subprocess.CompletedProcess(command, process.returncode,
                                       log.read_text(encoding="utf-8", errors="replace"), "")


def statements(output):
    return re.findall(r"(ClassAssertion|SubClassOf)\(\s*<([^>]+)>\s+<([^>]+)>\s*\)", output)


def hermit_schema(jar, ecj=None):
    classpath = compile_hermit(Path(jar).resolve(), ecj)
    process = execute_hermit(classpath, ONTOLOGY / "aada_tbox.owl", "schema")
    if (process.returncode or "CONSISTENT=true" not in process.stdout
            or "OWL2DL=true" not in process.stdout or "UNSATISFIABLE=" in process.stdout):
        raise ValueError("HermiT schema verification failed")
    taxonomy = graph()
    for kind, child, parent in statements(process.stdout):
        if kind == "SubClassOf":
            taxonomy.add((URIRef(child), RDFS.subClassOf, URIRef(parent)))
    if len(taxonomy) == 0:
        raise ValueError("HermiT did not export any subclass relationships")
    taxonomy.serialize(EVIDENCE / "hermit_schema_hierarchy.ttl", format="turtle")
    print("HermiT schema subclass relationships:", len(taxonomy))


def hermit_run(jar, full=False, ecj=None):
    from .conversion import RDF_OUTPUT
    path = RDF_OUTPUT / "aada_combined.owl" if full else ONTOLOGY / "aada_sample.owl"
    name = "full" if full else "sample"
    classpath = compile_hermit(Path(jar).resolve(), ecj)
    process = execute_hermit(classpath, path, name)
    if (process.returncode or "CONSISTENT=true" not in process.stdout
            or "OWL2DL=true" not in process.stdout or "UNSATISFIABLE=" in process.stdout
            or "SameIndividual(" in process.stdout):
        raise RuntimeError(f"HermiT failed. See hermit_{name}.log")
    evidence = statements(process.stdout)
    if not evidence:
        raise RuntimeError("No recognized HermiT statements; inspect reasoner output")
    memberships = {(subject, cls) for kind, cls, subject in evidence if kind == "ClassAssertion"}
    projection = graph()
    for subject, cls in memberships:
        if cls in {str(AADA[c]) for c in DEFINED + ["Artefact", *SUBCLASSES]}:
            projection.add((URIRef(subject), RDF.type, URIRef(cls)))
    projection.serialize(EVIDENCE / f"hermit_{name}_memberships.ttl", format="turtle")
    if not full:
        expected = read_csv(EVIDENCE / "expected_inferences.csv")
        verified = [{**item, "actual_entailed": str((item["artefact"], str(AADA[item["class"]]))
                     in memberships).lower()} for item in expected]
        write_csv(EVIDENCE / "hermit_sample_verification.csv", verified)
        if not all(row["entailed"] == row["actual_entailed"] for row in verified):
            raise ValueError("Sample HermiT entailments differ from reviewed expectations")
        build_fixtures()
        fixtures = ROOT / "tests/fixtures"
        conflict = execute_hermit(classpath, fixtures / "inconsistent.owl", "inconsistent_fixture")
        positive = execute_hermit(classpath, fixtures / "positive_and_open_world.owl", "open_world_fixture")
        positive_types = {(cls, subject) for kind, cls, subject in statements(positive.stdout)
                          if kind == "ClassAssertion"}
        if (conflict.returncode or "CONSISTENT=false" not in conflict.stdout
                or positive.returncode or "CONSISTENT=true" not in positive.stdout
                or (str(AADA.FoundAtSiteArtefact), str(AADA["fixture/artefact"])) not in positive_types
                or (str(AADA.FoundAtSiteArtefact), str(AADA["fixture/without-site"])) in positive_types
                or (str(AADA.PhotographedArtefact), str(AADA["fixture/without-site"])) in positive_types):
            raise ValueError("HermiT fixture outcomes differ from expected results")
    sub = [(child, parent) for kind, child, parent in evidence if kind == "SubClassOf"]
    write_csv(EVIDENCE / f"hermit_{name}_hierarchy.csv",
              [{"subclass": child, "superclass": parent} for child, parent in sub],
              ["subclass", "superclass"])
    write_json(EVIDENCE / f"hermit_{name}_metrics.json", {
        "owl2_dl": True, "consistent": True, "unsatisfiable_named_classes": 0,
        "named_artefact_equalities": 0, "class_assertions_exported": len(memberships),
        "class_counts": {cls: len(set(projection.subjects(RDF.type, AADA[cls]))) for cls in DEFINED},
    })
    print("HermiT class assertions:", len(memberships), "evaluated ontology:", name)


def build_fixtures():
    root = ROOT / "tests/fixtures"
    fixtures = build_schema()
    fixtures.add((AADA["fixture/conflict"], RDF.type, AADA.StoneTool))
    fixtures.add((AADA["fixture/conflict"], RDF.type, AADA.BronzeObject))
    root.mkdir(parents=True, exist_ok=True)
    fixtures.serialize(root / "inconsistent.owl", format="xml")
    fixtures = build_schema()
    actor = AADA["fixture/artefact"]
    site = AADA["fixture/site"]
    fixtures.add((actor, AADA.foundAt, site))
    fixtures.add((site, AADA.latitude, Literal("60.0", datatype=DATA_PROPERTIES["latitude"][1])))
    fixtures.add((AADA["fixture/without-site"], RDF.type, AADA.Artefact))
    fixtures.serialize(root / "positive_and_open_world.owl", format="xml")


def build_subset(per_class=200, seed=7):
    import random
    from .conversion import RDF_OUTPUT
    full = graph().parse(RDF_OUTPUT / "aada_combined.ttl")
    rng, chosen = random.Random(seed), set()
    for name in SUBCLASSES:
        members = sorted(full.subjects(RDF.type, AADA[name]))
        priority = [a for a in members if (a, AADA.hasPhoto, None) in full
                    or (name == "BronzeObject" and (a, AADA.hasPhase, AADA["period/IronAge"]) in full)]
        taken = set(priority)
        rest = [a for a in members if a not in taken]
        rng.shuffle(priority)
        rng.shuffle(rest)
        chosen.update((priority[: per_class // 2] + rest)[:per_class])
    subset = graph().parse(ONTOLOGY / "aada_tbox.ttl")
    frontier = set(chosen)
    for _ in range(3):
        nxt = set()
        for node in frontier:
            for p, o in full.predicate_objects(node):
                subset.add((node, p, o))
                if isinstance(o, URIRef) and "/artefact/" not in str(o):
                    nxt.add(o)
        frontier = nxt
    return subset, chosen


def hermit_subset(jar, ecj=None, per_class=200, timeout=1800):
    from time import perf_counter
    folder = EVIDENCE / "subset"
    folder.mkdir(parents=True, exist_ok=True)
    subset, chosen = build_subset(per_class)
    path = folder / "aada_subset.owl"
    subset.serialize(path, format="xml")
    meta = {"per_class": per_class, "artefacts": len(chosen), "triples": len(subset),
            "timeout_seconds": timeout, "java_heap": "-Xmx3g"}
    classpath = compile_hermit(Path(jar).resolve(), ecj)
    start = perf_counter()
    try:
        process = execute_hermit(classpath, path, "subset", folder, timeout=timeout)
    except subprocess.TimeoutExpired:
        write_json(folder / "hermit_subset_metrics.json", {**meta, "status": "timeout"})
        raise SystemExit("HermiT subset timed out; lower --per-class")
    meta["seconds"] = round(perf_counter() - start, 1)
    if (process.returncode or "CONSISTENT=true" not in process.stdout or "OWL2DL=true" not in process.stdout
            or "UNSATISFIABLE=" in process.stdout or "SameIndividual(" in process.stdout):
        write_json(folder / "hermit_subset_metrics.json", {**meta, "status": "reasoner failure"})
        raise RuntimeError("HermiT subset run failed; see hermit_subset.log")
    got = {(s, c) for kind, c, s in statements(process.stdout) if kind == "ClassAssertion"}
    has = lambda a, cls: (str(a), str(AADA[cls])) in got
    failures = []
    for a in chosen:
        t = {c for c in SUBCLASSES if (a, RDF.type, AADA[c]) in subset}
        expect = {
            "NonMetalArtefact": bool(t & {"StoneTool", "Amber"}),
            "MetalArtefact": bool(t & {"BronzeObject", "IronArtefact", "SilverGoldArtefact"}),
            "PhotographedArtefact": (a, AADA.hasPhoto, None) in subset,
            "IronAgeBronzeArtefact": "BronzeObject" in t and (a, AADA.hasPhase, AADA["period/IronAge"]) in subset,
        }
        failures += [(str(a), c) for c, want in expect.items() if has(a, c) != want]
    beads = [a for a in chosen if (a, RDF.type, AADA.Bead) in subset]
    meta.update({"status": "pass" if not failures else "fail", "failures": failures[:50],
                 "beads_checked": len(beads),
                 "class_counts": {c: sum(has(a, c) for a in chosen) for c in DEFINED}})
    write_json(folder / "hermit_subset_metrics.json", meta)
    print("HermiT subset:", meta["status"], meta["artefacts"], "artefacts,", meta["seconds"], "s")
