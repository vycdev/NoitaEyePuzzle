"""Project a capped case onto sound move and reset domains without a new SAT solve."""
from functools import lru_cache
from math import comb, factorial, log2
from time import process_time
import sys

from ft1578_runtime import ROOT, read
from mf1956_fixed import members
from mf1956_intake import OUT, WORK
from mf1956_model import opening_tree
from mf1956_run import snapshot, stage


def mask(values):
    return sum(1 << p for p in values)


def move_prior(case):
    # Before reads, every support completion has the same number of unused
    # destination/source pairs. A diagonal is forbidden only if both are unused.
    arcs = case["move"]
    assert all(d != s for d, s in arcs)
    forced = {p for pair in arcs for p in pair}
    positions = case["width"] - len(forced)
    free = case["width"] - len(arcs)
    supports = comb(case["n"] - len(forced), positions)
    images = sum((-1)**j * comb(positions, j) * factorial(free - j)
                 for j in range(positions + 1))
    return dict(forced_support=len(forced), additional_moved_positions=positions,
                support_choices=supports, images_per_support=images,
                legal_move_rows=supports * images, move_bits=log2(supports * images))


def adjacent_relation(case, images):
    """A double read on separated sites forces space then a pull of its card."""
    n, sites = case["n"], case["sites"]
    if any((p - 1) % n in sites for p in sites):
        return images, 0
    repeats = sum(left == right for line in case["ciphertext"]
                  for left, right in zip(line, line[1:]))
    if repeats == 0:
        return images, 0
    source = 1 << ((sites[-1] - 1) % n)
    site_set = set(sites)
    return [p if i in site_set else p & ~source for i, p in enumerate(images)], repeats


def project_tree(case, images, root):
    """Each card may take any allowed move arc independently in this relaxation."""
    n, sites = case["n"], case["sites"]
    full = (1 << n) - 1
    cells, _, _ = opening_tree(case["ciphertext"])
    ordinary_sites = mask(sites[:-1])
    space_site = 1 << sites[-1]

    def inverse_advance(sites):
        return ((sites << 1) & full) | (sites >> (n - 1))

    @lru_cache(maxsize=8192)
    def reverse_space(destinations):
        sources = 0
        for d in members(destinations):
            sources |= images[d]
        return inverse_advance(sources)

    for tracked in range(n):
        boards = [full] * (len(cells) + 1)
        for i in range(len(cells) - 1, -1, -1):
            parent, glyph = cells[i]
            ordinary = inverse_advance(boards[i + 1])
            space = reverse_space(boards[i + 1])
            if glyph == tracked:
                ordinary &= ordinary_sites
                space &= space_site
            else:
                if len(sites) == 2:
                    ordinary &= ~ordinary_sites
                space &= ~space_site
            boards[parent + 1] &= ordinary | space
        root[tracked] &= boards[0]
    return root


def matching_domains(domains):
    """Keep exactly the edges of this domain graph lying in perfect matchings."""
    n = len(domains)
    owner = [-1] * n

    def augment(glyph, seen):
        for p in members(domains[glyph]):
            if p not in seen:
                seen.add(p)
                if owner[p] == -1 or augment(owner[p], seen):
                    owner[p] = glyph
                    return True
        return False

    for glyph in sorted(range(n), key=lambda x: domains[x].bit_count()):
        if not augment(glyph, set()):
            return [0] * n
    reachable = [mask(owner[p] for p in members(d)) for d in domains]
    for pivot in range(n):
        for g in range(n):
            if reachable[g] >> pivot & 1:
                reachable[g] |= reachable[pivot]
    return [mask(p for p in members(d) if reachable[owner[p]] >> g & 1)
            for g, d in enumerate(domains)]


def summary(case, domains):
    images = [int(v, 16) for v in domains["move_images_by_destination_hex"]]
    root = [int(v, 16) for v in domains["reset_positions_by_glyph_hex"]]
    before_images = sum(v.bit_count() for v in images)
    before_reset = sum(v.bit_count() for v in root)
    images, repeats = adjacent_relation(case, images)
    # Move domains also contain a permutation, irrespective of the reset.
    images = matching_domains(images)
    root = matching_domains(project_tree(case, images, root)) if all(images) else [0] * case["n"]
    return dict(
        prior=move_prior(case), adjacent_equalities=repeats,
        reset_pairs_before=before_reset, reset_pairs_after=sum(p.bit_count() for p in root),
        reset_singletons=sum(p.bit_count() == 1 for p in root),
        reset_count_range=[min(p.bit_count() for p in root), max(p.bit_count() for p in root)],
        move_pairs_before=before_images, move_pairs_after=sum(p.bit_count() for p in images),
        support_possible=sum(bool(p & ~(1 << i)) for i, p in enumerate(images)),
        support_forced=sum(not (p >> i & 1) for i, p in enumerate(images)) if all(images) else None,
        move_images_by_destination_hex=[format(p, "x") for p in images],
        reset_positions_by_glyph_hex=[format(p, "x") for p in root],
        necessary_matchings_exist=all(images) and all(root),
    )


def run():
    source = read(OUT / "ANATOMY.json")
    rung = source["rung"]
    stage("DOMAIN_PROJECTION")
    cases = read(OUT / f"RUNG_{rung}.json")["cases"]
    began = process_time()
    results = {tag: summary(read(ROOT / row["input"]["path"]), source["cases"][tag])
               for tag, row in cases.items() if tag in source["cases"]}
    for tag, domain in results.items():
        if cases[tag]["case_type"] == "plant":
            label = tag.removesuffix("-plant")
            answer = read(WORK / f"{label}-answer.json")
            reset = [int(v, 16) for v in domain["reset_positions_by_glyph_hex"]]
            move = [int(v, 16) for v in domain["move_images_by_destination_hex"]]
            assert all(reset[glyph] >> pos & 1 for pos, glyph in enumerate(answer["q"]))
            assert all(move[dest] >> src & 1 for dest, src in enumerate(answer["separator_row"]))
            domain["planted_key_retained"] = True
    snapshot("DOMAIN_PROJECTION", status="DIAGNOSTIC", rung=rung, cases=results,
             cpu_seconds=round(process_time() - began, 6),
             scope="Independent necessary constraints after the pilot. No SAT retries.",
             encoding="Each hex mask sets bit p for retained position p")


if __name__ == "__main__":
    run()
