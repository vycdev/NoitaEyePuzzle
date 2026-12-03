"""Upper bounds for equality-only shortlists under two explicitly modeled nulls."""

import hashlib
import heapq
import itertools
import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path

from census import CAP, SHAPES, cap_probability, compatible_patterns, patterns, proposal_numerator, shape
from replay import audit_book
from screen import HERE, ROOT, WIDTHS, W012, book, digest, eligible

SHORTLIST = 10
FALSE_ACCEPT_LIMIT = 0.05


def capped_geometric(p, attempts):
    """Sum failure powers by doubling, without subtracting nearly equal numbers."""
    value, preceding, block_value, block_failure = 0.0, 1.0, 1.0, 1 - p
    while attempts:
        if attempts & 1:
            value += preceding * block_value
            preceding *= block_failure
        block_value *= 1 + block_failure
        block_failure *= block_failure
        attempts >>= 1
    return value


def ranked_mass(entries):
    ranked = sorted(entries, reverse=True)[:SHORTLIST]
    top = []
    for weight in entries:
        if len(top) < SHORTLIST:
            heapq.heappush(top, weight)
        elif weight > top[0]:
            heapq.heapreplace(top, weight)
    value = math.fsum(top)
    assert math.isclose(value, math.fsum(ranked), rel_tol=1e-13)
    return value


def scope(corpus, menu_index, width):
    by_pattern = defaultdict(list)
    no_query = []
    cube = 3 ** width
    physical_lines = sum(corpus.values())
    for text, occurrences in corpus.items():
        events = list(compatible_patterns(text))
        numerator = sum(weight for _, weight in events)
        assert proposal_numerator(text) == numerator
        positive = cap_probability(numerator, width)
        no_query.append(occurrences * positive)
        if not numerator:
            continue
        geometric = capped_geometric(numerator / cube, CAP)
        assert math.isclose(geometric * (numerator / cube), positive, rel_tol=2e-13)
        ratio = occurrences / physical_lines
        for pattern, weight in events:
            primary = ratio * positive * (weight / numerator)
            audit = ratio * geometric * (weight / cube)
            assert math.isclose(primary, audit, rel_tol=2e-13)
            by_pattern[menu_index[pattern]].append(primary)

    sizes = [len(by_pattern.get(i, ())) for i in range(len(menu_index))]
    plant = [math.fsum(by_pattern.get(i, ())) for i in range(len(menu_index))]
    best = [ranked_mass(by_pattern.get(i, ())) for i in range(len(menu_index))]
    availability = math.fsum(no_query) / physical_lines
    assert math.isclose(math.fsum(plant), availability, rel_tol=2e-13)
    return {
        "sizes": sizes, "plant": plant, "best": best, "available": availability,
        "distinct_sources": len(corpus), "source_lines": physical_lines,
        "queryless_best_if_known_available": ranked_mass(no_query) / math.fsum(no_query),
        "queryless_top10_by_line_prior": ranked_mass(list(corpus.values())) / physical_lines,
    }


def shape_total(menu_shapes, weights):
    return {
        selected: math.fsum(value for name, value in zip(menu_shapes, weights) if name == selected)
        for selected in SHAPES
    }


def null_law(menu_shapes, planted, alternative=None):
    """Use the exact plant shape mixture, with uniform or source-shaped placements."""
    shape_counts = Counter(menu_shapes)
    target_totals = shape_total(menu_shapes, planted["plant"])
    mixture = {name: amount / planted["available"] for name, amount in target_totals.items()}
    if alternative is None:
        distribution = [mixture[name] / shape_counts[name] for name in menu_shapes]
    else:
        alternative_totals = shape_total(menu_shapes, alternative["plant"])
        assert all(alternative_totals[name] > 0 for name in SHAPES if mixture[name] > 0)
        distribution = [
            mixture[name] * mass / alternative_totals[name] if mixture[name] else 0
            for name, mass in zip(menu_shapes, alternative["plant"])
        ]
    assert math.isclose(math.fsum(distribution), 1.0, rel_tol=2e-13)
    for name, total in shape_total(menu_shapes, distribution).items():
        assert math.isclose(total, mixture[name], rel_tol=2e-13)
    return distribution


def allocate(rewards, costs, budget):
    """Fractional shortlist optimum, independently certified by a dual price."""
    free = math.fsum(r for r, c in zip(rewards, costs) if c == 0)
    paid = sorted(
        ((r / c, r, c) for r, c in zip(rewards, costs) if r and c),
        reverse=True,
    )
    left = budget
    chosen = []
    price = 0.0
    exact_paid_patterns = 0
    fractional_cut = 0.0
    for rate, reward, cost in paid:
        if cost <= left:
            chosen.append(reward)
            left -= cost
            exact_paid_patterns += 1
        else:
            price = rate
            fractional_cut = left / cost
            assert 0 <= fractional_cut <= 1
            chosen.append(reward * fractional_cut)
            left = 0
            break
    answer = math.fsum([free, *chosen])
    upper = budget * price + math.fsum(
        max(0.0, reward - price * cost) for reward, cost in zip(rewards, costs)
    )
    assert math.isclose(answer, upper, rel_tol=2e-11, abs_tol=2e-14)
    return {
        "maximum": answer, "null_mass_spent": budget - left,
        "free_patterns": sum(r > 0 and c == 0 for r, c in zip(rewards, costs)),
        "whole_paid_patterns": exact_paid_patterns,
        "fraction_of_last_pattern": fractional_cut, "dual_price": price,
        "dual_value_minus_maximum": upper - answer,
    }


def test_allocation():
    """The optimum of a linear one-budget menu occurs at a fractional vertex."""
    rewards = (3, 10, 4, 8, 2, 6)
    costs = (0, 11, 6, 5, 2, 6)
    tests = 0
    for budget in range(sum(costs) + 1):
        possible = []
        for digits in itertools.product((0, 1), repeat=len(costs)):
            base_cost = sum(c * take for c, take in zip(costs, digits))
            if base_cost <= budget:
                base_reward = sum(r * take for r, take in zip(rewards, digits))
                possible.append(base_reward)
                for take, cost, reward in zip(digits, costs, rewards):
                    if not take and cost and base_cost < budget < base_cost + cost:
                        possible.append(base_reward + reward * (budget - base_cost) / cost)
        assert math.isclose(allocate(rewards, costs, budget)["maximum"], max(possible))
        tests += 1
    return tests


def evaluate(plant, controls):
    available = plant["available"]
    total_best = math.fsum(plant["best"])
    row = {
        "distinct_sources": plant["distinct_sources"],
        "physical_source_lines": plant["source_lines"],
        "availability": available, "one_to_ten_candidate_rule_unconditional": math.fsum(
            probability for probability, size in zip(plant["plant"], plant["sizes"])
            if eligible(size)
        ),
        "queryless_top10_by_line_prior": plant["queryless_top10_by_line_prior"],
        "queryless_best_if_known_available": plant["queryless_best_if_known_available"],
        "top10_unconditional": total_best, "top10_conditional": total_best / available,
        "controls": {},
    }
    for name, null in controls.items():
        bound = allocate(plant["best"], null, FALSE_ACCEPT_LIMIT)
        detection = allocate(plant["plant"], null, FALSE_ACCEPT_LIMIT)
        assert bound["maximum"] <= total_best + 1e-13
        assert bound["maximum"] <= detection["maximum"] + 1e-13
        control = {
            "null_1_to_10": math.fsum(
                probability for probability, size in zip(null, plant["sizes"]) if eligible(size)
            ),
            "null_has_any_candidate": math.fsum(
                probability for probability, size in zip(null, plant["sizes"]) if size
            ),
            "oracle_outcome": bound,
            "oracle_shortlist_unconditional": bound["maximum"],
            "oracle_shortlist_conditional": bound["maximum"] / available,
            "oracle_detection_conditional": detection["maximum"] / available,
        }
        row["controls"][name] = control
    return row


def section_hash():
    note = (ROOT / "notes/work/WORK_W072.md").read_text(encoding="utf-8")
    section = note.split("### Follow-up 2", 1)[1]
    section = section.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    return hashlib.sha256(section.strip().encode()).hexdigest()


def main():
    start_utc, start = W012.utc(), time.monotonic()
    tested = test_allocation()
    inputs = {}
    tables = {}
    for language, path in W012.CORPORA.items():
        _, sources, _ = book(language, path, inputs)
        audit = audit_book(language, ROOT / path, WIDTHS)
        assert sources == audit["sources"]
        tables[language] = {}
        for width in WIDTHS:
            menu = list(patterns(width))
            menu_shapes = [shape(pair) for pair in menu]
            lookup = {pair: i for i, pair in enumerate(menu)}
            complete = Counter(text for _, _, text in sources[width])
            even = Counter(text for rune, _, text in sources[width] if rune % 2 == 0)
            odd_all = Counter(text for rune, _, text in sources[width] if rune % 2)
            odd = Counter({text: count for text, count in odd_all.items() if text not in even})
            assert not (set(odd) & set(even))
            all_scored = scope(complete, lookup, width)
            even_scored = scope(even, lookup, width)
            odd_scored = scope(odd, lookup, width)
            all_null = null_law(menu_shapes, all_scored)
            even_null = null_law(menu_shapes, even_scored)
            odd_null = null_law(menu_shapes, even_scored, odd_scored)
            tables[language][width] = {
                "complete_source_pool": evaluate(all_scored, {"shuffle": all_null}),
                "even_source_pool": evaluate(even_scored, {"shuffle": even_null, "odd": odd_null}),
                "odd_source_absent_lines": sum(odd.values()),
                "odd_overlap_removed_lines": sum(odd_all.values()) - sum(odd.values()),
                "odd_source_availability": odd_scored["available"],
            }
            print(language, width, {
                "all_top10": tables[language][width]["complete_source_pool"]["top10_unconditional"],
                "all_top10_with_shuffle": tables[language][width]["complete_source_pool"]["controls"]["shuffle"]["oracle_shortlist_unconditional"],
                "even_oracle": {
                    k: v["oracle_shortlist_unconditional"]
                    for k, v in tables[language][width]["even_source_pool"]["controls"].items()
                },
            }, flush=True)
    receipt = {
        "work_item": "W072", "stage": "equality-oracle",
        "started_utc": start_utc, "finished_utc": W012.utc(),
        "elapsed_seconds": round(time.monotonic() - start, 6),
        "command": "python3 -B scripts/work/W072/oracle.py",
        "inputs": inputs, "protocol_sha256": section_hash(),
        "scripts": {path.name: digest(path) for path in (Path(__file__), HERE / "census.py", HERE / "screen.py", HERE / "replay.py")},
        "shortlist_limit": SHORTLIST, "false_accept_limit": FALSE_ACCEPT_LIMIT,
        "tiny_allocation_vertices_checks": tested, "books": tables,
    }
    output = ROOT / "results/work/W072/oracle.json"
    output.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
