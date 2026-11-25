"""Rank L1249 move menus by short exact checks against practice packets."""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
from time import process_time

from ft1578_runtime import read, write


def row_edits(row):
    return tuple((site, old) for site, old in enumerate(row) if site != old)


def trace_counts(crib, ciphertext, sites, reset, edits):
    """Propagate singleton glyph positions under one provisional companion key."""
    n = len(reset)
    read_at = {site: letter for letter, site in enumerate(sites)}
    locations = [0] * n
    for site, glyph in enumerate(reset):
        locations[glyph] = site
    supplied = hidden = 0
    for text, cipher in zip(crib, ciphertext, strict=True):
        deck, at, offset = reset.copy(), locations.copy(), 0
        for i, (letter, glyph) in enumerate(zip(text, cipher, strict=True)):
            emitted = read_at.get((at[glyph] - offset) % n)
            if emitted is None or letter is not None and emitted != letter:
                break
            if letter is None:
                hidden += 1
            elif i and text[i - 1] is not None:
                supplied += 1
            offset = (offset + 1) % n
            changes = [(offset + dst, deck[(offset + src) % n]) for dst, src in edits[emitted]]
            for dst, moved in changes:
                dst %= n
                at[moved], deck[dst] = dst, moved
    return supplied, hidden


def preferred_reset(masks, preference):
    """Find a deterministic reset bijection satisfying unary root domains."""
    n = len(preference)
    if all(mask & (1 << glyph) for mask, glyph in zip(masks, preference, strict=True)):
        return preference
    slot_of = [-1] * n

    def augment(site, visited):
        preferred = preference[site]
        options = masks[site]
        if options & (1 << preferred):
            options ^= 1 << preferred
            order = (preferred, *(g for g in range(n) if options & (1 << g)))
        else:
            order = (g for g in range(n) if options & (1 << g))
        for glyph in order:
            if glyph in visited:
                continue
            visited.add(glyph)
            if slot_of[glyph] == -1 or augment(slot_of[glyph], visited):
                slot_of[glyph] = site
                return True
        return False

    for site in sorted(range(n), key=lambda x: (masks[x].bit_count(), x)):
        if not augment(site, set()):
            return preference
    reset = [0] * n
    for glyph, site in enumerate(slot_of):
        reset[site] = glyph
    return reset


def supported(row, masks, n):
    return all(mask & (1 << ((old + 1) % n)) for mask, old in zip(masks, row, strict=True))


def order_menu(menu, scores):
    order = sorted(range(len(menu)), key=scores.__getitem__, reverse=True)
    assert sorted(order) == list(range(len(menu)))
    return [menu[i] for i in order], order


def rank_menus(case, root, guess, free, mode="anchored"):
    from rr1702_solver import restrict_root
    from sd1786_symbolic import install_sound

    n, a = case.n, case.a
    original = guess["rankings"]
    root_masks = root["root_domains"]
    reset = preferred_reset(root_masks[a*n:(a+1)*n], guess["q"])
    baseline = [row_edits(row) for row in guess["T"]]
    pulled = [[(old + 1) % n for old in row] for row in guess["T"]]
    ranked, evidence = [], []
    with install_sound(case):
        for x, menu in enumerate(original):
            if len(menu) < 2 or x in free or x in case.moves:
                ranked.append(menu)
                evidence.append(None)
                continue
            context, _ = restrict_root(case, root, pulled, free | {x})
            base = root_masks[x*n:(x+1)*n]
            masks = context["root_domains"][x*n:(x+1)*n] if context else None
            edits = baseline.copy()
            scores = []
            for row in menu:
                edits[x] = row_edits(row)
                supplied, hidden = trace_counts(case.crib, case.ciphertext, case.readers, reset, edits)
                arc = int(supported(row, base, n))
                anchored = int(masks is not None and supported(row, masks, n))
                scores.append((arc, anchored, supplied, hidden) if mode == "anchored"
                              else (arc, supplied, hidden, anchored))
            menu, order = order_menu(menu, scores)
            ranked.append(menu)
            evidence.append(dict(old_ranks=[i + 1 for i in order], scores=[scores[i] for i in order]))
    reordered = guess | dict(q=reset, rankings=ranked)
    return reordered, evidence


def report_ranks(evidence):
    """Record all ordinal positions and scores, with original menu membership."""
    return dict(evidence=evidence, moved_letters=[x for x, data in enumerate(evidence)
                if data is not None and data["old_ranks"][0] != 1])


def read_case(packet, root_path, proposal, selection, rank_output, output, cap, awake_end, mode, physical):
    from cl1466_engine import load_case
    from sd1786_rule import certify
    from sd1786_symbolic import install_sound
    from sd1786_walk import try_walk
    from sy1785_worker import solve_arm

    begun = process_time()
    stop = begun + cap
    root, guess = read(root_path), read(proposal)
    case = load_case(packet)
    free = frozenset(read(selection)["order"][:2])
    attempts = []
    if root["status"] == "UNSAT":
        write(output, dict(status="RESTRICTED_UNSAT", attempts=[], free=sorted(free)))
        return
    ranked, evidence = rank_menus(case, root, guess, free, mode)
    write(rank_output, report_ranks(evidence))
    attempts.append(dict(arm="rerank", cpu_seconds=process_time() - begun))
    menus = ranked["rankings"]

    def save(key, status):
        row = dict(status=status, attempts=attempts, free=sorted(free))
        if key:
            assert all(x in free or move in menus[x] for x, move in enumerate(key["T"]))
            row.update(key=key, replay=certify(read(packet), key, "sound"))
        write(output, row)

    changes = report_ranks(evidence)["moved_letters"]
    candidate = max(changes, key=lambda x: evidence[x]["scores"][0], default=None)
    rows = guess["T"].copy()
    if candidate is not None:
        rows[candidate] = menus[candidate][0]
    with install_sound(case):
        if physical == "all-top":
            rows = [menu[0] if x not in free else rows[x] for x, menu in enumerate(menus)]
        allowance = min(cap * .89, stop - process_time() - 24)
        if allowance > .2:
            before = process_time()
            key, state, stats = try_walk(case, root, ranked | {"T": rows}, free, "sound", allowance)
            attempts.append(dict(arm="evidence_physical", status=state, changed=candidate,
                                 original_rank=evidence[candidate]["old_ranks"][0] if candidate is not None else 1,
                                 cpu_seconds=process_time() - before, **stats))
            if key:
                save(key, state)
                return
            save(None, "SEARCHING")
        before = process_time()
        stat = {}

        def progress(row):
            stat.update(row)
            write(output, dict(status="SEARCHING", free=sorted(free),
                               attempts=[*attempts, stat | {"arm": "all_reordered_menus"}]))

        key, state = solve_arm(case, root, ranked | {"T": [menu[0] for menu in menus]},
                               menus, free, False, stop, awake_end, progress)
        attempts.append(stat | dict(arm="all_reordered_menus", status=state,
                                    cpu_seconds=process_time() - before))
    save(key, "RESTRICTED_UNSAT" if state in {"UNSAT", "MENU_ARC_CONFLICT"} else state)


def brute_trace(crib, cipher, sites, reset, rows):
    """Enumerate all short plaintext prefixes and compare their exact emissions."""
    matches = 0
    n = len(reset)
    for size in range(1, len(crib) + 1):
        count = 0
        for letters in product(range(len(sites)), repeat=size):
            if any(x is not None and x != y for x, y in zip(crib[:size], letters, strict=True)):
                continue
            deck = reset[:]
            for letter, glyph in zip(letters, cipher[:size], strict=True):
                if deck[sites[letter]] != glyph:
                    break
                deck = [deck[(source + 1) % n] for source in rows[letter]]
            else:
                count += 1
        assert count <= 1
        if not count:
            break
        matches = size
    prefix = crib[:matches]
    return sum(x is not None and y is not None for x, y in zip(prefix, prefix[1:])), prefix.count(None)


def tiny_checks():
    from random import Random
    from sd1786_rule import legal, observations

    rng = Random(17920200)
    layouts, count, supported_hidden = 0, 0, 0
    for n in (4, 5, 6):
        for trial in range(6):
            sites = sorted(rng.sample(range(n), 3))
            reset = rng.sample(range(n), n)
            identity = list(range(n))
            letters = [1, rng.randrange(3), rng.randrange(3), rng.randrange(3)]
            crib = [letters[0], None, *letters[2:]]
            base_choices = [list(row) for row in permutations(range(n))
                            if legal(list(row), 1, sites, n, observations([], [], 3))]
            planted = [identity, rng.choice(base_choices), identity]
            cipher, deck = [], reset[:]
            for x in letters:
                cipher.append(deck[sites[x]])
                deck = [deck[(i + 1) % n] for i in planted[x]]
            if trial % 2:
                cipher[2] = (cipher[2] + 1) % n
            pairs = observations([crib], [cipher], 3)
            choices = [list(row) for row in permutations(range(n)) if legal(list(row), 1, sites, n, pairs)]
            observed = []
            for row in choices:
                rows = [identity, row, identity]
                stats = trace_counts([crib], [cipher], sites, reset, [row_edits(x) for x in rows])
                assert stats == brute_trace(crib, cipher, sites, reset, rows)
                observed.append(stats)
                supported_hidden += stats[1]
            ranked, _ = order_menu(choices, observed)
            assert Counter(map(tuple, choices)) == Counter(map(tuple, ranked))
            count += len(choices)
            layouts += 1
    assert supported_hidden
    return dict(layouts=layouts, legal_rows=count, supported_hidden=supported_hidden)


def audit(work, output):
    import numpy as np
    from cl1466_engine import load_case
    from sd1786_checks import trial
    from sd1786_rule import ASSETS, ranks, root_export

    controls = []
    for index in range(40):
        seed = 17860000 + index
        packet, key = trial(seed, index >= 30)
        weights = np.full((packet["a"], packet["n"], packet["n"]), .1)
        for x, row in enumerate(key["T"]):
            weights[x, np.arange(packet["n"]), row] = .9
        menus, _, _ = ranks(ASSETS / "sound-rank.dylib", packet, weights, "sound", limit=128)
        assert [menu[0] for menu in menus] == key["T"]
        packet_path, root_path = work / "control.packet.json", work / "control.root.json"
        write(packet_path, packet)
        root_export(packet_path, root_path)
        case = load_case(packet_path)
        guess = dict(q=key["q"], T=key["T"], rankings=menus)
        ranked, evidence = rank_menus(case, read(root_path), guess, frozenset())
        for x, (old, new) in enumerate(zip(menus, ranked["rankings"], strict=True)):
            assert Counter(map(tuple, old)) == Counter(map(tuple, new)) and key["T"][x] in new
        controls.append(dict(seed=seed, shifted=index >= 30, rows_retained=len(menus),
                             candidates=sum(map(len, menus)), changed=report_ranks(evidence)["moved_letters"]))
        write(output, dict(status="RUNNING", controls=controls))
    tiny = tiny_checks()
    write(output, dict(status="PASS", controls=controls, tiny=tiny,
                       retained=sum(row["rows_retained"] for row in controls)))


def dispatch(action, *args):
    from sd1786_worker import guarded

    if action == "audit-evidence":
        return audit(*map(Path, args))
    if action == "evidence-read":
        *paths, cap, deadline, mode, physical = args
        paths = list(map(Path, paths))
        guarded(paths)
        return read_case(*paths, float(cap), float(deadline), mode, physical)
    if action == "evidence":
        from cl1466_engine import load_case

        packet, root, proposal, selection, output = map(Path, args[:5])
        guarded([packet, root, proposal, selection, output])
        _, evidence = rank_menus(load_case(packet), read(root), read(proposal),
                                 frozenset(read(selection)["order"][:2]), args[5])
        return write(output, report_ranks(evidence))
    raise ValueError(action)
