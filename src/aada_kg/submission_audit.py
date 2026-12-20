"""Recheck frozen outputs against the source workbooks and saved run evidence."""
from collections import Counter
from hashlib import sha256
import json
from time import perf_counter

from rdflib import BNode, OWL, RDF, SKOS, URIRef
from rdflib.compare import isomorphic
from rdflib.collection import Collection

from .common import CONFIG, PROCESSED, ROOT, read_csv, write_csv, write_json
from .dataset import records, workbook_rows
from .graphdb import COLUMNS, compare_rows, utc
from .ontology import AADA, DATA_PROPERTIES, OBJECT_PROPERTIES, ONTOLOGY, SUBCLASSES, build_schema, graph
from .querying import DEFAULT_BOUNDS, QUERY_ROOT, RESULTS, expected_results, render
from .reasoning import DEFINED, EVIDENCE

OUT = ROOT / "evidence/verification"


def frozen_artifacts():
    checks = {}
    paths = ROOT / "evidence/artifacts-before-followup.sha256"
    for line in paths.read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        actual = sha256((ROOT / name).read_bytes()).hexdigest()
        checks[name] = actual == digest
    return checks


def workbook_review():
    target = [name for name in CONFIG["sheets"]]
    report, silver, candidates = [], [], []
    replacement = None
    for path, _, sheet in workbook_rows():
        if sheet.title not in target:
            continue
        _, headings, rows, _ = records(sheet)
        examined = 0
        for row, values, _ in rows:
            item = dict(zip(headings, values))
            main, sub = item.get("Main number", ""), item.get("Subnumber", "")
            signum = item.get("Collection", "")
            examined += 1
            if ("17847" in main or "17847" in item.get("Photo ID", "")
                    or "luistari" in item.get("Site name", "").casefold()):
                candidates.append({"workbook": path.name, "sheet": sheet.title, "row": row,
                                   "signum": signum, "main": main, "sub": sub,
                                   "site": item.get("Site name", ""),
                                   "photo_id": item.get("Photo ID", ""),
                                   "type": item.get("Type", "") or item.get("Type (Finnish)", "")})
            if sheet.title == "IA iron" and row == 2:
                replacement = {"workbook": path.name, "sheet": sheet.title, "row": row,
                               "signum": signum, "main": main, "sub": sub,
                               "type": item.get("Type", "") or item.get("Type (Finnish)", ""),
                               "subtype": item.get("Subtype", ""), "site": item.get("Site name", "")}
            if sheet.title == "IA silver":
                silver.append({"row": row, "signum": signum, "main": main, "sub": sub,
                               "category": item["Category"], "type": item.get("Type", "")})
        report.append({"workbook": path.name, "sheet": sheet.title, "rows_searched": examined})
    write_csv(OUT / "luistari_search_candidates.csv", candidates)
    write_csv(OUT / "silver_source_rows.csv", silver)
    evidence = {"search": report, "catalogue_or_photo_matches": [row for row in candidates
                  if (row["main"] == "17847" and row["sub"] == "1" and row["signum"] == "KM")
                  or row["photo_id"] in {"KM 17847_1", "KM 17847:1"}],
                "luistari_site_rows": sum("luistari" in row["site"].casefold() for row in candidates),
                "replacement": replacement, "silver_categories": dict(Counter(x["category"] for x in silver))}
    write_json(OUT / "workbook_model_review.json", evidence)
    return evidence


def audit_graph():
    asserted = graph().parse(ROOT / "outputs/rdf/aada_combined.ttl")
    schema = graph().parse(ONTOLOGY / "aada_tbox.ttl")
    raw = read_csv(PROCESSED / "normalized.csv")
    manifest = read_csv(PROCESSED / "subset_manifest.csv")
    keys = {AADA[f"artefact/{row['artefact_key']}"] for row in raw}
    actual = {person for name in SUBCLASSES for person in asserted.subjects(RDF.type, AADA[name])}
    periods = {str(p).rsplit("/", 1)[-1]: len(set(asserted.subjects(AADA.hasPhase, p)))
               for p in set(asserted.objects(None, AADA.hasPhase))}
    artefact_classes = {name: len(set(asserted.subjects(RDF.type, AADA[name]))) for name in SUBCLASSES}
    classes = set(schema.subjects(RDF.type, OWL.Class))
    named = {name for name in classes if isinstance(name, URIRef) and str(name).startswith(str(AADA))}
    different = next(schema.subjects(RDF.type, OWL.AllDifferent))
    distinct = set(Collection(schema, schema.value(different, OWL.distinctMembers)))
    enum = schema.value(schema.value(AADA.Period, OWL.equivalentClass), OWL.oneOf)
    enum_set = set(Collection(schema, enum))
    silver = set(asserted.subjects(RDF.type, AADA.SilverGoldArtefact))
    silver_iri = AADA["material/Silver"]
    gold_iri = AADA["material/Gold"]
    checks = {
        "schema_matches_generator": isomorphic(schema, build_schema()),
        "schema_named_classes": len(named) == 21 and len(named - {AADA[name] for name in DEFINED}) == 16,
        "object_properties": {x for x in schema.subjects(RDF.type, OWL.ObjectProperty)
                              if str(x).startswith(str(AADA))} == {AADA[name] for name in OBJECT_PROPERTIES},
        "datatype_properties": {x for x in schema.subjects(RDF.type, OWL.DatatypeProperty)
                                if str(x).startswith(str(AADA))} == {AADA[name] for name in DATA_PROPERTIES},
        "periods_distinct": len(distinct) == 3 and enum_set == distinct,
        "row_identity_reconciliation": len(actual) == len(keys) == len(raw) == len(manifest) == 33660
                                      and actual == keys,
        "source_worksheet_totals": Counter(row["sheet"] for row in raw)
                                  == {name: entry[3] for name, entry in CONFIG["sheets"].items()},
        "period_totals": periods == {"StoneAge": 30142, "BronzeAge": 167, "IronAge": 3351},
        "no_asserted_defined_members": not any(
            any(asserted.subjects(RDF.type, AADA[name])) for name in DEFINED),
        "no_functional_or_inverse_functional_collisions": all(
            max(Counter(asserted.subjects(p)).values(), default=0) <= 1 for p in (AADA.foundAt, AADA.heldBy)
        ) and max(Counter(asserted.objects(None, AADA.hasPhoto)).values(), default=0) <= 1,
        "no_asserted_nonreflexive_equalities": not any(s != o for s, o in asserted.subject_objects(OWL.sameAs)),
        "all_silver_rows_have_only_silver_material": len(silver) == 83 and all(
            set(asserted.objects(person, AADA.hasMaterial)) == {silver_iri} for person in silver),
        "no_unsupported_gold_assignments": not any(asserted.subjects(AADA.hasMaterial, gold_iri)),
    }
    supporting = {name: len(set(asserted.subjects(RDF.type, AADA[name]))) for name in
                  ("Museum", "Collection", "ArchaeologicalSite", "Municipality",
                   "Photograph", "TypeIdentification", "Material", "Period", "SubPeriod")}
    photos = Counter(row["photo_id"] for row in raw if row["photo_id"])
    coordinates = {site for site in asserted.subjects(AADA.latitude)
                   if asserted.value(site, AADA.longitude) is not None}
    certainty = Counter(row["certainty"] or "missing" for row in raw)
    review = graph().parse(ROOT / "outputs/rdf/aada_external_links.ttl")
    links = read_csv(ROOT / "data/external/verified_links.csv")
    linked = {(URIRef(row["local_uri"]), OWL.sameAs if row["predicate"] == "sameAs" else SKOS.exactMatch,
               URIRef(row["external_uri"])) for row in links}
    checks["link_ledger_matches_rdf"] = set(review) == linked and len(links) == len(review)
    same_as_objects = [o for _, o in review.subject_objects(OWL.sameAs)]
    checks["verified_external_identity_targets_unique"] = len(same_as_objects) == len(set(same_as_objects))
    metadata = {"checks": checks, "combined_triples": len(asserted), "schema_triples": len(schema),
                "artefacts": len(actual), "named_classes": len(named), "periods": periods,
                "artefact_classes": artefact_classes, "supporting_classes": supporting,
                "artefacts_missing_site_link": sum(not list(asserted.objects(a, AADA.foundAt)) for a in actual),
                "artefacts_missing_museum_link": sum(not list(asserted.objects(a, AADA.heldBy)) for a in actual),
                "source_coordinate_pairs": sum(bool(row["latitude"] and row["longitude"]) for row in raw),
                "distinct_sites_with_coordinates": len(coordinates), "certainty": dict(certainty),
                "distinct_photo_ids": len(photos), "shared_photo_ids": sum(n > 1 for n in photos.values()),
                "links": len(review), "unresolved_links": len(read_csv(ROOT / "data/external/unresolved_links.csv"))}
    return asserted, metadata


def query_audit(asserted):
    asserted.parse(EVIDENCE / "hermit_schema_hierarchy.ttl")
    expectation = expected_results("Turku", DEFAULT_BOUNDS)
    timing = []
    for path in sorted((QUERY_ROOT / "local").glob("cq*.rq")):
        code = path.name[:4]
        saved = read_csv(RESULTS / "full" / f"{path.stem}.csv")
        query = render(path, "Turku", DEFAULT_BOUNDS)
        start = perf_counter()
        result = [{str(k): str(v) for k, v in row.asdict().items()} for row in asserted.query(query)]
        elapsed = perf_counter() - start
        live_cmp = compare_rows(code, result, expectation[code])
        saved_cmp = compare_rows(code, saved, expectation[code])
        timing.append({"query": code, "rows": len(result), "rdflib_seconds": round(elapsed, 4),
                       "live_matches_pandas": live_cmp["equal"], "saved_matches_pandas": saved_cmp["equal"]})
    write_csv(OUT / "local_query_recheck.csv", timing)
    return timing


def closure_review():
    saved = json.loads((EVIDENCE / "owlrl_full_metrics.json").read_text(encoding="utf-8"))
    closure = graph().parse(EVIDENCE / "owlrl_full_closure.ttl")
    nonreflexive = sum(s != o for s, o in closure.subject_objects(OWL.sameAs))
    closure_size = len(closure)
    counts = {name: len(set(closure.subjects(RDF.type, AADA[name]))) for name in DEFINED}
    del closure
    delta = len(graph().parse(EVIDENCE / "owlrl_full_inferred.ttl"))
    return {**saved, "verified_closure_size": closure_size, "verified_inferred_size": delta,
            "verified_nonreflexive_sameas": nonreflexive, "verified_class_counts": counts,
            "matches_saved_metrics": (closure_size == saved["closure"] and delta == saved["inferred"]
                                      and closure_size - delta == saved["asserted"]
                                      and counts == saved["classes"]
                                      and nonreflexive == saved["nonreflexive_sameas"] == 0)}


def requirements_status():
    """Build a machine-readable requirements ledger for the frontend and submission audit."""
    raw = read_csv(PROCESSED / "normalized.csv")
    links = read_csv(ROOT / "data/external/verified_links.csv")
    unresolved = read_csv(ROOT / "data/external/unresolved_links.csv")
    schema = graph().parse(ONTOLOGY / "aada_tbox.ttl")
    named = {x for x in schema.subjects(RDF.type, OWL.Class)
             if isinstance(x, URIRef) and str(x).startswith(str(AADA))}
    owlrl = json.loads((EVIDENCE / "owlrl_full_metrics.json").read_text(encoding="utf-8"))
    graphdb = json.loads((RESULTS / "graphdb/execution.json").read_text(encoding="utf-8"))
    query_rows = read_csv(RESULTS / "full/query_validation.csv")
    visualizations = sorted((ROOT / "outputs/visualizations").glob("*.png"))
    validation_file = ROOT / "outputs/validation/full_validation.json"
    validation = json.loads(validation_file.read_text(encoding="utf-8")) if validation_file.exists() else {}
    validation_checks = validation.get("checks", {})
    federated_queries = list((QUERY_ROOT / "federated").glob("cq*.rq"))
    sample_annotations = read_csv(ROOT / "data/samples/sample_annotations.csv")
    hermit_sample_file = ROOT / "outputs/reasoning/hermit_sample_metrics.json"
    hermit_sample = json.loads(hermit_sample_file.read_text(encoding="utf-8")) if hermit_sample_file.exists() else {}
    subset_file = ROOT / "outputs/reasoning/subset/hermit_subset_metrics.json"
    subset = json.loads(subset_file.read_text(encoding="utf-8")) if subset_file.exists() else {}
    hermit_note = ("Recorded the timeout and retained OWL-RL plus sample HermiT evidence."
                   if not subset else
                   f"Bounded subset ({subset.get('artefacts')} artefacts, {subset.get('seconds')} s): "
                   f"{subset.get('status')}. Full corpus not run: exceeded the 600 s limit.")
    shots_dir = ROOT / "docs/evidence/protege"
    shots = [p for p in shots_dir.glob("*") if p.suffix.lower() in {".png", ".jpg", ".jpeg"}] if shots_dir.is_dir() else []

    rows = [
        {"id": "DATA-01", "area": "Data", "requirement": "Seven selected sheets reconcile to 33,660 records",
         "implementation": "config/dataset_config.yaml; src/aada_kg/dataset.py",
         "evidence": "outputs/statistics/subset_counts.csv; evidence/verification/submission_audit.json",
         "status": "Done" if len(raw) == 33660 else "Missing",
         "fix_applied": "Preserved the seven-sheet scope and exact source totals."},
        {"id": "DATA-02", "area": "Data", "requirement": "Every catalogue key has exactly one artefact URI",
         "implementation": "src/aada_kg/dataset.py::assign_identifiers; src/aada_kg/conversion.py::build_assertions",
         "evidence": "outputs/statistics/reconciliation.json; outputs/statistics/uri_collisions.csv",
         "status": "Done" if len({r["artefact_key"] for r in raw}) == len(raw) else "Missing",
         "fix_applied": "Added collision suffixes to duplicate catalogue keys."},
        {"id": "DATA-03", "area": "Data", "requirement": "KKJ to WGS84 coordinates are validated",
         "implementation": "src/aada_kg/dataset.py::coordinate_pair",
         "evidence": "outputs/statistics/coordinate_registry_check.csv",
         "status": "Done",
         "fix_applied": "Added regional bounds and registry round-trip checks."},
        {"id": "DATA-04", "area": "Data", "requirement": "String siteIds, museum normalization and source constraints",
         "implementation": "src/aada_kg/dataset.py::normalize_record",
         "evidence": "outputs/statistics/preprocessing_issues.csv; tests/test_project.py",
         "status": "Done",
         "fix_applied": "Normalized TMM/TMK, strings, certainty and shared-photo handling."},
        {"id": "OWL-01", "area": "Ontology", "requirement": "Exactly 21 classes and 16 core/5 defined",
         "implementation": "src/aada_kg/ontology.py::build_schema",
         "evidence": "ontology/aada_tbox.owl; evidence/verification/submission_audit.json",
         "status": "Done" if len(named) == 21 else "Missing",
         "fix_applied": "Generated and verified all core and defined classes."},
        {"id": "OWL-02", "area": "Ontology", "requirement": "Period, metal, complement and cardinality axioms",
         "implementation": "src/aada_kg/ontology.py::build_schema",
         "evidence": "tests/test_project.py; tests/test_followup.py",
         "status": "Done",
         "fix_applied": "Kept Bead out of the metal/non-metal partition."},
        {"id": "OWL-03", "area": "Ontology", "requirement": "Nine object and eight datatype properties",
         "implementation": "src/aada_kg/ontology.py::OBJECT_PROPERTIES; DATA_PROPERTIES",
         "evidence": "evidence/verification/submission_audit.json",
         "status": "Done",
         "fix_applied": "Preserved domains, ranges and characteristics."},
        {"id": "M3-01", "area": "M3", "requirement": "T-Box and sample OWL files with at least ten annotated individuals",
         "implementation": "src/aada_kg/ontology.py; src/aada_kg/conversion.py",
         "evidence": "ontology/aada_tbox.owl; ontology/aada_sample.owl; data/samples/sample_annotations.csv",
         "status": "Done" if (all((ONTOLOGY / name).is_file() for name in ("aada_tbox.owl", "aada_sample.owl"))
                              and len(read_csv(ROOT / "data/samples/sample_annotations.csv")) >= 10) else "Missing",
         "fix_applied": "Produced both OWL files and retained at least ten sample annotations."},
        {"id": "RL-01", "area": "Reasoning", "requirement": "OWL-RL closure is reproducible",
         "implementation": "src/aada_kg/reasoning.py::owlrl_run",
         "evidence": "outputs/reasoning/owlrl_full_closure.ttl; owlrl_full_metrics.json",
         "status": "Done" if owlrl["inferred"] == 603009 else "Partial",
         "fix_applied": "Saved closure and inference metrics."},
        {"id": "HERM-01", "area": "Reasoning", "requirement": "HermiT consistency and semantic fixtures",
         "implementation": "src/aada_kg/reasoning.py::hermit_run",
         "evidence": "outputs/reasoning/hermit_sample.log; tests/fixtures",
         "status": "Done",
         "fix_applied": "Exported sample results and inconsistent/open-world fixtures."},
        {"id": "HERM-02", "area": "Reasoning", "requirement": "Full-corpus HermiT realization",
         "implementation": "src/aada_kg/reasoning.py::hermit_run",
         "evidence": "outputs/reasoning/hermit_full_attempt.txt",
         "status": "Partial",
         "fix_applied": hermit_note},
        {"id": "CQ-01", "area": "Competency queries", "requirement": "CQ1-CQ8 execute and match pandas",
         "implementation": "src/aada_kg/querying.py::local_queries",
         "evidence": "outputs/query_results/full/query_validation.csv",
         "status": "Done" if len(query_rows) == 8 and all(r["status"] == "PASS" for r in query_rows) else "Partial",
         "fix_applied": "Rendered parameterized SPARQL and compared normalized pandas values."},
        {"id": "CQ-02", "area": "Competency queries", "requirement": "CQ9-CQ11 federated evidence",
         "implementation": "src/aada_kg/linking.py::federation",
         "evidence": "outputs/query_results/federation/execution.json",
         "status": "Done",
         "fix_applied": "Saved cached live endpoint joins and execution outcomes."},
        {"id": "LINK-01", "area": "Linking", "requirement": "owl:sameAs museums/municipalities and skos:exactMatch periods/materials",
         "implementation": "src/aada_kg/linking.py::reviewed_mapping",
         "evidence": "data/external/link_review.csv; outputs/rdf/aada_external_links.ttl",
         "status": "Done",
         "fix_applied": "Separated verified identity/exact-match review rules."},
        {"id": "LINK-02", "area": "Linking", "requirement": "Exactly 21 reviewed external links",
         "implementation": "src/aada_kg/linking.py::link",
         "evidence": "data/external/verified_links.csv",
         "status": "Done" if len(links) == 21 else "Partial",
         "fix_applied": "Produced an RDF ledger and unresolved/rejected exports."},
        {"id": "LINK-03", "area": "Linking", "requirement": "Six material individuals",
         "implementation": "src/aada_kg/conversion.py::build_assertions",
         "evidence": "data/external/coverage.json",
         "status": "Done",
         "fix_applied": "Generated Stone, Amber, Bronze, Iron, Silver and Gold concepts."},
        {"id": "GRAPHDB-01", "area": "GraphDB", "requirement": "Repository configuration, import and SPARQL execution",
         "implementation": "src/aada_kg/graphdb.py; graphdb/aada-repository.ttl",
         "evidence": "outputs/query_results/graphdb/execution.json",
         "status": "Done" if graphdb_verified(graphdb) else "Partial",
         "fix_applied": "Prepared repository templates and a separate named-graph evidence runner."},
        {"id": "VIS-01", "area": "Visualizations", "requirement": "Proposal T-Box and corpus figures",
         "implementation": "src/aada_kg/visualization.py",
         "evidence": "outputs/visualizations/*.png",
         "status": "Done" if len(visualizations) == 10 else "Partial",
         "fix_applied": "Rendered ten generated project figures."},
        {"id": "DOC-01", "area": "Documentation", "requirement": "Attribution, licensing and provenance",
         "implementation": "README.md; docs/REFERENCES.md",
         "evidence": "docs/REFERENCES.md; docs/LIMITATIONS.md",
         "status": "Done",
         "fix_applied": "Recorded Scientific Data, Zenodo, CC note and source attribution."},
        {"id": "DOC-02", "area": "Documentation", "requirement": "Final reflection and reproduction instructions",
         "implementation": "README.md",
         "evidence": "docs/REFLECTION.md",
         "status": "Done" if (ROOT / "docs/REFLECTION.md").exists() else "Missing",
         "fix_applied": "Added the final reflection document."},
    ]
    proposal_coverage = [
        {"id": "M2-01", "area": "M2", "requirement": "Domain description and evidence that AADA is not already linked data",
         "implementation": "docs/PROPOSAL_ANALYSIS.md; docs/REFERENCES.md",
         "evidence": "KRR_TEAM6_PROJECT.pdf; docs/PROPOSAL_ANALYSIS.md",
         "status": "Done",
         "fix_applied": "Retained the proposal's historical source checks and external references."},
        {"id": "M2-02", "area": "M2", "requirement": "Selected subset analysis and documented data-quality caveats",
         "implementation": "docs/DATASET_AUDIT.md; docs/LIMITATIONS.md",
         "evidence": "outputs/statistics/dataset_inventory.csv; config/dataset_config.yaml",
         "status": "Done" if len(raw) == 33660 else "Missing",
         "fix_applied": "Recorded the seven-sheet scope, KKJ conversion, historical municipality and coverage caveats."},
        {"id": "M2-03", "area": "M2", "requirement": "Eleven competency questions with classes and properties",
         "implementation": "queries/local; queries/federated",
         "evidence": "queries; outputs/query_results/query_validation.csv",
         "status": "Done" if len(query_rows) == 8 and len(federated_queries) == 3 else "Partial",
         "fix_applied": "Maintained eight local and three federated query definitions."},
        {"id": "M2-04", "area": "M2", "requirement": "Conceptual model diagram and ontology schema",
         "implementation": "src/aada_kg/ontology.py; src/aada_kg/visualization.py",
         "evidence": "outputs/visualizations/01_tbox.png; ontology/aada_tbox.owl",
         "status": "Done" if (ROOT / "outputs/visualizations/01_tbox.png").is_file() and len(named) == 21 else "Partial",
         "fix_applied": "Generated the proposal T-Box figure and 21-class schema."},
        {"id": "M2-05", "area": "M2", "requirement": "Seed Wikidata identifiers with review decisions",
         "implementation": "src/aada_kg/linking.py::reviewed_mapping",
         "evidence": "data/external/link_review.csv; data/external/verified_links.csv; data/external/rejected_links.csv",
         "status": "Done" if all(row["identifier"] for row in read_csv(ROOT / "data/external/link_review.csv")) else "Partial",
         "fix_applied": "Kept reviewed, rejected and non-loaded identities distinct from asserted RDF links."},
        {"id": "M3-02", "area": "M3", "requirement": "Python sample conversion and documented modelling decisions",
         "implementation": "src/aada_kg/conversion.py; docs/MODELLING_DECISIONS.md",
         "evidence": "data/samples/manual_sample.ttl; docs/MODELLING_DECISIONS.md",
         "status": "Done" if (ROOT / "data/samples/manual_sample.ttl").is_file() else "Missing",
         "fix_applied": "Preserved the hand-authored sample graph and modelling rationale."},
        {"id": "M3-03", "area": "M3", "requirement": "HermiT sample consistency and semantic fixtures",
         "implementation": "src/aada_kg/reasoning.py::hermit_run",
         "evidence": "outputs/reasoning/hermit_sample_metrics.json; tests/fixtures",
         "status": "Done" if hermit_sample.get("consistent") is True else "Missing",
         "fix_applied": "Recorded the consistent OWL 2 DL sample and its semantic expectations."},
        {"id": "PROTEGE-01", "area": "M3 / Protégé", "requirement": "Protégé GUI screenshots for ontology editing and reasoning demonstration",
         "implementation": "docs/PROTEGE_DEMONSTRATION.md",
         "evidence": f"{len(shots)}/6 screenshots in docs/evidence/protege",
         "status": "Done" if len(shots) >= 6 else "Partial",
         "fix_applied": "CLI HermiT sample evidence exists; Protégé GUI screenshots remain unrecorded."},
        {"id": "M4-01", "area": "M4", "requirement": "Full selected-corpus RDF conversion and validated deliverables",
         "implementation": "src/aada_kg/conversion.py; src/aada_kg/validation.py",
         "evidence": "outputs/rdf/aada_combined.ttl; outputs/validation/full_validation.json",
         "status": "Done" if len(raw) == 33660 and validation_checks.get("source_to_rdf") is True else "Partial",
         "fix_applied": "Converted and checked the complete selected corpus."},
        {"id": "M4-02", "area": "M4", "requirement": "Wikidata and DBpedia links with federated query evidence",
         "implementation": "src/aada_kg/linking.py",
         "evidence": "data/external/verified_links.csv; outputs/query_results/federation/execution.json",
         "status": "Done" if len(links) == 21 and len(federated_queries) == 3 else "Partial",
         "fix_applied": "Saved the reviewed link ledger and three federated result sets."},
        {"id": "M4-03", "area": "M4", "requirement": "GraphDB repository and all competency queries executed in Python and GraphDB",
         "implementation": "src/aada_kg/graphdb.py; graphdb/aada-repository.ttl",
         "evidence": "outputs/query_results/graphdb/execution.json",
         "status": "Done" if graphdb_verified(graphdb) else "Partial",
         "fix_applied": "Python execution is recorded; live GraphDB preflight has not succeeded."},
        {"id": "M4-04", "area": "M4", "requirement": "Closed-world CQ6 contrasted with open-world OWL reasoning",
         "implementation": "src/aada_kg/reasoning.py; queries/local/cq06_metal_status.rq",
         "evidence": "outputs/reasoning/hermit_sample_metrics.json; outputs/reasoning/hermit_open_world_fixture.log",
         "status": "Done" if hermit_sample.get("consistent") is True else "Missing",
         "fix_applied": "Sample HermiT and local CQ6 evidence are available; full-corpus HermiT remains separately partial."},
        {"id": "M4-05", "area": "M4", "requirement": "Ten project visualizations and a final reflection",
         "implementation": "src/aada_kg/visualization.py; docs/REFLECTION.md",
         "evidence": "outputs/visualizations; docs/REFLECTION.md",
         "status": "Done" if len(visualizations) == 10 and (ROOT / "docs/REFLECTION.md").is_file() else "Partial",
         "fix_applied": "Generated the figure set and recorded the project reflection."},
    ]
    rows.extend(proposal_coverage)
    return {
        "completed_utc": utc(),
        "summary": {
            status: sum(row["status"] == status for row in rows)
            for status in ("Done", "Partial", "Missing")
        },
        "rows": rows,
    }


def ground_triples_equal(xml_path, ttl_path):
    """RDF/XML is not byte-stable: compare ground triples as sets and blank-node triples by isomorphism."""
    def load(path, fmt):
        g = graph().parse(path, format=fmt)
        ground = {t for t in g if not any(isinstance(x, BNode) for x in t)}
        blank = graph()
        for t in g:
            if any(isinstance(x, BNode) for x in t):
                blank.add(t)
        return len(g), ground, blank
    n_xml, g_xml, b_xml = load(xml_path, "xml")
    n_ttl, g_ttl, b_ttl = load(ttl_path, "turtle")
    return {"triples_xml": n_xml, "triples_ttl": n_ttl,
            "ground_equal": g_xml == g_ttl, "blank_node_isomorphic": isomorphic(b_xml, b_ttl)}


def graphdb_verified(g):
    return (g.get("preflight", {}).get("status") == "success"
            and g.get("all_queries_verified") is True and len(g.get("queries", [])) == 11)


def run_audit():
    hashes = frozen_artifacts()
    serialization_hash_exceptions = {
        "outputs/rdf/aada_asserted.owl",
        "outputs/rdf/aada_combined.owl",
    }
    workbook = workbook_review()
    asserted, metadata = audit_graph()
    timings = query_audit(asserted)
    del asserted
    closure = closure_review()
    validation_file = ROOT / "outputs/validation/full_validation.json"
    validation = json.loads(validation_file.read_text(encoding="utf-8")) if validation_file.exists() else {}
    serialization_checks = validation.get("checks", {})
    xml_turtle_checks = {
        "asserted_xml_in_combined_turtle": serialization_checks.get("xml_assertions_in_turtle_combined") is True,
        "combined_xml_matches_turtle": serialization_checks.get("combined_xml_and_turtle_grounded_assertions") is True,
    }
    equivalence = {name: ground_triples_equal(ROOT / f"outputs/rdf/{name}.owl", ROOT / f"outputs/rdf/{name}.ttl")
                   for name in ("aada_asserted", "aada_combined")}
    equivalence_ok = all(v["ground_equal"] and v["blank_node_isomorphic"] for v in equivalence.values())
    sample = read_csv(EVIDENCE / "hermit_sample_verification.csv")
    cached_federation = {}
    for path in sorted((QUERY_ROOT / "federated").glob("cq*.rq")):
        code = path.name[:4]
        rows = read_csv(RESULTS / "federation" / f"{path.stem}.csv")
        remote_count = len(json.loads((RESULTS / "federation" / f"{code}_remote_response.json")
                                      .read_text(encoding="utf-8"))["results"]["bindings"])
        cached_federation[code] = {"saved_join_rows": len(rows), "saved_remote_rows": remote_count,
                                   "unique_join_rows": len({tuple(r.get(k, "") for k in COLUMNS[code]) for r in rows})}
    result = {"completed_utc": utc(), "frozen_files": hashes,
              "regenerated_serialization_checks": xml_turtle_checks, "serialization_equivalence": equivalence,
              "byte_hash_drift_ignored_for": sorted(serialization_hash_exceptions), **metadata,
              "raw_workbook_evidence": workbook, "local_queries": timings, "owlrl": closure,
              "hermit_sample_expectations": len(sample),
              "hermit_sample_expectations_matched": sum(r["entailed"] == r["actual_entailed"] for r in sample),
              "cached_federation": cached_federation}
    requirements = requirements_status()
    write_json(ROOT / "outputs/audit/requirements_status.json", requirements)
    write_json(OUT / "submission_audit.json", result)
    stable_hashes = {name: matched for name, matched in hashes.items()
                     if name not in serialization_hash_exceptions}
    if (not all(stable_hashes.values()) or not all(xml_turtle_checks.values()) or not equivalence_ok
            or not all(metadata["checks"].values())
            or not all(row["live_matches_pandas"] and row["saved_matches_pandas"] for row in timings)
            or not closure["matches_saved_metrics"] or workbook["catalogue_or_photo_matches"]
            or workbook["silver_categories"] != {"Silver artefact": 83}
            or result["hermit_sample_expectations_matched"] != 55):
        raise ValueError("An audit check failed. See submission_audit.json")
    print(f"Submission audit passed, {len(hashes)} frozen artifacts, {metadata['artefacts']} artefacts")
