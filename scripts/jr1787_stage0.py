"""Replay the hand-off packets and measure the coverage of reader-site menus."""

from collections import Counter
from time import process_time
from unittest.mock import patch

from ft1578_runtime import ROOT, free_disk, pin, read, verify, write
import ho1783_run as handoff
import ho1783_stage2 as pilot
from jl1778_signal import N, Residual, legal_replacements

WORK = ROOT / "generated/jointrepair_1787"
OUT = ROOT / "results/jointrepair_1787_20261125"
PREVIOUS = ROOT / "results/handoff_1783_20261125"
ARCHIVE = ROOT / "results/layoutread_1776_20261125"
PILOT_REV = "3971757f1d31d8a82e85c638af8e34043b32f6e7"
TAGS = ("pilot-en", "pilot-fi", "en-archive")
MAX_M, MAX_K = 8, 4


def configure():
    handoff.WORK, handoff.OUT, handoff.ASSETS = WORK, OUT, WORK / "assets"
    handoff.setup()
    handoff.adapter.WORKER = ROOT / "scripts/jr1787_worker.py"
    start = handoff.clock()
    if "upstream" not in start:
        start["upstream"] = start["origin"]
        write(OUT / "START.json", start)
    handoff.ACTIVE = start["start_awake"] + start["hard_awake_seconds"] - 120
    handoff.require_time()


def frozen():
    rule = handoff.frozen_receipt(PILOT_REV, PREVIOUS / "FREEZE.json")
    builds = read(PREVIOUS / "BUILDS.json")
    confirm = read(PREVIOUS / "FREEZE_PUSH.json")
    assert confirm["freeze_commit"] == PILOT_REV
    verify(confirm["freeze"])
    handoff.verify_specs(PILOT_REV, rule["local_code"])
    assert rule["layout_revision"] == builds["layout_revision"] == handoff.LAYOUT_REV
    assert rule["reader_revision"] == builds["reader_revision"] == handoff.READER_REV
    for field in ("layout_freeze", "reader_freeze"):
        assert rule[field] == builds[field]
        verify(rule[field])
    return rule, builds


def record_draw(tag, packet, key, saved, archive=False):
    fields = ("ciphertext", "crib")
    source = WORK / "inputs" / f"{tag}.draw.json"
    write(source, {name: packet[name] for name in fields} if archive else packet)
    receipt = {"packet": verify(saved["input" if archive else "source"], source)}
    if key is not None:
        answer = source.with_suffix(".truth.json")
        write(answer, key | {"sites": packet["sites"]} if archive else key)
        receipt["answer"] = verify(saved["evaluator" if archive else "answer"], answer)
    return receipt


def check_draw(info, saved):
    for field in ("seed", "reader_seed", "key_seed", "attempts", "offsets", "stats"):
        assert info[field] == saved[field], field


def replay(rule):
    plants = handoff.plants
    saved = read(PREVIOUS / "PILOT_DRAWS.json")["cases"]
    model, books = handoff.practice(rule["books"])
    cases, receipts = {}, {}
    with patch.object(plants, "seed", pilot.seed):
        for tag, language in zip(TAGS[:2], ("en", "fi"), strict=True):
            handoff.require_time()
            packet, key, info = plants.draw(model, books[language], "L1249", "no-adjacent", tag)
            check_draw(info, saved[tag])
            seeds = rule["seeds"][tag]
            i = info["attempts"] - 1
            assert (info["seed"], info["reader_seed"], info["key_seed"]) == (
                seeds["prose"], seeds["layout"][i], seeds["key"][i])
            cases[tag] = (packet, key)
            receipts[tag] = record_draw(tag, packet, key, saved[tag])
        tag = "pilot-en-letter-shuffle"
        assert pilot.seed(tag + "/shuffle") == rule["null"]["seed"] == saved[tag]["seed"]
        packet = plants.shuffled(cases["pilot-en"][0], tag)
        receipts[tag] = record_draw(tag, packet, None, saved[tag])

    handoff.require_time()
    archive_rule = read(ARCHIVE / "PROTOCOL.json")
    archived = read(handoff.JOINT / "ARCHIVE_NEAR_PROPOSAL.json")
    tag = archived["case"]
    assert tag == "en-l1249"
    book, law, sites = archive_rule["plants"][tag]
    archive_model, archive_books = handoff.practice({book: archive_rule["public_sources"][book]})
    packet, key, info = plants.draw(archive_model, archive_books[book], law, sites, tag)
    archive_saved = read(ARCHIVE / "DRAWS.json")["cases"][tag]
    check_draw(info, archive_saved)
    tag = TAGS[2]
    cases[tag] = (packet, key)
    receipts[tag] = record_draw(tag, packet, key, archive_saved, archive=True)
    verify(archived["source_packet"], ROOT / receipts[tag]["packet"]["path"])

    handoff.require_time()
    packet, key, info = plants.draw(model, books["en"], "L1249", "no-adjacent", "jr1787-known-key")
    control = plants.physical(packet, key, "L1249")
    assert info["stats"]["doubles"] == 0
    return cases, dict(replays=receipts, fresh_round_trip=control | {"draw": info},
                       public_sources={**books, **archive_books})


def prefix(packet, cuts):
    return dict(a=packet["a"], **{
        field: [row[:cut] for row, cut in zip(packet[field], cuts, strict=True)]
        for field in ("crib", "ciphertext")
    })


def letter_candidates(residual, bank, letter, observed, anchor):
    if letter == anchor:
        return [(*residual.score(bank, letter), bank[letter])]
    other_sites = [bank[x] for x in observed if x != letter]
    trial = bank.copy()
    ranks = []
    for site in legal_replacements(other_sites, -1):
        trial[letter] = site
        ranks.append((*residual.score(trial, letter), site))
    return sorted(ranks)


def rank_rows(tag, packet, cuts):
    supplied = prefix(packet, cuts)
    count = Counter(x for row in supplied["crib"] for x in row)
    used = set(x for row in packet["crib"] for x in row)
    assert sum(count.values()) == sum(cuts)
    fitted, timing = handoff.layout_case(tag, packet, cuts)
    assert fitted and fitted["status"] == "READY", (fitted, timing)
    bank = fitted["candidates"][0]["sites"]
    anchor = fitted["anchor"]
    assert bank[anchor] == 0
    # The fitted anchor fixes the rotation for every comparison.
    true_anchor = packet["sites"][anchor]
    truth = [(site - true_anchor) % N for site in packet["sites"]]
    residual = Residual(supplied)
    rows = {}
    for letter in sorted(used):
        ranks = letter_candidates(residual, bank, letter, count, anchor)
        sites = [row[2] for row in ranks]
        delta = [ranks[1][i] - ranks[0][i] for i in range(2)] if len(ranks) > 1 else None
        # Keep the hard and soft order separate. The soft difference is only a
        # tie-break if the candidates have the same hard score gap.
        rows[letter] = dict(occurrences=count[letter], fitted_site=bank[letter], true_site=truth[letter],
                            true_rank=sites.index(truth[letter]) + 1 if truth[letter] in sites else None,
                            margin=delta, candidates=ranks)
    by_margin = sorted((x for x in count if x != anchor), key=lambda x: (*rows[x]["margin"], x))
    by_count = sorted((x for x in count if x != anchor), key=lambda x: (count[x], x))
    wrong = [x for x in rows if rows[x]["true_rank"] != 1]
    fitted_wrong = [x for x in rows if bank[x] != truth[x]]
    return dict(supplied=sum(cuts), anchor=anchor, true_anchor=true_anchor, ranker_cpu_seconds=timing["cpu_seconds"],
                timing=timing, observed_letters=len(count), fitted_wrong=fitted_wrong, local_top_wrong=wrong,
                by_margin=by_margin, by_count=by_count, rows=rows,
                lowest_margin_at_wrong_count=by_margin[:len(wrong)],
                lowest_count_at_wrong_count=by_count[:len(wrong)])


def missing_sites(result, m, k):
    uncertain = set(result["by_margin"][:m])
    return [x for x, row in result["rows"].items()
            if row["true_rank"] is None or row["true_rank"] > (k if x in uncertain else 1)]


def power(cases):
    grid = []
    for m in range(MAX_M + 1):
        for k in range(1, MAX_K + 1):
            missing = {tag: missing_sites(cases[tag]["840"], m, k) for tag in TAGS}
            grid.append(dict(m=m, k=k, missing=missing, covered=sum(not sites for sites in missing.values())))
    passes = [entry for entry in grid if entry["covered"] >= 2]
    return dict(grid=grid, best_coverage=max(entry["covered"] for entry in grid),
                selected=min(passes, key=lambda row: (row["k"] ** row["m"], row["m"], row["k"]), default=None))


def run():
    configure()
    if not (OUT / "STAGE0_START.json").exists():
        handoff.checkpoint("STAGE0_START", status="RUNNING", free_bytes=free_disk())
    rule, expected_builds = frozen()
    try:
        cases, restored = replay(rule)
    except (AssertionError, OSError, ValueError) as error:
        handoff.checkpoint("STAGE0", status="REPLAY_FAILED", error=repr(error))
        raise
    handoff.checkpoint("REPLAYS", status="MATCH", **restored)
    built = handoff.build()
    for name, expected in expected_builds["reader"]["native"].items():
        verify(expected["actual"], ROOT / built["reader"]["native"][name]["actual"]["path"])
    handoff.checkpoint("BUILDS", status="MATCH", upstream=pin(PREVIOUS / "BUILDS.json"),
                       freeze=pin(PREVIOUS / "FREEZE.json"), rebuilt=built)

    results = {}
    for tag, (packet, _) in cases.items():
        results[tag] = {}
        for cuts in (handoff.CUTS, tuple(map(len, packet["crib"]))):
            handoff.require_time()
            start = process_time()
            row = rank_rows(f"{tag}-{sum(cuts)}", packet, cuts)
            row["controller_cpu_seconds"] = process_time() - start
            results[tag][str(sum(cuts))] = row
            print(tag, sum(cuts), "ranker CPU", row["ranker_cpu_seconds"],
                  "fitted wrong", row["fitted_wrong"], "local wrong", row["local_top_wrong"], flush=True)
    scan = power(results)
    handoff.checkpoint("STAGE0", status="READY" if scan["selected"] else "POWER_STOP",
                       case_ranks=results, power=scan)


if __name__ == "__main__":
    run()
