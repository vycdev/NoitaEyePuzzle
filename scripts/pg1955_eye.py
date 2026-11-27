"""One frozen Eye application, only reachable after the practice power gate."""

from dataclasses import asdict
from fractions import Fraction
from itertools import combinations
from random import Random

from cz1759_model import prefix_lengths
from pe1952_detector import MAX_OFFSET
from pg1955_links import Geometry, charts, detect
from pg1955_practice import LAWS, target
from pg1955_runtime import OUT, checkpoint, tick
from pg1955_test import score_links, verdict
from pw1953_eye import protected_blocks, shuffled
from pw1953_test import band


def wrong_shifts(cipher, rows):
    results = {}
    for link, _, _ in rows:
        attempts = []
        old_offset, offset = link.offsets
        a, b, c, d = link.after
        for other in range(-MAX_OFFSET, MAX_OFFSET + 1):
            if other in (offset, old_offset):
                continue
            shift = other - offset
            if not (0 <= c + shift < d + shift <= len(cipher[link.pair[1]])):
                continue
            moved = Geometry(link.pair, link.before, (a, b, c + shift, d + shift))
            old, post = charts(cipher, moved)
            shared = sorted(old.keys() & post.keys()) if post is not None else []
            attempts.append(dict(offset=other, bijective=post is not None,
                                 shared=len(shared),
                                 survivors=sum(old[g] == post[g] for g in shared)))
        results[str(a)] = attempts
    return results


def shuffle_nulls(cipher, windows, seed):
    cuts = [0] * len(cipher)
    openings = prefix_lengths(cipher)
    for i, j, depth in openings:
        cuts[i] = max(cuts[i], depth + 1)
        cuts[j] = max(cuts[j], depth + 1)
    blocks = protected_blocks(cipher, windows)
    rng = Random(seed)
    draws = []
    for attempt in range(1, 10001):
        if attempt % 32 == 0:
            tick()
        control = shuffled(cipher, cuts, blocks, rng)
        if prefix_lengths(control) != openings:
            continue
        anchors, rows = detect(control)
        if anchors != windows:
            continue
        draws.append([attempt, *score_links(rows)])
        if len(draws) == 100:
            break
    return dict(attempts=attempt, exact_geometry_panels=len(draws),
                fields=["attempt", "survivors", "shared"], draws=draws)


def read_once(tables, pilot, seed):
    from se1944_run import eye_bytes
    from se1944_runtime import EYE_PATH

    assert pilot["status"] == "PASS" and not (OUT / "EYE_ACCESS.json").exists()
    checkpoint("EYE_ACCESS", status="ONE_FROZEN_READ", path=str(EYE_PATH.name))
    ciphertext = eye_bytes(EYE_PATH.read_bytes())
    windows, rows = detect(ciphertext)
    links = [dict(asdict(row), offsets=row.offsets, gaps=row.gaps,
                  shared_glyphs=shared, survivors=survivors) for row, shared, survivors in rows]
    s, m = score_links(rows)
    scope = dict(label="EXPLORATORY", n=len(rows), links=links, survivors=s, shared=m,
                 windows=len(windows), raw_eye_reads=1)
    if [link for link, _, _ in rows] != target():
        return dict(status="PROFILE_MISMATCH", **scope)
    decided = {law: verdict(tables[law], (s, m)) for law in LAWS}
    value = str(Fraction(s, m)) if m else None
    cells = {law: tables[law]["primary"].get(str(band(m)), tables[law]["default"]) for law in LAWS}
    masses = {law: (cell["mass"].get(value, 0) if cell["interval"] is not None and m else None)
              for law, cell in cells.items()}
    ratios = {}
    for a, b in combinations(LAWS, 2):
        x, y = masses[a], masses[b]
        ratios[f"{a}/{b}"] = (None if x is None or y is None or not (x or y)
                              else x / y if y else "infinite_empirical")
    powered_columns = {b for _, b in pilot["powered_pairs"]}
    return dict(status="MEASURED" if m else "NO_SHARED_GLYPHS", **scope,
                band=band(m), value=value, empirical_value_masses=masses, likelihood_ratios=ratios,
                intervals={law: cell["interval"] for law, cell in cells.items()},
                interval_excluded=[law for law in LAWS if decided[law]],
                powered_excluded=[law for law in LAWS if decided[law] and law in powered_columns],
                wrong_shifts=wrong_shifts(ciphertext, rows),
                window_preserving_shuffle=shuffle_nulls(ciphertext, windows, seed))
