# URI design

The namespace `https://w3id.org/aada-kg/` is the proposal's coursework placeholder. The ontology is distributed as local files. It has no namespace redirect configured.

| Entity | URI path and key |
|---|---|
| Artefact | artefact/{museum}_{main}[_{sub}] |
| Collision | Append ~{sheet-code}-{Excel-row} to all members of a collision group |
| Incomplete catalogue key | artefact/row~{sheet-code}-{Excel-row} |
| Site | site/{source-id} if resolvable |
| Municipality | municipality/{source-name} after Unicode normalization and trim |
| Museum | museum/{source-signum}. The verified TMK alias maps to historic TMM |
| Collection | collection/{museum}_{main} |
| Period | period/{StoneAge,BronzeAge,IronAge} |
| SubPeriod | subperiod/{source-flag} |
| Material | material/{material-name} |
| Photograph | photo/{artefact-key} |
| TypeIdentification | identification/{artefact-key} |

Percent encoding covers UTF-8 and protects literal underscores and tildes from catalogue delimiters. Data tied to a fixed release can always be traced through workbook, worksheet and Excel row in the manifest. Row-derived keys may change across publisher revisions that reorder records. Distinct rows with equal identifiers or even equal contents are retained as distinct IRIs. OWL permits equality unless avoided or ruled out by axioms. HermiT and OWL RL identity checks provide evidence on the asserted dataset.
