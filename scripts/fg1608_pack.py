"""Build four W4 floor-reader practice plants, then export only their cribs."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

from fg1608_runtime import (
    CUTS, ORDER, OUT, ROOT, SEED_TEXT, WORK, cell, checkpoint,
    committed, install_signal_handlers, pin, require_freeze, setup,
)
from fm1577_common import LENGTHS, PYTHON, awake, decrypt, read, replay, write
import gp1581_pack as pack
from lg1603_runtime import resources, timed


def generate(output, deadline):
    setup()
    require_freeze()
    source_path = OUT / "SOURCES.json"
    committed(source_path)
    books = read(source_path)["books"]
    assert set(books) == set(ORDER)
    assert all(book["language"] == {"EN": "english", "FI": "finnish"}[name[:2]] for name, book in books.items())
    master = sha256(SEED_TEXT.encode()).digest()
    assert f"`{SEED_TEXT}`" in (OUT / "PLAN.md").read_text()
    assert all(cuts == tuple(pack.masks()[str(rung)]) for rung, cuts in CUTS.items())
    plan = pin(OUT / "PLAN.md")
    pack.DETECTOR = WORK / "cache/tk1310_detect.dylib"
    args = ["-O3", "-std=c++17", "-dynamiclib"]
    detector_launch = resources()
    subprocess.run(["clang++", *args, str(pack.DETECTOR_SOURCE), "-o", str(pack.DETECTOR)],
                   check=True, cwd=ROOT, timeout=min(60, deadline - awake()))
    generator = OUT / "GENERATOR.json"
    assert not generator.exists()
    names = ("gp1581_pack.py", "gp1581_sources.py", "ro1475_sources.py", "cr1413_common.py",
             "cr1413_prepare.py", "eg1279_generator.py", "eg1279_common.py", "eg1279_priors.py",
             "fm1577_common.py", "fg1608_pack.py", "fg1608_sources.py", "fg1608_crib_export.py",
             "sg1601_crib_export.py", "gp1581_runtime.py")
    write(generator, dict(plan=plan, sources=pin(source_path), cuts=CUTS, master_sha256=master.hex(),
                          reader_condition="floor", max_draws=pack.MAX_DRAWS,
                          files=list(map(pin, [*(ROOT / "scripts" / name for name in names),
                                              pack.GEOMETRY, pack.CONTRACT, pack.BRANCH_PIN])),
                          detector=dict(source=pin(pack.DETECTOR_SOURCE), build=pin(pack.DETECTOR), flags=args, launch=detector_launch)))
    geo, branches = pack.read_geometry()
    protected = {tuple(pos) for edge in geo["S3"]["fixed_background"] for pos in edge}
    ladder = pack.masks()
    effective = [[0 if t < cut else -1 for t in range(length)]
                 for length, cut in zip(LENGTHS, CUTS[770], strict=True)]
    # Finish all mechanical checks before writing any of the eight packets.
    payloads, witnesses, checks = {}, {}, {}
    for root in ORDER:
        label = cell(root)
        plain, holes, trace = pack.root_text(root, books[root], geo, branches, master, deadline)
        cipher, q, rows, readers, attempts = pack.root_key(root, "floor", 29, plain, geo, master, deadline)
        plant = pack.packet_payload(label, "plant", cipher, geo, 29, "floor", ladder)
        key = dict(q=q, T=rows, plaintext=plain, sites=readers)
        assert replay(pack.materialize(plant, plain, readers), key, "W4") == len(LENGTHS)
        assert decrypt(cipher, q, rows, readers) == plain
        shapes = pack.copy_checks(geo, holes, plain, cipher, q, rows)
        null_cipher, changes = pack.SOURCE["matched_null"](cipher, effective, protected,
                                                            pack.seed(master, label, "suffix-shuffle"))
        null_label = cell(root, True)
        null = pack.packet_payload(null_label, "shuffle", null_cipher, geo, 29, "floor", ladder)
        assert null["openings"] == plant["openings"] == geo["opening_pairs"]
        assert pack.distinct_adjacent(cipher) and pack.distinct_adjacent(null_cipher)
        for i, (old, new) in enumerate(zip(cipher, null_cipher, strict=True)):
            assert old != new and Counter(old) == Counter(new)
            assert all(old[t] == new[t] for t, known in enumerate(effective[i])
                       if known >= 0 or (i, t) in protected)
        payloads.update({label: plant, null_label: null})
        witnesses[label] = key | dict(root=root, law="W4", reader_condition="floor",
                                      source_draw=trace, key_draw=attempts)
        checks[label] = dict(messages=9, characters=1027, opening_pairs=36, exact_round_trip=True,
                             adjacent_repeats=0, **shapes,
                             shuffled_messages=9, changed_glyphs=sum(row["changed"] for row in changes),
                             shuffle_histograms_preserved=True)
    public, sealed = WORK / "public", WORK / "sealed"
    for directory in (public, sealed):
        directory.mkdir(mode=0o700)
    packets = {key: pack.store(public / f"{key}.json", value) for key, value in payloads.items()}
    answers = {key: pack.store(sealed / f"{key}.answer.json", value) for key, value in witnesses.items()}
    write(output, dict(status="PASS", packets=packets, answers=answers, checks=checks))
    print(f"{len(packets)} packets, {len(answers)} answers, {sum(row['characters'] for row in checks.values())} letters")
    for spec in (*packets.values(), *answers.values()):
        print(spec["sha256"])


def prepare():
    setup()
    install_signal_handlers()
    require_freeze()
    run, raw = timed("packing", 600, "fg1608_pack.py")
    assert run["status"] == "PASS"
    exports = {}
    exporter_launch = {}
    for known in CUTS:
        exporter_launch[known] = resources()
        subprocess.run([str(PYTHON), "-B", str(ROOT / "scripts/fg1608_crib_export.py"), str(known)],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL, timeout=30)
        folder = WORK / f"rungs/{known}"
        crib_hashes = read(folder / "CRIBS.json")
        assert crib_hashes["supplied"] == known and crib_hashes["missing"] == sum(LENGTHS) - known
        assert tuple(crib_hashes["cuts"]) == CUTS[known]
        cribs = {label: pin(folder / "cribs" / f"{label}.json") for label in raw["packets"]}
        assert {label: spec["sha256"] for label, spec in cribs.items()} == crib_hashes["sha256"]
        assert all(cribs[cell(root)]["sha256"] == cribs[cell(root, True)]["sha256"] for root in ORDER)
        exports[known] = cribs
    checkpoint("STAGE1", **raw, cribs=exports, generator=pin(OUT / "GENERATOR.json"),
               sources=pin(OUT / "SOURCES.json"), exporter_launch=exporter_launch)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        prepare()
    else:
        destination, stop = sys.argv[1:]
        try:
            generate(Path(destination), float(stop))
        except Exception as error:
            print(f"Packet generation failed ({type(error).__name__})", file=sys.stderr)
            raise SystemExit(1) from None
