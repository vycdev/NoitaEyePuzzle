"""Audit the highest scorers and singleton readings after selection is sealed."""

from fm1577_common import ROOT, awake, decrypt, read, write
from ore1638_search import native_records, witness
from s770_1650_panel import grade
from s770_1650_run import OUT, STOP, WORK, pin, stage


def diagnostic(group, truth):
    request = read(WORK / "tmp" / f"{group}-query-input.json")
    data = read(WORK / "tmp" / f"{group}-query-output.json")
    if data["status"] != "COMPLETE":
        return None
    certificate = data["profiles"]["5"]["best"]
    kind = "highest five-gram scorer"
    n = data["sweep"]["distinct_texts"]
    packet, key, fixed, weak = (request[name] for name in ("packet", "key", "fixed", "weak"))
    if n == 1:
        hits = ROOT / data["streams"][0]["path"]
        records = native_records(hits, packet["n"])
        try:
            letter, row, weak_text = next(records)
        finally:
            records.close()
        certificate = witness(key, fixed, weak, letter, row, weak_text)
        text = decrypt(packet["ciphertext"], certificate["q"], certificate["T"], packet["sites"])
        assert text is not None and text[weak] == weak_text
        certificate["plaintext"] = text
        kind = "sole legal pool reading"
    if certificate is None:
        return None
    path = WORK / "keys" / f"{group}-diagnostic.json"
    write(path, certificate)
    assert awake() < STOP
    return dict(kind=kind, key=pin(path), grade=grade(packet, truth, certificate))


def audit():
    opened = read(OUT / "OPENED.json")
    # The opened answer was already used in Stage 2. Its independent grade
    # is in OPENED.json, so retain the published key without reopening it.
    archived = {}
    for body in opened["highest_unselected"]:
        group = f"opened-en0-b{body}"
        result = read(WORK / "tmp" / f"{group}-query-output.json")
        candidate = result["profiles"]["5"]["best"]
        if candidate is not None:
            path = WORK / "keys" / f"{group}-diagnostic.json"
            write(path, candidate)
            archived[body] = pin(path)
    seal = read(OUT / "FRESH_SEAL.json")
    fresh = {}
    for label, row in seal["outcomes"].items():
        if not row["pool_ran"] or label.endswith("-shuffle"):
            continue
        truth = read(WORK / "keys" / f"{label}-planted.json")
        group = f"{label}-b{row['weak_body_one_based']}"
        fresh[label] = diagnostic(group, truth)
    write(OUT / "DIAGNOSTICS.json", dict(opened_highest_keys=archived, fresh=fresh))


if __name__ == "__main__":
    with stage("post-seal reading audit"):
        audit()
