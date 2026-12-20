# Reproducibility notes

The README gives the ordered M3 and M4 commands. Each normalized and query CSV uses UTF-8. The configurations pin the seven selected sheet names and periods. The archive SHA-256, supplied-workbook comparison and artifact manifest record source provenance. RDF graph equality is the reproducibility criterion for the serializations because blank-node labels and triple order may vary.

The run used Python 3.13.7, Java 1.8.0_491, RDFLib 7.6.0, owlrl 7.6.2 and pyproj 3.8.0. The dependencies in requirements.txt record the tested versions. For the managed Windows workspace, missing Python dependencies were installed in `.deps` and invoked with `$env:PYTHONPATH='.deps'`. A local virtual environment is the normal setup in the README. The same CLI commands were exercised in this workspace. The HermiT and ECJ hashes are documented in the HermiT guide.

The local validation compares graph output to separately evaluated pandas source groupings. The reasoner writes its output apart from the asserted RDF. Raw responses used by the federation are cached alongside query output. Population or description results from a fresh run can change as the external data or endpoint behaviour changes.

A second run of preprocessing against the verified archive reproduced the normalized CSV byte for byte. Its SHA-256 was `c7ea19affd72eb298adef866aff7713c427e7e19fd0c9fe3aa07203d510fdba0`.
