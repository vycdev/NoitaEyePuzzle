"""Generate nominal-length word-free W445 controls, including clustered reversals."""

import hashlib
import time

from make_tapes import A, ARMS, B, BULK, LENGTHS, NOTE, OPENING, build, load, rng_for, store


SEED = "20261209:W445:ordinal"


def reservations():
    primary = load(BULK / "main_truth.json")["editions"]
    wide = load(BULK / "exposure_truth.json")["wide"]["editions"]
    omitted = load(BULK / "omission_truth.json")["base"]["editions"]
    return {
        edition: [[rune, start, start + body["used_words"]]
                  for previous in (primary, wide, omitted) for packet in previous[edition]
                  for (rune, start, _), body in zip(packet["roots"], packet["bodies"])]
        for edition in primary
    }


def cluster_plant(bodies, truth, edition, packet):
    chart = truth["naming"]
    marker_labels = {chart[tag] for tag in A + B}
    output = []
    signs = []
    for index, tape in enumerate(bodies):
        planned_order = rng_for(SEED, "cluster", edition, packet, index).randrange(2)
        signs.append(planned_order)
        changed = tape[:]
        if planned_order:
            sites = [i for i in range(OPENING, len(tape)) if tape[i] in marker_labels]
            assert len(sites) == 2 * len(truth["bodies"][index]["marks"])
            for left, right in zip(sites[::2], sites[1::2]):
                changed[left], changed[right] = tape[right], tape[left]
        output.append(changed)
    return output, signs


def main():
    start = time.monotonic()
    note = NOTE.read_text().split("## Follow-up 6 —", 1)[1].split("\n## ", 1)[0].strip()
    assert SEED in note and "before drawing" in note
    # Earlier states are consulted only after their score seals exist.
    assert (BULK / "omission_balanced.sha256").exists()
    base, truth = build(SEED, caps=LENGTHS, reserved_extra=reservations(), letters=137)
    cases = []
    for ticket, (edition, packet, arm) in truth["lookup"].items():
        cases.append((ticket, arm, base[ticket], None))
        if arm == "plant":
            clustered, signs = cluster_plant(base[ticket], truth["editions"][edition][packet], edition, packet)
            cases.append((ticket, "cluster", clustered, signs))
    rng_for(SEED, "profiles").shuffle(cases)
    views = {}
    lookup = {}
    for index, (prior, arm, tapes, signs) in enumerate(cases):
        identifier = f"n{index:03d}"
        views[identifier] = tapes
        lookup[identifier] = [prior, arm, signs]
    store(BULK / "ordinal_tapes.json", views)
    store(BULK / "ordinal_truth.json", {
        "base": truth, "lookup": lookup, "protocol_sha256": hashlib.sha256(note.encode()).hexdigest(),
    })
    print(f"{len(views)} nominal ordinal tickets in {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
