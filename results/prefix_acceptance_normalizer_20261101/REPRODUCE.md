# Reproduce PAN813-v1

Python3.12 standard library only; no installation, corpus, seed, old795 code,
ignored historical input, Eye input,811 or814 dependency. Committed812 exact
inputs are pinned in INPUT_PINS. The bootstrap and three copied812 modules
remain byte-identical to their inputs. The bootstrap's unused historical sys.path
entries are inherited unchanged; no historical module there is imported.

Use a new owned empty output directory at the same repository-relative depth,
copy the source/protocol and literal input files into it, and make generated/tmp
and generated/cache. Do not overwrite preserved receipts or launch a second worker.
For a fresh execution preserve the frozen PACKETS/DOMAIN/FIXTURES/MICRO_DOMAIN
and CONTROLS_PLAN; prepare813 is the deterministic recipe-regeneration source.
All complete supports and analytic products are literal and require no randomness.

The actual serial commands were, from the repository with non-login pipes:

```
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/prefix_acceptance_normalizer_20261101/launch813.py interrupt runtime_probe813.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/prefix_acceptance_normalizer_20261101/launch813.py prepare prepare813.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/prefix_acceptance_normalizer_20261101/launch813.py seal seal813.py
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/prefix_acceptance_normalizer_20261101/launch813.py pilot study813.py pilot
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/prefix_acceptance_normalizer_20261101/launch813.py full study813.py full
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/prefix_acceptance_normalizer_20261101/launch813.py rebuild study813.py rebuild
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/prefix_acceptance_normalizer_20261101/deliver813.py integrity
```

The pilot includes complete integrated rehearsal before timed science and an
independent pilot rebuild. No production occurs if sensitivity or the factor2
forecast fails. study813 appends failures to ATTEMPTS and stops. Production
failures are retained, not repaired or silently replaced. Rebuild creates empty
generated/rebuild and constructs all bytes before opening RESULT. It compares
the ignored complete-assignment ledger as well as semantic JSON and report bytes.
Generated files and exact sizes/hashes are in BULK_MANIFEST; they are reproduced
by full/rebuild commands. RESULT/PILOT_REPORT and their text renderings contain
compact full certificates, not corpus or Eye text.

The pre-outcome freeze was SEAL.json at09:19:23 UTC. No Git commit was made until
delivery; CONTROL_ORDER_MISSED applies to that requested checkpoint. A future
execution should commit the sealed recipes/implementations before pilot to
satisfy that additional chronology requirement. This does not alter or replace
the preserved present run.

After staging only the owned note/results/pending813 paths, the mandated budget
script is executed in the delivery process (its git metadata children collected):

```
/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/prefix_acceptance_normalizer_20261101/boot754.py results/prefix_acceptance_normalizer_20261101/deliver813.py budget
```

RUNTIME logs controller+self+collected-child CPU; DELIVERY_RUNTIME logs integrity
and budget separately. Git delivery uses temporary command flags disabling
automatic gc/maintenance and setting pack/index threads1. Shared map building
is deliberately not run by this side lane.
