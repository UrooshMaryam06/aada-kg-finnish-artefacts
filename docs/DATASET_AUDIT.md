# Dataset audit

The three supplied XLSX files match the official v1 archive byte for byte. The publisher's GitHub tag yielded the 9,668,813-byte ZIP after the direct Zenodo download timed out. Its MD5 matched the Zenodo file record, and ZIP CRC verification passed. The archive manifest lists all extracted members and SHA-256. [Zenodo v1 record](https://zenodo.org/records/10846809) · [Publisher v1 tag](https://github.com/AADA-DATA/AADA-DATABase/tree/v1)

The authoritative record's Data restrictions text requests attribution and states noncommercial use only. The proposal records a CC BY 4.0 badge. Documentation retains both observations. The record's prose and the proposal's badge observation do not support a decision about how the terms interact. Coursework is the stated use. [Zenodo restrictions](https://zenodo.org/records/10846809)

| Workbook | Exact selected sheet | Verified records |
|---|---|---:|
| Stone Age | SA_stone | 29,126 |
| Stone Age | SA_amber | 1,016 |
| Bronze Age | BA bronze artefacts | 167 |
| Iron Age | IA bronze | 877 |
| Iron Age | IA iron | 1,399 |
| Iron Age | IA silver | 83 |
| Iron Age | IA beads | 992 |

All 25 catalogue sheets contain 47,935 catalogue rows, and two further worksheets contain chronology lookups. Pottery and the other out-of-scope sheets contribute only to the audit. [Inventory](../outputs/statistics/dataset_inventory.csv) · [Subset reconciliation](../outputs/statistics/subset_counts.csv)

Four catalogue examples were found in the approved subset. KM 20648:2 is at Laulaja under Kurikka in the worksheet. KM 452 is a Battle axe subtype at Tyrvää. KM 14532 is a Palstave subtype at Landsbroström. KM 21967:1 is a Glass bead at Paakkolanmäki 1. The Luistari sword KM 17847:1 is in the Finnish heritage register but absent from the selected v1 worksheets. An Iron Age spearhead with a blank signum is independently annotated for the sample. [AADA article](https://doi.org/10.1038/s41597-024-03602-8) · [Finnish Heritage Agency Luistari entry](https://www.kyppi.fi/palveluikkuna/mjreki/read/asp/r_kohde_det.aspx?KOHDE_ID=50010032)

The WGS84 transform converted 33,064 source pairs. 596 rows lack a plausible complete pair. Maximum absolute axis round-trip residual was 0.0009 m, a numerical check rather than positional accuracy. Independent Kyppi checks of the registry's KKJ pairs reproduced its published geographic coordinates within 0.06 m at Luistari and 0.53 m at Virusmäki. AADA's Virusmäki pair is about 8.88 m from the current registry centre. Both observations remain documented. [Coordinate spot checks](../outputs/statistics/coordinate_spot_checks.csv) · [Registry comparison](../outputs/statistics/coordinate_registry_check.csv)

The sheet audit found three blank formatting or lookup rows and no merged cells. There are 1,118 collision groups covering 3,261 rows, and 1,127 repeated Photo IDs covering 3,298 rows. All selected rows have a catalogue photo-reference ID. 420 rows lack usable recorded certainty, 20 lack a museum signum and 166 lack a usable site ID. Site aggregation flagged 27 coordinate conflicts, 21 municipality conflicts and 68 sets of alternate site-name labels. For conflicts, site-name alternatives are retained and mutually conflicting coordinates or municipality links are withheld.
