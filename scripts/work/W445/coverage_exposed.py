"""Re-fit the registered geometry on the paired exposed W445 stress tapes."""

import hashlib
import time

from balance import persist
from coverage_fit import fit_record
from make_tapes import BULK, NOTE, load, rng_for, store


SEED = "20261209:W445:coverage_exposed"


def main():
    start = time.monotonic()
    note = NOTE.read_text().split("## Follow-up 11 —", 1)[1].split("\n## ", 1)[0].strip()
    assert "no fresh calibration" in note
    assert (BULK / "coverage_capacity.json").exists()
    inputs = load(BULK / "homophone_tapes.json")
    damage = load(BULK / "omission_tapes.json")
    omission_truth = load(BULK / "omission_truth.json")
    cases = [(ticket, "homophone", tapes) for ticket, tapes in inputs.items()]
    cases += [(ticket, "omission", tapes) for ticket, tapes in damage.items()
              if omission_truth["lookup"][ticket][1] == "both"]
    rng_for(SEED, "tickets").shuffle(cases)
    views = {}
    mapping = {}
    for index, (prior, kind, tapes) in enumerate(cases):
        ticket = f"g{index:03d}"
        views[ticket] = {"bounded": kind == "omission", "tapes": tapes}
        mapping[ticket] = [prior, kind]
    path = BULK / "coverage_exposed_tapes.json"
    store(path, views)
    store(BULK / "coverage_exposed_truth.json", {
        "lookup": mapping, "protocol_sha256": hashlib.sha256(note.encode()).hexdigest(),
    })
    batch = {ticket: fit_record(view) for ticket, view in views.items()}
    digest = persist("coverage_exposed", path.read_bytes(), batch)
    print(f"{len(batch)} paired geometry fits, {sum(x['capped'] for x in batch.values())} caps, "
          f"{digest}, {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
