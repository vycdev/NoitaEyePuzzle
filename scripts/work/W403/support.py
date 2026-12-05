"""Bound the full known-language likelihood over W403's exact-trigram support."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import time

from screen import (BULK, LANGUAGE, NOTE, OUT, PREFIX, ROOT, TAIL, data_sources, digest,
                    local_mean, pin, read, utc, write)
from samples import counts_for
from selector import tables_for

SCALE = 10**9
ERROR = 1 / SCALE
STATE_CAP = 1_200_000
CPU_CAP = 12
COUNT_CUTOFF = 50_000
IMPOSSIBLE = -10**18


class Capped(RuntimeError):
    pass


def rounded_table(table):
    values, unseen = table

    @lru_cache(maxsize=None)
    def weight(quad):
        return round(SCALE * values.get(quad, values.get(quad[:3], unseen)))

    return weight


def exact_float(body, table, tail):
    return [local_mean(body, table), local_mean(body[-tail:], table)]


class Trail:
    def __init__(self, original, weight, prefix=PREFIX, tail=TAIL, state_cap=STATE_CAP, cpu_cap=CPU_CAP):
        self.text = original
        self.lead = prefix + 2
        self.end = original[-2:]
        self.width = len(original)
        self.term_counts = (self.width - 3, tail - 3)
        self.tail_start = self.width - tail + 3
        self.rounded = weight
        self.options = defaultdict(list)
        counts = Counter(zip(original[prefix:], original[prefix + 1:], original[prefix + 2:]))
        self.initial = 0
        shift = 0
        for (a, b, c), count in sorted(counts.items()):
            bit_count = count.bit_length()
            step = 1 << shift
            mask = ((1 << bit_count) - 1) * step
            self.options[a, b].append((c, mask, step))
            self.initial += count * step
            shift += bit_count
        fixed = [weight(original[i - 3:i + 1]) for i in range(3, self.lead)]
        self.constant = (sum(fixed), sum(fixed[max(0, self.tail_start - 3):]))
        self.started = time.process_time()
        self.visits = 0
        root = (self.initial, original[self.lead - 3:self.lead], self.lead, True)
        self.root = root

        @lru_cache(maxsize=None)
        def search(remaining, last, position, unchanged):
            self.visits += 1
            if (self.visits > state_cap
                    or self.visits % 2048 == 0 and time.process_time() - self.started > cpu_cap):
                raise Capped("state or CPU cap")
            if not remaining:
                if unchanged or last[1:] != self.end:
                    return 0, IMPOSSIBLE, IMPOSSIBLE
                return 1, 0, 0
            ways = 0
            full_best = end_best = IMPOSSIBLE
            for symbol, mask, step in self.options.get(last[1:], ()):
                if not remaining & mask:
                    continue
                quad = (*last, symbol)
                next_state = (remaining - step, quad[1:], position + 1,
                              unchanged and symbol == original[position])
                child_count, full, end = search(*next_state)
                if child_count:
                    weight = self.rounded(quad)
                    ways += child_count
                    full_best = max(full_best, weight + full)
                    end_best = max(end_best, end + (weight if position >= self.tail_start else 0))
            return ways, full_best, end_best

        self.search = search

    def close(self):
        self.search.cache_clear()

    def choices(self, state):
        remaining, last, position, unchanged = state
        for symbol, mask, step in self.options.get(last[1:], ()):
            if remaining & mask:
                quad = (*last, symbol)
                other = (remaining - step, quad[1:], position + 1,
                         unchanged and symbol == self.text[position])
                if self.search(*other)[0]:
                    weight = self.rounded(quad)
                    yield symbol, other, (weight, weight if position >= self.tail_start else 0)

    def witness(self, mode):
        state = self.root
        body = list(self.text[:self.lead])
        while state[0]:
            best = self.search(*state)[mode + 1]
            for symbol, other, weights in self.choices(state):
                if best == weights[mode] + self.search(*other)[mode + 1]:
                    body.append(symbol)
                    state = other
                    break
            else:
                raise AssertionError("best score has no attaining edge")
        return tuple(body)

    def count_passing(self, cutoffs, table, tail=TAIL):
        start = time.process_time()
        body = list(self.text[:self.lead])
        counts = [0, 0]
        visited = 0
        rounded_calls = 0

        def walk(state, whole_integer, tail_integer):
            nonlocal visited, rounded_calls
            visited += 1
            if visited % 2048 == 0 and time.process_time() - start > CPU_CAP:
                raise Capped("enumeration CPU cap")
            if not state[0]:
                rounded = [whole_integer / (SCALE * self.term_counts[0]),
                           tail_integer / (SCALE * self.term_counts[1])]
                uncertain = any(abs(value - cutoff) <= ERROR for value, cutoff in zip(rounded, cutoffs))
                if uncertain:
                    rounded_calls += 1
                    rounded = exact_float(tuple(body), table, tail)
                counts[0] += rounded[0] >= cutoffs[0]
                counts[1] += rounded[1] >= cutoffs[1]
                return 1
            n = 0
            for symbol, other, sizes in self.choices(state):
                body.append(symbol)
                n += walk(other, whole_integer + sizes[0], tail_integer + sizes[1])
                body.pop()
            return n

        size = walk(self.root, *self.constant)
        assert size == self.search(*self.root)[0]
        return {"pass_count": counts, "live_nodes": visited,
                "near_cutoff_float_calls": rounded_calls, "cpu_seconds": time.process_time() - start}


def reports(row, table, weights, cuts, expected, letters):
    body = tuple(map(letters.index, row["text"]))
    trail = Trail(body, weights)
    out = {"id": row["id"], "support": expected}
    try:
        try:
            ways, full_int, tail_int = trail.search(*trail.root)
        except Capped as exc:
            out.update(status="capped", reason=str(exc))
            return out
        assert ways == expected and ways > 0
        out.update(status="complete")
        objective = (full_int, tail_int)
        out["modes"] = []
        sample_index = ("EN", "FI").index(LANGUAGE[row["source"]])
        for mode, value in enumerate(objective):
            witness = trail.witness(mode)
            lower = exact_float(witness, table, TAIL)[mode]
            rounded_score = (value + trail.constant[mode]) / (SCALE * trail.term_counts[mode])
            upper = rounded_score + ERROR
            assert abs(lower - rounded_score) <= ERROR
            sampled = max(s[mode][sample_index] for s in row["menus"]["trigram"]["scores"])
            assert sampled <= upper
            state = "crossing" if lower >= cuts[mode] else "below" if upper < cuts[mode] else "unknown"
            out["modes"].append({"witness": "".join(letters[i] for i in witness), "score": lower,
                                 "upper": upper, "decision": state, "sampled_max": sampled})
        if ways <= COUNT_CUTOFF:
            try:
                out["enumeration"] = trail.count_passing(cuts, table)
            except Capped as exc:
                out["enumeration"] = {"status": "capped", "reason": str(exc)}
    finally:
        out["visited"] = trail.visits
        out["cpu_seconds"] = time.process_time() - trail.started
        trail.close()
    return out


def bounds(answers):
    diff = [(k, row["arms"]["trigram"]["support"]) for k, row in answers["cells"].items()]
    return {f"{source}/{index:02d}": n
            for source, counts in diff for index, n in enumerate(counts)}


def freeze():
    protocol = NOTE.read_text().split("### Follow-up 3", 1)[1].split("\n## Results\n", 1)[0].strip()
    write(OUT / "support_freeze.json", {
        "utc": utc(), "protocol_sha256": digest(protocol.encode()),
        "primary_replay": pin(OUT / "primary_replay.json"),
        "code": {relative: pin(ROOT / relative) for relative in (
            "scripts/work/W403/support.py", "scripts/work/W403/support_replay.py",
            "scripts/work/W403/screen.py", "scripts/work/W403/replay.py")},
        "caps": {"states": STATE_CAP, "optimize_cpu_per_root": CPU_CAP,
                 "enumerate_cpu_per_root": CPU_CAP, "exact_frequency_support_max": COUNT_CUTOFF},
    })


def run(shard):
    from model import ALPHABET

    start = time.perf_counter()
    commitment = read(OUT / "support_freeze.json")
    for relative, expected in commitment["code"].items():
        assert pin(ROOT / relative) == expected
    assert pin(OUT / "primary_replay.json") == commitment["primary_replay"]
    seal = read(OUT / "primary_seal.json")
    path = BULK / "primary_scores.json.gz"
    assert pin(path) == seal["bulk"][str(path.relative_to(ROOT))]
    bulk = read(path)
    _, training, pins = data_sources()
    assert pins == seal["sources"]
    model = tables_for(counts_for(training))
    rounded = {lang: rounded_table(table) for lang, table in model.items()}
    supports = bounds(read(OUT / "primary_replay.json"))
    output = []
    for row in bulk["rows"][shard::2]:
        lang = LANGUAGE[row["source"]]
        cuts = bulk["cutoffs"][lang][str(row["width"])]
        result = reports(row, model[lang], rounded[lang], cuts, supports[row["id"]], ALPHABET)
        output.append(result)
        if len(output) % 12 == 0:
            print(utc(), shard, len(output), flush=True)
    file = BULK / f"trigram_support_{shard}.json.gz"
    write(file, output)
    write(OUT / f"support_seal_{shard}.json", {
        "utc": utc(), "freeze": pin(OUT / "support_freeze.json"), "roots": len(output),
        "regenerate": f"python3 -B scripts/work/W403/support.py run {shard}",
        "bulk": {str(file.relative_to(ROOT)): pin(file)},
        "wall_seconds": time.perf_counter() - start,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("freeze", "run"))
    parser.add_argument("shard", type=int, nargs="?", choices=(0, 1))
    args = parser.parse_args()
    if args.command == "freeze":
        freeze()
    else:
        assert args.shard is not None
        run(args.shard)
