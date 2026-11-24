"""Rank the opened Finnish reset and move discrepancies using supplied positions."""

from collections import Counter

from cl1466_engine import load_case
from eh1708_solver import bits, route_cores
from rf1717_fallback import active_key, advanced, score
from rf1717_preflight import HISTORIC
from rf1717_runtime import at, read, write
from sp1665_search import prefix_case


def rank(counts, item, *, low=False):
    values = list(counts.values())
    value = counts[item]
    better = sum(other < value if low else other > value for other in values)
    return dict(rank=1 + better, tied=values.count(value), value=value, pool=len(values))


def route_support(data, key):
    """Trace supplied emissions to the reset and every move cell they traverse."""
    ends, arcs, widths = Counter(), Counter(), Counter()
    n = data["n"]
    for crib, cipher in zip(data["crib"], data["ciphertext"], strict=True):
        for i, (letter, glyph) in enumerate(zip(crib, cipher, strict=True)):
            if letter is None:
                break
            source = data["sites"][letter]
            for action in reversed(crib[:i]):
                arcs[action, source] += 1
                source = (key["T"][action][source] + 1) % n
            ends[source, glyph] += 1
        widths.update(crib)
    assert sum(ends.values()) == 720
    return ends, arcs, widths


def diagnose(destination):
    row = read(HISTORIC)["cases"]["fi-720"]
    packet, root_path, answer = (at(row["input"][field]) for field in ("packet", "root", "answer"))
    data, root, truth = map(read, (packet, root_path, answer))
    decision = row["result"]["decision"]
    base = read(at(decision["snapshot"]))["certificate"]["witness"]
    chosen = active_key(decision)
    candidates = [(entry["index"], read(at(entry["candidate"])))
                  for entry in row["result"]["proposal"]["multi"]["scores"]
                  if entry["status"] == "COMPLETE"]
    crop = prefix_case(load_case(packet))
    n, a = data["n"], data["a"]
    starts = []
    row_cores = Counter({x: 0 for x in range(a)})
    for index, key in [("first", base), *candidates]:
        pulled = [[(old + 1) % n for old in move] for move in key["T"]]
        cores = route_cores(crop, root, pulled, combine_both=True)
        row_cores.update(x for core in cores for x in bits(core))
        starts.append(dict(index=index, cores=[list(bits(core)) for core in cores]))
    observations, arcs, used = route_support(data, base)
    assert all(base["q"][site] == glyph for (site, glyph) in observations)
    site_support = {site: observations[site, base["q"][site]] for site in range(n)}
    row_support = {x: sum(arcs[x, site] for site in range(n)) for x in range(a)}
    row_start = {x: sum(key["T"][x] != base["T"][x] for _, key in candidates) for x in range(a)}
    site_start = {s: sum(key["q"][s] != base["q"][s] for _, key in candidates) for s in range(n)}
    reset = []
    for site, desired in enumerate(truth["q"]):
        if base["q"][site] == desired:
            continue
        votes = {g: sum(key["q"][site] == g for _, key in candidates) for g in range(n)}
        supports = {g: observations[site, g] for g in range(n)}
        reset.append(dict(site=site, correct_start_count=votes[desired],
                          planted_name_vote_rank=rank(votes, desired),
                          start_disagreement_rank=rank(site_start, site),
                          supplied_support_rank=rank(site_support, site, low=True),
                          planted_name_support_rank=rank(supports, desired),
                          incompatible_supplied_routes=site_support[site]))
    moves = []
    for x, desired in enumerate(truth["T"]):
        if base["T"][x] == desired:
            continue
        support = {s: arcs[x, s] for s in range(n)}
        edits = [dict(cell=s, supplied_support=rank(support, s, low=True),
                      planted_arc_start_votes=sum(key["T"][x][s] == value for _, key in candidates))
                 for s, value in enumerate(desired) if value != base["T"][x][s]]
        moves.append(dict(row=x, planted_row_start_count=sum(key["T"][x] == desired for _, key in candidates),
                          start_disagreement_rank=rank(row_start, x),
                          supplied_support_rank=rank(row_support, x, low=True),
                          contradiction_core_rank=rank(row_cores, x),
                          supplied_occurrences=used[x],
                          selected_start_planted_menu_rank=row["grade"]["planted_ranks"]["all_true_ranks"][x],
                          cells=edits))
    opening = data["crib"][0][0]
    effective = {
        "first_replay": advanced(base["q"], base["T"][opening]),
        "fixed_reset_selection": advanced(chosen["q"], chosen["T"][opening]),
        "planted": advanced(truth["q"], truth["T"][opening]),
    }
    output = dict(
        first=starts[0], starts=starts[1:], reset=reset, rows=moves, opening=opening,
        after_opening_differences={label: sum(a != b for a, b in zip(q, effective["planted"], strict=True))
                                   for label, q in effective.items()},
        after_opening_supplied_occurrences=used[opening] - len(data["crib"]),
        scores={label: score(data, key, "fi") for label, key in
                (("first", base), ("fixed_reset", chosen), ("planted", truth))},
        rankings="Competition ranks. Start votes and cores descending, replay support ascending for "
                 "suspect sites/rows/cells. Planted value replay votes descending.",
    )
    write(destination, output)
    return output
