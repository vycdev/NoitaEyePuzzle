"""Prepare the exact allowlisted practice packets and verify the open replay pins."""
import hashlib
from collections import Counter
from pathlib import Path
import shutil
import sys

from fm1577_common import GIB, LENGTHS, NULL_SEEDS, ROOT, awake, read, replay, utc, write
from fm1577_plants import shuffled

OUT = ROOT / "results/cribfirst29_1583_20261122"
WORK = ROOT / "generated/cf1583"
LADDER = (1027, 899, 770, 640, 512, 400)
DEV_SOURCE = ROOT.parent / "NoitaEyePuzzle-lane3/generated/gp1581/development"
DEV_TAGS = {"dev-en": "W4-29-ENdev-floor", "dev-fi": "W4-29-FIdev-floor"}


def pin(path):
    data = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    row = dict(utc=utc(), awake_seconds=elapsed, remaining_seconds=10800-elapsed, **fields)
    write(OUT / (name + ".json"), row)
    print(name, fields.get("status"), round(elapsed, 2), flush=True)
    return row


def cuts_of(crib):
    cuts = [body.index(None) if None in body else len(body) for body in crib]
    assert all(all(x is None for x in body[cut:]) for body, cut in zip(crib, cuts, strict=True))
    return cuts


def mask(plain, cuts):
    return [body[:cut] + [None]*(len(body)-cut) for body, cut in zip(plain, cuts, strict=True)]


def shape(packet):
    assert packet["n"] == 29 and packet["a"] == 27
    assert packet["sites"] == [29*x//27 for x in range(27)]
    assert tuple(map(len, packet["ciphertext"])) == LENGTHS


def matched(plant, control, cuts):
    for left, right, cut in zip(plant["ciphertext"], control["ciphertext"], cuts, strict=True):
        assert left[:cut] == right[:cut]
        assert Counter(left[cut:]) == Counter(right[cut:]) and left[cut:] != right[cut:]


def prepare():
    prior = ROOT / "results/w4decode29_1579_20261122/STAGE0.json"
    gate = ROOT / "results/w4gatepack_1581_20261122/STAGE1.json"
    old = read(prior)
    opened = read(gate)
    assert old["status"] == opened["status"] == "PASS"
    old_pins = {Path(p["local"]["path"]).name: p["local"] for p in old["pins"]
                if "/answers/" not in p["local"]["path"]}
    sources = [pin(prior), pin(gate)]
    copies, products = [], []

    def copy(source, folder, name=None, expected=None):
        assert source.is_file()
        target = WORK / folder / (name or source.name)
        original = pin(source)
        if expected:
            assert (original["sha256"], original["bytes"]) == (expected["sha256"], expected["bytes"])
        shutil.copyfile(source, target)
        local = pin(target)
        assert local["sha256"] == original["sha256"]
        copies.append(dict(source=original, local=local))
        return read(target)

    def old_copy(name, target="pins", source="inputs", rename=None):
        return copy(ROOT / "generated/wd1579" / source / name, target, rename, old_pins[name])

    def save(name, packet):
        shape(packet)
        path = WORK / "inputs" / (name + ".json")
        write(path, packet)
        products.append(pin(path))

    reference = old_copy("step1574-mask-reference.json")
    cuts = cuts_of(reference["crib"])
    masks = opened["masks"]
    assert tuple(map(int, masks)) == LADDER
    assert masks["899"] == cuts == old["cuts_899"]
    portions = [divmod(7*length, 8) for length in LENGTHS]
    last_eighth = [whole for whole, _ in portions]
    order = sorted(range(len(LENGTHS)), key=lambda j: (-portions[j][1], j))
    for j in order[:round(7*sum(LENGTHS)/8)-sum(last_eighth)]:
        last_eighth[j] += 1
    assert cuts == last_eighth
    last = LENGTHS
    for rung in LADDER:
        row = masks[str(rung)]
        assert sum(row) == rung and all(0 < c <= p for c, p in zip(row, last, strict=True))
        last = row
    write(WORK / "pins/open_masks.json", masks)
    products.append(pin(WORK / "pins/open_masks.json"))

    replays = {}
    for lang in ("en", "fi"):
        stem = f"W4-{lang}"
        full = old_copy(stem + "-full.json", "answers")
        shape(full)
        assert not full["names"] and not full["moves"]
        partial = old_copy(stem + "-partial.json")
        assert full | {"crib": mask(full["crib"], cuts)} == partial
        save(f"1577-{lang}-899", partial)
        if lang == "en":
            cert = old_copy("CERT_W4-en-full.json", source="outputs")
            assert cert["plaintext"] == full["crib"]
            replays["1577-en"] = replay(full, cert, "W4")
            assert replays["1577-en"] == 9
            old770 = old_copy("W4-en-770.json")
            assert old770 == full | {"crib": mask(full["crib"], masks["770"])}
            save("1577-en-770", old770)
            parent = old_copy("W4-en-null-parent.json")
            control = old_copy("W4-en-null899.json")
            assert parent | {"crib": mask(full["crib"], cuts)} == control
            matched(partial, control, cuts)
            save("1577-en-shuffle-899", control)
        else:
            save("1577-fi-770", full | {"crib": mask(full["crib"], masks["770"])})
            control = partial | {"ciphertext": shuffled(partial["ciphertext"], cuts, NULL_SEEDS["W4"]["fi"])}
            matched(partial, control, cuts)
            save("1577-fi-shuffle-899", control)

    for short, tag in DEV_TAGS.items():
        def dev_copy(item, answer=False):
            suffix = ".answer.json" if answer else ".json"
            record = opened["answers" if answer else "packets"][item]
            assert record["path"] == "generated/gp1581/development/" + item + suffix
            return copy(DEV_SOURCE / (item + suffix), "answers" if answer else "pins",
                        f"{short}.answer.json" if answer else None, record)

        plant = dev_copy(tag)
        control = dev_copy(tag + "-shuffle")
        answer = dev_copy(tag, answer=True)
        for packet in (plant, control):
            shape(packet)
            assert packet["known_letter_masks"] == masks
            assert packet["law"] == "W4" and not packet["copy_ties"]
        assert plant["sites"] == control["sites"] == answer["sites"]
        matched(plant, control, cuts)
        plain = answer["plaintext"]

        def puzzle(payload, crib):
            fields = ("n", "a", "sites", "ciphertext")
            return {k: payload[k] for k in fields} | dict(names=[], moves=[], crib=crib,
                                                         lm="-", source_model="-")

        replays[short] = replay(puzzle(plant, plain), answer, "W4")
        assert replays[short] == 9
        for rung in LADDER:
            crib = mask(plain, masks[str(rung)])
            if rung < 1027:
                save(f"{short}-{rung}", puzzle(plant, crib))
                save(f"{short}-shuffle-{rung}", puzzle(control, crib))

    checkpoint("STAGE0", status="PASS", copied=copies, receipt_sources=sources,
               splits=products, masks=masks, replayed_messages=replays,
               regenerated_fi_shuffle_seed=NULL_SEEDS["W4"]["fi"])


if __name__ == "__main__":
    if not (OUT / "STAGE0_START.json").exists():
        checkpoint("STAGE0_START", status="RUNNING", free_disk_bytes=shutil.disk_usage(WORK).free)
    try:
        assert shutil.disk_usage(WORK).free >= 6*GIB
        prepare()
    except Exception as error:
        checkpoint("STAGE0", status="STAGE0-FAIL", reason=repr(error))
        raise
