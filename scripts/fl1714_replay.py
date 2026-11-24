"""Regenerate the synthetic packets and replay the retained selected keys."""

import json
import sys

from dt1568_prepare import CONTRACT, GEOMETRY
from nj1606_common import grade, mask, protected_positions, replay, shuffle
from nj1606_prepare import cuts_for
from ss1691_packets import source_and_packet
import ss1691_packets as generator

from fl1714_runtime import OUT, ROOT, at, read, setup


def recreate(label, work, answer_spec):
    truth = read(at(answer_spec))
    geometry = read(ROOT / GEOMETRY)
    branches = read(ROOT / CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    generator.SEED = truth["seed"]
    packet, key, draw, provenance = source_and_packet(label, work, 37, geometry, branches)
    assert all(truth[field] == key[field] for field in ("q", "T", "plaintext"))
    assert json.dumps(truth["draw"], sort_keys=True) == json.dumps(draw, sort_keys=True)
    assert json.dumps(truth["provenance"], sort_keys=True) == json.dumps(provenance, sort_keys=True)
    return packet, truth


def validate_packet(full, truth, case, rung, selected=None):
    packet = read(at(case["packet"]))
    at(case["root"])
    assert json.dumps(mask(full, cuts_for(rung)), sort_keys=True) == json.dumps(packet, sort_keys=True)
    replay(packet, truth, "L1249")
    if selected:
        return grade(packet, truth, read(at(selected)), "L1249")["correct"]
    return None


def validate_shuffle(case, plant, rung):
    packet, evidence = shuffle(read(at(plant["packet"])), cuts_for(rung), protected_positions(),
                               case["shuffle"]["seed"])
    assert read(at(case["packet"])) == packet
    assert case["root"]["sha256"] == plant["root"]["sha256"]
    at(case["root"])
    assert json.dumps(case["shuffle"]["messages"], sort_keys=True) == json.dumps(evidence, sort_keys=True)


def opened():
    result = read(OUT / "fl1714_stage1.json")
    sources = read(at(result["sources"]))["works"]
    for label in ("en0", "fi0"):
        language = label[:2]
        rows = [row for name, row in result["cases"].items() if name.startswith(language + "-")]
        full, truth = recreate(label, sources[label], rows[0]["input"]["answer"])
        for row in rows:
            case, scored = row["input"], row["grade"]
            rung = sum(x is not None for body in read(at(case["packet"]))["crib"] for x in body)
            assert validate_packet(full, truth, case, rung, scored.get("selected_replay")) == (
                None if scored["grade"] is None else scored["grade"]["correct"]
            )
        if language in result["shuffles"]:
            control = result["shuffles"][language]
            validate_shuffle(control["input"], result["cases"][f'{language}-{control["rung"]}']["input"],
                             control["rung"])


def sealed():
    result = read(OUT / "fl1714_stage3.json")
    assert result["status"] in {"PASS", "DID_NOT_PASS"}, "The fresh answers are still sealed"
    manifest = read(OUT / "fl1714_SEALED_INPUTS.json")
    sources = read(at(manifest["sources"]))["works"]
    rung = manifest["supplied"]
    for label, work in sources.items():
        tag = f"fl1714_sealed-{label}-{rung}"
        case = manifest["inputs"][tag]
        full, truth = recreate(label, work, manifest["answer_commitments"][tag])
        scored = result["cases"][tag]
        assert validate_packet(full, truth, case, rung, scored.get("selected_replay")) == (
            None if scored.get("grade") is None else scored["grade"]["correct"]
        )
        validate_shuffle(manifest["inputs"][tag + "-shuffle"], case, rung)


if __name__ == "__main__":
    setup()
    {"opened": opened, "sealed": sealed}[sys.argv[1]]()
    print("Practice packet and retained replay checks passed.")
