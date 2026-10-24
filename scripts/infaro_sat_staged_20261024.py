"""Bounded industrial-solver necessary conditions; no Eye plaintext or full key.

Only the named public VALUES projection is read. Historical code is imported for
pure geometry/permutation helpers, never its expired runner or solver calls.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import time

from ortools.sat.python import cp_model
import infaro_joint_test_20261024 as old

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/infaro_sat_staged_20261024"
GEN = OUT / "generated"
DEADLINE = datetime(2026, 10, 24, 17, 1, 50, tzinfo=timezone.utc)
STAGES = {"A": "A", "B": "B", "C": "C", "D": "D", "E": "E",
          "triangle": "ACE", "all": "ABCDE"}
FIXED = False


def utc():
    return datetime.now(timezone.utc).isoformat()


def guard(reserve=0):
    if (DEADLINE-datetime.now(timezone.utc)).total_seconds() <= reserve:
        raise TimeoutError("absolute UTC deadline")


def digest(path):
    b = Path(path).read_bytes()
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


def put(name, obj):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(obj, sort_keys=True, indent=2)+"\n"
    if path.exists() and path.read_text(encoding="utf-8") != data:
        raise ValueError("immutable receipt exists: "+name)
    path.write_text(data, encoding="utf-8", newline="\n")


def spans_for(stage):
    return [s for s in old.STRONG if s[0] in STAGES[stage]]


def truncate(values, spans):
    ends = {}
    for _, a, i, b, j, length in spans:
        ends[a] = max(ends.get(a, 0), i+length-1)
        ends[b] = max(ends.get(b, 0), j+length-1)
    return {k: values[k][:v] for k, v in ends.items()}


def target_values(stage):
    packet = json.loads(old.DATA.read_text(encoding="utf-8"))["messages"]
    return truncate({k: v[1:] for k, v in packet.items()}, spans_for(stage))


def scalar_inverse(p, q, n=83):
    u = (p+q) % n
    if n == 83:
        w = 2*u+1 if u <= 40 else 82 if u == 41 else 2*u-84
    else:
        w = old.inv(old.faro(n))[u]
    return (w-q) % n


def build(values, spans, n=83, capacity=30, words=None, deck=None,
          hint=None, general=False, shuffle=None, explicit_table=False,
          ordered_bank=True):
    """Exact partial inverse decks; all missing coordinates extend bijectively.

    Native bounded integers use the CP solver's lazy order literals, rather than
    an 83-way choice for every coordinate. No physical initial coordinate is
    fixed except when explicitly checking a PUBLIC supplied witness.
    """
    guard(15)
    m = cp_model.CpModel()
    nodes, paths, uf, live, joins = old.geometry(values, spans)
    # A common first action is unobservable: D1=D0 o F_q is arbitrary, and
    # c1=D1(0). It can use any later bank cut, so deleting it cannot enlarge the
    # required bank. This is an exact feasibility gauge, not key recovery.
    first = next(iter(nodes[0]["children"].values())) if len(nodes[0]["children"]) == 1 else None
    gauge_first = first is not None and all(uf.find(v) != uf.find(first)
                 for v in range(1, len(nodes)) if v != first)
    active_nodes = [v for v in range(1, len(nodes)) if not (gauge_first and v == first)]
    groups = sorted({uf.find(v) for v in active_nodes})
    q = {g: m.new_int_var(0, n-1, f"q{g}") for g in groups}
    h = tuple(shuffle) if shuffle is not None else old.faro(n)
    allowed = []
    bank = []
    selectors = {}
    if ordered_bank and not general:
        # Exactly K bank entries are safe for fixed H: every <=K used bank can
        # be extended to K distinct read sites. Strict sorting removes K! named
        # letter permutations. Each event then selects only among K entries.
        site_count = len({old.action(h, k)[0] for k in range(n)})
        kmax = min(capacity, site_count)
        bank = [m.new_int_var(0, n-1, f"bank{k}") for k in range(kmax)]
        bank_sites = [m.new_int_var(0, n-1, f"bank_site{k}") for k in range(kmax)]
        table = [(k, old.action(h, k)[0]) for k in range(n)]
        for k in range(kmax):
            m.add_allowed_assignments([bank[k], bank_sites[k]], table)
            if k:
                m.add(bank[k-1] < bank[k])
        m.add_all_different(bank_sites)
        for g in groups:
            selectors[g] = m.new_int_var(0, kmax-1, f"letter{g}")
            m.add_element(selectors[g], bank, q[g])
    else:
        allowed = [m.new_bool_var(f"used{k}") for k in range(n)]
        selections = defaultdict(list)
        # This unknown-H form permits smaller banks and does not assume that
        # an arbitrary H has thirty distinct read sites.
        for g in groups:
            for k in range(n):
                eq = m.new_bool_var(f"q{g}eq{k}")
                m.add(q[g] == k).only_enforce_if(eq)
                m.add(q[g] != k).only_enforce_if(eq.Not())
                m.add_implication(eq, allowed[k])
                selections[k].append(eq)
        for k in range(n):
            m.add_bool_or(selections[k]).only_enforce_if(allowed[k])
        m.add(sum(allowed) <= min(capacity, n))
    hh = None
    if general:
        hh = [m.new_int_var(0, n-1, f"H{x}") for x in range(n)]
        m.add_all_different(hh)
        sites = [m.new_int_var(0, n-1, f"read{k}") for k in range(n)]
        for k in range(n):
            w = m.new_bool_var(f"sitewrap{k}")
            m.add(sites[k] == hh[k]-k+n*w)
        for k in range(n):
            for l in range(k):
                m.add(sites[k] != sites[l]).only_enforce_if([allowed[k], allowed[l]])
        # General-H simultaneous cyclic conjugation allows one used cut = 0.
        m.add(allowed[0] == 1)
        if shuffle is not None:
            for x in range(n):
                m.add(hh[x] == h[x])
    elif not ordered_bank:
        hh = None
        by_site = defaultdict(list)
        for k in range(n):
            by_site[old.action(h, k)[0]].append(allowed[k])
        for xs in by_site.values():
            if len(xs) > 1:
                m.add_at_most_one(xs)
    states = [{} for _ in nodes]
    root_node = first if gauge_first else 0
    states[root_node] = {c: m.new_int_var(0, n-1, f"root{c}") for c in sorted(live[root_node])}
    m.add_all_different(list(states[root_node].values()))
    if gauge_first:
        m.add(states[root_node][nodes[first]["label"]] == 0)
    # states[0] aliases the normalized root solely for public replay/projections.
    states[0] = states[root_node]
    if deck is not None:
        first_q = next(iter(words.values()))[0] if gauge_first else None
        normalized = old.comp(deck, old.action(h, first_q)) if gauge_first else deck
        inverse = old.inv(normalized)
        for c, x in states[0].items():
            m.add(x == inverse[c])
    if hint is not None:
        hw, hd = hint
        first_q = next(iter(hw.values()))[0] if gauge_first else None
        normalized = old.comp(hd, old.action(h, first_q)) if gauge_first else hd
        inverse = old.inv(normalized)
        for c, x in states[0].items():
            m.add_hint(x, inverse[c])
        seen = set()
        if bank:
            used = sorted({k for name, path in paths.items() for v, k in zip(path, hw[name])
                           if uf.find(v) in q})
            sites = {old.action(h, k)[0] for k in used}
            for k in range(n):
                if len(used) >= len(bank):
                    break
                site = old.action(h, k)[0]
                if site not in sites:
                    used.append(k)
                    sites.add(site)
            used.sort()
            for x, k in zip(bank, used):
                m.add_hint(x, k)
        for name, path in paths.items():
            for v, k in zip(path, hw[name]):
                g = uf.find(v)
                if g not in q:
                    continue
                if g not in seen:
                    m.add_hint(q[g], k)
                    if bank:
                        m.add_hint(selectors[g], used.index(k))
                    seen.add(g)
    if old.structural_conflicts(values, spans):
        m.add_bool_or([])
    equations = 0
    inverse_h = old.inv(h)
    for v in active_nodes:
        guard(10)
        g, parent = uf.find(v), nodes[v]["parent"]
        observed = nodes[v]["label"]
        for c in sorted(live[v]):
            y = 0 if c == observed else m.new_int_var(0, n-1, f"y{v}_{c}")
            states[v][c] = y
            p = states[parent][c]
            a = m.new_bool_var("")
            b = m.new_bool_var("")
            u = m.new_int_var(0, n-1, "")
            if general:
                # p = H((y+q) mod n)-q mod n, exact unknown permutation.
                w = m.new_int_var(0, n-1, "")
                m.add(u == y+q[g]-n*a)
                m.add_element(u, hh, w)
                m.add(p == w-q[g]+n*b)
            else:
                m.add(u == p+q[g]-n*a)
                if n == 83 and not explicit_table:
                    high, special = m.new_bool_var(""), m.new_bool_var("")
                    m.add_at_most_one(high, special)
                    m.add(u >= 42).only_enforce_if(high)
                    m.add(u == 41).only_enforce_if(special)
                    m.add(u <= 40).only_enforce_if([high.Not(), special.Not()])
                    m.add(y == 2*p+q[g]+1-166*a-85*high-special+83*b)
                else:
                    w = m.new_int_var(0, n-1, "")
                    m.add_allowed_assignments([u, w], list(enumerate(inverse_h)))
                    m.add(y == w-q[g]+n*b)
            equations += 1
    if words is not None:
        for name, path in paths.items():
            for v, k in zip(path, words[name]):
                if uf.find(v) in q:
                    m.add(q[uf.find(v)] == k)
    validation = m.validate()
    if validation:
        raise ValueError(validation)
    if FIXED:
        chronological = list(dict.fromkeys(uf.find(v) for v in active_nodes))
        m.add_decision_strategy([q[g] for g in chronological], cp_model.CHOOSE_FIRST,
                                cp_model.SELECT_MIN_VALUE)
    stats = {"events": sum(map(len, values.values())), "trie_nodes": len(nodes)-1,
             "action_groups": len(groups), "live_equations": equations,
             "root_labels": len(states[0]), "suffix_unions": joins,
             "capacity": capacity, "n": n, "general_H": general,
             "common_first_action_gauge_removed": gauge_first,
             "normalized_root_node": root_node,
             "cut_bank_encoding": "strictly sorted extended bank and element selectors" if bank else "used-cut set",
             "search": "chronological cuts first, one worker, no LP" if FIXED else "automatic eight-worker portfolio",
             "explicit_table": explicit_table, "model_stats": m.model_stats()}
    return m, q, states, paths, uf, stats, hh


def solve(built, seconds, tag, workers=8):
    guard(seconds+5)
    m = built[0]
    p = GEN / f"{tag}.pbtxt"
    m.export_to_file(str(p))
    log = GEN / f"{tag}.log"
    s = cp_model.CpSolver()
    if FIXED:
        workers = 1
        s.parameters.search_branching = cp_model.FIXED_SEARCH
        s.parameters.linearization_level = 0
    s.parameters.max_time_in_seconds = seconds
    s.parameters.num_search_workers = workers
    s.parameters.random_seed = 20261024
    s.parameters.log_search_progress = True
    s.parameters.log_to_stdout = False
    with log.open("w", encoding="utf-8", newline="\n") as f:
        s.log_callback = lambda message: (f.write(message+"\n"), f.flush())
        t = time.monotonic()
        status = s.solve(m)
    name = s.status_name(status)
    verdict = "SAT" if status in (cp_model.OPTIMAL, cp_model.FEASIBLE) else (
        "UNSAT" if status == cp_model.INFEASIBLE else "TIMEOUT" if status == cp_model.UNKNOWN else "ERROR")
    row = {"verdict": verdict, "cp_status": name, "solver_limit_seconds": seconds,
           "solve_wall_seconds": time.monotonic()-t, "response": s.response_stats(),
           "encoding": built[5], "formula": {"path": p.relative_to(ROOT).as_posix(), **digest(p)},
           "log": {"path": log.relative_to(ROOT).as_posix(), **digest(log)},
           "workers": workers, "solver_version": importlib.metadata.version("ortools")}
    return row, s


def replay_public(values, built, solver, n=83, general=False):
    _, q, states, paths, uf, _, hh = built
    root = {c: solver.value(x) for c, x in states[0].items()}
    assert len(set(root.values())) == len(root)
    remaining = iter(sorted(set(range(n))-set(root.values())))
    positions = [root.get(c, None) for c in range(n)]
    positions = [next(remaining) if p is None else p for p in positions]
    deck = old.inv(positions)
    h = tuple(solver.value(x) for x in hh) if general else old.faro(n)
    outputs = 0
    for name, path in paths.items():
        d = deck
        for v, observed in zip(path, values[name]):
            if built[5]["common_first_action_gauge_removed"] and v == built[5]["normalized_root_node"]:
                assert d[0] == observed
                outputs += 1
                continue
            k = solver.value(q[uf.find(v)])
            d = old.comp(d, old.action(h, k))
            assert d[0] == observed
            outputs += 1
    return {"public_literal_outputs_replayed": outputs, "all_agree": True}


def public_data(seed, n=83):
    # Historical generator uses only the publicly known prefix/suffix geometry.
    sites = {old.action(old.faro(n), q)[0] for q in range(n)} - {0}
    return old.public_packet(seed, n=n, alphabet=min(5, len(sites)))


def controls(tag, seconds):
    scalar = 0
    for p in range(83):
        for k in range(83):
            assert scalar_inverse(p, k) == old.inv(old.action(old.faro(83), k))[p]
            scalar += 1
    # Full geometry, completely free actions/reset, fresh deterministic public key.
    values, words, deck, _ = public_data(2026102451)
    results = []
    for stage in ["A", "triangle", "all"]:
        spans = spans_for(stage)
        vals = truncate(values, spans)
        built = build(vals, spans, hint=None)
        row, solver = solve(built, seconds, f"{tag}_free_{stage}")
        if row["verdict"] == "SAT":
            row.update(replay_public(vals, built, solver))
        results.append({"control": "free_full83", "stage": stage, **row})
        put(f"{tag}_free_{stage}.json", results[-1])
    # Partial hints are disclosed as hints (not constraints or original-key credit).
    vals = truncate(values, spans_for("all"))
    built = build(vals, spans_for("all"), hint=(words, deck))
    row, solver = solve(built, seconds, f"{tag}_hint_all")
    if row["verdict"] == "SAT":
        row.update(replay_public(vals, built, solver))
    put(f"{tag}_hint_all.json", row)
    # Guaranteed inconsistent geometry: a repeated source has different targets.
    damaged = {k: list(v) for k, v in vals.items()}
    _, a, i, b, j, length = old.STRONG[0]
    pairs = [(x, y) for x in range(length) for y in range(x+1, length)
             if damaged[a][i+x-1] == damaged[a][i+y-1]]
    x, y = pairs[0]
    damaged[b][j+y-1] = (damaged[b][j+x-1]+1) % 83
    built = build(damaged, spans_for("all"))
    bad, _ = solve(built, seconds, f"{tag}_contradiction")
    assert bad["verdict"] == "UNSAT"
    put(f"{tag}_contradiction.json", bad)
    put(f"{tag}.json", {"scalar_cases": scalar, "public_seed": 2026102451,
        "free_results": [{"stage": r["stage"], "verdict": r["verdict"]} for r in results],
        "hint_result": row["verdict"], "contradiction": bad["verdict"],
        "no_recovery_gate_credit": True})


def gauge_controls(tag, seconds):
    results = []
    for seed, n, hinted in [(2026102451, 83, True), (2026102452, 5, False),
                             (2026102453, 5, False)]:
        values, words, deck, _ = public_data(seed, n)
        vals = truncate(values, spans_for("all"))
        built = build(vals, spans_for("all"), n=n, capacity=min(n, 30),
                      hint=(words, deck) if hinted else None)
        row, s = solve(built, seconds, f"{tag}_{n}_{seed}")
        if row["verdict"] == "SAT":
            row.update(replay_public(vals, built, s, n=n))
        row.update(seed=seed, key_hints_supplied=hinted)
        put(f"{tag}_{n}_{seed}.json", row)
        results.append({"seed": seed, "n": n, "hinted": hinted,
                        "verdict": row["verdict"]})
    put(f"{tag}.json", {"results": results, "status": "PASS" if all(
        r["verdict"] == "SAT" for r in results) else "INCOMPLETE",
        "no_recovery_gate_credit": True})


def target(stage, tag, seconds, general=False, table=False):
    if FIXED:
        fixed_control = json.loads((OUT/f"FIXED_PUBLIC_{stage}.json").read_text())
        assert fixed_control["verdict"] == "SAT", "No fixed-search Eye release without free public success"
        assert fixed_control["encoding"]["search"].startswith("chronological")
    if not general:
        assert json.loads((OUT/"SORTED_CONTROLS_V4.json").read_text())["status"] == "PASS"
        assert json.loads((OUT/"TINY_DUAL_SORTED_V4.json").read_text())["both_CP_and_CaDiCaL_agree_with_oracle"]
    values, spans = target_values(stage), spans_for(stage)
    t = time.monotonic()
    built = build(values, spans, general=general, explicit_table=table)
    build_seconds = time.monotonic()-t
    row, solver = solve(built, seconds, tag)
    row.update(stage=stage, maps=STAGES[stage], input=digest(old.DATA),
               build_wall_seconds=build_seconds,
               assignment_count="UNKNOWN" if row["verdict"] != "UNSAT" else 0,
               necessary_condition_only=True, original_key_gate="unchanged")
    if row["verdict"] == "SAT":
        # Authorized structural projection only: omit full action word and D0.
        # Test singleton cuts and equality relations with further bounded calls
        # in a separate explicitly receipted projection stage if cheap.
        root_label = min(built[2][0])
        row["structural_projection"] = {"one_initial_label": root_label,
            "one_initial_position": solver.value(built[2][0][root_label]),
            "bank_size_in_witness": len({solver.value(x) for x in built[1].values()}),
            "forced": "No forced claim from a single witness; requires complement UNSAT checks."}
        # Partial projected candidates saved ignored, never complete target key.
        candidates = {str(g): solver.value(x) for g, x in list(built[1].items())[:4]}
        (GEN / f"{tag}_projection_candidates.json").write_text(json.dumps(candidates), encoding="utf-8")
    put(f"{tag}.json", row)
    print(json.dumps({"tag": tag, "verdict": row["verdict"], "build_seconds": build_seconds,
                      "solve_seconds": row["solve_wall_seconds"]}), flush=True)
    if row["verdict"] == "UNSAT":
        # A distinct equation encoding is required before reporting a certified
        # negative. Keep an unconfirmed primary negative explicit if this caps.
        other = build(values, spans, general=general, explicit_table=not table,
                      ordered_bank=False)
        independent, _ = solve(other, min(seconds, 300), tag+"_INDEPENDENT", workers=1)
        put(f"{tag}_INDEPENDENT.json", independent)
    elif row["verdict"] == "SAT":
        projections = []
        for g, candidate in list(candidates.items())[:2]:
            other = build(values, spans, general=general, explicit_table=table)
            other[0].add(other[1][int(g)] != candidate)
            query, _ = solve(other, min(seconds, 30), f"{tag}_FORCED_{g}")
            projections.append({"anonymous_group": int(g), "candidate_cut": candidate,
                "complement_verdict": query["verdict"], "forced": query["verdict"] == "UNSAT",
                "receipt": f"{tag}_FORCED_{g}.json"})
            put(f"{tag}_FORCED_{g}.json", query)
        put(f"{tag}_PROJECTIONS.json", {"queries": projections,
            "count": "At least one normalized assignment; no exhaustive full-solution enumeration.",
            "no_plaintext_or_full_key_extracted": True})


def baseline():
    paths = ["scripts/infaro_joint_test_20261024.py", "scripts/verify_infaro_joint_20261024.py",
        "notes/INFARO_JOINT_TEST_20261024.md", "results/fresh_eyes_20261024/VALUES.json",
        "results/infaro_joint_test_20261024/TARGET_IN_STRONG.json",
        "results/infaro_joint_test_20261024/OUTFARO_LINEAR.json",
        "results/infaro_joint_test_20261024/PREDICTIONS.json"]
    prior = json.loads((ROOT / "results/infaro_joint_test_20261024/BASELINE_MANIFEST.json").read_text())
    paths += [x["path"] for x in prior["files"] if x["path"] not in paths and x["path"] not in
              {"AGENTS.md", "README.md", "notes/IDEAS.md", "data/research-map.json"}]
    put("BASELINE.json", {"utc": utc(), "files": [{"path": p, **digest(ROOT/p)} for p in paths]})
    distributions = []
    for d in importlib.metadata.distributions():
        files = []
        for f in d.files or []:
            p = Path(d.locate_file(f)).resolve()
            if p.is_file() and p.is_relative_to(GEN.resolve()):
                files.append({"path": p.relative_to(ROOT).as_posix(), **digest(p)})
        distributions.append({"name": d.metadata["Name"], "version": d.version,
                              "files": files, "bytes": sum(x["bytes"] for x in files)})
    put("DEPENDENCIES.json", {"python": sys.version, "packages": distributions,
        "installation": "python -m venv results/infaro_sat_staged_20261024/generated/venv; local venv python -m pip install ortools==9.15.6755 python-sat==1.9.dev17",
        "source": "Anonymous public PyPI; local ignored venv; no login."})


def public_stage(stage, tag, seconds):
    values, _, _, _ = public_data(2026102451)
    spans = spans_for(stage)
    vals = truncate(values, spans)
    built = build(vals, spans)
    row, solver = solve(built, seconds, tag)
    if row["verdict"] == "SAT":
        row.update(replay_public(vals, built, solver))
    row.update(stage=stage, public_seed=2026102451,
               public_key_or_word_hints=False, no_original_key_gate_credit=True)
    put(tag+".json", row)
    print(json.dumps({"tag": tag, "verdict": row["verdict"]}), flush=True)


def main():
    global FIXED
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["baseline", "controls", "gauge_controls", "public", "target"])
    ap.add_argument("--stage", choices=list(STAGES), default="all")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--seconds", type=float, default=60)
    ap.add_argument("--outer", type=float, default=300)
    ap.add_argument("--general", action="store_true")
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--fixed", action="store_true", help="Public-preflight cut-first search; requires a free full83 positive before Eye use")
    ap.add_argument("--child", action="store_true")
    args = ap.parse_args()
    FIXED = args.fixed
    guard(10)
    GEN.mkdir(parents=True, exist_ok=True)
    if not args.child:
        start = utc()
        seconds = min(args.outer, (DEADLINE-datetime.now(timezone.utc)).total_seconds()-5)
        command = [sys.executable, str(Path(__file__).resolve()), *sys.argv[1:], "--child"]
        executed = digest(__file__)
        put(args.tag+"_START.json", {"utc": start, "command": command, "source": executed,
            "outer_timeout": seconds, "solver_seconds_each": args.seconds, "stage": args.stage,
            "deadline": DEADLINE.isoformat()})
        t = time.monotonic()
        try:
            proc = subprocess.run(command, cwd=ROOT, timeout=seconds, check=False)
            code = proc.returncode
        except subprocess.TimeoutExpired:
            code = 124
        put(args.tag+"_END.json", {"start": start, "end": utc(), "wall_seconds": time.monotonic()-t,
            "exit_code": code, "source": executed,
            "outer_timeout": seconds, "verdict_if_missing_child_receipt": "TIMEOUT" if code == 124 else "ERROR"})
        raise SystemExit(code)
    if args.mode == "baseline":
        baseline()
    elif args.mode == "controls":
        controls(args.tag, args.seconds)
    elif args.mode == "gauge_controls":
        gauge_controls(args.tag, args.seconds)
    elif args.mode == "public":
        public_stage(args.stage, args.tag, args.seconds)
    else:
        target(args.stage, args.tag, args.seconds, args.general, args.table)


if __name__ == "__main__":
    main()
