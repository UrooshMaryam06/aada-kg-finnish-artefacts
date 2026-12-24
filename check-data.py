"""Compare live API bindings with every archived row in the eight local queries."""
import csv
import io
import json
import os
import urllib.request
import zipfile
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = os.environ.get("AADA_URL","http://127.0.0.1:8792")

def get(path):
    with urllib.request.urlopen(BASE + path, timeout=30) as response:
        return json.load(response)

def normalized(row):
    return tuple(sorted((key, Decimal(value) if key in {"latitude","longitude"} else str(value)) for key,value in row.items()))

with zipfile.ZipFile(ROOT/"submission/AADA-Team6.zip") as archive:
    for number in range(1,9):
        prefix=f"outputs/query_results/full/cq{number:02d}_"
        path=next(p for p in archive.namelist() if p.startswith(prefix) and p.endswith(".csv"))
        original=csv.DictReader(io.TextIOWrapper(archive.open(path),encoding="utf-8-sig"))
        expected={normalized(row) for row in original}
        page=1
        actual=set()
        while True:
            result=get(f"/api/query/cq{number}?page={page}")
            actual.update(normalized(row) for row in result["rows"])
            if page * result["limit"] >= result["total"]:
                break
            page+=1
        assert expected==actual, (number,len(expected-actual),len(actual-expected))
        print(f"CQ{number}: {len(actual):,} result bindings match archived RDF output",flush=True)
assert get("/api/artefacts?period=BronzeAge")["total"]==167
assert get("/api/artefacts?q=KM%202003%3A2")["total"]>0
assert get("/api/artefacts?q=unrecorded-string-000-no-match")["total"]==0
assert get("/api/artefact?key=KM_2003_2")["row"]["type"]=="Stone arrowhead"
assert [len(get(f"/evidence/cq{n:02d}.json")) for n in (9,10,11)]==[27,2,6]
print("Search, empty results, details and all three federation snapshots passed.")
