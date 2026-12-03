"""Offer identical length-matched complete source menus to both trained chart models."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product

import prepare
import run

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS
ARMS = ("units", "omissions")
FIRST = 1000
MODEL_CPU = 13.2


def signature(blocks):
    sizes = Counter(map(len, blocks))
    return tuple(sizes[length] for length in (1, 2, 3))


def decoys(target, others, occupied):
    plain = "".join(target.units)
    source_counts = Counter(plain)
    choices = []
    for candidate in others:
        if prepare.overlapping(candidate.start, candidate.stop, occupied[candidate.rune]):
            continue
        source = "".join(candidate.units)
        if source == plain:
            continue
        delta = sum(abs(source_counts[letter] - count) for letter, count in Counter(source).items())
        delta += sum(count for letter, count in source_counts.items() if letter not in source)
        choices.append((candidate.rune != target.rune, delta, candidate.rune, candidate.start, source))
    used = {}
    for near, delta, rune, start, source in sorted(choices):
        used.setdefault(source, dict(different_rune=near, distance=delta, rune=rune, start=start))
        if len(used) == 8:
            break
    if len(used) < 8:
        return [], None
    wrong = list(used)
    menu = sorted(wrong + [plain])
    truth = menu.index(plain)
    replacement = menu.index(wrong[-1])
    return menu, dict(truth=truth, replacement=replacement, wrong=used)


def generate(edition):
    book = run.public_book(edition)
    verse = prepare.verse(edition, (prepare.ROOT / prepare.CORPUS[edition]).read_text(encoding="utf-8-sig"))
    assert prepare.inventory(edition, verse) == book["units"]
    source, candidates = prepare.late_book(verse, book["units"])
    by_histogram = defaultdict(list)
    for candidate in candidates:
        by_histogram[signature(candidate.units)].append(candidate)
    taken = {rune: [] for rune in source}
    for cohort in ("primary", "open"):
        old = prepare.read(GENERATED / f"{cohort}_{edition}_answer.json")
        for packet in old["packets"]:
            if packet["arm"] == "units":
                for row in packet["windows"]:
                    rune, start, stop, _, _ = row["location"]
                    taken[rune].append((start, stop))
    public = []
    private = []
    for case in range(FIRST, FIRST + prepare.CASES):
        cribs = prepare.choose_cribs(candidates, taken, prepare.rng(edition, case, "source"))
        arms, keys = prepare.generate_case(edition, case, book["units"], cribs, source)
        occupied = {rune: [] for rune in source}
        for crib in cribs:
            occupied[crib.rune].append((crib.start, crib.stop))
        menus, truths = zip(*(decoys(crib, by_histogram[signature(crib.units)], occupied)
                              for crib in cribs[-2:]))
        for arm in ARMS:
            rows = arms[arm]
            visible = [dict(glyphs=row["glyphs"], length=sum(map(len, row["blocks"])),
                            source="".join(row["blocks"]) if i < 6 else None)
                       for i, row in enumerate(rows)]
            public.append(dict(case=case, arm=arm, windows=visible, menus=menus))
            private.append(dict(case=case, arm=arm, windows=rows, key=keys[arm], masks=truths))
    shared = dict(edition=edition, units=book["units"], capacity=book["capacity"])
    prepare.write(GENERATED / f"menu_{edition}_input.json", dict(shared, packets=public))
    prepare.write(GENERATED / f"menu_{edition}_answer.json", dict(shared, packets=private))


def local_fit(model, units, window, forced, candidate):
    """Two independent checks of the relaxation to fixed bindings only."""
    glyphs = window["glyphs"]
    assert len(candidate) == window["length"]
    known = [forced.get(g) for g in glyphs]
    unit_set = frozenset(units)
    size = len(candidate)
    reached = {0}
    for binding in known:
        next_offsets = set()
        for start in reached:
            for stop in range(start + 1, min(start + 3, size) + 1):
                block = candidate[start:stop]
                fits = (binding is None or binding in block) if model == "omission" else (
                    block in unit_set if binding is None else binding == block
                )
                if fits:
                    next_offsets.add(stop)
        reached = next_offsets

    @lru_cache(maxsize=None)
    def backward(i, stop):
        if i == 0:
            return stop == 0
        value = known[i - 1]
        for width in (3, 2, 1):
            start = stop - width
            if start < 0:
                continue
            fragment = candidate[start:stop]
            if model == "omission":
                legal = value is None or any(ch == value for ch in fragment)
            else:
                legal = fragment in unit_set and (value is None or fragment == value)
            if legal and backward(i - 1, start):
                return True
        return False

    found = size in reached
    assert found == backward(len(glyphs), size)
    return found


def fit_model(model, book, packet):
    started = run.cpu()
    if any(not choices for choices in packet["menus"]):
        return dict(status="UNAVAILABLE", grid=[], cpu=run.cpu() - started)
    units, capacity = book["units"], book["capacity"]
    training = packet["windows"][:6]
    held = packet["windows"][6:]
    guess = run.invoke("primary", "project", model, units, capacity, training, 2.)
    checked = run.audit(guess, units, capacity, training, model, 1.)
    inferred = run.certified(guess, checked, units)

    def remaining():
        return MODEL_CPU - (run.cpu() - started) - 0.1

    menus = packet["menus"]
    local = [[local_fit(model, units, window, inferred["forced"], proposal) for proposal in choices]
             for window, choices in zip(held, menus)]
    grid = []
    fits = {}
    solver_calls = Counter()
    for i, j in product(range(len(menus[0])), range(len(menus[1]))):
        label = f"{i},{j}"
        if inferred["status"] == "UNSAT" or not local[0][i] or not local[1][j]:
            grid.append("N")
            continue
        windows = training + [dict(glyphs=held[0]["glyphs"], source=menus[0][i]),
                              dict(glyphs=held[1]["glyphs"], source=menus[1][j])]
        seconds = min(0.65, remaining() / 2)
        fit = run.invoke("primary", "feasible", model, units, capacity, windows, seconds)
        if fit["charged"]:
            solver_calls["primary"] += 1
        result = fit["results"][0]
        if result["status"] == "SAT":
            run.key_witness(model, units, capacity, windows, result["key"])
            fits[label] = result["key"]
            grid.append("S")
        elif result["status"] == "UNSAT":
            audit = run.audit(fit, units, capacity, windows, model, min(0.65, remaining()))
            if audit["charged"]:
                solver_calls["audit"] += 1
            state = run.certified(fit, audit, units)["status"]
            grid.append("N" if state == "UNSAT" else "?")
        else:
            grid.append("?")
    charged = run.cpu() - started
    assert charged <= MODEL_CPU, (packet["case"], packet["arm"], model, charged)
    return dict(status=inferred["status"], grid="".join(grid), fit_keys=fits,
                removed=[len(support) - sum(support) for support in local], solver_calls=solver_calls,
                cpu=charged, training_forced=len(inferred["forced"]), training_bound=inferred["bound"],
                training_aliases=inferred["aliases"])


def train(edition):
    path = GENERATED / f"menu_{edition}_input.json"
    book = prepare.read(path)
    records = []
    for packet in book["packets"]:
        models = {model: fit_model(model, book, packet) for model in run.MODELS}
        records.append(dict(case=packet["case"], arm=packet["arm"], models=models))
        print(edition, packet["case"], packet["arm"],
              {model: (info["grid"].count("S"), info["grid"].count("?"), round(info["cpu"], 3))
               if info["grid"] else None for model, info in models.items()}, flush=True)
    prepare.write(GENERATED / f"menu_{edition}_sealed.json",
                  dict(time=prepare.utc(), input_sha=prepare.sha(path.read_bytes()), records=records))


def seal():
    artifacts = [GENERATED / f"menu_{edition}_sealed.json" for edition in prepare.ALPHABET]
    files = {path.name: prepare.sha(path.read_bytes()) for path in artifacts}
    prepare.write(RESULTS / "menu_seal.json", dict(time=prepare.utc(), sha256=files))


def adjudicate(model, trained, book, packet, answer, null):
    grid = trained["grid"]
    if not grid:
        return dict(status="UNAVAILABLE")
    menus = packet["menus"]
    masks = answer["masks"]
    possible = []
    unknown = 0
    exclude = "truth" if null else "replacement"
    for i in range(len(menus[0])):
        for j in range(len(menus[1])):
            if i == masks[0][exclude] or j == masks[1][exclude]:
                continue
            status = grid[i * len(menus[1]) + j]
            if status == "S":
                possible.append((i, j))
            elif status == "?":
                unknown += 1
    row = dict(status="ABSTAIN", witness_pairs=len(possible), unknown_pairs=unknown)
    if unknown and len(possible) <= 1:
        row["status"] = "UNKNOWN"
    if len(possible) == 1 and not unknown:
        i, j = possible[0]
        texts = (menus[0][i], menus[1][j])
        windows = packet["windows"][:6] + [dict(glyphs=old["glyphs"], source=text)
                                          for old, text in zip(packet["windows"][6:], texts)]
        run.key_witness(model, book["units"], book["capacity"], windows, trained["fit_keys"][f"{i},{j}"])
        row.update(status="CALL", selected=texts, correct=(i, j) == tuple(s["truth"] for s in masks))
    return row


def reveal(edition):
    path = GENERATED / f"menu_{edition}_sealed.json"
    assert prepare.sha(path.read_bytes()) == prepare.read(RESULTS / "menu_seal.json")["sha256"][path.name]
    sealed = prepare.read(path)
    public = GENERATED / f"menu_{edition}_input.json"
    assert prepare.sha(public.read_bytes()) == sealed["input_sha"]
    book = prepare.read(public)
    secret = prepare.read(GENERATED / f"menu_{edition}_answer.json")
    results = []
    for packet, answer, entry in zip(book["packets"], secret["packets"], sealed["records"]):
        began = run.cpu()
        assert (packet["case"], packet["arm"]) == (answer["case"], answer["arm"]) == (entry["case"], entry["arm"])
        run.verify_provenance(book, packet, answer)
        masks = answer["masks"]
        for choices, mask, truth in zip(packet["menus"], masks, answer["windows"][6:]):
            if mask:
                assert len(choices) == len(set(choices)) == 9
                assert len(set(map(len, choices))) == 1
                assert choices[mask["truth"]] == "".join(truth["blocks"])
        scores = {}
        for model, trained in entry["models"].items():
            scores[model] = dict(positive=adjudicate(model, trained, book, packet, answer, null=False),
                                 wrong_only=adjudicate(model, trained, book, packet, answer, null=True),
                                 training_fit=trained["status"], cpu=trained["cpu"],
                                 solver_calls=trained.get("solver_calls", {}),
                                 prefilter_removed=trained.get("removed", ()),
                                 unknown_pairs=trained["grid"].count("?"))
        charged = sum(trained["cpu"] for trained in entry["models"].values()) + run.cpu() - began
        assert charged < 30
        results.append(dict(case=packet["case"], arm=packet["arm"], scores=scores,
                            cpu=charged, membership=masks))
    assert len(results) == 2 * prepare.CASES
    prepare.write(RESULTS / f"menu_{edition}.json", dict(time=prepare.utc(), records=results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "train", "seal", "reveal"))
    parser.add_argument("edition", choices=prepare.ALPHABET, nargs="?")
    args = parser.parse_args()
    if args.stage == "seal":
        seal()
    else:
        {"generate": generate, "train": train, "reveal": reveal}[args.stage](args.edition)


if __name__ == "__main__":
    main()
