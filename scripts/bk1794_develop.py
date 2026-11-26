"""Audit the bank rejector and measure gate performance on opened 1789 decks."""
from collections import Counter
import csv
from itertools import combinations, permutations, product
from statistics import median
import sys
from time import process_time

from bk1794_replay import ARCHIVE, OUT, WORK, begin, setup
from bk1794_prefix import Budget, Histories, classify, complete_reset, test_window
from fm1577_common import encrypt
from ft1578_runtime import awake, read, verify, write
from jl1778_outer import reset_contradiction
from js1789_audit import fill
import ho1783_run as handoff
import js1789_run as joint
import jr1787_stage0 as repair


SETTINGS = dict(window=8, horizon=12, cap=0.74, learned=12, exact_moves=4)
MIN_REJECT = 0.90
MAX_MEDIAN_CPU = 5.0


def lawful(n):
    for row in permutations(range(n)):
        support = [i for i, j in enumerate(row) if i != j]
        if len(support) in (0, 3) or (len(support) == 4 and all(row[row[i]] == i for i in support)):
            yield row


def toy_oracle(deadline):
    """Exhaust all paired messages of three observations on a four-card deck."""
    n = 4
    alphabet = [0, 1]
    text = [[1, 1, 0], [0, 1, 1]]
    rows = tuple(lawful(n))
    identity = tuple(range(n))
    outcomes = Counter()
    one_move_pairs = []
    for i, j in combinations(range(6), 2):
        m, t = divmod(i, 3)
        k, u = divmod(j, 3)
        common = min(t, u) if m == k else 0
        moves = sum(x != 0 for x in text[m][common:t] + text[k][common:u])
        if moves <= 1:
            one_move_pairs.append((i, j))

    def pair_pattern(cipher):
        return tuple(cipher[i] == cipher[j] for i, j in one_move_pairs)

    one_move_misses = 0
    for offset in (0, 1):
        sites = [(offset + i) % n for i in (0, 2)]
        valid = set()
        local = set()
        for row in rows:
            a, b = encrypt(text, identity, (identity, row), sites)
            local.add(pair_pattern(a + b))
        for q in permutations(identity):
            for row in rows:
                cipher = encrypt(text, q, (identity, row), sites)
                valid.add(tuple(cipher[0] + cipher[1]))
        for observed in product(range(n), repeat=6):
            if awake() >= deadline:
                raise TimeoutError("Stage 1 awake deadline during the exhaustive oracle")
            packet = dict(n=n, a=len(alphabet), crib=text, ciphertext=[observed[:3], observed[3:]])
            sat, candidate = test_window(packet, sites, n, window=3, cpu=1.0)
            assert sat == (observed in valid), (sites, observed, sat)
            if sat:
                reset, _ = complete_reset(Histories(packet), candidate, sites, n)
                assert reset is not None
            rejector = classify(packet, sites, window=2, horizon=6, cap=1.0)
            assert rejector["status"] == ("CONSISTENT" if sat else "REJECTED"), (sites, observed, rejector)
            outcomes["sat" if sat else "unsat"] += 1
            one_move_misses += not sat and pair_pattern(observed) in local
    assert one_move_misses
    return dict(cards=n, legal_rows=len(rows), verdicts=dict(outcomes), messages=2, moves_spanned=2,
                infeasible_but_one_move_consistent=one_move_misses)


def audit_two_rows(deadline):
    # All legal rows on six cards, including all distinct placements and
    # orientations. Compare reset-label partitions independent of the SAT code.
    n = 6
    sites = [0, 2, 4]
    identity = tuple(range(n))
    words = [[1, 2, 1, 0], [2, 1, 2, 0]]
    rows = tuple(lawful(n))

    def pattern(cipher):
        first = {}
        return tuple(first.setdefault(x, len(first)) for x in cipher)

    possible = {}
    for row_a, row_b in product(rows, repeat=2):
        if awake() >= deadline:
            raise TimeoutError("Stage 1 awake deadline during the two-row oracle")
        a, b = encrypt(words, identity, (identity, row_a, row_b), sites)
        compact_cipher = pattern(a + b)
        possible.setdefault(compact_cipher, (a, b))
    # All 8-observation glyph partitions, with no more than six distinct cards.
    patterns = [(0,)]
    for _ in range(7):
        patterns = [key + (x,) for key in patterns for x in range(min(n, max(key) + 2))]
    outcomes = Counter()
    for key in patterns:
        if awake() >= deadline:
            raise TimeoutError("Stage 1 awake deadline during the two-row oracle")
        packet = dict(n=n, a=len(sites), crib=words, ciphertext=[key[:4], key[4:]])
        found, candidate = test_window(packet, sites, n, window=4, cpu=1.0)
        assert found == (key in possible), (key, found)
        if found:
            assert complete_reset(Histories(packet), candidate, sites, n)[0] is not None
        outcomes["sat" if found else "unsat"] += 1
    return dict(cards=n, row_pairs=len(rows)**2, verdicts=dict(outcomes))


def compact(verdict):
    return {label: value for label, value in verdict.items() if label not in ("rows", "reset")}


def verify_witness(packet, bank, verdict):
    assert verdict["status"] == "CONSISTENT"
    q, rows, n = verdict["reset"], verdict["rows"], packet.get("n", 83)
    identity = list(range(n))
    assert sorted(q) == identity
    assert rows[0] == identity and len(rows) == len(bank)
    for row in rows:
        moved = [i for i, j in enumerate(row) if i != j]
        assert sorted(row) == identity
        assert len(moved) in (0, 3) or (len(moved) == 4 and all(row[row[i]] == i for i in moved))
    assert encrypt(packet["crib"], q, rows, bank) == packet["ciphertext"]
    return dict(q=q, T=rows, sites=bank)


def soundness():
    rule, _ = repair.frozen()
    practice, books = handoff.practice(rule["books"])
    output = {}
    for lang in ("en", "fi"):
        for index in range(15):
            handoff.require_time()
            tag = f"bk1794-true-{lang}-{index:02}"
            packet, _, draw = handoff.plants.draw(practice, books[lang], "L1249", "no-adjacent", tag)
            supplied = joint.prefix(packet, handoff.CUTS) | {"n": 83}
            assert sum(map(len, supplied["crib"])) == 840
            result = classify(supplied, packet["sites"], **SETTINGS)
            if result["status"] == "CONSISTENT":
                verify_witness(supplied, packet["sites"], result)
            output[tag] = compact(result) | {"draw": draw}
            write(OUT / "SOUNDNESS.json", output)
            assert result["status"] != "REJECTED", (tag, compact(result))
    return Counter(row["status"] for row in output.values())


def power():
    development = read(ARCHIVE / "DEVELOPMENT.json")["cases"]
    records, timings, witnesses = [], [], {}
    fields = ("case", "rank", "score_delta", "earliest_changed_observation", "status",
              "cpu_seconds", "phase", "rounds", "window_sat", "longest_learned_path")
    with (OUT / "POWER.csv").open("w", newline="") as stream:
        report = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        report.writeheader()
        for tag in joint.archived_cases():
            handoff.require_time()
            meta = development[tag]
            packet = joint.packet_for(tag)
            supplied = joint.prefix(packet, handoff.CUTS) | {"n": 83}
            target = WORK / "workers" / f"{tag}.banks.json"
            verify(meta["bank_list"]["output"], target)
            data = read(target)
            assert data["used"] == meta["used"] and data["anchor"] == meta["anchor"]
            short = tuple(Histories(supplied).short_pairs(SETTINGS["horizon"]))
            actual = joint.rotated(packet, data["anchor"])
            case_count = Counter()
            for rank, (vector, _, _, score) in enumerate(data["banks"], 1):
                if score < meta["truth_score"] - joint.TOL:
                    break
                bank = fill(vector, data["used"], packet["a"])
                differs_in_prefix = vector != meta["true_used_sites"]
                first_changed = min((i + 1 for line in supplied["crib"]
                                     for i, x in enumerate(line) if bank[x] != actual[x]), default=None)
                assert differs_in_prefix == (first_changed is not None)
                if not differs_in_prefix and all(bank[x] == actual[x] for msg in packet["crib"] for x in msg):
                    continue
                handoff.require_time()
                result = classify(supplied, bank, **SETTINGS, short=short)
                cpu = result["cpu_seconds"]
                if result["status"] == "CONSISTENT":
                    witnesses[f"{tag}:{rank}"] = verify_witness(supplied, bank, result)
                    write(WORK / "prefix_witnesses.json", witnesses)
                record = dict(case=tag, rank=rank, score_delta=score-meta["truth_score"],
                              prefix_sites_differ=differs_in_prefix, earliest_changed_observation=first_changed,
                              **compact(result))
                records.append(record)
                report.writerow(record | {"cpu_seconds": f"{cpu:.6f}",
                                          "score_delta": f"{score-meta['truth_score']:.10f}"})
                timings.append(cpu)
                case_count[result["status"]] += 1
                if len(records) % 64 == 0:
                    stream.flush()
                    write(WORK / "progress.json", dict(case=tag, rank=rank, tested=len(records),
                                                       cpu=sum(timings), split=dict(case_count)))
            stream.flush()
            print(tag, case_count, flush=True)
    total = Counter(row["status"] for row in records)
    distinct = [row for row in records if row["prefix_sites_differ"]]
    totals_distinct = Counter(row["status"] for row in distinct)
    earliest = [row["earliest_changed_observation"] for row in distinct]
    middle = median(timings)
    result = dict(total=len(records), split=dict(total), distinct_prefix_split=dict(totals_distinct),
                  suffix_only=len(records)-len(distinct),
                  earliest_changed_observation=dict(min=min(earliest), median=median(earliest), max=max(earliest),
                                                    beyond_opening=sum(t > SETTINGS["window"] for t in earliest)),
                  median_cpu=middle, max_cpu=max(timings), cpu_total=sum(timings),
                  gate=total["REJECTED"] / len(records) >= MIN_REJECT and middle <= MAX_MEDIAN_CPU)
    return result, records


def control():
    # These 1789 development shuffles contradict the common reset under any
    # bank. Validate the independent structural witness and the SAT verdict.
    out = {}
    for tag in ("shuffle-en", "shuffle-fi"):
        packet = joint.packet_for(tag)
        supplied = joint.prefix(packet, handoff.CUTS) | {"n": 83}
        contradiction = reset_contradiction(supplied)
        assert contradiction
        archived = read(ARCHIVE / "DEVELOPMENT_SHUFFLES.json")["cases"][tag]["bank_list"]["output"]
        target = WORK / "workers" / f"{tag}.banks.json"
        verify(archived, target)
        data = read(target)
        bank = fill(data["banks"][0][0], data["used"], packet["a"])
        result = classify(supplied, bank, **SETTINGS)
        assert result["status"] == "REJECTED", result
        out[tag] = compact(result) | {"reset_witness": contradiction}
    return out


def probe_window(supplied, bank, cut, cpu):
    started = process_time()
    try:
        feasible, candidate = test_window(supplied, bank, 83, cut, cpu=cpu)
        decision = "SAT" if feasible else "UNSAT"
        if feasible:
            part = {field: [seq[:cut] for seq in supplied[field]]
                    for field in ("crib", "ciphertext")}
            assert complete_reset(Histories(part), candidate, bank, 83)[0] is not None
    except Budget:
        decision = "CAP"
    return dict(status=decision, cpu_seconds=process_time() - started)


def window_diagnostics(records):
    """On gate failure, measure exact opening lengths on the leading wrong banks."""
    probes = {}
    selected = {}
    for row in records:
        if row["prefix_sites_differ"]:
            selected.setdefault(row["case"], row)
    for tag, row in selected.items():
        handoff.require_time()
        packet = joint.packet_for(tag)
        supplied = joint.prefix(packet, handoff.CUTS) | {"n": 83}
        ranks = read(WORK / "workers" / f"{tag}.banks.json")
        bank = fill(ranks["banks"][row["rank"] - 1][0], ranks["used"], packet["a"])
        openings = {}
        for cut in (8, 16, 32, 64, max(handoff.CUTS)):
            handoff.require_time()
            openings[str(cut)] = probe_window(supplied, bank, cut, 8.0)
            if openings[str(cut)]["status"] == "UNSAT":
                break
        probes[tag] = dict(rank=row["rank"], power=row["status"], openings=openings)
        if row["status"] == "CAPPED":
            handoff.require_time()
            result = classify(supplied, bank, **(SETTINGS | {"cap": 60.0}))
            if result["status"] == "CONSISTENT":
                witness = verify_witness(supplied, bank, result)
                write(WORK / "workers" / f"{tag}.diagnostic.witness.json", witness)
            probes[tag]["extended_same_rule"] = compact(result)
        write(OUT / "WINDOWS.json", probes)
    return probes


def bracket_openings():
    """Refine the opening-length lower bound after the heavy bank pilot."""
    prior = read(OUT / "STAGE1.json")
    assert prior["status"] == "POWER_STOP" and prior.get("window_probes") == 10
    deadline = read(OUT / "STAGE1_START.json")["deadline_awake"]
    setup(deadline)
    probes = {}
    handoff.require_time(240)
    handoff.checkpoint("BRACKETS_START", status="RUNNING", per_cut_cpu=4.0, cuts=[9, 10, 12, 14, 15])
    for tag, old in read(OUT / "WINDOWS.json").items():
        packet = joint.packet_for(tag)
        supplied = joint.prefix(packet, handoff.CUTS) | {"n": 83}
        ranks = read(WORK / "workers" / f"{tag}.banks.json")
        bank = fill(ranks["banks"][old["rank"] - 1][0], ranks["used"], packet["a"])
        openings = {}
        for cut in (9, 10, 12, 14, 15):
            handoff.require_time()
            openings[str(cut)] = probe_window(supplied, bank, cut, 4.0)
            if openings[str(cut)]["status"] == "UNSAT":
                break
        probes[tag] = openings
        write(OUT / "BRACKETS.json", probes)
    handoff.checkpoint("BRACKETS_DONE", status="COMPLETE", banks=len(probes))


def run():
    assert read(OUT / "STAGE0.json")["status"] == "PASS", "Preflight must match every list"
    deadline = begin(1)
    setup(deadline)
    truth = soundness()
    toy = dict(four_cards=toy_oracle(deadline), six_cards=audit_two_rows(deadline))
    write(OUT / "ORACLE.json", toy)
    nulls = control()
    write(OUT / "CONTROLS.json", nulls)
    result, records = power()
    fields = dict(soundness=dict(truth), toy=toy, settings=SETTINGS, controls=nulls, **result)
    handoff.checkpoint("STAGE1", status="PASS" if result["gate"] else "POWER_STOP", **fields)
    if not result["gate"]:
        probes = window_diagnostics(records)
        handoff.checkpoint("STAGE1", status="POWER_STOP", window_probes=len(probes), **fields)


if __name__ == "__main__":
    if sys.argv[1:] == ["bracket"]:
        bracket_openings()
    else:
        assert len(sys.argv) == 1
        run()
