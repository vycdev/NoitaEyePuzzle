"""Choose reader-site menus from fitter output and measure their coverage."""
from collections import Counter

from jl1778_outer import reset_contradiction
from js1789_audit import fill
from js1789_fit import Objective, packed
from sp1788_rank import IndependentResidual


def select(supplied, ranked, rule, library):
    assert ranked["status"] == "RANKED"
    counts = Counter(x for body in supplied["crib"] for x in body)
    used, anchor = ranked["used"], ranked["anchor"]
    banks = [row[0] for row in ranked["banks"][:rule["top_banks"]]]
    assert banks and set(used) == counts.keys()
    settled = {}
    for j, x in enumerate(used):
        site, support = Counter(bank[j] for bank in banks).most_common(1)[0]
        if support >= rule["consensus"] * len(banks) and counts[x] >= rule["minimum_emissions"]:
            settled[x] = site
    settled[anchor] = 0  # Coordinate convention, independent of frequency.
    base = list(banks[0])
    menus = [list(range(83)) for _ in range(supplied["a"])]
    free = sorted(set(range(supplied["a"])) - settled.keys())
    for x, site in settled.items():
        menus[x] = [site]

    residual = IndependentResidual(supplied) if reset_contradiction(supplied) else None
    obj = Objective(supplied, library, residual=residual)
    try:
        for j, x in enumerate(used):
            if x in settled:
                continue
            forbidden = {(site + offset) % 83 for site in settled.values() for offset in (-1, 0, 1)}
            candidates = [s for s in range(83) if s not in forbidden]
            trials = packed([base[:j] + [s] + base[j + 1:] for s in candidates])
            violations, pair = obj.pair(trials)
            path = obj.path(trials)
            by_rank = [site for _, _, site in sorted(
                (int(hard), -round(float(soft + adjust), 10), site)
                for hard, soft, adjust, site in zip(violations, pair, path, candidates, strict=True))]
            menus[x] = sorted({bank[j] for bank in banks}.union(by_rank[:rule["rank_menu_width"]]))
    finally:
        obj.close()
    return dict(anchor=anchor, settled=settled, menus=menus, r=free,
                no_emissions=sorted(set(range(supplied["a"])) - counts.keys()), banks_considered=len(banks),
                surrogate=fill(base, used, supplied["a"]))


def grade(selection, ranked, packet):
    origin = packet["sites"][selection["anchor"]]
    truth = [(site - origin) % packet["n"] for site in packet["sites"]]
    menus = selection["menus"]
    wrong = [x for x in range(packet["a"]) if x not in selection["r"] and truth[x] not in menus[x]]
    short = [x for x in selection["r"] if truth[x] not in menus[x]]
    active = [truth[x] for x in ranked["used"]]
    rank = next((i for i, row in enumerate(ranked["banks"], 1) if row[0] == active), None)
    full_used = {x for body in packet["crib"] for x in body}
    if rank is not None and set(ranked["used"]) != full_used:
        full = fill(active, ranked["used"], packet["a"])
        exact_rank = rank if all(full[x] == truth[x] for x in full_used) else None
    else:
        exact_rank = rank
    return dict(covered=not (wrong or short), wrong_consensus=wrong, short_menus=short,
                r_size=len(selection["r"]), r_letters=selection["r"],
                no_emissions=selection["no_emissions"],
                menu_sizes=[len(menus[x]) for x in selection["r"]],
                true_bank_prefix_rank=rank, true_bank_full_rank=exact_rank,
                returned_banks=len(ranked["banks"]))
