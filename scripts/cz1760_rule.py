"""Freeze the smallest fixed symmetric trim that passes the practice controls."""

from cz1759_model import physical_windows, signature_hits
from cz1759_packets import replay
from cz1760_runtime import DEV, OUT, WORK, build_guards, checkpoint, packet_file, pin, read, remaining, setup, worker, write

DEVELOPMENT = ("9-en0", "9-en1", "9-fi0", "9-fi1", "9-en0-near", "9-en1-far", "9-fi0-near", "9-fi1-far")
TINY = ("tiny-5", "tiny-6", "tiny-7", "7-known")
RULE_PATH = OUT / "RULE.json"


def trim(windows, amount):
    """Return the inner span of each hit, dropping empty spans."""
    return [(i, s + amount, j, t + amount, width - 2 * amount)
            for i, s, j, t, width in windows if width > 2 * amount]


def frozen_trim(windows):
    return trim(windows, read(RULE_PATH)["trim_each_end"])


def freeze():
    setup()
    remaining()
    checkpoint("STAGE0_START", status="RUNNING")
    records = {}
    for label in DEVELOPMENT + TINY:
        files = {part: packet_file(label, part, DEV) for part in ("packet", "key", "windows")}
        packet, key, windows = (read(path) for path in files.values())
        detected = signature_hits(packet["ciphertext"])
        if isinstance(windows, dict):
            assert [list(w) for w in detected] == windows["detected"]
        true_windows = windows["planted"] if isinstance(windows, dict) else windows
        kind = label.rsplit("-", 1)[-1] if label.endswith(("-near", "-far")) else "plant"
        replay(packet, key, kind)
        assert not physical_windows(packet, key, true_windows)
        records[label] = (packet, key, detected, files)

    scan = []
    for amount in range(max(w[-1] for label in DEVELOPMENT for w in records[label][2]) // 2 + 2):
        cases = []
        for label in DEVELOPMENT:
            packet, key, detected, _ = records[label]
            trimmed = trim(detected, amount)
            cases.append(dict(label=label, maximal_hits=len(detected),
                              original_glyphs=sum(w[-1] for w in detected),
                              retained_glyphs=sum(w[-1] for w in trimmed),
                              conflicting_hits=len(physical_windows(packet, key, trimmed))))
        original = sum(row["original_glyphs"] for row in cases)
        retained = sum(row["retained_glyphs"] for row in cases)
        scan.append(dict(trim=amount, original_glyphs=original, retained_glyphs=retained, cases=cases))
        if retained * 2 < original:
            checkpoint("STAGE0", status="FAIL", scan=scan)
            return
        if not any(row["conflicting_hits"] for row in cases):
            break
    else:
        raise AssertionError("The empty trim should have reached the retention floor")

    build_guards()
    controls = []
    for label in TINY:
        packet, key, detected, files = records[label]
        trimmed = trim(detected, amount)
        assert not physical_windows(packet, key, trimmed)
        out = packet_file(label, "trimmed")
        write(out, trimmed)
        solved, timing = worker(f"{label}-development-membership", "membership",
                                files["packet"], out, files["key"])
        assert solved and all(arm["admitted"] for arm in solved.values())
        controls.append(dict(label=label, detections=len(detected), retained=len(trimmed),
                             worker=timing, check=solved, files=[pin(p) for p in files.values()]))
    for label in DEVELOPMENT:
        write(packet_file(label, "development-trimmed"), trim(records[label][2], amount))
    write(RULE_PATH, dict(trim_each_end=amount, applies_to_all_deck_sizes=True,
                          rule="Remove this many glyphs from each end of every maximal Core751 hit. "
                               "Drop the hit if no glyphs remain.",
                          selection="Smallest fixed symmetric amount in glyphs passing all eight "
                                    "development keys, using generating keys only to grade candidate "
                                    "amounts. Application uses detected ciphertext offsets alone.",
                          development_original_glyphs=original, development_retained_glyphs=retained,
                          cases=len(DEVELOPMENT)))
    checkpoint("STAGE0", status="PASS", scan=scan, tiny_controls=controls,
               development_inputs={label: [pin(p) for p in records[label][3].values()]
                                   for label in DEVELOPMENT},
               rule=pin(RULE_PATH))


if __name__ == "__main__":
    freeze()
