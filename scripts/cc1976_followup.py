"""Run the frozen negative controls, opened plants, and schedule near misses."""

from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from secrets import randbits
from statistics import median

from cc1976_run import (
    CASE_CPU, CONTROL_CPU, DEV, KINDS, NEAR_CPU, OUT, PRACTICE, ROOT, SITEHIT, WORK,
    awake, begin, check_freeze, checkpoint, clock, crib_case, environment, frozen_prior,
    hard_end, load_case, pin, postfork_shuffle, pushed_commit, read, run_batch, seeded_rng,
    verify, write,
)
from ra1941_practice import (
    A, FRAME, N, WIDTH, adjacent_count, encode, key, packet, parse_body,
    practice_recipe, prefix_lengths, tokens, witness,
)

FRESH_LABELS = ("EN1", "EN2", "FI1", "FI2")
SEEDS = OUT / "FRESH_SEEDS.json"
SCHEDULE_PRIOR = {
    12: {"English": [80_120, 854_863], "Finnish": [3_621, 44_559]},
    18: {"English": [5_354_788_920, 102_912_752_746], "Finnish": [16_137_425, 363_438_305]},
    24: {"English": [2_586_028_228_536_926, 109_187_559_850_673_657],
         "Finnish": [245_003_409_521, 15_461_398_772_470]},
}


def schedule_tree(case, k):
    return [[tuple(row[:t + 1]) for t in range(k)] for row in case["ciphertext"]]


def masks(plain, k, space):
    return [tuple(x == space for x in row[:k]) for row in plain]


def with_schedule(plain, schedule, space):
    return [[space if on else 0 for on in mask] + row[len(mask):]
            for row, mask in zip(plain, schedule, strict=True)]


def shifts(row):
    return [(t, dest) for t, x in enumerate(row) if x
            for dest in (t - 1, t + 1) if 0 <= dest < len(row) and not row[dest]]


def ordered(items, label, purpose, rank=None):
    data = sorted(items)
    seeded_rng(label, purpose).shuffle(data)
    if rank is not None:
        data.sort(key=rank)
    return data


def consistent(schedule, tree):
    joined = {}
    return all(joined.setdefault(cell, value) == value
               for row, cells in zip(schedule, tree, strict=True)
               for cell, value in zip(cells, row, strict=True))


def wrong_all_bodies(tree, schedule, label):
    members = defaultdict(int)
    for cells in tree:
        for cell in cells:
            members[cell] += 1
    menus = []
    for m, cells in enumerate(tree):
        k = len(cells)
        candidates = shifts(schedule[m])
        inside = [move for move in candidates if max(move) < k]
        boundary = [move for move in candidates if min(move) < k <= max(move)]
        moves = ordered(inside or boundary or candidates, label, f"controls-{m}",
                        lambda move: sum(members[cells[t]] for t in move if t < k))
        if not moves:
            raise ValueError(f"{label} body {m} has no space that can move one cell")
        menu = []
        for t, dest in moves:
            row = list(schedule[m])
            row[t], row[dest] = row[dest], row[t]
            menu.append(((t, dest), row[:k], dict(zip(cells, row[:k], strict=True))))
        menus.append(menu)

    def compatible(m, joined):
        if m == len(tree):
            return []
        for move, row, labels in menus[m]:
            if any(joined.get(cell, value) != value for cell, value in labels.items()):
                continue
            tail = compatible(m + 1, joined | labels)
            if tail is not None:
                return [(move, row)] + tail
        return None

    choices = compatible(0, {})
    if choices is None:
        choices = [(menu[0][0], menu[0][1]) for menu in menus]
    edits, result = zip(*choices, strict=True)
    return result, dict(moves=edits, tree_compatible=consistent(result, tree),
                        bodies_edited_in_crib=[m for m, cells in enumerate(tree)
                                                if result[m] != list(schedule[m][:len(cells)])])


def controls():
    end = begin("STAGE3")
    k = read(OUT / "STAGE2.json")["lowest_reading_k"]
    if k is None:
        checkpoint("STAGE3", status="GATED", reason="No C-space reading rung.", cases_run=0)
        return
    commit = check_freeze()
    prior = frozen_prior()
    tasks, construction = [], {}
    for kind in KINDS:
        for label in DEV:
            plant, answer = load_case(prior, label, "plant")
            tag = f"{label}-{kind}"
            plain = answer["plaintext"]
            case = plant
            if kind == "wrong":
                schedule, details = wrong_all_bodies(
                    schedule_tree(plant, k), [tuple(x == plant["a"] - 1 for x in row) for row in plain], label)
                plain = with_schedule(plain, schedule, plant["a"] - 1)
                construction[tag] = details
            else:
                case, _ = load_case(prior, label, kind)
            if kind == "shuffle":
                retained = all(x[:k] == y[:k] for x, y in
                               zip(case["ciphertext"], plant["ciphertext"], strict=True))
                seed = prior["plants"][label]["seeds"]["shuffle"]
                if retained:
                    attempts = prior["plants"][label]["shuffle_attempts"]
                else:
                    case["ciphertext"], attempts = postfork_shuffle(plant, k, seed, preserve_1941=True)
                construction[tag] = dict(historical=retained, seed=seed, attempts=attempts)
            tasks.append((tag, crib_case(case, answer, k, "space", label, plain), None, CONTROL_CPU))
    batch = run_batch("CONTROLS", tasks, k, end, commit)
    statuses = [row["solver"] for row in batch["cases"].values()]
    exhausted = sum(s["exhausted"] and not s["mechanical_keys"] for s in statuses)
    cpu_capped = sum(s["cap_reason"] == "CPU" and not s["mechanical_keys"] for s in statuses)
    checkpoint("STAGE3", status="PASS" if exhausted + cpu_capped == len(tasks) else "FAIL",
               k=k, keyless_exhausted=exhausted, keyless_cpu_capped=cpu_capped,
               with_keys=sum(bool(s["mechanical_keys"]) for s in statuses),
               awake_capped=sum(s["cap_reason"] == "AWAKE" for s in statuses),
               unstarted=batch["unstarted"], construction=construction)


def draw():
    stage = read(OUT / "STAGE3.json")
    assert stage["status"] == "PASS"
    begin("STAGE4")
    commit = check_freeze()
    assert not SEEDS.exists()
    seeds = {label: {role: randbits(64) for role in ("source", "bank", "move", "shuffle")}
             for label in FRESH_LABELS}
    write(SEEDS, dict(seeds=seeds, k=stage["k"], freeze_commit=commit, checkpoint=clock()))


def fresh_cases(k, seeds):
    frame = read(ROOT / FRAME)["framing"]
    openings = [tuple(row) for row in frame["opening_pairs"]]
    recipe = practice_recipe(openings, frame["opening_tree"])
    recipe["A"] = A
    specs = read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"]
    history = frozen_prior()["plants"]
    used = [read(ROOT / verify(history[tag]["answer"])["path"]) for tag in DEV]
    plants, nulls, draws = [], [], {}
    for label in FRESH_LABELS:
        spec = specs[label]
        source = SITEHIT / "generated" / f"pg{spec['id']}.txt"
        verify(spec["raw"], source)
        body = parse_body(source.read_text(encoding="utf-8-sig"))[1]
        assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
        sample = tokens(body[len(body) // 4:3 * len(body) // 4])
        plain, offsets = recipe["tree_source"](sample, seeds[label]["source"], "P")
        q, rows, sites = key("Separator16", seeds[label]["bank"], seeds[label]["move"])
        cipher = encode(sites, q, rows, plain)
        assert list(map(len, cipher)) == frame["lengths"]
        assert prefix_lengths(plain) == prefix_lengths(cipher) == openings
        assert all(plain != prev["plaintext"] and q != prev["q"] for prev in used)
        answer = dict(q=q, sites=sites, separator_row=rows[-1], plaintext=plain)
        used.append(answer)
        answer_path = WORK / "fresh-answers" / f"{label}.json"
        answer_path.parent.mkdir(parents=True, exist_ok=True)
        write(answer_path, answer)
        base = packet(N, A, WIDTH, cipher, [])
        assert witness(base | {"crib": plain}, answer) == sum(frame["lengths"])
        shuffled, attempts = postfork_shuffle(base, k, seeds[label]["shuffle"])
        adjacency = list(map(adjacent_count, cipher))
        assert list(map(adjacent_count, shuffled)) == adjacency
        shuffle = packet(N, A, WIDTH, shuffled, [])
        plants.append((label, crib_case(base, answer, k, "space", label), answer, CASE_CPU))
        nulls.append((label, crib_case(shuffle, answer, k, "space", label), None, CONTROL_CPU))
        draws[label] = dict(edition=spec["id"], answer=pin(answer_path), source=pin(source),
                            offsets=offsets, shuffle_attempts=attempts, adjacent_count_by_row=adjacency)
    return plants, nulls, draws


def fresh():
    end = begin("STAGE4")
    if read(OUT / "STAGE3.json")["status"] != "PASS":
        checkpoint("STAGE4", status="GATED", reason="Stage 3 did not pass.", cases_run=0)
        return
    commit = check_freeze()
    seed_commit = pushed_commit(SEEDS)
    plan = read(SEEDS)
    k = plan["k"]
    assert plan["freeze_commit"] == commit
    plants, nulls, draws = fresh_cases(k, plan["seeds"])
    write(OUT / "FRESH_DRAWS.json", dict(draws=draws, seeds_commit=seed_commit, checkpoint=clock()))
    plant_batch = run_batch("FRESH", plants, k, end, commit)
    null_batch = run_batch("FRESH_SHUFFLES", nulls, k, end, commit)
    incomplete = any(batch["status"] != "COMPLETE" for batch in (plant_batch, null_batch))
    reads = sum(row["read"] for row in plant_batch["cases"].values())
    control = [row["solver"] for row in null_batch["cases"].values()]
    checkpoint("STAGE4", status="AWAKE_LIMIT" if incomplete else "OPENED_PASS" if reads >= 3 else "OPENED_FAIL",
               reads=reads, total=4, k=k, seeds_commit=seed_commit,
               shuffle_keys=sum(bool(s["mechanical_keys"]) for s in control),
               shuffle_exhausted_keyless=sum(s["exhausted"] and not s["mechanical_keys"] for s in control),
               shuffle_keyless_cpu_capped=sum(s["cap_reason"] == "CPU" and not s["mechanical_keys"] for s in control),
               unstarted_plants=plant_batch["unstarted"], unstarted_shuffles=null_batch["unstarted"])


def near_schedules(tree, schedule, label):
    index = defaultdict(list)
    all_shifts = set()
    for m, row in enumerate(schedule):
        for t, cell in enumerate(tree[m]):
            index[cell].append((m, t))
        all_shifts.update((tree[m][t], tree[m][dest]) for t, dest in shifts(row))

    def spectators(cells):
        return sum(len(index[cell]) for cell in cells)

    def flip(cells):
        alternative = [list(row) for row in schedule]
        edit = []
        for cell in cells:
            for m, t in index[cell]:
                alternative[m][t] = not alternative[m][t]
                edit.append([m, t, alternative[m][t]])
        return alternative, edit

    moves = ordered(all_shifts, label, "near-shift", spectators)
    assert moves
    one = flip(moves[0])
    pair = next((left, right) for left, right in combinations(moves, 2)
                if len(set(left + right)) == 4)
    two = flip(pair[0] + pair[1])
    existing = {cell for cell, refs in index.items() if schedule[refs[0][0]][refs[0][1]]}
    added = flip(ordered(set(index) - existing, label, "near-add",
                         lambda cell: len(index[cell]))[:1])
    removed = flip(ordered(existing, label, "near-remove", lambda cell: len(index[cell]))[:1])

    swaps = []
    for left, right in combinations(range(len(schedule)), 2):
        fork = next((i for i, (x, y) in enumerate(zip(tree[left], tree[right], strict=True))
                     if x != y), len(schedule[left]))
        if fork == 0 or schedule[left][fork:] == schedule[right][fork:]:
            continue
        alt = [list(row) for row in schedule]
        alt[left][fork:], alt[right][fork:] = alt[right][fork:], alt[left][fork:]
        if consistent(alt, tree):
            swaps.append((left, right, fork))
    left, right, fork = ordered(swaps, label, "near-swap", lambda item: -item[2])[0]
    alt = [list(row) for row in schedule]
    alt[left][fork:], alt[right][fork:] = alt[right][fork:], alt[left][fork:]
    return dict(shift=one, double_shift=two, add=added, remove=removed,
                swap=(alt, dict(bodies=[left, right], first_swapped_index=fork)))


def near():
    end = begin("STAGE5")
    k = read(OUT / "STAGE2.json")["lowest_reading_k"]
    if k is None or hard_end() - awake() < 1800:
        reason = "No C-space reading rung." if k is None else "Fewer than 30 awake minutes remained."
        checkpoint("STAGE5", status="GATED", reason=reason, cases_run=0)
        return
    commit = check_freeze()
    tasks, edits = [], {}
    for label in DEV:
        plant, answer = load_case(frozen_prior(), label, "plant")
        space = plant["a"] - 1
        base = masks(answer["plaintext"], k, space)
        tree = schedule_tree(plant, k)
        for kind, (schedule, edit) in near_schedules(tree, base, label).items():
            assert consistent(schedule, tree) and any(tuple(r) != b for r, b in zip(schedule, base, strict=True))
            tag = f"{label}-{kind}"
            plain = with_schedule(answer["plaintext"], schedule, space)
            tasks.append((tag, crib_case(plant, answer, k, "space", label, plain), answer, NEAR_CPU))
            edits[tag] = edit
    write(OUT / "NEAR_PLAN.json", dict(k=k, edits=edits, checkpoint=clock()))
    batch = run_batch("NEAR", tasks, k, end, commit, near=True)
    cases = batch["cases"]
    exhausted = [row["solver"]["cpu_seconds"] for row in cases.values() if row["solver"]["status"] == "KEYLESS"]
    times = [row["solver"]["cpu_seconds"] for row in cases.values()]
    cpu = sum(times)
    exhausted_rate = len(exhausted) * 3600 / cpu if cpu else 0
    attempt_rate = len(times) * 3600 / cpu if cpu else 0
    projected = 96 * exhausted_rate
    checkpoint("STAGE5", status=batch["status"], k=k, cases_run=len(cases),
               exhausted=len(exhausted), cpu_capped=sum(row["solver"]["cap_reason"] == "CPU" for row in cases.values()),
               awake_capped=sum(row["solver"]["cap_reason"] == "AWAKE" for row in cases.values()),
               false_reads=[dict(case=tag, replay=row["all_nine_reencrypted"],
                                 keys=row["solver"]["mechanical_keys"],
                                 max_agreement=row["max_aligned_agreement_among_near_keys"])
                            for tag, row in cases.items() if row["solver"]["mechanical_keys"]],
               median_cpu_seconds=median(times) if times else None,
               exhausted_median_cpu_seconds=median(exhausted) if exhausted else None,
               cpu_seconds=cpu, screened_wrong_guesses_per_cpu_hour=attempt_rate,
               exhausted_wrong_guesses_per_cpu_hour=exhausted_rate,
               projected_48h_two_worker_screens=96 * attempt_rate,
               projected_48h_two_worker_exhaustions=projected,
               guess_lists_for_half_and_90_percent=SCHEDULE_PRIOR[k],
               projected_fraction_of_each_list={lang: [projected / size for size in sizes]
                                                for lang, sizes in SCHEDULE_PRIOR[k].items()})


def main():
    parser = ArgumentParser(description=__doc__)
    stages = dict(controls=controls, draw=draw, fresh=fresh, near=near)
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    environment(WORK / "tmp")
    stages[args.stage]()


if __name__ == "__main__":
    main()
