"""Screen one edit and whole-crib swaps before access to the reserved rows."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
from time import perf_counter, process_time

from check import field_rows, transitions
from common import DISCLOSED, GENERATED, ORDER, RESULTS, canonical, digest, read_json, write_json
from complete import exact_decision, project_prefix, verify_key

from coverage import witness_degrees_raw
from screen import difference_audit
from repair import replace_letter


DOSES = (48, 96, 144)
CPU_LIMIT = 1200
LETTER_SHIFT = 17


def partial_key(rows):
    partial, report = difference_audit(rows, ORDER)
    return partial if not any(item["count"] for item in report.values()) else None


def compatible_by_projections(rows):
    triples = {
        ((b - s) % ORDER, (t - s) % ORDER, (t - b) % ORDER)
        for s, b, t in rows
    }
    return all(len({row[i] for row in triples}) == len(triples) for i in range(3))


def swap_labels(rows, left, right):
    changed = {left: right, right: left}
    return [(s, changed.get(b, b), t) for s, b, t in rows]


def record_exact(state, kind, candidate, trial, deadline):
    partial = partial_key(trial)
    assert partial is not None
    status, key, nodes = exact_decision(trial, partial, deadline)
    state["exact"][kind][status] += 1
    state["exact_nodes"].update(ascending=nodes[0], descending=nodes[1])
    example = {"candidate": candidate, "status": status, "key_hex": bytes(key).hex() if key else None}
    state["examples"].setdefault(f"{kind}/{status}", example)
    return status, example["key_hex"]


def edit_trials(rows, letters, state, full_dose, deadline, receipt):
    supports = Counter((b - s) % ORDER for s, b, _ in rows)
    increments = Counter((t - s) % ORDER for s, _, t in rows)
    reduced = Counter((t - b) % ORDER for _, b, t in rows)
    letter_counts = Counter(b for _, b, _ in rows)
    prior = Counter()
    for i, (s, true, t) in enumerate(rows):
        directions = witness_degrees_raw(rows, i)
        multiplicity = supports[(true - s) % ORDER]
        assert increments[(t - s) % ORDER] == multiplicity
        for wrong in letters:
            if wrong == true:
                continue
            conflicts = increments[(t - s) % ORDER] - 1 + supports[(wrong - s) % ORDER] + reduced[(t - wrong) % ORDER]
            assert conflicts == directions[(wrong - true) % ORDER - 1]
            areas = ["all", "repeated_d" if multiplicity > 1 else "singleton_d",
                     f"letter_frequency={letter_counts[true]}",
                     "at_least_three_prior" if prior[true] >= 3 else "fewer_than_three_prior"]
            for area in areas:
                stats = state["edits"].setdefault(area, Counter())
                stats.update(tested=1, rejected=bool(conflicts), unique_row=conflicts > 1)
            exact = None
            if not conflicts and full_dose:
                exact = record_exact(state, "edit", (i, wrong), replace_letter(rows, i, wrong), deadline)
            receipt.update(canonical(["edit", i, wrong, conflicts, exact]) + b"\n")
        prior[true] += 1


def swap_trials(rows, letters, state, full_dose, deadline, receipt):
    counts = Counter(b for _, b, _ in rows)
    for left, right in combinations(letters, 2):
        changed = swap_labels(rows, left, right)
        survives = partial_key(changed) is not None
        assert survives == compatible_by_projections(changed)
        support = counts[left] + counts[right]
        for area in ("all", f"changed_rows={support}"):
            state["swaps"].setdefault(area, Counter()).update(tested=1, rejected=not survives)
        exact = None
        if survives and full_dose:
            exact = record_exact(state, "swap", (left, right), changed, deadline)
        receipt.update(canonical(["swap", left, right, survives, exact]) + b"\n")


def screen_reference(rows, deadline):
    reports = {}
    applicable = partial_key(rows)
    assert applicable is not None and compatible_by_projections(rows)
    clean_status, clean_key, clean_nodes = exact_decision(rows, applicable, deadline)
    assert clean_status in ("SAT", "UNKNOWN")
    for dose in DOSES:
        prefix = rows[:dose]
        full_dose = dose == DISCLOSED
        letters = sorted({b for _, b, _ in prefix})
        shifted = [(s, (b + LETTER_SHIFT) % ORDER, t) for s, b, t in prefix]
        assert partial_key(shifted) is not None and compatible_by_projections(shifted)
        if clean_key is not None:
            shifted_key = [clean_key[(d - LETTER_SHIFT) % ORDER] for d in range(ORDER)]
            verify_key(shifted, shifted_key)

        state = {
            "edits": {}, "swaps": {}, "exact": {"edit": Counter(), "swap": Counter()},
            "exact_nodes": Counter(), "examples": {}, "alphabet": letters,
            "differences": len({(b - s) % ORDER for s, b, _ in prefix}),
            "shifted_key_verified": clean_key is not None,
        }
        receipt = sha256()
        edit_trials(prefix, letters, state, full_dose, deadline, receipt)
        swap_trials(prefix, letters, state, full_dose, deadline, receipt)
        state["trial_receipt_sha256"] = receipt.hexdigest()
        assert state["edits"]["all"]["tested"] == dose * (len(letters) - 1)
        assert state["swaps"]["all"]["tested"] == len(letters) * (len(letters) - 1) // 2
        if full_dose:
            for menu in ("edit", "swap"):
                stats = state[f"{menu}s"]["all"]
                assert sum(state["exact"][menu].values()) == stats["tested"] - stats["rejected"]
        reports[dose] = state

    return {
        "clean_status": clean_status,
        "clean_key_hex": bytes(clean_key).hex() if clean_key is not None else None,
        "clean_nodes": clean_nodes,
        "doses": reports,
        "projection": project_prefix(rows, deadline),
    }


def main():
    start = perf_counter()
    beginning_cpu = process_time()
    input_packet = read_json(GENERATED / "precision_packets.json")
    reports = {}
    for packet_id, packet in input_packet["packets"].items():
        rows = field_rows(transitions(packet["glyphs"], packet["labels"]), packet["chart"])
        assert len(rows) == DISCLOSED
        reports[packet_id] = screen_reference(rows, beginning_cpu + CPU_LIMIT)
        if len(reports) % 8 == 0:
            print(f"processed {len(reports)} of {len(input_packet['packets'])} packets", flush=True)
    sealed = {"input_sha256": digest(input_packet), "reports": reports}
    write_json(RESULTS / "precision_sealed.json", sealed)
    print(f"sealed precision canonical SHA-256 {digest(sealed)}")
    print(f"{perf_counter() - start:.3f}s wall, {process_time() - beginning_cpu:.3f}s CPU")


if __name__ == "__main__":
    main()
