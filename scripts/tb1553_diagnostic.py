"""Locate wrong copy ties and exhaust fixed-branch whole-window deletions."""
from collections import Counter, defaultdict, deque
from itertools import combinations
from pathlib import Path
import sys

import tb1553_run as run
from sc1409_replay_io import read, verify, write


def source_edges(w):
    for offset in range(w["n"]):
        yield (w["i"], w["s"] + offset), (w["j"], w["t"] + offset)


def window_support(windows):
    supported = defaultdict(list)
    for w in windows:
        for offset, pair in enumerate(source_edges(w)):
            supported[pair].append((w["id"], offset, min(offset, w["n"] - 1 - offset)))
    return supported


def locations(pairs, supports, holes, disputed):
    positions = []
    for pair in sorted(pairs):
        direct = supports.get(pair, ())
        a, b = pair
        near = min((abs(t - u) for body, t in pair for i, u in disputed if body == i), default=None)
        positions.append(dict(pair=pair, direct=direct,
                              edge_distance=min((edge for _, _, edge in direct), default=None),
                              variable_puncture_distance=near,
                              endpoint_is_branch_dependent=a in disputed or b in disputed,
                              direct_active_in_all_branches=bool(direct) and a not in holes and b not in holes))
    return positions


def witness_windows(wrong, windows, base, first_repair):
    """Trace one retained equality path for each wrong pair, including transitive ones."""
    graph = defaultdict(dict)
    for a, b in base:
        a, b = tuple(a), tuple(b)
        graph[a][b] = graph[b][a] = ()
    for w in windows:
        for a, b in source_edges(w):
            if a not in first_repair and b not in first_repair and b not in graph[a]:
                graph[a][b] = graph[b][a] = (w["id"],)
    paths = {}
    for a, b in sorted(wrong):
        queue = deque((a,))
        found = {a: ()}
        while b not in found:
            point = queue.popleft()
            for neighbor, support in graph[point].items():
                if neighbor not in found:
                    found[neighbor] = found[point] + support
                    queue.append(neighbor)
        paths[a, b] = sorted(set(found[b]))
    return paths


def exact_deletions(frozen, windows, base, opts, wrong, mandatory):
    # Dropping windows refines every branch and thus refines the original
    # intersection. Only the original wrong pairs can survive as conflicts.
    base_labels = frozen.labels(frozen.partition(frozen.L, base))
    index = {cell: base_labels[i] for i, cell in enumerate(frozen.CELLS)}
    wrong_ids = [(index[a], index[b]) for a, b in sorted(wrong)]
    assert all(a != b for a, b in wrong_ids)
    atom_windows = defaultdict(int)
    atom_indices = {}
    for w in windows:
        for p in source_edges(w):
            atom_windows[p] |= 1 << w["id"]
            atom_indices[p] = index[p[0]], index[p[1]]
    base_size = len(set(base_labels))
    atoms = list(atom_windows)
    grouped = []
    for edits in opts:
        edited = set(map(tuple, edits))
        grouped.append(tuple(k for k, (a, b) in enumerate(atoms) if a not in edited and b not in edited))
    branches = list(dict.fromkeys(grouped))
    edges = [(atom_windows[p], *atom_indices[p]) for p in atoms]

    def remaining(deleted):
        mask = sum(1 << i for i in deleted)
        unsplit = wrong_ids
        for branch in branches:
            uf = frozen.Union(base_size)
            for i in branch:
                support, a, b = edges[i]
                if support & ~mask:
                    uf.join(a, b)
            unsplit = [(a, b) for a, b in unsplit if uf.find(a) == uf.find(b)]
            if not unsplit:
                break
        return len(unsplit)

    assert remaining(()) == len(wrong)
    optional = [w["id"] for w in windows if w["id"] not in mandatory]
    attempts = 0
    for count in range(len(optional) + 1):
        for extra in combinations(optional, count):
            deleted = sorted(mandatory.union(extra))
            attempts += 1
            if not remaining(deleted):
                return deleted, attempts, len(branches)
    raise AssertionError("Dropping every detected window should leave the true fixed background")


def verify_plant_cnf(label, groups):
    import kn25_1493_eager as eager
    from ct1544_worker import ARM, tied_builder
    from kn25_1493_checks import check_key
    from pysat.solvers import Cadical300
    from sc1409_sat import SEED

    pins = read(run.OUT / "PINS.json")["solver"]
    case_path, root = run.label_input(pins, label)
    case, truth = run.practice_case(case_path), read(pins["answers"][label.removesuffix("-360")]["path"])
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = tied_builder(eager.build, run.groups_for_solver(groups))(solver, case, read(root), ARM)
        check_key(model, solver, truth, "eager")
        return dict(status="SAT", cnf=model.formula.counts(), exact_messages=9)


def analyse(label, output):
    frozen = run.tie_runtime()
    stage1 = read(run.OUT / "STAGE1.json")
    row = stage1["plants"][label.removesuffix("-360")]
    raw = read(verify(row["blind_raw"])["path"])
    original = run.coordinate_pairs(raw["groups"])
    wrong = {tuple(map(tuple, p)) for p in read(run.WORK / "outputs" / f"{label}.wrong.json")}
    assert wrong <= original and 0 < len(wrong) == row["wrong_pairs"]
    windows, opts = raw["windows"], raw["repairs"]
    assert frozen.sha(opts) == row["pipeline"]["alternatives_sha256"]
    edits = [set(map(tuple, e)) for e in opts]
    holes = set.union(*edits)
    disputed = holes - set.intersection(*edits)
    base = frozen.geometry()["S3"]["fixed_background"]
    support = window_support(windows)
    wrong_locations = locations(wrong, support, holes, disputed)
    paths = witness_windows(wrong, windows, base, edits[0])
    for location in wrong_locations:
        location["first_repair_witness_windows"] = paths[location["pair"]]
    all_locations = locations(original, support, holes, disputed)
    mandatory = {window for row in wrong_locations if row["direct_active_in_all_branches"]
                 for window, _, _ in row["direct"]}
    deleted, attempts, branches = exact_deletions(frozen, windows, base, opts, wrong, mandatory)
    kept = [w for w in windows if w["id"] not in deleted]
    restored = run.intersection(frozen, kept, base, opts)
    assert not (wrong & run.coordinate_pairs(restored))
    assert run.coordinate_pairs(restored) <= original
    sat = verify_plant_cnf(label, restored)

    def summarize(rows):
        return dict(
            pairs=len(rows),
            direct=sum(bool(row["direct"]) for row in rows),
            direct_in_every_repair=sum(row["direct_active_in_all_branches"] for row in rows),
            near_edge_0_to_3=sum(row["edge_distance"] is not None and row["edge_distance"] <= 3 for row in rows),
            at_variable_puncture=sum(row["endpoint_is_branch_dependent"] for row in rows),
            near_variable_puncture_0_to_3=sum(row["variable_puncture_distance"] is not None
                                             and row["variable_puncture_distance"] <= 3 for row in rows),
        )

    by_window = Counter(window for row in wrong_locations for window, _, _ in row["direct"])
    pins = read(run.OUT / "PINS.json")["solver"]
    packet, _ = run.label_input(pins, label)
    cribs = run.practice_case(packet).crib
    wrong_between_crib_letters = sum(all(cribs[i][t] is not None for i, t in p) for p in wrong)
    write(output, dict(label=label, scope="Oracle diagnostic within the originally listed minimum repairs",
                       original_enumeration=row["pipeline"]["enumeration"], repairs=len(opts),
                       distinct_active_atom_patterns=branches, wrong_summary=summarize(wrong_locations),
                       core_summary=summarize(all_locations), wrong_pair_locations=wrong_locations,
                       windows=[dict(w, direct_wrong_pairs=by_window[w["id"]]) for w in windows],
                       wrong_between_crib_letters=wrong_between_crib_letters,
                       mandatory_windows=sorted(mandatory), minimum_deletions=len(deleted),
                       one_minimum_deletion=deleted, combinations_checked=attempts,
                       restored_classes=len(restored), restored_pairs=len(run.coordinate_pairs(restored)),
                       restored_original_key=sat))


def stage3():
    assert (run.OUT / "STAGE2.json").is_file() and run.awake() < run.END
    run.report("STAGE3_START", status="RUNNING")
    rows, skipped = {}, {}
    s1 = read(run.OUT / "STAGE1.json")["plants"]
    script = Path(__file__).resolve().relative_to(Path.cwd())
    for tag in run.PLANTS:
        row = s1[tag]
        if row.get("key_checks", {}).get("blind", {}).get("status") != "UNSAT":
            continue
        label = f"{tag}-360"
        cap = 240
        if run.awake() + cap > run.END - run.RESERVE or run.shutil.disk_usage(run.WORK).free < 6*run.GIB:
            skipped[tag] = "Insufficient awake time or disk for a full diagnostic child"
            continue
        output = run.WORK / "outputs" / f"{label}.diagnostic.json"
        timing = run.child(f"{label}-diagnostic", cap, lambda _: [
            run.PYTHON, "-B", script, "analyse", label, output])
        if timing["watchdog"] or timing["returncode"]:
            skipped[tag] = timing
        else:
            rows[tag] = dict(read(output), timing=timing)
    run.report("STAGE3", status="COMPLETE" if not skipped else "PARTIAL",
               plants=rows, skipped=skipped,
               proposed_blind_remedy="Apply a whole-window soft penalty to each detected window using "
               "only links common to the listed repairs. Allow dropping all offsets of a window together "
               "and verify the resulting score and exact replay on fresh blind plants and matched shuffles.")


if __name__ == "__main__":
    if sys.argv[1] == "analyse":
        analyse(*sys.argv[2:])
    else:
        assert sys.argv[1] == "stage3"
        stage3()
