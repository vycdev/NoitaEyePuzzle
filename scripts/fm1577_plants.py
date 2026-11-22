"""Copy the frozen controls and generate evaluator-only practice keys."""
from collections import Counter
from random import Random
import shutil

from fm1577_common import (GIB, LENGTHS, NULL_SEEDS, OUT, ROOT, SEEDS, WORK, awake, draw_row,
                          encrypt, read, replay, return_counts, utc, write)
from sc1409_replay_io import pin

CK = ROOT / "generated/ck1571"
NV = ROOT / "generated/nv1574"
CERT = ROOT / "results/compact83_1571_20261121/CERT_29-en-full-compact_1.json"


def shuffled(cipher, limits, seed):
    rng = Random(seed)
    result = []
    for body, limit in zip(cipher, limits, strict=True):
        suffix = body[limit:]
        # Match step 1571's contiguous-opening mask and avoid introducing an
        # adjacent equality where the parent had none.
        preserve_no_repeat = all(x != y for x, y in zip(body, body[1:]))
        for _ in range(10_000):
            rng.shuffle(suffix)
            candidate = body[:limit] + suffix
            if candidate != body and (not preserve_no_repeat
                                      or all(x != y for x, y in zip(candidate, candidate[1:]))):
                assert Counter(candidate) == Counter(body)
                result.append(candidate)
                break
        else:
            raise AssertionError("No suffix permutation under the frozen shuffle rule")
    return result


def stage0():
    free = shutil.disk_usage(WORK).free
    start = read(OUT / "START.json")
    begin = awake()
    assert free >= 6 * GIB and begin < start["start_awake"] + start["hard_awake_seconds"]
    pins = []

    def copy(source, destination):
        shutil.copyfile(source, destination)
        original, local = (pin(p.relative_to(ROOT)) for p in (source, destination))
        assert (original["bytes"], original["sha256"]) == (local["bytes"], local["sha256"])
        pins.append(dict(source=original, local=local))
        return read(destination)

    def save(path, data):
        write(path, data)
        pins.append(dict(local=pin(path.relative_to(ROOT))))

    layouts = {}
    for lang in ("en", "fi"):
        name = f"29-{lang}"
        packet = copy(CK / "inputs" / f"{name}-full.json", WORK / "inputs" / f"l1249-{lang}-full.json")
        answer = copy(CK / "answers" / f"{name}.json", WORK / "answers" / f"l1249-{lang}.json")
        assert packet["n"] == 29 and packet["a"] == 27
        assert packet["sites"] == [29 * x // 27 for x in range(27)]
        assert tuple(map(len, packet["ciphertext"])) == LENGTHS
        assert packet["crib"] == answer["plaintext"]
        assert replay(packet, answer, "L1249") == 9
        layouts[lang] = packet
    copy(CK / "inputs/29-en-full.root.json", WORK / "inputs/l1249-en-full.root.json")
    frozen = copy(CERT, OUT / "CERT_L1249-frozen.json")
    assert replay(layouts["en"], frozen["witness"], "L1249") == 9
    split = copy(NV / "inputs/29-en-7_8.json", WORK / "inputs/l1249-en-step1574-split.json")
    assert layouts["en"]["ciphertext"] == split["ciphertext"]
    limits = [sum(x is not None for x in body) for body in split["crib"]]
    assert sum(limits) == 899
    for body, full, limit in zip(split["crib"], layouts["en"]["crib"], limits, strict=True):
        assert body == full[:limit] + [None] * (len(full) - limit)

    plants = []
    for law, seeds in SEEDS.items():
        for lang, seed in seeds.items():
            base = layouts[lang]
            text, n, a, sites = (base[field] for field in ("crib", "n", "a", "sites"))
            rng = Random(seed)
            name = f"{law}-{lang}"
            q = rng.sample(range(n), n)
            rows = [draw_row(rng, n, law) for _ in range(a)]
            cipher = encrypt(text, q, rows, sites)
            key = dict(q=q, T=rows, plaintext=text, seed=seed, law=law)
            packet = dict(n=n, a=a, sites=sites, names=[], moves=[], ciphertext=cipher, crib=text,
                          lm="-", source_model="-")
            assert replay(packet, key, law) == 9
            save(WORK / "answers" / f"{name}.json", key)
            save(WORK / "inputs" / f"{name}-full.json", packet)
            masked = [body[:limit] + [None] * (len(body) - limit)
                      for body, limit in zip(text, limits, strict=True)]
            partial = packet | {"crib": masked}
            assert replay(partial, key, law) == 9
            save(WORK / "inputs" / f"{name}-partial.json", partial)
            null = shuffled(cipher, limits, NULL_SEEDS[law][lang])
            save(WORK / "inputs" / f"{name}-null.json", packet | {"ciphertext": null})
            plants.append(dict(law=law, language=lang, seed=seed,
                               moved=[sum(i != src for i, src in enumerate(row)) for row in rows],
                               adjacent_repeats=sum(x == y for body in cipher for x, y in zip(body, body[1:])),
                               returns=return_counts(cipher), reencrypted=9, roundtrip_characters=1027))
    write(OUT / "STAGE0.json", dict(status="PASS", started_utc=start["start_utc"], utc=utc(),
                                   awake_seconds=awake() - start["start_awake"],
                                   stage_seconds=awake() - begin, disk_free=free, eye_published_count=138,
                                   frozen_replayed_messages=9, crib_limits=limits, plants=plants,
                                   null_seeds=NULL_SEEDS, pins=pins))
    print("Stage 0 passed. Return counts:", [(p["law"], p["language"], p["returns"]["count"])
                                           for p in plants], flush=True)


if __name__ == "__main__":
    stage0()
