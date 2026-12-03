"""Join all W183 window labels by panel and replay fixed-membership witnesses."""

import argparse
import itertools
import json
from collections import Counter, defaultdict

import components
import followups
import run as core


def reverse_replay(job, ranks):
    final = tuple(range(job.size))
    deck = final
    emissions = []
    assert len(ranks) == len(job.events)
    for (_, _, menu), rank in reversed(list(zip(job.events, ranks))):
        assert rank in menu
        emissions.append(deck[1])
        unrotated = deck[1:] + deck[:1]
        deck = unrotated[:rank + 1][::-1] + unrotated[rank + 1:]
    names = {}
    for symbol, (_, observed, _) in zip(reversed(emissions), job.events):
        if observed >= 0:
            assert names.setdefault(observed, symbol) == symbol
    assert len(names) == len(set(names.values()))
    assert all(symbol not in names.values() for symbol, (_, obs, _) in zip(reversed(emissions), job.events) if obs < 0)
    assert len(set(emissions)) + len(job.labels) - len(names) <= job.size
    for expected, rank in zip(reversed(emissions), ranks):
        token, deck = core.physical(deck, rank)
        assert token == expected
    assert deck == final


def controls():
    start, begun = core.cpu(), core.utc()
    all_jobs, expected = [], []
    for n, rank_set in ((5, (0, 2, 4)), (6, (0, 2, 3, 5))):
        oracle = components.tiny_words(n, rank_set)
        for word in itertools.product(range(5), repeat=5):
            all_jobs.append(components.fixed_job(n, word, (0, 1, 2, 3), (rank_set,) * 5))
            expected.append(word in oracle)
    physical, supplied, seed, _ = components.physical_controls()
    all_jobs.extend(physical)
    expected.extend(supplied)
    reverse, native = components.action_batch(all_jobs, 45_000, 5_000, "literal_reverse")
    for job, truth, result in zip(all_jobs, expected, reverse):
        assert result["status"] in "YN"
        if truth is not None:
            assert (result["status"] == "Y") == truth
        if result["status"] == "Y":
            reverse_replay(job, result["ranks"])
            components.literal_witness(job, result)
    core.save("reverse_projected_controls.json", {"started_utc": begun, "finished_utc": core.utc(), "tiny_cases": 6250,
                                                  "physical_cases": len(physical), "seed": seed,
                                                  "outcomes": dict(Counter(r["status"] for r in reverse)),
                                                  "native_cpu_s": native, "total_cpu_s": round(core.cpu() - start, 6)})
    print(f"Reverse projected controls passed: {len(all_jobs)}", flush=True)


def body_join():
    assert (core.RESULTS / "reverse_projected_controls.json").is_file()
    start, begun = core.cpu(), core.utc()
    primary, a, b, windows, pairs = followups.load_primary()
    graph = components.graph_components(windows, pairs)
    by_panel = defaultdict(list)
    for part in graph:
        by_panel[part["panel"]].append(part)
    already = {}
    for row in json.loads((core.RESULTS / "hulls.json").read_text())["hulls"]:
        if row["status"] == "Y":
            already[(row["panel"], *row["hull"], tuple(row["labels"]))] = ("hulls", row["forward" if row["forward"]["status"] == "Y" else "reverse"]["ranks"])
    for row in primary["pairs"]:
        result = row["full_union"]
        if result["status"] == "Y":
            already[(row["panel"], *row["union"], tuple(row["labels"]))] = ("primary", [q for q, _ in result["trace"]])
    for row in json.loads((core.RESULTS / "whole_bodies.json").read_text())["cases"]:
        if row["producer"]["status"] == "Y":
            already[(row["panel"], 0, len(a[row["panel"]]), tuple(row["labels"]))] = ("whole_bodies", [q for q, _ in row["producer"]["trace"]])
    for row in json.loads((core.RESULTS / "whole_body_action.json").read_text())["cases"]:
        if row["result"]["status"] == "Y":
            already[(row["panel"], 0, len(a[row["panel"]]), tuple(row["labels"]))] = ("whole_body_action", row["result"]["ranks"])
    # Also independently reverse every feasible exact-hull witness and all 22
    # whole-body triple witnesses, including those whose reverse search capped.
    checked_scoped = Counter()
    for (panel, lo, hi, labels), (scope, ranks) in already.items():
        if scope == "primary":
            continue
        w = core.Window(panel, lo, hi, labels)
        job = core.make_job(83, b[panel], (w,), core.ascii_domains(b[panel]))
        reverse_replay(job, ranks)
        checked_scoped[scope] += 1
    rows, tasks, pending = [], [], []
    for panel, group in sorted(by_panel.items()):
        lo = min(g["hull"][0] for g in group)
        hi = max(g["hull"][1] for g in group)
        labels = tuple(sorted(set().union(*(g["labels"] for g in group))))
        for mode, begin, end in (("combined_hull", lo, hi), ("whole_body", 0, len(a[panel]))):
            key = (panel, begin, end, labels)
            w = core.Window(panel, begin, end, labels)
            job = core.make_job(83, a[panel], (w,), core.ascii_domains(a[panel]))
            alt = core.make_job(83, b[panel], (w,), core.ascii_domains(b[panel]))
            assert job == alt
            row = {"panel": panel, "range": [begin, end], "labels": labels, "mode": mode}
            rows.append(row)
            if key in already:
                source, ranks = already[key]
                reverse_replay(alt, ranks)
                row.update(status="Y", reused=source, rank_word_reverse_replayed=True)
            else:
                tasks.append(job)
                pending.append((row, alt))
    outcomes, native_cpu = components.action_batch(tasks, 120_000, 20_000, "action_hull")
    negative = []
    for (row, job), output in zip(pending, outcomes):
        row["forward"] = output
        row["status"] = "C"
        if output["status"] == "Y":
            components.literal_witness(job, output)
            reverse_replay(job, output["ranks"])
            row.update(status="Y", rank_word_reverse_replayed=True)
        elif output["status"] == "N":
            negative.append((row, job))
    negative_cpu = 0
    for row, job in negative:
        prefixes = [core.Job(job.size, job.labels, job.start, job.events[:n]) for n in range(1, len(job.events) + 1)]
        f, p_add = components.action_batch(prefixes, max(0, int((120 - native_cpu) * 1000)), 20_000, "action_hull")
        r, r_add = components.action_batch(prefixes, max(0, int((120 - negative_cpu) * 1000)), 20_000, "literal_reverse")
        native_cpu += p_add
        negative_cpu += r_add
        for i, (x, y) in enumerate(zip(f, r)):
            assert not {x["status"], y["status"]} >= {"Y", "N"}
            if "C" in (x["status"], y["status"]):
                break
            if x["status"] == "N":
                row.update(status="N", first_empty_event=job.start + i)
                break
        row["prefix_details"] = [f, r]
    core.save("body_join.json", {"started_utc": begun, "finished_utc": core.utc(), "cases": rows,
                                 "independent_witness_replays": dict(checked_scoped), "native_cpu_s": native_cpu,
                                 "negative_audit_cpu_s": negative_cpu, "total_cpu_s": round(core.cpu() - start, 6)})
    print("Joined all window labels by panel:", Counter(r["status"] for r in rows), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("controls", "body_join"))
    globals()[parser.parse_args().phase]()


if __name__ == "__main__":
    main()
