"""Pin the published synthetic practice packets and replay the earlier witnesses."""
from collections import Counter
import shutil

from fm1577_common import LENGTHS, OUT as PREVIOUS, ROOT, SEEDS, WORK as SOURCE, awake, read, replay, utc, write
from sc1409_replay_io import pin

WORK = ROOT / "generated/wd1579"
OUT = ROOT / "results/w4decode29_1579_20261122"


def local_pin(path):
    return pin(path.relative_to(ROOT))


def copy(source, target, pins):
    shutil.copyfile(source, target)
    original, local = local_pin(source), local_pin(target)
    assert (original["bytes"], original["sha256"]) == (local["bytes"], local["sha256"])
    pins.append(dict(source=original, local=local))
    return read(target)


def prefix_packet(packet, cuts):
    return packet | {"crib": [body[:cut] + [None] * (len(body) - cut)
                             for body, cut in zip(packet["crib"], cuts, strict=True)]}


def main():
    start = read(OUT / "START.json")
    began = awake()
    assert began - start["start_awake"] < start["hard_awake_seconds"]
    assert shutil.disk_usage(WORK).free >= 6 * (1 << 30)
    pins, plants = [], {}
    split = copy(SOURCE / "inputs/l1249-en-step1574-split.json",
                 WORK / "inputs/step1574-mask-reference.json", pins)
    cuts = [sum(x is not None for x in body) for body in split["crib"]]
    assert sum(cuts) == 899
    for law in ("W4", "W8"):
        for lang in ("en", "fi"):
            name = f"{law}-{lang}"
            answer = copy(SOURCE / f"answers/{name}.json", WORK / f"answers/{name}.json", pins)
            full = copy(SOURCE / f"inputs/{name}-full.json", WORK / f"inputs/{name}-full.json", pins)
            partial = copy(SOURCE / f"inputs/{name}-partial.json",
                           WORK / f"inputs/{name}-partial.json", pins)
            assert full["n"] == 29 and full["a"] == 27
            assert full["sites"] == [29 * x // 27 for x in range(27)]
            assert tuple(map(len, full["ciphertext"])) == LENGTHS
            assert full["crib"] == answer["plaintext"] and answer["seed"] == SEEDS[law][lang]
            assert prefix_packet(full, cuts) == partial
            stage = dict(seed=answer["seed"], plant_messages=replay(full, answer, law))
            if law == "W4":
                source = PREVIOUS / f"CERT_{name}-full.json"
                certificate = copy(source, WORK / "outputs" / source.name, pins)
                stage["replayed_1577_messages"] = replay(full, certificate, law)
                assert stage["replayed_1577_messages"] == 9
            plants[name] = stage

    full = read(WORK / "inputs/W4-en-full.json")
    partial = read(WORK / "inputs/W4-en-partial.json")
    null = copy(SOURCE / "inputs/W4-en-null.json", WORK / "inputs/W4-en-null-parent.json", pins)
    assert null["crib"] == full["crib"]
    for real, shuffled, cut in zip(full["ciphertext"], null["ciphertext"], cuts, strict=True):
        assert real[:cut] == shuffled[:cut] and Counter(real[cut:]) == Counter(shuffled[cut:])
        assert real[cut:] != shuffled[cut:]
    null = partial | {"ciphertext": null["ciphertext"]}
    quarter_cuts = [round(len(body) * .75) for body in full["crib"]]
    assert sum(quarter_cuts) == 770
    for name, packet in (("W4-en-null899", null), ("W4-en-770", prefix_packet(full, quarter_cuts))):
        target = WORK / "inputs" / f"{name}.json"
        write(target, packet)
        pins.append(dict(local=local_pin(target)))
    write(OUT / "STAGE0.json", dict(status="PASS", started_utc=utc(),
                                   checked_at_awake_seconds=began-start["start_awake"],
                                   awake_seconds=awake()-start["start_awake"],
                                   cuts_899=cuts, cuts_770=quarter_cuts, plants=plants, pins=pins))
    print("Stage 0 passed. Both W4 certificates replayed nine messages.", flush=True)


if __name__ == "__main__":
    main()
