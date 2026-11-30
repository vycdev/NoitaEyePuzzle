"""Stage gates and compact receipts for the bank-free opening experiment."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from math import prod
from random import Random
from statistics import mean, median
import sys
from time import process_time

from ot2126_protocol import (
    BOOKS, DEPTHS, GEOMETRY, LANE1, OUT, PILOT_CAP, ROOT, SEED, WIDTH, WORK,
    audit_imports, begin, check, environment, inherited, pin, read, receipt, verified, write,
)
from ot2126_sheets import draw_sheet


def stage0():
    deadline = begin("STAGE0")
    cpu = process_time()
    assert read(OUT / "ARCHIVE.json")["status"] == "PASS"
    archive = inherited()
    from ot2126_toys import audit

    rows = audit(lambda: check(deadline))
    tally = Counter()
    for row in rows:
        tally.update(row["decisions"])
    path = OUT / "TOYS.json"
    write(path, rows)
    known = draw_sheet("KNOWN", BOOKS["EN1"], deadline)
    receipt("STAGE0", status="PASS", original_toys=12, extra_toys=4,
            decisions=dict(tally), brute_reduced_pairs=sum(row["rotation_reduced_reset_move_pairs"]
                                                         for row in rows),
            brute_legal_keys=sum(row["legal_keys_before_symmetry"] for row in rows),
            details=pin(path), imports=audit_imports(archive), known_roundtrip=known,
            cpu_s=process_time() - cpu)


def freeze():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    archive = read(OUT / "ARCHIVE.json")
    previous = read(LANE1 / "results/cribdrag_2089_20261129/PILOT_PLAN.json")["books"]
    used = {previous["intake"]["id"],
            *(item["id"] for item in previous["plants"].values()),
            *(item["id"] for language in previous["wrong"].values() for item in language),
            21137, 44423}
    assert not used.intersection(BOOKS.values())
    names = ("protocol", "model", "toys", "sheets", "run")
    files = [ROOT / "scripts" / f"ot2126_{name}.py" for name in names]
    book_pins = {}
    for name, number in BOOKS.items():
        path = WORK / "books" / f"pg{number}.txt"
        book_pins[name] = dict(number=number, url=path.with_suffix(".url").read_text().strip(),
                               catalog=f"https://www.gutenberg.org/ebooks/{number}", file=pin(path))
    build = WORK / "build"
    build.mkdir(exist_ok=True)
    for path in files:
        snapshot = build / path.name
        snapshot.write_bytes(path.read_bytes())
    val = dict(version="ot2126-v1", seed=SEED, depth=list(DEPTHS), sizes=WIDTH,
               stage1_cap_cpu_s_per_call=PILOT_CAP, model="frozen range tier with partial site hits",
               partial="after tested depth undecided; removed space means anonymous letter",
               siblings="seeded category round robin; only geometry and word legal; at most 40",
               stage1_pass="no truth refuted; >=90% wrong siblings refuted at clock 15 on >=3 sheets",
               stage2_pass=">=3 plants complete; truth kept on every completed plant; median survivors <=10000",
               stage2_cap_cpu_s_per_sheet=1800, workers_max=2,
               stage0=pin(OUT / "STAGE0.json"), inherited=archive["archive"], backend=archive["backend"],
               geometry=pin(GEOMETRY, LANE1), prior_book_ids=sorted(used), books=book_pins,
               sources=[pin(path) for path in files],
               build=[pin(build / path.name) for path in files])
    receipt("FREEZE", status="FROZEN_BEFORE_PILOT_DRAWS", **val)
    return val


def canonical(state):
    names = {}
    return tuple((cell, token if token < 0 else names.setdefault(token, len(names)))
                 for cell, token in sorted(state.items()))


def word_legal(sheet, state, depth):
    from ot2126_model import LETTER, SPACE

    for path in sheet.paths:
        run = 0
        for cell in path[:depth]:
            if state[cell] == SPACE:
                if not run:
                    return False
                run = 0
            else:
                run += 1
                if run > 20:
                    return False
    fork_tokens = defaultdict(set)
    for cell, token in state.items():
        parent = sheet.cells[cell][0]
        if token != LETTER:
            if token in fork_tokens[parent]:
                return False
            fork_tokens[parent].add(token)
    return True


def siblings(sheet, truth, depth, tag):
    from ot2126_model import LETTER, SPACE

    classes = defaultdict(list)
    for cell, token in truth.items():
        if token != SPACE:
            classes[token].append(cell)
    add, remove, move, merge, split = [], [], [], [], []
    for cell, token in truth.items():
        if token != SPACE:
            add.append({cell: SPACE})
        else:
            remove.append({cell: LETTER})
        parent = sheet.cells[cell][0]
        if parent in truth and (token == SPACE) != (truth[parent] == SPACE):
            move.append({parent: LETTER if truth[parent] == SPACE else SPACE,
                         cell: LETTER if token == SPACE else SPACE})
    for a, b in combinations(classes, 2):
        merge.append(dict.fromkeys(classes[b], a))
    free = set(range(sheet.readers - 1)) - classes.keys()
    if free:
        new = min(free)
        for group in classes.values():
            if len(group) > 1:
                split.extend({cell: new} for cell in group)
    groups = dict(add_space=add, remove_space=remove, move_space=move,
                  merge_equality=merge, split_equality=split)
    rng = Random(f"{SEED}/{tag}/siblings/{depth}")
    seen = {canonical(truth)}
    for edits in groups.values():
        rng.shuffle(edits)
    picked = []
    while len(picked) < 40 and any(groups.values()):
        for kind, edits in groups.items():
            while edits:
                edit = edits.pop()
                variant = truth | edit
                key = canonical(variant)
                if key not in seen and word_legal(sheet, variant, depth):
                    picked.append((kind, edit, variant))
                    seen.add(key)
                    break
            if len(picked) == 40:
                break
    return picked


def raw_placements(sheet, depth):
    """Count the full syntax-only space tree exactly, before glyph refutations."""
    children = defaultdict(set)
    for path in sheet.paths:
        for cell in path[:depth]:
            parent = sheet.cells[cell][0]
            children[parent].add(cell)

    @cache
    def count(parent, run):
        letters, spaces = [], []
        for cell in sorted(children[parent]):
            letters.append(count(cell, run + 1) if run < 20 else 0)
            spaces.append(count(cell, 0) if run > 0 else 0)
        return prod(letters) + sum(space * prod(letters[:i] + letters[i + 1:])
                                   for i, space in enumerate(spaces))

    return count(-1, 0)


def stage1():
    deadline = begin("STAGE1")
    cpu = process_time()
    inherited()
    from ot2126_model import Sheet, check_partial, opening

    protocol = freeze()
    for item in protocol["books"].values():
        verified(item["file"])
    draw = [draw_sheet(tag, book, deadline) for tag, book in BOOKS.items()]
    write(OUT / "SHEETS.json", draw)
    call_rows = []
    for spec in draw:
        tag = spec["id"]
        sheet = Sheet(read(verified(spec["input"]))["ciphertext"])
        plain = read(verified(spec["answer"]))["plaintext"]
        assert len({cell for path in sheet.paths for cell in path[:30]}) == 161
        for depth in DEPTHS:
            check(deadline)
            truth = opening(sheet, plain, depth)
            assert word_legal(sheet, truth, depth)
            probes = [("truth", {}, truth), *siblings(sheet, truth, depth, tag)]
            for kind, edit, state in probes:
                started = process_time()
                status, reason = check_partial(sheet, state, PILOT_CAP, lambda: check(deadline))
                call_rows.append(dict(sheet=tag, depth=depth, kind=kind, edit=edit,
                                      status=status, reason=reason, cpu_s=process_time() - started))
            refuted = sum(row["status"] == "REFUTED" for row in call_rows[-len(probes)+1:])
            print(f"{tag} depth {depth}: {refuted}/{len(probes)-1} refuted", flush=True)
        write(OUT / "CALLS.json", call_rows)
    groups = {}
    details = defaultdict(list)
    for row in call_rows:
        details[row["sheet"], row["depth"]].append(row)
    for tag in BOOKS:
        groups[tag] = []
        for depth in DEPTHS:
            true, *wrong = details[tag, depth]
            outcomes = Counter(row["status"] for row in wrong)
            cost = [row["cpu_s"] for row in wrong]
            groups[tag].append(dict(depth=depth, truth=true["status"], wrong=len(wrong),
                                    refuted=outcomes["REFUTED"], capped=outcomes["CAPPED"],
                                    consistent=outcomes["CONSISTENT"],
                                    rate=outcomes["REFUTED"] / len(wrong) if wrong else None,
                                    mean_cpu_s=mean(cost) if cost else None,
                                    median_cpu_s=median(cost) if cost else None))
    face = [row for rows in groups.values() for row in rows if row["depth"] == 15]
    qualifies = sum(row["refuted"] * 10 >= row["wrong"] * 9 for row in face if row["wrong"])
    truth = Counter(row["status"] for row in call_rows if row["kind"] == "truth")
    passed = qualifies >= 3 and not truth["REFUTED"]
    counts = {d: raw_placements(sheet, d) for d in (*DEPTHS, 8, 12)}
    typical = median(row["cpu_s"] for row in call_rows if row["depth"] == 15 and row["kind"] != "truth")
    receipt("STAGE1", status="PASS" if passed else "FAIL_PRUNING_GATE",
            rows=dict(groups), truth=dict(truth), qualifies_at_depth15=qualifies,
            depth15_median_refuted_rate=median(row["rate"] for row in face),
            stage_cpu_s=process_time() - cpu, checker_cpu_s=sum(row["cpu_s"] for row in call_rows),
            calls=len(call_rows), journal=pin(OUT / "CALLS.json"), sheets=pin(OUT / "SHEETS.json"),
            pricing=dict(space_only_counts=counts, median_depth15_s=typical,
                         full_no_pruning_leaf_cpu_s=counts[30] * typical,
                         calls_in_1800_at_depth15_median=int(1800 / typical),
                         note="Illustrative no-pruning price, excluding equality branches and internal calls"))
    if not passed:
        receipt("STAGE2", status="GATED", reason="Stage 1 pruning threshold not met",
                plants_run=0, controls_run=0, survivors=None)
        receipt("STAGE3", status="GATED", reason="Stage 2 did not qualify",
                eye_reads=0, controls_run=0, survivors=None)
    return passed


if __name__ == "__main__":
    environment()
    {"stage0": stage0, "stage1": stage1}[sys.argv[1]]()
