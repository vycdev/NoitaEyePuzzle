"""Compare complete toy key sets and reproduce both archived read rungs."""

import subprocess

from dh2054_build import build, build_successor
from dh2054_run import (
    BUILD, OLD, OUT, REPAIRED, ROOT, WORK, check, checkpoint, commands, deadline, decoded, old_case, prior,
)
from ft1578_runtime import awake, pin, read, verify, write
from dr2012_model import CELLS, replay, trace


def arch_file(relative):
    path = OLD / "generated/archive" / relative
    spec = next(item for item in read(OLD / "RETAINED.json")["files"] if ROOT / item["path"] == path)
    verify(spec, path)
    return path


def regression(label, case, previous_output, inp, budget):
    check(2)
    advance = case["key"]["advance"]
    _, previous = prior.unpack(previous_output.read_text(), advance)
    lines = inp.splitlines(keepends=True)
    fields = lines[0].split()
    fields[-2:] = [str(budget), str(deadline(2))]
    lines[0] = " ".join(fields) + "\n"
    attempt = "repaired-" if REPAIRED else ""
    packet = WORK / f"check-{attempt}{label}.in"
    packet.write_text("".join(lines))
    result, log = packet.with_suffix(".out"), packet.with_suffix(".log")
    with packet.open() as incoming, result.open("w") as out, log.open("w") as err:
        subprocess.run(commands("dh2054-v1"), stdin=incoming, stdout=out, stderr=err, check=True,
                       timeout=max(1, deadline(2) - awake()))
    stat, found = prior.unpack(result.read_text(), advance)
    grade = dict(label=label, cpu_s=stat["cpu_s"], witnesses=len(found), input=pin(packet),
                 output=pin(result), log=pin(log), historical_output=pin(previous_output))
    if not found:
        return {**grade, "decoded_bytes_equal": False}
    used = found[-1]["key"]
    named = trace(used, case["glyphs"])
    replay(used, named, case["glyphs"])
    old_named = trace(previous[-1]["key"], case["glyphs"])
    replay(previous[-1]["key"], old_named, case["glyphs"])
    candidate = decoded("dh2054-v1", case["glyphs"], used)
    reference = decoded("dh2050-v1", case["glyphs"], previous[-1]["key"])
    path = packet.with_suffix(".decode")
    path.write_bytes(candidate)
    agreements = sum(x == y for a, b in zip(named, old_named, strict=True)
                     for x, y in zip(a, b, strict=True))
    return {**grade, "decoded_bytes_equal": candidate == reference, "identical_chars": agreements,
            "replayed_bodies": 9, "decoded": pin(path)}


def main():
    check(2)
    diagno = read(OUT / "STAGE1.json")
    assert diagno["status"] == "COMPLETE" and diagno["wall"] == "move"
    suffix = "_REPAIRED" if REPAIRED else ""
    checkpoint(f"CORRECTNESS{suffix}_START", status="RUNNING", archived_h8_order=["fi2", "en1"],
               archived_h0_sheet="step2012 fresh en1", h8_budget=600, h0_budget=1200)
    if not (BUILD / "dh2050_v1.cpp").is_file():
        build(BUILD)
    build_successor(BUILD)
    output = subprocess.check_output([str(BUILD / "dh2054-toy")], text=True, timeout=90)
    columns = ("cards", "trial", "holes", "corruption", "brute_keys", "exact_keys", "prefix_keys")
    toys = [dict(zip(columns, map(int, line.split()), strict=True)) for line in output.splitlines()]
    assert len(toys) == 35 and {(r["cards"], r["holes"]) for r in toys} == {
        (n, h) for n in range(13, 18) for h in range(7)
    }
    checkpoint(f"TOYS{suffix}", status="PASS", rows=toys, space_site_move_pairs=sum(2 * r["cards"] for r in toys),
               checked_keys=sum(row["brute_keys"] for row in toys))
    h0 = read(arch_file("en1.json"))
    archive = read(prior.OLD / "STAGE3_PACKETS.json")["cases"]["en1"]
    wire = prior.wire(h0["glyphs"], h0["key"]["physical"], h0["key"]["advance"], 1200,
                      archive["search_seed"], deadline(2))
    full = regression("h0", h0, arch_file("dh2050-v1.out"), wire, 1200)
    hole_trials = []
    for tag in ("fi2", "en1"):
        case, old8 = old_case(tag, 8)
        holes = regression(f"h8-{tag}", case, ROOT / old8["output"]["path"],
                           (ROOT / old8["input"]["path"]).read_text(), 600)
        hole_trials.append(holes)
        if holes["decoded_bytes_equal"]:
            break
    happy = all(result["decoded_bytes_equal"] and result["identical_chars"] == CELLS
                for result in (full, holes))
    checkpoint(f"CORRECTNESS{suffix}", status="PASS" if happy else "FAIL", toys=pin(OUT / f"TOYS{suffix}.json"),
               regressions=[full, *hole_trials], native_change="Exact opening and first-space screen with "
               "prefix completion hints, and doubling CPU slices independently for each move size",
               build=pin(BUILD / "dh2054-v1"))


if __name__ == "__main__":
    main()
