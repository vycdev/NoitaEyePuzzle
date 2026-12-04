"""Partition the W252 structural projection by W1 phase and cut location."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import itertools
import json
from math import prod
from pathlib import Path
import sys
import tempfile
from time import perf_counter, process_time

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W274"
GENERATED = ROOT / "generated/work_W274"
W252_ARCHIVE = Path("generated/work_W252/interval_reasons.jsonl.gz")

sys.path.insert(0, str(ROOT / "scripts/work/W252"))
import interval_branch as w252
from full_prefix import entering_one_hot
from screen_branch import (
    band_replay, eye_inputs, formula_hash, learned_formula, load_records, pin,
)

prior = w252.prior
LABELS, ANCHOR, PHASES = w252.LABELS, w252.ANCHOR, w252.PHASES
CHOICES = w252.BRANCH
W1 = 1
SOLVE_CAP = 360
REPLAY_CAP = 540


@dataclass(frozen=True)
class Branch:
    phase: int
    kind: str

    @property
    def name(self):
        return f"p{self.phase}_{self.kind}"

    def cuts(self, length):
        midpoint = length // 2
        if self.kind == "none":
            return (None,)
        if self.kind == "early":
            return tuple(range(1, min(midpoint + 1, length)))
        return tuple(range(midpoint + 1, length))


BRANCHES = tuple(Branch(p, kind) for p in PHASES for kind in ("none", "early", "late"))


def choice_branch(phase, cut, length):
    """Classify a literal legal boundary without generating the branch menu."""
    if cut is None:
        return Branch(phase, "none")
    if not 1 <= cut < length:
        raise ValueError(f"{cut} is not an interior boundary of length {length}")
    return Branch(phase, "early" if 2 * cut <= length else "late")


def branch_clauses(panel, branch):
    selected, = (tape for tape in panel if tape.phase == branch.phase)
    admissible = branch.cuts(len(selected.tape))
    rules = [] if selected.gate is None else [(selected.gate,)]
    if None not in admissible:
        rules.append(tuple(selected.cuts[cut - 1] for cut in admissible))
    rules.extend((-var,) for cut, var in enumerate(selected.cuts, 1) if cut not in admissible)
    return rules


def independent_branch_clauses(panel, branch):
    selected, = (tape for tape in panel if tape.phase == branch.phase)
    length = len(selected.tape)
    if len(selected.cuts) != max(0, length - 1):
        raise ValueError("the boundary inventory does not match the physical tape length")
    allowed, denied = [], []
    for cut, literal in enumerate(selected.cuts, 1):
        if choice_branch(branch.phase, cut, length) == branch:
            allowed.append(literal)
        else:
            denied.append((-literal,))
    rules = [(selected.gate,)] if selected.gate is not None else []
    if choice_branch(branch.phase, None, length) != branch:
        rules.append(tuple(allowed))
    return rules + denied


def check_split(sizes):
    unrestricted = prod(sum(tapes.values()) for tapes in sizes)
    other_vectors = prod(sum(tapes.values()) for i, tapes in enumerate(sizes) if i != W1)
    groups = {}
    seen = Counter()
    physical = sizes[W1]
    expected = {(phase, cut) for phase, length in physical.items()
                for cut in (None, *range(1, length))}
    for branch in BRANCHES:
        cuts = branch.cuts(physical[branch.phase])
        groups[branch.name] = {"cuts": cuts, "n_vectors": other_vectors * len(cuts)}
        for cut in cuts:
            if choice_branch(branch.phase, cut, physical[branch.phase]) != branch:
                raise ValueError("classification disagrees with branch cut list")
            seen[branch.phase, cut] += 1
    if seen != Counter(expected) or sum(row["n_vectors"] for row in groups.values()) != unrestricted:
        raise ValueError("the branches are not disjoint and exhaustive")
    return {"phase_and_cut_vectors": unrestricted, "branch_counts": groups,
            "other_phase_vectors_per_branch": prod(len(s) for i, s in enumerate(sizes) if i != W1)}


def prepare():
    for path in (RESULTS, GENERATED):
        path.mkdir(parents=True, exist_ok=True)
    prior.GENERATED = GENERATED
    tempfile.tempdir = str(GENERATED)


def archive_receipt(data, metadata):
    """Return records only after matching the W252 seal or the retained copy."""
    local = RESULTS / "w252_intervals.json"
    if local.is_file():
        saved = prior.read(local)
        if saved["upstream_sha256"] != metadata["sha256"]:
            raise ValueError("retained records identify a different W252 archive")
        records = saved["records"]
    else:
        external = ROOT.parent / "NoitaEyePuzzle-work2" / W252_ARCHIVE
        archive = ROOT / W252_ARCHIVE
        if not archive.is_file():
            archive = external
        receipt = pin(archive) if archive.is_relative_to(ROOT) else external_pin(archive)
        if (receipt["bytes"], receipt["sha256"]) != (metadata["bytes"], metadata["sha256"]):
            raise ValueError("W252 interval archive does not match the recorded bytes")
        records = list(load_records(archive))
    if len(records) != data["reason_pairs"]:
        raise ValueError("W252 interval record count does not match")
    return records


def external_pin(path):
    with path.open("rb") as stream:
        return {"bytes": path.stat().st_size, "sha256": hashlib.file_digest(stream, "sha256").hexdigest()}


def load_inputs():
    _, original, reconstructed, physical, framing = eye_inputs()
    sizes = [{phase: len(tape) for phase, tape in options} for options in reconstructed]
    split = check_split(sizes)
    if split["phase_and_cut_vectors"] != framing["phase_and_cut_vectors"]:
        raise ValueError("split count differs from unrestricted framing")
    lazy, old_carry = prior.read(ROOT / "results/work/W252/eye.json")["projection"]["attempts"]
    records = archive_receipt(lazy, lazy["reason_artifact"])
    search = w252.build(original, kind="carry")
    independent = w252.build(reconstructed, kind="carry")
    search_clauses = learned_formula(search, records, independent=False)
    replay_clauses = learned_formula(independent, records, independent=True)
    digest = formula_hash(replay_clauses)
    if (replay_clauses != search_clauses or search.top != independent.top or
            digest != old_carry["base_sha256"] or len(replay_clauses) != old_carry["base_clauses"]):
        raise ValueError("reconstruction differs from the original unrestricted W252 carry formula")
    write_json("w252_intervals.json", {"upstream_sha256": lazy["reason_artifact"]["sha256"],
                                      "records": records}, compact=True)
    # W252's base wrapper and witness decoder deliberately share this allocation.
    base = prior.assemble(original, LABELS, anchor=ANCHOR)
    replay_base = prior.assemble(reconstructed, LABELS, anchor=ANCHOR)
    if base.clauses != replay_base.clauses or base.size != search.top or base.size != replay_base.size:
        raise ValueError("linked-carry maps differ after physical replay")
    framing.update(split=split, verified_records=len(records), unrestricted_sha256=digest,
                   unrestricted_clause_count=len(search_clauses), variables=base.size)
    return original, reconstructed, physical, base, replay_base, search_clauses, framing


def write_json(name, content, compact=False):
    target = RESULTS / name
    body = json.dumps(content, indent=None if compact else 2,
                      separators=(",", ":") if compact else None) + "\n"
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=GENERATED, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(body)
            stream.flush()
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)


def solve(clauses, cap, name, proof=True):
    began, wall = process_time(), perf_counter()
    model = artifact = None
    with w252.Glucose42(bootstrap_with=clauses, with_proof=proof) as kernel:
        verdict = w252.query(kernel, began + cap)
        cpu = process_time() - began
        stats = kernel.accum_stats()
        if cpu <= cap:
            if verdict is True:
                model = kernel.get_model()
            elif verdict is False and proof:
                _, artifact = w252.save_proof(kernel, name)
    status = {True: "SAT", False: "UNSAT_CANDIDATE", None: "UNKNOWN"}[verdict]
    return {"status": status if cpu <= cap else "UNKNOWN", "native_status": status,
            "solve_cpu": cpu, "cap": cap, "solve_wall": perf_counter() - wall,
            "stats": stats, "proof": artifact}, model


def replay_proof(clauses, top, proof, allowance):
    path = ROOT / proof["path"]
    if pin(path) != proof:
        raise ValueError("sealed proof did not match its receipt")
    began = process_time()
    try:
        result = prior.check_rup(clauses, top, path, allowance)
    except ValueError as exc:
        # Some kernels omit the terminal line for contradictions found at root.
        from proof_audit import root_unit_conflict

        if root_unit_conflict(clauses):
            result = {"status": "UNSAT", "method": "independent base unit propagation"}
        else:
            result = {"status": "UNKNOWN", "error": str(exc)}
    result["cpu_seconds"] = process_time() - began
    return result


def require_branch(witness, branch, tapes):
    phase, cut = witness["phases"][W1], witness["cuts"][W1]
    length = len(dict(tapes[W1])[phase])
    if choice_branch(phase, cut, length) != branch:
        raise ValueError("witness selected a cut or phase outside its branch")


def full_reemit(tapes, physical, witness):
    """Re-emit count profiles from state edges, then check every physical label."""
    trace = band_replay(tapes, physical, witness, classes=3)
    chart = dict(witness["chart"])
    for row, triangles in zip(trace, physical, strict=True):
        phase = row["phase"]
        raw_start = 1 + prior.TRIM + phase
        actual = triangles[raw_start:raw_start + 3 * row["triplets"]]
        read_head = 0
        for states in row["missing_class_at_each_triplet_boundary"]:
            for before, after in itertools.pairwise(states):
                counts = [1 + (before == c) - (after == c) for c in PHASES]
                cells = actual[read_head:read_head + 3]
                if len(cells) != 3:
                    raise ValueError("full witness replay emitted too many triplets")
                labels_by_class = defaultdict(list)
                for cell in reversed(cells):
                    labels_by_class[chart[cell["value"]]].append(cell["value"])
                if counts != [len(labels_by_class[c]) for c in PHASES]:
                    raise ValueError("one-hot state edge did not emit the physical class counts")
                emitted = [labels_by_class[chart[cell["value"]]].pop() for cell in cells]
                if emitted != [cell["value"] for cell in cells]:
                    raise ValueError("labels did not re-emit in physical order")
                read_head += 3
        if read_head != len(actual):
            raise ValueError("full witness replay omitted complete triplets")
        row["physical_glyphs_reemitted"] = read_head
    return trace


def projection_branch(tapes, physical, formula, replay_base, clauses, branch):
    branch_rules = branch_clauses(formula.panels[W1], branch)
    physical_rules = independent_branch_clauses(replay_base.panels[W1], branch)
    if branch_rules != physical_rules:
        raise ValueError("physical branch clauses differ")
    search = [*clauses, *branch_rules]
    row, model = solve(search, SOLVE_CAP, branch.name)
    row.update(branch=branch.name, formula_sha256=formula_hash(search), variables=formula.size,
               clauses=len(search), restriction_clauses=len(branch_rules))
    if model is not None:
        witness = formula.witness(model)
        require_branch(witness, branch, tapes)
        row["witness"] = witness
        row["physical_replay"] = band_replay(tapes, physical, witness, classes=1)
    return row


def full_attempt(original, tapes, physical, branch, phases, mode, end, cap_ceiling, retry):
    selected, reconstructed = original, tapes
    if mode == "preferred":
        selected = [((p, dict(t)[p]),) for t, p in zip(original, phases, strict=True)]
        reconstructed = [((p, dict(t)[p]),) for t, p in zip(tapes, phases, strict=True)]
    formula = prior.assemble(selected, LABELS, classes=3, anchor=ANCHOR)
    check = prior.assemble(reconstructed, LABELS, classes=3, anchor=ANCHOR)
    clauses = [*formula.clauses, *branch_clauses(formula.panels[W1], branch)]
    rebuilt = [*check.clauses, *independent_branch_clauses(check.panels[W1], branch)]
    if clauses != rebuilt or formula.size != check.size:
        raise ValueError("full formula did not replay physically")
    cap = min(cap_ceiling, end - process_time() - 5)
    if cap <= 0:
        return None
    row, model = solve(clauses, cap, f"full_{branch.name}_{mode}", proof=False)
    row.update(branch=branch.name, phase_scope=mode, retry=retry, formula_sha256=formula_hash(clauses))
    if row["status"] == "UNSAT_CANDIDATE":
        row["status"] = "UNKNOWN"
    if model is not None:
        witness = formula.witness(model)
        require_branch(witness, branch, tapes)
        row["witness"] = witness
        row["physical_replay"] = full_reemit(tapes, physical, witness)
        if process_time() > end:
            row["status"] = "UNKNOWN"
    return row


def full_followups(original, tapes, physical, projected, allowance, receipt_name="full.json"):
    attempts = []
    end = process_time() + allowance
    scopes = [(branch, phases, mode) for branch, phases in projected for mode in ("preferred", "branch")]
    for retry in (False, True):
        for index, (branch, phases, mode) in enumerate(scopes):
            now = process_time()
            share = (end - now) / (len(scopes) - index) if retry else end - now
            if share <= 5:
                return attempts
            row = full_attempt(original, tapes, physical, branch, phases, mode, now + share,
                               cap_ceiling=share if retry else 60, retry=retry)
            if row is not None:
                attempts.append(row)
                write_json(receipt_name, attempts)
                if row["status"] == "SAT":
                    return attempts
    return attempts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("eye", "audit"))
    parser.add_argument("--resume", action="store_true", help="keep the consecutive branch checkpoints")
    args = parser.parse_args()
    prepare()
    if prior.read(RESULTS / "qualification.json")["status"] != "PASS":
        raise ValueError("qualification must pass before reading Eye inputs")
    eye_started = perf_counter()
    original, tapes, physical, base, replay, clauses, framing = load_inputs()
    write_json("framing.json", framing)
    if args.stage == "audit":
        audit_saved(tapes, physical, replay, clauses)
        return
    print("qualified Eye framing and branch partition", flush=True)
    rows = prior.read(RESULTS / "projection.json") if args.resume else []
    verify_checkpoints(rows, tapes, physical, replay, clauses)
    for branch in BRANCHES[len(rows):]:
        print("starting", branch.name, flush=True)
        row = projection_branch(tapes, physical, base, replay, clauses, branch)
        rows.append(row)
        write_json("projection.json", rows)
        print(branch.name, row["status"], round(row["solve_cpu"], 3), row["stats"], flush=True)
    remaining = REPLAY_CAP
    for branch, row in zip(BRANCHES, rows, strict=True):
        if row["status"] != "UNSAT_CANDIDATE":
            continue
        if remaining <= 0:
            row["status"] = "UNKNOWN"
            continue
        start = process_time()
        rebuilt = [*clauses, *independent_branch_clauses(replay.panels[W1], branch)]
        if formula_hash(rebuilt) != row["formula_sha256"]:
            raise ValueError("proof branch formula digest differs")
        checked = replay_proof(rebuilt, replay.size, row["proof"], remaining)
        row["rup"] = checked
        spent = process_time() - start
        row["status"] = "UNSAT" if checked["status"] == "UNSAT" and spent <= remaining else "UNKNOWN"
        remaining -= spent
        write_json("projection.json", rows)
        print(branch.name, "independent closure", row["status"], flush=True)
    projected = [(branch, row["witness"]["phases"]) for branch, row in zip(BRANCHES, rows, strict=True)
                 if row["status"] == "SAT"]
    full = full_followups(original, tapes, physical, projected, remaining)
    write_json("eye.json", {"projection": rows, "full": full, "wall_seconds": perf_counter() - eye_started})


def audit_saved(tapes, physical, replay, clauses):
    rows = prior.read(RESULTS / "projection.json")
    if len(rows) != len(BRANCHES):
        raise ValueError("a branch is missing from the completed projection menu")
    checked = verify_checkpoints(rows, tapes, physical, replay, clauses)
    write_json("audit.json", {"physical_projection_formula_hashes_rebuilt": checked})
    print("independent branch digest replay", len(checked), flush=True)


def verify_checkpoints(rows, tapes, physical, replay, clauses):
    if len(rows) > len(BRANCHES):
        raise ValueError("saved projection includes branches outside the original menu")
    checked = {}
    for branch, row in zip(BRANCHES[:len(rows)], rows, strict=True):
        rebuilt = [*clauses, *independent_branch_clauses(replay.panels[W1], branch)]
        digest = formula_hash(rebuilt)
        if (row["branch"] != branch.name or digest != row["formula_sha256"] or
                row["clauses"] != len(rebuilt) or row["variables"] != replay.size or
                row["cap"] != SOLVE_CAP):
            raise ValueError("saved projection branch does not match physical reconstruction")
        if "witness" in row:
            require_branch(row["witness"], branch, tapes)
            fresh_trace = band_replay(tapes, physical, row["witness"], classes=1)
            if json.loads(json.dumps(fresh_trace)) != row["physical_replay"]:
                raise ValueError("saved physical witness does not replay")
        checked[branch.name] = digest
    return checked


if __name__ == "__main__":
    main()
