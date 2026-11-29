"""Enumerate tiny move assignments and replay the archived Finnish stall."""

from itertools import permutations
from random import Random
import sys

from jm2096_runtime import (ARCHIVE, BUILD, FLAGS, OUT, ROOT, SEED, WORK, archived_case,
                           begin, build, checkpoint, configure, model, pin, read, sm)
from sm2092_check import encode
from tr2087_checks import toy_move

WIDTH = BUILD / "jm2096-width"


def compile_width(end):
    BUILD.mkdir(parents=True, exist_ok=True)
    sm_source = (ROOT / "scripts/sm2092_v1.cpp").read_text()
    (BUILD / "jm2096_sm_core.hpp").write_text(sm_source.split("\nint main()", 1)[0] + "\n")
    build.command([*FLAGS, "-I", str(BUILD), str(ROOT / "scripts/jm2096_width.cpp"),
                   "-o", str(WIDTH)], end)


def width_run(packet, pull, arm, cpu, end, name, readers=27, word=20):
    deck = packet["deck"]
    glyphs = packet["glyphs"]
    rows = [[arm, cpu, end, len(deck), readers, word, len(glyphs), packet["space"], packet["extra"]],
            deck, packet["space_pull"], pull, *([len(body), *body] for body in glyphs)]
    data = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    out, timing = sm.native([str(WIDTH)], data, WORK / "width", name, end)
    lines = out.read_text().splitlines()
    assert lines[-1].startswith("cpu ")
    return [list(map(int, line.split()[1:])) for line in lines[:-1]], timing


def toy(index, rng, all_rows, end):
    n = 8
    space, extra = 0, 3
    bank = (0, 3, 6)
    deck = rng.sample(range(n), n)
    size = 4 + index % 3
    pull1 = toy_move(rng, n, 4, space, bank)
    pull2 = toy_move(rng, n, size, extra, bank)
    source = [[space, 6, extra, *rng.choices(bank, k=17)],
              [6, space, 6, space, 6, space],
              [extra, 6, space, *rng.choices(bank, k=13)]]
    glyphs = encode(deck, source, space, extra, pull1, pull2)
    packet = dict(deck=deck, space_pull=pull1, glyphs=glyphs, space=space, extra=extra)
    rows, timing = width_run(packet, pull2, "A", 10, end, f"toy-{index:02d}", 3, 5)
    observed = {tuple(move): score for score, *move in rows}
    expected = {}
    # Enumerate every full permutation independently. A one-card insertion
    # or bypass changes exactly two pull entries, i.e. one destination swap.
    for size2, move in all_rows:
        if abs(size2 - size) != 1 or sum(a != b for a, b in zip(pull2, move)) != 2:
            continue
        expected[move] = model.reference(glyphs, deck, space, pull1, extra, move, 3, 5, brute=True)[0]
    assert len(rows) == len(observed) and observed == expected
    first, second = model.pull_support(pull1), model.pull_support(pull2)
    return dict(case=index, overlap=len(first & second), width=size, files=timing,
                grow=sum(len(model.pull_support(move)) > size for move in expected),
                shrink=sum(len(model.pull_support(move)) < size for move in expected),
                forbidden=sum(score < 0 for score in expected.values()))


def checks(end):
    assert read(OUT / "INTAKE.json")["status"] == "PASS"
    compile_width(end)
    rng = Random(209600)
    all_rows = [(len(model.pull_support(row)), row) for row in permutations(range(8))]
    all_rows = [(size, row) for size, row in all_rows if 4 <= size <= 7]
    cases = [toy(index, rng, all_rows, end) for index in range(24)]
    assert sum(row["overlap"] > 0 for row in cases) >= 20
    assert sum(row["grow"] for row in cases) and sum(row["shrink"] for row in cases)
    checkpoint("WIDTH_TOYS", status="PASS", rows=cases, build=pin(WIDTH),
               overlapping=sum(row["overlap"] > 0 for row in cases),
               neighbors=sum(row["grow"] + row["shrink"] for row in cases),
               grow=sum(row["grow"] for row in cases), shrink=sum(row["shrink"] for row in cases))

    archived, packet, sheet = archived_case("P-FI2", "residual")
    start = archived["chosen"]["pull"]
    true = sheet["key"]["moves"][sheet["movers"][1]]
    rows, timing = width_run(packet, start, "D", 899.8, end, "p-fi2")
    (initial, score, tests, changes, *pull), = rows
    assert initial == archived["chosen"]["score"] == 359
    assert model.reference(packet["glyphs"], packet["deck"], packet["space"], packet["space_pull"],
                           packet["extra"], pull)[0] == score
    checkpoint("ARCHIVED_P_FI2", status="REPLAYED", source=pin(ARCHIVE / "STAGE1_SEAL.json"),
               budget_cpu_s=900, timing=timing, start_score=initial, final_score=score,
               start=sm.move_distance(start, true), final=sm.move_distance(pull, true),
               tests=tests, accepted=changes)


def known_key(end):
    sheet = model.draw("STAGE0", "roundtrip", "G-EN1", lambda: sm.check(end))
    packet = sm.stage_packet(sheet, "STAGE0", "roundtrip", true=True)
    pull = sheet["key"]["moves"][sheet["movers"][1]]
    result = sm.repair(packet, packet["deck"], pull, packet["seed"], WORK / "roundtrip", "true", 90, end)
    oracle = model.grade(dict(packet, extra_pull=pull), result, sheet)
    # The independent known-key check uses the supplied names. The language
    # anneal is measured separately and can tie on unused or rare names.
    plain, miss = model.tm.physical_replay(sheet["key"], glyphs=packet["glyphs"])
    assert miss is None and plain == sheet["plain"] and result["score"] == 0
    assert model.tm.verify_replay(sheet["key"], plain, packet["glyphs"]) == model.LENGTHS
    sealed = WORK / "roundtrip" / "sheet.json"
    sm.write(sealed, sheet)
    checkpoint("STAGE0", status="PASS", width=pin(OUT / "WIDTH_TOYS.json"),
               archived_stall=pin(OUT / "ARCHIVED_P_FI2.json"), sheet=pin(sealed),
               roundtrip_correct=model.CELLS, reencrypted_bodies=len(model.LENGTHS),
               named_correct=oracle["correct"], score=0, cpu_s=result["cpu_s"], output=result["output"])


if __name__ == "__main__":
    configure()
    end = begin("WIDTH")
    checks(end)
    known_key(end)
