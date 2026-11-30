"""Qualify a direct certificate for archived one-reader-per-site constraints."""

from collections import Counter
import sqlite3
import sys
from unittest.mock import patch

import ctr2129_protocol as protocol
from ctr2129_component_worker import REASON, contradicts
from ctr2129_controls import frozen
from ctr2129_fast_worker import Closure
from ctr2129_harvest import BANK, row_records
from ctr2129_precheck import ALT, PREVIOUS, journal, practice, verify_frozen
from ctr2129_protocol import (
    LANE1, OUT, REFUTED, ROOT, WORK, begin, check, checkpoint,
    measure, packed_packet, pin, read, run_all, verified,
)


def certify():
    stop = begin("COMPONENT_AUDIT")
    started = measure()
    freeze = frozen()
    archive, _ = verify_frozen()
    sys.path.insert(0, str(LANE1 / "scripts"))
    try:
        closure = Closure()
        stage1 = verified(read(OUT / "STAGE1.json")["control_journal"])
        plants = read(OUT / "PLANTS.json")
        glyphs = {name: read(verified(r["packet"]))["ciphertext"]
                  for name, r in plants.items()}
        stage1_rows = journal(stage1)
        count = Counter()
        jobs = []
        with sqlite3.connect(f"file:{BANK}?mode=ro", uri=True) as db:
            for r in stage1_rows:
                name = r["sheet"]
                if r["type"] == "true":
                    truth = read(verified(plants[name]["packet"]))["pattern"]
                    assert not contradicts(glyphs[name], b"".join(map(bytes, truth)))
                    count["true_not_refuted"] += 1
                    continue
                check(stop)
                rec, = row_records(db, r["sequence"], r["sequence"])
                if closure.reason(glyphs[name], rec[1]) is None and contradicts(glyphs[name], rec[1]):
                    assert r["status"] == REFUTED
                    count["original_frozen_refutations_certified"] += 1
                    if len(jobs) < 24:
                        jobs.append((dict(tag=name, index=r["sequence"]),
                                     packed_packet(glyphs[name], rec[1], plants[name]["variant"])))
                count["wrong_checked"] += 1

        # Compare the warm-worker transport on a synthetic panel with and
        # without a certified contradiction. Use only archived negative calls.
        notes = read(PREVIOUS / "SAMPLER.json")
        old_bank = read(verified(notes["archive_arrays"], LANE1))
        rows = journal(ALT / "STAGE1_CALLS.jsonl")
        old_sheets = {tag: practice(ALT, tag)["ciphertext"]
                      for tag in ("base-8", "base-12", "V1-low", "V1-high")}
        for row in rows:
            if len(jobs) >= 24:
                break
            tag = row["sheet"]
            if row["kind"] != "wrong" or tag not in old_sheets or row["status"] != REFUTED:
                continue
            key = b"".join(map(bytes, old_bank[row["bank_index"]]["pattern"]))
            extended = closure.reason(old_sheets[tag], key) is None and contradicts(old_sheets[tag], key)
            if extended:
                jobs.append((dict(tag=tag, index=row["bank_index"]),
                             packed_packet(old_sheets[tag], key, row["variant"])))
            if len(jobs) >= 24:
                break
        assert jobs and count["original_frozen_refutations_certified"] > 0
    finally:
        sys.path.remove(str(LANE1 / "scripts"))
    with component_pool(archive, "component-audit", workers=1) as pool:
        verdicts = run_all(pool, jobs, stop)
    assert all(r["status"] == REFUTED and r["reason"] == REASON for r in verdicts)
    checkpoint("COMPONENT_AUDIT", status="PASS", controls=dict(count),
               archived_transport_matches=len(verdicts),
               archive_logic="jc1962_model.JointSeparator.add_sites at-most-one and site offsets",
               freeze=freeze["bank"], worker=pin(ROOT / "scripts/ctr2129_component_worker.py"),
               worker_cpu_s=sum(r["cpu_s"] for r in verdicts), controller_cpu_s=measure()-started)


def component_pool(archive, label, workers=2):
    from contextlib import contextmanager
    import eb2125_pool as base_pool

    @contextmanager
    def run():
        with patch.multiple(base_pool, WORK=WORK, WORKERS=workers,
                            RangeProcess=protocol.FastRangeProcess):
            process = protocol.WarmPool(archive, label, "ctr2129_component_worker.py")
            try:
                yield process
            finally:
                process.close()
    return run()


if __name__ == "__main__":
    from ctr2129_protocol import environment

    environment()
    certify()
