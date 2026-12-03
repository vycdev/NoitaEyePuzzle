"""Construct visible key changes that are exactly equivalent to one named crib edit."""

from time import process_time

from followup import base_key, fresh_plants, plant_metadata
from prepare import glyph_trace
from settings import GENERATED, ORDER, digest, write_json

from close_fixture import build_table, small_trade

DOSE = 36
LENGTH = 44
ATTEMPTS = 128
TRADE_NODES = 30_000
FIXTURE_CPU = 90


def no_double(trail):
    return all(left != right for left, right in zip(trail, trail[1:]))


def eligible_candidates(plant, sibling_trails, theta):
    chart = plant.chart
    others = set()
    for trial, source in zip(sibling_trails, plant.sources):
        others.update(
            (letter - chart[s]) % ORDER
            for s, letter in zip(trial[:DOSE], source["ranks"])
        )
    donor_names = sorted({b for source in plant.sources[:3] for b in source["names"][:DOSE]})
    ranks = plant.sources[-1]["ranks"]
    opposite = {(y - d) % ORDER: d for d, y in enumerate(theta)}
    candidates = []
    for reset in range(ORDER):
        ordinary = glyph_trace(plant.table, reset, ranks)
        if not no_double(ordinary):
            continue
        protected = {
            (letter - chart[s]) % ORDER
            for s, letter in zip(ordinary[:DOSE - 1], ranks)
        }
        original = (ranks[DOSE - 1] - chart[ordinary[DOSE - 1]]) % ORDER
        if original in protected or original not in others:
            continue
        for donor in donor_names:
            proposed = (plant.ranks[donor] - chart[ordinary[DOSE - 1]]) % ORDER
            if proposed == original or theta[proposed] == 0:
                continue
            blocker = opposite[(theta[proposed] - original) % ORDER]
            if {blocker, proposed} & protected:
                continue
            candidates.append((reset, donor, original, proposed, protected, ordinary))
    plant.rng("reset-donor-menu").shuffle(candidates)
    return candidates


def find_alias(plant, first_three, deadline):
    original_key = base_key(plant)
    candidates = eligible_candidates(plant, first_three, original_key)
    attempts = []
    ranks = plant.sources[-1]["ranks"]
    for reset, donor, actual_d, donor_d, locked, initial in candidates[:ATTEMPTS]:
        if process_time() >= deadline:
            break
        status, support, other_key, nodes = small_trade(
            original_key, locked, donor_d, actual_d, float("inf"),
            p=ORDER, max_support=7, node_limit=TRADE_NODES,
        )
        attempts.append([reset, donor, status, support, nodes])
        if status != "SAT":
            continue
        edited = ranks[:DOSE - 1] + [plant.ranks[donor]] + ranks[DOSE:]
        alternate = glyph_trace(build_table(plant.chart, other_key), reset, ranks)
        donor_path = glyph_trace(plant.table, reset, edited)
        assert alternate[:DOSE] == donor_path[:DOSE] == initial[:DOSE]
        assert alternate[DOSE] == donor_path[DOSE] != initial[DOSE]
        if not no_double(alternate) or not no_double(donor_path) or donor_path == alternate:
            continue
        alias = {
            "ordinary_glyphs": initial, "mixed_glyphs": alternate, "edited_glyphs": donor_path,
            "other_key": other_key, "trade_size": support, "donor": donor, "attempts": attempts,
            "eligible_count": len(candidates), "old_difference": actual_d, "donor_difference": donor_d,
        }
        return alias, attempts, len(candidates)
    return None, attempts, len(candidates)


def main():
    deadline = process_time() + FIXTURE_CPU
    packets, truth, books = {}, {}, {}
    missing = []
    exclusions = ["main", "depth", "close", "edit", "atlas"]
    for plant, checksum in fresh_plants("alias", LENGTH, exclusions):
        books[plant.language] = checksum
        siblings = [plant.trace(i, f"reset/{i}")[0] for i in range(3)]
        alias, attempts, count = find_alias(plant, siblings, deadline)
        if alias is None:
            missing.append({"language": plant.language, "case": plant.case, "attempts": attempts,
                            "eligible_count": count})
            continue
        for arm, path in (("visible_mixed", alias["mixed_glyphs"]), ("ordinary_shared", alias["ordinary_glyphs"])):
            label = plant.label(arm)
            paths = siblings + [path]
            public, fault = plant.disclose(paths, DOSE, arm)
            packets[label] = public
            truth[label] = {**plant_metadata(plant, paths), **alias, "dose": DOSE, "fault": fault, "arm": arm}
    omitted = {"books": books, "cases": truth, "missing": missing}
    public = {"packets": packets, "commitment": digest(omitted)}
    write_json(GENERATED / "alias_public.json", public)
    write_json(GENERATED / "alias_omitted.json", omitted)
    print(f"{len(packets)} cases ({len(missing)} missing), public {digest(public)}, omitted {public['commitment']}")


if __name__ == "__main__":
    main()
