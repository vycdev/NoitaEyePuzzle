# Reproduction and preservation

Python: `/Users/vycdev/eyeloop/venv/bin/python` with PySAT CaDiCaL 195. Set numerical pools to one; the script does so before imports. All generated files are ignored and listed with SHA-256 and byte counts in GENERATED_MANIFEST.json.

The original preparation command was `python experiment.py prepare`, and the attempted frozen command was `python experiment.py main`, run from this directory with the environment Python. The main was interrupted on 308100006 K0 because the pre-freeze rehearsal was incomplete. Do not rerun `main` under this historical protocol or reuse these seed IDs as a fresh cohort. The post-freeze repair rehearsal was `python late_rehearsal.py`; it uses disjoint seeds and cannot validate the earlier freeze. `python experiment.py manifest` inventories generated files. Reports and receipts preserve this failed ordering; generated partial outputs are diagnostic only, unsealed and not generating-key compared.
