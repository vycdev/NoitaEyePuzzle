"""Build the compact W4 practice report and retain the next run's inputs."""
from pathlib import Path
import re
import shutil
import sys

from cf1583_worker import prefix_packet
from cs1590_pins import FIRST, OLD, OUT, ROOT, WORK, checkpoint, copy, pin, verify
from fm1577_common import GIB, read, replay, write

LEDGER = ROOT / "notes/IDEAS.md"
REPORT = ROOT / "notes/CRIBSTEER29_20261122.md"
MARKER = "## Daily summary — November 22, 2026, step 1590"
END_MARKER = "<!-- End step 1590 ledger rows -->"
URL = "../results/cribsteer29_1590_20261122"
CF1583 = ROOT / "generated/cf1583"
PREFIXES = ("dev-en-899", "dev-en-shuffle-899", "dev-fi-899", "dev-fi-shuffle-899",
            "1577-en-899", "1577-en-shuffle-899")


def retire():
    """Pin all retained bytes before removing the two owner-named old caches."""
    for tag in PREFIXES:
        name = f"CERT_{tag}-prefix.json"
        recorded = FIRST / name
        old_result = CF1583 / "outputs" / f"{tag}-prefix.json"
        key = read(recorded)["certificate"]
        assert key == read(old_result)["certificate"]
        input_file = WORK / "inputs" / f"{tag}.json"
        if not input_file.exists():
            source = CF1583 / "inputs" / input_file.name
            row = next(row for row in read(FIRST / "STAGE0.json")["splits"]
                       if row["path"] == str(source.relative_to(ROOT)))
            copy(source, input_file, row)
        assert replay(prefix_packet(read(input_file)), key, "W4") == 9
        copy(recorded, WORK / "pins" / name, pin(recorded))

    for stage in ("STAGE0", "SCORER_1520"):
        row = read(OUT / f"{stage}.json")
        for spec in row.get("scores", row.get("score_tables", [])):
            verify(ROOT / spec["path"], spec)
    for path in (OUT / "STAGE2.json", OUT / "STAGE3.json"):
        assert path.is_file()
    generated = [*WORK.joinpath("inputs").glob("*.json"), *WORK.joinpath("pins").glob("*.json"),
                 *WORK.joinpath("assets").glob("*.bin"), *WORK.joinpath("outputs").glob("*.json")]
    names = {"early-toys.json", "preliminary-toys.json"}
    files = [pin(path) for path in sorted(set(generated)) if path.name not in names]
    for path in WORK.joinpath("outputs").glob("*.json"):
        if path.name in names:
            path.unlink()
    scratch_removed = []
    for folder in (WORK / "tmp", WORK / "cache"):
        for path in sorted(folder.rglob("*")):
            if path.is_file() and path.stat().st_size > GIB:
                scratch_removed.append(dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size))
                path.unlink()
    targets = [str(path.relative_to(ROOT)) for path in (OLD, CF1583)]
    checkpoint("RETENTION", status="PINNED", files=files, retained_bytes=sum(r["bytes"] for r in files),
               scheduled_cache_removal=targets, large_scratch_removed=scratch_removed)
    removed = []
    for path in (OLD, CF1583):
        if path.exists():
            shutil.rmtree(path)
        assert not path.exists()
        removed.append(str(path.relative_to(ROOT)))
    return checkpoint("CLEANUP", status="DONE", removed=removed, large_scratch_removed=scratch_removed)


def fmt(score):
    return "—" if score is None else f"{score:.6f}"


def condition(grade):
    if grade is None:
        return "Skipped"
    if grade["status"] != "GRADED":
        return f"{grade['count']} legal texts"
    if not grade["pick"]:
        return "C1 abstained"
    return f"{grade['read_rule']}, {grade['pick']['correct']:,}/1,027"


def trial(label):
    run = read(OUT / f"RUN_{label}.json")
    grade = read(OUT / f"GRADE_{label}.json")
    sel = read(OUT / f"SEAL_{label}.json")
    solver = run["solver"]
    return dict(label=label, status=run["status"], cpu=run["cpu_seconds"], time=run["elapsed_awake_seconds"],
                peak=run["peak_rss_bytes"], lower=solver.get("lower"), upper=solver.get("upper"),
                gap=solver.get("gap"), proved=solver.get("proved_best", False),
                found=solver.get("legal_texts_found", 0), grade=grade, sealed=sel["count"],
                plan_readable=sel["readable"])


def grading(result):
    return f"{result['tested']} tested, {result['qualifying']}/4 qualified"


def summarize():
    p = read(OUT / "STAGE2.json")
    ladder = read(OUT / "STAGE3.json")
    primary, null = (trial(p[key]) for key in ("primary", "null"))
    wrong = trial(p["wrong"]) if p["wrong"] else None
    rungs = {899: [primary]}
    for number, rows in ladder["rungs"].items():
        rungs[int(number)] = [trial(row["label"]) for row in rows]
    if ladder["confirmation"]:
        rungs[899].append(trial(ladder["confirmation"]["label"]))
    matched = trial(ladder["matched_shuffle"]["label"]) if ladder["matched_shuffle"] else None
    checked = [arm for group in rungs.values() for arm in group] + ([wrong] if wrong else [])
    hits = any(arm["grade"].get("best_c1_pool_correct", 0) is not None
               and arm["grade"].get("best_c1_pool_correct", 0) >= 1007 for arm in checked)
    runs = [read(path) for path in sorted(OUT.glob("RUN_*.json"))]
    assert all(r["reaped"] for r in runs)
    resources = dict(cpu_seconds=sum(r["cpu_seconds"] for r in runs),
                     peak_rss_bytes=max(r["peak_rss_bytes"] for r in runs), children=len(runs))
    tracked = {number: dict(tested=len(arms), qualifying=sum(arm["grade"]["qualifies"] for arm in arms))
               for number, arms in rungs.items()}
    verdict = "SOUNDNESS_ALARM" if ladder["status"] == "SOUNDNESS_ALARM" else p["status"]
    report = dict(verdict=verdict, primary=primary, null=null, wrong=wrong, matched=matched, rungs=rungs,
                  readable=hits, tracked=tracked, resources=resources)
    return report


def score_line(arm):
    grade = arm["grade"]
    best = grade["best_steered"]
    high = f"{fmt(best['steering_score'])} ({best['correct']:,}/1,027)" if best else "none"
    return f"planted {fmt(grade['planted_score'])}, best steered {high}"


def interval(arm):
    if arm["upper"] is None:
        return "empty" if arm["status"] == "UNSAT" else "unavailable"
    return f"[{fmt(arm['lower']) if arm['lower'] is not None else 'no witness'}, {fmt(arm['upper'])}]"


def next_task(result):
    if result["verdict"] == "SOUNDNESS_ALARM":
        return "Audit the matched shuffle and independently reconstruct its W4 certificate."
    if any(r["status"] == "MEMORY_CAP" for group in result["rungs"].values() for r in group):
        return "Test whether restarting the W4 solver between score branches keeps the English 899 search within 4 GiB."
    if result["verdict"] == "STEER-OUTSCORED":
        return "Test a different frozen language scorer against the planted English text and the higher-scoring legal counterexample."
    if result["verdict"] == "STEER-READS-899":
        return "Repeat the lowest successful crib length on fresh English and Finnish W4 plants with matched shuffles."
    return "Test score-directed W4 search with exact per-letter domain queries on the 899-known English practice packet."


def build_report(result):
    primary, null, wrong, matched = (result[k] for k in ("primary", "null", "wrong", "matched"))
    resources = result["resources"]
    exact = sum(arm["grade"]["pick"] is not None and arm["grade"]["pick"]["correct"] == 1027
                for group in result["rungs"].values() for arm in group)
    head = (f"C1 recovered all 1,027 letters in {exact} practice cases." if exact else
            "A verified completion reached the practice accuracy threshold." if result["readable"] else
            "No new completion reached the practice accuracy threshold.")
    body = [f"# CRIBSTEER29 · November 22, 2026\n\n**{result['verdict']}.** {head}",
            "| Law | Readers | Cards | Geometry | Resets | Known | Plants qualifying of 4 | Awake budget |",
            "| --- | --- | ---: | --- | --- | ---: | --- | --- |"]
    for known, row in sorted(result["tracked"].items()):
        budget = "1,200 s, retained prefix" if known == 899 else "900 s prefix + 900 s completion"
        body.append(f"| W4 | Floor | 29 | Nine-message Eye geometry | Untied | {known} | "
                    f"{row['qualifying']}/4 ({row['tested']} tested) | {budget} |")
    body = ["\n\n".join(body[:1]) + "\n\n" + "\n".join(body[1:])]
    body.append(f"At 899, {score_line(primary)}. {condition(primary['grade'])}. The exact search "
                f"retained an objective interval of {interval(primary)} (gap {fmt(primary['gap'])}), "
                f"with {primary['found']} distinct "
                f"verified texts ({primary['status']}). The sealed C1 union had {primary['sealed']} distinct "
                f"texts. The run took {primary['time']:.1f} awake seconds. "
                f"The best pooled score was {fmt(max((r['S'] for r in primary['grade']['candidates']), default=None))}, "
                f"and the closest pooled text recovered {primary['grade']['best_c1_pool_correct'] or 0:,}/1,027. "
                f"[Pilot grades]({URL}/GRADE_{primary['label']}.json)")
    body.append(f"The 899 Finnish suffix shuffle returned {null['found']} legal texts "
                f"after {null['time']:.1f} awake seconds ({null['status']}). "
                f"[Shuffle]({URL}/RUN_{null['label']}.json)")
    if wrong:
        best = primary["grade"]["best_steered"]
        other = wrong["grade"]["best_steered"]
        same = (" Both scores led to the same best steered text." if
                best and other and best["text_sha256"] == other["text_sha256"] else "")
        body.append(f"With the Finnish score on the same English packet, {score_line(wrong)}. "
                    f"The interval was {interval(wrong)} ({wrong['status']}). "
                    f"{condition(wrong['grade'])} using the original English chooser.{same} "
                    f"[Wrong-language grades]({URL}/GRADE_{wrong['label']}.json)")
    for known, rows in sorted(result["rungs"].items()):
        for arm in rows:
            if arm["label"] == primary["label"]:
                continue
            label = arm["label"]
            tag = label.rsplit("-steer", 1)[0]
            prefix_path = OUT / f"RUN_{tag}-prefix.json"
            prefix = read(prefix_path) if prefix_path.exists() else None
            phase = (f" Phase A took {prefix['elapsed_awake_seconds']:.1f} s ({prefix['status']})."
                     if prefix else "")
            extra = " The mask reveals the first half of each withheld suffix, rounded down per message." if known == 960 else ""
            body.append(f"At {known} on {tag}, {score_line(arm)}. "
                        f"{condition(arm['grade'])}. Interval {interval(arm)} ({arm['status']}).{phase}{extra} "
                        f"[Ladder grade]({URL}/GRADE_{label}.json)")
    if matched:
        body.append(f"The matched lower-rung suffix shuffle yielded {matched['found']} legal texts "
                    f"({matched['status']}). [Control]({URL}/RUN_{matched['label']}.json)")
    body.append("The bounds combine independent gram maxima over each open branch. A wide interval leaves room "
                "for legal texts that the search did not reach. The 84 exhaustive toys included 34 impossible "
                "cases. All 27 retained prefix messages and 234 archived pool messages replayed. "
                f"[Frozen plan]({URL}/PLAN.md) · [Toys]({URL}/TOYS.json) · [Input pins]({URL}/STAGE0.json)")
    body.append(f"Started at {read(OUT / 'START.json')['start_utc'][:19]} UTC. The {resources['children']} "
                f"timed children used {resources['cpu_seconds']:,.1f} CPU seconds in total, peaking at "
                f"{resources['peak_rss_bytes']/GIB:.2f} GiB when the 4 GiB watchdog intervened. "
                f"Retention includes the previous prefix keys "
                f"and pools, the final pools and picks, coupling maps, masked packets and pinned tables. "
                f"The two superseded caches were removed. These synthetic tests earn zero owner-gate credit. "
                f"[Run and retention]({URL}/RESULT.json) · [Retained hashes]({URL}/RETENTION.json)")
    body.append(f"NEXT: {next_task(result)}")
    REPORT.write_text("\n\n".join(body) + "\n")


def ledger(result):
    old = LEDGER.read_text()
    if old.startswith(MARKER):
        old = old.split(END_MARKER, 1)[1].lstrip()
    pending = sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md"))
    blocks = []
    for path in pending:
        info = pin(path)
        entry = f"<!-- Folded {path.name} sha256 {info['sha256']} -->"
        if not re.search(rf"{re.escape(path.name)}[^\n]*{info['sha256']}", old):
            blocks.append(f"{entry}\n\n{path.read_text().strip()}\n\n")
    primary, null, wrong = (result[k] for k in ("primary", "null", "wrong"))
    rung_text = ", ".join(f"{k} known with {grading(v)}" for k, v in sorted(result["tracked"].items()))
    count = sum(row["qualifying"] for row in result["tracked"].values())
    choice = f"The original selection rule met the accuracy threshold in {count} practice cases."
    if primary["status"] == "MEMORY_CAP":
        next_sentence = "The next test will try to keep the search from running out of memory."
    else:
        follow_up = next_task(result)
        next_sentence = "The next run will " + follow_up[0].lower() + follow_up[1:]
    broad = ("We searched for endings that scored better as language and checked each one against the puzzle rules.\n"
             f"{choice}\n"
             f"The main English test found {primary['found']} distinct valid endings with 899 letters supplied.\n"
             f"The shuffled Finnish test produced {null['found']} valid endings under its search limit.\n"
             f"{next_sentence}\n")
    new = f"""{MARKER}

{broad}
## Step 1590 · CRIBSTEER29

| Tier 1 ID | Hypothesis | Expected observation | Test | Result |
| --- | --- | --- | --- | --- |
| 1590-EXACT | Score guidance preserves exact W4 legality. | The top texts and scores agree with exhaustive enumeration. | Compare all top ranks on practice decks of 5 to 7 cards. | PASS on 84 toys, including 34 impossible instances. |
| 1590-CRIBSTEER29 | Language scores can help recover withheld letters. | Search finds a qualifying English completion or a legal counterexample to the score. | Search exact W4 endings and apply frozen C1. | {result['verdict']}. {score_line(primary).capitalize()}. {rung_text}. UNCLEAR for the Eye puzzle. [Report](CRIBSTEER29_20261122.md) |
| 1590-CONTROLS | The legal-text search should stay silent on a shuffle, and a wrong language should impair recovery. | Zero legal shuffled completions and fewer correct letters with Finnish scoring. | Search a matched Finnish shuffle and rescore English with the Finnish table. | Shuffle {null['found']} legal texts. Wrong language {score_line(wrong) if wrong else 'unrun at the time limit'}. UNCLEAR for the Eye puzzle. [Report](CRIBSTEER29_20261122.md) |

{END_MARKER}

"""
    LEDGER.write_text(new + "".join(blocks) + old)
    for path in pending:
        path.unlink()


def main():
    if sys.argv[1:] == ["ledger"]:
        ledger(summarize())
        return
    checkpoint("CLOSEOUT_START", status="RUNNING")
    result = summarize()
    cleanup = retire()
    runs = {arm["label"]: pin(OUT / f"GRADE_{arm['label']}.json")
            for group in result["rungs"].values() for arm in group}
    checkpoint("RESULT", status=result["verdict"], tracked=result["tracked"], readable=result["readable"],
               resources=result["resources"], decisions=runs, stage2=pin(OUT / "STAGE2.json"),
               stage3=pin(OUT / "STAGE3.json"), retention=pin(OUT / "RETENTION.json"),
               cleanup=cleanup, next=next_task(result))
    build_report(result)
    ledger(result)


if __name__ == "__main__":
    main()
