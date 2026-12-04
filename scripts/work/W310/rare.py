"""Exhaust the wider native-row menu and its reduced exact Euler null."""

from collections import Counter, defaultdict
from itertools import product
import json
import math
import random
import time

from euler_support import Budget, Capped, enumerate_words, word_count
from inputs import HERE, NOTE, OUT, digest, make_runs, read_inputs, utc, write
from replay import from_runs, native, selected_table
from scan import Census, NAMES, Run


MAX_STATES = 250_000
CPU_CAP = 200
PAIR = ((79, 80), (81, 82))


class WideBudget(Budget):
    def check(self):
        if time.process_time() - self.started >= CPU_CAP:
            raise Capped(f"{CPU_CAP} CPU seconds")


def windows(runs):
    hits = defaultdict(list)
    for panel, _, start, word in runs:
        for left in range(len(word) - 4):
            head = word[left:left + 2]
            for right in range(left + 3, len(word) - 1):
                hits[head, word[right:right + 2]].append((panel, start + left, right - left - 2))
    return dict(hits)


def physical_windows(slots):
    hits = defaultdict(list)
    for p, cells in enumerate(slots):
        for right, (row, t0) in cells.items():
            if cells.get(right + 1, (None, None))[0] != row:
                continue
            tail = t0, cells[right + 1][1]
            for start in range(right - 3, -1, -1):
                if any(cells.get(at, (None, None))[0] != row for at in range(start, right)):
                    break
                head = cells[start][1], cells[start + 1][1]
                hits[head, tail].append((p, start, right - start - 2))
    return {key: sorted(sites) for key, sites in hits.items()}


def qualifies(panel_gaps, need_long=True):
    return any(pa != pb and ga != gb and (not need_long or max(ga, gb) > 8)
               for pa, ga in panel_gaps for pb, gb in panel_gaps)


def qualifying_keys(hits, need_long=True):
    return sorted(key for key, observations in hits.items()
                  if len(observations) > 1 and qualifies({(p, gap) for p, _, gap in observations}, need_long))


def local_choices(run, trails):
    profiles = []
    for word in trails:
        table = windows([Run(run.panel, run.row, run.start, word)])
        profiles.append({key: tuple(sorted({gap for _, _, gap in sites})) for key, sites in table.items()})
    return profiles


def reduced_counts(panels, local, budget):
    possible = defaultdict(set)
    for panel, candidates in zip(panels, local):
        for profile in candidates:
            for key, gaps in profile.items():
                possible[key].update((panel, gap) for gap in gaps)
    relevant = {key for key, options in possible.items() if qualifies(options)}
    product_options = []
    for panel, group in zip(panels, local):
        packed = Counter(tuple(sorted((key, gaps) for key, gaps in profile.items() if key in relevant))
                         for profile in group)
        product_options.append((panel, tuple(packed.items())))
    reduced = math.prod(len(options) for _, options in product_options)
    support = math.prod(map(len, local))
    if reduced > MAX_STATES:
        raise Capped(f"{reduced} reduced states exceed {MAX_STATES}")
    histogram = Counter()
    for state in product(*(options for _, options in product_options)):
        budget.check()
        by_key = defaultdict(set)
        weight = 1
        for (panel, _), (profile, n) in zip(product_options, state):
            weight *= n
            for key, gaps in profile:
                by_key[key].update((panel, gap) for gap in gaps)
        histogram[sum(map(qualifies, by_key.values()))] += weight
    assert sum(histogram.values()) == support
    return relevant, reduced, support, histogram


def exact_samples(budget):
    product_checks = 0
    for k in range(1, 13):
        prefix = (79, 80, 50)
        short_cycle = (81, 82, 50)
        other_cycle = tuple(range(1, 1 + k)) + (50,)
        original = [Run(0, 0, 24, prefix + short_cycle + other_cycle),
                    Run(1, 0, 24, prefix + other_cycle + short_cycle),
                    Run(3, 0, 24, prefix + short_cycle), Run(3, 1, 65, (79, 80, 3, 4, 5, 81, 82))]
        alternatives = [enumerate_words(run.word, word_count(run.word), budget) for run in original]
        local = [local_choices(run, options) for run, options in zip(original, alternatives)]
        _, _, expected, reduced = reduced_counts([run.panel for run in original], local, budget)
        brute = Counter()
        for words in product(*alternatives):
            packet = [run._replace(word=word) for run, word in zip(original, words)]
            brute[len(qualifying_keys(physical_windows(from_runs(packet))))] += 1
            product_checks += 1
        assert brute == reduced and sum(brute.values()) == expected
    return dict(fixtures=12, exhaustive_packets=product_checks)


def inject(background, placements):
    cells = [list(run.word) for run in background]
    for word, (i, start) in placements:
        cells[i][start:start + len(word)] = word
    runs = [run._replace(word=tuple(word)) for run, word in zip(background, cells)]
    assert all(a != b for run in runs for a, b in zip(run.word, run.word[1:]))
    return runs


def synthetic(runs):
    possibilities = [(i, h, gap) for i, run in enumerate(runs) for h in range(len(run.word) - 4)
                     for gap in range(1, len(run.word) - h - 3)]
    short = [w for w in possibilities if w[-1] <= 8]
    long = [w for w in possibilities if w[-1] > 8]
    output = []
    for case in range(1, 25):
        rng = random.Random(f"W310|rare-control|{case}")
        background = []
        for run in runs:
            word = [rng.randrange(79)]
            for _ in range(len(run.word) - 1):
                draw = rng.randrange(78)
                word.append(draw + (draw >= word[-1]))
            background.append(run._replace(word=tuple(word)))
        a, ha, ga = rng.choice(long)
        b, hb, gb = rng.choice([w for w in short if runs[w[0]].panel != runs[a].panel])
        heads = ((a, ha), (b, hb))
        paired = ((a, ha + 2 + ga), (b, hb + 2 + gb))
        eligible = [[(j, at) for j, run in enumerate(runs) if run.panel == runs[i].panel
                     for at in range(len(run.word) - 1) if i != j or abs(at - head) >= 2] for i, head in heads]
        unpaired = [rng.choice(pool) for pool in eligible]
        all_background = inject(background, list(zip((PAIR[0], PAIR[0]), heads)))
        pos = inject(all_background, list(zip((PAIR[1], PAIR[1]), paired)))
        neg = inject(all_background, list(zip((PAIR[1], PAIR[1]), unpaired)))
        for packet in (pos, neg):
            for marker in PAIR:
                assert sum(run.word[i:i + 2] == marker for run in packet for i in range(len(run.word) - 1)) == 2
        positive = windows(pos)
        negative = windows(neg)
        assert positive == physical_windows(from_runs(pos)) and negative == physical_windows(from_runs(neg))
        output.append(dict(case=case, planted=PAIR, panels=[NAMES[runs[a].panel], NAMES[runs[b].panel]],
                           gaps=[ga, gb], positive=PAIR in qualifying_keys(positive),
                           false_call=bool(qualifying_keys(negative))))
    return dict(cases=output, correct_calls=sum(x["positive"] for x in output),
                false_calls=sum(x["false_call"] for x in output))


def main():
    started, cpu = utc(), time.process_time()
    bodies, masks, by_panel, physical, atlas, intervals, pins = read_inputs()
    baseline = json.loads((OUT / "screen.json").read_bytes())
    engine = json.loads((OUT / "euler_support.json").read_bytes())["exact"]
    assert pins == baseline["input_sha256"] and engine["complete"]
    slots, geometry = native(physical, by_panel, atlas, intervals, masks)
    runs = make_runs(bodies, masks)
    controls = synthetic(runs)
    eye = windows(runs)
    assert eye == physical_windows(slots)
    rare = qualifying_keys(eye)
    any_gap = qualifying_keys(eye, need_long=False)
    heads = defaultdict(set)
    for (head, _), hits in eye.items():
        heads[head].update((p, h) for p, h, _ in hits)
    witness_tables = {str(key): selected_table(Census({head: sorted(sites) for head, sites in heads.items()},
                                                      eye, Counter()), key, 2, geometry) for key in any_gap}
    budget = WideBudget()
    try:
        preflight = exact_samples(budget)
        alternatives = [enumerate_words(run.word, stats["count"], budget)
                        for run, stats in zip(runs, engine["per_run"])]
        assert [len(paths) for paths in alternatives] == [word_count(run.word) for run in runs]
        local = [local_choices(run, choices) for run, choices in zip(runs, alternatives)]
        relevant, reduced, support, counts = reduced_counts([run.panel for run in runs], local, budget)
        assert support == engine["packet_count"]
        null = dict(complete=True, preflight=preflight, relevant_keys=sorted(relevant), reduced_states=reduced,
                    support=support, scores=counts, tail_numerator=sum(n for s, n in counts.items() if s >= len(rare)))
    except Capped as exc:
        null = dict(complete=False, cap=str(exc))
    protocol = NOTE.read_bytes().split(b"### Follow-up 4 ")[1].split(b"### Follow-up 5 ")[0].strip()
    gaps = Counter(gap for sites in eye.values() for _, _, gap in sites)
    result = dict(started_utc=started, ended_utc=utc(), cpu_seconds=time.process_time() - cpu,
                  protocol_sha256=digest(protocol), inputs=pins, code_sha256=digest((HERE / "rare.py").read_bytes()),
                  controls=controls, windows=sum(gaps.values()), distinct_pairs=len(eye), windows_by_gap=gaps,
                  any_gap_keys=any_gap, rare_keys=rare, witness_tables=witness_tables, null=null)
    write(OUT / "rare.json", result)
    print(dict(windows=result["windows"], any_gap=len(any_gap), rare=len(rare), null=null,
               controls={k: controls[k] for k in ("correct_calls", "false_calls")}))


if __name__ == "__main__":
    main()
