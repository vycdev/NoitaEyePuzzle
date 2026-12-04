"""Check cut localization and solver sensitivity on fresh paired W274 plants."""

from collections import Counter
import itertools
from time import process_time

import qualify_split as qualification
import split_reset as split

prior, w252 = split.prior, split.w252
SEEDS = range(274500, 274596)
SEARCH_SEEDS = SEEDS[:12]
CAP = 12


def interval_options(events, classes):
    """Keep the cut boundaries that separate all incompatible carry links."""
    transitions = []
    for i, event in enumerate(events):
        if classes == 1:
            if event == 3:
                return ()
            if event != 1:
                transitions.append((i, event // 2, 1 - event // 2))
        else:
            if 3 in event:
                return ()
            if event != (1, 1, 1):
                transitions.append((i, event.index(2), event.index(0)))
    lower, upper = 1, len(events) - 1
    continuous = True
    for (left, _, outgoing), (right, incoming, _) in itertools.pairwise(transitions):
        if outgoing != incoming:
            continuous = False
            lower = max(lower, left + 1)
            upper = min(upper, right)
    cuts = tuple(range(lower, upper + 1))
    return (None, *cuts) if continuous else cuts


def direct_options(events, classes):
    """Try all entering states and inspect both sides of each interior cut."""
    def feasible(segment):
        if classes == 3:
            for entry in range(3):
                state = tuple(int(c == entry) for c in range(3))
                for profile in segment:
                    state = tuple(before + 1 - count for before, count in zip(state, profile, strict=True))
                    if min(state) < 0 or max(state) > 1:
                        break
                else:
                    return True
            return False
        for start in (0, 1):
            state = start
            for count in segment:
                state += 1 - count
                if state not in (0, 1):
                    break
            else:
                return True
        return False

    cuts = [None] if feasible(events) else []
    cuts.extend(i for i in range(1, len(events)) if feasible(events[:i]) and feasible(events[i:]))
    return tuple(cuts)


def exhaust():
    profiles = tuple(p for p in itertools.product(range(4), repeat=3) if sum(p) == 3)
    totals = Counter()
    for classes, events, maximum in ((1, tuple(range(4)), 6), (3, profiles, 5)):
        for length in range(maximum + 1):
            for word in itertools.product(events, repeat=length):
                if interval_options(word, classes) != direct_options(word, classes):
                    raise ValueError(f"interval options differ on {word}, class count {classes}")
                totals[f"words_{classes}"] += 1
                totals[f"cut_checks_{classes}"] += max(1, length)
    return totals


def summarize_phase(tape, chart, phase, classes):
    events = (tuple(sum(chart[g] == 0 for g in triple) for triple in tape) if classes == 1 else
              tuple(prior.class_events(tape, chart)))
    allowed = interval_options(events, classes)
    if allowed != direct_options(events, classes):
        raise ValueError("a planted W1 cut interval failed literal replay")
    if allowed != tuple(w252.literal_cut_options(tape, chart, classes)):
        raise ValueError("supplied W1 chart disagrees with W252's trace oracle")
    nonempty = [cut for cut in allowed if cut is not None]
    return {"phase": phase, "triplets": len(tape), "none": None in allowed,
            "interior_range": [nonempty[0], nonempty[-1]] if nonempty else None,
            "branches": sorted({split.choice_branch(phase, cut, len(tape)).kind for cut in allowed})}


def independent_tapes(bodies):
    return [tuple((phase, [body[i:i + 3] for i in range(prior.TRIM + phase, len(body) - 2, 3)])
                  for phase in options) for body, options in zip(bodies, split.CHOICES, strict=True)]


def run_search(seed, bodies, chart, phases, cuts, branch):
    tapes = prior.make_tapes(bodies, split.CHOICES)
    check = independent_tapes(bodies)
    if tapes != check:
        raise ValueError("synthetic physical tape construction mismatch")
    plain = prior.assemble(tapes, split.LABELS, anchor=split.ANCHOR)
    carry = w252.build(tapes, kind="carry")
    if plain.size != carry.top:
        raise ValueError("short-window screen changed the linked-carry variables")
    known = {"chart": list(chart.items()), "phases": phases, "cuts": cuts}
    split.require_branch(known, branch, check)
    prior.replay_witness(check, known, 1, split.LABELS)
    options = split.branch_clauses(plain.panels[split.W1], branch)
    with w252.Glucose42(bootstrap_with=[*carry.clauses, *options]) as kernel:
        if not kernel.solve(assumptions=plain.assumptions(chart, phases, cuts)):
            raise ValueError("short-window carry clauses rejected the independently replayed plant")
    unrestricted, restricted = ("unrestricted", carry.clauses), ("split", [*carry.clauses, *options])
    order = (unrestricted, restricted) if seed % 2 == 0 else (restricted, unrestricted)
    answers = {}
    for name, clauses in order:
        # A negative result would contradict the satisfying assignment checked above.
        row, model = split.solve(clauses, CAP, f"control_{seed}_{branch.name}_{name}")
        if row["native_status"] == "UNSAT_CANDIDATE":
            raise ValueError("a synthetic solver contradicted a qualified satisfying assignment")
        if model is not None:
            witness = plain.witness(model)
            prior.replay_witness(check, witness, 1, split.LABELS)
            fitted = dict(witness["chart"])
            for options, phase, cut in zip(check, witness["phases"], witness["cuts"], strict=True):
                counts = [sum(fitted[g] == 0 for g in triple) for triple in dict(options)[phase]]
                if cut not in direct_options(counts, 1):
                    raise ValueError("synthetic witness failed independent literal replay")
            if name == "split":
                split.require_branch(witness, branch, check)
            row.update(witness=witness, membership_agreement=sum(fitted[g] == c for g, c in chart.items()))
        answers[name] = row
    return answers


def main():
    split.prepare()
    started = process_time()
    tiny = exhaust()
    generator = prior.w049()
    rows, counts = [], Counter()
    for seed in SEEDS:
        chart, phases, planted, arms = qualification.fixture(seed, generator, (seed - SEEDS.start) % 12)
        projected = {g: 0 if c == 0 else -1 for g, c in chart.items()}
        generating_phase = phases[split.W1]
        for arm, cuts in (("zero", [None] * len(phases)), ("reset", planted)):
            bodies = arms[arm]
            check = independent_tapes(bodies)
            w1_size = len(dict(check[split.W1])[generating_phase])
            branch = split.choice_branch(generating_phase, cuts[split.W1], w1_size)
            row = {"seed": seed, "arm": arm, "planted_branch": branch.name,
                   "planted_w1_cut": cuts[split.W1], "layers": {}}
            for classes, known in ((1, projected), (3, chart)):
                witness = {"chart": list(known.items()), "phases": phases, "cuts": cuts}
                prior.replay_witness(check, witness, classes, split.LABELS)
                by_phase = [summarize_phase(tape, known, phase, classes)
                            for phase, tape in check[split.W1]]
                same = set(by_phase[generating_phase]["branches"])
                if branch.kind not in same or (classes == 3 and arm == "reset" and "none" in same):
                    raise ValueError("the paired W1 plant failed its declared generating conditions")
                prefix = f"{arm}_{classes}"
                counts[f"{prefix}_same_pattern_{'+'.join(sorted(same))}"] += 1
                counts[f"{prefix}_alternative_phase"] += any(
                    phase["branches"] for phase in by_phase if phase["phase"] != generating_phase)
                row["layers"][classes] = by_phase
            if any(set(full["branches"]) - set(binary["branches"])
                   for full, binary in zip(row["layers"][3], row["layers"][1], strict=True)):
                raise ValueError("a full chart was admitted outside its projection branches")
            rows.append(row)
    split.write_json("cut_localization.json", {"tiny": tiny, "counts": counts, "rows": rows,
                      "cpu_seconds": process_time() - started}, compact=True)
    print("cut intervals checked", tiny, counts, flush=True)

    searches, transitions = [], Counter()
    search_started = process_time()
    for seed in SEARCH_SEEDS:
        chart, phases, planted, arms = qualification.fixture(seed, generator, seed - SEEDS.start)
        projected = {g: 0 if c == 0 else -1 for g, c in chart.items()}
        for arm, cuts in (("zero", [None] * len(phases)), ("reset", planted)):
            bodies = arms[arm]
            w1 = split.W1
            branch = split.choice_branch(phases[w1], cuts[w1], (len(bodies[w1]) - prior.TRIM - phases[w1]) // 3)
            answers = run_search(seed, bodies, projected, phases, cuts, branch)
            transitions[f"{arm}_{answers['unrestricted']['status']}_to_{answers['split']['status']}"] += 1
            searches.append({"seed": seed, "arm": arm, "branch": branch.name, "answers": answers})
            split.write_json("cut_sensitivity.json", {"seeds": list(SEARCH_SEEDS), "rows": searches,
                             "transitions": transitions, "cpu_seconds": process_time() - search_started})
            print(seed, arm, branch.name, {name: row["status"] for name, row in answers.items()}, flush=True)


if __name__ == "__main__":
    main()
