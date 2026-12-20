# Data dictionary

Each workbook has a one-row header. The two Periods lookup sheets carry code, label, calBC/AD and calBP. Archived CSV companions are published representations of the workbooks. The conversion uses XLSX to retain cell values, types, and worksheet row numbers. The full 27-sheet inventory, header positions, column types, uniqueness, missingness and examples are under [statistics](../outputs/statistics/).

| Source column | Meaning | Normalized / RDF mapping |
|---|---|---|
| Phase | SA, BA or IA | Original code plus configured worksheet period in hasPhase |
| Category | Source broad artefact category | Category in manifest and one of the six selected OWL subclasses |
| Collection | Holding collection signum | Museum key and a component of collection and artefact identifiers |
| Main number, Subnumber | Catalogue components | Separate strings preserved. collectionNumber is the display identifier |
| Site id | Kyppi or other source location identifier | Site IRI and xsd:string siteId |
| Site name | Source site label | siteName can retain multiple observed names |
| Municipality | Administrative locality used by the workbook | Historical spellings are retained. A site links only when its nonblank labels agree |
| p, i | KKJ northing and easting in metres | Raw numeric strings and transformed longitude and latitude |
| z | Elevation | Profiled in the source inventory |
| m1–r2 | Chronology flags | Positive flags create SubPeriod relationships |
| Preroman IA through 1400-1500 | Additional chronological flags in Iron Age sheets | Source labels preserved as flags, including late labels where set |
| Type, Type (Finnish) | Main typological label | artefactTypeLabel and identification label |
| Subtype, Subtype 2 and Finnish variants | Finer typological labels | Preserved separately in normalized table and combined as identification label |
| Certainty | 1 certain, 2 probable, 3 possible | xsd:integer on the artefact's own TypeIdentification |
| Photo ID | Catalogue-based photographic reference key | photoId string on an artefact-specific Photograph reference |
| Rock type, temper, integrity, size and note columns | Additional source descriptors | Profiled in the source audit |

The source inventory records exact column headings including blank placeholders. True chronology flags can coexist. A flag does not override the worksheet phase. A catalogue-form Photo ID supports a reference relationship and cannot establish that a separate photograph file is present.
