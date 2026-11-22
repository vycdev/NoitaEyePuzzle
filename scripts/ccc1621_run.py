"""Frozen, serial CLOSECOPY83 stages. No key fitting or plaintext search."""

import argparse
import ast
from collections import Counter, defaultdict
import datetime as dt
import hashlib
import itertools
import json
from pathlib import Path
from random import Random
import shutil
import signal
import time

from cc1618_cycles import Branch, Capped, check_memory, peak_rss, split_chart
from cc1618_run import READERS, draw_moves
from ccc1621_charts import (
    ANCHORS, CARDS, EDITS, LENGTHS, MAX_DEPTH, MAX_LINKS, MAX_PORTS,
    CopyGraph, Run, aligned_runs, arrows, catalogue, chart_proofs, core_profile,
    cyclic_core, footprint, retained, structural_groups,
)
from ccc1621_verify import (
    SourceAudit, check_join, check_path, physical_places, tiny, type_of,
    verify_primitives, verify_proofs,
)


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/ccc1621"
OUT = ROOT / "results/closecopy83_1621_20261122"
GEOMETRY = "results/overlap_1251_20261110/WINDOWS.json"
CONTRACT = "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
CONTRACT_SHA = "40637857e0ba0f0c993775e1c2281f36d467213c249d463c885368b3bb12ea79"
GLYPHS = "data/derived/messages.json"
GLYPH_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
BUILDER = "scripts/ec1267_common.py"
BUILDER_SHA = "a09402c368de10e7356c7a37c8e38e0fa1352e5725b6f140c5bf243f2762e5f5"
STAGE_SECONDS = {"freeze": 30, "tiny": 120, "pilot": 150, "confirmation": 150, "public": 210}
HARD_SECONDS = 7200
MIN_DISK = 6 * 2**30
PANEL_SEEDS = {"pilot": 1621001000, "confirmation": 1621002000}
LAWS = ("free", "W4")
GUARD = (
    "The fixed S3 repair releases incident candidate-window equalities at "
    "(6,70) and (7,83). Every other named source equality remains, including all "
    "fixed background. All bodies share the same reset deck D0, emit with the "
    "same site reader per letter, and update as D <- D U_a with one fixed full "
    "permutation per letter. No reset occurs at a repair. The pinned glyphs are "
    "the observations."
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path, digest=None, limit=2**20):
    raw = (ROOT / path).read_bytes()
    assert len(raw) <= limit
    if digest is not None:
        assert sha(raw) == digest, path
    return json.loads(raw)


def write(name, obj, compact=False):
    destination = OUT / f"{name}.json"
    temp = WORK / "tmp" / f"{name}.json.tmp"
    rendered = (json.dumps(obj, separators=(",", ":"), sort_keys=True, allow_nan=False)
                if compact else json.dumps(obj, indent=2, sort_keys=True, allow_nan=False))
    temp.write_text(rendered + "\n")
    temp.replace(destination)


def elapsed():
    anchor = json.loads((WORK / "start.json").read_text())
    return (anchor["conservative_initial_seconds"] +
            time.clock_gettime(time.CLOCK_UPTIME_RAW) - anchor["anchor_uptime"])


def checkpoint(stage, **extra):
    free = shutil.disk_usage(ROOT).free
    awake = elapsed()
    check_memory()
    row = dict(stage=stage, utc=dt.datetime.now(dt.timezone.utc).isoformat(),
               awake_seconds=round(awake, 3), process_cpu_seconds=round(time.process_time(), 4),
               free_bytes=free, peak_rss_bytes=peak_rss(), **extra)
    with (OUT / "CLOCK.jsonl").open("a") as clock:
        clock.write(json.dumps(row, sort_keys=True) + "\n")
    if free < MIN_DISK or awake >= HARD_SECONDS:
        raise RuntimeError("six-GiB launch floor or two-hour awake limit reached")
    return row


def geometry():
    metadata = load(GEOMETRY)
    windows = tuple(Run.dense((w["i"], w["s"]), (w["j"], w["t"]), w["n"])
                    for w in (metadata["windows"][i] for i in metadata["selections"]["S3"]))
    background = tuple((tuple(a), tuple(b)) for a, b in metadata["base_equalities"]["S3"])
    retained_edges = retained(windows, EDITS)
    support = background + retained_edges
    branch = Branch(LENGTHS, support)
    runs = aligned_runs(branch)
    assert len(windows) == 18 and len(background) == 126 and len(runs) == 69
    return metadata, windows, background, retained_edges, branch, runs


def panel_geometry(local_support, local_branch, local_runs):
    def shift(cell):
        return cell[0] + len(LENGTHS), cell[1]

    reps = {}
    for body, labels in enumerate(local_branch.prefix):
        for pos, label in enumerate(labels):
            reps.setdefault(label, (body, pos))
    actual = [cyclic_core(local_branch.word(*pair)) for pair in ANCHORS]
    assert all(len(c) == len(set(map(abs, c))) == 13 for c in actual)
    assert [x > 0 for x in actual[0]] == [x > 0 for x in actual[1]]
    assert sum(x > 0 for x in actual[0]) == 9
    equalities = tuple((reps[abs(a)], shift(reps[abs(b)])) for a, b in zip(*actual))
    support = local_support + tuple((shift(a), shift(b)) for a, b in local_support)
    runs = local_runs + tuple(run.shifted(len(LENGTHS)) for run in local_runs)
    lengths = LENGTHS * 2
    branch = Branch(lengths, support)
    formal_edges = support + equalities
    formal = Branch(lengths, formal_edges)
    local_pairs = (ANCHORS[0], tuple(map(shift, ANCHORS[1])))
    chosen_runs = [next(i for i, r in enumerate(runs) if (r.left, r.right) == pair)
                   for pair in local_pairs]
    profile = core_profile(actual[0])
    groups = [(core, g) for core, g in structural_groups(catalogue(formal, runs), runs, profile)
              if sorted(k for chart in g for k in chart["direct_runs"]) == chosen_runs]
    assert len(groups) == 1
    return dict(lengths=lengths, support=support, formal_edges=formal_edges,
                equalities=equalities, runs=runs, branch=branch, formal=formal,
                anchors=local_pairs, group=groups[0][1], profile=profile,
                formal_audit=SourceAudit(lengths, formal_edges),
                support_audit=SourceAudit(lengths, support))


def pinned_files():
    paths = ("scripts/ccc1621_charts.py", "scripts/ccc1621_verify.py", "scripts/ccc1621_run.py",
             "scripts/cc1618_cycles.py", "scripts/cc1618_run.py", "scripts/cc1618_verify.py",
             BUILDER, GEOMETRY)
    pins = {path: sha((ROOT / path).read_bytes()) for path in paths}
    assert pins[BUILDER] == BUILDER_SHA
    return pins


def freeze():
    _, _, base, retained_edges, branch, runs = geometry()
    panel = panel_geometry(base + retained_edges, branch, runs)
    geometry_catalogue = catalogue(branch, runs)
    eligible = list(structural_groups(geometry_catalogue, runs, panel["profile"]))
    plan = dict(
        coordinate_convention="Zero-based, header stripped, before emission. FG denotes F after G.",
        start=json.loads((WORK / "start.json").read_text()),
        hard_awake_seconds=HARD_SECONDS, stage_seconds=STAGE_SECONDS,
        min_free_bytes=MIN_DISK, workers=1, threads=1, cards=CARDS, readers=READERS,
        local_body_lengths=LENGTHS, source_pins=pinned_files(), edits=EDITS,
        public_hashes_from_1269={GLYPHS: GLYPH_SHA, CONTRACT: CONTRACT_SHA},
        public_guard=GUARD, public_builder=f"{BUILDER}::independent (exact AST isolation)",
        support=dict(original_windows=18, fixed_edges=len(base), retained_pairs=len(retained_edges),
                     aligned_runs=len(runs), geometry=GEOMETRY),
        coordinate_only_census=dict(nonidentity_transports=sum(map(len, geometry_catalogue.values())),
                                    signature_groups=len(geometry_catalogue),
                                    groups_with_distinct_transports=sum(len(g) > 1 for g in geometry_catalogue.values()),
                                    structurally_eligible_groups=len(eligible)),
        entrances=ANCHORS, synthetic_copies=2, synthetic_join_edges=panel["equalities"],
        formal_core_profile=panel["profile"], maximum_witness_depth=MAX_DEPTH,
        link_cap=MAX_LINKS, state_pair_cap=MAX_PORTS,
        tiny_cases="All subgraphs of the fixed eight-link three-state fixture; all 3!^3 complete state assignments per graph. Explicit measured tiny examples and all partial bijections on 1..6 cards. All two-chart joins through four cards, 3000 seeded joins per size at five and six with mixed pairs and triples. No upper-endpoint calls.",
        closure="Primitive leaves are observed literal-run emissions carried to any aligned state through the same copied interval. Only these links and inverses are used. Enumerate state pairs reachable in at most four links, merge identical full reduced words up to reversal, and use shortest simple vertex paths with lexicographic tie breaks. Direct is the union of observed run-start arrows at each reduced map. Other arrows may be added only by a proven walk. Repeated glyphs or chart conflicts are separate from cycle-type incompatibility.",
        group_rule="Keep a group only if its nonempty cyclic signature has exactly two distinct full reduced transports with the frozen signed alias profile, and each has one direct dense mask, one length 4 and one length 28. Synthetic groups are fixed by the two named anchors in separate copies. Public groups must match a supported footprint and are ranked lexicographically by signature (select the first, no verdict-based choice).",
        footprint_rule="Compare the exact mask-size and signed alias profile plus bins for each chart: floor(direct/8), floor(inferred/8); state-pair counts cut at 1,5,17,33 and proof counts at every depth cut at 1,5,17; direct and extended closed exposure (fixed and nontrivial cycle counts cut at 1,2,4; nontrivial closed vertices at 1,4,8,16). Require the same profile among usable true and control arms, within each of the four law-by-panel cells. Report exact counts, lengths and path depths also.",
        sampling="One Random(seed) source stream. Split a random permutation of letters 1..26 into two disjoint banks. The selected cores use 13 distinct rows each; plant core #2 uses the same row as core #1 for each signed generator. Every other class in the selected entrance words uses its replica's own bank. Classes outside either reduced entrance word sample uniformly from A27. Each arm preserves all source/guard equalities within each replica of the exact repaired S3 layout. Only the cross-replica core guard is intentionally false in controls. The common reset is shared across both replicas and both arms. Observability uses every offset of the same locally implied runs plus the same bounded graph recipe. Glyph identities, support counts and shapes can differ and are never used for draw admission.",
        key_recipe="Pinned 1618 draw_moves(law, seed+10000). Free independent full rows, W4 four-site perturbations before common advance with identity perturbation at letter zero. All 729 no-double conditions; at most 2048 row attempts. Controls have independent full entrance products conditional on the shared reset and source assignments because their full words use disjoint banks. Check actual full cycle types physically after chart proof replay.",
        incidental_ties="Never redraw a tied control or any unusable/capped slot. Score tied full physical types as non-exclusions; keep every scheduled slot in the denominator and show ties and other unusables separately.",
        panels={name: [dict(law=LAWS[i % 2], seed=seed + i) for i in range(8)]
                for name, seed in PANEL_SEEDS.items()},
        packing="Mandatory closed-cycle multiplicities (maximum per length across charts) plus one spare cycle. Path-first construction and independent undirected-components/bin-first verifier. 100000 packing nodes and 2s per call, per implementation. Give separate individual completions. Skip upper endpoints.",
        gate_rule="8/8 physically verified, closed-join-feasible plants and >=6/8 incremental control exclusions with at least one from each law in each panel. Count exclusion only if checked direct shared completion, both checked extended individual completions, independently proved extended shared-type impossibility and distinct full physical types. Report direct incompatibility, closure graph/individual conflicts, ties, caps and other unusable conditions separately. Pilot miss prohibits confirmation; confirmation miss prohibits public evaluation. No fitted puzzle key.",
    )
    write("FREEZE", plan)


def validate_freeze():
    frozen = load(OUT / "FREEZE.json")
    assert pinned_files() == frozen["source_pins"]
    return frozen


def source_packets(panel, seed):
    rng = Random(seed)
    letters = rng.sample(range(1, 27), 26)
    banks = (letters[:13], letters[13:])
    branch, pairs = panel["branch"], panel["anchors"]
    words = [branch.word(*pair) for pair in pairs]
    cores = [cyclic_core(w) for w in words]
    controls = [{label: rng.choice(bank) for label in sorted(set(map(abs, word)))}
                for word, bank in zip(words, banks)]
    for mapping, core, bank in zip(controls, cores, banks):
        mapping.update((abs(x), a) for x, a in zip(core, bank))
    control = {}
    for a, words_for_body in enumerate(branch.prefix):
        own = controls[a // len(LENGTHS)]
        for label in words_for_body:
            if label not in control:
                control[label] = own[label] if label in own else rng.randrange(27)
    plant = dict(control)
    plant.update((abs(x), a) for x, a in zip(cores[1], banks[0]))
    packets = [[[assign[label] for label in row] for row in branch.prefix]
               for assign in (plant, control)]
    for packet, edges in zip(packets, (panel["formal_edges"], panel["support"])):
        assert all(packet[a][p] == packet[b][q] for (a, p), (b, q) in edges)
    assert not any(packets[1][a][p] == packets[1][b][q] for (a, p), (b, q) in panel["equalities"])
    assert not set(banks[0]) & set(banks[1])
    assert all(set(control[abs(x)] for x in word) == set(bank)
               for word, bank in zip(words, banks))
    return packets


def encrypt(bodies, moves, reset):
    glyphs = []
    for body in bodies:
        row, output = reset, []
        for a in body:
            output.append(row[READERS[a]])
            row = tuple(row[i] for i in moves[a])
        glyphs.append(output)
    return glyphs


def validate_key(law, reset, moves, perturbations):
    assert sorted(reset) == list(range(CARDS))
    for a, (move, row) in enumerate(zip(moves, perturbations)):
        assert sorted(move) == list(range(CARDS))
        assert all(move[r] != READERS[a] for r in READERS)
        if law == "W4":
            assert tuple((x + 1) % CARDS for x in row) == move
            assert sum(p != x for p, x in enumerate(row)) == (4 if a else 0)


def actual_map(places, a, b):
    i, p = a
    j, q = b
    by_site = {site: glyph for glyph, site in enumerate(places[j][q])}
    return tuple(by_site[site] for site in places[i][p])


def score_group(glyphs, runs, support, formal, support_audit, formal_audit, group, places=None):
    graph = CopyGraph.build(glyphs, runs, support)
    conflict = graph.collision()
    if conflict:
        check_path(conflict, runs, glyphs, support_audit, formal_audit, places)
        return dict(status="CLOSURE_GRAPH_CONFLICT", conflict=conflict)
    charts = [chart_proofs(glyphs, runs, formal, graph, c, CARDS) for c in group]
    proofs = verify_proofs(charts, runs, glyphs, support_audit, formal_audit, places)
    result = dict(charts=charts, proofs=proofs)
    direct, extended = ([arrows(c, flag) for c in charts] for flag in (False, True))
    for partials, stage in ((direct, "DIRECT"), (extended, "CLOSURE")):
        for chart in partials:
            try:
                split_chart(CARDS, chart)
            except ValueError:
                return dict(result, status=f"{stage}_CHART_CONFLICT")
    result["footprint"] = footprint(CARDS, charts, runs)
    result["direct"] = check_join(CARDS, direct)
    result["individuals"] = [check_join(CARDS, [partial]) for partial in extended]
    assert all(solo["status"] == "FEASIBLE" for solo in result["individuals"])
    result["extended"] = check_join(CARDS, extended)
    if result["extended"]["status"] == "FEASIBLE":
        assert result["direct"]["status"] == "FEASIBLE"
    result["status"] = ("FEASIBLE" if result["extended"]["status"] == "FEASIBLE" else
                        "INCREMENTAL" if result["direct"]["status"] == "FEASIBLE" else
                        "DIRECT_IMPOSSIBLE")
    return result


def score_panel(name):
    plan = validate_freeze()
    assert load(OUT / "TINY.json")["status"] == "VERIFIED"
    if name == "confirmation":
        assert load(OUT / "PILOT.json")["gate_passed"]
    _, _, base, retained_edges, branch, runs = geometry()
    panel = panel_geometry(base + retained_edges, branch, runs)
    rows = []
    for slot in plan["panels"][name]:
        seed, law = slot["seed"], slot["law"]
        row = dict(slot, arms={})
        try:
            reset, moves, perturbations, row_draws = draw_moves(law, seed + 10000)
            validate_key(law, reset, moves, perturbations)
            packets = source_packets(panel, seed)
        except Capped:
            rows.append(dict(row, unusable="ROW_DRAW_CAP"))
            continue
        row["key_row_draws"] = row_draws
        for arm, bodies in zip(("plant", "control"), packets):
            glyphs = encrypt(bodies, moves, reset)
            replay, places = physical_places(bodies, CARDS, READERS, moves, reset)
            assert replay == glyphs
            assert all(a != b for msg in replay for a, b in zip(msg, msg[1:]))
            maps = [actual_map(places, *pair) for pair in panel["anchors"]]
            types = [type_of(p) for p in maps]
            coincident = types[0] == types[1]
            primitive_count = verify_primitives(panel["runs"], glyphs, places)
            if arm == "plant":
                assert coincident
            try:
                entry = score_group(glyphs, panel["runs"], panel["branch"], panel["formal"],
                                    panel["support_audit"], panel["formal_audit"], panel["group"], places)
            except Capped:
                entry = {"status": "CAPPED"}
            if "charts" in entry:
                for chart in entry["charts"]:
                    for rid in chart["direct_runs"]:
                        run = panel["runs"][rid]
                        pair = (run.left, run.right)
                        physical = maps[panel["anchors"].index(pair)]
                        canonical = panel["formal_audit"].word(*pair) == chart["word"]
                        assert all(physical[x] == y if canonical else physical[y] == x
                                   for x, y in arrows(chart, True))
            row["arms"][arm] = dict(entry, full_types=types, coincident_types=coincident,
                                    physical_characters=sum(map(len, replay)),
                                    physical_copy_checks=primitive_count)
        rows.append(row)
        checkpoint(f"{name}_slot", seed=seed, law=law,
                   statuses={arm: val["status"] for arm, val in row["arms"].items()})
    grades = {}
    for law in LAWS:
        group = [r for r in rows if r["law"] == law]
        plants = Counter(r["arms"].get("plant", {}).get("status", r.get("unusable")) for r in group)
        controls = Counter(r["arms"].get("control", {}).get("status", r.get("unusable")) for r in group)
        ties = sum(r["arms"].get("control", {}).get("coincident_types", False) for r in group)
        incremental = sum(c.get("status") == "INCREMENTAL" and not c["coincident_types"]
                          for r in group for c in [r["arms"].get("control", {})])
        grades[law] = dict(scheduled=len(group), plants=dict(plants), controls=dict(controls),
                           incidental_control_type_ties=ties, incremental=incremental)
    feasible = sum(g["plants"].get("FEASIBLE", 0) for g in grades.values())
    exclusions = sum(g["incremental"] for g in grades.values())
    passed = feasible == 8 and exclusions >= 6 and all(g["incremental"] for g in grades.values())
    write(name.upper(), dict(name=name, rows=rows, grades=grades, gate_passed=passed,
                             feasible_plants=feasible, incremental_controls=exclusions), compact=True)
    return dict(passed=passed, feasible_plants=feasible, incremental_controls=exclusions)


def normalized_key(footprint_entry):
    return json.dumps(footprint_entry["match_key"], separators=(",", ":"), sort_keys=True)


def public():
    plan = validate_freeze()
    panels = [load(OUT / f"{name.upper()}.json") for name in ("pilot", "confirmation")]
    assert all(p["gate_passed"] for p in panels)
    meta, windows, base, retained_edges, branch, runs = geometry()
    pairs = list(structural_groups(catalogue(branch, runs), runs, tuple(plan["formal_core_profile"])))
    if not pairs:
        write("PUBLIC", dict(status="NO_STRUCTURAL_GROUP", glyph_input_opened=False,
                             reason="No two distinct formally conjugate maps match the frozen geometry."))
        return
    supported = None
    for panel in panels:
        for law in LAWS:
            for arm in ("plant", "control"):
                valid = {normalized_key(e["footprint"]) for row in panel["rows"] if row["law"] == law
                         for e in [row["arms"].get(arm, {})] if "footprint" in e and
                         e["status"] in ("FEASIBLE", "INCREMENTAL") and
                         (arm == "plant" or not e["coincident_types"])}
                supported = valid if supported is None else (supported & valid)
    if not supported:
        write("PUBLIC", dict(status="NO_MATCHED_FOOTPRINT", glyph_input_opened=False))
        return
    # Access only the single frozen public repair and the one pinned glyph packet.
    selected = load(CONTRACT, CONTRACT_SHA)["selections"]["S3"]
    contract_pairs = {(tuple(a), tuple(b)) for a, b in selected["source_equalities"]}
    assert contract_pairs == set(retained_edges)
    assert tuple(tuple(c) for c in selected["best_edit_cells"]) == EDITS
    assert [(tuple(a), tuple(b)) for a, b in selected["background"]] == list(base)
    glyphs = load(GLYPHS, GLYPH_SHA)["messages"]
    glyphs = [glyphs[x]["values"][1:] for x in
              ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")]
    assert tuple(map(len, glyphs)) == LENGTHS

    # Execute the exact pinned independent 1267 builder without its old
    # launcher/imports/writes. Confirm the archived full chart match.
    raw = (ROOT / BUILDER).read_bytes()
    assert sha(raw) == BUILDER_SHA
    fn = next(n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == "independent")
    import collections
    ns = dict(collections=collections, itertools=itertools)
    exec(compile(ast.Module(body=[fn], type_ignores=[]), BUILDER, "exec"), ns)
    rebuilt = ns["independent"](glyphs, meta["windows"][:len(windows)], base, EDITS, detail=True)
    val = lambda r: (r["i"], r["s"], r["j"], r["t"], r["n"], sorted(map(tuple, r["arrows"])))
    assert rebuilt["survives"]
    assert sorted(map(val, rebuilt["runs"])) == sorted(map(val, selected["full_closure_runs"]))

    audit = SourceAudit(LENGTHS, base + retained_edges)
    copy_graph = CopyGraph.build(glyphs, runs, branch)
    if copy_graph.collision():
        conflict = copy_graph.collision()
        check_path(conflict, runs, glyphs, audit, audit)
        write("PUBLIC", dict(status="CLOSURE_GRAPH_CONFLICT", glyph_input_opened=True, conflict=conflict))
        return
    for core, group in pairs:
        charts = [chart_proofs(glyphs, runs, branch, copy_graph, c, CARDS) for c in group]
        verify_proofs(charts, runs, glyphs, audit, audit)
        try:
            shape = footprint(CARDS, charts, runs)
        except ValueError:
            continue
        if normalized_key(shape) not in supported:
            continue
        try:
            result = score_group(glyphs, runs, branch, branch, audit, audit, group)
        except Capped:
            result = dict(status="CAPPED")
        handoff = None
        if result["status"] == "INCREMENTAL":
            handoff = dict(guard=GUARD, background=base, retained_source_equalities=retained_edges,
                           clause="OR of the negated named retained-source equalities, under the fixed background, glyph packet, reset and letter-only right-action premises.",
                           proof_to_clause="If an active equality E is a solver Boolean, use !E as its literal. In the four-card toy the extra inserted-letter guard J implies a shared type under the copy premises; the checked path makes that type impossible, so the conditional clause is !J.")
        write("PUBLIC", dict(status=result["status"], glyph_input_opened=True, core=core,
                             pinned_builder="VERIFIED", result=result, handoff=handoff), compact=True)
        return
    write("PUBLIC", dict(status="NO_MATCHED_FOOTPRINT", glyph_input_opened=True,
                         structural_candidate_count=len(pairs), pinned_builder="VERIFIED"))


def timeout(_signal, _frame):
    raise TimeoutError("frozen stage alarm")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=STAGE_SECONDS)
    stage = parser.parse_args().stage
    assert not (OUT / f"{stage.upper()}.json").exists(), "stage receipt already sealed"
    signal.signal(signal.SIGALRM, timeout)
    checkpoint(f"{stage}_before")
    signal.alarm(min(STAGE_SECONDS[stage], max(1, int(HARD_SECONDS - elapsed()))))
    try:
        if stage == "freeze":
            freeze()
        elif stage == "tiny":
            validate_freeze()
            write("TINY", dict(status="VERIFIED", **tiny()))
        elif stage in PANEL_SEEDS:
            print(json.dumps(score_panel(stage)), flush=True)
        else:
            public()
    except Exception as exc:
        checkpoint(f"{stage}_failed", failure=repr(exc))
        raise
    finally:
        signal.alarm(0)
    print(json.dumps(checkpoint(f"{stage}_complete")), flush=True)


if __name__ == "__main__":
    main()
