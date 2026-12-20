# HermiT reasoning

The sample and full checks use Java and HermiT 1.3.8.1099 with OWLAPI. The exporter runs the OWL 2 DL profile check, checks consistency, classifies the hierarchy, and exports the named artefacts' inferred types and equality relationships.

```powershell
New-Item -ItemType Directory -Force .deps
curl.exe --fail --location --output .deps/hermit.jar https://raw.githubusercontent.com/pwin/owlready2/master/hermit/HermiT.jar
curl.exe --fail --location --output .deps/ecj.jar https://repo.maven.apache.org/maven2/org/eclipse/jdt/ecj/3.26.0/ecj-3.26.0.jar
Get-FileHash .deps/hermit.jar,.deps/ecj.jar -Algorithm SHA256
python scripts/aada.py reason --hermit-jar .deps/hermit.jar --ecj-jar .deps/ecj.jar
```

The recorded HermiT SHA-256 is `97e53f519720a0a2e328556e03b806aa239347c85e57637a935e6433ed2ad3a8`. ECJ 3.26.0 has SHA-256 `ac0ba5876eaf7ebb47749a0d1be179c51f194b9dd0b875d1c09e1b530f5a2db5`. Omit `--ecj-jar` if a JDK with javac is on PATH. The HermiT binary comes from Owlready2's repository.

Read `expected_inferences.csv` for the reviewed expectations and `hermit_sample_verification.csv` for the comparison with actual results. The inconsistent fixture asserts one individual in disjoint classes. The positive fixture has a site edge without explicit domain and range type assertions, alongside a second artefact without a site edge. Both fixtures live in `tests/fixtures/`. [HermiT](http://www.hermit-reasoner.com/) · [Owlready2 reasoning documentation](https://owlready2.readthedocs.io/en/latest/reasoning.html)

Use `reason --schema --hermit-jar ...` to export schema subclass entailments for CQ6. `reason --full --hermit-jar ...` requests optional full instance realization. The full attempt on this machine exceeded its time limit. The sample and schema runs completed.
