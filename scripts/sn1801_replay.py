"""Recreate an opened 1801 draw and replay its decided practice keys."""

import sys

import lw1780_data as generator
from ft1578_runtime import ROOT, read, verify
from hw1772_packets import matched_shuffle
from se1731_panel import checked, confirm_pushed
from sn1801_panel import CUTS, OUT, SEALED, WORK, configure, draw, locked, panel
from wr1784_checks import derive, grade
from lw1780_layout import physical


def main(kind):
    configure()
    protocol_path = OUT / f"{kind}_PROTOCOL.json"
    packets_path = OUT / f"{kind}_PACKETS.json"
    protocol, seal = read(protocol_path), read(packets_path)
    assert confirm_pushed(protocol_path) == seal["protocol_commit"]
    assert confirm_pushed(packets_path)
    sources, order = protocol["sources"], protocol["order"]
    model = generator.practice(sources)
    if kind == "SEALED":
        grade_receipt = read(OUT / "STAGE2.json")
        assert grade_receipt["seed_digest_verified"] and set(order) == set(SEALED)
        for tag, revision in grade_receipt["decisions"].items():
            assert confirm_pushed(OUT / f"DECISION_{tag}.json") == revision
        # This replay never lifts permissions. An unopened panel is ineligible.
        path = WORK / "evaluator/panel-seeds.json"
        assert not locked(path)
        seeds = read(checked(seal["seed_commitment"]))
    else:
        seeds = protocol["seeds"]
    assert set(seeds) == set(order)
    packets = {}
    for tag in order:
        if tag in sources:
            packet, answer, _ = draw(model, sources[tag], seeds[tag])
            assert panel.canonical(answer) == checked(seal["answer_commitments"][tag]).read_bytes()
        else:
            packet, _ = matched_shuffle(packets[panel.source_tag(tag)], CUTS, derive(seeds[tag], "shuffle"))
            answer = None
        assert panel.canonical(packet) == checked(seal["packet_commitments"][tag]).read_bytes()
        packets[tag] = packet
        decision_path = OUT / f"DECISION_{tag}.json"
        assert confirm_pushed(decision_path)
        decision = read(decision_path)
        if decision["witness"]:
            witness = read(ROOT / verify(decision["witness"])["path"])
            replay = grade(packet, witness, answer) if answer else physical(packet, witness, frozen_law=False)
            print(tag, "exact ciphertext messages:", replay["messages"], "letters:", replay.get("correct"))
        else:
            print(tag, "pinned packet", decision["status"])


if __name__ == "__main__":
    action, = sys.argv[1:]
    assert action in {"pilot", "sealed"}
    main(action.upper())
