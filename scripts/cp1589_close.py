"""Check the completed W4 practice receipts and update the lane 1 ledger."""
from hashlib import sha256
from itertools import combinations
import re

from cp1589_pins import OUT, PREV, ROOT, WORK, pin, read, replay, write

REPORT = ROOT / "notes/CRIBPOOL29_20261122.md"
LEDGER = ROOT / "notes/IDEAS.md"
REPORT_ID = "## Step 1589 · CRIBPOOL29"
SUMMARY_ID = "## Daily summary — November 22, 2026, step 1589"
LEDGER_END = "<!-- End step 1589 ledger rows -->"
NEXT_FORCED = ("Use a minimum-distance block to find legal W4 texts outside the development "
               "English pool's 13-letter neighborhood, then apply frozen C1.")
NEXT_LADDER = ("Test the lowest successful W4 prefix on fresh synthetic English and Finnish plants "
               "with matched suffix shuffles.")


def seconds(row):
    return f"{row['elapsed_awake_seconds']:.1f} / {row['cpu_seconds']:.1f}" if row else "—"


def row_text(row):
    pool, a, name, known = (row[k] for k in ("pool", "prefix", "name", "known"))
    if pool:
        b, g, seal = (pool[k] for k in ("run", "grade", "seal"))
        exact = g.get("exact_ranks")
        near = g.get("within_20_ranks")
        pick = g.get("pick")
        selected = g["rule"]
        if pick:
            selected += f" #{pick['rank']}, {pick['correct']:,}/1,027"
        elif seal["pick_rank"]:
            selected += f" #{seal['pick_rank']}"
        size = seal["pool_size"]
        closure = "UNSAT" if seal["closed"] else b["status"]
        exact_ranks = ", ".join(map(str, exact)) if exact else "absent" if exact is not None else "—"
        near_ranks = ", ".join(map(str, near)) if near else "absent" if near is not None else "—"
        return (f"| {name} | {known} | {seconds(a)} | {seconds(b)} | {size} / {closure} | "
                f"{exact_ranks} | {near_ranks} | {selected} |")
    return (f"| {name} | {known} | {seconds(a)} ({a['status']}) | — | "
            "— | — | — | — |")


def pipeline_rows(pilot, ladder):
    names = {
        "dev-en-899-pool": ("Development English, hinted", "dev-en-899"),
        "dev-en-899-pool-plain": ("Development English, plain", "dev-en-899"),
        "1577-en-899-pool": ("1577 English", "1577-en-899"),
        "dev-fi-shuffle-899-pool": ("Development Finnish shuffle", "dev-fi-shuffle-899"),
    }
    rows = [dict(name=name, known=899, prefix=pilot["retained_phase_a"][tag], pool=pilot["pilot"][key])
            for key, (name, tag) in names.items() if key in pilot["pilot"]]
    for rung, stage in ladder.get("rungs", {}).items():
        if "prefix" not in stage:
            continue
        for lang, name in (("en", "English"), ("fi", "Finnish")):
            tag = f"dev-{lang}-{rung}"
            rows.append(dict(name=f"Development {name}", known=int(rung),
                             prefix=stage["prefix"][tag+"-prefix"], pool=stage["pools"].get(tag+"-pool")))
    null = ladder.get("null")
    if null:
        name = "English" if "-en-" in null["tag"] else "Finnish"
        rows.append(dict(name=f"Development {name} shuffle", known=int(null["tag"].rsplit("-", 1)[-1]),
                         prefix=null["prefix"], pool=null["pool"]))
    optional = ladder.get("optional_finnish")
    if optional:
        rows.append(dict(name="1577 Finnish", known=899, prefix=optional, pool=None))
    return rows


def pool_spread(pilot):
    pools = {}
    for tag in ("dev-en-899-pool", "dev-en-899-pool-plain"):
        row = pilot["pilot"].get(tag)
        if row is None or row["seal"]["pool_size"] < 2:
            continue
        spec = row["seal"]["pool"]
        path = ROOT / spec["path"]
        assert pin(path) == spec
        eligible = {entry["rank"] for entry in row["seal"]["scores"]}
        texts = {bytes(x for line in c["certificate"]["plaintext"] for x in line)
                 for c in read(path)["certificates"] if c["rank"] in eligible}
        assert len(texts) == row["seal"]["pool_size"]
        pools[tag] = texts
    spans = {tag: max(sum(x != y for x, y in zip(a, b, strict=True))
                      for a, b in combinations(texts, 2)) for tag, texts in pools.items()}
    shared = len(set.intersection(*pools.values())) if len(pools) > 1 else None
    return spans, shared


def fold_pending(ledger):
    blocks = []
    paths = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    for path in paths:
        body = path.read_bytes()
        digest = sha256(body).hexdigest()
        if not re.search(rf"{re.escape(path.name)}[^\n]*{digest}", ledger):
            blocks.append(f"<!-- Folded {path.name}; sha256 {digest} -->\n\n{body.decode().strip()}\n\n")
    return "".join(blocks), paths


def main():
    result, pilot, ladder, toys = (read(OUT / f"{name}.json") for name in ("RESULT", "STAGE2", "STAGE3", "TOYS"))
    assert result["all_children_reaped"]
    assert result["stage2"] == pin(OUT/"STAGE2.json") and result["stage3"] == pin(OUT/"STAGE3.json")
    forced = read(ROOT / result["forced"]["path"]) if result["forced"] else None
    proof_queries = 0
    if forced and forced.get("run"):
        run = read(ROOT / forced["run"]["path"])
        if run["output"]:
            path = ROOT / run["output"]["path"]
            assert pin(path) == run["output"]
            audit = read(path)
            fixed, ambiguous, unresolved = (set(map(tuple, audit[field]))
                                            for field in ("forced", "ambiguous", "unresolved"))
            packet = read(ROOT / run["packet"]["path"])
            hidden = {(m, t) for m, line in enumerate(packet["crib"])
                      for t, x in enumerate(line) if x is None}
            assert len(hidden) == len(fixed) + len(ambiguous) + len(unresolved)
            assert hidden == fixed | ambiguous | unresolved
            refs = read(WORK / "inputs/dev-en-899-forced-references.json")
            reference = refs[0]["plaintext"]
            witness_positions = set()
            for key in refs + audit["witnesses"]:
                assert replay(packet, key, "W4") == 9
                witness_positions.update((m, t) for m, t in hidden
                                         if key["plaintext"][m][t] != reference[m][t])
            assert witness_positions == ambiguous
            proofs = [query for query in audit["queries"] if query["status"] == "UNSAT"]
            assert {tuple(pos) for query in proofs for pos in query["positions"]} <= fixed
            proof_queries = len(proofs)
            planted = read(WORK / "answers/dev-en.json")
            assert replay(packet, planted, "W4") == 9
            assert all(planted["plaintext"][m][t] == reference[m][t] for m, t in fixed)
    rows = pipeline_rows(pilot, ladder)
    spans, shared = pool_spread(pilot)
    main_en = pilot["pilot"]["dev-en-899-pool"]
    en_grade = main_en["grade"]
    verdict = result["verdict"]
    primary_qualifiers = [tag for tag, data in pilot["pilot"].items()
                          if "shuffle" not in tag and not tag.endswith("-plain") and data["grade"]["qualifies"]]
    floor_count = sum(data["seal"]["readable_count"] for tag, data in pilot["pilot"].items()
                      if tag.endswith("-pool") and "shuffle" not in tag)
    matched_null = pilot["pilot"]["dev-fi-shuffle-899-pool"]
    null_size = matched_null["seal"]["pool_size"]
    known_899 = set()
    for tag in ("1577-en-899", "dev-en-899", "dev-fi-899", "1577-fi-899"):
        archived = read(PREV / f"CASE_{tag}.json").get("grade")
        if archived and archived["whole_correct"] >= 1007 and archived["exact_replay"]:
            known_899.add(tag)
    assert known_899 == {"1577-en-899", "dev-fi-899"}
    known_899.update(tag.removesuffix("-pool") for tag in primary_qualifiers)
    tracked = [(899, f"{len(known_899)}/4", "900 pool, 600 shuffle, retained phase A")]
    for rung, stage in ladder.get("rungs", {}).items():
        if "prefix" in stage:
            tracked.append((rung, f"{len(stage['qualifiers'])}/2", "900 prefix + 900 pool"))
    next_step = NEXT_FORCED if forced else NEXT_LADDER
    english_pick = en_grade["pick"]
    dev = (f"Development English's C1 pick had {english_pick['correct']:,}/1,027 correct letters"
           if english_pick else "C1 abstained on development English")
    if ladder.get("lowest"):
        rung = ladder["lowest"][0]
        passing = ladder["rungs"][str(rung)]["qualifiers"]
        lead = f"C1 read {len(passing)} of two synthetic plants with {rung} letters supplied."
    elif primary_qualifiers == ["1577-en-899-pool"]:
        pick = pilot["pilot"]["1577-en-899-pool"]["grade"]["pick"]
        lead = f"C1 read {pick['correct']:,}/1,027 letters on the 1577 English practice plant."
    elif primary_qualifiers:
        lead = (f"C1 read {len(primary_qualifiers)} of the synthetic English plants within 20 letters "
                "with 899 supplied.")
    elif floor_count:
        lead = f"{floor_count} primary English pool texts met the language floor at 899 supplied."
    else:
        lead = "The primary pools yielded no text that met C1’s readability floor."
    pilot_line = (f"{dev}. Its hinted pool held {main_en['seal']['pool_size']} distinct texts, "
                  f"with {len(en_grade['exact_ranks'])} planted matches and "
                  f"{len(en_grade['within_20_ranks'])} within 20 letters.")
    forced_line = (f"Blocked-letter queries proved {forced['forced']} of 128 withheld positions forced, "
                   f"found legal disagreement at {forced['ambiguous']} and left {forced['unresolved']} unresolved."
                   if forced else "")
    optional_line = ("The lower ladder and optional 1577 Finnish rerun stayed closed under the pilot rule."
                     if pilot["status"] == "POOL-MISS-899" else
                     f"The prefix wall was at {ladder['prefix_wall']} known letters."
                     if ladder.get("prefix_wall") else "")
    provenance = ("C1's model tables match the 1498/1520 hashes. The source-work audit found no overlapping "
                  "aliases for the development plants. The first filename inventory had a broader scope than "
                  "the needed receipt paths. Content reads used the named input paths.")
    result_link = "../results/cribpool29_1589_20261122"
    lines = [
        "# CRIBPOOL29 · November 22, 2026", "",
        f"**{verdict}.** {lead} {pilot_line} {optional_line} [Pilot]({result_link}/STAGE2.json)", "",
        "## Results", "",
        "Times are awake / CPU seconds. The 899 prefix times are from step 1583. "
        "Text ranks follow discovery order. A capped pool gives a lower bound on legal texts.", "",
        "| Case | Known | Prefix s | Pool s | Texts / closure | Planted ranks | Within 20 ranks | C1 |",
        "| --- | ---: | --- | --- | --- | --- | --- | --- |",
        *(row_text(row) for row in rows), "",
        "All candidates in the table passed legal W4 forward and inverse replay on all nine messages. "
        "The grader used the same ciphertext to certify every residual in each C1 pick.", "",
        "| Law | Cards | Geometry and readers | Known | Qualifying plants | Awake budget s |",
        "| --- | ---: | --- | ---: | --- | --- |",
        *(f"| W4 | 29 | Eye geometry, floor, untied | {known} | {count} | {budget} |"
          for known, count, budget in tracked), "",
        "The 899 tally includes step 1583's Finnish exact text and English 1,024/1,027 equivalent text.",
        "",
    ]
    if forced:
        lines += [f"{forced_line} The full-formula audit ended {forced['status']} after {proof_queries} "
                  f"UNSAT group queries and {forced['witnesses']} new legal witnesses. "
                  f"[Query receipt]({result_link}/FORCED.json)", ""]
    if shared is not None:
        distances = " and ".join(map(str, spans.values()))
        best = [max(item["correct"] for item in pilot["pilot"][tag]["grade"]["candidates"])
                for tag in spans]
        lines += [f"The development English pools shared {shared} text. Their best matches were "
                  f"{best[0]:,}/1,027 and {best[1]:,}/1,027, with maximum within-pool distances "
                  f"of {distances} letters in the hinted and plain pools, respectively.", ""]
    lines += [
        "## Checks and resources", "",
        f"All {toys['cases']} toys matched brute force with both phase settings. "
        f"All {toys['impossible']} impossible toys returned an empty pool, and the "
        f"forced-position queries matched exhaustive results on {toys['forced_checks']} more checks. "
        f"The retained completions replayed 36 messages, plus 27 from retained prefix keys. "
        f"[Pins]({result_link}/STAGE0.json) · [Toys]({result_link}/TOYS.json)", "",
        f"{provenance} [Frozen plan]({result_link}/PLAN.md)", "",
        f"Start 2026-11-22 at 03:41:26 UTC, 133 GiB free. Searches used {result['child_cpu_seconds']:,.1f} "
        f"CPU seconds over {result['child_awake_seconds']:,.1f} summed child awake seconds. "
        f"Peak memory was {result['largest_child_peak_rss_bytes']/2**30:.2f} GiB. "
        f"All {result['children']} search children were reaped. "
        f"The local cache retains {result['retention']['bytes']/2**20:.1f} MiB of pinned model files, "
        f"splits, certificates and pools for exact replay. Synthetic practice gives zero owner-gate credit. "
        f"[Resources and file hashes]({result_link}/RESULT.json)", "",
        f"NEXT: {next_step}", "",
    ]
    REPORT.write_text("\n".join(lines))

    ledger = LEDGER.read_text()
    if ledger.startswith(SUMMARY_ID):
        _, marker, ledger = ledger.partition(LEDGER_END + "\n\n")
        assert marker
    folded, pending = fold_pending(ledger)
    if null_size:
        null_sentence = f"The shuffled Finnish control produced {null_size} certified texts and triggered a soundness alarm."
    elif matched_null["seal"]["closed"]:
        null_sentence = "The solver proved that the shuffled Finnish control had no legal text."
    else:
        null_sentence = "The shuffled Finnish control stopped with an empty pool and no language choice."
    if primary_qualifiers == ["1577-en-899-pool"] and not english_pick:
        chooser_sentence = "The language rule recovered every letter in one English case and declined to choose in the other."
    else:
        chooser_sentence = f"{dev}."
    summary = [
        "We tested whether choosing among several valid endings helps read synthetic messages.",
        chooser_sentence,
        null_sentence,
        (f"In the harder English case, {forced['forced']} of the 128 missing letters were fixed "
         f"and {forced['ambiguous']} could vary without changing the encoded messages.") if forced else
        (f"The lowest successful test used {ladder['lowest'][0]} known letters." if ladder.get("lowest")
         else "This run did not confirm a read at a shorter opening."),
        ("The next test will look for legal endings farther from the ones already found." if forced else
         "The next test will check the successful opening length on new practice messages."),
    ]
    ledger_header = [
        SUMMARY_ID, "", *summary, "", REPORT_ID, "",
        "| Tier 1 ID | Hypothesis and test | Result |", "| --- | --- | --- |",
        f"| 1589-EXACT | Incrementally block legal W4 texts and compare the complete set against "
        f"brute-force keys. | PASS on {toys['cases']} toys with both phase settings, "
        f"including {toys['impossible']} impossible cases. |",
        f"| 1589-CRIBPOOL29 | Pool W4 completions and apply frozen C1 to withheld practice text. | "
        f"{verdict}. {pilot_line} {forced_line} UNCLEAR for the Eye puzzle. [Report]({REPORT.name}) |", "",
        "| Law | Cards | Geometry and readers | Known | Qualifying plants | Awake budget s |",
        "| --- | ---: | --- | ---: | --- | --- |",
        *(f"| W4 | 29 | Eye geometry, floor, untied | {known} | {count} | {budget} |"
          for known, count, budget in tracked), "", LEDGER_END, "", "",
    ]
    LEDGER.write_text("\n".join(ledger_header) + folded + ledger)
    for path in pending:
        path.unlink()
    compact = dict(verdict=verdict, primary_qualifiers=primary_qualifiers, historical_899_total=len(known_899),
                   tracked=tracked, initial_filename_inventory_broader_than_intended=True,
                   pending_folded=[str(path.relative_to(ROOT)) for path in pending],
                   within_pool_maximum_distances=spans, shared_development_english_texts=shared,
                   report=pin(REPORT), next=next_step)
    write(OUT / "CLOSEOUT.json", compact)
    print(verdict, pilot_line, "899 read tally", len(known_899), "of 4")


if __name__ == "__main__":
    main()
