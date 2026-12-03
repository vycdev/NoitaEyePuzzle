"""Draw the exact conditional panel-by-length control by unranking."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from math import comb, prod
import random
from time import perf_counter

from disjoint_controls import DRAWS, SETTINGS, collect, count_returns, summarize
from panel_crib_supply import key_draw, read_letters
from reader_returns import RESULTS, read, utc, write


class ClockCap(Exception):
    pass


def choose_by_rank(items, count, ticket):
    chosen = []
    first = 0
    while count:
        for i in range(first, len(items) - count + 1):
            block = comb(len(items) - i - 1, count - 1)
            if ticket < block:
                chosen.append(items[i])
                first = i + 1
                count -= 1
                break
            ticket -= block
        else:
            raise AssertionError("invalid subset ticket")
    assert ticket == 0
    return chosen


class Component:
    def __init__(self, bins, quotas, deadline):
        self.quotas = tuple(quotas)
        locations = defaultdict(list)
        for i, words in enumerate(bins):
            for word in words:
                locations[word].append(i)
        self.unique = [[] for _ in quotas]
        shared = []
        for word, indices in sorted(locations.items()):
            if len(indices) == 1:
                self.unique[indices[0]].append(word)
            else:
                shared.append((word, tuple(indices)))
        self.shared = sorted(shared, key=lambda row: (-len(row[1]), row[0]))

        remaining = list(map(len, self.unique))
        suffix = [tuple(remaining)]
        for _, indices in reversed(self.shared):
            for i in indices:
                remaining[i] += 1
            suffix.append(tuple(remaining))
        suffix.reverse()

        @lru_cache(maxsize=None)
        def count(cursor, left):
            if perf_counter() >= deadline:
                raise ClockCap
            if any(need > available for need, available in zip(left, suffix[cursor])):
                return 0
            shared_needed = sum(max(0, n - len(pool)) for n, pool in zip(left, self.unique))
            if shared_needed > len(self.shared) - cursor:
                return 0
            if cursor == len(self.shared):
                return prod(comb(len(pool), need) for pool, need in zip(self.unique, left))
            return sum(count(cursor + 1, after) for _, after in self.next_options(cursor, left))

        self.count = count
        self.total = count(0, self.quotas)

    def next_options(self, cursor, left):
        yield None, left
        for bin_id in self.shared[cursor][1]:
            if left[bin_id]:
                after = list(left)
                after[bin_id] -= 1
                yield bin_id, tuple(after)

    def unrank(self, ticket):
        left = self.quotas
        allocation = [[] for _ in left]
        for cursor, (word, _) in enumerate(self.shared):
            for bin_id, after in self.next_options(cursor, left):
                block = self.count(cursor + 1, after)
                if ticket < block:
                    if bin_id is not None:
                        allocation[bin_id].append(word)
                    left = after
                    break
                ticket -= block
            else:
                raise AssertionError("invalid allocation ticket")

        for i, (pool, needed) in enumerate(zip(self.unique, left)):
            ticket, within = divmod(ticket, comb(len(pool), needed))
            allocation[i].extend(choose_by_rank(pool, needed, within))
        assert ticket == 0
        return allocation


class Bank:
    def __init__(self, bins, quotas, deadline):
        references = defaultdict(set)
        for i, words in enumerate(bins):
            for word in words:
                references[word].add(i)
        links = [set() for _ in bins]
        for mentions in references.values():
            for i in mentions:
                links[i].update(mentions)
        remaining = set(range(len(bins)))
        self.components = []
        while remaining:
            frontier = [min(remaining)]
            connected = set(frontier)
            while frontier:
                next_nodes = links[frontier.pop()] - connected
                connected.update(next_nodes)
                frontier.extend(next_nodes)
            order = sorted(connected)
            component = Component([bins[i] for i in order], [quotas[i] for i in order], deadline)
            self.components.append((order, component))
            remaining.difference_update(connected)
        self.total = prod(c.total for _, c in self.components)
        self.bin_count = len(bins)

    def unrank(self, ticket):
        result = [None] * self.bin_count
        for ids, component in self.components:
            ticket, within = divmod(ticket, component.total)
            for i, allocation in zip(ids, component.unrank(within)):
                result[i] = tuple(sorted(allocation))
        assert ticket == 0
        return tuple(result)


def audit(stop):
    examples = [
        ([], []),
        (["ab", "ab"], [1, 1]),
        (["abc", "acd", "bde"], [2, 1, 1]),
        (["abc", "abcd", "xyz", "yz"], [1, 2, 1, 1]),
        (["abc", "bd", "ce", "de"], [1, 0, 1, 1]),
        (["a", "a"], [1, 1]),
        (["abcde", "abcde", "abcde"], [1, 1, 2]),
    ]
    checked = 0
    for bins, quotas in examples:
        bank = Bank(bins, quotas, stop)
        expected = set()
        for allocation in product(*(combinations(words, q) for words, q in zip(bins, quotas))):
            if len(set(word for row in allocation for word in row)) == sum(quotas):
                expected.add(allocation)
        assert bank.total == len(expected)
        actual = {bank.unrank(i) for i in range(bank.total)}
        assert actual == expected
        checked += len(expected)
    return {"incidence_examples": len(examples), "distinct_allocations_replayed": checked}


def exact_packet(letters, degree, actions, seed, index, stop):
    key = key_draw(degree, seed)[:actions]
    training, separate, candidates, holdout = collect(letters, key, index)
    sizes = Counter(separate.values())
    bins = sorted(sizes)
    model = Bank([list(candidates[b]) for b in bins], [sizes[b] for b in bins], stop)
    assert model.total > 0
    rotated = [tuple((a + 1) % actions for a in word) for word in separate]
    row = {"seed": seed, "crib_count": len(separate),
           "disjoint": count_returns(list(separate), holdout, True)[0],
           "earliest": count_returns(list(training)[:len(separate)], holdout, True)[0],
           "control": count_returns(rotated, holdout, True, control=True),
           "valid_allocations": model.total, "components": len(model.components)}
    rng = random.Random(seed + 600_000)
    outcomes = []
    for i in range(DRAWS):
        if perf_counter() >= stop:
            row["clock_cap"] = True
            break
        chosen = model.unrank(rng.randrange(model.total))
        words = [word for allocation in chosen for word in allocation]
        assert len(words) == len(set(words)) == len(separate)
        outcomes.append(count_returns(words, holdout, i < 8)[0])
    row["matches"] = outcomes
    row["attempts"] = len(outcomes)
    return row


def main():
    start = perf_counter()
    stop = start + 300
    tiny = audit(stop)
    letters = read_letters()
    original = read(RESULTS / "disjoint_controls.json")
    outcomes = {}
    for (degree, actions), seeds in SETTINGS.items():
        name = f"{degree}x{actions}"
        prior = {row["seed"]: row for row in original["cohorts"][name]["rows"]}
        rows = []
        for i, seed in enumerate(seeds):
            try:
                row = exact_packet(letters, degree, actions, seed, i, stop)
            except ClockCap:
                break
            if seed in prior:
                assert prior[seed]["disjoint"] == row["disjoint"]
                assert prior[seed]["earliest"] == row["earliest"]
                assert prior[seed]["control"] == list(row["control"])
            rows.append(row)
        summary = summarize(rows, perf_counter() < stop)
        outcomes[name] = {"summary": summary, "rows": rows}
        print(name, {k: v for k, v in summary.items() if k != "null_totals"}, flush=True)
    write(RESULTS / "exact_matched_banks.json",
          {"written_utc": utc(), "seconds": perf_counter() - start, "audit": tiny, "cohorts": outcomes})


if __name__ == "__main__":
    main()
