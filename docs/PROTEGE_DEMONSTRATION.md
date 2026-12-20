# Protégé demonstration and screenshot checklist

The official Protégé Desktop 5.6.9 Windows distribution was downloaded and its bundled launcher successfully loaded the preserved sample ontology, including its imports closure. Its startup output listed the HermiT 1.4.3.456 plug-in. The managed tool could not reliably inspect or capture the GUI window or invoke HermiT inside it. Desktop reasoner verification and screenshots therefore require a manual run. Separate command-line HermiT evidence is available. [Desktop launch log](../evidence/m3/protege-launch.log) · [Official Desktop releases](https://github.com/protegeproject/protege-distribution/releases) · [Command-line verification](../outputs/reasoning/hermit_sample_verification.csv)

1. Download the Windows distribution from the official releases if needed. In this workspace the extracted copy is under `.deps/protege/Protege-5.6.9`. Run its official `run.bat` from an interactive Windows desktop. From PowerShell in the project directory:

   ```powershell
   & '.deps/protege/Protege-5.6.9/run.bat' (Resolve-Path 'ontology/aada_sample.owl').Path
   ```

2. In **File → Open**, select `ontology/aada_sample.owl` if it is not already active. The active ontology IRI begins with `https://w3id.org/aada-kg/`.
3. In **Entities → Classes**, expand **Artefact**. Capture the asserted hierarchy showing StoneTool, Amber, BronzeObject, IronArtefact, SilverGoldArtefact, and Bead. Select **IronAgeBronzeArtefact** and show its equivalence expression with BronzeObject and the phase has-value restriction.
4. In **Entities → Object properties**, select **hasPhoto**. Capture its Artefact domain, Photograph range, and inverse-functional characteristic. Select foundAt or heldBy for an additional functional example.
5. In **Entities → Data properties**, select **certainty**. Capture TypeIdentification as domain and integer as range.
6. Open **Individuals by class**, select **StoneTool**, and select **KM_20648_2**. Capture its asserted type and visible relationships.
7. In **Reasoner**, select **HermiT** and then **Start reasoner**. Wait for classification. Capture the Reasoner menu and the finished inferred class hierarchy. A successful run leaves no inconsistency warning and shows no project class under owl:Nothing.
8. Select **NonMetalArtefact** and inspect its instances. Capture KM_20648_2 and TYA_331_939. Inspect **IronAgeBronzeArtefact** and capture KM_21965_1. For the Bronze Age control, inspect KM_14532's inferred types and record that the Iron Age class is absent.
9. In **Individuals by class**, select Bead and inspect **KM_21967_1**. Capture its classes. Explain that MetalArtefact and NonMetalArtefact are both undetermined. Use the separate HermiT fixture if asked to demonstrate the difference between missing facts and explicit negative constraints.
10. Save genuine captures in `evidence/m3/protege/` with descriptive names. Record the Protégé/HermiT versions and session date. Keep the sample ontology unchanged. To demonstrate the intentional contradiction, open the separate fixture in another window after completing the production demonstration.

For the open-world and distinctness controls see [follow-up HermiT probes](../evidence/verification/semantics/semantic_checks.json).
