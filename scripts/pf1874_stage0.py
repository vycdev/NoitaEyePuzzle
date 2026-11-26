"""Reproduce the archived puzzle score and establish the scope of the follow-up."""

import csv
import re
from hashlib import sha256
from unittest.mock import patch

from fd1847_setup import CSV, digest, git, pin
from pf1874_runtime import OUT, check, checkpoint, load, save, cpu_limit

PARENT = "387e41fbe17884886029f6533f65afca597809b9"
ARCH = "results/exploreye2_1872_20261126/xe1872_"
F1850 = "results/forkdrift3_1850_20261126/"
F1848 = "results/forkdrift2_1848_20261126/"
F1847 = "results/forkdrift_1847_20261126/"
CURVE = "results/postdiv_1272_20261110/CURVE.csv"
OLD_TIES = "results/postdivtext_1274_20261110/TIES.json"
TRIM = "results/commtrim_1761_20261125/STAGE3.json"
BASE = "02729e4e5"


def eye_packet(revision, info, geometry):
    assert git("rev-parse", f"{revision}:{info['path']}").decode().strip() == info["git_blob"]
    raw = git("show", f"{revision}:{info['path']}")
    assert sha256(raw).hexdigest() == info["sha256"]
    messages = sorted(load_json(raw)["messages"].items(), key=lambda item: item[1]["engine_id"])
    assert [name for name, _ in messages] == geometry["names"]
    bodies = [message["values"][1:] for _, message in messages]
    assert list(map(len, bodies)) == geometry["frame"]["lengths"]
    assert digest(bodies) == geometry["body_sha256"]
    return bodies


def load_json(data):
    import json
    return json.loads(data)


def main():
    cpu_limit()
    checkpoint("replay_start", 0)
    assert not (OUT / "STAGE0.json").exists()
    from xe1872_replay import replay_fork
    from xe1872_scoring import fork_design, score_eye

    git("merge-base", "--is-ancestor", PARENT, "HEAD")
    old_freeze = load(ARCH + "freeze.json")
    freeze_pin = pin(ARCH + "freeze.json", PARENT)
    pins = []
    for row in old_freeze["hashes"]:
        path = row["path"]
        if path.startswith(("scripts/", F1848, F1850)) or path == ARCH + "replay_fork.json":
            assert pin(path, PARENT) == row, path
            pins.append(row)
    for path in (F1850 + "PILOT.json", F1847 + "PILOT.json", F1847 + "DEVELOPMENT.json",
                 CURVE, OLD_TIES, TRIM, ARCH + "eye_forkdrift.json",
                 "scripts/fd1850_sources.py", "scripts/fd1848_sources.py"):
        pins.append(pin(path, BASE))
    csv_pin = pin(CSV, PARENT)
    csv_parent = next(row for row in load(F1850 + "STAGE0.json")["tracked_pins"] if row["path"] == CSV)
    assert csv_pin == csv_parent
    inputs = old_freeze["eye_input"]
    assert pin(inputs["path"], PARENT)["sha256"] == inputs["sha256"]

    _, geometry, design = fork_design()
    with patch("xe1872_replay.check_time", lambda: check(0)):
        practice = replay_fork()
    assert practice == load(ARCH + "replay_fork.json")["rows"]
    check(0)
    bodies = eye_packet(PARENT, inputs, geometry)
    observed = score_eye("forkdrift", bodies, None)
    assert observed == load(ARCH + "eye_forkdrift.json")["result"]
    assert (observed["score"], observed["critical_count"], observed["tail"]) == (34, 31, .003)

    # These are already published comparison counts. No late Eye score runs here.
    with open(CURVE, newline="") as stream:
        old_rows = [r for r in csv.DictReader(stream) if 25 <= int(r["d"]) <= 48]
    assert len(old_rows) == 24
    late = {column: sum(int(r[column]) for r in old_rows)
            for column in ("raw_agreements", "raw_opportunities", "dedup_agreements", "dedup_opportunities")}
    query = r"post.fork|aligned post.divergence|FORKDRIFT|postfork|PDTIES"
    paths = ["notes/IDEAS.md", "notes/EYE_FACTS.md", "notes/POSTDIV_20261110.md",
             "notes/POSTDIVTEXT_20261110.md", "notes/PDTIES_20261111.md",
             "notes/FORKDRIFT_20261126.md", "notes/FORKDRIFT2_20261126.md",
             "notes/FORKDRIFT3_20261126.md", "notes/EXPLOREYE2_20261126.md"]
    ledger = {path: len(re.findall(query, open(path).read(), flags=re.I)) for path in paths}
    audit = dict(
        paths=ledger, archived_late=dict(step=1272, curve=CURVE, clocks=[25, 48], **late),
        archived_ties=dict(
            steps=[1274, 1306], prior_robust_nonredundant_range=[.308, .329],
            with_W16=[.193, .203], existing_hard_pairs=17, added_hard_pairs=0,
            matched_current_early_narrow_step=1850, matched_early_free_masked_step=1847,
            notes="Step 1850 has exact sibling-cell counts through clock 24 for L1249 and W4. "
                  "Step 1847 has per-clock masked free counts through clock 30. "
                  "The older full-tail studies use different reader/source priors. Only the new band "
                  "25–48 of the current unmasked rule gets a new precision measurement."),
        disposition="The 1272 full-tail ledger already read agreement at clocks 25–48. "
                    "Copy its result and omit a new Eye A reading under the duplicate rule. "
                    "Keep the A geometry and practice power audit, the new B likelihood behind its bar, "
                    "and the remaining tie work.")
    save("STAGE0.json", dict(status="EXACT", freeze=PARENT, freeze_pin=freeze_pin, design=design.design_receipt,
                             historical_pins=pins, eye_inputs=[inputs, csv_pin], eye_replay=observed,
                             practice_replays=practice, ledger=audit))
    checkpoint("replay_complete", 0, historical_practice=len(practice), old_eye_score_replays=1,
               new_eye_scores=0)


if __name__ == "__main__":
    main()
