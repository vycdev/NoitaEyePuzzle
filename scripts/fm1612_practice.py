"""Generate and grade open synthetic FORKMASK83 practice packets."""
from collections import Counter
from itertools import permutations, product
import random
import time

from fm1612_filter import (
    audit, first_violation, first_violation_literal, layout, partition,
    scope_after_forks, touch_index,
)
from tr1611_clauses import edge_ids, export, scan
from tr1611_packets import (
    CUTOFF, LANGUAGES, N, READERS, check_geometry, encrypt, moves,
    physical_and_decode, recipe, shuffle,
)


def replay_support(cipher, text, reset, pulls, readers, tree):
    """Replay literal decks, independently of the pinned inverse-site replay."""
    touches = {}
    for row, symbols, path in zip(text, cipher, tree.paths, strict=True):
        deck = list(reset)
        for a, glyph, edge in zip(row, symbols, path, strict=True):
            assert deck[readers[a]] == glyph
            moved_deck = [deck[src] for src in pulls[a]]
            pure = deck[1:] + deck[:1]
            moved = frozenset(g for g, g_pure in zip(moved_deck, pure, strict=True) if g != g_pure)
            assert touches.setdefault(edge, moved) == moved
            deck = moved_deck
    return touches


def check_true(cipher, text, reset, pulls, readers, result, filters, support):
    checked, inverse_support = physical_and_decode(cipher, text, reset, pulls, readers, result)
    assert support == inverse_support
    n = len(reset)
    full = touch_index(support, n)
    for clauses in (filters.within, filters.fork):
        assert first_violation(clauses, full) is None, "True key rejected"
        assert first_violation_literal(clauses, support) is None
    return checked


def check_toys(check_clock):
    stats = Counter()
    n, readers = 3, (0, 1)
    perms = list(permutations(range(n)))
    for moves_rows in product(perms, repeat=2):
        check_clock()
        for reset in perms:
            stats["complete_keys"] += 1
            for word in product(range(2), repeat=5):
                for text in ([word], [word, (word[0], 1-word[1], *word[2:])]):
                    cipher = encrypt(text, list(reset), moves_rows, readers)
                    tree = layout(cipher)
                    result = scan(cipher, n, readers, 5)
                    filters = partition(result)
                    audit(cipher, n, readers, 5, result, tree, filters)
                    support = replay_support(cipher, text, reset, moves_rows, readers, tree)
                    stats["key_clause_checks"] += check_true(
                        cipher, text, list(reset), moves_rows, readers, result, filters, support)
                    stats["one_body_packets" if len(text) == 1 else "two_body_packets"] += 1
                    stats["fork_clauses"] += len(filters.fork)
                    stats["fork_subsumed"] += len(filters.subsumed)
                    stats["comparable_cross_body"] += len(filters.comparable_cross_body)
    return dict(exhaustive=stats, witness=fork_toy(check_clock))


def fork_toy(check_clock):
    n, readers = 6, (0, 3)
    reset = list(range(n))
    pure = tuple((j + 1) % n for j in range(n))
    words = list(product(range(2), repeat=5))
    for second in permutations(range(n)):
        check_clock()
        if any(second[r] == readers[1] for r in readers):
            continue
        pulls = (pure, second)
        for word, other in zip(words[:16], words[16:], strict=True):
            # Force a genuine shared first edge and a branch at depth one.
            text = [word, (word[0], 1-word[1], *other[2:][::-1])]
            cipher = encrypt(text, reset, pulls, readers)
            assert all(a != b for row in cipher for a, b in zip(row, row[1:]))
            result = scan(cipher, n, readers, 8)
            filters = partition(result)
            if not filters.fork:
                continue
            tree = layout(cipher)
            audit(cipher, n, readers, 8, result, tree, filters)
            support = replay_support(cipher, text, reset, pulls, readers, tree)
            check_true(cipher, text, reset, pulls, readers, result, filters, support)
            for clause in filters.fork:
                glyph, _, path, _ = clause
                if not (path.bit_count() < sum(result["depths"][v] for v in clause[1])):
                    continue
                wrong = {}
                for edge in edge_ids(path):
                    original = support[edge]
                    if glyph in original:
                        replacement = min(set(range(n)) - original)
                        wrong[edge] = (original - {glyph}) | {replacement}
                    else:
                        wrong[edge] = original
                assert all(len(glyphs) == len(support[e]) for e, glyphs in wrong.items())
                index = touch_index(wrong, n)
                if first_violation(filters.within, index) is not None:
                    continue
                failed = first_violation(filters.fork, index)
                assert failed is not None
                assert first_violation_literal(filters.fork, wrong) == failed
                for missing in edge_ids(failed[2]):
                    partial = {e: x for e, x in wrong.items() if e != missing}
                    if first_violation(filters.fork, touch_index(partial, n)) is not None:
                        continue
                    assert first_violation_literal(filters.fork, partial) is None
                    assert first_violation_literal(filters.within, partial) is None
                    return dict(n=n, readers=readers, reset=reset, pulls=pulls, ciphertext=cipher,
                                synthetic_letters=text, true_mask=mask_record(support),
                                wrong_mask=mask_record(wrong), failed_fork=export(result, failed),
                                unspecified_edge=missing, true_A_B_survive=True,
                                wrong_A_survives_B_rejects=True, unspecified_A_B_survive=True)
    raise AssertionError("No legal positive and unspecified-edge fork toy")


def mask_record(mask):
    return [[e, sorted(glyphs)] for e, glyphs in sorted(mask.items())]


def wrong_masks(true, seed, n, samples, attempts_cap, edit_edges, edits_per_edge):
    rng = random.Random(seed)
    active = [e for e, g in true.items() if len(g) >= edits_per_edge and n-len(g) >= edits_per_edge]
    seen, masks = set(), []
    if not active:
        return masks, 0
    baseline = tuple(true.values())
    for attempt in range(1, attempts_cap + 1):
        proposal = true.copy()
        for e in rng.sample(active, min(edit_edges, len(active))):
            old = true[e]
            removed = rng.sample(sorted(old), edits_per_edge)
            added = rng.sample(sorted(set(range(n)) - old), edits_per_edge)
            proposal[e] = (old - set(removed)) | set(added)
        identity = tuple(proposal.values())
        if identity == baseline or identity in seen:
            continue
        assert all(len(proposal[e]) == len(true[e]) for e in true)
        seen.add(identity)
        masks.append(proposal)
        if len(masks) == samples:
            break
    return masks, attempt


def encode_arm(text, reset, seed, arm):
    pulls, attempts = moves(arm, seed)
    cipher = encrypt(text, reset, pulls, READERS)
    check_geometry(cipher)
    return cipher, pulls, attempts


def material(corpus, language, index, first_seed):
    seed = first_seed + 1000 * LANGUAGES.index(language) + index
    book, source = corpus[language][index % 2]
    text, _ = recipe()["source"](source, seed, "T")
    reset = list(range(N))
    random.Random(seed + 10000).shuffle(reset)
    return dict(language=language, index=index, seed=seed, book=book), text, reset


def analyze(cipher, tree):
    start = time.process_time_ns()
    result = scan(cipher, N, READERS, CUTOFF)
    assert not result["triples"], "Pinned floor triple result contradicted"
    filters = partition(result)
    cpu_scan = time.process_time_ns() - start
    audit(cipher, N, READERS, CUTOFF, result, tree, filters)
    cpu_audit = time.process_time_ns() - start - cpu_scan
    return result, filters, dict(
        nodes=len(result["parents"]), within=len(filters.within), fork=len(filters.fork),
        fork_subsumed=len(filters.subsumed), comparable_cross_body=len(filters.comparable_cross_body),
        raw_pairs=filters.raw, distinct_strict_fork_glyphs=filters.glyph_count,
        scan_partition_cpu_ns=cpu_scan, tuple_audit_cpu_ns=cpu_audit,
    )


def mask_case(text, reset, seed, controls, digest, save_fixture=None):
    w4, pulls, draws = encode_arm(text, reset, seed, "W4")
    tree = layout(w4)
    scope = scope_after_forks(tree, controls["fork_edges"])
    support = replay_support(w4, text, reset, pulls, READERS, tree)
    true = {e: support[e] for e in scope}
    masks, tries = wrong_masks(true, seed + controls["seed_offset"], N, controls["max_wrong_masks"],
                               controls["proposal_attempts"], controls["edit_edges"],
                               controls["edits_per_edge"])
    result, filters, counts = analyze(w4, tree)
    checked = check_true(w4, text, reset, pulls, READERS, result, filters, support)
    true_index = touch_index(true, N)
    assert first_violation(filters.within, true_index) is None
    assert first_violation(filters.fork, true_index) is None

    base_ns, extra_ns, index_ns, a_survivors = 0, 0, 0, 0
    witnesses, rejected, example = [], [], None
    for number, mask in enumerate(masks):
        start = time.process_time_ns()
        index = touch_index(mask, N)
        after_index = time.process_time_ns()
        hit_a = first_violation(filters.within, index)
        after_a = time.process_time_ns()
        index_ns += after_index - start
        base_ns += after_a - after_index
        assert first_violation_literal(filters.within, mask) == hit_a
        if hit_a is not None:
            rejected.append(number)
            continue
        a_survivors += 1
        start = time.process_time_ns()
        hit_b = first_violation(filters.fork, index)
        extra_ns += time.process_time_ns() - start
        assert first_violation_literal(filters.fork, mask) == hit_b
        if hit_b is not None:
            witnesses.append(dict(proposal=number, **export(result, hit_b)))
            if example is None and save_fixture:
                missing = next((e for e in edge_ids(hit_b[2])
                                if first_violation(filters.fork, touch_index(
                                    {i: g for i, g in mask.items() if i != e}, N)) is None), None)
                example = dict(ciphertext=w4, n=N, readers=READERS, cutoff=CUTOFF,
                               true_partial_mask=mask_record(true), rejected_mask=mask_record(mask),
                               failed_fork=witnesses[-1], unspecified_to_pass=missing)

    pure, pure_pulls, _ = encode_arm(text, reset, seed, "PURE")
    pure_tree = layout(pure)
    pure_result, pure_filters, pure_counts = analyze(pure, pure_tree)
    pure_support = replay_support(pure, text, reset, pure_pulls, READERS, pure_tree)
    check_true(pure, text, reset, pure_pulls, READERS, pure_result, pure_filters, pure_support)
    assert all(not glyphs for glyphs in pure_support.values())
    if example:
        save_fixture(example)

    return dict(
        **counts, wrong_masks=len(masks), draws=tries, A_survivors=a_survivors,
        incremental_rejections=len(witnesses), incremental_witnesses=witnesses,
        baseline_rejected_proposals=rejected, pure_counts=pure_counts,
        true_full_pass=True, true_partial_pass=True, checked_W4_clauses=checked,
        scope_edges=len(scope), scope_sha256=digest(scope),
        active_scope_edges=sum(bool(g) for g in true.values()), W4_row_draws=draws,
        ciphertext_sha256=digest(w4), pure_sha256=digest(pure),
        proposals_sha256=digest([mask_record(m) for m in masks]),
        mask_index_cpu_ns=index_ns, A_filter_cpu_ns=base_ns, fork_extension_cpu_ns=extra_ns,
    )


def count_case(text, reset, seed, with_shuffle, digest):
    w4 = None
    counts = {}
    for arm in ("W4", "C0nd", "SHUFFLE") if with_shuffle else ("W4", "C0nd"):
        if arm == "SHUFFLE":
            cipher, draws = shuffle(w4, seed)
        else:
            cipher, pulls, draws = encode_arm(text, reset, seed, arm)
            if arm == "W4":
                w4 = cipher
        tree = layout(cipher)
        result, filters, stats = analyze(cipher, tree)
        if arm != "SHUFFLE":
            support = replay_support(cipher, text, reset, pulls, READERS, tree)
            stats["true_key_checked_clauses"] = check_true(
                cipher, text, reset, pulls, READERS, result, filters, support)
        counts[arm] = dict(**stats, draws=draws, ciphertext_sha256=digest(cipher))
    return counts
