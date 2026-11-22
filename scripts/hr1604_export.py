"""Export prefix-only cribs and matched suffix shuffles from four open plants."""

from collections import Counter
import ctypes
import json
from pathlib import Path
import sys

from fm1577_common import replay
from fm1577_plants import shuffled
from fm1577_worker import limit_reads
from hr1604_runtime import CUTS, LENGTHS, OLD, PLANTS, REF, SHUFFLE_SEED, WORK, checked, pin, read, write
from wr1580_plants import SHUFFLE_CUTS


def packet_paths():
    return {(known, plant, suffix): WORK / "packets" / f"{known}-{plant}{suffix}.json"
            for known in CUTS for plant in PLANTS for suffix in ("", "-shuffle")}


def export(output):
    archive = REF / "PLANTS.json"
    inputs = {p: OLD / "inputs" / f"{p}.json" for p in PLANTS}
    answers = {p: OLD / "answers" / f"{p}.json" for p in PLANTS}
    outputs = packet_paths()
    destinations = [output, *outputs.values()]
    limit_reads([archive, *inputs.values(), *answers.values(), *destinations,
                 *(path.with_suffix(".json.tmp") for path in destinations)])
    history = read(archive)
    rows = {}
    for plant in PLANTS:
        provenance = history["cases"][plant]
        base_pin = checked(inputs[plant], provenance["packet"])
        answer_pin = checked(answers[plant], provenance["answer"])
        base, answer = read(inputs[plant]), read(answers[plant])
        plain, cipher = answer["plaintext"], base["ciphertext"]
        assert base["crib"] == plain and tuple(map(len, plain)) == tuple(map(len, cipher)) == LENGTHS
        assert replay(base | {"sites": answer["readers"]}, answer, "W4") == 9
        control = shuffled(cipher, SHUFFLE_CUTS, SHUFFLE_SEED)
        assert all(a[:cut] == b[:cut] and a != b and Counter(a) == Counter(b)
                   for a, b, cut in zip(cipher, control, SHUFFLE_CUTS, strict=True))
        rows[plant] = dict(source=base_pin, answer=answer_pin, packets={},
                           shuffle_changed=sum(x != y for a, b in zip(cipher, control, strict=True)
                                               for x, y in zip(a, b, strict=True)))
        for known, cuts in CUTS.items():
            assert sum(cuts) == known
            crib = [body[:cut] + [None] * (size-cut)
                    for body, cut, size in zip(plain, cuts, LENGTHS, strict=True)]
            assert all(type(x) is int and 0 <= x < 27
                       for body, cut in zip(crib, cuts, strict=True) for x in body[:cut])
            for suffix, glyphs in (("", cipher), ("-shuffle", control)):
                path = outputs[known, plant, suffix]
                assert not path.exists()
                packet = dict(n=29, a=27, names=[], moves=[], ciphertext=glyphs, crib=crib,
                              lm="-", source_model="-", sites=None)
                write(path, packet)
                rows[plant]["packets"][f"{known}{suffix}"] = pin(path)
    data = dict(status="PASS", messages=9, letters=1027, cuts=CUTS, shuffle_cuts=SHUFFLE_CUTS,
                shuffle_seed=SHUFFLE_SEED, sources=rows)
    write(output, data)
    print(json.dumps(dict(messages=9, letters=1027, packet_hashes={
        cell: {rung: spec["sha256"] for rung, spec in row["packets"].items()}
        for cell, row in rows.items()})))


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    try:
        export(Path(sys.argv[1]))
    except Exception:
        raise SystemExit("Crib export failed") from None
