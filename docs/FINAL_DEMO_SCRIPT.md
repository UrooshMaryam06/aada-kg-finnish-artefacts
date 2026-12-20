# Ten-minute final demonstration

| Time | Speaker action | Evidence to display |
|---|---|---|
| 0:00–0:50 | Explain the research question and why dispersed spreadsheet rows make cross-period joins cumbersome. | Open [the proposal](../KRR_TEAM6_PROJECT.pdf) and one downloaded workbook locally. Explain why the seven sheets preserve single-artefact semantics and pottery was excluded. |
| 0:50–1:30 | Show the selection and chronology. | Open [subset counts](../outputs/statistics/subset_counts.csv). Quote 30,142 Stone Age, 167 Bronze Age, and 3,351 Iron Age. |
| 1:30–2:30 | Present the conceptual T-Box and sample A-Box. | Show [the conceptual model](../outputs/visualizations/01_tbox.png), then [KM 20648:2](../outputs/visualizations/03_sample_abox.png), followed by the [curated Turtle](../data/samples/manual_sample.ttl). Explain asserted foundAt and hasPhase. |
| 2:30–4:00 | Open Protégé, browse the entities, and run HermiT. | Open `ontology/aada_sample.owl`. Follow [the GUI checklist](PROTEGE_DEMONSTRATION.md). Use KM_21965_1 for IronAgeBronzeArtefact and KM_20648_2 for NonMetalArtefact. |
| 4:00–4:45 | Explain open-world classification using a bead. | Inspect KM_21967_1. It is a Bead and inferred photographed and sited. MetalArtefact and NonMetalArtefact are both undetermined for it. |
| 4:45–5:30 | Show the AADA GraphDB repository and graphs if the runtime is available. | Select repository aada and show the three named input graphs and the engine count in the saved run. If unavailable, state the [actual server status](GRAPHDB_EXECUTION_REPORT.md) and switch to RDFLib results. |
| 5:30–6:30 | Execute the Iron Age bronze selection and the multi-period aggregate. | Open `queries/local/cq01_iron_age_bronze.rq` and `queries/local/cq02_multiperiod_sites.rq`. Expected archived counts are 877 artefacts and 76 sites. |
| 6:30–8:05 | Demonstrate Wikidata population and museum location. | Run CQ9 and CQ10 if Workbench is available. The preserved Python joins returned 27 values across six municipalities and two museum identities. Explain that Eura contributes 22 dated observations. |
| 8:05–8:50 | Demonstrate the DBpedia material query. | Run CQ11. The preserved Python join returned six descriptions. Distinguish Gold's material concept from a gold composition assertion. |
| 8:50–10:00 | Close with validation and limitations. | Show [the statistics](SCIENTIFIC_RESULTS.md) and [compliance report](FINAL_COMPLIANCE_AUDIT.md). Explain one URI per source row, sparse external linking, and how OWL RL and HermiT answer different reasoning tasks. |

## Commands and backup

In PowerShell, run these from the project root after the [environment setup](../README.md):

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py scripts/aada.py query --initialize-graphdb
& $py scripts/aada.py query --graphdb
& $py scripts/aada.py query --municipality Turku --bounds 60 61 21 25
& $py scripts/aada.py audit-semantics --hermit-jar .deps/hermit.jar --ecj-jar .deps/ecj.jar
```

The first command prepares a licensed, running GraphDB server and saves results. Only run the second for a separate repeat session. If the GUI fails, show [HermiT sample verification](../outputs/reasoning/hermit_sample_verification.csv) and [the open-world probes](../evidence/verification/semantics/open_world_probes.csv). If a live endpoint fails, show the files below and introduce them as cached results from a previously completed Python run.

- [Cached CQ9 population](../outputs/query_results/federation/cq09_population.csv)
- [Cached CQ10 museum location](../outputs/query_results/federation/cq10_museum_location.csv)
- [Cached CQ11 material description](../outputs/query_results/federation/cq11_material_description.csv)
