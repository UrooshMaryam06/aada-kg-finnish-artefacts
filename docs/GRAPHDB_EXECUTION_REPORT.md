# GraphDB execution report

The dedicated repository was unavailable during verification. The workstation checks found no installed GraphDB in the inspected program directories, registered installations, or command path, and there was no GraphDB process. Java 8u491 was detected. Docker Desktop's CLI was available but the Docker engine pipe was unavailable. Both curl and the timestamped GraphDB evidence runner received connection refused on localhost port 7200. There was no indication that a different service owned that port. [Saved GraphDB preflight](../evidence/m4/graphdb/20261217T063318332255Z/execution.json)

Current GraphDB 11 Free requires an individual licence requested from the publisher and delivered by email. No licence was provided. The publisher-hosted archived Free 9.8.1 distribution was independently checked as an installation alternative. HEAD returned HTTP 200 for the 210,524,790-byte ZIP. The full transfer produced no bytes during the observation window, a bounded range request received 114,331 bytes before its 40-second timeout, and the publisher's Maven host failed to respond within its probe window. No complete archive was available to start that server. [Current Free licensing](https://graphdb.ontotext.com/documentation/master/set-up-your-license.html) · [Archived Free requirements](https://graphdb.ontotext.com/documentation/9.8/free/requirements.html)

## Scope of the saved evidence

- GraphDB compilation, repository import, statement counts, identity checks, Workbench inspection, and CQ1–CQ11 GraphDB execution have no successful result to report. The failed run directory has the rendered query files and dated execution error.
- The Python graph returned all eight local results again and all eight matched pandas. A previously successful Python bind join supplied the three cached federated CSVs. Those checks use a different execution environment from GraphDB SERVICE.
- The repository workflow requests the supported OWL2-RL ruleset. It imports the asserted combined graph once, keeps separately named external-link and HermiT taxonomy graphs, and records path digests and observed counts. A fresh run attempts GraphDB-native CQ6 before importing the taxonomy and repeats CQ6 after it is present.
- The asserted GraphDB dataset uses the imported named graphs. Native GraphDB inference, imported HermiT subclass relationships, the saved RDFLib OWL RL closure, and the CQ6 absence test have different evidence. The runner keeps their outputs distinguishable. No complete inferred instance classification is attributed to GraphDB.
- A failed SERVICE query produces an error entry. An HTTP success with zero bindings produces a zero-row result. Live rows are compared against the preserved Python snapshot, and the comparison records additions, removals, and duplicates without assuming that external data is static.

Use [GraphDB setup](GRAPHDB_SETUP.md) to complete the repository run.
