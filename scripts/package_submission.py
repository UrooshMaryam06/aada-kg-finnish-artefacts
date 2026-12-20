"""Package curated submission artifacts without raw inputs or installed tools."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {"__pycache__", ".pytest_cache", ".deps", ".venv", "raw", "extracted"}

def submission_files():
    groups = ("config", "docs", "evidence", "graphdb", "ontology", "queries", "scripts", "src", "tests",
              "data/processed", "data/samples", "data/external",
              "outputs/statistics", "outputs/query_results", "outputs/validation", "outputs/visualizations",
              "outputs/reasoning")
    files = {
        ROOT / relative for relative in ("README.md", "PROJECT_STATUS.md", "KRR_TEAM6_PROJECT.pdf",
                                         "requirements.txt", "pyproject.toml", ".gitignore",
                                         "outputs/rdf/aada_combined.ttl",
                                         "outputs/rdf/aada_external_links.ttl")
    }
    for group in groups:
        for path in (ROOT / group).rglob("*"):
            if not path.is_file() or set(path.relative_to(ROOT).parts) & EXCLUDED:
                continue
            if path.name == "import-ledger.json":
                continue
            if path.suffix.lower() in {".pyc", ".zip", ".jar", ".exe", ".dll", ".msi"}:
                continue
            if path.parent == ROOT / "outputs/reasoning" and path.name in {
                "owlrl_full_closure.ttl", "owlrl_full_inferred.ttl"
            }:
                continue
            files.add(path)
    return sorted(files)


def main():
    target = ROOT / "submission/AADA-Team6.zip"
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = target.with_suffix(".zip.tmp")
    files = submission_files()
    manifest = []
    with ZipFile(staging, "w", compression=ZIP_DEFLATED, compresslevel=5) as archive:
        for path in files:
            name = path.relative_to(ROOT).as_posix()
            manifest.append(f"{sha256(path.read_bytes()).hexdigest()}  {name}")
            archive.write(path, name)
        archive.writestr("SHA256SUMS", "\n".join(manifest) + "\n")
    with ZipFile(staging) as archive:
        corrupted = archive.testzip()
        if corrupted:
            raise ValueError(f"Submission ZIP failed its CRC check at {corrupted}")
        for line in manifest:
            digest, name = line.split("  ", 1)
            if sha256(archive.read(name)).hexdigest() != digest:
                raise ValueError(f"Submission ZIP hash mismatch at {name}")
    staging.replace(target)
    target.with_suffix(".zip.sha256").write_text(f"{sha256(target.read_bytes()).hexdigest()}  {target.name}\n",
                                                  encoding="ascii")
    print(f"{target}: {len(files)} files, {target.stat().st_size:,} bytes, ZIP CRC and content hashes verified")

if __name__ == "__main__":
    main()
