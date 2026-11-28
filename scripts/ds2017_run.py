"""Run the archived opening-decision ladder using at most two native workers."""
from collections import deque
from itertools import permutations
from subprocess import Popen, check_output, run
import sys
import time

from ds2017_schedules import (
    cheapest_extension, depth_of, flags_at_cut, matching_count_control, opening_nodes,
)
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from md2014_data import ARCHIVES, OUT as MD, PLANTS, affine_distance, seed, serialize, wb_wire
from os1967_filter import Census
from wb2008_cases import seed as wb_seed
from wb2008_model import detector_edges, encode, prefix_schedule, replay, score

OUT = ROOT / "results/deckseed_2017_20261128"
WORK = OUT / "generated"
WB = MD / "generated/wb2008-v1"
DS = WORK / "ds2017-window"
RUNGS = ("all", 8, 5, 3, 2, 1)
ARMS = ("EN12", "FI12", "FI16")
DEPTHS = (12, 18, 24)
START = read(OUT / "START.json")


def checkpoint(name, **fields):
    write(OUT / f"{name}.json", dict(utc=utc(), awake_s=round(awake() - START["start_awake"], 3),
                                        **fields))
    print(name, fields.get("status", ""), flush=True)


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("awake stage cap")


def compile_seeded(path, *options):
    with (ROOT / "scripts/ds2017_md2014.patch").open("rb") as patch:
        derived = check_output(["patch", "-s", "-o", "-", "scripts/md2014_window.cpp"], stdin=patch, timeout=10)
    (WORK / "ds2017_md2014.inc").write_bytes(derived)
    run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
         "-I", "scripts", "-I", str(WORK), *options,
         "scripts/ds2017_window.cpp", "-o", str(path)], check=True, timeout=60)


def read_archives():
    specs = read(MD / "STAGE2_PACKETS.json")["cases"]
    pairs = {}
    for case in PLANTS:
        specs_for_case = specs[case]
        packet, answer = (read(ROOT / verify(specs_for_case[key])["path"]) for key in ("packet", "answer"))
        pairs[case] = packet, answer
    return specs, pairs


def wire(mode, packet, flags, cap, deadline, label, deck=None, site=None, seed_value=None):
    move = packet["move"]
    original = wb_wire(mode, packet, move, cap, deadline, label)
    if seed_value is not None:
        header, _, payload = original.partition("\n")
        fields = header.split()
        fields[1] = str(seed_value)
        original = " ".join(fields) + "\n" + payload
    if mode == "fixed":
        assert deck is not None
        head, _, _ = original.rpartition(" ".join(map(str, move)) + "\n")
        original = head + serialize([deck, move])
    return original + serialize(flags) + (serialize([deck, [site]]) if site is not None else "")


def native(binary, packet, capture_deadline):
    return run([binary], input=packet, text=True, capture_output=True, check=True,
               timeout=max(1, capture_deadline - awake())).stdout.splitlines()


def parse_probe(line):
    kind, used, number, *sites = line.split()
    assert kind == "probe" and int(number) == len(sites)
    return float(used), list(map(int, sites))


def parse_key(line, deck, move, found_cpu=None):
    match, guide, pairs, wrong, site = map(int, line.split())
    return dict(score=match, guide=guide, pairs=pairs, wrong_flags=wrong, site=site,
                deck=list(map(int, deck.split())), move=list(map(int, move.split())),
                found_cpu_s=found_cpu)


def check_key(packet, flags, key, size=27):
    assert key["move"] == packet["move"]
    cipher = packet["ciphertext"]
    value = replay(cipher, key["deck"], key["move"], key["site"], flags, size)
    assert bool(value) == (key["score"] >= 0)
    if value is None:
        return 0
    trace, bank = value
    assert score(trace, detector_edges(packet["windows"])) == key["score"] == key["pairs"]
    assert key["wrong_flags"] == 0
    readers = [site for site in bank if site != key["site"]] + [key["site"]]
    name = {site: label for label, site in enumerate(readers)}
    assert encode([[name[site] for site in row] for row in trace], key["deck"], key["move"], readers) == cipher
    return len(cipher)


def masks_from_plain(plain, space):
    return [sum(1 << clock for clock, letter in enumerate(row) if letter == space) for row in plain]


def archived_flags(packet, answer):
    ciphertext, plaintext = packet["ciphertext"], answer["plaintext"]
    ceiling = prefix_schedule(packet, plaintext)
    ends = [sum(flag >= 0 for flag in row) for row in ceiling]
    nodes = tuple(opening_nodes(ciphertext, ends))
    masks = masks_from_plain(plaintext, 26)
    full, count = flags_at_cut(ciphertext, nodes, masks, None)
    assert full == ceiling
    flags = {str(k): (ceiling, count) if k == "all" or k >= count
             else flags_at_cut(ciphertext, nodes, masks, k) for k in RUNGS}
    return nodes, ends, flags


def toy_check(deadline):
    executable = WORK / "ds2017-toy"
    compile_seeded(executable, "-DWB_CARDS=7", "-DWB_READERS=3")
    deck, move, bank = [4, 2, 3, 0, 6, 1, 5], [0, 1, 2, 3, 4, 5, 6], [0, 2, 4]
    plain = [[0, 2, 1, 0, 2, 0, 1], [0, 2, 0, 1, 2, 1, 0], [1, 0, 2, 2, 1, 0, 1]]
    glyphs = encode(plain, deck, move, bank)
    # Relabel the toy space as 26 only for the archived ceiling wrapper.
    words = [[26 if a == 2 else a for a in row] for row in plain]
    packet = dict(ciphertext=glyphs, move=move, windows=[(0, 5, 1, 5, 1), (1, 4, 2, 4, 1)])
    nodes = tuple(opening_nodes(glyphs, [5, 5, 4]))
    masks = masks_from_plain(words, 26)
    ceiling = prefix_schedule(packet, words)
    full, total = flags_at_cut(glyphs, nodes, masks, None)
    assert full == ceiling and total < sum(flag == 1 for row in full for flag in row)
    probe_checks = 0
    for k in range(1, total + 1):
        flags = full if k == total else flags_at_cut(glyphs, nodes, masks, k)[0]
        cropped = [[g for g, f in zip(row, flags_row, strict=True) if f >= 0]
                   for row, flags_row in zip(glyphs, flags, strict=True)]
        kept = parse_probe(native(executable, wire("probe", packet, flags, 0, deadline, f"toy/{k}"),
                                  deadline)[0])[1]
        for site in range(7):
            possible = any(replay(cropped, list(q), move, site, [f[:len(y)] for f, y in zip(flags, cropped)],
                                  size=3) for q in permutations(range(7)))
            if possible:
                assert site in kept
            probe_checks += 1
    swapped = deck.copy()
    swapped[0], swapped[1] = swapped[1], swapped[0]
    header, *rows = native(executable, wire("polish", packet, ceiling, 4, deadline, "toy/polish",
                                           swapped, bank[-1]), deadline)
    assert header.split()[2:4] == ["0", "1"]
    keys = parse_md(rows, 0)
    assert any(item["deck"] == deck and item["site"] == bank[-1] for item in keys)
    assert all(check_key(packet, ceiling, item, 3) == 3 for item in keys)
    return dict(shared_space_count=total, full_equals_wb_flags=True, exhaustive_space_site_checks=probe_checks,
                polish_witnesses=len(keys), patched_build=pin(executable))


def intake():
    deadline = START["start_awake"] + 1500
    check(deadline)
    wb_protocol = read(ROOT / ARCHIVES["wb"][1] / "PROTOCOL.json")
    md_protocol = read(MD / "PROTOCOL.json")
    md_window = next(item for item in md_protocol["binaries"] if item["path"].endswith("/md2014-window"))
    builds = [verify(wb_protocol["executable"], WB), verify(md_window)]
    compile_seeded(DS)
    builds.append(pin(DS))
    specs, pairs = read_archives()
    rows = {}
    for case, (packet, truth) in pairs.items():
        check(deadline)
        assert packet["move"] == truth["separator_row"]
        assert encode(truth["plaintext"], truth["q"], truth["separator_row"], truth["sites"]) == packet["ciphertext"]
        _, _, flags = archived_flags(packet, truth)
        ceiling, count = flags["all"]
        lines = native(WB, wire("fixed", packet, ceiling, 0, deadline, f"intake/{case}", truth["q"]), deadline)
        key = parse_key(*lines[1:4])
        assert key["deck"] == truth["q"] and key["site"] == truth["sites"][-1]
        assert check_key(packet, ceiling, key) == 9
        rows[case] = dict(cells=sum(map(len, packet["ciphertext"])), reencrypted_bodies=9,
                          shared_pre_window_spaces=count, exact_window_score=key["score"],
                          packet=specs[case]["packet"], key=specs[case]["answer"])
    toy = toy_check(deadline)
    checkpoint("STAGE0", status="PASS", builds=builds, rows=rows, toy=toy, free_bytes=free_disk())


def prepare_case(case, packet, truth, priors, deadline):
    glyphs = packet["ciphertext"]
    tree, ends, flags = archived_flags(packet, truth)
    ranks = {str(k): {} for k in RUNGS}
    wrong = {}
    native_prior = "EN12" if case.startswith("en") else "FI16"
    max_depth = max(ends)
    for depth in (*DEPTHS, max_depth):
        cropped = [row[:depth] for row in glyphs]
        assert all(len(row) == depth for row in cropped)
        nodes = tuple((clock, bodies) for clock, bodies in tree if clock < depth)
        for prior in ARMS:
            check(deadline)
            census = Census(cropped, priors[prior]["costs"], lambda: check(deadline))
            try:
                for rung, (expected, target) in flags.items():
                    if (rung == "all") != (depth == max_depth):
                        continue
                    if depth < depth_of(expected):
                        row = dict(status="too_shallow")
                    else:
                        schedule = cheapest_extension(census, expected)
                        if schedule is None:
                            row = dict(status="outside_support")
                        else:
                            position = census.rank(schedule)
                            assert position is not None
                            row = dict(status="ranked", rank=position)
                    ranks[rung].setdefault(prior, {})[str(depth)] = row
                if prior != native_prior:
                    continue
                if depth == max_depth:
                    expected, target = flags["all"]
                    alternate = matching_count_control(census, nodes, target, expected)
                    control, count = flags_at_cut(glyphs, tree, alternate, None)
                    assert count == target and control != expected
                    wrong["all"] = (control, dict(prior=prior, depth=depth, matched_count_minimum=True))
                    continue
                for index in range(1, 257):
                    if len(wrong) == len(RUNGS) - 1:
                        break
                    try:
                        _, schedule = census.unrank(index)
                    except IndexError:
                        break
                    for rung, (expected, target) in flags.items():
                        if rung == "all" or rung in wrong:
                            continue
                        control, count = flags_at_cut(glyphs, nodes, schedule, target)
                        if count == target and control != expected:
                            wrong[rung] = (control, dict(prior=prior, depth=depth, rank=index))
                if depth == DEPTHS[-1]:
                    for rung, (expected, target) in flags.items():
                        if rung == "all" or rung in wrong:
                            continue
                        alternate = matching_count_control(census, nodes, target, expected)
                        control, count = flags_at_cut(glyphs, nodes, alternate, target)
                        assert count == target and control != expected
                        wrong[rung] = (control, dict(prior=prior, depth=depth, matched_count_minimum=True))
            finally:
                census.clear()
    assert set(wrong) == set(flags)
    return flags, wrong, ranks


def parse_md(rows, elapsed):
    assert len(rows) % 4 == 0
    return [parse_key(*rows[i + 1:i + 4], elapsed + float(rows[i])) for i in range(0, len(rows), 4)]


def ordering(key):
    return key["score"], key["guide"]


def run_branch(case, rung, kind, packet, flags, answer, cap, deadline, probe):
    used, available = probe
    calls, proposals, legal = [], {}, {}
    label = f"{case}-{rung}-{kind}"
    path = WORK / "runs" / label
    path.mkdir(parents=True, exist_ok=True)

    def call(mode, budget, binary, deck=None, site=None):
        nonlocal used
        stem = path / f"{len(calls)}-{mode}"
        native_seed = wb_seed(f"ceiling/{case}") if mode == "ceiling" else seed(f"step2017/{case}/{stem.name}")
        stem.with_suffix(".in").write_text(wire(mode, packet, flags, budget, deadline, case, deck, site,
                                               seed_value=native_seed))
        yield binary, stem
        header, *rows = stem.with_suffix(".out").read_text().splitlines()
        fields = header.split()
        elapsed = used
        if mode == "ceiling":
            cpu, awake_cap = float(fields[0]), bool(int(fields[1]))
            assert len(rows) == 3
            items = [parse_key(*rows, elapsed + cpu)]
            counts = dict(nodes=int(fields[10]), leaves=int(fields[11]), exhaustive=bool(int(fields[14])))
        else:
            assert fields[0] == mode
            cpu, awake_cap = float(fields[1]), bool(int(fields[2]))
            items = parse_md(rows, elapsed)
            if mode == "search":
                moves, epochs, shortlist, exact = map(int, fields[3:])
                assert len(items) == shortlist + exact
                counts = dict(proposals=moves, epochs=epochs, shortlist=shortlist, legal=exact)
            else:
                complete, sites, singles, doubles, exact = map(int, fields[3:])
                assert len(items) == exact
                counts = dict(complete=bool(complete), sites=sites, singles=singles, doubles=doubles, legal=exact)
        used += cpu
        calls.append(dict(mode=mode, cpu_s=cpu, awake_capped=awake_cap, requested_cpu_s=budget, **counts))
        for item in items:
            key = tuple(item["deck"]), item["site"]
            if item["score"] >= 0 and key not in legal:
                assert check_key(packet, flags, item) == 9
                legal[key] = item
            if key not in proposals or ordering(item) > ordering(proposals[key]):
                proposals[key] = item
        return items

    if available:
        ceiling = (yield from call("ceiling", cap * .5, WB))[0]
        remaining = cap * .7 - used - .05
        if remaining > .15 and awake() < deadline:
            yield from call("search", remaining, DS, ceiling["deck"], ceiling["site"])
        by_deck = {}
        for center in sorted(proposals.values(), key=ordering, reverse=True):
            by_deck.setdefault(tuple(center["deck"]), center)
        centers = list(by_deck.values())[:4]
        for i, center in enumerate(centers):
            remaining = (cap - used - .25) / (len(centers) - i)
            if remaining <= .1 or awake() >= deadline:
                break
            yield from call("polish", remaining, DS, center["deck"], center["site"])

    selected = max(proposals.values(), key=ordering, default=None)
    if selected:
        check_key(packet, flags, selected)
    distances = [(item, affine_distance(item["deck"], answer["q"])["transpositions"])
                 for item in legal.values()]
    exact_times = [item["found_cpu_s"] for item, dist in distances if dist == 0]
    outputs = dict(selected=selected, exact_witnesses=list(legal.values()))
    output = path / "witness.json"
    write(output, outputs)
    return dict(sheet=case, k=rung, condition=kind, status="PREFIX_INFEASIBLE" if not available else "SEARCHED",
                cpu_s=used, budget_cpu_s=cap, calls=calls, viable_space_sites=len(available),
                probe_cpu_s=probe[0], reencrypting_decks=len(legal),
                selected_swaps=affine_distance(selected["deck"], answer["q"])["transpositions"] if selected else None,
                exact_deck=bool(exact_times), exact_cpu_s=min(exact_times, default=None), witness=pin(output))


def ladder():
    free_disk()
    start_checkpoint = read(OUT / "STAGE1_START.json")
    deadline = (start_checkpoint["deadline_awake"] if start_checkpoint else
                min(awake() + 4200, START["start_awake"] + 12600 - 180))
    check(deadline)
    if not start_checkpoint:
        checkpoint("STAGE1_START", status="RUNNING", deadline_awake=deadline, free_bytes=free_disk())
    prior_file = ROOT / "results/opensched_1967_20261128/RULE.json"
    priors = read(prior_file)["prior"]
    _, pairs = read_archives()
    prepared = read(WORK / "prepared.json") or {}
    for case, (packet, truth) in pairs.items():
        if case in prepared:
            continue
        flags, wrong, ranks = prepare_case(case, packet, truth, priors, deadline)
        probes = {}
        for rung, (expected, _) in flags.items():
            for label, schedule in (("true", expected), ("wrong", wrong[rung][0])):
                reply = native(DS, wire("probe", packet, schedule, 0, deadline, f"{case}/{rung}/{label}"), deadline)
                probes[f"{rung}/{label}"] = parse_probe(reply[0])
            assert truth["sites"][-1] in probes[f"{rung}/true"][1]
        prepared[case] = dict(flags=flags, wrong=wrong, ranks=ranks, probes=probes)
        write(WORK / "prepared.json", prepared)
        print("prepared", case, flush=True)

    control_searches = sum(bool(data["probes"][f"{k}/wrong"][1]) for data in prepared.values() for k in RUNGS)
    # A wrong seed proved impossible needs only its probe. Surviving controls get
    # an equal pilot sub-budget so that every true arm has its full 300 CPU cap.
    control_cap = min(300, 360 / max(1, control_searches))
    previous_plan = read(OUT / "STAGE1_PLAN.json")
    if previous_plan:
        verify(previous_plan["archived"])
        verify(previous_plan["prior"])
    else:
        checkpoint("STAGE1_PLAN", status="READY", prior=pin(prior_file), generator_depths=DEPTHS,
                   true_cap_cpu_s=300, surviving_wrong_cap_cpu_s=control_cap, surviving_wrong=control_searches,
                   archived=pin(WORK / "prepared.json"), rung_order=RUNGS, max_workers=2)
    queue = deque()
    for k in RUNGS:
        for case, (packet, truth) in pairs.items():
            data = prepared[case]
            for kind, flags, cap in (("true", data["flags"][str(k)][0], 300),
                                     ("wrong", data["wrong"][str(k)][0], control_cap)):
                label = f"{k}/{case}/{kind}"
                queue.append((label, run_branch(case, k, kind, packet, flags, truth, cap, deadline,
                                               data["probes"][f"{k}/{kind}"])))
    rows, active, errors = {}, {}, {}

    def advance(label, branch):
        try:
            binary, stem = next(branch)
            with stem.with_suffix(".in").open() as stdin, stem.with_suffix(".out").open("w") as stdout, \
                 stem.with_suffix(".log").open("w") as stderr:
                active[label] = (branch, Popen([binary], stdin=stdin, stdout=stdout, stderr=stderr), stem)
        except StopIteration as done:
            rows[label] = done.value
            print(label, done.value["status"], round(done.value["cpu_s"], 3), done.value["selected_swaps"],
                  done.value["exact_deck"], flush=True)
            write(WORK / "progress.json", rows)
        except Exception as error:
            errors[label] = repr(error)
            print(label, errors[label], flush=True)

    try:
        while (queue or active) and awake() < deadline + 2:
            for label, (branch, child, stem) in list(active.items()):
                if child.poll() is None:
                    continue
                del active[label]
                if child.returncode:
                    errors[label] = stem.with_suffix(".log").read_text()
                else:
                    advance(label, branch)
            while queue and len(active) < 2 and awake() < deadline:
                free_disk()
                advance(*queue.popleft())
            if not active and awake() >= deadline:
                break
            if active:
                time.sleep(.25)
    finally:
        for _, child, _ in active.values():
            if child.poll() is None:
                child.kill()
            child.wait()
    missing = [label for label, _ in queue] + list(active)
    summary = {}
    for k in RUNGS:
        summaries = {}
        for case in PLANTS:
            data = prepared[case]
            summaries[case] = dict(positive_nodes=data["flags"][str(k)][1],
                                   fixed_cells=sum(f >= 0 for row in data["flags"][str(k)][0] for f in row),
                                   ranks=data["ranks"][str(k)], wrong_generator=data["wrong"][str(k)][1],
                                   true=rows.get(f"{k}/{case}/true"), wrong=rows.get(f"{k}/{case}/wrong"))
        summary[str(k)] = summaries
    checkpoint("STAGE1", status="COMPLETE" if not (missing or errors) else "INCOMPLETE", rungs=summary,
               errors=errors, missing=missing, total_native_cpu_s=sum(item["cpu_s"] for item in rows.values()),
               controller_cpu_s=time.process_time())


def main():
    environment(WORK / "tmp")
    interruptible()
    action = {"intake": intake, "ladder": ladder}[sys.argv[1]]
    action()


if __name__ == "__main__":
    main()
