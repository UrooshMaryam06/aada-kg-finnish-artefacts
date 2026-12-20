# GraphDB Free setup

Use the official Graphwise GraphDB download page. Choose the Windows Desktop MSI or the standalone distribution. Request GraphDB Free with your own email address and install its licence as described by the publisher. Use Java 21 for a GraphDB 11 standalone installation. Keep downloaded installers, licences and the repository data directory outside the submission archive. [Official downloads](https://graphwise.ai/components/graphdb/) · [Licence setup](https://graphdb.ontotext.com/documentation/master/set-up-your-license.html)

1. For Desktop, launch GraphDB from the Windows Start menu and install the licence in Workbench. For standalone, run the platform-specific launch script from the extracted installation. Open `http://localhost:7200/` and verify that its Workbench loads.
2. From the workspace root, with the project Python dependencies installed, run:

   ```powershell
   $py = '.\.venv\Scripts\python.exe'
   curl.exe --fail --show-error http://localhost:7200/rest/repositories
   & $py scripts/aada.py query --initialize-graphdb --endpoint http://localhost:7200/repositories/aada
   ```

3. The runner creates repository `aada` using [aada-repository.ttl](../graphdb/aada-repository.ttl). The server needs permission to create repositories and import into that repository. Existing named graphs are reused only when the local digest ledger and explicit counts match. For a manually populated setup, use a fresh project repository or run without `--initialize-graphdb` to query it without changing its data.
4. To provision manually, use Workbench Setup → Repositories → Create new repository, select OWL2-RL and enable inconsistency checks. Import the following, assigning the exact graph IRIs. Record a native CQ6 run before importing the last graph.

   | Input | Named graph | Input triples |
   |---|---|---:|
   | `outputs/rdf/aada_combined.ttl` | `https://w3id.org/aada-kg/graph/asserted` | 684,058 |
   | `outputs/rdf/aada_external_links.ttl` | `https://w3id.org/aada-kg/graph/external-links` | 21 |
   | `outputs/reasoning/hermit_schema_hierarchy.ttl` | `https://w3id.org/aada-kg/graph/hermit-taxonomy` | 21 |

   The combined file already includes the ontology and A-Box. Import it once. The HermiT taxonomy intentionally repeats the single asserted `Bead rdfs:subClassOf Artefact` axiom across graphs to retain complete taxonomy provenance. Default union queries use distinct solutions where required. The REST import uses `POST /repositories/aada/statements?context=<graph-IRI>` with Turtle content. [GraphDB REST API](https://graphdb.ontotext.com/documentation/11.3/manage-repos-with-restapi.html)

5. View the latest `evidence/m4/graphdb/` run folder. It includes query text, timestamps, durations, native CQ6 on a fresh import, query CSV/JSON, result comparisons, statement counts, and local identity diagnostics when the server is reachable. In Workbench, verify the configured ruleset and run CQ1, CQ2, CQ6 and the three SERVICE files interactively. Record real screenshots or export the result sets.
6. For a repeat-only run, use `& $py scripts/aada.py query --graphdb --endpoint http://localhost:7200/repositories/aada`. This does not create or import anything.

For a separately installed, officially distributed GraphDB Free 9.x instance, use `--graphdb-config graphdb/aada-repository-9.ttl` on the initialization command. The older Free-specific Sail repository type differs from the GraphDB 11 template. [GraphDB 9.8 REST repository tutorial](https://graphdb.ontotext.com/documentation/9.8/free/devhub/workbench-rest-api/location-and-repository-tutorial.html)

GraphDB places native inferred statements in its default graph. The special GraphDB datasets used for explicit and implicit counts report queryable triples with their respective assertion status. These counts are distinct from physical named-graph quads and may include axiomatic triples. Imported taxonomy facts come from HermiT and are explicit in their named graph. CQ6 follows the taxonomy path. A GraphDB-accessible internet connection is required for live SERVICE queries. [GraphDB inferencing](https://graphdb.ontotext.com/documentation/11.5/inference.html)
