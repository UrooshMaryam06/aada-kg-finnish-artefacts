from collections import Counter, defaultdict
from math import isfinite
import re
from unicodedata import normalize
from urllib.parse import quote
from xml.etree.ElementTree import iterparse
from zipfile import ZipFile

from openpyxl import load_workbook
from pyproj import Geod, Transformer

from .acquisition import source_root
from .common import CONFIG, PROCESSED, ROOT, STATS, read_csv, write_csv, write_json

FORWARD = Transformer.from_crs(2393, 4326, always_xy=True)
REVERSE = Transformer.from_crs(4326, 2393, always_xy=True)
FLAG_NAMES = (
    "m1 m2 m3 n1 n2 n3 n4 p1 p2 r1 r2".split()
    + ["Preroman IA", "Early Roman IA", "Late Roman IA", "Migration period",
       "Merovingian period", "Viking period", "Crusade period", "1100-1300", "1400-1500"]
)
MATERIALS = {"StoneTool": "Stone", "Amber": "Amber", "BronzeObject": "Bronze",
             "IronArtefact": "Iron"}


def clean(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return normalize("NFC", str(value).strip())


def identifier(cell):
    value = cell.value
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if re.fullmatch(r"0{2,}", cell.number_format or "") and float(value).is_integer():
            return str(int(value)).zfill(len(cell.number_format))
    return clean(value)


def museum_code(value):
    value = clean(value)
    return "TMM" if value.upper() in {"TMM", "TMK"} else value


def segment(value):
    # Underscores delimit catalog components, so encode literal underscores too.
    return quote(value, safe="").replace("_", "%5F").replace("~", "%7E")


def coordinate_pair(easting, northing):
    if not easting or not northing:
        return None
    east, north = (float(str(value).replace(",", ".")) for value in (easting, northing))
    if not all(map(isfinite, (east, north))):
        raise ValueError("Non-finite coordinate")
    lon, lat = FORWARD.transform(east, north, errcheck=True)
    if not (10 <= lon <= 45 and 54 <= lat <= 73):
        raise ValueError("Outside the broad AADA study region")
    east_back, north_back = REVERSE.transform(lon, lat, errcheck=True)
    return round(lat, 7), round(lon, 7), round(max(abs(east_back-east), abs(north_back-north)), 5)


def workbook_rows():
    for period, relative in CONFIG["workbooks"].items():
        path = source_root() / relative
        workbook = load_workbook(path, read_only=True, data_only=True)
        try:
            for sheet in workbook:
                yield path, period, sheet
        finally:
            workbook.close()


def records(sheet):
    iterator = sheet.iter_rows()
    first = next(iterator)
    original = [clean(cell.value) for cell in first]
    if original[0] not in {"Phase", ""}:
        raise ValueError(f"Unexpected header in {sheet.title}")
    headers = [name or f"[blank {index}]" for index, name in enumerate(original, 1)]
    if len(headers) != len(set(headers)):
        raise ValueError(f"Ambiguous columns in {sheet.title}")
    rows, excluded = [], []
    for number, cells in enumerate(iterator, 2):
        values = tuple(identifier(cell) for cell in cells)
        if not any(values):
            excluded.append((number, "blank row"))
        elif tuple(original) == values:
            excluded.append((number, "repeated header"))
        elif headers[0] == "Phase" and values[0] not in {"SA", "BA", "IA"}:
            excluded.append((number, "unexpected or missing phase; inspect row"))
        else:
            rows.append((number, values, tuple(type(cell.value).__name__ for cell in cells)))
    return original, headers, rows, excluded


def audit():
    inventory, profiles, duplicates, examples, exclusions, coverage = [], [], [], [], [], []
    for path, period, sheet in workbook_rows():
        original, headers, rows, excluded = records(sheet)
        key = {"workbook": path.name, "sheet": sheet.title}
        counts = Counter(values for _, values, _ in rows)
        with ZipFile(path) as archive, archive.open(sheet._worksheet_path) as xml:
            merges = []
            for _, element in iterparse(xml, events=("end",)):
                if element.tag.endswith("}mergeCell"):
                    merges.append(element.attrib["ref"])
                element.clear()
        inventory.append({**key, "period_workbook": period,
                          "kind": "chronology lookup" if sheet.title == "Periods" else "catalogue",
                          "records": len(rows), "columns": len(headers), "header_row": 1,
                          "physical_rows": sheet.max_row, "excluded_rows": len(excluded),
                          "merged_ranges": "|".join(merges),
                          "in_scope": sheet.title in CONFIG["sheets"],
                          "original_headers": repr(original)})
        duplicates.append({**key, "duplicate_rows_after_first": sum(n-1 for n in counts.values()),
                           "duplicate_groups": sum(n > 1 for n in counts.values())})
        exclusions.extend({**key, "row": row, "issue": issue} for row, issue in excluded)
        for i, column in enumerate(headers):
            values = Counter(row[1][i] for row in rows)
            kinds = {row[2][i] for row in rows if row[1][i]}
            profiles.append({**key, "column": column, "original_column": original[i],
                             "position": i+1, "types": ", ".join(sorted(kinds)),
                             "missing": values.pop("", 0), "unique": len(values),
                             "top_values": repr(values.most_common(10))})
        for row, values, _ in rows[:2]:
            examples.append({**key, "row": row, "values": dict(zip(headers, values))})
        for field in ("Phase", "Category", "Collection", "Municipality", "Site id", "Certainty", "Photo ID"):
            if field in headers:
                index = headers.index(field)
                observations = Counter(record[index] for _, record, _ in rows if record[index])
                coverage.extend({**key, "field": field, "value": value, "count": count}
                                for value, count in sorted(observations.items()))
        if "p" in headers and "i" in headers:
            north, east = headers.index("p"), headers.index("i")
            pairs = sum(bool(record[north] and record[east]) for _, record, _ in rows)
            coverage.append({**key, "field": "Coordinate pair", "value": "Both cells present", "count": pairs})
    write_csv(STATS / "dataset_inventory.csv", inventory)
    write_csv(STATS / "column_profiles.csv", profiles)
    write_csv(STATS / "missing_values.csv", [
        {k: row[k] for k in ("workbook", "sheet", "column", "missing")} for row in profiles
    ])
    write_csv(STATS / "duplicate_analysis.csv", duplicates)
    write_csv(STATS / "non_record_rows.csv", exclusions, ["workbook", "sheet", "row", "issue"])
    write_json(STATS / "dataset_examples.json", examples)
    write_csv(STATS / "field_coverage.csv", coverage)
    print("Workbooks:", len(CONFIG["workbooks"]), "worksheets:", len(inventory),
          "catalogue rows:", sum(r["records"] for r in inventory if r["kind"] == "catalogue"))


def preprocess():
    selected, issues, spots, counts = [], [], [], []
    seen = set()
    for path, period, sheet in workbook_rows():
        if sheet.title not in CONFIG["sheets"]:
            continue
        mapped_period, cls, code, expected = CONFIG["sheets"][sheet.title]
        if mapped_period != period or sheet.title in seen:
            raise ValueError(f"Unexpected location for {sheet.title}")
        seen.add(sheet.title)
        _, headers, rows, excluded = records(sheet)
        counts.append({"sheet": sheet.title, "expected": expected,
                       "selected": len(rows), "difference": len(rows)-expected})
        for row_no, issue in excluded:
            issues.append({"sheet": sheet.title, "row": row_no, "issue": issue})
        for row_no, values, _ in rows:
            raw = dict(zip(headers, values))
            record, problems = normalize_record(raw, path.name, sheet.title, row_no, period, cls, code)
            issues.extend({"sheet": sheet.title, "row": row_no, "issue": issue} for issue in problems)
            selected.append(record)
            if record["main"] in {"20648", "452", "14532", "17847", "21967"}:
                spots.append({key: record[key] for key in (
                    "sheet", "row", "museum", "main", "sub", "site_name", "municipality",
                    "northing", "easting", "latitude", "longitude", "roundtrip_m")})
    if seen != set(CONFIG["sheets"]):
        raise ValueError(f"Missing selected sheets: {set(CONFIG['sheets']) - seen}")
    collisions, photos = assign_identifiers(selected)
    write_csv(PROCESSED / "normalized.csv", selected)
    write_csv(PROCESSED / "subset_manifest.csv", [
        {k: r[k] for k in ("workbook", "sheet", "row", "category", "period", "artefact_key")}
        for r in selected
    ])
    write_csv(STATS / "subset_counts.csv", counts)
    write_csv(STATS / "preprocessing_issues.csv", issues)
    write_csv(STATS / "uri_collisions.csv", collisions)
    write_csv(STATS / "shared_photos.csv", photos)
    write_csv(STATS / "coordinate_spot_checks.csv", spots)
    write_json(STATS / "coordinate_conversion.json", {
        "transformed_rows": sum(bool(r["latitude"]) for r in selected),
        "without_transformed_pair": sum(not r["latitude"] for r in selected),
        "maximum_roundtrip_m": max((r["roundtrip_m"] for r in selected if r["latitude"]), default=None)
    })
    registry_spot_checks(selected)
    print("Selected:", len(selected), "collision rows:", len(collisions), "shared-photo rows:", len(photos))


def registry_spot_checks(records):
    geodesic = Geod(ellps="WGS84")
    evidence = []
    for reference in read_csv(ROOT / "data/external/coordinate_references.csv"):
        lat, lon, _ = coordinate_pair(reference["registry_easting"], reference["registry_northing"])
        expected_lon, expected_lat = float(reference["registry_longitude"]), float(reference["registry_latitude"])
        _, _, distance = geodesic.inv(lon, lat, expected_lon, expected_lat)
        observed = {(r["easting"], r["northing"], r["latitude"], r["longitude"])
                    for r in records if r["site_id"] == reference["site_id"] and r["latitude"]}
        for east, north, source_lat, source_lon in sorted(observed):
            _, _, source_distance = geodesic.inv(float(source_lon), float(source_lat), expected_lon, expected_lat)
            evidence.append({**reference, "recalculated_registry_latitude": lat, "recalculated_registry_longitude": lon,
                             "registry_transform_error_m": round(distance, 3), "source_easting": east,
                             "source_northing": north, "source_latitude": source_lat, "source_longitude": source_lon,
                             "aada_to_registry_distance_m": round(source_distance, 3)})
    write_csv(STATS / "coordinate_registry_check.csv", evidence)


def normalize_record(raw, workbook, sheet, row, period, cls, code):
    get = lambda name: raw.get(name, "")
    museum = museum_code(get("Collection"))
    main, sub = get("Main number"), get("Subnumber")
    certainty = get("Certainty")
    issues = []
    if not museum or not main:
        issues.append("Incomplete catalogue identifier")
    if certainty and certainty not in {"1", "2", "3"}:
        issues.append(f"Unexpected certainty {certainty}")
        certainty = ""
    expected_phase = {"StoneAge": "SA", "BronzeAge": "BA", "IronAge": "IA"}[period]
    if get("Phase") != expected_phase:
        issues.append(f"Row phase {get('Phase')} differs from sheet phase {expected_phase}")
    east, north = get("i"), get("p")
    try:
        coordinates = coordinate_pair(east, north)
        if coordinates is None and (east or north):
            issues.append("Incomplete coordinate pair")
    except (ValueError, RuntimeError) as error:
        issues.append(f"Invalid coordinate pair: {error}")
        coordinates = None
    lat, lon, roundtrip = coordinates or ("", "", "")
    municipality = get("Municipality")
    if municipality.casefold() in {"tuntematon", "unknown", "?"}:
        municipality = ""
    category = get("Category")
    material = MATERIALS.get(cls, "")
    if cls == "SilverGoldArtefact":
        material = {"silver artefact": "Silver", "gold artefact": "Gold"}.get(category.casefold(), "")
    site = get("Site id")
    if site.casefold() in {"0", "-", "?", "tuntematon", "unknown"} or site.endswith(" 0"):
        site = ""
    if not site and (get("Site name") or municipality):
        issues.append("Site unresolved without a reliable ID")
    return {
        "workbook": workbook, "sheet": sheet, "row": row, "sheet_code": code,
        "period": period, "phase_original": get("Phase"), "class": cls, "category": category,
        "museum_original": get("Collection"), "museum": museum, "main": main, "sub": sub,
        "site_id": site, "site_id_original": get("Site id"), "site_name": get("Site name"),
        "municipality": municipality, "municipality_original": get("Municipality"),
        "easting": east, "northing": north, "latitude": lat, "longitude": lon,
        "roundtrip_m": roundtrip, "certainty": certainty,
        "type": get("Type") or get("Type (Finnish)"),
        "subtype": get("Subtype") or get("Subtype (Finnish)"),
        "subtype2": get("Subtype 2") or get("Subtype 2 (Finnish)"),
        "photo_id": get("Photo ID"), "material": material,
        "subperiods": "|".join(flag for flag in FLAG_NAMES if get(flag).casefold() in {"true", "1"})
    }, issues


def assign_identifiers(records):
    by_key, by_photo = defaultdict(list), defaultdict(list)
    for record in records:
        pieces = [record["museum"], record["main"]]
        if record["sub"]:
            pieces.append(record["sub"])
        provenance = f'{record["sheet_code"]}-{record["row"]}'
        key = "_".join(map(segment, pieces)) if all(pieces) else f"row~{provenance}"
        record["artefact_key"] = key
        by_key[key].append(record)
        if record["photo_id"]:
            by_photo[record["photo_id"]].append(record)
    collisions = []
    for key, group in by_key.items():
        if len(group) == 1:
            continue
        for record in group:
            record["artefact_key"] += f'~{record["sheet_code"]}-{record["row"]}'
            collisions.append({"proposed_key": key, "sheet": record["sheet"], "row": record["row"],
                               "artefact_key": record["artefact_key"]})
    photos = [{"photo_id": photo, "sheet": r["sheet"], "row": r["row"],
               "artefact_key": r["artefact_key"]}
              for photo, group in by_photo.items() if len(group) > 1 for r in group]
    return collisions, photos
