# Competency-question coverage

Default CQ4 municipality is Turku. Default CQ8 bounds are 60–61° N and 21–25° E, inclusive. Python ran the three external queries as bind joins with live SPARQL endpoint requests. GraphDB preflight failed on the local repository endpoint.

| CQ | Local or remote columns | Verified execution | Rows |
|---|---|---|---:|
| CQ1 | artefact | RDFLib and pandas agree | 877 |
| CQ2 | site, periodCount | RDFLib and pandas agree | 76 |
| CQ3 | museum, period, artefactCount | RDFLib and pandas agree | 41 |
| CQ4 | artefact | RDFLib and pandas agree | 718 |
| CQ5 | artefact | RDFLib and pandas agree | 33,660 |
| CQ6 | artefact, status | HermiT-backed classification and pandas agree | 33,660 |
| CQ7 | artefact | RDFLib and pandas agree | 26,952 |
| CQ8 | site, latitude, longitude | RDFLib and pandas agree | 2,447 |
| CQ9 | municipality, entity, population | Live Wikidata through Python bind join | 27 |
| CQ10 | museum, entity, location, coordinates | Live Wikidata through Python bind join | 2 |
| CQ11 | material, entity, description | Live DBpedia through Python bind join | 6 |

[Local verification](../outputs/query_results/full/query_validation.csv) · [Federation evidence](../outputs/query_results/federation/execution.json) · [GraphDB preflight](../outputs/query_results/graphdb/execution.json)
