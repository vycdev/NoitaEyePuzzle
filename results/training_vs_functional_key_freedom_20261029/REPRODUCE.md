# Step179 reproduction

This is a deterministic exposed constructive study on the12 existing step123
main tags. It is not a fresh unknown-key experiment. No historical generated
answer, key dump, packet, held-out window, Eye input or detector cache is read.

Use Python3.12 standard library and Node, one active worker, no pools. No package
install is needed. `regenerate.cjs` pins and logs the actual public dependencies
in `AUTHENTICATION.json`; all nine book pins must match byte-for-byte. Only exact
step123 metadata, its pure generator code dependencies and the pinned public
books are permitted data inputs. Books are loaded from this clone using
`NOITA_DATA_ROOT`; an absent book is a precise external data blocker until the
same pinned public bytes are restored. Old `run.py` commands must not be used.

The historical clock must not be restarted. For a new reproduction, copy the
four task helpers into a NEW task-local ignored directory, adjust their output
root/start constants to that directory/new start, retain the same selector,
caps and twelve tags, and preserve these sealed outputs. Do not overwrite the
tracked protocol or receipts. The source helper's `ROOT` must still identify
this repository, and the report/pending destinations in `deliver.py` should be
redirected to the reproduction directory. These path/clock-only changes must be
recorded before execution; check all scientific code against `OUTPUT_SEALS.json`.

Original serial sequence:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/training_vs_functional_key_freedom_20261029/study.py rehearse
/Users/vycdev/eyeloop/venv/bin/python -B results/training_vs_functional_key_freedom_20261029/study.py census
/Users/vycdev/eyeloop/venv/bin/python -B results/training_vs_functional_key_freedom_20261029/independent_validate.py
/Users/vycdev/eyeloop/venv/bin/python -B results/training_vs_functional_key_freedom_20261029/deliver.py
```

The first preparatory rehearsal was preserved as `generated/preliminary_*`;
the final rehearsal adds stronger capability checks without changing the menu
selector or caps. `protocol.json` and its SHA seal precede the primary census.
The census regenerates only the same twelve existing full packet tags, retains
keys in memory, authenticates INPUT byte hashes, freezes no new tags, and emits
full response/search receipts only under task-local `generated/`. The independent
auditor regenerates the same inputs again and reconstructs every selected key
from its compact descriptor, without importing primary algorithms. The delivery
helper compacts two JSON receipts, preserving pretty versions in ignored bulk;
the parsed values do not change. It produces tables, bulk manifest and output
seals. Detailed query sets and menu key identities remain in CLASS_COUNTS.json.

The protocol pins `study.py` and `regenerate.cjs`; `OUTPUT_SEALS.json` additionally
pins the independent validator and delivery helper plus every compact receipt.
All exported shortest witnesses are in WITNESSES.json; all probe suites and
greedy subsets are in CENSUS.json. Every word is a reset query, token indices
use its packet alphabet, and all outputs are full ciphertext sequences.
Per-plant generated response/search bytes and their sizes are authenticated by
GENERATED_MANIFEST.json. No held-out comparison is part of this reproduction.

The independent common-action certificates prove injectivity on the entire
restricted Cartesian class. They were added after the primary census and do
not modify or regrade any BFS result. The proof and its quantifiers are in the
report; these cardinalities are not key entropy or original-prior probabilities.
