"""Measure when fixed-move puzzle fits refute wrong space prefixes."""

from collections import Counter
from hashlib import sha256
from itertools import accumulate, pairwise, permutations
from math import ceil
from random import Random
from statistics import median
import subprocess
import sys
from time import process_time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/fliprefute_2044_20261128"
WORK = OUT / "generated"
OLD = ROOT / "results/deckrung_2039_20261128"
TRIM = ROOT / "results/windowimply_2013_20261128/FREEZE.json"
TAGS = ("en2", "en11", "fi1", "fi2")
HORIZONS = (0, 4, 8, 16, 32, 64)
REVISION = "7ee8033b2"
COMPILE = ("clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror")

from cz1759_model import prefix_lengths
from sp2027_model import MAX_WORD, Schedule, edges, prefix_edges
from wb2008_model import replay
from wd2007_model import inverse


def seed(label):
    return int.from_bytes(sha256(f"fliprefute-2044/v1/{label}".encode()).digest()[:8], "big")


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["awake_cap_s"] - 90


def check():
    if awake() >= deadline():
        raise TimeoutError("Reached the measured awake limit's closeout reserve")


def receipt(name, **fields):
    entry = dict(utc=utc(), awake_s=round(awake() - read(OUT / "START.json")["start_awake"], 3),
                 **fields)
    write(OUT / f"{name}.json", entry)
    print(name, entry.get("status"), entry["awake_s"], flush=True)
    return entry


def wire(rows):
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def execute(command, data=None):
    check()
    result = subprocess.run(command, input=data, text=True, capture_output=True,
                            timeout=max(1, deadline() - awake()))
    if result.returncode:
        raise RuntimeError(f"{command[0]} returned {result.returncode}\n{result.stderr}")
    return result.stdout.splitlines()


def limited_source(source):
    """Preserve the pinned fitter and add a node budget and sparse-flag support."""
    source, entry, _ = source.partition("\nint main() {")
    assert entry
    changes = {
        "    bool capped = false;":
            "    bool capped = false;\n    uint64_t node_cap = UINT64_MAX;",
        "        if ((++nodes & 63) == 1 && timer.over()) {":
            "        if (nodes == node_cap || ((nodes & 63) == 0 && timer.over())) {",
        "        std::array<std::array<int, 9>, Cards> fronts{};":
            "        ++nodes;\n        std::array<std::array<int, 9>, Cards> fronts{};",
        "                if (!add_site(bank, site)) return;":
            "                const int flag = packet.flags[body[cursor.index]];\n"
            "                if (flag >= 0 && flag != (site == Space)) return;\n"
            "                if (!add_site(bank, site)) return;",
    }
    for old, new in changes.items():
        assert source.count(old) == 1
        source = source.replace(old, new)
    return source


def build():
    build_dir = WORK / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    old_pins = read(OLD / "STAGE1.json")["builds"]
    for name in ("rg2039_deck.cpp", "sd2019_v1.cpp", "sd2019_wb.cpp"):
        path = ROOT / "scripts" / name
        committed = subprocess.check_output(["git", "show", f"{REVISION}:scripts/{name}"])
        assert path.read_bytes() == committed
    verify(old_pins["source"])
    source = ROOT / "scripts/rg2039_deck.cpp"
    rebuilt = build_dir / "rg2039-deck"
    execute([*COMPILE, source, "-o", rebuilt])
    verify(old_pins["executable"], rebuilt)

    derived = build_dir / "fr2044_deck_limited.cpp"
    derived.write_text(limited_source(source.read_text()))
    cpp = ROOT / "scripts/fr2044_dfs.cpp"
    native = build_dir / "fr2044-dfs"
    execute([*COMPILE, "-I", build_dir, "-I", ROOT / "scripts", cpp, "-o", native])
    toy_defines = ("-DWB_CARDS=6", "-DWB_READERS=2")
    execute([*COMPILE, *toy_defines, source, "-o", build_dir / "rg2039-deck-toy"])
    execute([*COMPILE, *toy_defines, "-I", build_dir, "-I", ROOT / "scripts", cpp,
             "-o", build_dir / "fr2044-dfs-toy"])
    return {name: pin(build_dir / name) for name in (rebuilt.name, native.name, derived.name,
                                                      "rg2039-deck-toy", "fr2044-dfs-toy")}


def toy_packet(rng, index):
    """Step 2039's six-card generator, with independent per-case seeds."""
    while True:
        deck = rng.sample(range(6), 6)
        move = list(range(6))
        a, b = rng.sample(range(6), 2)
        move[a], move[b] = move[b], move[a]
        forbidden = inverse(move)[5]
        if forbidden:
            break
    sites = [0, rng.choice([x for x in range(2, 5) if x != forbidden])]
    text = [[rng.randrange(2) for _ in range(n)] for n in (5, 6, 7)]
    ciphertext = []
    for body in text:
        state = deck
        glyphs = []
        for flag in body:
            glyphs.append(state[sites[1 - flag]])
            state = state[1:] + state[:1]
            if flag:
                state = [state[p] for p in move]
        ciphertext.append(glyphs)
    flags = [[flag if t < end else -1 for t, flag in enumerate(row)]
             for row, end in zip(text, [rng.randrange(1, 7) for _ in text], strict=True)]
    assert replay(ciphertext, deck, move, 0, flags, size=2)
    if index % 3 == 0:
        flags[rng.randrange(len(flags))][0] ^= 1
    sparse = [row[:] for row in flags]
    for b, row in enumerate(sparse):
        row[0] = -1
        row[-1] = text[b][-1] ^ (index % 2)
    return ciphertext, move, flags, sparse


def parse_check(line):
    label, witnesses, cap, nodes, cpu = line.split()
    capped = bool(int(cap))
    return label, dict(status="FIT" if int(witnesses) else "CAPPED" if capped else "NO_DECK",
                       witnesses=int(witnesses), capped=capped, deck_nodes=int(nodes), cpu_s=float(cpu))


def batch_wire(glyphs, move, groups, clauses):
    return wire([[deadline()], [len(glyphs), 0], *([len(row), *row] for row in glyphs),
                 move, [len(groups), len(clauses)], *([len(g), *g] for g in groups),
                 *([len(c), *c] for c in clauses)])


def toy_checks():
    rows = []
    cpu = 0
    keys = tuple(permutations(range(6)))
    for index in range(12):
        draw = seed(f"oracle/{index}")
        glyphs, move, contiguous, sparse = toy_packet(Random(draw), index)
        counts = []
        for flags in (contiguous, sparse):
            expected = {key for key in keys if replay(glyphs, list(key), move, 0, flags, size=2)}
            counts.append(len(expected))
            if flags is contiguous:
                data = wire([[2, deadline()], [len(glyphs), 0],
                             *([len(row), *row] for row in glyphs), *flags, move])
                lines = execute([WORK / "build/rg2039-deck-toy"], data)
                runtime, cap, _ = lines[0].split()
                cpu += float(runtime)
                decks = [tuple(map(int, row.split())) for row in lines[1:]]
                assert not int(cap) and len(decks) == len(set(decks)) == min(2, len(expected))
                assert set(decks) <= expected
            flat = [flag for row in flags for flag in row]
            ids = [(i, flag) for i, flag in enumerate(flat) if flag >= 0]
            data = batch_wire(glyphs, move, [[i] for i, _ in ids], [])
            data += wire([["check", "toy", 0, "".join(str(flag) for _, flag in ids) or "-"]])
            result = parse_check(execute([WORK / "build/fr2044-dfs-toy"], data)[0])[1]
            assert not result["capped"] and result["witnesses"] == min(2, len(expected))
            cpu += result["cpu_s"]
        rows.append(dict(seed=draw, contiguous_exact_count=counts[0], sparse_exact_count=counts[1]))
    assert all(any(row[key] == 0 for row in rows)
               for key in ("contiguous_exact_count", "sparse_exact_count"))
    return dict(rows=rows, enumerated_decks=24 * len(keys), solver_cpu_s=cpu)


def clauses_for(paths):
    adjacency = {tuple(sorted({-a - 1, -b - 1})) for row in paths for a, b in pairwise(row)}
    runs = {tuple(sorted({v + 1 for v in row[t:t + MAX_WORD + 1]}))
            for row in paths for t in range(len(row) - MAX_WORD)}
    return sorted(adjacency | runs)


def archive(tag):
    planned = read(OLD / "RUNG_PLAN.json")["rows"][tag]
    folder = OLD / "generated/jobs" / f"{tag}-B9-truth"
    paths = [folder / file for file in ("stdin.txt", "stdout.txt")]
    manifest = {file["path"]: file for file in read(OLD / "RETAINED.json")["files"]}
    pins = [verify(manifest[str(path.relative_to(ROOT))]) for path in paths]
    rows = [list(map(int, line.split())) for line in paths[0].read_text().splitlines()[1:]]
    assert rows[0] == [9, 0] and len(rows) == 20
    glyphs = [row[1:] for row in rows[1:10]]
    flags, move = rows[10:19], rows[19]
    starting_deck = list(map(int, paths[1].read_text().splitlines()[1].split()))
    assert sorted(starting_deck) == list(range(83)) and replay(glyphs, starting_deck, move, 0, flags)
    cut = planned["rungs"]["B9"]["cut"]
    assert all(all((flag >= 0) == (i < end) for i, flag in enumerate(row))
               for row, end in zip(flags, cut, strict=True))
    opening = prefix_edges(prefix_lengths(glyphs))
    copies = edges(read(TRIM)["layout"]["windows"])
    model = Schedule(glyphs, cut, opening, copies)
    opening_cells = sorted({cell for edge in opening for cell in edge},
                           key=lambda cell: (cell[1], cell[0]))
    order = list(dict.fromkeys(model.at[cell] for cell in opening_cells + [
        (b, t) for b in planned["body_order_zero_based"] for t in range(cut[b])]))
    rank = {v: i for i, v in enumerate(order)}
    groups = [model.groups[v] for v in order]
    bits = []
    for group in groups:
        values = {flags[b][t] for b, t in group}
        assert values in ({0}, {1})
        bits.append(values.pop())
    paths = [[rank[v] for v in row] for row in model.paths]
    clauses = clauses_for(paths)
    offsets = [0, *accumulate(map(len, glyphs))]
    flat_groups = [[offsets[b] + t for b, t in group] for group in groups]
    return dict(glyphs=glyphs, move=move, groups=groups, flat_groups=flat_groups, bits=bits,
                paths=paths, clauses=clauses, inputs=pins, body_order=planned["body_order_zero_based"],
                opening_groups=len({model.at[cell] for cell in opening_cells}))


def violated(bits, clauses):
    return {clause for clause in clauses
            if not any(bits[abs(lit) - 1] == (lit > 0) for lit in clause)}


def bitstring(bits):
    return "".join(map(str, bits)) or "-"


def flip(bits, positions):
    changed = bits[:]
    for pos in positions:
        changed[pos] ^= 1
    return changed


def one_per_stratum(candidates, count, rng):
    assert len(candidates) >= count
    return [rng.choice(candidates[i * len(candidates) // count:(i + 1) * len(candidates) // count])
            for i in range(count)]


def sample(tag, layout):
    bits, groups, clauses = (layout[k] for k in ("bits", "groups", "clauses"))
    waivers = violated(bits, clauses)
    strict = Counter()
    eligible = {"tied": [], "untied": [], "double": []}
    for pos, group in enumerate(groups):
        cases = [("tied" if len(group) > 1 else "untied", (pos,))]
        if pos + 1 < len(bits):
            cases.append(("double", (pos, pos + 1)))
        for kind, changes in cases:
            bad = violated(flip(bits, changes), clauses)
            strict[kind] += not bad
            if not bad - waivers:
                eligible[kind].append(changes)
    draw = seed(f"pilot/{tag}")
    rng = Random(draw)
    probes = []
    for kind, count in (("tied", 20), ("untied", 20), ("double", 10)):
        chosen = one_per_stratum(eligible[kind], count, rng)
        probes.extend(dict(id=f"{kind}-{i:02}", kind=kind, flips=positions,
                           strict=not violated(flip(bits, positions), clauses),
                           cells=[groups[p] for p in positions])
                      for i, positions in enumerate(chosen))
    selected = [f"{kind}-{i:02}" for kind in ("tied", "untied")
                for i in one_per_stratum(list(range(20)), 10, rng)]
    return dict(seed=draw, n=len(bits), inputs=layout["inputs"], groups=groups,
                body_order=layout["body_order"], opening_groups=layout["opening_groups"],
                waived_clauses=sorted(waivers), strict_eligible=dict(strict),
                diagnostic_eligible={k: len(v) for k, v in eligible.items()},
                probes=probes, subtree_ids=selected)


def header(layout, waived=()):
    return batch_wire(layout["glyphs"], layout["move"], layout["flat_groups"],
                      [c for c in layout["clauses"] if c not in waived])


def stage0():
    started = process_time()
    receipt("STAGE0_START", status="RUNNING")
    builds = build()
    toys = toy_checks()
    plan = {tag: sample(tag, archive(tag)) for tag in TAGS}
    receipt("FREEZE", status="FROZEN", source=pin(ROOT / "scripts/fr2044_run.py"),
            dfs_source=pin(ROOT / "scripts/fr2044_dfs.cpp"), build=builds,
            lookaheads=HORIZONS, deck_nodes_per_probe=100000,
            schedule_nodes_per_subtree=2000000, cpu_s_per_subtree=20, workers=1,
            order="Shared openings by clock then body, remaining classes by descending pre-window "
                  "body length then body index, and clock within body. A class is assigned once.",
            sparse="A tie can pin a later cell across a hole. Prefix propagation stops at the "
                   "hole and the exact deck walk checks every later supplied flag when reached.",
            one_probe="CAPPED remains live; a terminal deck witness prevents extinction.",
            sample_rule="One seeded draw per equal-rank stratum of eligible error positions, "
                        "stratified by tie status. Double errors affect consecutive decisions.",
            diagnostic_rule="When the archived truth itself violates word clauses, waive only "
                            "those clauses for paired diagnostics. Those sheets cannot qualify.",
            control_rule="Search the true root through the wrong root's deepest tested depth "
                         "using the same caps. A cap gives a lower bound on true subtree size.",
            branches=[0, 1], plans=plan,
            projection="All decision count times nearest-rank 90th percentile of wrong subtree "
                       "nodes times total wrong CPU divided by total wrong nodes. Treat all "
                       "non-extinctions as right-censored for gate grading and report observed "
                       "work separately.",
            gate_f="At least three strict sheets each with at least 18/20 proved extinctions "
                   "and a finite projection at most 1000 single-worker CPU seconds.")
    audits = {}
    for tag in TAGS:
        layout = archive(tag)
        bits = layout["bits"]
        data = header(layout) + wire([["check", i, 0, bitstring(bits[:i])]
                                     for i in range(len(bits) + 1)])
        records = dict(map(parse_check, execute([WORK / "build/fr2044-dfs"], data)))
        assert len(records) == len(bits) + 1
        assert all(row["status"] != "NO_DECK" for row in records.values()), (tag, records)
        audits[tag] = dict(cuts=len(records), counts=dict(Counter(row["status"] for row in records.values())),
                           cpu_s=sum(row["cpu_s"] for row in records.values()),
                           sparse_cut_count=sum(any(a >= i > b for row in layout["paths"]
                                                    for a, b in pairwise(row)) for i in range(len(bits) + 1)))
        receipt("STAGE0_PROGRESS", status="RUNNING", audits=audits)
    receipt("STAGE0", status="PASS", builds=builds, toys=toys, audits=audits,
            solver_cpu_s=toys["solver_cpu_s"] + sum(row["cpu_s"] for row in audits.values()),
            controller_cpu_s=process_time() - started)


def quantile(values, fraction):
    values = sorted(values)
    return values[ceil(fraction * len(values)) - 1]


def stats(values):
    return dict(n=len(values), median=median(values), p90=quantile(values, .9)) if values else None


def stage1a():
    started = process_time()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    plan = read(OUT / "FREEZE.json")["plans"]
    receipt("STAGE1A_START", status="RUNNING")
    results = {}
    for tag in TAGS:
        layout = archive(tag)
        rows = []
        data = header(layout)
        for probe in plan[tag]["probes"]:
            end = probe["flips"][-1] + 1
            changed = flip(layout["bits"], probe["flips"])
            data += wire([["check", f'{probe["id"]}/{h}', 0, bitstring(changed[:end + h])]
                          for h in HORIZONS])
        trials = dict(map(parse_check, execute([WORK / "build/fr2044-dfs"], data)))
        assert len(trials) == len(plan[tag]["probes"]) * len(HORIZONS)
        for probe in plan[tag]["probes"]:
            end = probe["flips"][-1] + 1
            ladder = [dict(h=h, supplied_after=min(h, len(layout["bits"]) - end),
                           **trials[f'{probe["id"]}/{h}']) for h in HORIZONS]
            first = next((x["h"] for x in ladder if x["status"] == "NO_DECK"), None)
            rows.append(dict(id=probe["id"], kind=probe["kind"], flips=probe["flips"],
                             strict=probe["strict"], first_refuting_h=first, ladder=ladder))
        results[tag] = rows
        receipt("STAGE1A_PROGRESS", status="RUNNING", rows=results)
    summary = {}
    combined = [x for rows in results.values() for x in rows]
    for scope, rows in [("all", combined), ("strict", [x for x in combined if x["strict"]]),
                        *((tag, rows) for tag, rows in results.items())]:
        summary[scope] = {}
        for kind in ("single", "double", "tied", "untied"):
            arm = [x for x in rows if x["kind"] == kind or kind == "single" and x["kind"] != "double"]
            rejected = [x["first_refuting_h"] for x in arm if x["first_refuting_h"] is not None]
            summary[scope][kind] = dict(
                total=len(arm), refuted=len(rejected), lookahead_refuted_only=stats(rejected),
                rejected_by_h={str(h): sum(v <= h for v in rejected) for h in HORIZONS},
                final_verdict=dict(Counter(x["ladder"][-1]["status"] for x in arm)))
    receipt("STAGE1A", status="COMPLETE", rows=results, summary=summary,
            solver_cpu_s=sum(x["cpu_s"] for rows in results.values() for row in rows for x in row["ladder"]),
            controller_cpu_s=process_time() - started)


def parse_subtree(line, root):
    label, nodes, deck_nodes, dead, fit_caps, leaves, unknown, tested, live, cap, cpu = line.split()
    resolved = not int(cap) and not int(unknown)
    return label, dict(nodes=int(nodes), deck_nodes=int(deck_nodes), refuted_nodes=int(dead),
                       fit_caps=int(fit_caps), compatible_terminal_nodes=int(leaves),
                       unresolved_terminal_nodes=int(unknown), capped=bool(int(cap)),
                       depth_tested=int(tested) - root, depth_live=None if int(live) < root else int(live) - root,
                       extinct=resolved and int(leaves) == 0, completed=resolved, cpu_s=float(cpu))


def subtree_call(preamble, requests):
    data = preamble + wire([["subtree", label, horizon, bitstring(prefix)]
                            for label, prefix, horizon in requests])
    roots = {label: len(prefix) for label, prefix, _ in requests}
    lines = execute([WORK / "build/fr2044-dfs"], data)
    assert len(lines) == len(requests)
    return dict(parse_subtree(line, roots[line.split()[0]]) for line in lines)


def summarize_subtrees(rows, decisions):
    wrong = [x["wrong"] for x in rows]
    true = [x["true"] for x in rows]
    extinguished = [x for x in wrong if x["extinct"]]
    nodes, cpu = sum(x["nodes"] for x in wrong), sum(x["cpu_s"] for x in wrong)
    observed = quantile([x["nodes"] for x in wrong], .9)
    censored = quantile([x["nodes"] if x["extinct"] else float("inf") for x in wrong], .9)
    return dict(total=len(wrong), extinct=len(extinguished),
                wrong_nodes_extinct_only=stats([x["nodes"] for x in extinguished]),
                wrong_depth_extinct_only=stats([x["depth_tested"] for x in extinguished]),
                wrong_nodes_observed=stats([x["nodes"] for x in wrong]),
                wrong_depth_observed=stats([x["depth_tested"] for x in wrong]),
                true_nodes_observed=stats([x["nodes"] for x in true]),
                true_caps=sum(not x["completed"] for x in true),
                paired_wrong_extinct_true_live=sum(w["extinct"] and t["compatible_terminal_nodes"] > 0
                                                   for w, t in zip(wrong, true, strict=True)),
                wrong_cpu_s=cpu, true_cpu_s=sum(x["cpu_s"] for x in true), cpu_s_per_node=cpu / nodes,
                projected_cpu_s=None if censored == float("inf") else decisions * censored * cpu / nodes,
                projected_observed_work_cpu_s=decisions * observed * cpu / nodes)


def stage1b():
    started = process_time()
    assert read(OUT / "STAGE1A.json")["status"] == "COMPLETE"
    plan = read(OUT / "FREEZE.json")["plans"]
    receipt("STAGE1B_START", status="RUNNING")
    results = {}
    summary = {}
    for tag in TAGS:
        layout = archive(tag)
        sheet = plan[tag]
        waived = {tuple(c) for c in sheet["waived_clauses"]}
        preamble = header(layout, waived)
        selected = [p for p in sheet["probes"] if p["id"] in sheet["subtree_ids"]]
        rows = []
        # Use bounded batches so completed paired runs are checkpointed.
        for start in range(0, len(selected), 4):
            batch = selected[start:start + 4]
            wrong_requests = [(p["id"], flip(layout["bits"], p["flips"])[:p["flips"][0] + 1],
                               len(layout["bits"])) for p in batch]
            wrong = subtree_call(preamble, wrong_requests)
            true_requests = [(label, layout["bits"][:len(prefix)], wrong[label]["depth_tested"])
                             for label, prefix, _ in wrong_requests]
            true = subtree_call(preamble, true_requests)
            for p in batch:
                label = p["id"]
                true_fit = true[label]
                assert true_fit["capped"] or true_fit["compatible_terminal_nodes"] > 0 or (
                    true_fit["unresolved_terminal_nodes"] > 0)
                rows.append(dict(id=label, kind=p["kind"], position=p["flips"][0],
                                 strict=p["strict"] and not waived, wrong=wrong[label], true=true_fit))
            results[tag] = rows
            receipt("STAGE1B_PROGRESS", status="RUNNING", rows=results)
        score = summarize_subtrees(rows, sheet["n"])
        score["strict_panel"] = not waived
        score["passes_measured_thresholds"] = (score["extinct"] >= 18
                                               and score["projected_cpu_s"] is not None
                                               and score["projected_cpu_s"] <= 1000)
        score["qualifies"] = score["strict_panel"] and score["passes_measured_thresholds"]
        summary[tag] = score
    combined = [x for rows in results.values() for x in rows]
    pooled = {arm: summarize_subtrees([x for x in combined if arm == "all" or x["kind"] == arm], 0)
              for arm in ("all", "tied", "untied")}
    for score in pooled.values():
        del score["projected_cpu_s"], score["projected_observed_work_cpu_s"]
    qualifying = [tag for tag, score in summary.items() if score["qualifies"]]
    receipt("STAGE1B", status="PASS" if len(qualifying) >= 3 else "FAIL",
            gate="F", qualified_sheets=qualifying, rows=results, per_sheet=summary, pooled=pooled,
            solver_cpu_s=sum(pooled["all"][key] for key in ("wrong_cpu_s", "true_cpu_s")),
            controller_cpu_s=process_time() - started)


if __name__ == "__main__":
    environment(WORK / "tmp")
    stages = {"stage0": stage0, "stage1a": stage1a, "stage1b": stage1b}
    stages[sys.argv[1]]()
