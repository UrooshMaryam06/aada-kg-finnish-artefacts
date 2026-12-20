from datetime import datetime, timezone
from hashlib import md5, sha256
import json
from pathlib import Path, PurePosixPath
from shutil import copyfileobj
from stat import S_IFLNK
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.request import Request, urlopen
from zipfile import ZipFile

from .common import CONFIG, ROOT, STATS, write_json

FILENAME = "AADA-DATABase-v1.zip"
EXTRACTED = ROOT / "data/extracted"


def checked_members(archive):
    seen = set()
    for entry in archive.infolist():
        name = PurePosixPath(entry.filename)
        key = name.as_posix().casefold()
        if (not name.parts or name.is_absolute() or ".." in name.parts
                or any(":" in part or "\\" in part or part.endswith((" ", "."))
                       for part in name.parts)
                or (entry.external_attr >> 16) & 0o170000 == S_IFLNK or key in seen):
            raise ValueError(f"Unsafe or duplicate archive member: {entry.filename}")
        seen.add(key)
        yield entry, name


def download():
    destination = ROOT / "data/raw" / FILENAME
    supplied = ROOT / FILENAME
    destination.parent.mkdir(parents=True, exist_ok=True)
    source = destination if destination.exists() or not supplied.exists() else supplied
    downloaded = None
    origin = None
    with TemporaryDirectory(dir=destination.parent) as temporary:
        if not source.exists():
            candidate = Path(temporary) / FILENAME
            for origin in (CONFIG["archive_url"], CONFIG["mirror_url"]):
                request = Request(origin, headers={"User-Agent": "AADA-KG-Team6/1.0"})
                try:
                    with urlopen(request, timeout=45) as response, candidate.open("wb") as output:
                        copyfileobj(response, output)
                    break
                except (URLError, TimeoutError) as error:
                    if origin == CONFIG["mirror_url"]:
                        raise
                    print(f"Zenodo transfer failed ({error}); trying publisher's v1 mirror")
            downloaded = datetime.now(timezone.utc).isoformat()
        else:
            candidate = source
        content = candidate.read_bytes()
        if md5(content).hexdigest() != CONFIG["archive_md5"]:
            raise ValueError(f"Zenodo MD5 mismatch: {candidate}")
        with ZipFile(candidate) as archive:
            members = list(checked_members(archive))
            if archive.testzip() is not None:
                raise ValueError("Archive CRC verification failed")
            for entry, name in members:
                target = EXTRACTED.joinpath(*name.parts)
                if not target.resolve().is_relative_to(EXTRACTED.resolve()):
                    raise ValueError(f"Archive target escapes extraction root: {target}")
                if entry.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                data = archive.read(entry)
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists():
                    if target.read_bytes() != data:
                        raise ValueError(f"Extracted file differs: {target}")
                else:
                    target.write_bytes(data)
        if not source.exists():
            candidate.replace(destination)
    manifest = STATS / "archive_manifest.json"
    if downloaded is None and manifest.exists():
        previous = json.loads(manifest.read_text(encoding="utf-8"))
        downloaded = previous.get("downloaded_utc")
        origin = previous.get("acquired_from")
    write_json(manifest, {
        "url": CONFIG["archive_url"], "doi": CONFIG["doi"], "version": CONFIG["version"],
        "downloaded_utc": downloaded, "size_bytes": len(content),
        "acquired_from": origin,
        "md5": md5(content).hexdigest(), "sha256": sha256(content).hexdigest(),
        "extracted_files": [str(name) for entry, name in members if not entry.is_dir()],
    })
    supplied_root = ROOT / CONFIG["supplied_root"]
    if supplied_root.exists():
        report = {}
        for relative in CONFIG["workbooks"].values():
            official_hash = sha256((source_root() / relative).read_bytes()).hexdigest()
            supplied_hash = sha256((supplied_root / relative).read_bytes()).hexdigest()
            report[relative] = {"official_sha256": official_hash, "supplied_sha256": supplied_hash,
                                "identical": official_hash == supplied_hash}
        write_json(STATS / "workbook_comparison.json", report)


def source_root():
    first_workbook = next(iter(CONFIG["workbooks"].values()))
    matches = [path.parent.parent for path in EXTRACTED.rglob(PurePosixPath(first_workbook).name)]
    if len(matches) > 1:
        raise ValueError("Several extracted copies match the configured release")
    return matches[0] if matches else ROOT / CONFIG["supplied_root"]
