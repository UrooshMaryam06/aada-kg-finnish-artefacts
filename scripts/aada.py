"""Reproduce the AADA knowledge graph and accompanying evidence."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def main():
    from aada_kg.acquisition import download
    from aada_kg.conversion import build_sample, convert
    from aada_kg.dataset import audit, preprocess
    from aada_kg.linking import batch_candidates, federation, link
    from aada_kg.ontology import build_ontology
    from aada_kg.querying import DEFAULT_BOUNDS, local_queries
    from aada_kg.graphdb import evidence_run
    from aada_kg.submission_audit import run_audit
    from aada_kg.external_audit import external_audit
    from aada_kg.semantic_audit import semantic_audit
    from aada_kg.reasoning import hermit_run, hermit_schema, owlrl_run
    from aada_kg.validation import validate

    def run_tests():
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q"],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        )
        log = ROOT / "outputs/validation/pytest.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(result.stdout, encoding="utf-8")
        print(result.stdout, end="")
        if result.returncode:
            raise subprocess.CalledProcessError(result.returncode, result.args)

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="stage", required=True)
    for name, action in {
        "download": download, "audit": audit, "preprocess": preprocess,
        "build-ontology": build_ontology, "build-sample": build_sample, "convert": convert,
        "validate": validate, "link": link, "link-candidates": batch_candidates,
        "audit-submission": run_audit,
        "audit-external": external_audit,
        "test": run_tests,
    }.items():
        commands.add_parser(name).set_defaults(action=lambda _, run=action: run())

    federate = commands.add_parser("federate")
    federate.add_argument("--question", choices=("cq09", "cq10", "cq11"))
    federate.set_defaults(action=lambda args: federation(args.question))

    reason = commands.add_parser("reason")
    scale = reason.add_mutually_exclusive_group()
    scale.add_argument("--full", action="store_true")
    scale.add_argument("--schema", action="store_true")
    reason.add_argument("--hermit-jar", type=Path)
    reason.add_argument("--ecj-jar", type=Path)
    reason.add_argument("--hermit-subset", action="store_true")
    reason.add_argument("--per-class", type=int, default=200)
    def reason_action(args):
        if args.hermit_subset:
            if not args.hermit_jar:
                parser.error("--hermit-subset requires --hermit-jar")
            from aada_kg.reasoning import hermit_subset
            return hermit_subset(args.hermit_jar, args.ecj_jar, args.per_class)
        if args.schema:
            if not args.hermit_jar:
                parser.error("--schema requires --hermit-jar")
            hermit_schema(args.hermit_jar, args.ecj_jar)
        elif args.hermit_jar:
            hermit_run(args.hermit_jar, args.full, args.ecj_jar)
        else:
            owlrl_run(args.full)
    reason.set_defaults(action=reason_action)
    semantic = commands.add_parser("audit-semantics")
    semantic.add_argument("--hermit-jar", type=Path, required=True)
    semantic.add_argument("--ecj-jar", type=Path)
    semantic.set_defaults(action=lambda args: semantic_audit(args.hermit_jar, args.ecj_jar))

    query = commands.add_parser("query")
    query.add_argument("--sample", action="store_true")
    query.add_argument("--graphdb", action="store_true")
    query.add_argument("--initialize-graphdb", action="store_true",
                       help="Create the dedicated repository and import the verified graphs")
    query.add_argument("--graphdb-config", type=Path,
                       help="Override the default GraphDB 11 repository template")
    query.add_argument("--endpoint")
    query.add_argument("--municipality", default="Turku")
    query.add_argument("--bounds", nargs=4, default=DEFAULT_BOUNDS,
                       metavar=("MIN_LAT", "MAX_LAT", "MIN_LON", "MAX_LON"))
    def query_action(args):
        if args.graphdb or args.initialize_graphdb:
            succeeded = evidence_run(args.endpoint, args.municipality, args.bounds, args.initialize_graphdb,
                                     args.graphdb_config)
            if not succeeded:
                raise SystemExit(1)
        else:
            local_queries(args.sample, args.municipality, args.bounds)
    query.set_defaults(action=query_action)

    visualize = commands.add_parser("visualize")
    visualize.add_argument("--curated-only", action="store_true")
    def draw(args):
        from aada_kg.visualization import visualize
        visualize(args.curated_only)
    visualize.set_defaults(action=draw)
    args = parser.parse_args()
    args.action(args)


if __name__ == "__main__":
    main()
