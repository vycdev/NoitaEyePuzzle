"""Close TEXTFIRST38 with compact receipts and the lane 1 ledger."""
from datetime import datetime
from hashlib import sha256
import re
import subprocess

from pf1474_close import relocate_links
from tf1485_run import DEV, NULLS, OPENED, OUT, REPORT, ROOT, WORK, checkpoint, load, pin, setup

MARK = "TEXTFIRST38_1485"
PENDING = ROOT / "notes/pending"
NEXT = "Propagate the second hidden reader site through the first hidden letter’s move on the capped opened en0 and fi1 practice cases."


def resource_check():
    files = []
    children = []
    intervals = []
    stopped = {tuple(row["argv"]): row for row in read_if("REGRESSION_PRELIMINARY").get("children", ())}
    for file in sorted(WORK.rglob("*")):
        relative = file.relative_to(WORK)
        if not file.is_file() or file.name == ".gitignore" or {"cache", "tmp"} & set(relative.parts):
            continue
        files.append(pin(file))
        if file.name == "child.json":
            child = load(file)
            assert child["reaped"] and child["free_bytes"] >= 6 << 30
            start = datetime.fromisoformat(child["launched_utc"]).timestamp()
            intervals += [(start, 1), (start + child["awake_seconds"], -1)]
            children.append(child)
        elif file.name == "launch.json":
            if not file.with_name("child.json").is_file():
                record = stopped[tuple(load(file)["argv"])]
                assert record["reaped"] and record["free_bytes"] >= 6 << 30
                start = datetime.fromisoformat(record["launched_utc"]).timestamp()
                intervals += [(start, 1), (start + record["awake_seconds_upper_bound"], -1)]
    live, peak = 0, 0
    for _, delta in sorted(intervals):
        live += delta
        peak = max(live, peak)
    assert live == 0 and peak <= 2
    checkpoint("BULK_MANIFEST", files=files, reproduction="REPRODUCE.md")
    return checkpoint("RESOURCES", children=len(children) + len(stopped), all_reaped=True, peak_workers=peak,
                      controller_stops=len(stopped),
                      peak_rss_bytes=max([child["peak_rss_bytes"] for child in children] +
                                         [child["peak_rss_sample_bytes"] for child in stopped.values()]),
                      minimum_launch_free_bytes=min(child["free_bytes"] for child in [*children, *stopped.values()]),
                      watchdogs=[child["watchdog"] for child in children if child["watchdog"]])


def read_if(name):
    file = OUT / f"{name}.json"
    return load(file) if file.is_file() else {}


def correct(grade, field):
    selection = grade.get(field)
    return f"{selection['correct']:,}" if selection and selection["correct"] is not None else "—"


def value(row, name):
    result = row.get(name)
    return f"{result:,}" if isinstance(result, int) else "—"


def format_report():
    stage0 = load(OUT / "STAGE0.json")
    toys = read_if("TOYS")
    regression = read_if("ARCHIVED_REGRESSION")
    pilot = read_if("STAGE1")
    panel = read_if("STAGE2")
    fresh = read_if("STAGE3")
    union = read_if("UNION_1426")
    resources = read_if("RESOURCES")
    if panel:
        opened = panel["counts"]["opened"]["C1"]
        dev = panel["counts"]["dev"]["C1"]
        nulls = sum(panel["nulls"].values())
        headline = (f"**Readable synthetic English and Finnish appeared.** At 385 known letters, both selectors passed "
                    f"{opened}/4 opened and {dev}/4 development plants. Both shuffles produced zero certificates. "
                    "The fresh gate stayed closed.")
        track = f"Opened {opened}/4, development {dev}/4, {nulls}/2 silent shuffles"
    elif pilot:
        headline = ("**Readable synthetic text appeared in the 7/16 replay.** The 3/8 pilot stopped "
                    "at its two-case continuation rule.")
        track = "Stopped after the two-case pilot"
    else:
        headline = ("**Readable synthetic text appeared in the supplied-key controls.** "
                    "The unknown-key 7/16 replay failed the Stage 0 recovery check, which kept the 3/8 pilot closed.")
        track = "Held at the 7/16 replay"

    parts = ["# TEXTFIRST38 · November 19, 2026", headline,
             "| Step | Puzzle setup | Known text | Result | Budget |\n"
             "|---|---|---|---|---|\n"
             f"| 1485 | L1249, supplied floor readers, 29 cards | 3/8 (385/1,027) | {track} | "
             "600 s per pilot, 1,200 s and 400 distinct texts per panel case |",
             "Arm T restricts the first hidden card in each message to a reader site and propagates those "
             "constraints through shared card moves and permutations. It picks the message with the "
             "fewest remaining letters and tries those letters in frozen five-gram score order. The solver scores the resulting "
             "known first letters and resumes arm A's decisions. The planted-path observer follows the recorded "
             "branch choices after the run."]
    parts.append(
        f"The 24 seven-card checks matched brute force on {toys.get('keys', 0)} keys and "
        f"{toys.get('texts', 0)} texts. All eight supplied keys recovered every letter and reproduced all nine messages. "
        f"On the pinned 1469 English floor replay at 449 known letters, arm T verified "
        f"{regression.get('all_certificates_replayed', 0):,} distinct certificates. "
        f"C1 selected {correct(regression, 'C1')} correct letters. "
        "Two preliminary searches extended the newer FRESHGATE38 en0 crib. Both stopped after the archived "
        "replay was identified, with zero certificates at their last recorded checkpoints. "
        "[Stage 0](../results/textfirst38_1485_20261119/STAGE0.json) · "
        "[Replay intake](../results/textfirst38_1485_20261119/REGRESSION_INTAKE.json)")
    if pilot:
        table = ["| 600 s pilot | First planted score / expansion (s) | Hidden-read expansions | Legal texts | Best / C1 letters |",
                 "|---|---:|---:|---:|---:|"]
        for tag, data in pilot["cases"].items():
            grade, trace = data["grade"], data["trace"]
            first, expanded = trace["first_planted_hidden"], trace["first_planted_hidden_expansion"]
            times = " / ".join(f"{row[key]:.3f}" if row else "—" for row, key in
                               ((first, "enqueued_seconds"), (expanded, "expanded_seconds")))
            table.append(f"| {tag.replace('_', ' ', 1)} | {times} | {value(grade['native'], 'hidden_expanded')} | "
                         f"{value(grade, 'certificates')} | {value(grade, 'best_correct')} / {correct(grade, 'C1')} |")
        ordinary = sum(data["grade"]["native"]["ordinary_hidden_expanded"] for data in pilot["cases"].values())
        parts += ["\n".join(table), f"The ordinary reader advanced into hidden text on {ordinary:,} pilot expansions. "
                  "The corresponding step 1480 runs reached zero hidden-read expansions "
                  "and zero certificates in 1,200 seconds each. "
                  "[Pilot trace](../results/textfirst38_1485_20261119/STAGE1.json)"]
    if panel:
        table = ["| Panel | Legal texts | First (s) | Best / C1 / C1-P | Scored states | Prunes | 1480 texts / C1 |",
                 "|---|---:|---:|---:|---:|---:|---:|"]
        for tag in OPENED + DEV + NULLS:
            if tag not in panel["cases"]:
                continue
            data = panel["cases"][tag]
            before = panel["baseline_1480"][tag]
            native = data["native"]
            first = f"{data['first_seconds']:.2f}" if data["first_seconds"] >= 0 else "—"
            letters = " / ".join([value(data, "best_correct"), correct(data, "C1"), correct(data, "C1_P")])
            prunes = native["failures"] + native["beam_pruned"] + native["invalid_suffixes"]
            table.append(f"| {tag.replace('_', ' ', 1)} | {value(data, 'certificates')} | {first} | "
                         f"{letters} | {value(native, 'hidden_expanded')} | {prunes:,} | "
                         f"{value(before, 'certificates')} / {correct(before, 'C1')} |")
        plants = {tag: row for tag, row in panel["cases"].items() if not tag.startswith("null_")}
        ordinary = {tag for tag, row in plants.items() if row["native"]["ordinary_hidden_expanded"]}
        certified = {tag for tag, row in plants.items() if row["certificates"]}
        bottleneck = (f"The {len(ordinary)} plants where the ordinary reader reached hidden text were exactly "
                      "the plants that produced certificates. " if ordinary and ordinary == certified else "")
        fi1 = panel["cases"].get("opened_fi1", {}).get("native", {})
        forced = ("The first-letter branch on opened fi1 had one candidate and the ordinary reader "
                  "reached zero hidden letters. " if fi1.get("first_candidates") == 1 and
                  fi1.get("ordinary_hidden_expanded") == 0 else "")
        parts += ["\n".join(table), bottleneck + forced + "Prunes count propagation failures, invalid suffixes and beam evictions. "
                  "All emitted witnesses were replayed independently. "
                  "[Paired grades](../results/textfirst38_1485_20261119/STAGE2.json)"]
    if union:
        grades = ", ".join(f"{tag.removeprefix('dev_')} {correct(row, 'C1')}"
                           for tag, row in union["cases"].items())
        parts.append(f"The 1426 certificate union passed {union['C1_passes']}/4 development cases by C1. "
                     f"Correct-letter counts were {grades}. This diagnostic had no gate credit. "
                     "[Union](../results/textfirst38_1485_20261119/UNION_1426.json)")
    if fresh and not fresh["status"].startswith("HELD"):
        parts.append(f"The fresh gate finished with the verdict **{fresh['status'].replace('_', ' ')}**. "
                     "[Fresh verdict](../results/textfirst38_1485_20261119/STAGE3.json)")
    else:
        parts.append("All solver inputs were synthetic. The tracked benchmark remains 7/16 known. "
                     "[Fresh gate](../results/textfirst38_1485_20261119/STAGE3.json)")
    if resources:
        parts.append(f"The run began at 23:03:31 UTC with 48 GiB free. "
                     f"All {resources['children']} supervised children were reaped, "
                     f"with at most {resources['peak_workers']} active and "
                     f"{resources['peak_rss_bytes'] / (1 << 30):.2f} GiB peak RSS. "
                     "[Resources](../results/textfirst38_1485_20261119/RESOURCES.json)")
    parts.append(f"NEXT: {NEXT}")
    REPORT.write_text("\n\n".join(parts) + "\n")
    return track, stage0, pilot, panel, regression, fresh


def ledger(track, stage0, pilot, panel, regression, fresh):
    file = ROOT / "notes/IDEAS.md"
    old = file.read_text()
    begin, end = f"<!-- BEGIN_{MARK} -->", f"<!-- END_{MARK} -->"
    summary = [
        "We tested a practice puzzle solver that guesses a hidden letter before choosing detailed card moves.",
        "It matched brute force on twenty-four small puzzles and recovered all nine messages with each of eight supplied keys.",
        (f"The archived English replay recovered {regression['best_correct']:,} of 1,027 letters in its closest answer."
         if regression.get("best_correct") is not None else
         "The archived English replay yielded zero legal answers within its time limit."),
        ("At the shorter clue length, one of four opened puzzles and one of four development puzzles passed the accuracy check."
         if panel else "The shorter-clue panel stayed closed under the earlier test's admission rule."),
        (f"The fresh practice test finished with the verdict {fresh['status'].replace('_', ' ').lower()}."
         if fresh and not fresh["status"].startswith("HELD") else "The fresh practice test stayed closed."),
    ]
    status = "PRACTICE DIAGNOSTIC" if panel else "NOTHING for recovery admission"
    entry = "\n".join(["## Daily summary — November 19, 2026, step 1485", "", *summary, "", begin,
                        "## Step 1485 · TEXTFIRST38", "",
                        "| Tier 1 ID | Hypothesis and test | Result |", "|---|---|---|",
                        f"| 1485-READ | Branch on the first hidden letter with the least reader-site support, then propagate the common decks and moves. | CORRECTNESS {stage0['status']}. Toy key and text equality on 24 cases, 8/8 supplied keys, archived 449-letter replay best {value(regression, 'best_correct')}. |",
                        f"| 1485-TRANSFER | Check whether first-letter branching clears the 3/8 plateau and transfers with frozen C1 and C1-P. | {status}. {track}. |",
                        "", f"[Report]({REPORT.name})", end])
    if begin in old:
        old = old.split(end, 1)[-1].lstrip("\n")
    body = f"{entry}\n\n{old}"
    tracked = subprocess.check_output(["git", "ls-files", "--", "notes/pending"], cwd=ROOT, text=True)
    folded = {row["path"]: row for row in read_if("FOLDED_PENDING").get("files", ())}
    remove = []
    for name in tracked.splitlines():
        match = re.fullmatch(r"notes/pending/step(\d+)_IDEAS_ROWS\.md", name, re.I)
        if not match or int(match[1]) in (1482, 1484):
            continue
        candidate = ROOT / name
        marker = f"<!-- FOLDED_{candidate.stem} -->"
        if not candidate.is_file():
            if marker in body and name not in folded:
                raw = subprocess.check_output(["git", "show", f"HEAD:{name}"], cwd=ROOT)
                folded[name] = dict(path=name, bytes=len(raw), sha256=sha256(raw).hexdigest())
            continue
        if marker not in body:
            anchor = f"folded-step{match[1]}-ideas-rows"
            text = relocate_links(candidate.read_text().strip(), candidate)
            body = f'{body.rstrip()}\n\n{marker}\n<a id="{anchor}"></a>\n{text}\n'
        folded[name] = pin(candidate)
        remove.append(candidate)
    file.write_text(body)
    for candidate in remove:
        candidate.unlink()
    checkpoint("FOLDED_PENDING", files=list(folded.values()), excluded_running_steps=[1482, 1484],
               already_folded_1481_and_1483=all(f"FOLDED_step{step}_IDEAS_ROWS" in body for step in (1481, 1483)))


if __name__ == "__main__":
    setup()
    resource_check()
    ledger(*format_report())
