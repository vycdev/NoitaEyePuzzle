"""Independent finite checks and replay of the two known W4 misses."""

from itertools import permutations
from random import Random
from time import process_time
from unittest.mock import patch

import lw1780_data as practice
from ft1578_runtime import pin, read, write
from nj1775_model import bank
from rg1797_rows import CAP, Enumerator, build, common_held, constraints, generate
from rg1797_run import FLOOR720, OLD, OUT, ROOT, WORK, checkpoint, configure, launch, remaining, start
from se1731_panel import checked, confirm_pushed
from wl1796_panel import menu_paths

LIBRARY = WORK / "assets/rowgen.dylib"
DEV = (("opened-en0", OLD, "OPENED_PACKETS", "OPENED_INPUTS", "answers", "proposals-opened"),
       ("floor-en0", FLOOR720, "FLOOR_SEALED", "PANEL720_INPUTS",
        "answer_commitments", "proposals-720"))


def local_data(spec):
    tag, directory, commitment, inputs, answers, proposals = spec
    decision_path = directory / f"DECISION_{tag}.json"
    assert confirm_pushed(decision_path)
    assert confirm_pushed(directory / f"{commitment}.json")
    decision = read(decision_path)
    packet = checked(decision["packet"])
    answer = checked(read(directory / f"{commitment}.json")[answers][tag])
    domains = checked(read(directory / f"{inputs}.json")["inputs"][tag]["domains"])
    archive = read(ROOT / f"generated/{directory.name.rsplit('_2026', 1)[0]}/solve/{proposals}.json")
    return packet, answer, domains, decision, archive[tag]


def independent(packet, held, target, candidate):
    """Clock actual symbolic cards for a candidate, one target update per reset."""
    n, sites = packet["n"], packet["sites"]
    if sum(i != src for i, src in enumerate(candidate)) > (4 if target else 0):
        return False
    placement = set()
    for text, emitted in zip(packet["crib"], packet["ciphertext"], strict=True):
        for x, y, u, v in zip(text, text[1:], emitted, emitted[1:]):
            if x == target and y is not None and u != v and (candidate[sites[y]] + 1) % n == sites[x]:
                return False
        state = list(range(n))
        used_target = False
        for x, g in zip(text, emitted, strict=True):
            if x is None:
                break
            placement.add((state[sites[x]], g))
            if x == target and not used_target:
                row = candidate
                used_target = True
            elif x in held:
                row = held[x]
            else:
                break
            rotated = state[1:] + state[:1]
            state = [rotated[src] for src in row]
    return len(placement) == len({p for p, _ in placement}) == len({g for _, g in placement})


def finite_checks(native):
    rng = Random(17970011)
    cases = candidates = truncated_checks = 0
    for n in range(3, 9):
        a = min(3, n)
        sites = list(range(a))
        for trial in range(12):
            x = trial % a
            q = rng.sample(range(n), n)
            actual = [tuple(range(n))]
            for _ in range(1, a):
                row = list(range(n))
                loci = rng.sample(range(n), rng.randint(2, min(4, n)))
                row[loci[-1]] = loci[0]
                for old, dest in zip(loci[1:], loci):
                    row[dest] = old
                actual.append(tuple(row))
            messages, glyphs = [], []
            for _ in range(1 + trial % 4):
                text = rng.choices(range(a), k=rng.randint(3, 11))
                deck, cipher = q.copy(), []
                for y in text:
                    cipher.append(deck[sites[y]])
                    deck = deck[1:] + deck[:1]
                    deck = [deck[i] for i in actual[y]]
                cut = rng.randrange(1, len(text) + 1)
                messages.append(text[:cut] + [None] * (len(text) - cut))
                if trial % 5 == 0:
                    cipher[0] = (cipher[0] + 1) % n
                glyphs.append(cipher)
            packet = dict(n=n, a=a, sites=sites, crib=messages, ciphertext=glyphs)
            held = {y: actual[y] for y in range(a) if y != x and (trial % 2 or y == 0)}
            problem = constraints(packet, held, x)
            all_rows = tuple(permutations(range(n)))
            brute = {row for row in all_rows if independent(packet, held, x, row)}
            enumerated, record = native.list(problem)
            assert record["status"] == "COMPLETE"
            assert native.count(problem) == len(brute)
            assert brute == set(map(tuple, enumerated)) == {row for row in all_rows if problem.accepts(row)}
            tiny, detail = native.list(problem, 1)
            assert (detail["status"] == "TRUNCATED") == (len(brute) > 1)
            if tiny is None:
                assert detail["list_size_lower_bound"] == 2
                truncated_checks += 1
            cases += 1
            candidates += len(all_rows)
    return dict(tiny_cases=cases, brute_force_candidates=candidates, forced_truncations=truncated_checks)


def soundness(native):
    protocol = read(OLD / "OPENED_PROTOCOL.json")
    sources = protocol["sources"]
    model = practice.practice(sources)
    cuts720 = read(FLOOR720 / "FLOOR_PROTOCOL.json")["cuts"]
    details = []
    summary = {str(cut): dict(complete=0, truncated=0, planted_rejected=0) for cut in (600, 720)}
    seen = set()
    with patch.object(practice, "bank", lambda _, seed: bank("floor", seed)):
        for trial in range(32):
            if remaining() < 3300:
                raise TimeoutError("Development checks would consume the two-reader reserve")
            tag = ("opened-en0", "opened-fi0")[trial % 2]
            seed = (1 << 130) + 17970100 + trial
            packet, truth, _ = practice.draw(model, sources[tag], seed, cuts720)
            cipher = tuple(map(tuple, packet["ciphertext"]))
            assert cipher not in seen
            seen.add(cipher)
            for length, cuts in ((600, protocol["cuts"]), (720, cuts720)):
                cropped = packet | {"crib": [body[:c] + [None] * (len(body) - c)
                                               for body, c in zip(packet["crib"], cuts, strict=True)]}
                assert sum(sum(x is not None for x in row) for row in cropped["crib"]) == length
                held = dict(enumerate(truth["T"]))
                results = {}
                for x, planted in held.items():
                    others = {y: row for y, row in held.items() if y != x}
                    problem = constraints(cropped, others, x)
                    assert independent(cropped, others, x, planted) and problem.accepts(planted)
                    values, detail = native.list(problem)
                    assert values is None or planted in values
                    totals = summary[str(length)]
                    totals["truncated" if values is None else "complete"] += 1
                    results[x] = detail
                details.append(dict(deck=trial, source_tag=tag, seed=seed, supplied=length,
                                    complete_sizes={x: item["list_size"] for x, item in results.items()
                                                    if item["status"] == "COMPLETE"},
                                    truncated_rows=[x for x, item in results.items()
                                                    if item["status"] == "TRUNCATED"]))
    checkpoint("SOUNDNESS_BY_ROW", status="COMPLETE", deck_count=len(seen), tests=details)
    return dict(decks=len(seen), languages={"en": 16, "fi": 16}, supplied_lengths=summary)


def historical(native):
    loaded = {}
    summaries = {}
    for spec in DEV:
        tag, directory, *_ = spec
        packet_path, answer_path, domain, decision, proposals = local_data(spec)
        packet, truth = read(packet_path), read(answer_path)
        selected = read(checked(decision["selection"]["proposal"]))["T"]
        absent = read(directory / f"ORACLE_{tag}.json")
        absent = absent.get("menu", absent)["absent_from_all_menus"]
        modes = {}
        for mode in ("oracle", "all-other-selected", "common-selected"):
            by_row = {}
            for x in absent:
                if mode == "common-selected":
                    held = common_held(packet, selected, x)
                else:
                    moves = truth["T"] if mode == "oracle" else selected
                    held = {y: row for y, row in enumerate(moves) if y != x}
                problem = constraints(packet, held, x)
                rows, detail = native.list(problem)
                count_start = process_time()
                total = native.count(problem) if rows is None else len(rows)
                assert total >= detail["list_size_lower_bound"]
                accepts = problem.accepts(truth["T"][x])
                assert accepts == independent(packet, held, x, truth["T"][x])
                assert rows is None or accepts == (truth["T"][x] in rows)
                by_row[x] = dict(**detail, planted_passes_constraints=accepts,
                                 planted_listed=rows is not None and accepts, exact_domain_size=total,
                                 count_cpu_seconds=round(process_time() - count_start, 6))
            modes[mode] = dict(rows=by_row, listed=sum(row["planted_listed"] for row in by_row.values()),
                               compatible=sum(row["planted_passes_constraints"] for row in by_row.values()))
        summaries[tag] = dict(absent_rows=absent, selection_hits=decision["selection"]["hits"], modes=modes)
        loaded[tag] = (packet_path, answer_path, domain, decision, proposals)
    return loaded, summaries


def extra_menu(tag, packet_path, selection, native):
    before = process_time()
    ranked, diagnostics = generate(read(packet_path), read(checked(selection["proposal"]))["T"], native)
    destination = WORK / "solve" / f"{tag}.generated-menu.json"
    write(destination, ranked)
    checkpoint(f"MENU_{tag}", status="COMPLETE", rows=diagnostics, menu=pin(destination),
               menu_cpu_seconds=round(process_time() - before, 6), list_cap=CAP,
               complete_rows=sum(d["status"] == "COMPLETE" for d in diagnostics.values()),
               truncated_rows=[x for x, d in diagnostics.items() if d["status"] == "TRUNCATED"])
    return destination


def rerun(runner, runtime, native, item):
    packet, answer, domains, decision, proposals = item
    selection = decision["selection"]
    original = menu_paths(proposals, runner.STARTS)
    additions = extra_menu("dev-en0", packet, selection, native)
    shuffle = read(OLD / "OPENED_INPUTS.json")["inputs"]["opened-en-shuffle"]
    assert confirm_pushed(OLD / "DECISION_opened-en-shuffle.json")
    shuffle_packet = checked(shuffle["packet"])
    assert [line[:cut] for line, cut in zip(read(shuffle_packet)["ciphertext"],
                                            read(OLD / "OPENED_PROTOCOL.json")["cuts"], strict=True)] == [
        line[:cut] for line, cut in zip(read(packet)["ciphertext"],
                                       read(OLD / "OPENED_PROTOCOL.json")["cuts"], strict=True)]
    assert pin(domains)["sha256"] == shuffle["domains"]["sha256"]
    inputs = {"dev-en0": (packet, domains), "dev-en-shuffle": (shuffle_packet, checked(shuffle["domains"]))}
    decisions = {}

    def begin(tag):
        pack, root = inputs[tag]
        return (*launch(runner, tag, pack, root, selection, original, additions), pack)

    def collect(tag, job, args, timing):
        output, pack = args
        result = runner.result(job, output, timing, pack)
        decisions[tag] = result
        checkpoint(f"DECISION_{tag}", **result, packet=pin(pack), menu=pin(additions),
                   original_menus=len(original), reader_budget_cpu_seconds=runner.READER_CPU,
                   diagnostic_only=True)

    checkpoint("DEV_SEARCH_START", status="RUNNING", free_disk_bytes=runtime.free_disk(),
               original_menus=[pin(p) for p in original], generated_menu=pin(additions))
    runner.collect_parallel(inputs, begin, collect, workers=2)
    grades = {"dev-en0": runner.grade_case("dev-en0", read(packet), decisions["dev-en0"], read(answer)),
              "dev-en-shuffle": runner.grade_case("dev-en-shuffle", read(shuffle_packet),
                                                  decisions["dev-en-shuffle"])}
    return decisions, grades


def main():
    start()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    runner, runtime = configure()
    checkpoint("STAGE1_START", status="RUNNING", free_disk_bytes=runtime.free_disk())
    build(LIBRARY)
    native = Enumerator(LIBRARY)
    checkpoint("GENERATOR", status="BUILT", sources=[pin(ROOT / "scripts" / name) for name in
               ("rg1797_enum.cpp", "rg1797_rows.py")], library=pin(LIBRARY), list_cap=CAP)
    finite = finite_checks(native)
    checkpoint("SMALL_DECKS", status="PASS", **finite)
    loaded, reach = historical(native)
    checkpoint("REACH", status="COMPLETE", historical_cases=reach, list_cap=CAP)
    sound = soundness(native)
    checkpoint("SOUNDNESS", status="PASS", **sound)
    decisions, grades = rerun(runner, runtime, native, loaded["opened-en0"])
    reach_ok = reach["opened-en0"]["modes"]["common-selected"]["listed"] >= 7
    read_ok = grades["dev-en0"]["status"] == "PASS"
    shuffle_ok = grades["dev-en-shuffle"]["status"] == "SILENT"
    checkpoint("STAGE1", status="PASS" if reach_ok and read_ok and shuffle_ok else "FAIL",
               gates=dict(reach=reach_ok, read=read_ok, shuffle=shuffle_ok), grades=grades,
               reader_cpu_seconds={tag: row["reader_cpu_seconds"] for tag, row in decisions.items()},
               reach=pin(OUT / "REACH.json"), soundness=pin(OUT / "SOUNDNESS.json"))


if __name__ == "__main__":
    main()
