"""Recount all bank invariants, score both selectors and show the closest controls."""

import math
import random

from decoys import GENERATED, LENGTHS, RESULTS, write_json
from verify_main import PositionalModel, counts, digest, load, parse, replay_window


def main():
    primary = load(RESULTS / "paired.json")
    receipt = load(RESULTS / "uniform_banks.json")
    bulk = GENERATED / "uniform_banks.json"
    assert digest(bulk) == receipt["bank_data_sha256"]
    banks = load(bulk)
    audit = {}
    for language, data in banks.items():
        runes, _ = parse(language)
        occupied = [set() for _ in runes[25:]]
        for row in primary["books"][language]["rows"]:
            for rune, start, width in row["offsets"]:
                occupied[rune].update(range(start, start + width))
        record = receipt["batches"][language]
        rng = random.Random(record["seeds"]["source"])
        models = {n: PositionalModel(runes[:25], n) for n in (3, 4)}
        outcomes = {str(n): {"joint": 0, "assembled": 0} for n in (2, 3)}
        checks = 0
        max_error = 0.0
        for row, expected in zip(data, record["packets"]):
            original = row["original"]
            for source, width, offset in zip(original, LENGTHS, row["offsets"]):
                rune, start, size = replay_window(runes[25:], occupied, width, rng)
                assert [rune, start, size] == offset
                assert source == runes[rune + 25][start : start + size]
            for order, control in row["controls"].items():
                order_number = int(order)
                score = models[order_number + 1].score
                scores = []
                source_scores = [score(source) for source in original]
                truth = math.fsum(source_scores)
                references = [[counts(body, size) for size in range(1, order_number + 1)] for body in original]
                for packet, attempts in zip(control["bank"], control["attempts"]):
                    for i, (src, decoy, attempt) in enumerate(zip(original, packet, attempts)):
                        boundary = order_number - 1
                        assert len(src) == len(decoy)
                        assert src[:boundary] == decoy[:boundary] and src[-boundary:] == decoy[-boundary:]
                        assert references[i] == [counts(decoy, size) for size in range(1, order_number + 1)]
                        assert (src != decoy) == (attempt is not None)
                        checks += 1
                    scores.append([score(body) for body in packet])
                selection = expected["controls"][order]
                joint = max(map(math.fsum, scores))
                assert abs(joint - math.fsum(scores[selection["joint_slot"]])) < 1e-10
                best_bodies = list(map(max, zip(*scores)))
                assert all(abs(best - scores[slot][i]) < 1e-10 for i, (best, slot) in enumerate(zip(
                    best_bodies, selection["body_slots"]
                )))
                for label, margin in (("joint", truth - joint), ("assembled", truth - math.fsum(best_bodies))):
                    max_error = max(max_error, abs(margin - selection[f"{label}_margin"]))
                    outcomes[order][label] += margin > 1e-10
                first_changes = sum(sum(a != b for a, b in zip(src, decoy)) for src, decoy in zip(
                    original, control["bank"][0]
                ))
                assert first_changes == selection["first_changes"]
        assert max_error < 1e-10
        for order, summary in record["summary"].items():
            idx = summary["most_competitive"]
            row = data[idx]
            control = row["controls"][order]["bank"]
            selected = record["packets"][idx]["controls"][order]["body_slots"]
            print(f"{language}, order-{order} matched, packet {idx + 1}, original / selected control")
            for i, slot in enumerate(selected):
                print(row["original"][i])
                print(control[slot][i])
            assert outcomes[order] == {label: summary[label]["wins"] for label in outcomes[order]}
        audit[language] = dict(body_invariant_checks=checks, max_packet_margin_error_nats=max_error, wins=outcomes)
    write_json(RESULTS / "banks_replay.json", audit)


if __name__ == "__main__":
    main()
