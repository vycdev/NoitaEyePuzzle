"""Post-run grading and independent replay of every recovered practice text."""
from cf1583_pins import OUT, WORK, pin
from fm1577_common import ROOT, read, replay, write


def truth_path(stem):
    if stem == "1577-en":
        return WORK / "pins/CERT_W4-en-full.json"
    if stem == "1577-fi":
        # The search used the masked packet. Access the answer only here,
        # after the run receipts and certificates have been sealed.
        source = ROOT / "generated/wd1579/answers/W4-fi.json"
        frozen = read(ROOT / "results/w4decode29_1579_20261122/STAGE0.json")
        expected = next(row["local"] for row in frozen["pins"]
                        if row["local"]["path"] == str(source.relative_to(ROOT)))
        assert pin(source) == expected
        copy = WORK / "answers/W4-fi.json"
        copy.write_bytes(source.read_bytes())
        return copy
    return WORK / "answers" / f"{stem}.answer.json"


def differences(first, second):
    return [[i, j, x, y]
            for i, (left, right) in enumerate(zip(first, second, strict=True), 1)
            for j, (x, y) in enumerate(zip(left, right, strict=True), 1) if x != y]


def compare(tag, case, second_tags):
    packet_path = ROOT / case["packet"]["path"]
    packet = read(packet_path)
    recovered_path = ROOT / case["completion"]["certificate"]["path"]
    recovered = read(recovered_path)["certificate"]
    reference = truth_path(tag.rsplit("-", 1)[0])
    original = read(reference)
    assert replay(packet, recovered, "W4") == replay(packet, original, "W4") == 9
    changed = differences(recovered["plaintext"], original["plaintext"])
    assert changed == case["grade"]["differences"]
    comparison = dict(tag=tag, packet=pin(packet_path), recovered_certificate=pin(recovered_path),
                      evaluator_certificate=pin(reference), exact_replay_messages=9,
                      differences=changed, distinct_equivalent_texts=bool(changed))
    if tag in second_tags:
        second = read(OUT / f"SECOND_{tag}.json")
        if second["ciphertext_equivalent"]:
            path = ROOT / second["run"]["certificate"]["path"]
            alternative = read(path)["certificate"]
            assert replay(packet, alternative, "W4") == 9
            assert differences(recovered["plaintext"], alternative["plaintext"]) == second["differences"]
            wrong = differences(alternative["plaintext"], original["plaintext"])
            withheld = case["grade"]["withheld"]
            assert all(packet["crib"][i-1][j-1] is None for i, j, _, _ in wrong)
            comparison["second_query"] = dict(certificate=pin(path), differences_from_evaluator=wrong,
                                              withheld_correct=withheld-len(wrong), withheld=withheld)
    return comparison


if __name__ == "__main__":
    result = read(OUT / "RESULT.json")
    entries = []
    for tag in result["plant_tags"]:
        case = read(OUT / f"CASE_{tag}.json")
        if case["grade"] is not None:
            entries.append(compare(tag, case, result["second_text_tags"]))
    write(OUT / "EQUIVALENCE.json", dict(status="PASS", difference_columns=[
        "message_1_based", "position_1_based", "recovered", "evaluator"], entries=entries))
