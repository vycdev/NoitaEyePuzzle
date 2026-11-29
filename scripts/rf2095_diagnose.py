"""Audit the frozen reader's admitted rows and first diverging card paths."""
from collections import Counter
from rf2095_run import (
    ARCHIVE, BULK, CEILING, OUT, RACE, REPLAY_MISSES, ROOT, begin, checkpoint,
    compile_cpp, opened, pack, pair_output, pin, read, result, run, supplied, verify, verify_replay,
)

N = 83
IDENTITY = list(range(N))
DOUBLE = "pilot-EN2-1"
METER_CPU = 120
METER = BULK / "rf2095-meter"


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected one archived source anchor: {old}")
    return source.replace(old, new)


def meter_source(source):
    edits = [
        ("    int supplied_space = -1;",
         """    int supplied_space = -1;
    // Diagnostic counters have no effect on admitted rows or search scores.
    std::array<std::array<uint64_t, 17>, 4> widths{};
    int origin = 0;
    uint64_t best_updates = 0;
    void meter(const Hypothesis& h, int stage) {
        const int extra = h.sites[0] == supplied_space ? 1 : 0;
        ++widths[stage][h.moves[extra].size];
    }"""),
        ("        Candidate& incumbent = pair_best[pair_index];",
         """        meter(h, 3);
        Candidate& incumbent = pair_best[pair_index];"""),
        ("""                             std::pair{best.coverage, best.weighted})
            best = {h, result.coverage, result.weighted, true};""",
         """                             std::pair{best.coverage, best.weighted}) {
            best = {h, result.coverage, result.weighted, true};
            ++best_updates;
            std::cerr << "best " << origin << ' ' << result.coverage << ' ' << result.weighted
                      << ' ' << h.moves[0].size << ' ' << h.moves[1].size << '\\n';
        }"""),
        ("        auto path = trace_pair(current, horizon);",
         """        origin = 1;
        meter(current, 0);
        auto path = trace_pair(current, horizon);"""),
        ("                ++evaluated;\n                auto trial_path = trace_pair(trial, horizon);",
         None),
        ("        ++prefix_turns[pair_index];",
         """        origin = 4;
        ++prefix_turns[pair_index];"""),
        ("        const auto path = trace_pair(h, horizon);",
         """        meter(h, 0);
        const auto path = trace_pair(h, horizon);"""),
        ("                ++prefix_trials;",
         """                origin = 5;
                meter(trial, 2);
                ++prefix_trials;"""),
        ('        std::cout << "portstats "',
         """        for (int m = 0; m < static_cast<int>(widths.size()); ++m) {
            std::cerr << "width " << m;
            for (auto count : widths[m]) std::cerr << ' ' << count;
            std::cerr << '\\n';
        }
        std::cerr << "bestupdates " << best_updates << '\\n';
        std::cout << "portstats \""""),
        ("        if (!exact && horizon != FullHorizon && tick()) {\n            path =",
         """        if (!exact && horizon != FullHorizon && tick()) {
            origin = 6;
            path ="""),
    ]
    for old, new in edits:
        if new is not None:
            source = replace_once(source, old, new)
            continue
        if source.count(old) != 2:
            raise ValueError("Expected two epoch evaluation sites")
        for origin in (2, 3):
            index = source.index(old) if origin == 2 else source.rindex(old)
            replacement = f"                origin = {origin};\n                meter(trial, 1);\n" + old
            source = source[:index] + replacement + source[index + len(old):]
    return source


def paths(case, sites, pulls, *, deck_paths=False):
    key = case["key"]
    advance = key["advance"]
    start = [key["physical"][p * advance % N] for p in IDENTITY]
    observed, edge_paths = [], []
    for glyphs in case["glyphs"]:
        deck = start.copy()
        history = {glyph: [] for glyph in deck}
        line, edges = [], []
        for clock, glyph in enumerate(glyphs, 1):
            p = deck.index(glyph)
            line.append(p)
            if deck_paths:
                edges.append(history[glyph].copy())
            deck = deck[1:] + deck[:1]
            if p in sites:
                mover = sites.index(p)
                pull = pulls[mover]
                if deck_paths:
                    for to, prev in enumerate(pull):
                        if prev != to:
                            history[deck[prev]].append([clock, p, prev, to])
                deck = [deck[q] for q in pull]
        observed.append(line)
        edge_paths.append(edges)
    return observed, edge_paths


def history_analysis(case, archived, diagnosis):
    sites = supplied(case)
    pulls = [case["key"]["moves"][a] for a in case["movers"]]
    _, _, _, best, physical = pair_output(archived.read_text().partition("two-mover\n")[2])
    assert physical is None and sorted(best["sites"]) == sorted(sites)
    planted, planted_history = paths(case, sites, pulls, deck_paths=True)
    candidate, candidate_history = paths(case, best["sites"], best["pulls"], deck_paths=True)
    assert planted == [[case["key"]["sites"][a] for a in body] for body in case["plain"]]
    stops = []
    for body, (truth, found) in enumerate(zip(planted, candidate, strict=True)):
        stop = next((i for i, (a, b) in enumerate(zip(truth, found, strict=True)) if a != b), None)
        if stop is not None:
            stops.append((stop, body))
    i, body = min(stops)
    truth_edges, found_edges = planted_history[body][i], candidate_history[body][i]
    first_affected_action = min(set(map(tuple, truth_edges)) ^ set(map(tuple, found_edges)))
    actual = Counter(p for line in candidate for p in line)
    extra_index = best["sites"].index(sites[1])
    assert diagnosis["widths"] == best["sizes"] and diagnosis["bank_coverage"] == best["coverage"]
    assert [t + 1 for t, _ in stops] == diagnosis["first_wrong_clock_by_body"]
    assert sum(a != b for x, y in zip(planted, candidate, strict=True)
               for a, b in zip(x, y, strict=True)) == diagnosis["total_site_mismatches"]
    return dict(supplied_sites=sites, planted_widths=case["sizes"],
                planted_coverage=sum(map(len, planted)), archived_coverage=best["coverage"],
                archived_widths_space_extra=[best["sizes"][1 - extra_index], best["sizes"][extra_index]],
                support_excess=best["sizes"][extra_index] - 12,
                wrongly_credited_cells=diagnosis["wrong_site_cells_counted_in_coverage"],
                approximate_extra_fires=actual[sites[1]], true_extra_fires=case["fires"][1],
                clock_first_by_body=[t + 1 for t, _ in stops],
                first_divergence=dict(body=body + 1, clock=i + 1, planted_site=planted[body][i],
                                      best_site=candidate[body][i], glyph=case["glyphs"][body][i],
                                      true_card_edges=truth_edges, best_card_edges=found_edges,
                                      first_differing_move_clock=first_affected_action[0],
                                      first_differing_move_site=first_affected_action[1]))


def meter_read(path):
    origins = {1: "epoch start", 2: "shared edge repair", 3: "annealing trial",
               4: "prefix parent", 5: "prefix edge trial", 6: "epoch end"}
    labels = ["epoch starts and prefix parents", "admitted epoch proposals",
              "admitted prefix proposals", "full-body scores (overlap with previous tallies)"]
    bins = {}
    updates = []
    for line in path.read_text().splitlines():
        kind, *fields = line.split()
        data = list(map(int, fields))
        if kind == "best":
            source, coverage, weight, *widths = data
            updates.append(dict(source=origins[source], coverage=coverage, weighted=weight,
                                widths_sorted_site_order=widths))
        elif kind == "width":
            index, *by_width = data
            assert len(by_width) == 17
            bins[labels[index]] = dict(total=sum(by_width), above_12=sum(by_width[13:]),
                                       by_extra_width=by_width)
        elif kind == "bestupdates":
            assert len(updates) == data[0]
        else:
            raise ValueError(line)
    assert updates and len(bins) == len(labels)
    return dict(width_counts=bins, best_update_count=len(updates), first_best=updates[0],
                last_best=updates[-1])


def diagnose():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1", 2400)
    assets = read(OUT / "INPUTS.json")
    source = METER.with_suffix(".cpp")
    source.write_text(meter_source(CEILING.with_suffix(".cpp").read_text()))
    compile_cpp(source, METER, assets["flags"], end)
    directory = BULK / "diagnosis"
    historical = read(ARCHIVE / "CEILING_DIAGNOSIS.json")["rows"]
    rows = {}
    for name in REPLAY_MISSES:
        case, seed, manifest = opened(name)
        archived = ROOT / verify(manifest["output"])["path"]
        record = history_analysis(case, archived, historical[name]["supplied_sites"])
        assert sum(verify_replay(case["key"], case["plain"], case["glyphs"])) == 1027
        moves = [case["key"]["moves"][a] for a in case["movers"]]
        audit = run(name + "-truth", RACE, pack(case, 4, seed, 30, end, supplied(case), *moves),
                    directory, end)
        marker, count, *data = audit.output.read_text().splitlines()[-1].split()
        roles = [list(map(int, data[i:i + 4])) for i in range(0, len(data), 4)]
        assert audit.receipt["exit"] == 0 and marker == "completion"
        assert int(count) == len(roles) and supplied(case) + case["sizes"] in roles
        rows[name] = record | dict(native_truth_completion=True, truth_audit=audit.receipt)
    checkpoint("STAGE1_HISTORICAL", status="CHECKED", rows=rows)

    # The doubled-budget test uses the unmodified binary. The counter
    # samples use one common cap because probes shift CPU-clocked epochs.
    case, seed, _ = opened(DOUBLE)
    old = run(DOUBLE + "-2x", CEILING, pack(case, 5, seed, 600, end, supplied(case)), directory, end)
    assert old.receipt["exit"] == 0
    doubled = dict(sheet=DOUBLE, budget_cpu_s=600, run=old.receipt, grade=result(case, old.output))
    checkpoint("STAGE1_DOUBLE", status="CHECKED", **doubled)
    for name in REPLAY_MISSES:
        case, seed, _ = opened(name)
        timed = run(name + "-meter", METER, pack(case, 5, seed, METER_CPU, end, supplied(case)),
                    directory, end)
        assert timed.receipt["exit"] == 0
        log = ROOT / timed.receipt["stderr"]["path"]
        rows[name]["meter"] = meter_read(log) | dict(budget_cpu_s=METER_CPU, run=timed.receipt,
                                                    grade=result(case, timed.output))
        checkpoint("STAGE1_PROGRESS", status="CHECKPOINT", rows=rows, doubled=doubled)
    count = sum(row["native_truth_completion"] and row["support_excess"] > 0 for row in rows.values())
    checkpoint("STAGE1", status="PASS" if count >= 3 else "FAIL", coverage_fault_count=count,
               fault="Full-body bank coverage promotes over-width extra rows before the legal 12-card bound is applied",
               meter_source=pin(source), meter_binary=pin(METER), rows=rows, doubled=doubled,
               cpu_s=round(old.receipt["cpu_s"] +
                   sum(row["truth_audit"]["cpu_s"] + row["meter"]["run"]["cpu_s"]
                       for row in rows.values()), 6))


if __name__ == "__main__":
    diagnose()
