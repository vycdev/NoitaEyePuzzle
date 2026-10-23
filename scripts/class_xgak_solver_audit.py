"""Synthetic-only audit adapter for the pinned public class-XGAK SAT tool.

Never executes upstream data assignments, generators, CLI or eyes mode. Run
with the local venv's Python. All planted keys and plaintexts here are public.
"""
import argparse
import ast
import hashlib
import importlib.metadata
import itertools
import json
import os
from pathlib import Path
import platform
import random
import subprocess
import sys
import time
import urllib.request

from class_xgak import ROOT, class_map, make_key, encode, forbidden_pairs, PARTITIONS

BASE = ROOT / "results/class_xgak_20261023"
GEN = BASE / "generated"
UPSTREAM = GEN / "upstream/xgak_sat.py"
PIN_SHA256 = "86970e1b7eda319697aa272a34bd077903e72c45a27531f28607f53ab272b0fa"
FUNCTIONS = {"Pool", "encode", "decode_sigma", "check_full", "solve"}


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def fetch_sources():
    """Only the four pinned anonymous public text files in this run's manifest."""
    rows = json.loads((BASE / "SOURCE_MANIFEST.json").read_text())
    assert len(rows) == 4
    for row in rows:
        path = ROOT / row["path"].replace("\\", "/")
        assert path.resolve().is_relative_to(GEN.resolve())
        assert row["url"].startswith("https://raw.githubusercontent.com/")
        raw = urllib.request.urlopen(row["url"], timeout=60).read()
        assert len(raw) == row["size"] and hashlib.sha256(raw).hexdigest() == row["sha256"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        print(path.relative_to(ROOT).as_posix())


def upstream_library():
    raw = UPSTREAM.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN_SHA256
    tree = ast.parse(raw.decode("utf-8"))
    nodes = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))
             or isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in FUNCTIONS]
    assert {n.name for n in nodes if hasattr(n, "name")} == FUNCTIONS
    module = ast.Module(body=nodes, type_ignores=[])
    scope = {"__file__": str(UPSTREAM), "__name__": "audited_library"}
    exec(compile(module, str(UPSTREAM), "exec"), scope)
    # Receipt makes it possible to inspect exactly which source was executable.
    extracted = ast.unparse(module) + "\n"
    (GEN / "audited_library.py").write_text(extracted, encoding="utf-8")
    return scope


def packet(n, alphabet, groups, seed, count, length):
    cls = class_map(alphabet, groups)
    key = make_key(n, cls, seed)
    rng = random.Random(seed + 10000)
    pts = [[rng.randrange(len(alphabet)) for _ in range(length)] for _ in range(count)]
    withheld = [[rng.randrange(len(alphabet)) for _ in range(40)] for _ in range(3)]
    return dict(n=n, alphabet=alphabet, key=key, plaintext=pts,
                ciphertext=[encode(key, pt) for pt in pts], withheld_plaintext=withheld,
                withheld_ciphertext=[encode(key, pt) for pt in withheld], seed=seed)


def gauge_equal(planted, returned, partial_deck):
    """Exact coloured-generator graph isomorphism with fixed letters/cards.

    Propagation checks all shuffle edges in both directions. Backtracking only
    fills disconnected components left unanchored by read sites/card labels.
    No ciphertext-label or plaintext-letter renaming is permitted.
    """
    n = len(planted["deck"])
    gp, gr = planted["classes"], returned["classes"]
    k = len(planted["shuffles"])
    class_perms = [list(range(k))]
    if returned.get("unknown_classes"):
        class_perms = list(itertools.permutations(range(k)))
    for cp in class_perms:
        if any(cp[gr[a]] != gp[a] for a in range(len(gp))):
            continue
        sp = [planted["shuffles"][cp[c]] for c in range(k)]
        sr = returned["shuffles"]
        ip, ir = [], []
        for bank, invs in [(sp, ip), (sr, ir)]:
            for s in bank:
                inv = [0] * n
                for p, q in enumerate(s):
                    inv[q] = p
                invs.append(inv)
        pd = {card: p for p, card in enumerate(planted["deck"])}
        seeds = [(returned["read"][a], planted["read"][a]) for a in range(len(gp))]
        seeds += [(p, pd[card]) for p, card in enumerate(partial_deck) if card is not None]

        def propagate(h, hi, work):
            while work:
                u, v = work.pop()
                if u in h:
                    if h[u] != v:
                        return None
                    continue
                if v in hi:
                    return None
                h[u], hi[v] = v, u
                for c in range(k):
                    work.append((sr[c][u], sp[c][v]))
                    work.append((ir[c][u], ip[c][v]))
            return h, hi

        def search(h, hi):
            if len(h) == n:
                return h
            u = next(p for p in range(n) if p not in h)
            for v in range(n):
                if v not in hi:
                    state = propagate(h.copy(), hi.copy(), [(u, v)])
                    if state:
                        result = search(*state)
                        if result is not None:
                            return result
            return None

        state = propagate({}, {}, seeds[:])
        found = search(*state) if state else None
        if found is not None:
            assert all(found[returned["read"][a]] == planted["read"][a] for a in range(len(gp)))
            assert all(found[sr[c][p]] == sp[c][found[p]] for c in range(k) for p in range(n))
            assert all(card is None or card == planted["deck"][found[p]] for p, card in enumerate(partial_deck))
            # For unconstrained reset sites a matching deck completion exists.
            return dict(equal=True, class_relabeling=list(cp), position_map=[found[p] for p in range(n)])
    return dict(equal=False)


def evaluate(sig, classes, data, fit_pts, fit_cts, unknown_classes=False):
    n, a = data["n"], len(data["alphabet"])
    partial, cardpos, conflicts = [None] * n, {}, []
    for m, (pt, ct) in enumerate(zip(fit_pts, fit_cts)):
        trajectory = encode(dict(deck=list(range(n)), read=list(range(a)),
                                 classes=classes, shuffles=sig), pt)
        for t, (p, card) in enumerate(zip(trajectory, ct)):
            if (partial[p] is not None and partial[p] != card) or (card in cardpos and cardpos[card] != p):
                conflicts.append([m, t, p, card])
            partial[p], cardpos[card] = card, p
    unknown = [p for p, card in enumerate(partial) if card is None]
    out = dict(reset_deck_known_entries=n-len(unknown), reset_deck_unknown_positions=unknown,
               shared_reset_conflicts=conflicts, complete_reset_deck=not unknown and not conflicts)
    returned = dict(deck=partial[:], read=list(range(a)), classes=classes, shuffles=sig,
                    unknown_classes=unknown_classes)
    out["gauge_comparison"] = (dict(not_applicable="adversarial packet, no planted fitting key")
        if data.get("adversarial") else gauge_equal(data["key"], returned, partial)
        if not conflicts else {"equal": False})
    if conflicts:
        out["exact_training_replay"] = False
        return out, returned
    # A deterministic completion is just one witness, never counted as recovery.
    remaining = iter(sorted(set(range(n)) - set(cardpos)))
    representative = [next(remaining) if card is None else card for card in partial]
    returned["deck"] = representative
    out["completion_is_arbitrary"] = bool(unknown)
    out["representative_deck"] = representative
    out["forbidden_letter_pairs"] = forbidden_pairs(returned)
    out["exact_training_replay"] = (all(encode(returned, pt) == ct for pt, ct in zip(fit_pts, fit_cts))
                                    if any(fit_pts) else None)
    for label, pts, cts in [("full_messages", data["plaintext"], data["ciphertext"]),
                            ("withheld_messages", data["withheld_plaintext"], data["withheld_ciphertext"])]:
        if label == "withheld_messages" and data.get("adversarial"):
            continue
        predictions = [encode(returned, pt) for pt in pts]
        out[label] = dict(symbols=sum(map(len, cts)),
                          correct=sum(u == v for x, y in zip(predictions, cts) for u, v in zip(x, y)),
                          exact=predictions == cts)
    return out, returned


def worker(spec_path, result_path):
    spec = json.loads(spec_path.read_text())
    data = json.loads((BASE / spec["packet"]).read_text())
    lib = upstream_library()
    known = spec.get("text", "full")
    prefix = 20 if known == "partial" else None
    fit_pts = data["plaintext"] if known != "none" else [[] for _ in data["plaintext"]]
    classes = data["key"]["classes"] if not spec.get("unknown_classes") else None
    start = time.perf_counter()
    row = dict(spec=spec, status="encoding", python=sys.version, platform=platform.platform(),
               python_sat=importlib.metadata.version("python-sat"))
    write(result_path, row)
    try:
        s, sb, ncl, nv, bits = lib["encode"](
            data["ciphertext"], fit_pts, classes, data["n"], len(data["alphabet"]),
            len(data["key"]["shuffles"]), spec.get("dmax", 12), prefix=prefix,
            symbreak=True, longeq=True, anchor_all=spec.get("anchor_all", True))
    except ValueError as exc:
        row.update(status="unsupported", error=str(exc))
        write(result_path, row)
        return
    row.update(status="solving", variables=nv, clauses=ncl, encode_seconds=time.perf_counter()-start,
               supplied_plaintext_symbols=sum(len(pt[:prefix] if prefix else pt) for pt in fit_pts))
    write(result_path, row)
    tick = time.perf_counter()
    res = lib["solve"](s, spec.get("timeout", 120))
    row.update(status="SAT" if res else "UNSAT", solve_seconds=time.perf_counter()-tick)
    if res:
        model = s.get_model()
        sig = lib["decode_sigma"](model, sb, data["n"], len(data["key"]["shuffles"]), bits)
        if classes is None:
            positive = set(x for x in model if x > 0)
            classes = [int(v in positive) for v in lib["encode"].class_vars]
        usepts = [pt[:prefix] if prefix else pt for pt in fit_pts]
        usects = [ct[:len(pt)] for ct, pt in zip(data["ciphertext"], usepts)]
        row["upstream_full_pair_check"] = dict(zip(["bad", "total"], lib["check_full"](
            sig, data["ciphertext"], data["plaintext"], classes, data["n"])))
        row["evaluation"], key = evaluate(sig, classes, data, usepts, usects, bool(spec.get("unknown_classes")))
        row["returned_witness"] = key
    s.delete()
    row["total_seconds"] = time.perf_counter()-start
    write(result_path, row)


def orchestrate(only=None):
    GEN.mkdir(parents=True, exist_ok=True)
    groups = PARTITIONS["Q_green"]
    packets = {
        "small": packet(13, "MAGUSQ", groups, 202610231, 7, 65),
        "medium": packet(23, "MGIABDSUV", groups, 202610232, 9, 95),
        "medium41": packet(41, "MGICRABDEFSUVWX", groups, 202610235, 9, 105),
        "large_timeout": packet(83, "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", groups, 202610233, 9, 65),
        # Separate artificial two-class API control, not an altar assignment.
        "two_class": packet(13, "ABCDEF", ["ACE", "BDF"], 202610234, 7, 65),
    }
    # Directly contradictory shared-reset packet: same plaintext, distinct c0.
    bad = json.loads(json.dumps(packets["small"]))
    bad["plaintext"] = [[0, 1, 2], [0, 1, 2]]
    bad["ciphertext"] = [[0, 1, 2], [3, 1, 2]]
    packets["contradictory"] = bad
    # Deliberate omitted cross-message anchor beyond dmax, no fitting/selection.
    bad2 = json.loads(json.dumps(packets["small"]))
    bad2["plaintext"] = [[0, 1, 2, 3], [0, 1, 2, 3]]
    bad2["ciphertext"] = [[0, 1, 2, 3], [0, 1, 2, 4]]
    packets["anchor_counterexample"] = bad2
    # The SAT library has no universal no-doubles axiom; this violates that axiom.
    bad3 = json.loads(json.dumps(packets["small"]))
    bad3["plaintext"], bad3["ciphertext"] = [[0, 0]], [[0, 0]]
    packets["no_doubles_counterexample"] = bad3
    # Same omitted-anchor defect at the upstream ACTUAL default Dmax=16.
    bad4 = json.loads(json.dumps(packets["medium"]))
    bad4["plaintext"] = [[0] * 18, [0] * 18]
    bad4["ciphertext"] = [list(range(18)), list(range(17)) + [18]]
    packets["actual_default_counterexample"] = bad4
    for data in [bad, bad2, bad3, bad4]:
        data["adversarial"] = True
        data["key_note"] = "Base-generation key is not a planted fitting key for this deliberately altered packet."
    for name, data in packets.items():
        write(BASE / (name + "_PACKET.json"), data)
    specs = []
    for scale in ["small", "medium"]:
        for mode in ["full", "partial", "none"]:
            specs.append(dict(name=f"{scale}_{mode}", packet=f"{scale}_PACKET.json", text=mode,
                              timeout=120 if scale == "small" else 300))
    for mode in ["full", "partial", "none"]:
        specs.append(dict(name=f"medium41_{mode}", packet="medium41_PACKET.json", text=mode, timeout=600))
    specs += [dict(name="two_class_unknown", packet="two_class_PACKET.json", unknown_classes=True, timeout=120),
              dict(name="three_class_unknown", packet="small_PACKET.json", unknown_classes=True, timeout=120),
              dict(name="contradictory", packet="contradictory_PACKET.json", timeout=120),
              dict(name="default_anchor_counterexample", packet="anchor_counterexample_PACKET.json",
                   dmax=2, anchor_all=False, timeout=120),
              dict(name="complete_anchor_counterexample", packet="anchor_counterexample_PACKET.json",
                   dmax=2, anchor_all=True, timeout=120),
              dict(name="no_doubles_counterexample", packet="no_doubles_counterexample_PACKET.json", timeout=120),
              dict(name="controlled_timeout", packet="large_timeout_PACKET.json", timeout=0.25),
              dict(name="actual_default16_counterexample", packet="actual_default_counterexample_PACKET.json",
                   dmax=16, anchor_all=False, timeout=120),
              dict(name="actual_default16_complete_anchor", packet="actual_default_counterexample_PACKET.json",
                   dmax=16, anchor_all=True, timeout=120)]
    write(BASE / "SPECS.json", specs)
    rows = []
    for spec in specs:
        name = spec["name"]
        if only is not None and name not in only:
            old = json.loads((BASE / (name + "_RESULT.json")).read_text())
            rows.append({k: v for k, v in old.items() if k not in ["returned_witness", "evaluation"]})
            continue
        spec_path, out_path = GEN / (name + "_spec.json"), BASE / (name + "_RESULT.json")
        write(spec_path, spec)
        log_path = GEN / (name + ".log")
        tick = time.perf_counter()
        with log_path.open("w", encoding="utf-8") as log:
            proc = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "worker",
                                     str(spec_path), str(out_path)], stdout=log, stderr=subprocess.STDOUT)
            try:
                code = proc.wait(timeout=spec["timeout"]+30)
            except subprocess.TimeoutExpired:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
                else:
                    proc.kill()
                code = proc.wait()
        row = json.loads(out_path.read_text())
        row.update(exit_code=code, wall_seconds=time.perf_counter()-tick,
                   log=log_path.relative_to(ROOT).as_posix())
        if row["status"] == "solving":
            row["status"] = "UNKNOWN(timeout)" if "TIMEOUT after" in log_path.read_text() else "ERROR"
        write(out_path, row)
        rows.append({k: v for k, v in row.items() if k not in ["returned_witness", "evaluation"]})
        print(f"{name}: {row['status']} wall={row['wall_seconds']:.3f}s", flush=True)
    write(BASE / "SOLVER_SUMMARY.json", rows)
    # Large/generated source and log bytes are never committed directly.
    manifest = []
    for p in sorted(GEN.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            raw = p.read_bytes()
            manifest.append(dict(path=p.relative_to(ROOT).as_posix(), size=len(raw),
                                 sha256=hashlib.sha256(raw).hexdigest()))
    write(BASE / "GENERATED_MANIFEST.json", manifest)


def verify_receipts():
    """Replay saved witnesses directly; never run SAT or read real messages."""
    cases, exact_controls = [], 0
    for spec in json.loads((BASE / "SPECS.json").read_text()):
        name = spec["name"]
        row = json.loads((BASE / (name + "_RESULT.json")).read_text())
        data = json.loads((BASE / spec["packet"]).read_text())
        if row["status"] == "SAT":
            witness = row["returned_witness"]
            if not data.get("adversarial") and spec.get("text") != "none":
                prefix = 20 if spec.get("text") == "partial" else None
                fit_pts = [pt[:prefix] if prefix else pt for pt in data["plaintext"]]
                fit_cts = [ct[:len(pt)] for ct, pt in zip(data["ciphertext"], fit_pts)]
                assert all(encode(witness, pt) == ct for pt, ct in zip(fit_pts, fit_cts))
                eq = row["evaluation"]["gauge_comparison"]["equal"]
                if spec["name"] in ["small_full", "small_partial", "medium_full", "medium_partial", "two_class_unknown"]:
                    assert eq
                if eq:
                    exact_controls += 1
                    assert all(encode(witness, pt) == ct for pt, ct in zip(data["plaintext"], data["ciphertext"]))
                    assert all(encode(witness, pt) == ct for pt, ct in zip(data["withheld_plaintext"], data["withheld_ciphertext"]))
                    assert not forbidden_pairs(witness)
                    h = row["evaluation"]["gauge_comparison"]["position_map"]
                    cp = row["evaluation"]["gauge_comparison"]["class_relabeling"]
                    original = data["key"]
                    assert sorted(h) == list(range(data["n"]))
                    assert all(witness["deck"][p] == original["deck"][h[p]] for p in range(data["n"]))
                    assert all(h[witness["read"][a]] == original["read"][a] for a in range(len(data["alphabet"])))
                    assert all(h[s[p]] == original["shuffles"][cp[c]][h[p]]
                               for c, s in enumerate(witness["shuffles"]) for p in range(data["n"]))
            if "anchor_counterexample" in name or name == "actual_default16_counterexample":
                assert row["evaluation"]["shared_reset_conflicts"]
                assert row["upstream_full_pair_check"]["bad"] == 0
        elif name in ["contradictory", "complete_anchor_counterexample", "actual_default16_complete_anchor"]:
            assert row["status"] == "UNSAT"
        elif name.startswith("medium41_"):
            assert row["status"] == "UNKNOWN(timeout)" and row["exit_code"] == 3
        elif name == "controlled_timeout":
            assert row["status"] == "UNKNOWN(timeout)" and row["exit_code"] == 3
        elif name == "three_class_unknown":
            assert row["status"] == "unsupported"
        cases.append(dict(name=name, status=row["status"]))
    synthetic = json.loads((BASE / "SYNTHETIC.json").read_text())
    original = synthetic["nonidentifiable_original_key"]["original"]
    alternative = synthetic["nonidentifiable_original_key"]["alternative"]
    assert not gauge_equal(original, alternative, alternative["deck"])["equal"]
    write(BASE / "VERIFICATION.json", dict(status="PASS", cases=cases,
        exact_known_or_partial_key_controls=exact_controls, withheld_symbols_per_control=120,
        original_key_nonidentifiability_counterexample_not_gauge_equivalent=True,
        note="Saved-witness literal replay and direct gauge-equation checks; no SAT invocation or real input."))
    print("PASS: saved witnesses, exact gauge equations, withheld ciphertext, counterexamples and caps")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["run", "worker", "fetch", "verify"])
    parser.add_argument("paths", nargs="*", type=Path)
    parser.add_argument("--only", nargs="+", help="Run only these named supplementary cases; preserve completed receipts")
    args = parser.parse_args()
    if args.mode == "run":
        orchestrate(args.only)
    elif args.mode == "fetch":
        fetch_sources()
    elif args.mode == "verify":
        verify_receipts()
    else:
        worker(*args.paths)
