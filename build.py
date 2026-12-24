"""Build the discovery database and evidence assets from the research repository."""
import csv
import gzip
import hashlib
import json
import re
import shutil
import sqlite3
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "public" / "evidence"
OUT.mkdir(parents=True, exist_ok=True)
BUILD = ROOT / "build"
BUILD.mkdir(exist_ok=True)

def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def emit(name, value):
    (OUT / (name + ".json")).write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")

def read(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")

def counts(rows, key):
    from collections import Counter
    return dict(Counter(r[key] for r in rows if r[key]).most_common())

def build():
    source = ROOT / "data/processed/normalized.csv"
    rows = records(source)
    audit = json.loads(read("outputs/statistics/reconciliation.json"))
    if len(rows) != audit["selected_rows"] or len({r["artefact_key"] for r in rows}) != audit["unique_artefact_keys"]:
        raise ValueError("Catalogue does not match its reconciliation evidence")
    db = sqlite3.connect(BUILD / "catalogue.sqlite")
    fields = list(rows[0])
    db.execute("DROP TABLE IF EXISTS catalogue")
    db.execute("CREATE TABLE catalogue (" + ",".join(f'"{f}" TEXT' for f in fields) + ",search_text TEXT,metal TEXT,PRIMARY KEY(artefact_key))")
    for r in rows:
        identifier = f"{r['museum']} {r['main']}:{r['sub']}"
        search = " ".join([identifier,identifier.replace(':','_'),r["artefact_key"],r["type"],r["subtype"],r["museum"],r["municipality"],r["site_name"],r["site_id"]]).casefold()
        metal = "Metal" if r["class"] in {"BronzeObject","IronArtefact","SilverGoldArtefact"} else "Non-metal" if r["class"] in {"Amber","StoneTool"} else "Unclassified"
        values = [r[f] for f in fields] + [search,metal]
        db.execute("INSERT INTO catalogue VALUES (" + ",".join("?" for _ in values) + ")", values)
    for field in ["period","class","museum","municipality","site_id","certainty"]:
        db.execute(f"CREATE INDEX idx_{field} ON catalogue({field})")
    archive_path=ROOT/"submission/AADA-Team6.zip"
    checksum=read("submission/AADA-Team6.zip.sha256").split()[0]
    if hashlib.sha256(archive_path.read_bytes()).hexdigest()!=checksum:
        raise ValueError("Research archive checksum mismatch")
    with zipfile.ZipFile(archive_path) as archive:
        graph=archive.read("outputs/rdf/aada_combined.ttl").decode("utf-8").replace("\r\n","\n")
        figdir=ROOT/"public/figures"
        figdir.mkdir(exist_ok=True)
        figures=[]
        for member in archive.namelist():
            if member.startswith("outputs/visualizations/") and member.endswith(".png"):
                name=Path(member).name
                (figdir/name).write_bytes(archive.read(member))
                figures.append(name)
        emit("figures",sorted(figures))
    (OUT/"catalogue.ttl.gz").write_bytes(gzip.compress(graph.encode("utf-8"),mtime=0))
    blocks=graph.split("\n\n")
    emit("prefixes",blocks[0])
    db.execute("DROP TABLE IF EXISTS descriptions")
    db.execute("CREATE TABLE descriptions (artefact_key TEXT PRIMARY KEY, turtle TEXT NOT NULL)")
    for block in blocks:
        subject=re.match(r"<https://w3id.org/aada-kg/artefact/([^>]+)> ",block)
        if subject:
            db.execute("INSERT INTO descriptions VALUES (?,?)",(subject[1],block.strip()))
    described=db.execute("SELECT count(*) FROM catalogue JOIN descriptions USING(artefact_key)").fetchone()[0]
    if described!=len(rows):
        raise ValueError(f"Only {described} catalogue rows matched published RDF subjects")
    db.execute("DROP TABLE IF EXISTS site_locations")
    db.execute("""CREATE TABLE site_locations AS
        SELECT site_id, min(latitude) AS latitude, min(longitude) AS longitude
        FROM catalogue WHERE site_id<>'' AND latitude<>'' AND longitude<>''
        GROUP BY site_id HAVING min(latitude)=max(latitude) AND min(longitude)=max(longitude)""")
    db.execute("CREATE UNIQUE INDEX site_location_key ON site_locations(site_id)")
    db.commit()
    with (BUILD / "catalogue.sql").open("w",encoding="utf-8") as out:
        for statement in db.iterdump():
            if statement not in {"BEGIN TRANSACTION;", "COMMIT;"}:
                out.write(statement+"\n")
    db.close()
    emit("stats", {"total":len(rows),"sites":len(counts(rows,"site_id")),**{k:counts(rows,k) for k in ["period","class","municipality","museum","material","sheet"]}})
    for name,file in {"reasoning":"outputs/reasoning/owlrl_full_metrics.json","hermit":"outputs/reasoning/hermit_sample_metrics.json","audit":"outputs/audit/requirements_status.json","coverage":"data/external/coverage.json","graphdb":"outputs/query_results/graphdb/execution.json"}.items():
        emit(name,json.loads(read(file)))
    for name in ["verified_links","link_review","unresolved_links","rejected_links"]:
        emit(name,records(ROOT / f"data/external/{name}.csv"))
    emit("provenance",records(ROOT/"outputs/statistics/dataset_inventory.csv"))
    for name in ["DATASET_AUDIT","DATA_DICTIONARY","MODELLING_DECISIONS","LIMITATIONS","REFERENCES"]:
        shutil.copyfile(ROOT/f"docs/{name}.md",OUT/f"{name}.txt")
    for path in (ROOT/"ontology").glob("aada_*.*"):
        shutil.copyfile(path,OUT/path.name)
    ttl=read("ontology/aada_tbox.ttl")
    nodes=[]
    for m in re.finditer(r"^aada:(\w+) a ([^;]+);(.*?)(?=\n\n|\Z)",ttl,re.M|re.S):
        name,types,body=m.groups()
        kind=next((k for k in ("Class","ObjectProperty","DatatypeProperty") if "owl:"+k in types),"")
        if not kind:
            continue
        def term(pattern):
            hit=re.search(pattern,body)
            return hit.group(1) if hit else ""
        nodes.append(dict(name=name,kind=kind,description=term(r'rdfs:comment "([^"]+)"'),parent=term(r'rdfs:subClassOf aada:(\w+)'),domain=term(r'rdfs:domain aada:(\w+)'),range=term(r'rdfs:range ([\w:]+)'),axiom=m.group(0)))
    emit("ontology",nodes)
    snapshots=ROOT/"outputs/query_results/federation"
    for path in sorted(snapshots.glob("*.csv")):
        emit(path.stem[:4],records(path))
    emit("federation",json.loads((snapshots/"execution.json").read_text(encoding="utf-8-sig")))
    for path in (ROOT/"queries").glob("*/*.rq"):
        if path.name.startswith("cq"):
            shutil.copyfile(path,OUT/(path.name[:4]+".rq"))

if __name__ == "__main__":
    build()
