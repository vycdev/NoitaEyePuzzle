"""Recover only the already-opened practice answers and archived certificates."""
from pathlib import Path

from ds1484_packets import decrypt, replay
from sc1409_replay_io import pin, read, text_hash, verify, write

DEV_SOURCE = Path("results/pass716to38_1436_20261118/STAGE0_PRACTICE.json")
OPENED_SOURCE = Path("results/freshgate38_1438_20261118/GENERATION_FREEZE.json")


def answer(label, case):
    if label.startswith("dev_"):
        item = read(DEV_SOURCE)["cases"][label.removeprefix("dev_")]["witness"]
        record = read(verify(item)["path"])
        key = dict(record.get("key", record), plaintext=record["plaintext"])
        origin = dict(witness=item, receipt=pin(DEV_SOURCE))
    else:
        assert label.startswith("opened_")
        from lf1458_family import make_context

        item = next(row for row in read(OPENED_SOURCE)["cases"]
                    if row["case"] == label.removeprefix("opened_"))
        key, rejected = make_context(case.readers)["keygen"](item["key_seed"], case.n)
        key["plaintext"] = decrypt(case.ciphertext, key["q"], key["T"], case.readers, case.crib)
        origin = dict(key_seed=item["key_seed"], rejected_rows=rejected, receipt=pin(OPENED_SOURCE))
    key = {name: key[name] for name in ("q", "T", "plaintext")}
    assert len(replay(case.packet(), key)) == 1027
    return key, dict(origin, text_sha256=text_hash(key["plaintext"]), messages=9)


def archive1485(label, receipts, historical):
    for index in range(1, 6):
        row = read(receipts / f"PANEL_{index}_SEAL.json")["cases"].get(label)
        if row is not None:
            source = row["decision"]["source"]
            files = source["files"]
            if not files:
                return None
            return dict(step=1485, path=historical(files[1]), metadata=historical(files[0]),
                        available=source["available"])
    raise KeyError(label)


def controls(entries, work, opened, dev, textfirst, typeprobe, load_case, historical):
    checks = {}
    for label in opened + dev:
        entry = entries[label]
        key, origin = answer(label, load_case(entry["clause"]["path"]))
        path = work / "answers" / f"{label}.json"
        write(path, key)
        checks[label] = dict(entry, answer=pin(path), answer_origin=origin, archived_outputs=[])

    for label in ("opened_en1", "dev_EN_a"):
        item = archive1485(label, textfirst, historical)
        assert item["available"] >= 25
        checks[label]["archived_outputs"].append(dict(item, sample=25))
    sealed = read(typeprobe / "STAGE1_dev_EN_a_SEALED.json")["rows"]["B"]
    item = historical(sealed["output"])
    checks["dev_EN_a"]["archived_outputs"].append(dict(step=1488, path=item, sample=50))
    return checks
