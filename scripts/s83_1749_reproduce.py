"""Reproduce published practice-packet hashes from the retained sources and seeds."""
import sys
from tempfile import TemporaryDirectory
from pathlib import Path

from ft1578_runtime import environment, read
from nj1606_common import mask
from s83_1739_panel import MATCH, PLANTS
from s83_1749_checks import OUT, WORK
from s83_1749_inputs import cuts, locked_write, make_plant, make_shuffle, packet_pair
from se1731_grade import open_answer
from se1731_panel import checked, confirm_pushed


def compare(actual, expected):
    for key, row in actual.items():
        if key == "proposal_signature":
            assert row == expected[key]
        else:
            assert row["sha256"] == expected[key]["sha256"] and row["bytes"] == expected[key]["bytes"]


def opened(rule, directory):
    intake = read(OUT / "OPENED_INPUTS.json")
    bracket = read(OUT / "BRACKET.json")
    for lang, seed in intake["seeds"].items():
        packet, answer = make_plant(lang, rule["books"][lang], seed)
        expected_answer = intake["answers"][lang]
        spec = locked_write(directory / f"{lang}.answer.json", answer)
        assert spec["sha256"] == expected_answer["sha256"]
        for count, expected in intake["inputs"][lang].items():
            masked = mask(packet, cuts(int(count)))
            compare(packet_pair(lang + count, masked, directory, int(count)), expected)
    control = bracket["shuffle"]
    if control and "packet" in control:
        count = bracket["lowest_opened_pair_read"]
        packet = read(checked(intake["inputs"]["open-en"][str(count)]["packet"]))
        null, _ = make_shuffle(packet, count, intake["shuffle_seed"])
        specs = packet_pair(f"open-shuffle{count}", null, directory, count)
        if "grade" in control:
            for key in ("packet", "root"):
                assert specs[key]["sha256"] == control[key]["sha256"]
        else:
            compare(specs, control["packet"])


def sealed(rule, directory):
    assert confirm_pushed(OUT / "GRADE.json")
    intake = read(OUT / "SEALED_INPUTS.json")
    seeds = open_answer(intake["private_seed_commitment"])
    count = intake["r_star"]
    for tag in PLANTS:
        packet, answer = make_plant(tag, rule["books"][tag], seeds[tag])
        masked = mask(packet, cuts(count))
        compare(packet_pair(tag, masked, directory, count), intake["inputs"][tag])
        spec = locked_write(directory / f"{tag}.answer.json", answer)
        assert spec["sha256"] == intake["answer_commitments"][tag]["sha256"]
        for label, match in MATCH.items():
            if match == tag:
                null, changed = make_shuffle(masked, count, seeds[label])
                assert changed == intake["shuffle_changed_cells"][label]
                compare(packet_pair(label, null, directory, count), intake["inputs"][label])


if __name__ == "__main__":
    environment(WORK / "tmp")
    mode, = sys.argv[1:]
    action = {"opened": opened, "sealed": sealed}[mode]
    rule_path = OUT / "BRACKET_PROTOCOL.json"
    assert confirm_pushed(rule_path)
    with TemporaryDirectory(prefix=f"reproduced-{mode}-", dir=WORK) as directory:
        action(read(rule_path), Path(directory))
    print(f"All {mode} packet, answer and root hashes matched.")
