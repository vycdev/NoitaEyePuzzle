"""Read-only W374 framing adapters and W392 artifact helpers."""

import hashlib
import json
import resource
import sys
import tempfile
from pathlib import Path
from time import process_time

ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / "generated/work_W392"
RESULTS = ROOT / "results/work/W392"
OLD_RESULTS = ROOT / "results/work/W374"
ORIGIN = ROOT.with_name("NoitaEyePuzzle-work3")

sys.path.insert(0, str(ROOT / "scripts/work/W374"))

from certify import body, sha_formula
from framing import ANCHOR, DERIVED, LABELS, ledger
from frontier import cells, direct, prefix_witness
from onehot import clause_set, encode, independent_base, replay, tapes

tempfile.tempdir = str(GEN)


def cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + usage.ru_stime + usage.ru_utime


def load(path):
    return json.loads(path.read_text())


def save(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n")
    temporary.replace(path)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def reference():
    pins = load(OLD_RESULTS / "historical.json")
    hashes = {name: sha(DERIVED / name) for name in pins["input_sha256"]}
    assert hashes == pins["input_sha256"]
    primary, physical = ledger(), cells()
    assert primary == physical
    assert sum(len(row) for panel in physical for row in panel) == pins["physical_trigrams"]
    return primary, physical, hashes


def check_witness(primary, physical, phase, cutoff, witness, labels=LABELS, anchor=ANCHOR):
    rows = tapes(primary, phase, cutoff)
    checked = direct(physical, phase, cutoff)
    assert rows == checked
    transition_summary = replay(rows, witness["chart"], witness["states"], labels, anchor)
    if labels == LABELS:
        count_summary = prefix_witness(checked, witness)
    else:
        count_summary = prefix_check(checked, witness)
    return {**transition_summary, **count_summary, "rows": len(rows)}


def prefix_check(rows, witness):
    checks = 0
    chart, paths = witness["chart"], witness["states"]
    assert set(rows) == set(paths)
    for key, row in rows.items():
        path = paths[key]
        assert len(path) == len(row) + 1 and set(path) <= {0, 1, 2}
        balance = [int(path[0] == c) for c in range(3)]
        for (_, triple), after in zip(row, path[1:], strict=True):
            for glyph in triple:
                balance[chart[glyph]] -= 1
            balance = [count + 1 for count in balance]
            assert balance == [int(after == c) for c in range(3)]
            checks += 1
    return {"prefixes": checks}
